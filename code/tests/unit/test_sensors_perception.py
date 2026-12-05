"""Range sensor and perception emulator; MAV-2a P1 rows (TEST_PLAN §2.8; TESTING_STRATEGY §5.1, §5.2)."""
import math

import numpy as np
import pytest
from scipy import stats

from swarmsim.maps import PlacedObject, UrbanMap
from swarmsim.perception import STAGES, GaussianStageModel, detect, fit_c_llr
from swarmsim.robot import RobotState
from swarmsim.sensors import RAY_STEP_CELLS, line_of_sight, occluding_cells, scan
from swarmsim.streams import StreamFactory

pytestmark = pytest.mark.gate("P1")
LEVEL = 0.05  # TESTING_STRATEGY §5.2


def corridor(wall_col=20, h=20, w=40):
    occ = np.zeros((h, w), dtype=bool)
    occ[0, :] = occ[-1, :] = occ[:, 0] = True
    occ[:, wall_col] = True
    return UrbanMap("train", 0, 1.0, occ, np.ones((h, w), dtype=np.int8), ~occ, ((5, 5),))


RS = {"n_beams": 1, "fov": 0.1, "r_max": 15.0, "sigma_r": 0.0}


def test_range_hits_wall_within_step():
    """Exact geometry: the wall face is 9.5 m ahead; the refined hit lies within one bisection interval beyond it."""
    from swarmsim.sensors import BISECTION_STEPS

    sc = scan(corridor(), 10.5, 10.5, 0.0, RS, StreamFactory(1).generator("sensor_noise", 0))
    assert sc.hits[0] and 9.5 <= sc.ranges[0] <= 9.5 + RAY_STEP_CELLS / 2**BISECTION_STEPS + 1e-12


def test_no_hit_returns_r_max():
    sc = scan(corridor(), 10.5, 10.5, math.pi, dict(RS, r_max=3.0), StreamFactory(1).generator("sensor_noise", 0))
    assert not sc.hits[0] and sc.ranges[0] == 3.0


@pytest.mark.statistical
def test_range_noise_distribution():
    p = dict(RS, n_beams=1, sigma_r=0.1)
    rng = StreamFactory(2).generator("sensor_noise", 0)
    errs = []
    for _ in range(1500):
        sc = scan(corridor(), 10.5, 10.5, 0.0, p, rng)
        errs.append((sc.ranges[0] - sc.true_ranges[0]) / p["sigma_r"])
    assert stats.kstest(errs, "norm").pvalue > LEVEL


def test_line_of_sight():
    m = corridor()
    assert line_of_sight(m, 2.5, 5.5, 15.5, 5.5)
    assert not line_of_sight(m, 15.5, 5.5, 25.5, 5.5)
    assert occluding_cells(m, 15.5, 5.5, 25.5, 5.5) == 1


GM = GaussianStageModel(np.array([1.0, 0.8, 0.8, 0.6]), np.zeros(4), np.array([1.0, 0.5, 1.2, 0.9]))


@pytest.mark.label("MAV-2a")
def test_mav2a_closed_form_equals_density_ratio():
    """Consistency check against scipy.stats.norm.logpdf (an independent route through the densities). SciPy
    documents no error bound for logpdf, so §5.1's library rule cannot be applied; the bound below is the closed
    form's γ_11 bound plus the same bound for the density route, counting each logpdf as k = 8 operations
    (x − μ, /σ, square, ·½, log σ, constant, two subtractions). The primary oracle is the exact-rational test
    test_mav2a_matches_exact_rational_value (validation)."""
    rng = StreamFactory(0).generator("perception", 1)
    gamma = lambda k: k * 2**-53 / (1 - k * 2**-53)  # noqa: E731
    for s in rng.normal(size=(200, 4)) * 2:
        exact = GM.llr_from_densities(s)
        terms = np.abs((GM.mu_real - GM.mu_decoy) / GM.sigma**2 * (s - (GM.mu_real + GM.mu_decoy) / 2))
        log_terms = np.abs(((s - GM.mu_real) / GM.sigma) ** 2 / 2) + np.abs(((s - GM.mu_decoy) / GM.sigma) ** 2 / 2)
        assert abs(GM.llr(s) - exact) <= gamma(11) * terms.sum() + gamma(8 + 3) * log_terms.sum()
    s = np.array([0.3, -0.1, 2.0, 0.5])
    assert GM.llr(s, 0.5) == pytest.approx(0.5 * GM.llr(s))


