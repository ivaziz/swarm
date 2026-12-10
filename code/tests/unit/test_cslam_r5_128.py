"""R5-128: an odometry factor whose covariance is singular in a direction that is not a coordinate axis (q_xy = 0,
q_θ > 0: heading noise alone drives the position block) is applied as an equality constraint in that direction
(SOFTWARE_INTERFACES §1.1), through the covariance form of the KKT system, not by inverting the covariance."""
import numpy as np
import pytest

from swarmsim import cslam
from swarmsim.units import STEP, Quantity

from . import test_cslam as T

pytestmark = pytest.mark.gate("P3")


def heading_only_sigma(steps, q_theta):
    """Σ_δ composed as §1.1 does it from per-step increments with cov diag(0, 0, q_θ · |Δθ|)."""
    d, s = np.zeros(3), np.zeros((3, 3))
    for o in steps:
        d, j1, j2 = cslam.oplus(d, o)
        s = j1 @ s @ j1.T + j2 @ np.diag([0.0, 0.0, q_theta * abs(o[2])]) @ j2.T
    return d, 0.5 * (s + s.T)


def test_rank_deficient_non_axis_factor_gives_the_tree_covariance_and_a_zero_residual_in_its_null_space():
    """Prior on node 0, one odometry factor with a rank-1 Σ that has no zero on its diagonal (the R5-128 case). On a
    tree the exact answer is known: zero residual, and Σ_1 = M Σ_0 Mᵀ + J_b⁻¹ S J_b⁻ᵀ with M = −J_b⁻¹ J_a."""
    z, s = heading_only_sigma([np.array([0.5, 0.0, 0.2]), np.array([0.5, 0.0, 0.0])], 0.01)
    assert np.all(np.diag(s) > 0) and np.linalg.matrix_rank(s) == 1  # the case the exact-zero test (R5-48) missed
    prior = np.array([1.0, 2.0, 0.3])
    factors = [(None, 0, prior, T.S), (0, 1, z, s)]
    y, sigma, converged = cslam._gauss_newton(np.zeros((2, 3)), factors)
    assert converged
    r, ja, jb = cslam._residual(y, factors[1])
    assert np.abs(r).max() <= cslam.convergence_tol(y)
    jbi = np.linalg.inv(jb)
    m = -jbi @ ja
    expect = m @ T.S @ m.T + jbi @ s @ jbi.T
    assert np.abs(sigma[3:, 3:] - expect).max() <= 1e-9 * np.abs(expect).max()
    _, vecs = np.linalg.eigh(s)  # null directions of S (test-side only): node 1 is rigid to node 0 along them
    null = jbi @ vecs[:, :2]
    rigid = m @ T.S @ m.T
    assert np.abs(null.T @ (sigma[3:, 3:] - rigid) @ null).max() <= 1e-9 * np.abs(expect).max()


def test_heading_only_odometry_with_closures_runs_through_the_operator_without_raising():
    """xy0 regression on the operator path: q_xy = 0, q_θ > 0, two robots that turn then drive straight in each
    s_kf = 2 interval (a rank-1 odometry factor with no zero on its diagonal), a closure at every keyframe and the
    graphs exchanged, so CS-1 re-solves over those factors. Before R5-128 this raised LinAlgError in _kkt."""
    truth = [np.array([0.0, 0.0, 0.0]), np.array([0.0, 3.0, 0.0])]
    bots = [T.Bot(0, truth[0]), T.Bot(1, truth[1])]
    for k in range(1, 9):
        o = np.array([0.5, 0.0, 0.2 if k % 2 else 0.0])
        cov = np.diag([0.0, 0.0, 0.01 * abs(o[2])])
        truth = [cslam.oplus(t, o)[0] for t in truth]
        z = T.rp(cslam.between(truth[0], truth[1])[0])
        lc = ([T.LoopClosure(1, k, k, z)], [T.LoopClosure(0, k, k, T.invert(z))]) if k % 2 == 0 else ([], [])
        sent = [b.send() if k > 1 else [] for b in bots]
        bots[0].step((o, cov), lc[0], deliveries=sent[1])
        bots[1].step((o, cov), lc[1], deliveries=sent[0])
    for b in bots:
        assert b.m["active"] and b.m["converged"] is True
        assert cslam.is_healthy(b.m, Quantity(b.k, STEP)).healthy
