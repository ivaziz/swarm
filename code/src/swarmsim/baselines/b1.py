"""Baseline B1: independent greedy frontier exploration (BASELINE_COMPARISONS; Yamauchi1997; task 1.13).

Each robot goes to its nearest frontier, shares its map, and treats a single detection with Λ ≥ A^SPRT as
Confirmed. No coordination, no learning, no trust. A controller is built from the map geometry (shape, cell size)
and the configuration only, and each step sees only its own observation and its delivered messages: never the
ground-truth map, the ground-truth tap or the emulator's generating densities (E2, DECISION_LOG 25 P5).

Map adapter (PHASE_READINESS task 1.13; the C-SLAM emulator and fusion CS-2 are P3): see GridMap. The first
version ("OCCUPIED is never cleared", DECISION_LOG 24 e) made every pose- or range-noise error permanent and blocked
streets (E13); it was replaced by per-cell log-odds evidence (DECISION_LOG 25).

Map sharing (DECISION_LOG 25, P7): every share_period the robot broadcasts the cells that changed since its last
share (a delta). Every full_share_period it broadcasts all of its known cells instead (anti-entropy), so a delta
lost by the channel is repaired at the next full snapshot. The robot sends its own fused map. It never re-sends a
received message (COMMUNICATION_ARCHITECTURE: no forwarding of foreign frames).

Λ for one detection: Λ = ω·ρ^ind·LLR_e with ω = ρ^ind = 1 (own, single item). LLR_e is MAV-2a evaluated with the
calibrated p_stage of the detection's viewpoint bin, scaled by c_LLR (calibration.py, CAL-PSTAGE-1, CAL-CLLR-1).
"""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass, field

import numpy as np

from ..calibration import BinnedStageModel
from ..channel import BROADCAST, Message
from ..messages import CELL_FREE, CELL_OCCUPIED, MapDelta, wire_size
from ..robot import Command, wrap
from ..sensors import RAY_STEP_CELLS
from ..simulator import MapGeometry, Observation, Outgoing

UNKNOWN, FREE, OCC = -1, CELL_FREE, CELL_OCCUPIED

REQUIRED_ENTRIES = {
    "MULTI_AGENT_VERIFICATION.alpha_err": "(0,1)",
    "MULTI_AGENT_VERIFICATION.beta_err": "(0,1)",
    "MULTI_AGENT_VERIFICATION.alpha_rob": "(0,1)",
    "MULTI_AGENT_VERIFICATION.beta_rob": "(0,1)",
    "MULTI_AGENT_VERIFICATION.A_SPRT": ">0",
    "MULTI_AGENT_VERIFICATION.B_SPRT": "(-inf,0)",
    "MULTI_AGENT_VERIFICATION.c_LLR": "(0,1]",
    "MULTI_AGENT_VERIFICATION.p_stage": "table",
    "scenario.b1.share_period": ">0",
    "scenario.b1.full_share_period": ">0",
    "scenario.b1.k_heading": ">0",
    "scenario.b1.heading_tolerance": "(0,3.141592653589793]",
    "scenario.b1.waypoint_tolerance": ">0",
    "scenario.b1.assoc_radius": ">0",
    "scenario.b1.l_hit": ">0",
    "scenario.b1.l_miss": "(-inf,0)",
    "scenario.b1.l_clamp": ">0",
}


