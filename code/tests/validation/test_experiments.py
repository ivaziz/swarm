"""Tests of the Q-SIM3 / Q-SIM4 experiment tooling against independent oracles (DECISION_LOG 26)."""
import math
import tomllib

import numpy as np
import pytest
from scipy import stats

from swarmsim import experiments
from swarmsim.perception import GaussianStageModel
from swarmsim.streams import StreamFactory

from ..conftest import ENGINEERING_CONFIG

pytestmark = pytest.mark.gate("P1")


@pytest.mark.parametrize("k,n", [(0, 10), (3, 10), (10, 10), (17, 100), (0, 100)])
def test_clopper_pearson_matches_scipy_exact_interval(k, n):
    ci = stats.binomtest(k, n).proportion_ci(confidence_level=0.95, method="exact")
    lo, hi = experiments.clopper_pearson(k, n)
    assert lo == pytest.approx(ci.low, abs=1e-12) and hi == pytest.approx(ci.high, abs=1e-12)


@pytest.mark.statistical
@pytest.mark.parametrize("v", [1.0, 0.6, 0.3])
def test_single_look_crossing_matches_monte_carlo_of_the_oracle_llr(v):
    """Oracle: simulate scores from the generating Gaussians at view quality v and evaluate MAV-2a directly."""
    gm = GaussianStageModel(np.array([2.0, 1.6, 1.6, 1.2]), np.zeros(4), np.ones(4))
    S = float(np.sum((gm.mu_real - gm.mu_decoy) ** 2 / gm.sigma**2))
    A = math.log(58)
    p_real, p_dec = experiments.single_look_crossing(S, A, v)
    rng = StreamFactory(41).generator("perception", 0)
    n = 20000
    real = sum(gm.llr(gm.sample(True, rng, v), v=v) >= A for _ in range(n))
    dec = sum(gm.llr(gm.sample(False, rng, v), v=v) >= A for _ in range(n))
    assert stats.binomtest(real, n, p_real).pvalue > 0.05 / 2  # Bonferroni over the two classes
    assert stats.binomtest(dec, n, p_dec).pvalue > 0.05 / 2


def test_single_look_crossing_boundaries():
    assert experiments.single_look_crossing(2.64, 4.06, 0.0) == (0.0, 0.0)
    p_r, p_d = experiments.single_look_crossing(2.64, 4.06, 1.0)
    assert p_d < p_r < 0.5  # with S/2 < A the mean LLR of a real target is below the threshold


def test_scaled_config_scales_the_separation_quadratically_and_recalibrates():
    raw = tomllib.loads(ENGINEERING_CONFIG.read_text())
    base = experiments.separation(experiments.Config(raw).group("scenario.perception"))
    cfg = experiments.scaled_config(raw, 2.0)
    assert experiments.separation(cfg.group("scenario.perception")) == pytest.approx(4 * base)
    assert cfg["MULTI_AGENT_VERIFICATION.p_stage"] != raw["MULTI_AGENT_VERIFICATION"]["p_stage"]["value"]
    assert 0 < cfg["MULTI_AGENT_VERIFICATION.c_LLR"] <= 1
