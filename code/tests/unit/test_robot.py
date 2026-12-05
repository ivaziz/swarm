"""Kinematics, energy model and M04 minimal (tasks 1.6, 1.12). Tolerances: TESTING_STRATEGY §5.1."""
import math

import numpy as np
import pytest
from scipy import stats

from swarmsim.maps import UrbanMap
from swarmsim.robot import Command, RobotState, estimate, integrate, move, wrap
from swarmsim.streams import StreamFactory

pytestmark = pytest.mark.gate("P1")
U = 2**-53


def gamma(k):
    return k * U / (1 - k * U)


def open_map(h=40, w=40, cell=1.0, wall_col=None):
    occ = np.zeros((h, w), dtype=bool)
    occ[0, :] = occ[-1, :] = occ[:, 0] = occ[:, -1] = True
    if wall_col is not None:
        occ[:, wall_col] = True
    return UrbanMap("train", 0, cell, occ, np.ones((h, w), dtype=np.int8), ~occ, ((5, 5),))


P = {"v_max": 1.0, "omega_max": 1.0, "battery_capacity": 100.0, "e_move": 2.0, "e_turn": 0.5, "e_idle": 0.25,
     "pose_sigma_xy": 0.1, "pose_sigma_theta": 0.02}


def test_straight_line_exact():
    x, y, th = integrate(1.0, 2.0, 0.0, 0.5, 0.0, 2.0)
    assert (x, y, th) == (2.0, 2.0, 0.0)


def test_arc_closed_form_and_full_circle():
    """Reference: the textbook form v/ω·sin(ωt), v/ω·(1 − cos ωt) at θ = 0, itself evaluated in float with k = 4
    (ω·t, sin or 1−cos, v/ω, product). The implementation path has k = 12 (see the E7 regression test). Both bounds
    scale with Σ|terms| ≤ v·t = 1 (|sinc|, |cos|, |sin| ≤ 1)."""
    v, w = 0.5, 0.25
    x, y, th = integrate(0.0, 0.0, 0.0, v, w, 2.0)
    tol = gamma(12) + gamma(4)
    assert abs(x - (v / w) * math.sin(0.5)) <= tol and abs(y - (v / w) * (1 - math.cos(0.5))) <= tol
    t_full = 2 * math.pi / w
    xf, yf, _ = integrate(0.0, 0.0, 0.0, v, w, t_full)
    tol_full = gamma(12) * v * t_full  # exact value 0; Σ|terms| ≤ v·t
    assert abs(xf) <= tol_full and abs(yf) <= tol_full


def test_command_limits_and_energy_formula():
    s = RobotState(0, 10.5, 10.5, 0.0, 100.0)
    out = move(s, Command(5.0, 0.0), open_map(), P, 1.0)
    assert out.distance == pytest.approx(1.0, abs=1e-12)  # clipped to v_max
    assert out.energy == 2.0 * out.distance + 0.5 * 0.0 + 0.25 * 1.0
    turn = move(s, Command(0.0, 9.0), open_map(), P, 0.5)
    assert turn.state.theta == pytest.approx(0.5) and turn.energy == pytest.approx(0.5 * 0.5 + 0.25 * 0.5)


def test_collision_stops_before_obstacle():
    s = RobotState(0, 10.5, 10.5, 0.0, 100.0)
    out = move(s, Command(1.0, 0.0), open_map(wall_col=12), P, 5.0)
    assert out.collided and out.state.x < 12.0 and out.state.collisions == 1
    assert out.distance == pytest.approx(out.state.x - 10.5)


def test_battery_death_and_failure_modes():
    s = RobotState(0, 10.5, 10.5, 0.0, 0.1)
    dead = move(s, Command(1.0, 0.0), open_map(), P, 1.0).state
    assert not dead.alive and dead.battery <= 0
    assert move(dead, Command(1.0, 0.0), open_map(), P, 1.0).distance == 0.0
    imm = move(RobotState(0, 10.5, 10.5, 0.0, 100.0, mobile=False), Command(1.0, 1.0), open_map(), P, 1.0)
    assert imm.distance == 0.0 and imm.state.theta == 0.0 and imm.energy == 0.25


def test_bad_command():
    with pytest.raises(ValueError):
        move(RobotState(0, 10.5, 10.5, 0.0, 1.0), Command(math.nan, 0.0), open_map(), P, 1.0)


def test_wrap():
    assert wrap(math.pi + 0.1) == pytest.approx(-math.pi + 0.1) and wrap(-0.2) == pytest.approx(-0.2)


@pytest.mark.statistical
def test_m04_noise_distribution():
    rng = StreamFactory(3).generator("pose_noise", 0)
    s = RobotState(0, 5.0, 6.0, 0.3, 50.0)
    est = [estimate(s, P, rng) for _ in range(2000)]
    dx = np.array([e.x - 5.0 for e in est]) / P["pose_sigma_xy"]
    dth = np.array([wrap(e.theta - 0.3) for e in est]) / P["pose_sigma_theta"]
    assert stats.kstest(dx, "norm").pvalue > 0.05 and stats.kstest(dth, "norm").pvalue > 0.05
    assert all(e.battery == 50.0 and e.alive for e in est)
