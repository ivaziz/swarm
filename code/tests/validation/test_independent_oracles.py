"""Validation against oracles that do not restate the implementation (DECISION_LOG 25, section 6 of the task).

Each test names its oracle: exact geometry, exact rational arithmetic, hand-derived integrals, theory-based
statistical bounds, or invariants over many seeds and all map families. These are still tests written by the same
agent that wrote the code; they are not independent QA (PROJECT_ROADMAP §5).
"""
import math
import os
import tomllib
from fractions import Fraction

import numpy as np
import pytest
from scipy import stats

from swarmsim import calibration, maps, sensors
from swarmsim.calibration import BinnedStageModel, emulate, fit_binned, reliability
from swarmsim.config import Config
from swarmsim.faults import Fault
from swarmsim.perception import STAGES, GaussianStageModel, view_quality
from swarmsim.run import run_episode
from swarmsim.simulator import Scenario
from swarmsim.streams import StreamFactory

from ..conftest import ENGINEERING_CONFIG

pytestmark = pytest.mark.gate("P1")
LEVEL = 0.05
U = 2.0**-53


def gamma(k: int) -> float:
    return k * U / (1 - k * U)


def wall_map(col: int = 20, n: int = 40) -> maps.UrbanMap:
    occ = np.zeros((n, n), dtype=bool)
    occ[:, col] = True
    return maps.UrbanMap("train", 0, 1.0, occ, np.ones((n, n), dtype=np.int8), ~occ, ((1, 1),))


# ---------------- exact geometry ----------------

@pytest.mark.parametrize("angle", np.linspace(-1.2, 1.2, 25))
def test_range_matches_exact_geometry(angle):
    """Oracle: from (10.5, 20.5) the beam meets the plane x = 20 after 9.5 / cos(angle), or first leaves the 40-cell
    map (out of bounds counts as occupied) at y = 40 or y = 0; the exact range is the nearer of the two."""
    true, hit = sensors.cast(wall_map(), 10.5, 20.5, np.array([angle]), 30.0)
    to_wall = 9.5 / math.cos(angle)
    to_edge = (40 - 20.5) / math.sin(angle) if angle > 0 else (20.5 / -math.sin(angle) if angle < 0 else math.inf)
    exact = min(to_wall, to_edge)
    bound = sensors.RAY_STEP_CELLS / 2**sensors.BISECTION_STEPS + gamma(8) * exact
    assert hit[0] and abs(true[0] - exact) <= bound


# ---------------- exact rational arithmetic (TESTING_STRATEGY §5.1, E11) ----------------

@pytest.mark.label("MAV-2a")
def test_mav2a_matches_exact_rational_value():
    """Oracle: the MAV-2a closed form evaluated in exact rational arithmetic from the same float inputs.
    k = 11 operations on the longest path: per stage μ₁−μ₀, σ², division, μ₁+μ₀, ·½ (exact), s−m, product (7);
    a 4-term sum (3); the c_LLR product (1). Σ|terms| is the sum of the absolute stage terms (§5.1)."""
    gm = GaussianStageModel(np.array([1.0, 0.8, 0.8, 0.6]), np.array([0.1, -0.2, 0.0, 0.05]),
                            np.array([1.0, 0.5, 1.2, 0.9]))
    rng = StreamFactory(21).generator("perception", 0)
    for _ in range(300):
        s = rng.normal(size=4) * 3
        c = float(rng.uniform(0.1, 1.0))
        terms = [Fraction(c) * (Fraction(a) - Fraction(b)) / Fraction(sg) ** 2
                 * (Fraction(x) - (Fraction(a) + Fraction(b)) / 2)
                 for a, b, sg, x in zip(gm.mu_real, gm.mu_decoy, gm.sigma, s)]
        exact = sum(terms)
        assert abs(Fraction(gm.llr(s, c)) - exact) <= Fraction(gamma(11)) * sum(abs(t) for t in terms)


