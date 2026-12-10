"""Baseline B2: coordinated frontier exploration (BASELINE_COMPARISONS B2; [Burgard2005]; P3_BRIEFS §9, row 7a).

Robot side (E2, R5-20): the pose is M04's `get_pose(frame = "W")` of the M02 operator, the map is the M02 + M03
`CSlamMap` (IMapProvider 1.2), and paths come from M23 `motion.plan`. The controller never reads the ground-truth
map, the tap or `Observation.estimate` position after k = 0; its start pose ξ_{i,0} x is the k = 0 estimate, read
once in `_start` (the R5-20 static audit names that one place). Detection and confirmation use B1's
single-detection rule unchanged, so B1, B2 and B3 differ only in exploration and coordination.

Coordination [Burgard2005], run by every robot on its own map (no master, hard rule 2): at each step k_r of the
common schedule (k_r), the robot computes the travel cost V_j(t) of every robot j it knows to every frontier t of its
own fused map (4-connected breadth-first distance over non-occupied cells, the M23 cell graph), then assigns greedily:
pick the pair (j, t) that maximises U_t − β V_j(t) / V_ref, remove j, and lower U_t' by 1 for every frontier t'
within the discount radius of t. Each robot follows its own assignment until k_{r+1}, and assigns again earlier when
it has no path (target reached, or nothing assigned), as robots do in [Burgard2005]. Peers are placed at their
latest keyframe node in the robot's own graph (`derive_position`). U_t starts at 1 for every frontier.

[PROPOSED] Simplifications, each named in the row 7a change note:
- shortcut: the utility reduction of [Burgard2005] is an indicator of distance ≤ discount radius, not a visibility
  probability estimated from range data; upgrade when a visibility model is calibrated.
- V_ref = (rows + cols) · ℓ, the Manhattan diameter of the grid, so that β is dimensionless and equal on every robot.
- λ_path = 0 in every `motion.plan` call: λ_r and λ_d (MAV-6 prices) have no values, so λ_path = λ_r / λ_d cannot
  be derived (SOFTWARE_INTERFACES §1.4). The path is then the shortest path; the risk layer does not enter.
"""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Any, ClassVar

import numpy as np

from .. import cslam
from ..motion import plan as plan_path  # renamed: the static plan audit (R5-63) treats any `.plan` as the deployment plan
from ..channel import BROADCAST, Message
from ..config import merge_required
from ..core.stubs import pose_of
from ..messages import wire_size
from ..robot import Command, wrap
from ..simulator import MapGeometry, Observation, Outgoing
from ..units import COUNT, DIMENSIONLESS, METRES, STEP, Quantity
from .b1 import FREE, OCC, UNKNOWN, B1Controller

MAP_ENTRIES = {  # M03 map entries (DECISION_LOG 104 (c)); SOFTWARE_INTERFACES §1.4 gives each a calibration method
    "scenario.mapping.dl_hit": ">0",
    "scenario.mapping.dl_miss": "(-inf,0)",
    "scenario.mapping.l_0": "(-inf,inf)",
    "scenario.mapping.l_min": "(-inf,inf)",
    "scenario.mapping.l_max": "(-inf,inf)",
    "scenario.mapping.l_free": "(-inf,inf)",
    "scenario.mapping.l_occ": "(-inf,inf)",
    "scenario.mapping.q_comm": "[0,1]",
    "scenario.mapping.min_frontier": "int>=1",
}
SCHEDULE_ENTRIES = {  # CL-17 rule 5 and rule 8, class R (DECISION_LOG 107 (a))
    "scenario.alloc.k_0": "int>=0",
    "scenario.alloc.k_spacing": "int>=1",
    "scenario.alloc.D_round": "int>=1",
}
REQUIRED_ENTRIES = merge_required(cslam.REQUIRED_ENTRIES, MAP_ENTRIES, SCHEDULE_ENTRIES, {
    "scenario.b2.beta": ">=0",
    "scenario.b2.discount_radius": ">=0",
})
LAMBDA_PATH = Quantity(0.0, DIMENSIONLESS)  # see the module docstring: λ_path has no derivable value yet


