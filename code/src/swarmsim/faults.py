"""Fault injector and fault-schedule format (PHASE_READINESS task 1.9; TESTING_STRATEGY §4).

A schedule is a list of faults. Each fault is a table::

    {kind = "robot_failure", t_start = 30.0, robots = [1], mode = "dead"}          # or mode = "immobile"
    {kind = "partition", t_start = 10.0, t_end = 40.0, groups = [[0], [1, 2]]}     # groups cover all robots
    {kind = "loss", t_start = 0.0, t_end = 20.0, extra_loss = 0.5}                 # robots = [...] optional
    {kind = "sensor_fault", t_start = 5.0, robots = [2], sensor = "camera"}        # or sensor = "range"

``t_end`` absent means permanent. A dead robot neither moves nor communicates; an immobile robot communicates.
A fault with ``t_end`` ends there, also a "dead" one: the simulator recomputes the health flags every step from the
active faults, so the robot revives at ``t_end`` (if its battery is not empty), moves and communicates again, and its
controller resumes with the map and path it held before. This is the intermittent failure of the failure study
(FAILURE_RECOVERY; ABLATION_STUDIES); D9, DECISION_LOG 27.
Faults are scheduled, not random: the ``failure_injection`` stream is reserved for random fault processes of
later phases (p_fault, P5) and is not drawn from in P1.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

KINDS = ("robot_failure", "partition", "loss", "sensor_fault")


class FaultError(ValueError):
    pass


@dataclass(frozen=True)
class Fault:
    kind: str
    t_start: float
    t_end: float = math.inf
    robots: tuple[int, ...] = ()            # empty for "loss" means every link
    groups: tuple[tuple[int, ...], ...] = ()
    mode: str = ""
    sensor: str = ""
    extra_loss: float = 0.0

    def active(self, t: float) -> bool:
        return self.t_start <= t < self.t_end


def parse_fault(d: dict, n_robots: int) -> Fault:
    allowed = {"kind", "t_start", "t_end", "robots", "groups", "mode", "sensor", "extra_loss"}
    if not isinstance(d, dict) or set(d) - allowed:
        raise FaultError(f"fault must be a table with keys from {sorted(allowed)}, got {d!r}")
    kind = d.get("kind")
    if kind not in KINDS:
        raise FaultError(f"unknown fault kind {kind!r}")
    t0, t1 = d.get("t_start"), d.get("t_end", math.inf)
    for name, v in (("t_start", t0), ("t_end", t1)):
        if not isinstance(v, (int, float)) or isinstance(v, bool) or v != v:
            raise FaultError(f"{name} must be a number")
    if t0 < 0 or t1 <= t0:
        raise FaultError(f"need 0 <= t_start < t_end, got {t0}, {t1}")
    robots = tuple(d.get("robots", ()))
    if any(not isinstance(r, int) or not 0 <= r < n_robots for r in robots) or len(set(robots)) != len(robots):
        raise FaultError(f"robots must be distinct ids in [0, {n_robots}), got {robots}")
    f = dict(kind=kind, t_start=float(t0), t_end=float(t1), robots=tuple(sorted(robots)))
    if kind == "robot_failure":
        if d.get("mode") not in ("dead", "immobile") or not robots:
            raise FaultError("robot_failure needs robots and mode 'dead' or 'immobile'")
        f["mode"] = d["mode"]
    elif kind == "sensor_fault":
        if d.get("sensor") not in ("range", "camera") or not robots:
            raise FaultError("sensor_fault needs robots and sensor 'range' or 'camera'")
        f["sensor"] = d["sensor"]
    elif kind == "loss":
        p = d.get("extra_loss")
        if not isinstance(p, (int, float)) or isinstance(p, bool) or not 0 <= p <= 1:
            raise FaultError("loss needs extra_loss in [0, 1]")
        f["extra_loss"] = float(p)
    else:
        groups = tuple(tuple(sorted(g)) for g in d.get("groups", ()))
        members = sorted(r for g in groups for r in g)
        if members != list(range(n_robots)) or any(not g for g in groups) or len(groups) < 2:
            raise FaultError(f"partition groups must split all {n_robots} robots into >= 2 non-empty groups")
        f["groups"] = tuple(sorted(groups))
    return Fault(**f)


def validate_fault(f: Fault, n_robots: int) -> Fault:
    """Validate a Fault object by the same rules as the schedule format (used by ISimulator.inject, E3)."""
    if not isinstance(f, Fault):
        raise FaultError(f"expected a Fault, got {type(f).__name__}")
    d = {"kind": f.kind, "t_start": f.t_start, "t_end": f.t_end, "robots": list(f.robots)}
    if f.kind == "robot_failure":
        d["mode"] = f.mode
    elif f.kind == "sensor_fault":
        d["sensor"] = f.sensor
    elif f.kind == "loss":
        d["extra_loss"] = f.extra_loss
    elif f.kind == "partition":
        d["groups"] = [list(g) for g in f.groups]
    return parse_fault(d, n_robots)


def parse_schedule(items: list, n_robots: int) -> tuple[Fault, ...]:
    faults = [parse_fault(d, n_robots) for d in items]
    return tuple(sorted(faults, key=lambda f: (f.t_start, KINDS.index(f.kind), f.robots, f.groups)))


@dataclass
class FaultState:
    """Faults active at the current time. Scheduled faults plus faults injected at run time (ISimulator.inject)."""
    faults: list[Fault] = field(default_factory=list)

    def add(self, f: Fault) -> None:
        self.faults.append(f)

    def active(self, t: float) -> list[Fault]:
        return [f for f in self.faults if f.active(t)]

    def separated(self, i: int, j: int, t: float) -> bool:
        for f in self.active(t):
            if f.kind == "partition":
                gi = next((k for k, g in enumerate(f.groups) if i in g), None)
                if gi is None:
                    raise FaultError(f"robot {i} is in no group of an active partition; validate faults first")
                if j not in f.groups[gi]:
                    return True
        return False

    def extra_loss(self, i: int, j: int, t: float) -> float:
        keep = 1.0
        for f in self.active(t):
            if f.kind == "loss" and (not f.robots or i in f.robots or j in f.robots):
                keep *= 1.0 - f.extra_loss
        return 1.0 - keep