# ---------------- hand-derived values of the P3 view quality ----------------

def test_view_quality_hand_values():
    p = {"cam_range": 6.0, "cam_fov": math.pi / 2, "offaxis_degradation": 0.5}
    assert view_quality(0.0, 0.0, p) == 1.0
    assert view_quality(6.0, 0.0, p) == 0.0 and view_quality(9.0, 0.0, p) == 0.0
    assert view_quality(3.0, 0.0, p) == 0.5
    assert view_quality(0.0, math.pi / 4, p) == 0.5  # image edge, β_off = 0.5
    assert view_quality(3.0, -math.pi / 8, p) == pytest.approx(0.5 * 0.75)


# ---------------- calibration: hand-derived bin expectations ----------------

def test_calibrated_bin_means_match_the_analytic_expectation():
    """Oracle: with noise-free measurement, a bin covering r ∈ [r0, r1), b ∈ [b0, b1] has
    E[v] = (1 − (r0 + r1)/(2 r_cam)) · (1 − β · E|b| / (φ/2)) because r and b are independent and uniform;
    E[μ_real-stage] = μ₀ + Δ·E[v]. The fitted mean must lie within 4 standard errors (two-sided)."""
    p = {"cam_range": 6.0, "cam_fov": 2.0943951023931953, "pos_sigma": 0.0, "bearing_sigma": 0.0, "range_bin": 2.0,
         "bearing_bins": 8, "offaxis_degradation": 0.5}
    gm = GaussianStageModel(np.array([1.0, 0.8, 0.8, 0.6]), np.zeros(4), np.ones(4))
    data = emulate(gm, p, 40000, 0.5, 777)
    binned, counts = fit_binned(data, 30)
    half = p["cam_fov"] / 2
    width = 2 * math.pi / p["bearing_bins"]
    checked = 0
    for (rb, bb), (mu1, mu0, sig) in binned.bins.items():
        r0, r1 = rb * 2.0, (rb + 1) * 2.0
        b0, b1 = max(-half, bb * width - math.pi), min(half, (bb + 1) * width - math.pi)
        if b1 <= b0:
            continue
        # E|b| for b uniform on [b0, b1]
        e_abs = ((b1 * abs(b1) - b0 * abs(b0)) / 2) / (b1 - b0)
        ev = (1 - (r0 + r1) / (2 * 6.0)) * (1 - 0.5 * e_abs / half)
        n_real = counts[(rb, bb)][0]
        se = np.sqrt(1.0 + (gm.mu_real - gm.mu_decoy) ** 2 * 0.25) / math.sqrt(n_real)  # generous: Var(v) ≤ 1/4
        assert np.all(np.abs(mu1 - (gm.mu_decoy + (gm.mu_real - gm.mu_decoy) * ev)) <= 4 * se), (rb, bb)
        assert np.all(np.abs(mu0) <= 4 / math.sqrt(counts[(rb, bb)][1]))
        checked += 1
    assert checked >= 6


@pytest.mark.statistical
def test_reliability_of_calibrated_probabilities_on_fresh_data(eng_config):
    """MAV §3 'predicted probabilities match observed frequencies', on data used by neither fit (seed 900003);
    negative control: a twice-overconfident LLR must be flagged."""
    p_perc, p_cal = eng_config.group("scenario.perception"), eng_config.group("scenario.calibration")
    gm = GaussianStageModel.from_params(p_perc)
    binned = BinnedStageModel.from_rows(eng_config["MULTI_AGENT_VERIFICATION.p_stage"])
    c = eng_config["MULTI_AGENT_VERIFICATION.c_LLR"]
    fresh = emulate(gm, p_perc, 20000, p_cal["prior_real"], 900003)
    prior = math.log(p_cal["prior_real"] / (1 - p_cal["prior_real"]))
    llr = np.array([binned.llr(d.scores, d.vbin, c) for d in fresh])
    y = np.array([d.is_real for d in fresh])
    assert reliability(1 / (1 + np.exp(-(prior + llr))), y).pvalue > LEVEL
    assert reliability(1 / (1 + np.exp(-(prior + 2 * llr))), y).pvalue < LEVEL