class GridMap:
    """Robot-side occupancy map with the simulator map's geometry (shape and cell size only).

    Own evidence: one log-odds value per cell. Every beam adds l_miss (< 0) to the cells it crosses and to the
    robot's own cell, and l_hit (> 0) to its end cell; values are clamped to [−l_clamp, l_clamp]. An own cell is
    OCCUPIED when its log-odds is > 0, FREE otherwise, UNKNOWN if never observed. A single wrong hit (pose or range
    noise) is therefore corrected by later free observations instead of blocking a street for good (E13).

    Peer layer: for each sender, the latest reported value per cell, ordered by the sender's message seq so that
    reordered deliveries cannot roll a cell back. Peers combine to OCCUPIED if any peer reports it, else FREE.
    The planning view uses the robot's own evidence where it has any, and the peer layer elsewhere.
    The robot shares only its own evidence (no relaying of other robots' information).
    """

    def __init__(self, shape: tuple[int, int], cell_size: float, l_hit: float, l_miss: float,
                 l_clamp: float) -> None:
        if not (l_hit > 0 > l_miss and l_clamp > 0):
            raise ValueError("need l_hit > 0 > l_miss and l_clamp > 0")
        self.shape, self.cell_size = shape, cell_size
        self.l_hit, self.l_miss, self.l_clamp = l_hit, l_miss, l_clamp
        n = shape[0] * shape[1]
        self.logodds = np.zeros(n)
        self.seen = np.zeros(n, dtype=bool)
        self.peer_val: dict[int, np.ndarray] = {}   # sender -> int8 per cell (UNKNOWN / FREE / OCC)
        self.peer_seq: dict[int, np.ndarray] = {}   # sender -> seq of the message that set the cell
        self.changed: set[int] = set()              # own cells whose own state changed since the last share

    def own_state(self) -> np.ndarray:
        return np.where(self.seen, np.where(self.logodds > 0, OCC, FREE), UNKNOWN).astype(np.int8)

    @property
    def grid(self) -> np.ndarray:
        """Planning view (H, W): own state where observed, else the combined peer layer."""
        peer = np.full(self.logodds.size, UNKNOWN, dtype=np.int8)
        for snd in sorted(self.peer_val):
            v = self.peer_val[snd]
            peer = np.where(v == OCC, OCC, np.where((v == FREE) & (peer == UNKNOWN), FREE, peer))
        return np.where(self.seen, self.own_state(), peer).reshape(self.shape)

    def _flat(self, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
        h, w = self.shape
        r, c = np.floor(ys / self.cell_size).astype(np.int64), np.floor(xs / self.cell_size).astype(np.int64)
        ok = (r >= 0) & (r < h) & (c >= 0) & (c < w)
        return np.unique(r[ok] * w + c[ok])

    def integrate_scan(self, x: float, y: float, theta: float, angles: np.ndarray, ranges: np.ndarray,
                       hits: np.ndarray) -> None:
        own = self._flat(np.array([x]), np.array([y]))
        before = self.own_state()
        step = RAY_STEP_CELLS * self.cell_size
        if angles.size:
            world = theta + angles
            ts = np.arange(0, float(ranges.max()) + step, step)
            xs = x + np.cos(world)[:, None] * ts[None, :]
            ys = y + np.sin(world)[:, None] * ts[None, :]
            inside = ts[None, :] < (ranges[:, None] - step)  # stop short of the hit cell
            miss = np.union1d(self._flat(xs[inside], ys[inside]), own)
            beyond = ranges[hits] + 0.5 * step  # end point inside the obstacle even for a hit on its boundary
            hit = np.setdiff1d(self._flat(x + np.cos(world[hits]) * beyond, y + np.sin(world[hits]) * beyond), own)
        else:
            miss, hit = own, np.zeros(0, dtype=np.int64)
        self.logodds[miss] += self.l_miss
        self.logodds[hit] += self.l_hit
        touched = np.union1d(miss, hit)
        np.clip(self.logodds, -self.l_clamp, self.l_clamp, out=self.logodds)
        self.seen[touched] = True
        after = self.own_state()
        self.changed.update(int(i) for i in np.flatnonzero(after != before))

    def merge(self, delta: MapDelta, sender: int, seq: int) -> int:
        """Apply a peer's report; returns the number of cells whose planning view changed."""
        idx, v = np.asarray(delta.cells, dtype=np.int64), np.asarray(delta.vals, dtype=np.int8)
        if idx.size and idx.max() >= self.logodds.size:
            raise ValueError("map message refers to cells outside the grid")
        before = self.grid
        vals = self.peer_val.setdefault(sender, np.full(self.logodds.size, UNKNOWN, dtype=np.int8))
        seqs = self.peer_seq.setdefault(sender, np.full(self.logodds.size, -1, dtype=np.int64))
        newer = seqs[idx] < seq
        vals[idx[newer]], seqs[idx[newer]] = v[newer], seq
        return int(np.count_nonzero(self.grid != before))

    def delta(self) -> MapDelta:
        cells = sorted(self.changed)
        self.changed.clear()
        own = self.own_state()
        return MapDelta(tuple(cells), tuple(int(own[i]) for i in cells), False)

    def snapshot(self) -> MapDelta:
        self.changed.clear()
        own = self.own_state()
        cells = np.flatnonzero(self.seen)
        return MapDelta(tuple(int(i) for i in cells), tuple(int(own[i]) for i in cells), True)

    def frontier_path(self, start: tuple[int, int]) -> list[tuple[int, int]] | None:
        """BFS over FREE cells (start counts as free) to the nearest frontier; returns the cell path or None."""
        g = self.grid
        h, w = g.shape
        if not (0 <= start[0] < h and 0 <= start[1] < w):
            return None
        parent = {start: start}
        queue = deque([start])
        while queue:
            cell = queue.popleft()
            r, c = cell
            if cell != start and any(0 <= r + dr < h and 0 <= c + dc < w and g[r + dr, c + dc] == UNKNOWN
                                     for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                path = [cell]
                while path[-1] != start:
                    path.append(parent[path[-1]])
                return path[::-1]
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (r + dr, c + dc)
                if 0 <= nb[0] < h and 0 <= nb[1] < w and nb not in parent and g[nb] == FREE:
                    parent[nb] = cell
                    queue.append(nb)
        return None


@dataclass
class Hypothesis:
    hyp: int
    x: float
    y: float
    state: str = "Detected"
    n_obs: int = 0


@dataclass
class B1Controller:
    robot_id: int
    shape: tuple[int, int]
    cell_size: float
    params: dict
    robot_params: dict
    p_stage: BinnedStageModel
    a_sprt: float
    c_llr: float
    map: GridMap = field(init=False)
    hypotheses: list[Hypothesis] = field(default_factory=list)
    path: list[tuple[int, int]] = field(default_factory=list)
    last_share: float = -math.inf
    last_full: float = -math.inf

    def __post_init__(self) -> None:
        self.map = GridMap(self.shape, self.cell_size, self.params["l_hit"], self.params["l_miss"],
                           self.params["l_clamp"])

    @classmethod
    def for_robot(cls, robot_id: int, geometry: MapGeometry, config) -> "B1Controller":
        return cls(robot_id, geometry.shape, geometry.cell_size, config.group("scenario.b1"),
                   config.group("scenario.robot"),
                   BinnedStageModel.from_rows(config["MULTI_AGENT_VERIFICATION.p_stage"]),
                   config["MULTI_AGENT_VERIFICATION.A_SPRT"], config["MULTI_AGENT_VERIFICATION.c_LLR"])

    def act(self, obs: Observation, delivered: list[Message]) -> tuple[Command, list[Outgoing], list[dict]]:
        """One control step. Returns the command, the messages to send and the robot-side log records."""
        logs: list[dict] = []
        e = obs.estimate
        for msg in delivered:
            if isinstance(msg.payload, MapDelta):
                n = self.map.merge(msg.payload, msg.sender, msg.seq)
                logs.append({"type": "map_merge", "payload": {"sender": msg.sender, "cells_changed": n}})
        if not e.alive:
            return Command(0.0, 0.0), [], logs
        self.map.integrate_scan(e.x, e.y, e.theta, obs.scan_angles, obs.scan_ranges, obs.scan_hits)
        for n, d in enumerate(obs.detections):
            logs.append({"type": "detection", "payload": self._detection(n, d, e)})
        out: list[Outgoing] = []
        if obs.t - self.last_full >= self.params["full_share_period"]:
            out.append(Outgoing(self.robot_id, BROADCAST, self.map.snapshot()))
            self.last_full = self.last_share = obs.t
        elif obs.t - self.last_share >= self.params["share_period"]:
            delta = self.map.delta()
            if delta.cells:
                out.append(Outgoing(self.robot_id, BROADCAST, delta))
            self.last_share = obs.t
        cmd = self._drive(e.x, e.y, e.theta)
        by_type: dict[str, int] = {}
        for o in out:
            key = f"{o.payload.CHANNEL}/{o.payload.MTYPE}"
            by_type[key] = by_type.get(key, 0) + wire_size(o.payload)
        logs.append({"type": "step", "payload": {
            "x": e.x, "y": e.y, "theta": e.theta, "battery": e.battery, "alive": e.alive,
            "goal": list(self.path[-1]) if self.path else None, "idle": not self.path,
            "bytes_sent": sum(by_type.values()), "bytes_by_type": by_type}})
        return cmd, out, logs

    def _detection(self, n: int, d, e) -> dict:
        llr = self.p_stage.llr(d.scores, d.viewpoint_bin, self.c_llr)
        bx = e.x + d.rel_range * math.cos(e.theta + d.rel_bearing)
        by = e.y + d.rel_range * math.sin(e.theta + d.rel_bearing)
        near = [h for h in self.hypotheses if math.hypot(h.x - bx, h.y - by) <= self.params["assoc_radius"]]
        if near:
            h = min(near, key=lambda h: (math.hypot(h.x - bx, h.y - by), h.hyp))
        else:
            h = Hypothesis(len(self.hypotheses), bx, by)
            self.hypotheses.append(h)
        h.n_obs += 1
        lam = llr  # Λ = ω·ρ^ind·LLR_e with ω = ρ^ind = 1 for a single own detection (B1 rule)
        if h.state == "Detected" and lam >= self.a_sprt:
            h.state = "Confirmed"
        return {"det_index": n, "hyp": h.hyp, "scores": list(d.scores), "llr": llr, "Lambda_ig": lam,
                "state": h.state, "viewpoint_bin": list(d.viewpoint_bin)}

    def _drive(self, x: float, y: float, theta: float) -> Command:
        here = (int(math.floor(y / self.cell_size)), int(math.floor(x / self.cell_size)))
        if self.path and here in self.path:
            self.path = self.path[self.path.index(here):]
        grid = self.map.grid
        goal_still_frontier = bool(self.path) and self._is_frontier(self.path[-1], grid)
        blocked = any(grid[c] == OCC for c in self.path[1:])  # the robot's own cell never blocks its path
        if not self.path or not goal_still_frontier or blocked or len(self.path) <= 1:
            self.path = self.map.frontier_path(here) or []
        if len(self.path) <= 1:
            return Command(0.0, 0.0)
        tol = self.params["waypoint_tolerance"]
        target = self.path[1]
        tx, ty = (target[1] + 0.5) * self.cell_size, (target[0] + 0.5) * self.cell_size
        if math.hypot(tx - x, ty - y) < tol and len(self.path) > 2:
            target = self.path[2]
            tx, ty = (target[1] + 0.5) * self.cell_size, (target[0] + 0.5) * self.cell_size
        err = wrap(math.atan2(ty - y, tx - x) - theta)
        omega = float(np.clip(self.params["k_heading"] * err, -self.robot_params["omega_max"],
                              self.robot_params["omega_max"]))
        v = self.robot_params["v_max"] if abs(err) < self.params["heading_tolerance"] else 0.0
        return Command(v, omega)

    def _is_frontier(self, cell: tuple[int, int], g: np.ndarray) -> bool:
        h, w = g.shape
        r, c = cell
        return g[cell] != OCC and any(0 <= r + dr < h and 0 <= c + dc < w and g[r + dr, c + dc] == UNKNOWN
                                      for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
