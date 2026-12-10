"""Baseline B3: CBBA with hand-designed bids (BASELINE_COMPARISONS B3; [Choi2009]; M22 `allocation.Cbba`; CL-17;
P3_BRIEFS §9, row 7a). No learning, no trust, no emergent communication.

The robot side is B2's (M04 pose, M02 + M03 map, M23 paths, B1's detection rule); only the goal choice differs.
At each k_r of the common schedule (CL-17 rule 5) the robot freezes its own `get_frontiers` list and its bids and
calls `set_tasks`; every step it sends its whole table on the control channel and merges the tables delivered to it
(rule 8: one exchange per step). It drives to the frontier of its current award, and holds no goal when it holds
no award. With L_b = 1 a robot whose award completes mid-round waits for k_{r+1} (rule 5).

Hand-designed bid on own frontier f [PROPOSED]: bid = U − β V(f) / V_ref with U = 1, the [Burgard2005] utility and
cost of B2 with the same β and V_ref. Contention between robots is CBBA's rule 3 gate d_f, which takes the place of
B2's utility discount. Unreachable frontiers get no bid. The MAV-6 term of BASELINE_COMPARISONS B3 is left out:
its prices λ_d and λ_r have no values, and B3 here has no verify tasks (no content tasks are auctioned).

Step order at k_{r+1} (DECISION_LOG 107 (b)): `run_episode` calls `receive` on every robot (deliver and merge the
round-r messages), then the M25 round check `RoundMonitor.check`, then `act`, which calls `set_tasks`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, ClassVar

from .. import cslam, messages
from ..allocation import Cbba, CbbaMessage, FrontierKey, in_gate
from ..channel import BROADCAST, Message
from ..config import merge_required
from ..simulator import MapGeometry, Observation, Outgoing
from ..units import METRES, REWARD, Quantity
from . import b2

REQUIRED_ENTRIES = merge_required(b2.REQUIRED_ENTRIES, {"scenario.alloc.d_f": ">=0"})


@dataclass(frozen=True)
class CbbaWire:
    """Control-channel payload carrying one `CbbaMessage` (CL-17 rule 1). ``to_wire`` gives its msgpack size."""
    msg: CbbaMessage

    MTYPE: ClassVar[str] = "CBBA"
    CHANNEL: ClassVar[str] = "control"

    def to_wire(self) -> dict[str, Any]:
        def key(k):
            return [k.robot, k.id] if isinstance(k, FrontierKey) else str(k)

        return {"sender": self.msg.sender, "round": self.msg.round, "entries": [
            [key(e.key), None if e.bid is None else float(e.bid.value), e.winner, e.r, e.s,
             None if e.c is None else [float(e.c[0].value), float(e.c[1].value)]] for e in self.msg.entries]}


# shortcut: the CBBA schema is registered here because M19 registers control-channel schemas only in P5; move it into
# messages.SCHEMAS with M19.
messages.SCHEMAS.setdefault(CbbaWire.MTYPE, CbbaWire)


@dataclass
class B3Controller(b2.B2Controller):
    MODULE: ClassVar[str] = "B3"
    REQUIRED_ENTRIES: ClassVar[dict[str, str]] = REQUIRED_ENTRIES
    cbba: Any = None
    frozen: dict = field(default_factory=dict)
    award: Any = None
    changed: bool = False
    heard: set = field(default_factory=set)

    @classmethod
    def for_robot(cls, robot_id: int, geometry: MapGeometry, config, extra_map_params=None) -> "B3Controller":
        c = super().for_robot(robot_id, geometry, config, extra_map_params)
        c.cbba = Cbba(robot_id, Quantity(config["scenario.alloc.d_f"], METRES))
        return c

    def receive(self, obs: Observation, delivered: list[Message]) -> list[dict]:
        logs = super().receive(obs, delivered)
        before, self.heard = self.cbba.message(), set()
        for msg in delivered:
            if isinstance(msg.payload, CbbaWire):
                if msg.payload.msg.round == self.cbba.round:
                    self.heard.add(msg.sender)
                self.cbba.on_cbba_message(msg.payload.msg)
        self.changed = self.cbba.message() != before
        return logs

    def stalled(self) -> None:
        self.path, self.award = [], None  # keep the award, plan a new path to it in `update_goal`

    def should_plan(self, k: int) -> bool:
        return self.round_start(k)  # rule 5: tasks and bids change only at k_r

    def plan_round(self, e) -> None:
        """k_r: freeze the own frontier list and the bids, start the round (rule 5)."""
        occ = self.blocking(e)
        dist = b2.bfs(occ, self.cell(e.x, e.y))
        h, w = occ.shape
        fl = cslam.get_frontiers(self.m)
        bids = {}
        for f in fl:
            r, c = self.cell(f.centroid[0].value, f.centroid[1].value)
            v = dist[r, c] if 0 <= r < h and 0 <= c < w else math.inf
            if math.isfinite(v):
                bids[FrontierKey(self.robot_id, f.id)] = Quantity(1.0 - self.beta * v * self.cell_size / self.v_ref, REWARD)
        self.cbba.set_bids(bids)
        self.cbba.set_tasks((), fl)
        self.frozen = {f.id: f.centroid for f in fl}
        self.award, self.path = None, []

    def update_goal(self, e) -> None:
        a = self.cbba.current_award()
        if a != self.award:
            self.award = a
            self.path = self.plan_to(e, self.frozen[a.id]) if isinstance(a, FrontierKey) else []

    def control_out(self) -> list[Outgoing]:
        return [Outgoing(self.robot_id, BROADCAST, CbbaWire(self.cbba.message()))] if self.cbba.round else []


class RoundMonitor:
    """M25 side of CL-17 rule 8, run between `receive` and `act` of every step. It reads the replicas, never writes.

    Exchange x of round r is step k_r + x. A round has converged at the first exchange x ≤ D_round in which no
    replica of a live robot changed and every live robot received a round-r table from every other live robot; the
    awards are logged there. A round not converged after D_round exchanges is logged as such at exchange D_round."""

    def __init__(self) -> None:
        self.done: set[int] = set()

    def check(self, controllers: list[B3Controller], k: int) -> list[dict]:
        c0 = controllers[0]
        if k <= c0.k0:
            return []
        r = (k - 1 - c0.k0) // c0.spacing + 1  # the round in progress during this step's merges
        x = k - (c0.k0 + (r - 1) * c0.spacing)
        if r in self.done or x > c0.d_round:
            return []
        live = [c for c in controllers if c.alive and c.cbba.round == r]
        ids = {c.robot_id for c in live}
        conv = all(not c.changed and c.heard >= ids - {c.robot_id} for c in live)
        if not conv and x < c0.d_round:
            return []
        self.done.add(r)
        held = [(c.robot_id, c.cbba.current_award(), c) for c in live]
        awards = [[i, a.robot, a.id, c.frozen[a.id][0].value, c.frozen[a.id][1].value] if isinstance(a, FrontierKey)
                  else None for i, a, c in held]
        f = [(i, c.frozen[a.id]) for i, a, c in held if isinstance(a, FrontierKey)]
        count2 = sum(in_gate(ca, cb, c0.cbba.d_f) for n, (ia, ca) in enumerate(f) for ib, cb in f[n + 1:] if ia != ib)
        return [{"type": "cbba_round", "payload": {"round": r, "converged": conv, "exchanges": x if conv else None,
                                                   "awards": awards, "count2": count2}}]


B3Controller.team_monitor = RoundMonitor
