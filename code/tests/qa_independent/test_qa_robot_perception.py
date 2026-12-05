"""QA-EN-*, QA-KIN-*, QA-VQ-* (QA_DESIGN §3, §5)."""
import math
from fractions import Fraction as F

import numpy as np
import pytest

from conftest import close, gamma
from swarmsim import maps, robot as rb
from swarmsim.perception import view_quality

DT = 0.5
P = {"v_max": 1.0, "omega_max": 1.0, "battery_capacity": 1000.0, "e_move": 10.0, "e_turn": 2.0, "e_idle": 1.0,
     "pose_sigma_xy": 0.0, "pose_sigma_theta": 0.0}


def open_map(n=30):
    z = np.zeros((n, n), bool)
    return maps.UrbanMap("test", 0, 1.0, z, np.zeros((n, n), int), ~z, ((1, 1),))


def state(theta=0.0, battery=100.0):
    return rb.RobotState(0, 15.5, 15.5, theta, battery)


def energy_exact(ds, w, dt=DT):
    return F(P["e_move"]) * F(ds) + F(P["e_turn"]) * abs(F(w)) * F(dt) + F(P["e_idle"]) * F(dt)


@pytest.mark.parametrize("v", [0.25, 0.5, 1.0])
def test_qa_en_1_straight_move_energy(v):
    out = rb.move(state(), rb.Command(v, 0.0), open_map(), P, DT)
    ds = F(v) * F(DT)
    assert close(out.distance, ds, 4)
    assert close(out.energy, energy_exact(ds, 0), 8)
    assert close(out.state.battery, F(100) - energy_exact(ds, 0), 10, scale=100)


@pytest.mark.parametrize("w", [0.4, -0.4, 1.0, -1.0])
def test_qa_en_2_turn_in_place_costs_integrated_rotation(w):
    out = rb.move(state(), rb.Command(0.0, w), open_map(), P, DT)
    assert out.distance == 0.0
    assert close(out.energy, energy_exact(0, w), 8)
    assert out.energy > P["e_idle"] * DT


def test_qa_en_3_idle_energy():
    out = rb.move(state(), rb.Command(0.0, 0.0), open_map(), P, DT)
    assert close(out.energy, F(P["e_idle"]) * F(DT), 2)
    assert (out.state.x, out.state.y) == (15.5, 15.5)


def test_qa_en_4_dead_robot_does_not_move():
    s = state(battery=1.0)  # one straight step at v=1 costs 5.5 > 1
    s = rb.move(s, rb.Command(1.0, 0.0), open_map(), P, DT).state
    assert s.battery <= 0 and not s.alive
    x, y, th = s.x, s.y, s.theta
    for _ in range(3):
        s = rb.move(s, rb.Command(1.0, 0.5), open_map(), P, DT).state
    assert (s.x, s.y, s.theta) == (x, y, th)


@pytest.mark.parametrize("theta", [0.0, 0.7, -2.1, math.pi / 2])
def test_qa_kin_1_straight_line(theta):
    x, y, th = rb.integrate(1.0, 2.0, theta, 0.8, 0.0, DT)
    assert abs(x - (1.0 + 0.4 * math.cos(theta))) <= gamma(8) * 2
    assert abs(y - (2.0 + 0.4 * math.sin(theta))) <= gamma(8) * 3
    assert abs(rb.wrap(th - theta)) <= gamma(4) * 4


@pytest.mark.parametrize("w", [0.3, -0.9])
def test_qa_kin_2_pure_rotation(w):
    x, y, th = rb.integrate(1.0, 2.0, 3.0, 0.0, w, DT)
    assert (x, y) == (1.0, 2.0)
    assert abs(rb.wrap(th - (3.0 + w * DT))) <= gamma(8) * 4


@pytest.mark.parametrize("v,w", [(1.0, 1.0), (0.5, -0.7), (0.9, 0.05)])
def test_qa_kin_3_heading_and_chord_bound(v, w):
    x, y, th = rb.integrate(0.0, 0.0, 0.3, v, w, DT)
    assert abs(rb.wrap(th - (0.3 + w * DT))) <= gamma(8) * 4
    assert math.hypot(x, y) <= v * DT + gamma(16) * 4


@pytest.mark.parametrize("v,w", [(5.0, 0.0), (0.0, 9.0), (3.0, -3.0), (-5.0, 0.0)])
def test_qa_kin_4_command_limits(v, w):
    s0 = state()
    out = rb.move(s0, rb.Command(v, w), open_map(), P, DT)
    disp = math.hypot(out.state.x - s0.x, out.state.y - s0.y)
    assert disp <= P["v_max"] * DT + gamma(16) * 16
    assert abs(rb.wrap(out.state.theta - s0.theta)) <= P["omega_max"] * DT + gamma(8) * 4


# ---------- P3 view quality ----------
VP = {"cam_range": 6.0, "cam_fov": 2.0943951023931953, "offaxis_degradation": 0.5}


def vq_exact(r, b):
    rc, half, beta = F(VP["cam_range"]), F(VP["cam_fov"]) / 2, F(VP["offaxis_degradation"])
    return max(F(0), 1 - F(r) / rc) * (1 - beta * abs(F(b)) / half)


@pytest.mark.parametrize("r,b", [(0.0, 0.0), (3.0, 0.0), (6.0, 0.0), (12.0, 0.0),
                                 (3.0, 2.0943951023931953 / 4), (0.0, 2.0943951023931953 / 2),
                                 (3.0, -2.0943951023931953 / 4), (1.5, 0.3)])
def test_qa_vq_1_hand_values(r, b):
    got = view_quality(r, b, VP)
    assert close(got, vq_exact(r, b), 8, scale=1.0)


def test_qa_vq_1_named_hand_values():
    assert view_quality(0.0, 0.0, VP) == 1.0
    assert close(view_quality(3.0, 0.0, VP), F(1, 2), 4, 1)
    assert view_quality(6.0, 0.0, VP) == 0.0 and view_quality(12.0, 0.0, VP) == 0.0
    assert close(view_quality(3.0, VP["cam_fov"] / 4, VP), F(1, 2) * F(3, 4), 8, 1)
    assert close(view_quality(0.0, VP["cam_fov"] / 2, VP), F(1, 2), 8, 1)


def test_qa_vq_2_range_property():
    for r in np.linspace(0, 10, 41):
        for b in np.linspace(-VP["cam_fov"] / 2, VP["cam_fov"] / 2, 21):
            v = view_quality(float(r), float(b), VP)
            assert 0.0 <= v <= 1.0
            assert v == view_quality(float(r), float(-b), VP)
