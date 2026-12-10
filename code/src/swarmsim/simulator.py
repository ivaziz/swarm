"""ISimulator facade (SOFTWARE_INTERFACES §9, version 1.2; PHASE_READINESS tasks 1.10 and 3.2).

``reset(seed, scenario)`` and ``step(commands, messages)`` return a StepResult with the robots' observations, the
messages delivered to each robot, and a ground-truth tap. Only M25 may read the tap (metric isolation): robot-side
code receives ``observations[i]``, ``deliveries[i]`` and the map geometry (shape, cell size), and nothing else (E2).
``inject(fault)`` adds a fault at run time after validating it like a scheduled fault (E3).

The physical map contains the placed vehicles as occupied cells (DECISION_LOG 25, P8).

ISimulator 1.1 (CL-16, DECISION_LOG 72) adds the measurement generator of the C-SLAM emulator
(COLLABORATIVE_SLAM §9): ``Observation.odometry`` (robot-frame increment from step k − 1 to k, true increment plus
drift noise, stream ``odometry_drift``) and ``Observation.loop_closures`` (stream ``loop_closure``; keyframe steps
only, one draw per robot pair, R5-27). Each robot receives only its own measurements. Nothing is added to the ground-truth tap.

ISimulator 1.2 (DECISION_LOG 89) adds ``deployment_plan()``, the depot start poses that ``reset`` uses.

Order inside one step from t to t + dt: (1) fault states at t; (2) transmit the messages sent at t;
(3) move every robot in id order; (4) t ← (k + 1)·dt; (5) fault states, odometry, graph E_t, loop closures, sense;
(6) deliver every message with arrival ≤ t.
"""
from __future__ import annotations

import hashlib
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import Any

import numpy as np

from . import channel as channel_mod
from . import maps, perception, robot, sensors
from .channel import Channel, Message, Transmission
from .config import Config, merge_required
from .events import EventQueue
from .faults import Fault, FaultError, FaultState, parse_schedule, validate_fault
from .maps import PlacedObject, UrbanMap
from .messages import MessageError
from .perception import Detection, GaussianStageModel
from .robot import Command, RobotState, StateEstimate
from .streams import StreamFactory
from .units import DIMENSIONLESS, METRES, Quantity

ISIMULATOR_VERSION = "1.2"

# Measurement-generator parameters (CL-16). Engineering values until calibrated by SOFTWARE_INTERFACES §1.4.
# The loop-closure range is scenario.range_sensor.r_max (two scans overlap only within sensor range).
SLAM_ENTRIES = {
    "scenario.slam.odom_var_rate_xy": ">=0",     # q_xy, METRES: variance of each robot-frame Δx, Δy per metre travelled
    "scenario.slam.odom_var_rate_theta": ">=0",  # q_θ, DIMENSIONLESS: variance of Δθ per radian turned
    "scenario.slam.lc_sigma_xy": ">=0",        # σ of a loop-closure translation component, metres
    "scenario.slam.lc_sigma_theta": ">=0",     # σ of a loop-closure heading, radians
    "scenario.slam.s_kf": "int>=1",            # keyframe spacing in steps; closures only at k ≡ 0 (mod s_kf)
    # c_ϱ of the M02 robust kernel, read by cslam, not by the simulator. Declared here so that run.KNOWN_ENTRIES
    # accepts the ENG-0 entry. shortcut: move it to cslam.REQUIRED_ENTRIES when M02 is wired into run_episode (row 7).
    "scenario.slam.lc_kernel": ">0",
}

REQUIRED_ENTRIES = merge_required(
    {"SYSTEM_FORMALIZATION.N": "int>=1", "EVALUATION_METRICS.T_end": ">0"}, SLAM_ENTRIES,
    maps.REQUIRED_ENTRIES, robot.REQUIRED_ENTRIES, sensors.REQUIRED_ENTRIES, perception.REQUIRED_ENTRIES,
    channel_mod.REQUIRED_ENTRIES,
)

