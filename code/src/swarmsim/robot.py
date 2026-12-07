"""Robot physical model and M04 minimal (PHASE_READINESS tasks 1.6, 1.12; MODULE_SPECIFICATIONS M04).

Differential-drive kinematics in unicycle form: wheel speeds map one-to-one to (v, ω), so the robot is commanded
by (v, ω), clipped to (v_max, ω_max) and integrated exactly over one step of length dt for constant inputs.

Energy model (DECISION_LOG 25, P1, provisional): ΔE = e_move · distance + e_turn · ∫|ω|dt + e_idle · dt. The functional
form is the simplest one that charges travel, turning and time separately. Its coefficients are configuration
entries to be calibrated, not values fixed here. A robot with E ≤ 0 is dead: it stops and stops communicating.

M04 minimal: the pose estimate is ground truth plus zero-mean Gaussian noise from the robot's ``pose_noise``
stream. Battery and health are reported exactly.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np

from .maps import UrbanMap

REQUIRED_ENTRIES = {
    "scenario.robot.v_max": ">0",
    "scenario.robot.omega_max": ">0",
    "scenario.robot.battery_capacity": ">0",
    "scenario.robot.e_move": ">=0",
    "scenario.robot.e_turn": ">=0",
    "scenario.robot.e_idle": ">=0",
    "scenario.robot.pose_sigma_xy": ">=0",
    "scenario.robot.pose_sigma_theta": ">=0",
    "scenario.sim.dt": ">0",
}

_SINC_SERIES_BELOW = 1e-4  # |h| below which sinc(h) uses its Taylor series (truncation error < h^6/5040)


@dataclass(frozen=True)
class Command:
    v: float
    omega: float


@dataclass(frozen=True)
class RobotState:
    robot_id: int
    x: float
    y: float
    theta: float
    battery: float
    alive: bool = True          # False: dead (battery or injected failure): no motion, no communication
    mobile: bool = True         # False: immobile failure, still communicates
    range_ok: bool = True
    camera_ok: bool = True
    odometer: float = 0.0
    collisions: int = 0


def wrap(a: float) -> float:
    return (a + math.pi) % (2 * math.pi) - math.pi


def _sinc(h: float) -> float:
    if abs(h) < _SINC_SERIES_BELOW:
        h2 = h * h
        return 1.0 - h2 / 6.0 + h2 * h2 / 120.0
    return math.sin(h) / h


def integrate(x: float, y: float, theta: float, v: float, omega: float, dt: float) -> tuple[float, float, float]:
    """Exact unicycle integral for constant (v, ω) over dt, in a form without cancellation (E7).

    v/ω·(sin(θ+ωdt) − sin θ) = v·dt·sinc(h)·cos(θ + h) with h = ω·dt/2 (and the matching sine form for y), so the
    straight-line limit ω → 0 is reached continuously, without a threshold switch.
    """
    h = 0.5 * omega * dt
    s = v * dt * _sinc(h)
    return x + s * math.cos(theta + h), y + s * math.sin(theta + h), wrap(theta + omega * dt)


@dataclass(frozen=True)
class StepOutcome:
    state: RobotState
    distance: float
    energy: float
    collided: bool


def move(s: RobotState, cmd: Command, m: UrbanMap, p: dict, dt: float) -> StepOutcome:
    """Apply one command for dt. Motion stops at the last collision-free point of the path (no penetration)."""
    if not (math.isfinite(cmd.v) and math.isfinite(cmd.omega)):
        raise ValueError(f"non-finite command {cmd}")
    if not s.alive:
        return StepOutcome(s, 0.0, 0.0, False)
    v = float(np.clip(cmd.v, -p["v_max"], p["v_max"])) if s.mobile else 0.0
    w = float(np.clip(cmd.omega, -p["omega_max"], p["omega_max"])) if s.mobile else 0.0
    # sub-steps no longer than half a cell, so no occupied cell is skipped
    n = max(1, math.ceil(abs(v) * dt / (0.5 * m.cell_size)))
    x, y, th, dist, rotation, collided = s.x, s.y, s.theta, 0.0, 0.0, False
    for _ in range(n):
        nx, ny, nth = integrate(x, y, th, v, w, dt / n)
        if not m.is_free(nx, ny) or m.corner_blocked(m.to_cell(x, y), m.to_cell(nx, ny)):
            collided = True
            break
        dist += abs(v) * dt / n      # arc length driven, not the chord of the sub-step (E16)
        rotation += abs(w) * dt / n  # integrated |ω|, not the wrapped heading change (E6)
        x, y, th = nx, ny, nth
    energy = p["e_move"] * dist + p["e_turn"] * rotation + p["e_idle"] * dt
    battery = s.battery - energy
    new = replace(s, x=x, y=y, theta=th, battery=battery, odometer=s.odometer + dist,
                  collisions=s.collisions + int(collided), alive=battery > 0)
    return StepOutcome(new, dist, energy, collided)


@dataclass(frozen=True)
class StateEstimate:
    """What M04 publishes to the robot's own modules: never the ground-truth pose."""
    robot_id: int
    x: float
    y: float
    theta: float
    battery: float
    alive: bool
    mobile: bool
    range_ok: bool
    camera_ok: bool


def estimate(s: RobotState, p: dict, rng: np.random.Generator) -> StateEstimate:
    """M04 minimal: ground truth plus noise. Always draws three normals, so the draw count never depends on state."""
    e = rng.standard_normal(3)
    return StateEstimate(s.robot_id, s.x + p["pose_sigma_xy"] * e[0], s.y + p["pose_sigma_xy"] * e[1],
                         wrap(s.theta + p["pose_sigma_theta"] * e[2]), s.battery, s.alive, s.mobile,
                         s.range_ok, s.camera_ok)