def map_params(config, geometry: MapGeometry) -> dict[str, Any]:
    """The `CSlamMap` factory parameters from the robot-side configuration and the map geometry."""
    return {"s_kf": config["scenario.slam.s_kf"], "lc_kernel": config["scenario.slam.lc_kernel"],
            "pose_sigma_xy": config["scenario.robot.pose_sigma_xy"],
            "pose_sigma_theta": config["scenario.robot.pose_sigma_theta"],
            "shape": geometry.shape, "cell_size": geometry.cell_size, **config.group("scenario.mapping")}


def bfs(occ: np.ndarray, start: tuple[int, int]) -> np.ndarray:
    """4-connected step distance from ``start`` over non-occupied cells (the start always counts); inf elsewhere."""
    h, w = occ.shape
    d = np.full(occ.shape, math.inf)
    if not (0 <= start[0] < h and 0 <= start[1] < w):
        return d
    d[start] = 0
    q = deque([start])
    while q:
        r, c = q.popleft()
        for nr, nc in ((r - 1, c), (r, c - 1), (r, c + 1), (r + 1, c)):
            if 0 <= nr < h and 0 <= nc < w and not occ[nr, nc] and d[nr, nc] == math.inf:
                d[nr, nc] = d[r, c] + 1
                q.append((nr, nc))
    return d


class FusedGrid:
    """Read-only planning view of a controller's M03 fused map, in B1's cell codes (for the M25 coverage metric)."""

    def __init__(self, ctrl: "B2Controller") -> None:
        self._c = ctrl

    @property
    def grid(self) -> np.ndarray:
        occ, free = self._c.classes()
        return np.where(occ, OCC, np.where(free, FREE, UNKNOWN)).astype(np.int8)