@pytest.mark.label("MAV-2a")
def test_mav2a_guards():
    for c in (0.0, 1.5, -1.0):
        with pytest.raises(ValueError):
            GM.llr(np.zeros(4), c)
    for s in (np.zeros(3), np.array([0, 0, 0, np.nan])):
        with pytest.raises(ValueError):
            GM.llr(s)


def synthetic(n, prior, rng, scale=1.0):
    """Correctly specified evidence: class from the prior, scores from GM; scale != 1 inflates the LLR."""
    y = rng.random(n) < prior
    llr = np.array([GM.llr(GM.sample(bool(c), rng)) for c in y]) * scale
    return llr, y


@pytest.mark.label("MAV-2a")
@pytest.mark.statistical
def test_c_llr_interval_covers_one_on_correct_data():
    llr, y = synthetic(4000, 0.3, StreamFactory(9).generator("perception", 0))
    cal = fit_c_llr(llr, y, prior_logit=math.log(0.3 / 0.7), level=LEVEL)
    assert cal.ci[0] <= 1.0 <= cal.ci[1]


@pytest.mark.label("MAV-2a")
@pytest.mark.statistical
def test_c_llr_negative_control_flags_overconfidence():
    llr, y = synthetic(4000, 0.3, StreamFactory(9).generator("perception", 0), scale=2.0)
    cal = fit_c_llr(llr, y, prior_logit=math.log(0.3 / 0.7), level=LEVEL)
    assert cal.ci[1] < 1.0 and cal.c_hat == pytest.approx(0.5, abs=0.1)


def test_c_llr_rejects_bad_data():
    with pytest.raises(ValueError):
        fit_c_llr(np.array([1.0, 2.0, -1.0]), np.array([1, 1, 0]))  # separable
    with pytest.raises(ValueError):
        fit_c_llr(np.array([1.0]), np.array([1]))
    with pytest.raises(ValueError):
        fit_c_llr(np.array([1.0, 2.0]), np.array([1, 2]))


PP = {"cam_range": 6.0, "cam_fov": math.pi / 2, "p_detect": 1.0, "pos_sigma": 0.0, "bearing_sigma": 0.0,
      "range_bin": 2.0, "bearing_bins": 8, "offaxis_degradation": 0.0}


def objs(*xy_real):
    return tuple(PlacedObject(i, real, (int(y), int(x)), x, y, "street", (0, 0)) for i, (x, y, real) in
                 enumerate(xy_real))


def test_visibility_rules():
    m, s = corridor(), RobotState(0, 10.5, 10.5, 0.0, 1.0)
    o = objs((14.5, 10.5, True), (8.5, 10.5, True), (17.5, 10.5, False), (25.5, 10.5, True))
    dets, links = detect(s, o, m, GM, PP, 0.0, StreamFactory(1).generator("perception", 0))
    assert links == [0]  # 1 behind the camera, 2 out of range, 3 behind the wall
    assert dets[0].rel_range == pytest.approx(4.0) and dets[0].viewpoint_bin == (2, 4)
    blind = RobotState(0, 10.5, 10.5, 0.0, 1.0, camera_ok=False)
    assert detect(blind, o, m, GM, PP, 0.0, StreamFactory(1).generator("perception", 0)) == ([], [])


@pytest.mark.statistical
def test_detection_rate_binomial():
    m, s, o = corridor(), RobotState(0, 10.5, 10.5, 0.0, 1.0), objs((14.5, 10.5, True))
    rng, n = StreamFactory(4).generator("perception", 0), 2000
    hits = sum(len(detect(s, o, m, GM, dict(PP, p_detect=0.7), 0.0, rng)[0]) for _ in range(n))
    assert stats.binomtest(hits, n, 0.7).pvalue > LEVEL


@pytest.mark.statistical
def test_emulated_scores_follow_the_configured_gaussians():
    m, s = corridor(), RobotState(0, 10.5, 10.5, 0.0, 1.0)
    rng = StreamFactory(6).generator("perception", 0)
    for real in (True, False):
        sc = np.array([detect(s, objs((14.5, 10.5, real)), m, GM, PP, 0.0, rng)[0][0].scores for _ in range(800)])
        # hand value of the view quality at range 4 m, bearing 0, r_cam = 6 m (DECISION_LOG 25, P3): v = 1 − 4/6 = 1/3
        mu = GM.mu_decoy + (GM.mu_real - GM.mu_decoy) / 3 if real else GM.mu_decoy
        for k in range(len(STAGES)):
            assert stats.kstest((sc[:, k] - mu[k]) / GM.sigma[k], "norm").pvalue > LEVEL / 8  # Bonferroni over 8
