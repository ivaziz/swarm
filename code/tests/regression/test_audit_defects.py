"""Regression tests for the 2026-11-28 self-audit findings E1-E7 (DECISION_LOG 25).

Each test was written and run against the unfixed code first and failed there (RESEARCH_PROGRESS_LOG records the
red run). Oracles are independent of the implementation formulas: exact rational series, hand-built geometry,
explicit counting.
"""
import math
import tomllib
from fractions import Fraction

import numpy as np
import pytest

from swarmsim import maps, robot
from swarmsim.config import Config, ConfigError
from swarmsim.faults import Fault, FaultError, FaultState
from swarmsim.maps import UrbanMap
from swarmsim.robot import Command, RobotState
from swarmsim.run import REQUIRED_ENTRIES, run_episode
from swarmsim.simulator import Scenario, Simulator, SimulatorError

from ..conftest import ENGINEERING_CONFIG

pytestmark = pytest.mark.gate("P1")


def raw_cfg(**overrides):
    raw = tomllib.loads(ENGINEERING_CONFIG.read_text())
    for path, value in overrides.items():
        node = raw
        for part in path.split(".")[:-1]:
            node = node[part]
        node[path.split(".")[-1]]["value"] = value
    return raw


@pytest.mark.regression("E1")
def test_e1_message_to_receiver_that_dies_in_transit_is_recorded_as_dropped():
    cfg = Config(raw_cfg(**{"EXPERIMENTAL_DESIGN.p_loss": 0.0}))
    s = Simulator(cfg)
    s.reset(3, Scenario("train", 0, (Fault("robot_failure", 0.5, robots=(1,), mode="dead"),)))
    from swarmsim.messages import MapDelta
    from swarmsim.simulator import Outgoing

    records, handed = [], 0
    res = s.step({}, [Outgoing(0, 1, MapDelta((), (), False))])
    records += res.tap.records
    for _ in range(40):  # long enough for any delay of the engineering channel to elapse with near certainty
        res = s.step({}, [])
        records += res.tap.records
        handed += len(res.deliveries[1])
    trans = [p for _, t, p in records if t == "transmission" and p["receiver"] == 1]
    deliv = [p for _, t, p in records if t == "delivery" and p["receiver"] == 1]
    assert len(trans) == 1 and trans[0]["channel_ok"]
    assert len(deliv) == 1 and deliv[0]["outcome"] == "receiver_dead" and handed == 0


@pytest.mark.regression("E1")
def test_e1_episode_delivery_count_matches_messages_handed_to_robots(eng_config):
    sc = Scenario("train", 0, (Fault("robot_failure", 30.0, robots=(1,), mode="dead"),))
    r = run_episode(eng_config, 2, sc)
    handed = len(r.monitor.records("map_merge"))  # B1 merges every delivered MAP message
    assert r.metrics["msgs_delivered"] == handed


@pytest.mark.regression("E2")
def test_e2_controllers_never_receive_the_ground_truth_map(eng_config):
    seen = []

    def spy(*args):
        seen.extend(args)
        from swarmsim.baselines.b1 import B1Controller

        return B1Controller.for_robot(*args)

    run_episode(Config(raw_cfg(**{"EVALUATION_METRICS.T_end": 5.0})), 1, Scenario("train", 0), spy)
    assert seen and not any(isinstance(a, (UrbanMap, Simulator)) for a in seen)
    assert not any(hasattr(a, "occupied") or hasattr(a, "reachable") or hasattr(a, "mu_real") for a in seen)


@pytest.mark.regression("E3")
def test_e3_inject_rejects_malformed_faults(eng_config):
    s = Simulator(eng_config)
    s.reset(1, Scenario("train", 0))
    for bad in (Fault("partition", 0.0, groups=((0,), (1,))),           # robot 2 in no group
                Fault("loss", 0.0, extra_loss=2.0),
                Fault("robot_failure", 0.0, robots=(1,), mode="sleepy"),
                Fault("loss", 5.0, 1.0, extra_loss=0.1)):                # t_end < t_start
        with pytest.raises(SimulatorError):
            s.inject(bad)
    with pytest.raises(FaultError):
        FaultState([Fault("partition", 0.0, groups=((0,), (1,)))]).separated(2, 0, 1.0)


@pytest.mark.regression("E4")
@pytest.mark.parametrize("family", sorted(maps.MAP_FAMILY_SEED_RANGES))
def test_e4_every_street_and_block_band_respects_its_bounds(eng_config, family):
    p = eng_config.group("scenario.map")

    def runs(mask):
        """Run-length encoding of a boolean band pattern: [(value, length), ...]."""
        out, cur, n = [], mask[0], 0
        for v in mask:
            if v == cur:
                n += 1
            else:
                out.append((cur, n))
                cur, n = v, 1
        out.append((cur, n))
        return out

    for index in range(25):
        m = maps.generate_map(family, index, p, 3)
        row_mask = (m.region == maps.STREET).all(axis=1)  # rows that are street across the whole map
        col_mask = (m.region == maps.STREET).all(axis=0)
        for mask in (row_mask, col_mask):
            bands = runs([bool(v) for v in mask])
            assert bands[0][0] and bands[-1][0], "the map starts and ends with a street"
            for is_street, n in bands:
                lo, hi = ((p["street_width_min"], p["street_width_max"]) if is_street
                          else (p["block_size_min"], p["block_size_max"]))
                assert lo <= n <= hi, (family, index, is_street, n)


