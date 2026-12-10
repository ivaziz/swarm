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
from swarmsim.simulator import ISIMULATOR_VERSION, RelativePose, Scenario, Simulator
from swarmsim.streams import StreamFactory
from swarmsim.units import DIMENSIONLESS, METRES, Quantity

pytestmark = pytest.mark.gate("P3")
LEVEL = 0.05
CONFIG = Path(__file__).resolve().parents[2] / "configs" / "engineering_v0.toml"
# B1, seed 1, family train, index 0, content digest as defined below, computed from the ISimulator 1.0 code and
# configuration exported from d5e0bb5, on CPython 3.14.0, numpy 2.5.5, macOS arm64 (the locked dev venv). The header
# carries the environment block, so the key includes the Python version. The reference-platform value is printed by
# the CI main step "B1 seed 1 content digest of the ISimulator 1.0 code", which runs d5e0bb5's code/ in the container.
B1_SEED1_CONTENT_1_0 = {("Darwin", "arm64", "3.14.0", "2.5.5"):
                        "498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc",
                        # printed by the 1.0 tree (d5e0bb5) in the reference container, CI run 48557059081
                        ("Linux", "x86_64", "3.14.10", "2.5.5"):
                        "117a781d37a939868d3f59b206dd5dba1fff8243a3c8229c2113901403a604c8"}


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


def test_version_constant_is_1_2():
    """Docs-free pin; the §10 table cross-check is code/doc_checks/test_section_10_versions.py (dev job)."""
    assert ISIMULATOR_VERSION == "1.2"


def test_new_entries_are_required_and_known():
    for k in simulator.SLAM_ENTRIES:
        assert k in simulator.REQUIRED_ENTRIES
    raw = raw_config()
    del raw["scenario"]["slam"]["lc_sigma_xy"]
    with pytest.raises(Exception, match="lc_sigma_xy"):
        Simulator(Config(raw))


def test_odometry_is_true_increment_without_drift_and_zero_at_reset():
    sim = Simulator(Config(raw_config(odom_var_rate_xy=0.0, odom_var_rate_theta=0.0)))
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
    q_xy, q_th = 1.25e-3, 1.25e-3  # σ² = q · d_k and q · |Δθ_k| (R5-38 (b))
    sim = Simulator(Config(raw_config(odom_var_rate_xy=q_xy, odom_var_rate_theta=q_th)))
    z_xy, z_th, moved = [], [], 0
    for before, after, res in drive(sim, 400):
        if before is None:
            continue
        for i, o in res.observations.items():
            od, b, a = o.odometry, before[i], after[i]
            ex, ey = to_frame(a.x - b.x, a.y - b.y, b.theta)
            turn = wrap(a.theta - b.theta)
            s_xy = math.sqrt(od.cov_xy.value[0, 0])
            assert od.cov_xy.value[0, 1] == 0.0 and od.cov_theta.value == pytest.approx(q_th * abs(turn))
            assert od.cov_xy.value[0, 0] == pytest.approx(q_xy * math.hypot(a.x - b.x, a.y - b.y))
            if s_xy > 0:
                moved += 1
                z_xy += [(od.dx.value - ex) / s_xy, (od.dy.value - ey) / s_xy]
            if turn != 0:
                z_th.append(wrap(od.dtheta.value - turn) / math.sqrt(q_th * abs(turn)))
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
        assert [lc.peer for lc in o.loop_closures] == sorted(lc.peer for lc in o.loop_closures)
        for lc in o.loop_closures:
            assert lc.peer != i and lc.k_own == lc.k_peer == o.k
            a, b = sim.robots[i], sim.robots[lc.peer]
            ex, ey = to_frame(b.x - a.x, b.y - a.y, a.theta)  # both ends, the higher id's inverse included
            assert lc.pose.dx.value == pytest.approx(ex, abs=1e-12)
            assert lc.pose.dy.value == pytest.approx(ey, abs=1e-12)
            assert lc.pose.dtheta.value == pytest.approx(wrap(b.theta - a.theta), abs=1e-12)

    def peers(edges, i=0):
        return [lc.peer for lc in sim._loop_closures(edges)[i]]
    assert peers(full - {(0, 1)}) == [2]  # link down: no closure with that peer
    assert peers(full - {(0, 1)}, 1) == [2]
    assert all(v == () for v in sim._loop_closures(set()).values())
    far = sim.robots[2]
    sim.robots[2] = replace(far, x=sim.robots[0].x + r_max + 0.5, y=sim.robots[0].y)
    assert peers(full) == [1]  # beyond r_max although the link is up
    sim.robots[2] = replace(far, x=sim.robots[0].x + r_max, y=sim.robots[0].y)
    assert peers(full) == [1, 2]  # boundary is inclusive
    sim.robots[1] = replace(sim.robots[1], range_ok=False)
    assert peers(full) == [2] and peers(full, 1) == []
    sim.robots[1] = replace(sim.robots[1], range_ok=True, alive=False)
    assert peers(full) == [2] and peers(full, 1) == []


