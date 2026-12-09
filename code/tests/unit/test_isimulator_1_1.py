"""ISimulator 1.1: odometry increments and inter-robot loop closures (CL-16, DECISION_LOG 72; P3_BRIEFS §3).

Oracles: the true robot-frame increment and relative pose are recomputed here from the simulator's ground-truth
state with plain trigonometry (independent of ``Simulator._relative``); the noise is checked against N(0, 1) after
normalising by the configured σ (statistical, level 0.05); the B1 seed-1 log content is compared with the value
recorded from ISimulator 1.0 code at d5e0bb5.
"""
import hashlib
import json
import math
import platform
import re
import tomllib
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from scipy import stats

from swarmsim import simulator
from swarmsim.config import Config
from swarmsim.robot import Command, wrap
from swarmsim.run import run_episode
from swarmsim.simulator import ISIMULATOR_VERSION, Scenario, Simulator
from swarmsim.units import DIMENSIONLESS, METRES

pytestmark = pytest.mark.gate("P3")
LEVEL = 0.05
CONFIG = Path(__file__).resolve().parents[2] / "configs" / "engineering_v0.toml"
INTERFACES = Path(__file__).resolve().parents[3] / "implementation" / "SOFTWARE_INTERFACES.md"
# B1, seed 1, family train, index 0, content digest as defined below, computed from the ISimulator 1.0 code and
# configuration exported from d5e0bb5, on CPython 3.14.0, numpy 2.5.5, macOS arm64 (the locked dev venv). The header
# carries the environment block, so the key includes the Python version.
B1_SEED1_CONTENT_1_0 = {("Darwin", "arm64", "3.14.0", "2.5.5"):
                        "498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc"}


def raw_config(**slam):
    raw = tomllib.loads(CONFIG.read_text())
    for k, v in slam.items():
        raw["scenario"]["slam"][k]["value"] = v
    return raw