REFERENCE_PLATFORM = os.environ.get("SWARMSIM_REFERENCE_PLATFORM") == "1"  # set only in code/Dockerfile
OFF_REFERENCE_RTOL = 1e-12  # stated tolerance of ENVIRONMENT_PLAN §5.3 for platforms other than the reference


def test_stored_calibration_entries_are_reproducible_from_their_procedure(eng_config):
    """The P entries p_stage and c_LLR are the frozen output of CAL-PSTAGE-1 / CAL-CLLR-1 on the reference platform
    (ERROR_CONFIG_LOGGING §3.2, ENVIRONMENT_PLAN §5.3): equal bit for bit there. Elsewhere (ENVIRONMENT_PLAN §6, dev
    job) the procedure must reproduce itself bit for bit, bins and counts must be equal, and the values must agree
    with the frozen ones within OFF_REFERENCE_RTOL."""
    p_perc = eng_config.group("scenario.perception")

    def procedure():
        rows, c, _ = calibration.calibrate(GaussianStageModel.from_params(p_perc), p_perc,
                                           eng_config.group("scenario.calibration"))
        return rows, c

    rows, c = procedure()
    stored_rows, stored_c = eng_config["MULTI_AGENT_VERIFICATION.p_stage"], eng_config["MULTI_AGENT_VERIFICATION.c_LLR"]
    if REFERENCE_PLATFORM:
        assert rows == stored_rows and c == stored_c
        return
    assert (rows, c) == procedure()  # self-reproduction on this platform
    assert [r[:4] for r in rows] == [r[:4] for r in stored_rows]  # same bins and sample counts
    np.testing.assert_allclose(np.array(rows)[:, 4:], np.array(stored_rows)[:, 4:], rtol=OFF_REFERENCE_RTOL, atol=0)
    assert c == pytest.approx(stored_c, rel=OFF_REFERENCE_RTOL, abs=0)


# ---------------- P8: vehicles are obstacles and occluders ----------------

def test_vehicles_block_motion_sensing_and_view(eng_config):
    from swarmsim.simulator import Simulator

    for family in sorted(maps.MAP_FAMILY_SEED_RANGES):
        s = Simulator(eng_config)
        s.reset(5, Scenario(family, 1))
        base = maps.generate_map(family, 1, eng_config.group("scenario.map"), 3)
        cells = {o.cell for o in s.objects}
        assert all(s.map.occupied[c] and not base.occupied[c] for c in cells)
        # placement never disconnects the map: reachable = base reachable minus the object cells
        expected = base.reachable.copy()
        for c in cells:
            expected[c] = False
        assert np.array_equal(s.map.reachable, expected)


# ---------------- invariants over seeds and all families ----------------

def short_config(**values):
    raw = tomllib.loads(ENGINEERING_CONFIG.read_text())
    raw["EVALUATION_METRICS"]["T_end"]["value"] = 120.0
    for path, v in values.items():
        node = raw
        for part in path.split(".")[:-1]:
            node = node[part]
        node[path.split(".")[-1]]["value"] = v
    return Config(raw)


