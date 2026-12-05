"""Pilot P-6 harness (PILOT_PROTOCOLS §P-6): its analytic parts reproduce the protocol's own tables, and the
simulation behaves as the theory requires on small, fast cases."""
import math

import pytest
from scipy import stats

from swarmsim import pilot_p6 as p

pytestmark = pytest.mark.gate("P1")

# PILOT_PROTOCOLS §P-6, "Thresholds" and "Values" tables: (α_err, β_err) -> A, e^{-A}, α_W, R_MC robot, R_MC team
PROTOCOL = {(0.01, 0.10): (5.670, 0.00345, 0.01034, (2627, 2947), (874, 981)),
            (0.05, 0.10): (4.060, 0.01724, 0.05172, (492, 588), (163, 184)),
            (0.05, 0.20): (4.025, 0.01786, 0.05357, (475, 568), (157, 178)),
            (0.10, 0.10): (3.367, 0.03448, 0.10345, (245, 277), (75, 86))}


@pytest.mark.parametrize("row", sorted(PROTOCOL))
def test_thresholds_and_replicates_match_the_protocol_tables(row):
    A, b, a_w, n_rob, n_team = PROTOCOL[row]
    t = p.thresholds(*row)
    assert round(t["A"], 3) == A and round(t["per_robot_bound"], 5) == b and round(t["alpha_W"], 5) == a_w
    assert p.stable_n(t["per_robot_bound"]) == n_rob and p.stable_n(t["alpha_W"]) == n_team


def test_s4_exponent_matches_the_protocol_and_detects_positive_drift():
    assert p.s4_exponent(0.5, 0.8) == pytest.approx(0.90, abs=0.005)
    assert p.s4_exponent(0.5, 0.5) == pytest.approx(0.60, abs=0.005)
    assert p.s4_exponent(0.1, 0.5) is None  # E_0[W] ≥ 0: no exponent, the rate tends to 1


@pytest.mark.parametrize("n,b", [(588, 0.01724), (277, 0.03448), (2947, 0.00345)])
def test_direction_rule_equals_the_one_sided_clopper_pearson_lower_bound(n, b):
    for x in range(0, 3 * int(n * b) + 10):
        lower = stats.beta.ppf(p.LEVEL, x, n - x + 1) if x > 0 else 0.0
        assert p.fails(x, n, b) == (lower > b), x


def test_nominal_stays_below_and_the_negative_control_is_flagged():
    t = p.thresholds(0.05, 0.10)
    n = 4 * 588
    nominal = p.simulate(p.Case("N0"), 0.1, t["A"], t["B"], n, p._rng(5, (0,)))
    broken = p.simulate(p.Case("S1", "scale", factor=3.0), 0.1, t["A"], t["B"], n, p._rng(5, (1,)))
    assert not p.fails(nominal["robot_cross"], n, t["per_robot_bound"])
    assert nominal["absorbing_cross"] <= nominal["robot_cross"]  # absorption at B can only remove crossings
    assert p.fails(broken["robot_cross"], n, t["per_robot_bound"])
    assert not p.fails(broken["robot_cross"], n, math.exp(-t["A"] / 3.0))


def test_trend_test_direction():
    xs = [1, 2, 3, 4]
    assert p.trend_test([1, 5, 10, 20], [500] * 4, xs) < 0.01
    assert p.trend_test([20, 10, 5, 1], [500] * 4, xs) > 0.99
