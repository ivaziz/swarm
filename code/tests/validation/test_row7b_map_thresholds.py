"""Row 7b (P3_BRIEFS §10): the SOFTWARE_INTERFACES §1.4 selection rule for L_free and L_occ, and the calibration
record CAL-LTHR-1 behind the configured values.

RECORD is the attained-value table printed by `python -m tests.validation.row7b_harness calibrate` on the final fused
maps of B2 and B3, train/1..10 (seed = index), zero-drift regime, 60 robot maps: (L_W level, observed cells, cells
occupied in ground truth). Recomputing the rule on it must give the configured values.
"""
import tomllib

import pytest

from swarmsim.experiments import clopper_pearson

from ..conftest import ENGINEERING_CONFIG
from .row7b_harness import MARGIN_LEVEL, levels, n_eps, select

pytestmark = pytest.mark.gate("P3")

RECORD = [
    (-3.5, 89479, 0), (-3.45, 123, 0), (-3.4, 7, 0), (-3.35, 3, 0), (-3.25, 1, 0), (-3.2, 96, 0), (-3.15, 1, 0),
    (-3.05, 111, 0), (-3.0, 16, 0), (-2.95, 3, 0), (-2.9, 3, 0), (-2.8, 74, 0), (-2.65, 116, 0), (-2.6, 6, 0),
    (-2.4, 89, 0), (-2.35, 6, 0), (-2.2, 11, 0), (-2.15, 3, 0), (-2.0, 72, 0), (-1.95, 6, 0), (-1.9, 3, 0),
    (-1.8, 14, 0), (-1.75, 5, 0), (-1.6, 65, 0), (-1.55, 2, 0), (-1.5, 1, 0), (-1.2, 69, 0), (-1.15, 2, 0),
    (-0.95, 2, 0), (-0.8, 92, 0), (-0.75, 1, 0), (-0.4, 67, 0), (-0.35, 2, 0), (0.05, 3, 0), (0.45, 2, 0),
    (0.85, 174, 172), (1.7, 148, 148), (2.15, 3, 0), (2.55, 146, 146), (3.4, 129, 129), (3.5, 25283, 25283),
]


def entries():
    with open(ENGINEERING_CONFIG, "rb") as f:
        raw = tomllib.load(f)
    return raw["scenario"]["mapping"], raw["scenario"]["eval"]


def test_n_eps_is_the_smallest_window_that_can_pass():
    assert (n_eps(0.01), n_eps(0.05)) == (299, 59)
    for eps in (0.01, 0.05):
        assert clopper_pearson(0, n_eps(eps), level=0.10)[1] <= eps < clopper_pearson(0, n_eps(eps) - 1, level=0.10)[1]


def test_margin_moves_free_threshold_outward():
    # at -1 (i) holds (6 of 10 600) but its own window, 300 >= n_eps = 299 cells, has 6 errors; at -2, 0 of 300
    lv = [(-3.0, 10000, 0), (-2.0, 300, 0), (-1.0, 300, 6), (3.0, 10000, 10000)]
    free, occ = select(lv, 0.01, 0.05, 0.0, -3.5, 3.5)
    assert free == (-2.0, 0, 10300) and occ == (3.0, 0, 10000)


def test_margin_moves_occupied_threshold_outward():
    # at 1 (i) holds (6 of 10 120) but its own window, 60 >= n_eps = 59 cells, has 6 free; at 2, 0 of 60
    lv = [(-3.0, 10000, 0), (1.0, 60, 54), (2.0, 60, 60), (3.0, 10000, 10000)]
    free, occ = select(lv, 0.01, 0.05, 0.0, -3.5, 3.5)
    assert free == (-3.0, 0, 10000) and occ == (2.0, 0, 10060)


def test_short_level_window_extends_outward_and_short_total_never_passes():
    # 5 cells at -1 and at 1: each window takes the next level outward, which brings it to n_eps
    lv = [(-3.0, 10000, 0), (-1.0, 5, 0), (1.0, 5, 5), (3.0, 10000, 10000)]
    assert select(lv, 0.01, 0.05, 0.0, -3.5, 3.5) == ((-1.0, 0, 10005), (1.0, 0, 10005))
    # all levels hold fewer than n_eps cells: (i) holds with zero errors, but (ii) cannot
    assert select([(-1.0, 298, 0), (1.0, 58, 58)], 0.01, 0.05, 0.0, -3.5, 3.5) == (None, None)
    assert select([(-1.0, 299, 0), (1.0, 59, 59)], 0.01, 0.05, 0.0, -3.5, 3.5) == ((-1.0, 0, 299), (1.0, 0, 59))


def test_margin_level_is_one_sided_95_not_the_two_sided_default():
    # DECISION_LOG 107 (a): one-sided 95 %, clopper_pearson level=0.10. The default (two-sided 95 %) would reject
    # a 59-cell window with zero errors at eps = 0.05.
    assert MARGIN_LEVEL == 0.10
    assert clopper_pearson(0, 59)[1] > 0.05 >= clopper_pearson(0, 59, level=0.10)[1]
    assert select([(1.0, 59, 59)], 0.01, 0.05, 0.0, -3.5, 3.5)[1] == (1.0, 0, 59)


def test_cumulative_condition_still_binds_outer_levels():
    # the window at -2 passes (0 of 1000), but (i) counts the outer level: 50 of 1100 > 0.01
    assert select([(-3.0, 100, 50), (-2.0, 1000, 0)], 0.01, 0.05, 0.0, -3.5, 3.5) == (None, None)


def test_rule_reports_no_value_and_respects_the_domain():
    lv = [(-1.0, 10, 5), (0.0, 4, 2), (1.0, 10, 5)]
    assert select(lv, 0.01, 0.05, 0.0, -3.0, 3.0) == (None, None)
    assert select([(-4.0, 5, 0), (4.0, 5, 5)], 0.01, 0.05, 0.0, -3.0, 3.0) == (None, None)  # outside [L_min, L_max]


def test_levels_merge_float_noise():
    assert levels([-0.4, -0.4 + 1e-12, 0.85], [False, True, True]) == [(-0.4, 2, 1), (0.85, 1, 1)]


def test_configured_thresholds_are_the_rule_applied_to_the_record():
    m, e = entries()
    free, occ = select(RECORD, e["eps_free"]["value"], e["eps_occ"]["value"], m["l_0"]["value"],
                       m["l_min"]["value"], m["l_max"]["value"])
    assert (m["l_free"]["value"], m["l_occ"]["value"]) == (free[0], occ[0])
    assert m["l_free"]["procedure"] == m["l_occ"]["procedure"] == "CAL-LTHR-1@train"
    up_free = clopper_pearson(free[1], free[2], level=0.10)[1]
    up_occ = clopper_pearson(occ[1], occ[2], level=0.10)[1]
    print(f"\nL_free {free} CP95 upper {up_free:.6f}; L_occ {occ} CP95 upper {up_occ:.6f}")
    assert (free, occ) == ((-0.35, 0, 90551), (0.85, 5, 25883))
    assert up_free <= e["eps_free"]["value"] and up_occ <= e["eps_occ"]["value"]
