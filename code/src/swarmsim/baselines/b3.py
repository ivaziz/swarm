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
round-r messages), then the M25 round check `RoundMonitor.check`, then `act`, which calls `set_tasks`. Convergence is
judged by `RoundMonitor` on the M25 side (CL-17 rule 8 as amended, DECISION_LOG 109); no robot detects it.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field
from typing import Any, ClassVar

from .. import cslam, messages
from ..allocation import Cbba, CbbaMessage, FrontierKey, in_gate
from ..channel import BROADCAST, Message
from ..config import merge_required
from ..monitoring import canonical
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

    @property
    def round_tag(self) -> int:
        """CBBA round of the payload; the simulator copies it into the ground-truth transmission and delivery
        records, so that M25 can build the delivery graph of each round (CL-17 rule 8 amendment E and G; R5-118)."""
        return self.msg.round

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
    heard: set = field(default_factory=set)  # (sender, round tag) of the CBBA tables delivered this step; read by M25

    @classmethod
    def for_robot(cls, robot_id: int, geometry: MapGeometry, config, extra_map_params=None) -> "B3Controller":
        c = super().for_robot(robot_id, geometry, config, extra_map_params)
        c.cbba = Cbba(robot_id, Quantity(config["scenario.alloc.d_f"], METRES))
        return c

    def receive(self, obs: Observation, delivered: list[Message]) -> list[dict]:
        logs = super().receive(obs, delivered)
        self.heard = set()
        for msg in delivered:
            if isinstance(msg.payload, CbbaWire):
                self.heard.add((msg.sender, msg.payload.round_tag))
                self.cbba.on_cbba_message(msg.payload.msg)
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


def restricted_digest(cbba: Cbba, live: set[int]) -> str:
    """Canonical digest of a replica restricted to the comparison key set of rule 8 B: every content key, and every
    frontier key (o, f) whose originator o is live. A frontier entry is compared on (r_o, s_o, c_{o,f}, winner,
    bid), a content entry on (winning bid, winner). Read through `message()` only."""
    def v(q):
        return None if q is None else q.value

    rows = []
    for e in cbba.message().entries:
        k = e.key
        if not isinstance(k, FrontierKey):
            rows.append(canonical([["C", str(k)], [v(e.bid), e.winner]]))
        elif k.robot in live:
            c = None if e.c is None else [v(e.c[0]), v(e.c[1])]
            rows.append(canonical([["F", k.robot, k.id], [e.r, e.s, c, e.winner, v(e.bid)]]))
    return hashlib.sha256("\n".join(sorted(rows)).encode()).hexdigest()[:16]


def reaches_all(src: int, edges: set, nodes: set[int]) -> bool:
    seen, todo = {src}, [src]
    while todo:
        u = todo.pop()
        for a, b in edges:
            if a == u and b not in seen:
                seen.add(b)
                todo.append(b)
    return nodes <= seen


def writer_connected(live: list, edges: set) -> bool:
    """Rule 8 amendment E: every live robot with a non-empty own frontier set reaches every live robot through the
    round-r deliveries in `edges`.
    shortcut: the content clause of E (some bidder of each content task reaches every live robot) is left out because
    B3 auctions no content tasks; add it when M22 rounds carry content tasks (P4)."""
    ids = {c.robot_id for c in live}
    return all(reaches_all(c.robot_id, edges, ids) for c in live if c.frozen)