def test_closures_only_at_keyframe_steps():
    """Closure rule 1: closures at k ≡ 0 (mod s_kf) only. The depot robots stay put, linked and within r_max."""
    s_kf = 4
    sim = Simulator(Config(raw_config(s_kf=s_kf)))
    res = sim.reset(1, Scenario("train", 0))
    seen = {}
    for _ in range(3 * s_kf):
        seen[res.k] = sum(len(o.loop_closures) for o in res.observations.values())
        res = sim.step({}, [])
    assert {k for k, n in seen.items() if n} == {k for k in seen if k % s_kf == 0} == {0, 4, 8}
    assert all(seen[k] == sim.n * (sim.n - 1) for k in (0, 4, 8))  # every robot, every peer


def test_partition_fault_suppresses_loop_closures():
    sim = Simulator(Config(raw_config()))
    sc = Scenario.from_dict({"family": "train", "index": 0, "faults": [
        {"kind": "partition", "t_start": 0.0, "t_end": 5.0, "groups": [[0], [1, 2]]}]}, 3)
    res = sim.reset(1, sc)
    assert [lc.peer for lc in res.observations[0].loop_closures] == []
    assert [lc.peer for lc in res.observations[1].loop_closures] == [2]
    while sim.t < 5.0 or sim.k % sim.p_slam["s_kf"]:  # first keyframe step after the partition ends
        res = sim.step({}, [])
    assert [lc.peer for lc in res.observations[0].loop_closures] == [1, 2]


@pytest.mark.statistical
def test_loop_closure_noise_is_gaussian_with_configured_sigma():
    """The lower id's measurement only: the higher id's is a function of the same draw (one draw per pair)."""
    s_xy, s_th = 0.05, 0.01
    sim = Simulator(Config(raw_config(lc_sigma_xy=s_xy, lc_sigma_theta=s_th, s_kf=1)))
    z = []
    for _, after, res in drive(sim, 200):
        robots = after or sim.robots
        for i, o in res.observations.items():
            for lc in o.loop_closures:
                if lc.peer < i:
                    continue
                a, b = robots[i], robots[lc.peer]
                ex, ey = to_frame(b.x - a.x, b.y - a.y, a.theta)
                assert lc.pose.cov_xy.value[0, 0] == pytest.approx(s_xy ** 2)
                z += [(lc.pose.dx.value - ex) / s_xy, (lc.pose.dy.value - ey) / s_xy,
                      wrap(lc.pose.dtheta.value - wrap(b.theta - a.theta)) / s_th]
    assert len(z) > 300
    assert stats.kstest(z, stats.norm().cdf).pvalue > LEVEL


def test_one_draw_per_pair_from_the_lower_id_stream():
    """Closure rule 3: one measurement per unordered pair, three draws from the stream of min(i, j); max(i, j)
    receives exactly its inverse. Oracle: a fresh copy of each stream advanced by the expected number of draws."""
    seed = 3
    sim = Simulator(Config(raw_config(s_kf=1)))
    draws = dict.fromkeys(sim.robot_ids, 0)
    n_pairs = 0
    for _, _, res in drive(sim, 60, seed=seed):
        obs = res.observations
        for i, o in obs.items():
            for lc in o.loop_closures:
                if lc.peer < i:
                    continue
                n_pairs += 1
                draws[i] += 3
                back = [m for m in obs[lc.peer].loop_closures if m.peer == i]
                assert len(back) == 1 and back[0].k_own == back[0].k_peer == lc.k_own
                got, want = back[0].pose, simulator.invert(lc.pose)
                assert (got.dx.value, got.dy.value, got.dtheta.value) == (want.dx.value, want.dy.value,
                                                                          want.dtheta.value)
                assert np.array_equal(_full(got), _full(want))
    assert n_pairs > 60 and draws[sim.n - 1] == 0
    for i in sim.robot_ids:
        ref = StreamFactory(seed).generator("loop_closure", i)
        ref.standard_normal(draws[i])
        assert sim.rng_lc[i].bit_generator.state == ref.bit_generator.state, i


