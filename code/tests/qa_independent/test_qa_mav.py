"""QA-MAV3-*, QA-LLR-* (QA_DESIGN §1, §2)."""
import math
from fractions import Fraction as F

import numpy as np
import pytest
from scipy import stats

from conftest import A_LEVEL, close, gamma
from swarmsim.config import derive
from swarmsim.perception import GaussianStageModel
from swarmsim.calibration import BinnedStageModel

MAV = "MULTI_AGENT_VERIFICATION."


def _derive(a, b, n):
    return derive({MAV + "alpha_err": a, MAV + "beta_err": b, "SYSTEM_FORMALIZATION.N": n})


# ---------- MAV-3 ----------
def test_qa_mav3_1_thresholds_closed_form():
    d = _derive(0.05, 0.10, 3)
    a_rob, b_rob = F(1, 20) / 3, F(1, 10) / 3
    assert a_rob == F(1, 60) and b_rob == F(1, 30)
    assert close(d[MAV + "alpha_rob"], a_rob, 4)
    assert close(d[MAV + "beta_rob"], b_rob, 4)
    # k = 64: generous count for the ln evaluation (stated in QA_DESIGN common rules)
    assert close(d[MAV + "A_SPRT"], math.log(58), 64)
    assert close(d[MAV + "B_SPRT"], math.log(F(2, 59)), 64)
    assert abs(d[MAV + "A_SPRT"] - 4.0604) < 5e-5 and abs(d[MAV + "B_SPRT"] + 3.3844) < 5e-5


def test_qa_mav3_2_team_bounds_exact():
    # Team bounds are not exposed by the API (binding note): check the rational identity only.
    assert F(1, 20) / (1 - F(1, 10) / 3) == F(3, 58)
    assert F(1, 10) / (1 - F(1, 20) / 3) == F(6, 59)


def _rejected(a, b, n):
    try:
        d = _derive(a, b, n)
    except Exception:
        return True
    return False if d is not None else True


# QA finding F-1 was fixed by the developer (DECISION_LOG 26); the strict xfail marker was removed, the test is unchanged.
@pytest.mark.parametrize("a,b,n", [(0.5, 0.5, 1), (0.6, 0.6, 1), (0.7, 0.4, 1)])
def test_qa_mav3_3a_sum_of_rob_shares_at_least_one_is_rejected_by_derivation(a, b, n):
    """MAV §4: α^rob + β^rob < 1 is required; inputs violating it must be rejected."""
    assert _rejected(a, b, n), "derive() accepted α^rob + β^rob ≥ 1"


@pytest.mark.parametrize("a,b", [(0.0, 0.1), (1.0, 0.1), (-0.1, 0.1), (1.2, 0.1), (0.05, 0.0), (0.05, 1.0)])
def test_qa_mav3_3b_out_of_domain_rates_rejected_by_validator(raw, a, b):
    """MAV §4 domain (0,1), enforced by validator check 3."""
    from test_qa_config import rejected_by, set_value, refresh_derived
    set_value(raw, MAV + "alpha_err", a)
    set_value(raw, MAV + "beta_err", b)
    try:
        refresh_derived(raw)
    except Exception:
        pass  # derivation itself refused; the validator must still refuse
    rejected_by(raw, 3)


def test_qa_mav3_3c_rob_shares_sum_rejected_by_validator(raw):
    from test_qa_config import rejected_by, set_value, refresh_derived
    set_value(raw, "SYSTEM_FORMALIZATION.N", 1)
    set_value(raw, MAV + "alpha_err", 0.5)
    set_value(raw, MAV + "beta_err", 0.6)
    try:
        refresh_derived(raw)
    except Exception:
        pass
    e = rejected_by(raw, 3)
    assert "alpha_rob + beta_rob" in str(e)


def test_qa_mav3_4_B_negative_A_positive_property():
    rng = np.random.default_rng(20261128)
    for _ in range(500):
        n = int(rng.integers(1, 6))
        a, b = rng.uniform(1e-4, 1 - 1e-4, 2)
        if a / n + b / n >= 1:
            continue
        d = _derive(float(a), float(b), n)
        assert d[MAV + "B_SPRT"] < 0 < d[MAV + "A_SPRT"]


def test_qa_mav3_5_stored_derived_entries(config):
    g = config.group("MULTI_AGENT_VERIFICATION")
    assert close(g["A_SPRT"], math.log(58), 64)
    assert close(g["B_SPRT"], math.log(F(2, 59)), 64)
    assert close(g["alpha_rob"], F(1, 60), 4) and close(g["beta_rob"], F(1, 30), 4)