class RoundMonitor:
    """M25 side of CL-17 rule 8 as amended (DECISION_LOG 109; CL17_M22_CHECK "Rule 8 amendment" B, C, E, G), run
    between `receive` and `act` of every step. It reads the replicas, never writes, and no robot sees its result.

    Exchange x of round r is step k_r + x, x = 1 .. k_{r+1} − k_r. The live set at x is the robots alive at that step
    and in round r. Round r converges at the first x ≤ D_round at which the live replicas, restricted to the
    comparison key set (`restricted_digest`), are identical; counts (2) to (5) are taken there, or at x = D_round if
    the round does not converge. The record is written after the round's last exchange, because the flag covers the
    whole of (k_r, k_{r+1}], and it carries every exchange's digests so the criterion can be recomputed offline.

    Flagged: a failure (an alive change of any robot), or a rule 7 filter active on a replica of round r, at any
    exchange. A filter is set only by a "failed" DECIDE and cleared by `set_tasks`, so a filter lifted by a
    "recovered" DECIDE or a heartbeat was seen set at an earlier exchange. Not seen: a filter set and lifted within
    one step's merges, and a "recovered" DECIDE about an originator with no active filter (it changes no replica).
    B3 issues no DECIDE. The C.2 self-check (agreement held to the end of the round) is reported for converged
    unflagged rounds only."""

    def __init__(self) -> None:
        self.cur: dict | None = None
        self.alive: tuple | None = None

    def check(self, controllers: list[B3Controller], k: int) -> list[dict]:
        c0 = controllers[0]
        alive = tuple(c.alive for c in controllers)
        failure, self.alive = self.alive is not None and alive != self.alive, alive
        if k <= c0.k0:
            return []
        r = (k - 1 - c0.k0) // c0.spacing + 1  # the round in progress during this step's merges
        x = k - (c0.k0 + (r - 1) * c0.spacing)
        s = self.cur = self.cur or {"round": r, "spacing": c0.spacing, "digests": [], "x": None, "agreed": None,
                                    "flagged": False, "violated": False, "edges": set(), "wc": None, "counts": None}
        in_r = [c for c in controllers if c.cbba.round == r]
        live = [c for c in in_r if c.alive]
        ids = {c.robot_id for c in live}
        s["flagged"] |= failure or any(c.cbba._failed for c in in_r)  # read-only: Cbba has no accessor for the filter
        digs = {c.robot_id: restricted_digest(c.cbba, ids) for c in live}
        s["digests"].append(sorted(digs.items()))
        if s["x"] is not None:
            s["violated"] |= set(digs.values()) != {s["agreed"]}
        elif x <= c0.d_round:
            if len(set(digs.values())) == 1:
                s["x"], s["agreed"] = x, next(iter(digs.values()))
            s["counts"] = self._counts(live, c0.cbba.d_f)
        if x <= c0.d_round:
            s["edges"] |= {(j, c.robot_id) for c in live for j, tag in c.heard if tag == r}
            s["wc"] = writer_connected(live, s["edges"])
        return self.finish() if x == c0.spacing else []

    def finish(self) -> list[dict]:
        """Write the record of the round in progress: after its last exchange, and once more by `run_episode` after
        the episode's last step, where the round is cut off (truncated, R5-110)."""
        s, self.cur = self.cur, None
        if s is None:
            return []
        awards, count2 = s["counts"]
        conv = s["x"] is not None
        return [{"type": "cbba_round", "payload": {
            "round": s["round"], "converged": conv, "exchanges": s["x"], "awards": awards, "count2": count2,
            "flagged": s["flagged"], "writer_connected": s["wc"], "truncated": len(s["digests"]) < s["spacing"],
            "self_check": not s["violated"] if conv and not s["flagged"] else None, "digests": s["digests"]}}]

    @staticmethod
    def _counts(live: list, d_f) -> tuple[list, int]:
        held = [(c.robot_id, c.cbba.current_award(), c) for c in live]
        awards = [[i, a.robot, a.id, c.frozen[a.id][0].value, c.frozen[a.id][1].value] if isinstance(a, FrontierKey)
                  else None for i, a, c in held]
        f = [(i, c.frozen[a.id]) for i, a, c in held if isinstance(a, FrontierKey)]
        return awards, sum(in_gate(ca, cb, d_f) for n, (ia, ca) in enumerate(f) for ib, cb in f[n + 1:] if ia != ib)


def round_counts(payloads: list[dict]) -> dict[str, int]:
    """Rule 8 amendment E from `cbba_round` payloads. The truncated last round is left out. Flagged rounds are
    counted apart and excluded from count (1), count (2) and the converged-round denominator. Count (1) is split into
    (1a), non-converged and writer-connected, and (1b), the rest."""
    full = [p for p in payloads if not p["truncated"]]
    main = [p for p in full if not p["flagged"]]
    conv = [p for p in main if p["converged"]]
    nc = [p for p in main if not p["converged"]]
    return {"rounds": len(full), "flagged": len(full) - len(main), "converged": len(conv),
            "count1a": sum(bool(p["writer_connected"]) for p in nc),
            "count1b": sum(not p["writer_connected"] for p in nc), "count2": sum(p["count2"] for p in conv),
            "self_check_failures": sum(p["self_check"] is False for p in conv)}


B3Controller.team_monitor = RoundMonitor