# Acceptance (IMPLEMENTATION_ROADMAP P1): each POSG element of SYSTEM_FORMALIZATION §3 maps to a component,
# given as "module.attribute" references inside swarmsim. S is split into its three parts.
POSG_COMPONENTS: Mapping[str, tuple[str, ...]] = {
    "N": ("simulator.Simulator.robot_ids",),
    "S^env": ("maps.UrbanMap", "maps.PlacedObject"),
    "S^rob": ("robot.RobotState",),
    "S^net": ("channel.Channel.link", "channel.Channel.quality"),
    "A_i": ("robot.Command", "simulator.Outgoing"),  # motion towards goal u; message c (or silence)
    "P": ("simulator.Simulator.step", "robot.move", "channel.Channel.transmit", "faults.FaultState"),
    "O_i": ("simulator.Observation", "simulator.StepResult"),  # sensing plus delivered messages
    "Gr": ("channel.Channel.graph", "channel.components"),
}
# Elements of the tuple that belong to the learner, not to the simulator.
POSG_NOT_IN_SIMULATOR: Mapping[str, str] = {
    "R_i": "HYBRID_REWARD_MODEL, implemented in P4 (M06)",
    "gamma": "REINFORCEMENT_LEARNING, implemented in P4 (M09)",
}


@dataclass(frozen=True)
class Scenario:
    family: str
    index: int
    faults: tuple[Fault, ...] = ()

    @property
    def scenario_id(self) -> str:
        sched = hashlib.sha256(repr(self.faults).encode()).hexdigest()[:8] if self.faults else "nofault"
        return f"{self.family}-{self.index}-{sched}"

    @classmethod
    def from_dict(cls, d: Mapping[str, Any], n_robots: int) -> "Scenario":
        return cls(d["family"], d["index"], parse_schedule(list(d.get("faults", [])), n_robots))


@dataclass(frozen=True)
class Outgoing:
    """A message a robot asks to send in this step. The simulator stamps sequence number and send time.
    ``payload`` must be an instance of a registered schema (messages.SCHEMAS, D17)."""
    sender: int
    dest: int
    payload: Any


@dataclass(frozen=True)
class MapGeometry:
    """The only map information robot-side code receives: grid shape and cell size (E2)."""
    shape: tuple[int, int]
    cell_size: float


@dataclass(frozen=True)
class RelativePose:
    """A noisy SE(2) measurement in the measuring robot's frame, with its covariance blocks (SOFTWARE_INTERFACES §1.1):
    ``cov_xy`` is the 2×2 translation block in METRES², ``cov_theta`` the heading variance (radians², DIMENSIONLESS),
    ``cov_xy_theta`` the 2×1 translation-heading block in METRES. Drawn measurements are diagonal (cross block zero);
    the inverse delivered to the higher robot id carries the full first-order propagated covariance."""
    dx: Quantity
    dy: Quantity
    dtheta: Quantity
    cov_xy: Quantity
    cov_theta: Quantity
    cov_xy_theta: Quantity


def invert(p: RelativePose) -> RelativePose:
    """Inverse SE(2) measurement: given z = (x, y, θ), the pose of j in i's frame, return z' = (x', y', θ'), the pose
    of i in j's frame, with c = cos θ, s = sin θ:
        x' = −c·x − s·y,   y' = s·x − c·y,   θ' = −θ (wrapped).
    First-order covariance propagation: Σ' = J Σ Jᵀ, with Σ the 3×3 matrix assembled from the blocks and
        J = ∂(x', y', θ')/∂(x, y, θ) = [[−c, −s,  y'],
                                        [ s, −c, −x'],
                                        [ 0,  0,  −1]].
    The result is returned in the same three blocks (cov_xy, cov_theta, cov_xy_theta)."""
    x, y, th = p.dx.value, p.dy.value, p.dtheta.value
    c, s = math.cos(th), math.sin(th)
    xi, yi = -c * x - s * y, s * x - c * y
    sig = np.zeros((3, 3))
    sig[:2, :2], sig[:2, 2:], sig[2, 2] = p.cov_xy.value, p.cov_xy_theta.value, p.cov_theta.value
    sig[2:, :2] = sig[:2, 2:].T
    jac = np.array([[-c, -s, yi], [s, -c, -xi], [0.0, 0.0, -1.0]])
    out = jac @ sig @ jac.T
    out = 0.5 * (out + out.T)  # exact symmetry despite rounding
    cov, cross = out[:2, :2].copy(), out[:2, 2:].copy()
    cov.setflags(write=False)
    cross.setflags(write=False)
    return RelativePose(Quantity(xi, METRES), Quantity(yi, METRES), Quantity(robot.wrap(-th), DIMENSIONLESS),
                        Quantity(cov, METRES ** 2), Quantity(float(out[2, 2]), DIMENSIONLESS),
                        Quantity(cross, METRES))


