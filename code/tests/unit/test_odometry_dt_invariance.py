"""R5-38 (b): the accumulated odometry drift variance does not depend on dt (change note §9.1).

Oracle. Per step σ_xy² = q_xy · d_k and σ_θ² = q_θ · |Δθ_k|, independent Gaussian draws. On a straight path the
delivered Δθ carries zero noise (σ_θ = 0 exactly), so the dead-reckoned position error is exactly R(θ₀) Σ noise_k and
each world component has variance q_xy · D, whatever dt. On an in-place turn the heading error has variance q_θ · Θ.
The same path (length D at speed v, or angle Θ at rate ω) is driven at dt and dt/2 through ``Simulator._odometry``,
with n independent replications each.

Tolerance, from the sampling distribution, not chosen by hand. The means are known (zero), so with m = 2n position
components (n for heading) the estimate s² = Σ e² / m satisfies m s² / σ² ~ χ²(m) exactly, and the ratio of the two
estimates is F(m, m) under the hypothesis that the variance does not depend on dt. Each test accepts at two-sided
level LEVEL = 0.05, the level of the other statistical tests of this suite. The seeds are fixed, so the result is
deterministic. Power: the earlier form σ ∝ d_k gives a variance ratio of 1/2 between dt/2 and dt, which the assertion
below shows lies outside the acceptance interval.
"""
import math
import tomllib
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from scipy import stats

from swarmsim.config import Config
from swarmsim.simulator import Scenario, Simulator

pytestmark = pytest.mark.gate("P3")
LEVEL = 0.05
N_REP = 500
CONFIG = Path(__file__).resolve().parents[2] / "configs" / "engineering_v0.toml"


def make_sim(dt, seed):
    raw = tomllib.loads(CONFIG.read_text())
    raw["scenario"]["sim"]["dt"]["value"] = dt
    sim = Simulator(Config(raw))
    sim.reset(seed, Scenario("train", 0))
    return sim


def accumulated_errors(sim, speed, rate, total):
    """Dead-reckon robot 0 over a straight path (rate = 0) or an in-place turn (speed = 0) of the given total length
    or angle, N_REP times; return the final world-frame errors (ex, ey, eθ) per replication."""
    steps = round(total / ((speed or rate) * sim.dt))
    d, w, th0 = speed * sim.dt, rate * sim.dt, 0.7
    start = replace(sim.robots[0], x=10.0, y=10.0, theta=th0)
    out = []
    for _ in range(N_REP):
        est = np.array([start.x, start.y, th0])
        prev = start
        for k in range(1, steps + 1):
            cur = replace(start, x=start.x + k * d * math.cos(th0), y=start.y + k * d * math.sin(th0),
                          theta=th0 + k * w)
            sim.robots[0] = cur
            o = sim._odometry(0, prev, d)
            c, s = math.cos(est[2]), math.sin(est[2])
            est += (c * o.dx.value - s * o.dy.value, s * o.dx.value + c * o.dy.value, o.dtheta.value)
            prev = cur
        out.append(est - (prev.x, prev.y, prev.theta))
    return np.array(out)


def f_interval(m):
    return stats.f.ppf(LEVEL / 2, m, m), stats.f.ppf(1 - LEVEL / 2, m, m)


def chi2_ok(sum_sq, m, var):
    lo, hi = stats.chi2.ppf(LEVEL / 2, m), stats.chi2.ppf(1 - LEVEL / 2, m)
    return lo <= sum_sq / var <= hi


@pytest.mark.statistical
def test_position_drift_variance_does_not_depend_on_dt():
    length = 20.0
    coarse, fine = make_sim(0.5, 11), make_sim(0.25, 12)
    q = coarse.p_slam["odom_var_rate_xy"]
    e_a = accumulated_errors(coarse, 1.0, 0.0, length)
    e_b = accumulated_errors(fine, 1.0, 0.0, length)
    assert not e_a[:, 2].any() and not e_b[:, 2].any()  # no heading noise on a straight path
    m = 2 * N_REP
    ss_a, ss_b = (e_a[:, :2] ** 2).sum(), (e_b[:, :2] ** 2).sum()
    ratio, (lo, hi) = (ss_b / m) / (ss_a / m), f_interval(m)
    print(f"R5-38 xy: s2(dt=0.5) = {ss_a / m:.5f}, s2(dt=0.25) = {ss_b / m:.5f}, q*D = {q * length:.5f} m^2, "
          f"ratio = {ratio:.4f}, F({m},{m}) {1 - LEVEL:.0%} interval [{lo:.4f}, {hi:.4f}]")
    assert lo <= ratio <= hi
    assert not lo <= 0.5 <= hi  # power: the old form σ ∝ d_k would fail here
    assert chi2_ok(ss_a, m, q * length) and chi2_ok(ss_b, m, q * length)


@pytest.mark.statistical
def test_heading_drift_variance_does_not_depend_on_dt():
    angle = 3.0
    coarse, fine = make_sim(0.5, 21), make_sim(0.25, 22)
    q = coarse.p_slam["odom_var_rate_theta"]
    e_a = accumulated_errors(coarse, 0.0, 1.0, angle)[:, 2]
    e_b = accumulated_errors(fine, 0.0, 1.0, angle)[:, 2]
    m = N_REP
    ss_a, ss_b = (e_a ** 2).sum(), (e_b ** 2).sum()
    ratio, (lo, hi) = (ss_b / m) / (ss_a / m), f_interval(m)
    print(f"R5-38 theta: s2(dt=0.5) = {ss_a / m:.6f}, s2(dt=0.25) = {ss_b / m:.6f}, q*Theta = {q * angle:.6f}, "
          f"ratio = {ratio:.4f}, F({m},{m}) {1 - LEVEL:.0%} interval [{lo:.4f}, {hi:.4f}]")
    assert lo <= ratio <= hi
    assert not lo <= 0.5 <= hi
    assert chi2_ok(ss_a, m, q * angle) and chi2_ok(ss_b, m, q * angle)
