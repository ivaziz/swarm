"""M04 anchoring, the two metamorphic relations of the TEST_PLAN CS-3 row (P3_BRIEFS §7 (b); COLLABORATIVE_SLAM CS-3;
SOFTWARE_INTERFACES §1.3 `derive_position`).

(1) "After a loop closure changes T^{Wi}, every derived p_W(e) moves by the same transform." The closure changes only
T^{W1} when robot 1's odometry has zero variance (equality factors, R5-48), so its chain is rigid and every anchor on
every node of robot 1 must move by the one transform y_after(1, 0) ⊕ y_before(1, 0)⁻¹. `test_cslam_anchoring` checks
rigidity per node only.
(2) "A global rigid transform applied to the frame moves all positions identically." Every start pose is moved by G;
odometry and closures are relative and stay as they are. Each derived position must then be G applied to the original,
and its covariance R(G) Σ R(G)ᵀ.
Tolerance: CS-1 stops at a step of √ε_mach · max(1, max |y|) (`cslam.convergence_tol`), and two solves from different
start points may differ by a few such steps; 10 · convergence_tol bounds that and is far below any
anchor offset (test choice, not a model value).
"""
import numpy as np
import pytest

from swarmsim import cslam
from swarmsim.simulator import LoopClosure, invert

from .test_cslam import Bot, rp
from .test_cslam_anchoring import STEP, anchors, xy

pytestmark = pytest.mark.gate("P3")
T0, T1 = np.array([0.0, 0.0, 0.0]), np.array([0.0, 3.0, 0.0])
OFF = np.array([0.3, -0.2, 0.05])   # robot 1's start estimate is off (test data, as in SCN-11)
G = np.array([4.0, -7.0, 2.1])      # an arbitrary global rigid transform (test data)


def scenario(t0, t1, odo1=STEP):
    """SCN-11 script: robot 1 derives anchors on its nodes 0 and 2 before and after robot 0's graph brings the closure."""
    b0, b1 = Bot(0, t0), Bot(1, cslam.oplus(t1, OFF)[0])
    b0.step(STEP), b1.step(odo1)
    p0 = cslam.oplus(cslam.oplus(t0, STEP)[0], STEP)[0]
    z = rp(cslam.between(p0, cslam.oplus(cslam.oplus(t1, STEP)[0], STEP)[0])[0])
    b0.step(STEP, [LoopClosure(1, 2, 2, z)])
    b1.step(odo1, [LoopClosure(0, 2, 2, invert(z))])
    a = anchors((0, 2))
    before, y_before = cslam.derive_position(b1.m, a), b1.m["est"][1]["mean"][0].copy()
    b1.step(odo1, deliveries=b0.send())
    assert b1.m["active"] == ((0, 1, 2),)
    return before, cslam.derive_position(b1.m, a), y_before, b1.m["est"][1]["mean"][0], b1.m


def point(t, p):
    return cslam.oplus(t, [p[0], p[1], 0.0])[0][:2]


def test_cs3_closure_moves_every_anchor_of_a_rigid_chain_by_one_transform():
    exact = (STEP, np.zeros((3, 3)))
    before, after, yb, ya, m = scenario(T0, T1, exact)
    shift = cslam.oplus(ya, cslam.between(yb, np.zeros(3))[0])[0]   # y_after(1, 0) ⊕ y_before(1, 0)⁻¹
    assert np.linalg.norm(shift) > 0.01                                # the closure did move T^{W1}
    tol = 10 * cslam.convergence_tol(m["est"][1]["mean"])
    for d0, d1 in zip(before, after):
        assert np.allclose(xy(d1), point(shift, xy(d0)), rtol=0, atol=tol)


def test_cs3_global_rigid_transform_moves_all_positions_identically():
    ref = scenario(T0, T1)
    moved = scenario(cslam.oplus(G, T0)[0], cslam.oplus(G, T1)[0])
    r = np.array([[np.cos(G[2]), -np.sin(G[2])], [np.sin(G[2]), np.cos(G[2])]])
    tol = 10 * cslam.convergence_tol(moved[4]["est"][1]["mean"])
    for ds, gs in ((ref[0], moved[0]), (ref[1], moved[1])):
        for d, g in zip(ds, gs):
            assert d.status == g.status == "ok"
            assert np.allclose(xy(g), point(G, xy(d)), rtol=0, atol=tol)
            assert np.allclose(g.cov.value, r @ d.cov.value @ r.T, rtol=0, atol=tol)