@pytest.mark.regression("E13")
@pytest.mark.parametrize("family", sorted(maps.MAP_FAMILY_SEED_RANGES))
def test_e13_every_robot_moves_and_never_marks_its_own_cell_occupied(family):
    """Found by validation (DECISION_LOG 25): after the range refinement a hit on the map edge was mapped into the
    robot's own cell, which then blocked every path; the corner robot never moved."""
    cfg = Config(raw_cfg(**{"EVALUATION_METRICS.T_end": 60.0}))
    r = run_episode(cfg, 1, Scenario(family, 0))
    poses = r.monitor.records("pose", ground_truth=True)
    for i in range(3):
        assert sum(p["payload"]["dist"] for p in poses if p["robot"] == i) > 5.0, (family, i)
    for c, (rr, cc) in zip(r.controllers, [(int(p["payload"]["y"]), int(p["payload"]["x"])) for p in poses[-3:]]):
        from swarmsim.baselines.b1 import OCC
        assert c.map.grid[rr, cc] != OCC


@pytest.mark.regression("E14")
def test_e14_calibration_randomness_never_coincides_with_a_run_stream():
    """Second audit: CAL-PSTAGE-1 drew from the run stream 'perception' of robot 0, so a run whose master seed equals a
    calibration seed reused the calibration's random numbers. Calibration must use its own stream namespace."""
    from swarmsim import calibration, streams

    used = []
    real = calibration.StreamFactory

    class Spy(real):
        def generator(self, name, robot=None):
            used.append((name, robot))
            return super().generator(name, robot)

    calibration.StreamFactory = Spy
    try:
        calibration.emulate(GM_SMALL, PERC_SMALL, 10, 0.5, 900001)
    finally:
        calibration.StreamFactory = real
    run_streams = {"map_generation", "target_placement", "sensor_noise", "channel", "failure_injection", "robot_seed",
                   "learner_exploration", "cbba_tiebreak", "perception", "pose_noise"}
    assert used and all(name not in run_streams for name, _ in used)
    assert all(streams.STREAM_TABLE[name][1] is False for name, _ in used)


@pytest.mark.regression("E15")
def test_e15_robot_side_config_holds_no_world_or_emulator_parameters(eng_config):
    """Second audit: the controller factory received the whole configuration, including the emulator's true stage
    means and the map/target generators (an oracle path the E2 test did not see)."""
    seen = []

    def spy(robot_id, geometry, conf):
        seen.append(conf)
        from swarmsim.baselines.b1 import B1Controller

        return B1Controller.for_robot(robot_id, geometry, conf)

    run_episode(Config(raw_cfg(**{"EVALUATION_METRICS.T_end": 2.0})), 1, Scenario("train", 0), spy)
    forbidden = ("scenario.perception.", "scenario.map.", "scenario.targets.", "scenario.channel.",
                 "scenario.calibration.", "scenario.range_sensor.", "EXPERIMENTAL_DESIGN.")
    assert seen and all(not p.startswith(forbidden) for conf in seen for p in conf.entries)
    with pytest.raises(KeyError):
        seen[0]["scenario.perception.mu_real_det"]


@pytest.mark.regression("E5")
def test_e5_unknown_or_misspelt_entries_are_rejected():
    raw = raw_cfg()
    raw["scenario"]["map"]["widht_cells"] = {"value": 99, "source": "R", "procedure": "ENG-0"}
    with pytest.raises(ConfigError, match="unknown entry scenario.map.widht_cells"):
        Config(raw).validate(REQUIRED_ENTRIES, known=REQUIRED_ENTRIES)
    with pytest.raises(ConfigError, match="widht_cells"):
        run_episode(Config(raw), 1, Scenario("train", 0))


GM_SMALL = __import__("swarmsim.perception", fromlist=["GaussianStageModel"]).GaussianStageModel(
    np.ones(4), np.zeros(4), np.ones(4))
PERC_SMALL = {"cam_range": 6.0, "cam_fov": 2.0, "pos_sigma": 0.1, "bearing_sigma": 0.01, "range_bin": 2.0,
              "bearing_bins": 8, "offaxis_degradation": 0.5}