def content_digest(mon):
    """Content digest (DECISION_LOG 74 (b)): the full log digest with the provenance fields run_id, config_hash and
    code_version removed from the header and from every record, which change with any config or source edit."""
    h = hashlib.sha256()
    for line in [json.dumps(mon.header), *mon.main, "--ground-truth--", *mon.ground_truth]:
        if line.startswith("{"):
            d = json.loads(line)
            for k in ("run_id", "config_hash", "code_version"):
                d.pop(k, None)
            line = json.dumps(d, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        h.update(line.encode())
        h.update(b"\n")
    return h.hexdigest()


def to_frame(wx, wy, theta):
    return wx * math.cos(theta) + wy * math.sin(theta), -wx * math.sin(theta) + wy * math.cos(theta)


def drive(sim, steps, seed=3):
    """Alternate turning in place and driving straight (a blocked arc would stop both); yield (state before, state
    after, step result) per step, starting with (None, None, reset result)."""
    res = sim.reset(seed, Scenario("train", 0))
    yield None, None, res
    for k in range(steps):
        before = list(sim.robots)
        cmds = {i: Command(0.0, 0.9 * math.cos(0.37 * k + i)) if k % 2 else Command(0.4 + 0.3 * math.sin(0.1 * k + i), 0.0)
                for i in sim.robot_ids}
        res = sim.step(cmds, [])
        yield before, list(sim.robots), res


def test_version_constant_matches_section_10_table():
    if not INTERFACES.exists():
        pytest.skip("design documents are not in this tree (reference container copies code/ only)")
    row = re.search(r"^\| ISimulator \| ([0-9.]+) \|.*`ISIMULATOR_VERSION = \"([0-9.]+)\"`", INTERFACES.read_text(),
                    re.M)
    assert row and row.group(1) == row.group(2) == ISIMULATOR_VERSION == "1.1"


def test_new_entries_are_required_and_known():
    for k in simulator.SLAM_ENTRIES:
        assert k in simulator.REQUIRED_ENTRIES
    raw = raw_config()
    del raw["scenario"]["slam"]["lc_sigma_xy"]
    with pytest.raises(Exception, match="lc_sigma_xy"):
        Simulator(Config(raw))


def test_odometry_is_true_increment_without_drift_and_zero_at_reset():
    sim = Simulator(Config(raw_config(odom_drift_xy=0.0, odom_drift_theta=0.0)))
    for before, after, res in drive(sim, 60):
        for i, o in res.observations.items():
            od = o.odometry
            assert od.dx.unit == od.dy.unit == METRES and od.dtheta.unit == DIMENSIONLESS
            assert od.cov_xy.unit == METRES ** 2 and od.cov_theta.unit == DIMENSIONLESS
            if before is None:
                assert od.dx.value == od.dy.value == od.dtheta.value == 0.0
                continue
            ex, ey = to_frame(after[i].x - before[i].x, after[i].y - before[i].y, before[i].theta)
            assert od.dx.value == pytest.approx(ex, abs=1e-12) and od.dy.value == pytest.approx(ey, abs=1e-12)
            assert od.dtheta.value == pytest.approx(wrap(after[i].theta - before[i].theta), abs=1e-12)


@pytest.mark.statistical
def test_odometry_noise_is_gaussian_with_configured_sigma():
    k_xy, k_th = 0.05, 0.05
    sim = Simulator(Config(raw_config(odom_drift_xy=k_xy, odom_drift_theta=k_th)))
    z_xy, z_th, moved = [], [], 0
    for before, after, res in drive(sim, 400):
        if before is None:
            continue
        for i, o in res.observations.items():
            od, b, a = o.odometry, before[i], after[i]
            ex, ey = to_frame(a.x - b.x, a.y - b.y, b.theta)
            turn = wrap(a.theta - b.theta)
            s_xy = math.sqrt(od.cov_xy.value[0, 0])
            assert od.cov_xy.value[0, 1] == 0.0 and od.cov_theta.value == pytest.approx((k_th * turn) ** 2)
            if s_xy > 0:
                moved += 1
                z_xy += [(od.dx.value - ex) / s_xy, (od.dy.value - ey) / s_xy]
            if turn != 0:
                z_th.append(wrap(od.dtheta.value - turn) / (k_th * abs(turn)))
    assert moved > 300
    assert stats.kstest(z_xy, stats.norm().cdf).pvalue > LEVEL
    assert stats.kstest(z_th, stats.norm().cdf).pvalue > LEVEL


def test_loop_closure_gating_and_ownership():
    sim = Simulator(Config(raw_config(lc_sigma_xy=0.0, lc_sigma_theta=0.0)))
    res = sim.reset(1, Scenario("train", 0))
    r_max = sim.p_range["r_max"]
    full = {(i, j) for i in sim.robot_ids for j in sim.robot_ids if i < j}
    # depot robots are two cells apart: within r_max, link up
    assert all(len(o.loop_closures) == sim.n - 1 for o in res.observations.values())
    for i, o in res.observations.items():
        for lc in o.loop_closures:
            assert lc.peer != i and lc.k_own == lc.k_peer == o.k
            a, b = sim.robots[i], sim.robots[lc.peer]
            ex, ey = to_frame(b.x - a.x, b.y - a.y, a.theta)
            assert lc.pose.dx.value == pytest.approx(ex, abs=1e-12)
            assert lc.pose.dy.value == pytest.approx(ey, abs=1e-12)
            assert lc.pose.dtheta.value == pytest.approx(wrap(b.theta - a.theta), abs=1e-12)
    assert sim._loop_closures(0, full - {(0, 1)})[0].peer == 2  # link down: no closure with that peer
    assert sim._loop_closures(0, set()) == ()
    far = sim.robots[2]
    sim.robots[2] = replace(far, x=sim.robots[0].x + r_max + 0.5, y=sim.robots[0].y)
    assert [lc.peer for lc in sim._loop_closures(0, full)] == [1]  # beyond r_max although the link is up
    sim.robots[2] = replace(far, x=sim.robots[0].x + r_max, y=sim.robots[0].y)
    assert [lc.peer for lc in sim._loop_closures(0, full)] == [1, 2]  # boundary is inclusive
    sim.robots[1] = replace(sim.robots[1], range_ok=False)
    assert [lc.peer for lc in sim._loop_closures(0, full)] == [2]
    sim.robots[1] = replace(sim.robots[1], range_ok=True, alive=False)
    assert [lc.peer for lc in sim._loop_closures(0, full)] == [2]


def test_partition_fault_suppresses_loop_closures():
    sim = Simulator(Config(raw_config()))
    sc = Scenario.from_dict({"family": "train", "index": 0, "faults": [
        {"kind": "partition", "t_start": 0.0, "t_end": 5.0, "groups": [[0], [1, 2]]}]}, 3)
    res = sim.reset(1, sc)
    assert [lc.peer for lc in res.observations[0].loop_closures] == []
    assert [lc.peer for lc in res.observations[1].loop_closures] == [2]
    while sim.t < 5.0:
        res = sim.step({}, [])
    assert [lc.peer for lc in res.observations[0].loop_closures] == [1, 2]


@pytest.mark.statistical
def test_loop_closure_noise_is_gaussian_with_configured_sigma():
    s_xy, s_th = 0.05, 0.01
    sim = Simulator(Config(raw_config(lc_sigma_xy=s_xy, lc_sigma_theta=s_th)))
    z = []
    for _, after, res in drive(sim, 200):
        robots = after or sim.robots
        for i, o in res.observations.items():
            for lc in o.loop_closures:
                a, b = robots[i], robots[lc.peer]
                ex, ey = to_frame(b.x - a.x, b.y - a.y, a.theta)
                assert lc.pose.cov_xy.value[0, 0] == pytest.approx(s_xy ** 2)
                z += [(lc.pose.dx.value - ex) / s_xy, (lc.pose.dy.value - ey) / s_xy,
                      wrap(lc.pose.dtheta.value - wrap(b.theta - a.theta)) / s_th]
    assert len(z) > 300
    assert stats.kstest(z, stats.norm().cdf).pvalue > LEVEL


def test_new_streams_do_not_shift_existing_observations():
    """Changing only the drift and closure σ changes no scan, estimate or detection (own named streams)."""
    def observed(**slam):
        sim = Simulator(Config(raw_config(**slam)))
        return [[(o.scan_ranges.tobytes(), o.detections, o.estimate) for o in res.observations.values()]
                for _, _, res in drive(sim, 40)]
    assert observed() == observed(odom_drift_xy=0.3, odom_drift_theta=0.2, lc_sigma_xy=1.0, lc_sigma_theta=0.5)


def test_b1_seed1_log_content_unchanged_when_generator_is_removed(monkeypatch):
    """Platform-independent counterfactual: B1 seed 1 with the 1.1 generator replaced by draw-free stubs (the 1.0
    behaviour) gives the same log content as with it."""
    cfg = Config.load(CONFIG)
    with_gen = content_digest(run_episode(cfg, 1, Scenario("train", 0)).monitor)
    monkeypatch.setattr(Simulator, "_odometry", lambda self, i, prev, d: None)
    monkeypatch.setattr(Simulator, "_loop_closures", lambda self, i, edges: ())
    assert content_digest(run_episode(cfg, 1, Scenario("train", 0)).monitor) == with_gen


def test_b1_seed1_log_content_equals_recorded_1_0_value():
    """CL-16 hypothesis (D-8 change note I3; DECISION_LOG 74 (b)). Only the content digest is compared: the full
    digest also covers run_id, config_hash and code_version, which change with any edit."""
    key = (platform.system(), platform.machine(), platform.python_version(), np.__version__)
    if key not in B1_SEED1_CONTENT_1_0:
        pytest.skip(f"1.0 value recorded only for {sorted(B1_SEED1_CONTENT_1_0)}; this platform is {key}")
    r = run_episode(Config.load(CONFIG), 1, Scenario("train", 0))
    print(f"B1 seed 1 content digest {content_digest(r.monitor)} (1.0: {B1_SEED1_CONTENT_1_0[key]}); "
          f"full digest {r.digest}")
    assert content_digest(r.monitor) == B1_SEED1_CONTENT_1_0[key]