# ---------- MAV-2a ----------
def exact_llr(s, m1, m0, sig, v=1, c=1):
    """Σ_k c·v·Δ_k/σ_k²·(s_k − m0_k − vΔ_k/2), exact over Fractions; returns (value, Σ|terms|)."""
    tot, absum = F(0), F(0)
    for sk, a, b, sg in zip(s, m1, m0, sig):
        sk, a, b, sg, vv, cc = map(F, (float(sk), float(a), float(b), float(sg), float(v), float(c)))
        delta = vv * (a - b)
        term = cc * delta / sg**2 * (sk - b - delta / 2)
        tot += term
        absum += abs(cc * delta / sg**2) * (abs(sk) + abs(b) + abs(delta) / 2)
    return tot, absum


def _model():
    return GaussianStageModel(mu_real=np.array([1.0, 0.8, 0.8, 0.6]), mu_decoy=np.array([0.0, 0.1, -0.2, 0.0]),
                              sigma=np.array([1.0, 0.7, 1.3, 0.9]))


SCORES = [np.array(x) for x in ([0.0, 0.0, 0.0, 0.0], [1.0, -0.5, 2.0, 0.3], [-3.0, 4.0, 0.25, -1.5], [0.5, 0.45, 0.3, 0.3])]


@pytest.mark.parametrize("s", SCORES)
def test_qa_llr_1_2_closed_form_equal_variance(s):
    m = _model()
    exact, absum = exact_llr(s, m.mu_real, m.mu_decoy, m.sigma)
    assert abs(m.llr(s) - float(exact)) <= gamma(8 * 4) * float(absum)
    # stage-wise ln density ratio (independent route via scipy)
    ref = sum(stats.norm.logpdf(sk, a, sg) - stats.norm.logpdf(sk, b, sg)
              for sk, a, b, sg in zip(s, m.mu_real, m.mu_decoy, m.sigma))
    assert abs(m.llr(s) - ref) <= 1e-12 * (1 + float(absum))


def test_qa_llr_1_negative_control_sign_and_variance():
    m = _model()
    s = SCORES[1]
    good, _ = exact_llr(s, m.mu_real, m.mu_decoy, m.sigma)
    flipped, _ = exact_llr(s, m.mu_decoy, m.mu_real, m.sigma)
    wrong_var, _ = exact_llr(s, m.mu_real, m.mu_decoy, m.sigma * 1.5)
    assert abs(m.llr(s) - float(flipped)) > 1e-3 and abs(m.llr(s) - float(wrong_var)) > 1e-3
    assert abs(m.llr(s) - float(good)) < 1e-12


@pytest.mark.parametrize("v", [0.0, 1 / 3, 0.5, 0.9])
@pytest.mark.parametrize("s", SCORES)
def test_qa_llr_3_4_view_quality_and_c_llr(s, v):
    m = _model()
    for c in (1.0, 0.5, 0.977):
        exact, absum = exact_llr(s, m.mu_real, m.mu_decoy, m.sigma, v=v, c=c)
        got = m.llr(s, c_llr=c, v=v)
        assert abs(got - float(exact)) <= gamma(12 * 4) * float(absum) + 0.0, (got, float(exact))
    assert m.llr(s, v=0.0) == 0.0
    assert np.allclose(m.mean(True, v), m.mu_decoy + v * (m.mu_real - m.mu_decoy), rtol=0, atol=4 * 2**-52)


def test_qa_llr_1_binned_calibrated_model_is_equal_variance_gaussian(config):
    """Binding note: CAL-PSTAGE-1 rows are [rb, bb, n_real, n_decoy, mu_real×4, mu_decoy×4, sigma×4]."""
    g = config.group("MULTI_AGENT_VERIFICATION")
    rows, c = g["p_stage"], g["c_LLR"]
    bm = BinnedStageModel.from_rows(rows)
    s = SCORES[2]
    for row in rows:
        vbin = (int(row[0]), int(row[1]))
        m1, m0, sg = row[4:8], row[8:12], row[12:16]
        exact, absum = exact_llr(s, m1, m0, sg, c=c)
        assert abs(bm.llr(s, vbin, c) - float(exact)) <= gamma(12 * 4) * float(absum)
    assert bm.llr(s, (9, 9), c) == 0.0  # uncalibrated bin ⇒ LLR = 0 (P4)


@pytest.mark.parametrize("is_real,v", [(True, 1 / 3), (True, 1.0), (False, 1.0)])
def test_qa_llr_5_emulated_scores_ks(is_real, v):
    m = _model()
    rng = np.random.default_rng(424242)
    n = 2000
    xs = np.array([m.sample(is_real, rng, v) for _ in range(n)])
    mean = m.mu_decoy + (v * (m.mu_real - m.mu_decoy) if is_real else 0.0)
    for k in range(4):
        # frozen-distribution CDF: same test; SciPy 1.18.1 fails on kstest("norm", args=(loc, scale)) (DECISION_LOG 28)
        assert stats.kstest(xs[:, k], stats.norm(mean[k], m.sigma[k]).cdf).pvalue > A_LEVEL
        # negative control: shifted mean by σ/2 must be rejected
        assert stats.kstest(xs[:, k], stats.norm(mean[k] + m.sigma[k] / 2, m.sigma[k]).cdf).pvalue < A_LEVEL