P = {"v_max": 1.0, "omega_max": 10.0, "battery_capacity": 100.0, "e_move": 0.0, "e_turn": 1.0, "e_idle": 0.0,
     "pose_sigma_xy": 0.0, "pose_sigma_theta": 0.0}


def open_map():
    occ = np.zeros((20, 20), dtype=bool)
    return UrbanMap("train", 0, 1.0, occ, np.ones((20, 20), dtype=np.int8), ~occ, ((1, 1),))


@pytest.mark.regression("E6")
@pytest.mark.parametrize("omega,dt", [(8.0, 0.5), (-8.0, 0.5), (10.0, 1.0), (0.4, 0.5)])
def test_e6_turn_energy_is_the_integrated_rotation(omega, dt):
    out = robot.move(RobotState(0, 10.5, 10.5, 0.0, 100.0), Command(0.0, omega), open_map(), P, dt)
    assert out.energy == pytest.approx(abs(omega) * dt, rel=1e-12)  # e_turn = 1: energy equals |ω|·dt


@pytest.mark.regression("E16")
@pytest.mark.parametrize("v,omega,dt", [(1.0, 1.0, 0.5), (0.8, -1.0, 2.0), (1.0, 0.0, 1.0)])
def test_e16_distance_is_the_arc_length_driven(v, omega, dt):
    """Found by independent QA (O-1): Δs was the chord of each sub-step, not the arc driven. For constant (v, ω) without
    collision the arc length is |v|·dt exactly (hand value)."""
    p = dict(P, omega_max=10.0, e_move=1.0, e_turn=0.0, e_idle=0.0)
    out = robot.move(RobotState(0, 10.5, 10.5, 0.0, 100.0), Command(v, omega), open_map(), p, dt)
    assert out.distance == pytest.approx(abs(v) * dt, rel=1e-12) and out.energy == pytest.approx(abs(v) * dt, rel=1e-12)


def _sin(x: Fraction, terms: int = 40) -> Fraction:
    s, t = Fraction(0), x
    for n in range(terms):
        s += t
        t = -t * x * x / ((2 * n + 2) * (2 * n + 3))
    return s


def _cos(x: Fraction, terms: int = 40) -> Fraction:
    s, t = Fraction(0), Fraction(1)
    for n in range(terms):
        s += t
        t = -t * x * x / ((2 * n + 1) * (2 * n + 2))
    return s


@pytest.mark.regression("E7")
@pytest.mark.parametrize("omega", [1e-11, 1e-9, 1e-7, 1e-5, 1e-3, 0.5])
def test_e7_integration_is_accurate_near_zero_turn_rate(omega):
    """Oracle: exact rational Taylor series of the unicycle integral, |error| < 1e-30 for these arguments."""
    th, v, dt = 0.3, 1.0, 0.5
    x, y, _ = robot.integrate(0.0, 0.0, th, v, omega, dt)
    T, W, V, D = Fraction(th), Fraction(omega), Fraction(v), Fraction(dt)
    # v/ω·(sin(θ+ωdt) − sin θ) = v·dt·[cos θ·S1 − sin θ·C1], S1 = sin(ωdt)/(ωdt), C1 = (1 − cos(ωdt))/(ωdt)
    h = W * D
    S1 = _sin(h) / h
    C1 = (1 - _cos(h)) / h
    xe = V * D * (_cos(T) * S1 - _sin(T) * C1)
    ye = V * D * (_sin(T) * S1 + _cos(T) * C1)
    # TESTING_STRATEGY §5.1: k = 12 bounds the operations on the longest path of robot.integrate (ω·dt, ·½, sin h,
    # /h or the 3-term series, θ+h, cos/sin, v·dt, two products, one sum), counting each libm call as one rounding.
    # Σ|terms| ≤ |v·dt| because |sinc| ≤ 1 and |cos|, |sin| ≤ 1.
    k, u = 12, 2.0**-53
    tol = k * u / (1 - k * u) * float(abs(V * D))
    assert abs(x - float(xe)) <= tol and abs(y - float(ye)) <= tol


def test_d9_dead_fault_with_end_time_revives_the_robot(eng_config):
    """D9 (DECISION_LOG 27): a "dead" robot_failure with t_end revives the robot at t_end (intermittent failure)."""
    s = Simulator(eng_config)
    s.reset(4, Scenario("train", 0, (Fault("robot_failure", 1.0, 3.0, robots=(1,), mode="dead"),)))
    alive, xs = {}, {}
    while s.t < 6.0:
        s.step({i: Command(1.0, 0.0) for i in s.robot_ids}, [])
        alive[s.t], xs[s.t] = s.robots[1].alive, s.robots[1].x
    assert any(not a for t, a in alive.items() if 1.0 < t < 3.0)  # dead while the fault is active
    after = sorted(t for t in alive if t > 3.0 + s.dt)
    assert all(alive[t] for t in after)                            # alive again once it has ended
    assert xs[after[-1]] != xs[after[0]]                           # and it moves again
