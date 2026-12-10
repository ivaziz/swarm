"""M02 oracle tests for the read-operation covariances and the operator form (R5-61, R5-62; SOFTWARE_INTERFACES §1.3).

The oracles do not reuse the estimator's SE(2) helpers: poses are composed as homogeneous matrices and every
covariance is the central-difference propagation of a joint covariance taken from an independent full CS-1 solve.
All covariances below are anisotropic test data, so that a missing rotation cannot hide behind an isotropic block.
"""
import math
from types import MappingProxyType

import numpy as np
import pytest

from swarmsim import cslam
from swarmsim.core.state import FIELDS, fresh, xi_hash
from swarmsim.simulator import LoopClosure, invert
from swarmsim.units import METRES, Quantity

from .test_cslam import PARAMS, Bot, observation, plan_of, rp

pytestmark = pytest.mark.gate("P3")
ODO = np.array([[0.020, 0.006, 0.002], [0.006, 0.005, -0.001], [0.002, -0.001, 0.003]])  # odometry covariance
REL = np.array([[0.04, 0.015], [0.015, 0.01]])  # anchor o_rel covariance
MOVE = np.array([0.5, 0.1, 0.3])  # per-step odometry mean, turning (test data)


# ---------------------------------------------------------------- independent SE(2) and numeric propagation

def mat(p):
    c, s = math.cos(p[2]), math.sin(p[2])
    return np.array([[c, -s, p[0]], [s, c, p[1]], [0.0, 0.0, 1.0]])


def vec(t):
    return np.array([t[0, 2], t[1, 2], math.atan2(t[1, 0], t[0, 0])])


def compose(a, b):
    return vec(mat(a) @ mat(b))


def rel(a, b):
    return vec(np.linalg.inv(mat(a)) @ mat(b))


def propagate(f, x, cov, h=1e-6):
    """J cov Jᵀ with J the central-difference Jacobian of f at x (angle outputs wrapped)."""
    f0 = np.atleast_1d(f(x))
    jac = np.zeros((f0.size, x.size))
    for n in range(x.size):
        e = np.zeros(x.size)
        e[n] = h
        d = np.atleast_1d(f(x + e)) - np.atleast_1d(f(x - e))
        if f0.size == 3:
            d[2] = (d[2] + math.pi) % (2 * math.pi) - math.pi
        jac[:, n] = d / (2 * h)
    return jac @ cov @ jac.T


def close(a, b):
    return np.allclose(a, b, rtol=1e-6, atol=1e-9)


def full(m, kernel=PARAMS["lc_kernel"]):
    """Independent full CS-1 re-solve of every graph m holds: node index, means and joint covariance."""
    p = np.diag([PARAMS["pose_sigma_xy"] ** 2] * 2 + [PARAMS["pose_sigma_theta"] ** 2])
    keys, y, sigma, _, _ = cslam.solve_cs1(m["graphs"], p, Quantity(kernel ** 2, cslam.DIMENSIONLESS))
    return {k: n for n, k in enumerate(keys)}, y, sigma


def blk(sigma, a, b):
    return sigma[3 * a:3 * a + 3, 3 * b:3 * b + 3]


# ---------------------------------------------------------------- scenario: closure solve, then leaf extensions

@pytest.fixture(scope="module")
def leafed():
    """Robot 0 solves with robot 1's graph and one closure at k = 3, then extends its chain by leaves to k = 7."""
    t0, t1 = np.array([0.0, 0.0, 0.4]), np.array([0.5, 3.0, -0.2])
    b0, b1 = Bot(0, t0), Bot(1, t1 + np.array([0.2, -0.1, 0.05]))
    b0.step((MOVE, ODO)), b1.step((MOVE, ODO))
    z = rp(rel(compose(compose(t0, MOVE), MOVE), compose(compose(t1, MOVE), MOVE)), ODO)
    b0.step((MOVE, ODO), [LoopClosure(1, 2, 2, z)])
    b1.step((MOVE, ODO), [LoopClosure(0, 2, 2, invert(z))])
    b0.step((MOVE, ODO), deliveries=b1.send())
    solved = b0.m["solved"]
    assert b0.m["active"] == ((0, 1, 2),)
    for _ in range(4):  # k = 4 .. 7: keyframes at 4 and 6 are leaves; δ_7 is non-zero
        b0.step((MOVE, ODO))
    m = b0.m
    assert m["solved"] == solved and m["graphs"][0]["nodes"] == (0, 2, 4, 6)  # no re-solve: the leaf path ran
    return m