def _pose(x, y, th, sig):
    cross = sig[:2, 2:].copy()
    return RelativePose(Quantity(x, METRES), Quantity(y, METRES), Quantity(th, DIMENSIONLESS),
                        Quantity(sig[:2, :2].copy(), METRES ** 2), Quantity(float(sig[2, 2]), DIMENSIONLESS),
                        Quantity(cross, METRES))


def _full(p):
    sig = np.zeros((3, 3))
    sig[:2, :2], sig[:2, 2:], sig[2, 2] = p.cov_xy.value, p.cov_xy_theta.value, p.cov_theta.value
    sig[2:, :2] = sig[:2, 2:].T
    return sig


def test_inverse_covariance_matches_numerical_jacobian():
    """Σ' = J Σ Jᵀ of ``invert`` against a central-difference Jacobian of the inverse mean map, on random poses
    and random full covariances; the inverse of the inverse returns the original mean and covariance."""
    def mean_inv(z):
        c, s = math.cos(z[2]), math.sin(z[2])
        return np.array([-c * z[0] - s * z[1], s * z[0] - c * z[1], -z[2]])  # no wrap: smooth near z
    rng = np.random.default_rng(20261210)
    h = 1e-6
    for _ in range(50):
        z = np.array([rng.uniform(-8, 8), rng.uniform(-8, 8), rng.uniform(-3, 3)])
        a = rng.standard_normal((3, 3))
        sig = a @ a.T + 1e-3 * np.eye(3)
        p = _pose(*z, sig)
        q = simulator.invert(p)
        jac = np.column_stack([(mean_inv(z + h * e) - mean_inv(z - h * e)) / (2 * h) for e in np.eye(3)])
        assert np.allclose(_full(q), jac @ sig @ jac.T, rtol=1e-6, atol=1e-8)
        assert np.allclose([q.dx.value, q.dy.value], mean_inv(z)[:2], atol=1e-12)
        assert q.dtheta.value == pytest.approx(wrap(-z[2]), abs=1e-12)
        assert q.cov_xy.unit == METRES ** 2 and q.cov_xy_theta.unit == METRES and q.cov_theta.unit == DIMENSIONLESS
        r = simulator.invert(q)
        assert np.allclose([r.dx.value, r.dy.value, r.dtheta.value], z, atol=1e-9)
        assert np.allclose(_full(r), sig, rtol=1e-9, atol=1e-12)


def test_new_streams_do_not_shift_existing_observations():
    """Changing only the drift and closure σ changes no scan, estimate or detection (own named streams)."""
    def observed(**slam):
        sim = Simulator(Config(raw_config(**slam)))
        return [[(o.scan_ranges.tobytes(), o.detections, o.estimate) for o in res.observations.values()]
                for _, _, res in drive(sim, 40)]
    assert observed() == observed(odom_var_rate_xy=0.3, odom_var_rate_theta=0.2,lc_sigma_xy=1.0, lc_sigma_theta=0.5)


def test_b1_seed1_log_content_unchanged_when_generator_is_removed(monkeypatch):
    """Platform-independent counterfactual: B1 seed 1 with the 1.1 generator replaced by draw-free stubs (the 1.0
    behaviour) gives the same log content as with it."""
    cfg = Config.load(CONFIG)
    with_gen = content_digest(run_episode(cfg, 1, Scenario("train", 0)).monitor)
    monkeypatch.setattr(Simulator, "_odometry", lambda self, i, prev, d: None)
    monkeypatch.setattr(Simulator, "_loop_closures", lambda self, edges: {i: () for i in self.robot_ids})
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