@pytest.mark.integration
@pytest.mark.parametrize("family", sorted(maps.MAP_FAMILY_SEED_RANGES))
@pytest.mark.parametrize("seed", [1, 2, 3])
def test_physical_and_accounting_invariants(family, seed):
    sc = Scenario(family, seed, (Fault("partition", 20.0, 60.0, groups=((0,), (1, 2))),
                                 Fault("robot_failure", 80.0, robots=(2,), mode="dead")))
    r = run_episode(short_config(), seed, sc)
    from swarmsim.simulator import Simulator

    sim = Simulator(short_config())
    sim.reset(seed, sc)
    occ, cs = sim.map.occupied, sim.map.cell_size
    poses = r.monitor.records("pose", ground_truth=True)
    # 1. no robot is ever inside an occupied cell (buildings, occluders or vehicles)
    assert all(not occ[int(p["payload"]["y"] // cs), int(p["payload"]["x"] // cs)] for p in poses)
    # 2. a dead robot never moves
    dead = [p["payload"] for p in poses if p["robot"] == 2 and p["t"] > 80.0]
    assert dead and all(p["dist"] == 0.0 for p in dead)
    # 3. delivery accounting: every arrival record matches one accepted transmission; none crosses the partition
    trans = {(t["payload"]["sender"], t["payload"]["seq"], t["payload"]["receiver"]): t["payload"]
             for t in r.monitor.records("transmission", ground_truth=True)}
    arrivals = r.monitor.records("delivery", ground_truth=True)
    for a in arrivals:
        t = trans[(a["payload"]["sender"], a["payload"]["seq"], a["payload"]["receiver"])]
        assert t["channel_ok"]
        if 20.0 <= t["t_send"] < 60.0:
            assert (t["sender"] == 0) == (t["receiver"] == 0)
    accepted = sum(t["channel_ok"] for t in trans.values())
    m = r.metrics
    assert m["msgs_delivered"] + m["msgs_dropped_receiver_dead"] == len(arrivals) <= accepted
    assert m["msgs_delivered"] == len(r.monitor.records("map_merge"))


def test_map_merge_does_not_depend_on_delivery_order():
    """Property over random reports: any delivery order of the same (sender, seq, delta) set gives the same map,
    because each sender's cells keep their highest-seq value (P7 relies on it under random channel delays)."""
    from swarmsim.baselines.b1 import GridMap
    from swarmsim.messages import MapDelta

    rng = StreamFactory(31).generator("learner_exploration", 0)
    for _ in range(50):
        reports = []
        for seq in range(6):
            cells = tuple(sorted(set(int(c) for c in rng.integers(0, 64, size=20))))
            vals = tuple(int(v) for v in rng.integers(0, 2, size=len(cells)))
            reports.append((MapDelta(cells, vals, False), int(rng.integers(1, 3)), seq))
        grids = []
        for order in (reports, reports[::-1], [reports[i] for i in rng.permutation(len(reports))]):
            g = GridMap((8, 8), 1.0, 0.85, -0.4, 3.5)
            for d, snd, seq in order:
                g.merge(d, snd, seq)
            grids.append(g.grid.copy())
        assert np.array_equal(grids[0], grids[1]) and np.array_equal(grids[0], grids[2])


@pytest.mark.statistical
def test_b1_decoy_confirmations_stay_within_the_single_test_rate(eng_config):
    """Oracle: the per-detection false-confirmation probability of B1 is at most e^{-A} (Ville/Markov bound for a
    likelihood ratio, MAV §4) when p_stage is well calibrated. Over all decoy detections in 12 runs the observed
    crossing rate must not significantly exceed e^{-A} (one-sided, Clopper–Pearson lower bound, TESTING_STRATEGY
    §5.2 direction rule)."""
    A = eng_config["MULTI_AGENT_VERIFICATION.A_SPRT"]
    n = k = 0
    for family in sorted(maps.MAP_FAMILY_SEED_RANGES):
        for seed in (1, 2, 3):
            r = run_episode(eng_config, seed, Scenario(family, 0))
            links = {(x["robot"], x["k"], x["payload"]["det_index"]): x["payload"]["is_real"]
                     for x in r.monitor.records("detection_link", True)}
            for d in r.monitor.records("detection"):
                if not links[(d["robot"], d["k"], d["payload"]["det_index"])]:
                    n += 1
                    k += d["payload"]["Lambda_ig"] >= A
    assert n > 500
    lower = stats.beta.ppf(LEVEL, k, n - k + 1) if k else 0.0
    assert lower <= math.exp(-A)