@dataclass(frozen=True)
class LoopClosure:
    """Inter-robot loop closure (CL-16): pose of ``peer`` at ``k_peer`` measured in this robot's frame at ``k_own``."""
    peer: int
    k_own: int
    k_peer: int
    pose: RelativePose


@dataclass(frozen=True)
class Observation:
    robot_id: int
    t: float
    k: int
    estimate: StateEstimate
    scan_angles: np.ndarray
    scan_ranges: np.ndarray
    scan_hits: np.ndarray
    detections: tuple[Detection, ...]
    odometry: RelativePose | None = None              # 1.1: increment from k − 1 to k (zero at k = 0)
    loop_closures: tuple[LoopClosure, ...] = ()       # 1.1


@dataclass
class GroundTruthTap:
    """Ground-truth records of one step, as (robot, record type, payload). Read by M25 only."""
    records: list[tuple[int, str, dict[str, Any]]] = field(default_factory=list)

    def add(self, robot_id: int, rtype: str, payload: dict[str, Any]) -> None:
        self.records.append((robot_id, rtype, payload))


@dataclass(frozen=True)
class StepResult:
    t: float
    k: int
    observations: dict[int, Observation]
    deliveries: dict[int, list[Message]]
    tap: GroundTruthTap


class SimulatorError(RuntimeError):
    pass