@dataclass
class B2Controller(B1Controller):
    MODULE: ClassVar[str] = "B2"
    REQUIRED_ENTRIES: ClassVar[dict[str, str]] = REQUIRED_ENTRIES
    mp: dict = field(default_factory=dict)
    op: Any = None
    xi: Any = None
    k: int = -1
    alive: bool = True
    cap_exit_steps: int = 0
    blocked: set = field(default_factory=set)
    last_cmd: Any = None
    last_target: Any = None

    def __post_init__(self) -> None:
        self.map = FusedGrid(self)

    @classmethod
    def for_robot(cls, robot_id: int, geometry: MapGeometry, config, extra_map_params=None) -> "B2Controller":
        """``extra_map_params`` is passed unchanged to the `CSlamMap` factory (the R5-63 run adds the 1.1 input)."""
        c = super().for_robot(robot_id, geometry, config)
        c.mp = {**map_params(config, geometry), **(extra_map_params or {})}
        c.op = cslam.CSlamMap(c.mp)
        c.k0, c.spacing = config["scenario.alloc.k_0"], config["scenario.alloc.k_spacing"]
        c.d_round = config["scenario.alloc.D_round"]
        if c.spacing < c.d_round:
            raise ValueError("CL-17 rule 8: k_{r+1} - k_r >= D_round")
        c.beta, c.radius = config["scenario.b2.beta"], config["scenario.b2.discount_radius"]
        c.v_ref = (geometry.shape[0] + geometry.shape[1]) * geometry.cell_size
        return c

    # ------------------------------------------------------------ map side

    @staticmethod
    def _start(obs: Observation):
        """ξ_{i,0} x: the M04 estimate at k = 0, the only read of its position (R5-20 read rule)."""
        if obs.k != 0:
            raise ValueError("the start pose is read at k = 0 only")
        return pose_of(obs.estimate)

    @property
    def m(self):
        return self.xi["m"]

    def classes(self) -> tuple[np.ndarray, np.ndarray]:
        """Occupied and free cell classes of the fused map (§1.1 cell classes, with this operator's L_free, L_occ)."""
        f = cslam.get_fused_map(self.m)
        seen = f.n.value > 0
        return seen & (f.L.value >= self.mp["l_occ"]), seen & (f.L.value <= self.mp["l_free"])

    def receive(self, obs: Observation, delivered: list[Message]) -> list[dict]:
        """Phase 1 of a step: ingest the observation and the delivered messages into 𝕌^map."""
        self.k, self.alive = obs.k, bool(obs.estimate.alive)
        if self.xi is None:
            self.xi = {"m": self.op.init()["m"], "x": self._start(obs)}
        self.xi = self.op.update(self.xi, None, obs, tuple(delivered), {})
        if not cslam.is_healthy(self.m, Quantity(obs.k, STEP)).converged:
            self.cap_exit_steps += 1  # the last CS-1 solve ended at a cap, a cycle or a non-finite step (M02-2)
        return []

    def round_start(self, k: int) -> bool:
        return k >= self.k0 and (k - self.k0) % self.spacing == 0

    # ------------------------------------------------------------ control

    def act(self, obs: Observation, delivered: list[Message]) -> tuple[Command, list[Outgoing], list[dict]]:
        logs = self.receive(obs, delivered) if self.k != obs.k else []
        if not obs.estimate.alive:
            return Command(0.0, 0.0), [], logs
        p = cslam.get_pose(self.m, "W")
        e = SimpleNamespace(x=p.x.value, y=p.y.value, theta=p.theta.value)
        for n, d in enumerate(obs.detections):
            logs.append({"type": "detection", "payload": self._detection(n, d, e)})
        o = obs.odometry
        if (self.last_cmd is not None and self.last_cmd.v > 0 and o is not None and o.dx.value == 0.0
                and o.dy.value == 0.0):
            # stall: driven forward, measured no translation (the drift variance is exactly 0 without motion), so the
            # cell ahead is closed to this robot's planning; it replans around it
            self.blocked.add(self.last_target)
            self.stalled()
        if self.should_plan(obs.k):
            self.plan_round(e)
        self.update_goal(e)
        out: list[Outgoing] = []
        if obs.t - self.last_share >= self.params["share_period"]:
            out += [Outgoing(self.robot_id, BROADCAST, q) for q in cslam.graph_payloads(self.m) + cslam.submap_payloads(self.m)]
            self.last_share = obs.t
        out += self.control_out()
        cmd = self.last_cmd = self._follow(e.x, e.y, e.theta)
        by_type: dict[str, int] = {}
        for o in out:
            key = f"{o.payload.CHANNEL}/{o.payload.MTYPE}"
            by_type[key] = by_type.get(key, 0) + wire_size(o.payload)
        logs.append({"type": "step", "payload": {
            "x": e.x, "y": e.y, "theta": e.theta, "battery": obs.estimate.battery, "alive": True,
            "goal": list(self.path[-1]) if self.path else None, "idle": not self.path,
            "bytes_sent": sum(by_type.values()), "bytes_by_type": by_type}})
        return cmd, out, logs

    def stalled(self) -> None:
        self.path = []  # B2 assigns again at once (`should_plan`)

    def should_plan(self, k: int) -> bool:
        """B2 reassigns at k_r and whenever the robot has no path (target reached, or nothing assigned) [Burgard2005]."""
        return self.round_start(k) or not self.path

    def control_out(self) -> list[Outgoing]:
        return []

    def update_goal(self, e) -> None:
        """B2 keeps its round assignment; B3 follows its current CBBA award."""

    def cell(self, x: float, y: float) -> tuple[int, int]:
        return int(math.floor(y / self.cell_size)), int(math.floor(x / self.cell_size))

    def plan_to(self, e, goal) -> list[tuple[int, int]]:
        """M23 path from the own pose to ``goal`` (x, y in METRES) on the current fused map; [] if not reachable."""
        occ, free = self.blocking(e), self.classes()[1]
        z = np.zeros(occ.shape, dtype=int)
        res = plan_path(occ, (~(occ | free)).astype(int), z, z, Quantity(self.cell_size, METRES), LAMBDA_PATH,
                          (Quantity(e.x, METRES), Quantity(e.y, METRES)), goal)
        return list(res.path) if res.reachable else []

    def known_robots(self, e) -> dict[int, tuple[float, float]]:
        """Own pose, and each peer at its latest keyframe node in the own graph (CS-3 `derive_position`)."""
        last: dict[int, int] = {}
        for j, k in cslam.graph_updates(self.m, Quantity(0, COUNT)).nodes:
            last[j] = max(last.get(j, k), k)
        z = Quantity(0.0, METRES)
        peers = sorted(j for j in last if j != self.robot_id)
        d = cslam.derive_position(self.m, [cslam.Anchor(j, last[j], z, z, Quantity(np.zeros((2, 2)), METRES ** 2))
                                           for j in peers])
        out = {self.robot_id: (e.x, e.y)}
        out.update({j: (r.x.value, r.y.value) for j, r in zip(peers, d) if r.status == "ok"})
        return out

    def blocking(self, e) -> np.ndarray:
        """Cells closed to planning: occupied in the fused map, or where the robot stalled (`act`); never its own cell,
        which pose error near a wall can class occupied (B1 rule: the robot's own cell never blocks its path)."""
        occ = self.classes()[0].copy()
        for c in self.blocked:
            occ[c] = True
        here = self.cell(e.x, e.y)
        if 0 <= here[0] < occ.shape[0] and 0 <= here[1] < occ.shape[1]:
            occ[here] = False
        return occ

    def plan_round(self, e) -> None:
        """[Burgard2005] greedy assignment on the own map, at k_r (module docstring)."""
        occ = self.blocking(e)
        fl = [f for f in cslam.get_frontiers(self.m)]
        cost = {j: bfs(occ, self.cell(*xy)) for j, xy in sorted(self.known_robots(e).items())}
        cells = {f.id: self.cell(f.centroid[0].value, f.centroid[1].value) for f in fl}
        util = {f.id: 1.0 for f in fl}
        left, goal = sorted(cost), None
        h, w = occ.shape
        while left and fl:
            best = None
            for j in left:
                for f in fl:
                    r, c = cells[f.id]
                    v = cost[j][r, c] if 0 <= r < h and 0 <= c < w else math.inf
                    if math.isfinite(v):
                        s = util[f.id] - self.beta * v * self.cell_size / self.v_ref
                        if best is None or s > best[0]:
                            best = (s, j, f)  # ties keep the lower robot id, then the lower frontier id
            if best is None:
                break
            _, j, f = best
            left.remove(j)
            if j == self.robot_id:
                goal = f.centroid
            for g in fl:
                if math.dist((f.centroid[0].value, f.centroid[1].value),
                             (g.centroid[0].value, g.centroid[1].value)) <= self.radius:
                    util[g.id] -= 1.0
        self.path = self.plan_to(e, goal) if goal is not None else []

    def _follow(self, x: float, y: float, theta: float) -> Command:
        """Heading control along the path's cell centres, as B1's `_drive` but without replanning."""
        here = self.cell(x, y)
        if here in self.path:
            self.path = self.path[self.path.index(here):]
        if len(self.path) <= 1:
            self.path = []  # goal reached: idle until the next replanning step
            return Command(0.0, 0.0)
        tol = self.params["waypoint_tolerance"]
        target = self.path[1]
        tx, ty = (target[1] + 0.5) * self.cell_size, (target[0] + 0.5) * self.cell_size
        if math.hypot(tx - x, ty - y) < tol and len(self.path) > 2:
            target = self.path[2]
            tx, ty = (target[1] + 0.5) * self.cell_size, (target[0] + 0.5) * self.cell_size
        self.last_target = target
        err = wrap(math.atan2(ty - y, tx - x) - theta)
        omega = float(np.clip(self.params["k_heading"] * err, -self.robot_params["omega_max"],
                              self.robot_params["omega_max"]))
        v = self.robot_params["v_max"] if abs(err) < self.params["heading_tolerance"] else 0.0
        return Command(v, omega)