def test_leaf_extension_equals_full_resolve_including_cross0(leafed):
    m = leafed
    idx, y, sigma = full(m)
    nodes = m["graphs"][0]["nodes"]
    for n, k in enumerate(nodes):
        assert close(m["est"][0]["mean"][n], y[idx[0, k]]) and close(m["est"][0]["cov"][n], blk(sigma, idx[0, k], idx[0, k]))
    assert close(m["cross0"], blk(sigma, idx[0, 0], idx[0, nodes[-1]]))  # kills M8 (cross0 not propagated)


def test_get_pose_covariances_match_numeric_propagation(leafed):
    """§1.3: own = x_node(n) ⊕ δ_k with x_node(n) = y(i,0)⁻¹ ⊕ y(i,n); W = y(i,n) ⊕ δ_k. Kills M1 and M9."""
    m = leafed
    idx, y, sigma = full(m)
    a, b = idx[0, 0], idx[0, m["graphs"][0]["nodes"][-1]]
    joint = np.zeros((9, 9))
    joint[:6, :6] = np.block([[blk(sigma, a, a), blk(sigma, a, b)], [blk(sigma, b, a), blk(sigma, b, b)]])
    joint[6:, 6:] = m["delta_cov"]
    assert not np.allclose(m["delta_cov"][:2, :2], m["delta_cov"][0, 0] * np.eye(2))  # anisotropic Σ_δ
    x = np.concatenate([y[a], y[b], m["delta"]])
    for frame, f in (("own", lambda v: compose(rel(v[:3], v[3:6]), v[6:])), ("W", lambda v: compose(v[3:6], v[6:]))):
        p = cslam.get_pose(m, frame)
        assert close([p.x.value, p.y.value, p.theta.value], f(x))
        s = propagate(f, x, joint)
        assert close(p.cov.pp.value, s[:2, :2]) and close(p.cov.ptheta.value, s[:2, 2:])
        assert close(p.cov.thetatheta.value, s[2, 2]), frame


def test_derive_position_rotates_sigma_rel_into_world(leafed):
    """CS-3 covariance: first-order propagation of the node's world pose and R Σ_rel Rᵀ (§1.3). Kills M2."""
    m = leafed
    idx, y, sigma = full(m)
    k = m["graphs"][0]["nodes"][-1]
    yn = y[idx[0, k]]
    assert abs(math.sin(2 * yn[2])) > 0.1  # heading far from a multiple of π/2, so an unrotated Σ_rel differs
    an = cslam.Anchor(0, k, Quantity(1.2, METRES), Quantity(-0.4, METRES), Quantity(REL.copy(), METRES ** 2))
    (d,) = cslam.derive_position(m, [an])
    joint = np.zeros((5, 5))
    joint[:3, :3], joint[3:, 3:] = blk(sigma, idx[0, k], idx[0, k]), REL

    def f(v):
        return compose(v[:3], [v[3], v[4], 0.0])[:2]

    x = np.concatenate([yn, [1.2, -0.4]])
    assert d.status == "ok" and close([d.x.value, d.y.value], f(x)) and close(d.cov.value, propagate(f, x, joint))


# ---------------------------------------------------------------- get_transform: plan branch and refined status