class Simulator:
    def __init__(self, config: Config) -> None:
        config.validate(REQUIRED_ENTRIES)
        self.config = config
        self.n = config["SYSTEM_FORMALIZATION.N"]
        self.t_end = config["EVALUATION_METRICS.T_end"]
        self.p_map, self.p_targets = config.group("scenario.map"), config.group("scenario.targets")
        self.p_robot, self.p_range = config.group("scenario.robot"), config.group("scenario.range_sensor")
        self.p_perc = config.group("scenario.perception")
        self.p_slam = config.group("scenario.slam")
        self.dt = config["scenario.sim.dt"]
        self.stage_model = GaussianStageModel.from_params(self.p_perc)
        self._ready = False

    @property
    def robot_ids(self) -> tuple[int, ...]:
        return tuple(range(self.n))

    @property
    def geometry(self) -> MapGeometry:
        return MapGeometry(self.map.shape, self.map.cell_size)

    def _depot_poses(self) -> list[tuple[float, float, float]]:
        """The one source of the start poses, for ``reset`` and ``deployment_plan`` alike: depot cell centres in
        robot-id order, heading 0."""
        return [(*self.map.cell_center(r, c), 0.0) for r, c in self.map.depot]

    def deployment_plan(self) -> dict[int, tuple[Quantity, Quantity, Quantity]]:
        """ISimulator 1.2 (DECISION_LOG 89): the known deployment area of COLLABORATIVE_SLAM §3, robot id ->
        (x METRES, y METRES, θ DIMENSIONLESS) in F_W, the input format of ``CSlamMap.from_config(deployment_plan=)``.
        Not a ground-truth tap: it is the scenario's start plan, fixed at ``reset``. It is exact, where the model
        calls it approximate (limitation, DECISION_LOG 86 (a))."""
        return {i: (Quantity(x, METRES), Quantity(y, METRES), Quantity(th, DIMENSIONLESS))
                for i, (x, y, th) in enumerate(self._depot_poses())}

    # ---------------------------------------------------------------- ISimulator
    def reset(self, seed: int, scenario: Scenario) -> StepResult:
        streams = StreamFactory(seed)
        self.seed, self.scenario = seed, scenario
        base: UrbanMap = maps.generate_map(scenario.family, scenario.index, self.p_map, self.n)
        self.objects: tuple[PlacedObject, ...] = maps.place_objects(
            base, self.p_targets, streams.generator("target_placement"))
        self.map: UrbanMap = maps.with_objects(base, self.objects)  # physical map: vehicles are obstacles (P8)
        self.channel = Channel(self.config.group("scenario.channel"), self.config["EXPERIMENTAL_DESIGN.p_loss"],
                               self.dt, streams.generator("channel"))
        self.rng_pose = [streams.generator("pose_noise", i) for i in self.robot_ids]
        self.rng_range = [streams.generator("sensor_noise", i) for i in self.robot_ids]
        self.rng_perc = [streams.generator("perception", i) for i in self.robot_ids]
        self.rng_odom = [streams.generator("odometry_drift", i) for i in self.robot_ids]
        self.rng_lc = [streams.generator("loop_closure", i) for i in self.robot_ids]
        self.faults = FaultState(list(scenario.faults))
        self._started: set[int] = set()
        self.queue = EventQueue()
        self.seq = [0] * self.n
        self.k, self.t = 0, 0.0
        self.robots: list[RobotState] = []
        for i, (x, y, th) in enumerate(self._depot_poses()):
            self.robots.append(RobotState(i, x, y, th, float(self.p_robot["battery_capacity"])))
        self._ready = True
        tap = GroundTruthTap()
        for o in self.objects:
            tap.add(-1, "placement", {"object_id": o.object_id, "is_real": o.is_real, "cell": o.cell, "x": o.x,
                                      "y": o.y, "region": o.region, "attributes": o.attributes})
        cells = [tuple(int(v) for v in rc) for rc in np.argwhere(self.map.reachable)]
        tap.add(-1, "reachable", {"n_cells": len(cells),
                                  "cells_sha256": hashlib.sha256(repr(cells).encode()).hexdigest()})
        self._apply_faults(tap)
        zero = self._relative(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, None)  # no motion before k = 0, no draw
        edges = self.channel.graph(self.robots, self.faults, self.t)
        closures = self._loop_closures(edges)
        obs = {i: self._observe(i, tap, zero, closures[i]) for i in self.robot_ids}
        return StepResult(self.t, self.k, obs, {i: [] for i in self.robot_ids}, tap)

    def step(self, commands: Mapping[int, Command], messages: Sequence[Outgoing]) -> StepResult:
        if not self._ready:
            raise SimulatorError("call reset() before step()")
        if set(commands) - set(self.robot_ids):
            raise SimulatorError(f"commands for unknown robots: {sorted(set(commands) - set(self.robot_ids))}")
        tap = GroundTruthTap()
        self._apply_faults(tap)
        stamped = []
        for o in sorted(messages, key=lambda m: m.sender):  # stable: keeps each sender's own order
            if o.sender not in self.robot_ids:
                raise SimulatorError(f"message from unknown robot {o.sender}")
            try:
                stamped.append(Message(o.sender, self.seq[o.sender], o.dest, o.payload, self.t))
            except MessageError as e:
                raise SimulatorError(f"robot {o.sender} sent an invalid message: {e}") from e
            self.seq[o.sender] += 1
        for tr in self.channel.transmit(stamped, self.robots, self.map, self.faults, self.t):
            tap.add(tr.msg.sender, "transmission", self._tr_record(tr))
            if tr.channel_ok:
                self.queue.push(tr.t_arrival, tr.receiver, "delivery", tr.msg)
        before, dist = list(self.robots), []
        for i in self.robot_ids:
            out = robot.move(self.robots[i], commands.get(i, Command(0.0, 0.0)), self.map, self.p_robot, self.dt)
            self.robots[i] = out.state
            dist.append(out.distance)
            s = out.state
            tap.add(i, "pose", {"x": s.x, "y": s.y, "theta": s.theta, "dist": out.distance, "energy": out.energy,
                                "battery": s.battery, "alive": s.alive, "mobile": s.mobile,
                                "collided": out.collided})
        self.k += 1
        self.t = self.k * self.dt  # no accumulated rounding from repeated additions
        self._apply_faults(tap)
        edges = self.channel.graph(self.robots, self.faults, self.t)  # pure: no draw, reused for the tap below
        closures = self._loop_closures(edges)
        obs = {i: self._observe(i, tap, self._odometry(i, before[i], dist[i]), closures[i]) for i in self.robot_ids}
        deliveries: dict[int, list[Message]] = {i: [] for i in self.robot_ids}
        for ev in self.queue.pop_until(self.t):
            alive = self.robots[ev.robot].alive
            if alive:
                deliveries[ev.robot].append(ev.payload)
            m = ev.payload
            tap.add(m.sender, "delivery", _round_tag(m, {"msg_type": m.mtype, "sender": m.sender, "receiver": ev.robot,
                                                         "seq": m.seq, "t_arrival": ev.time,
                                                         "outcome": "delivered" if alive else "receiver_dead"}))
        tap.add(-1, "graph", {"edges": sorted(edges)})
        return StepResult(self.t, self.k, obs, deliveries, tap)

    def inject(self, fault: Fault) -> None:
        if not self._ready:
            raise SimulatorError("call reset() before inject()")
        try:
            self.faults.add(validate_fault(fault, self.n))
        except FaultError as e:
            raise SimulatorError(f"invalid fault: {e}") from e

    @property
    def done(self) -> bool:
        return self.t >= self.t_end

    # ---------------------------------------------------------------- internals
    def _apply_faults(self, tap: GroundTruthTap) -> None:
        """Recompute each robot's health flags from the faults active at the current time."""
        active = self.faults.active(self.t)
        for idx, f in enumerate(self.faults.faults):
            if f.active(self.t) and idx not in self._started:
                self._started.add(idx)
                tap.add(-1, "fault_onset", {"kind": f.kind, "robots": f.robots, "groups": f.groups,
                                            "t_start": f.t_start, "t_end": f.t_end, "mode": f.mode,
                                            "sensor": f.sensor, "extra_loss": f.extra_loss})
        for i in self.robot_ids:
            mine = [f for f in active if i in f.robots]
            dead = any(f.kind == "robot_failure" and f.mode == "dead" for f in mine)
            immobile = any(f.kind == "robot_failure" and f.mode == "immobile" for f in mine)
            s = self.robots[i]
            self.robots[i] = replace(
                s, alive=s.battery > 0 and not dead, mobile=not immobile,
                range_ok=not any(f.kind == "sensor_fault" and f.sensor == "range" for f in mine),
                camera_ok=not any(f.kind == "sensor_fault" and f.sensor == "camera" for f in mine))

    @staticmethod
    def _relative(wx: float, wy: float, dth: float, theta: float, s_xy: float, s_th: float,
                  rng: np.random.Generator | None) -> RelativePose:
        """World-frame offset (wx, wy) and heading change dth, seen from heading theta, plus N(0, σ²) noise.
        Draws exactly three normals when ``rng`` is given, so the draw count never depends on the values."""
        e = rng.standard_normal(3) if rng is not None else np.zeros(3)
        c, s = math.cos(theta), math.sin(theta)
        cov, cross = np.diag([s_xy * s_xy, s_xy * s_xy]), np.zeros((2, 1))
        cov.setflags(write=False)
        cross.setflags(write=False)
        return RelativePose(Quantity(float(c * wx + s * wy + s_xy * e[0]), METRES),
                            Quantity(float(-s * wx + c * wy + s_xy * e[1]), METRES),
                            Quantity(robot.wrap(dth + s_th * e[2]), DIMENSIONLESS),
                            Quantity(cov, METRES ** 2), Quantity(s_th * s_th, DIMENSIONLESS), Quantity(cross, METRES))

    def _odometry(self, i: int, prev: RobotState, travelled: float) -> RelativePose:
        """D15 odometry: true increment plus noise with variance proportional to the distance travelled and the angle
        turned, σ_xy² = q_xy · d_k and σ_θ² = q_θ · |Δθ_k| (R5-38 (b), change note §9.1). The integrated pose then
        drifts as a random walk whose variance over a path of length D is q_xy · D for every dt (COLLABORATIVE_SLAM
        §9). The variance is exactly 0.0 on a step without motion or without a turn."""
        s = self.robots[i]
        turn = robot.wrap(s.theta - prev.theta)
        return self._relative(s.x - prev.x, s.y - prev.y, turn, prev.theta,
                              math.sqrt(self.p_slam["odom_var_rate_xy"] * travelled),
                              math.sqrt(self.p_slam["odom_var_rate_theta"] * abs(turn)), self.rng_odom[i])

    def _loop_closures(self, edges: set[tuple[int, int]]) -> dict[int, tuple[LoopClosure, ...]]:
        """Closures of every robot at the current step (SOFTWARE_INTERFACES §1.1, closure rules 1 to 3): only at a
        keyframe step (k a multiple of s_kf), for each unordered pair {i, j} with the link up (E_t), both robots
        alive with a working range sensor (scan matching needs both scans), and true distance ≤ r_max of the range
        sensor. One measurement per pair, drawn from the ``loop_closure`` stream of i = min(i, j): i receives j's
        pose in its frame, j receives the inverse with its first-order covariance (``invert``). Each robot's tuple
        is ordered by peer id.
        shortcut: closures only between current poses (k_peer = k_own); overlap with the peer's past trajectory is
        not generated (closure rule 5, [OPEN]). Upgrade before any M-MAPC result of P3 row 2 is reported."""
        out: dict[int, list[LoopClosure]] = {i: [] for i in self.robot_ids}
        if self.k % self.p_slam["s_kf"] == 0:
            for i in self.robot_ids:
                a = self.robots[i]
                for j in self.robot_ids[i + 1:]:
                    b = self.robots[j]
                    if (i, j) not in edges or not (a.alive and b.alive and a.range_ok and b.range_ok):
                        continue
                    if math.hypot(b.x - a.x, b.y - a.y) > self.p_range["r_max"]:
                        continue
                    z = self._relative(b.x - a.x, b.y - a.y, robot.wrap(b.theta - a.theta), a.theta,
                                       self.p_slam["lc_sigma_xy"], self.p_slam["lc_sigma_theta"], self.rng_lc[i])
                    out[i].append(LoopClosure(j, self.k, self.k, z))
                    out[j].append(LoopClosure(i, self.k, self.k, invert(z)))
        return {i: tuple(v) for i, v in out.items()}

    def _observe(self, i: int, tap: GroundTruthTap, odometry: RelativePose,
                 closures: tuple[LoopClosure, ...]) -> Observation:
        s = self.robots[i]
        est = robot.estimate(s, self.p_robot, self.rng_pose[i])
        if s.alive and s.range_ok:
            sc = sensors.scan(self.map, s.x, s.y, s.theta, self.p_range, self.rng_range[i])
            angles, ranges, hits = sc.angles, sc.ranges, sc.hits
        else:
            angles = ranges = np.zeros(0)
            hits = np.zeros(0, dtype=bool)
        dets, links = perception.detect(s, self.objects, self.map, self.stage_model, self.p_perc, self.t,
                                        self.rng_perc[i])
        for n, oid in enumerate(links):
            o = self.objects[oid]
            v = perception.view_quality(math.hypot(o.x - s.x, o.y - s.y),
                                        robot.wrap(math.atan2(o.y - s.y, o.x - s.x) - s.theta), self.p_perc)
            tap.add(i, "detection_link", {"det_index": n, "object_id": oid, "is_real": o.is_real, "view_quality": v})
        for a in (angles, ranges, hits):
            a.setflags(write=False)
        return Observation(i, self.t, self.k, est, angles, ranges, hits, tuple(dets), odometry, closures)

    @staticmethod
    def _tr_record(tr: Transmission) -> dict[str, Any]:
        m = tr.msg
        return _round_tag(m, {"msg_type": m.mtype, "sender": m.sender, "receiver": tr.receiver, "seq": m.seq,
                              "size": m.size, "t_send": m.t_send, "channel_ok": tr.channel_ok, "reason": tr.reason,
                              "t_arrival": tr.t_arrival, "q": tr.q})


def _round_tag(m: Message, record: dict[str, Any]) -> dict[str, Any]:
    """Add the payload's CBBA round tag, if it has one, so M25 can build each round's delivery graph (CL-17 rule 8
    amendment G, R5-118). Other payloads log as before."""
    tag = getattr(m.payload, "round_tag", None)
    return record if tag is None else {**record, "round": tag}
