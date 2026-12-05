"""Channel model (SYSTEM_FORMALIZATION §3 "Message delivery", §5; EXPERIMENTAL_DESIGN §3; task 1.8).

A message from j addressed to i is accepted by the channel with probability q_ji · ℓ_ji and then arrives after a
delay d_ji (DECISION_LOG 25, P2):

- ℓ_ji = 1 iff both robots are alive, their distance d ≤ R_comm and no active partition separates them
  (undirected availability, §5).
- q_ji = (1 − p_loss) · (1 − (d / R_comm)^{b_d}) · a_occ^{n_occ} · (1 − p_extra): a continuous distance factor that is 1
  at d = 0 and 0 at the range limit, attenuation per occupied cell on the segment, and an active loss fault.
- d_ji = d_min + (d̄ − d_min) · Exp(1), d_min ≥ dt, so that delivery happens at least one step after sending.

Acceptance by the channel is not delivery: a message to a robot that dies before arrival is dropped at arrival
time and recorded as such by the simulator (E1).

Determinism (ERROR_CONFIG_LOGGING §4.4 item 5): messages are processed in (sender, seq) order and receivers in id
order; every (message, receiver) pair draws exactly one uniform and one exponential from the simulator's channel
stream, whether or not the link exists.
"""
from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np

from .faults import FaultState
from .maps import UrbanMap
from .messages import check_payload, wire_size
from .robot import RobotState
from .sensors import occluding_cells

REQUIRED_ENTRIES = {
    "EXPERIMENTAL_DESIGN.p_loss": "[0,1]",
    "scenario.channel.comm_range": ">0",
    "scenario.channel.distance_exponent": ">0",
    "scenario.channel.occlusion_factor": "(0,1]",
    "scenario.channel.delay_min": ">0",
    "scenario.channel.delay_mean": ">0",
}

BROADCAST = -1


@dataclass(frozen=True)
class Message:
    sender: int
    seq: int
    dest: int            # robot id, or BROADCAST
    payload: Any         # instance of a registered schema (messages.SCHEMAS)
    t_send: float

    def __post_init__(self) -> None:
        check_payload(self.payload)

    @property
    def msg_id(self) -> tuple[int, int]:
        return self.sender, self.seq

    @property
    def mtype(self) -> str:
        return self.payload.MTYPE

    @property
    def channel(self) -> str:
        return self.payload.CHANNEL

    @property
    def size(self) -> int:
        return wire_size(self.payload)


@dataclass(frozen=True)
class Transmission:
    msg: Message
    receiver: int
    channel_ok: bool          # accepted by the channel; delivery still requires a live receiver at arrival
    reason: str               # "ok", "no_link", "lost"
    t_arrival: float | None   # None unless channel_ok
    q: float


def distance_factor(d: float, comm_range: float, exponent: float) -> float:
    """1 − (d/R)^b on [0, R], 0 beyond: continuous and non-increasing in d."""
    if d >= comm_range:
        return 0.0
    return 1.0 - (d / comm_range) ** exponent


class Channel:
    def __init__(self, params: dict, p_loss: float, dt: float, rng: np.random.Generator) -> None:
        if params["delay_min"] < dt:
            raise ValueError("delay_min must be >= dt so that every delay is at least one step")
        if params["delay_mean"] < params["delay_min"]:
            raise ValueError("delay_mean must be >= delay_min")
        self.p, self.p_loss, self.rng = dict(params), p_loss, rng

    def link(self, a: RobotState, b: RobotState, faults: FaultState, t: float) -> bool:
        return (a.alive and b.alive and math.hypot(a.x - b.x, a.y - b.y) <= self.p["comm_range"]
                and not faults.separated(a.robot_id, b.robot_id, t))

    def quality(self, a: RobotState, b: RobotState, m: UrbanMap, faults: FaultState, t: float) -> float:
        d = math.hypot(a.x - b.x, a.y - b.y)
        n_occ = occluding_cells(m, a.x, a.y, b.x, b.y)
        return ((1.0 - self.p_loss) * distance_factor(d, self.p["comm_range"], self.p["distance_exponent"])
                * self.p["occlusion_factor"] ** n_occ * (1.0 - faults.extra_loss(a.robot_id, b.robot_id, t)))

    def graph(self, robots: Sequence[RobotState], faults: FaultState, t: float) -> set[tuple[int, int]]:
        """E_t of the communication graph process: undirected edges (i, j), i < j, with ℓ_ij = 1."""
        return {(a.robot_id, b.robot_id) for k, a in enumerate(robots) for b in robots[k + 1:]
                if self.link(a, b, faults, t)}

    def transmit(self, msgs: Sequence[Message], robots: Sequence[RobotState], m: UrbanMap, faults: FaultState,
                 t: float) -> list[Transmission]:
        by_id = {r.robot_id: r for r in robots}
        out = []
        for msg in sorted(msgs, key=lambda x: x.msg_id):
            if msg.sender not in by_id or (msg.dest != BROADCAST and msg.dest not in by_id):
                raise ValueError(f"message {msg.msg_id} has an unknown sender or destination")
            receivers = sorted(by_id) if msg.dest == BROADCAST else [msg.dest]
            for rid in receivers:
                if rid == msg.sender:
                    continue
                u, e = self.rng.random(), self.rng.standard_exponential()
                a, b = by_id[msg.sender], by_id[rid]
                if not self.link(a, b, faults, t):
                    out.append(Transmission(msg, rid, False, "no_link", None, 0.0))
                    continue
                q = self.quality(a, b, m, faults, t)
                if u >= q:
                    out.append(Transmission(msg, rid, False, "lost", None, q))
                    continue
                d = self.p["delay_min"] + (self.p["delay_mean"] - self.p["delay_min"]) * e
                out.append(Transmission(msg, rid, True, "ok", t + d, q))
        return out


def components(n: int, edges: set[tuple[int, int]]) -> list[tuple[int, ...]]:
    """Connectivity components 𝒞𝒞_t of the communication graph (SYSTEM_FORMALIZATION §5), sorted."""
    parent = list(range(n))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, j in sorted(edges):
        parent[find(i)] = find(j)
    groups: dict[int, list[int]] = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return sorted(tuple(g) for g in groups.values())