def test_plan_branch_takes_t_iw_from_the_solve_not_from_the_plan():
    """1.1 prior-only branch: T^{iW} from i's own solve (prior: ξ_{i,0} x), T^{Wj} = plan[j]. Robot 0 starts away
    from its plan pose, so plan[i] used as i's own start would show (kills M6; DECISION_LOG 92 (a) plan-use rule)."""
    plan = {0: (1.0, 2.0, 0.3), 1: (4.0, -1.0, -0.6)}
    start = np.array([1.4, 1.7, 0.55])
    b0 = Bot(0, start, {**PARAMS, "deployment_plan": plan_of(plan)})
    b0.step(np.zeros(3))
    w = cslam.get_pose(b0.m, "W")
    assert close([w.x.value, w.y.value, w.theta.value], start)  # own pose from ξ_{i,0} x, not plan[0]
    t = cslam.get_transform(b0.m, 0, 1)
    p = np.diag([PARAMS["pose_sigma_xy"] ** 2] * 2 + [PARAMS["pose_sigma_theta"] ** 2])
    x = np.concatenate([start, plan[1]])
    s = propagate(lambda v: rel(v[:3], v[3:]), x, np.block([[p, np.zeros((3, 3))], [np.zeros((3, 3)), p]]))
    assert t.status == "prior-only" and close([t.tx.value, t.ty.value, t.phi.value], rel(start, np.array(plan[1])))
    assert close(t.cov.pp.value, s[:2, :2]) and close(t.cov.ptheta.value, s[:2, 2:]) and close(t.cov.thetatheta.value, s[2, 2])


def test_refined_status_counts_only_kernel_active_closures():
    """A closure that the robust kernel rejects attaches but does not refine T^{ij} (§1.3). Kills M7."""
    params = {**PARAMS, "lc_kernel": 3.0}
    t0, t1 = np.array([0.0, 0.0, 0.0]), np.array([0.0, 3.0, 0.0])
    b0, b1 = Bot(0, t0, params), Bot(1, t1, params)
    b0.step((MOVE, ODO)), b1.step((MOVE, ODO))
    good = rel(compose(compose(t0, MOVE), MOVE), compose(compose(t1, MOVE), MOVE))
    z = rp(good + np.array([4.0, -3.0, 1.0]), ODO)  # outlier closure (test data)
    b0.step((MOVE, ODO), [LoopClosure(1, 2, 2, z)])
    b1.step((MOVE, ODO), [LoopClosure(0, 2, 2, invert(z))])
    b0.step((MOVE, ODO), deliveries=b1.send())
    assert cslam.attached(b0.m["graphs"]) == [(0, 1, 2)] and b0.m["active"] == ()
    assert cslam.get_transform(b0.m, 0, 1).status == "prior-only"


# ---------------------------------------------------------------- R5-61: update leaves its input snapshot unchanged

def snapshot_hash(xi):
    return xi_hash({**{f: None for f in FIELDS}, **xi})


def test_update_leaves_the_input_snapshot_unchanged():
    """The Core hands one ξ_{i,t} to every SF-3 operator in turn (M05), so 𝕌^map must not write into it. Three
    robots, closures at every keyframe, every graph delivered to every peer, keyframes that re-solve and leaves."""
    starts = {0: np.array([0.0, 0.0, 0.4]), 1: np.array([0.5, 3.0, -0.2]), 2: np.array([-2.0, 1.0, 1.1])}
    bots = {j: Bot(j, s + 0.1 * np.array([1.0, -1.0, 0.5])) for j, s in starts.items()}
    truth = dict(starts)
    outbox = []
    for k in range(1, 9):
        truth = {j: compose(p, MOVE) for j, p in truth.items()}
        pairs = [(0, 1), (1, 2)] if k % 4 == 2 else [(0, 2)] if k % 4 == 0 else []
        inbox = list(outbox)
        outbox = []
        for j, bot in bots.items():
            lcs = []
            for a, b in pairs:
                if j in (a, b):
                    z = rp(rel(truth[a], truth[b]), ODO)
                    lcs.append(LoopClosure(b, k, k, z) if j == a else LoopClosure(a, k, k, invert(z)))
            obs = observation(j, k, rp(MOVE, ODO), lcs)
            dels = tuple(msg for msg in inbox if msg.sender != j)
            before, copy = snapshot_hash(bot.xi), fresh(bot.xi)
            out = bot.op.update(MappingProxyType(bot.xi), None, obs, dels, {})
            assert snapshot_hash(bot.xi) == before, f"robot {j}, k = {k}: update changed its input snapshot"
            assert snapshot_hash(copy) == before
            bot.k = k
            bot.xi.update(fresh(out))
        for bot in bots.values():
            outbox += bot.send()
    assert all(len(b.m["graphs"]) == 3 and b.m["active"] for b in bots.values())
