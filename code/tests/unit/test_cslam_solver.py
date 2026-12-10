"""M02 CS-1 solver: sparse KKT against the dense reference (R5-64), its cost at 3 × 200 poses, and the not-converged
exits of Gauss–Newton (R5-68) and of the active-set loop (R5-71). SOFTWARE_INTERFACES §1.3 is_healthy."""
import math
import time

import numpy as np
import pytest

from swarmsim import cslam
from swarmsim.units import DIMENSIONLESS, STEP, Quantity

from . import test_cslam as T
from . import test_cslam_oracles as O
from .test_cslam_oracles import leafed  # noqa: F401  (fixture, instantiated under the dense check below)

pytestmark = pytest.mark.gate("P3")
INF = Quantity(math.inf, DIMENSIONLESS)


# ---------------------------------------------------------------- dense reference: the b4ef5ed solve, unchanged

def dense_kkt(y, factors):
    n = y.size
    h, g, rows, rhs = np.zeros((n, n)), np.zeros(n), [], []
    for f in factors:
        r, ja, jb = cslam._residual(y, f)
        s = f[3]
        zero = np.diag(s) == 0.0
        jac = np.zeros((3, n))
        jac[:, 3 * f[1]:3 * f[1] + 3] = jb
        if ja is not None:
            jac[:, 3 * f[0]:3 * f[0] + 3] += ja
        free = ~zero
        if free.any():
            om = np.linalg.inv(s[np.ix_(free, free)])
            h += jac[free].T @ om @ jac[free]
            g += jac[free].T @ om @ r[free]
        if zero.any():
            rows.append(jac[zero])
            rhs.append(r[zero])
    a = np.vstack(rows) if rows else np.zeros((0, n))
    c = np.concatenate(rhs) if rhs else np.zeros(0)
    k = np.block([[h, a.T], [a, np.zeros((a.shape[0], a.shape[0]))]])
    return k, np.concatenate([-g, -c])


def dense_gauss_newton(y, factors):
    prev = math.inf
    while True:
        k, rhs = dense_kkt(y, factors)
        dx = np.linalg.solve(k, rhs)[:y.size].reshape(-1, 3)
        y = y + dx
        y[:, 2] = [cslam.wrap(t) for t in y[:, 2]]
        step = float(np.abs(dx).max())
        if step <= cslam.convergence_tol(y) or step >= prev:
            break
        prev = step
    k, _ = dense_kkt(y, factors)
    sigma = np.linalg.inv(k)[:y.size, :y.size]
    return y, 0.5 * (sigma + sigma.T)


CS1_TESTS = [T.test_cs1_consistent_graph_recovers_ground_truth_within_convergence_criterion,
             T.test_cs1_one_outlier_inter_robot_closure_stays_within_criterion_of_outlier_free_solution,
             T.test_zero_variance_components_are_equality_constraints]
ORACLES = [O.test_leaf_extension_equals_full_resolve_including_cross0, O.test_get_pose_covariances_match_numeric_propagation,
           O.test_derive_position_rotates_sigma_rel_into_world]
ORACLES_NO_FIXTURE = [O.test_plan_branch_takes_t_iw_from_the_solve_not_from_the_plan,
                      O.test_refined_status_counts_only_kernel_active_closures,
                      O.test_update_leaves_the_input_snapshot_unchanged]


def test_sparse_solve_agrees_with_the_dense_solve_on_cs1_tests_and_oracles(monkeypatch, request):
    """Every Gauss–Newton solve that the CS-1 tests and the oracles run is repeated with the dense reference from the
    same start; y must agree to the convergence criterion and Σ to rounding (R5-64)."""
    sparse_gn, worst = cslam._gauss_newton, {"y": 0.0, "sigma": 0.0, "n": 0}

    def both(y0, factors):
        y, sigma, converged = sparse_gn(y0.copy(), factors)
        yd, sd = dense_gauss_newton(y0.copy(), factors)
        dy, ds = float(np.abs(T.ang(y - yd)).max()), float(np.abs(sigma - sd).max() / max(1.0, np.abs(sd).max()))
        assert dy <= cslam.convergence_tol(yd) and ds <= 1e-9, (dy, ds)
        worst.update(y=max(worst["y"], dy), sigma=max(worst["sigma"], ds), n=worst["n"] + 1)
        return y, sigma, converged

    monkeypatch.setattr(cslam, "_gauss_newton", both)
    for t in CS1_TESTS + ORACLES_NO_FIXTURE:
        t()
    m = request.getfixturevalue("leafed")  # built now, so its solves go through the check too
    for t in ORACLES:
        t(m)
    print(f"sparse vs dense: {worst['n']} Gauss-Newton solves, max |y_s - y_d| = {worst['y']:.3e}, "
          f"max relative |Σ_s - Σ_d| = {worst['sigma']:.3e}")
    assert worst["n"] > 20


def test_cs1_solve_at_3_x_200_poses_is_sparse(capsys):
    """R5-64 regression at 3 × 200 poses (597 closures). The dense solve took 32.2 s on the M-series Mac at b4ef5ed;
    the budget is test data, set well above the sparse time and well below the dense one."""
    _, graphs, init = T.truth_graphs(nodes=tuple(range(0, 400, 2)))
    t = time.perf_counter()
    keys, y, sigma, active, converged = cslam.solve_cs1(graphs, T.S, INF, init)
    dt = time.perf_counter() - t
    with capsys.disabled():  # uncaptured, so every CI log shows the runner's solve time
        print(f"\nCS-1 3 x 200 poses ({len(keys)} nodes, {len(active)} closures): one sparse solve {dt:.2f} s")
    assert converged and len(keys) == 600 and len(active) == 597 and sigma.shape == (1800, 1800)
    assert dt < 10.0


# ---------------------------------------------------------------- not-converged exits (R5-68, R5-71)

def test_gauss_newton_stall_is_reported_by_is_healthy(monkeypatch):
    """With an unreachable tolerance the loop can only leave through 'step stopped shrinking' (R5-68)."""
    good = T.Bot(0, (0.0, 0.0, 0.0))
    good.step(np.zeros(3))
    h = cslam.is_healthy(good.m, Quantity(1, STEP))
    assert h.healthy and h.converged and good.m["converged"] is True
    monkeypatch.setattr(cslam, "convergence_tol", lambda y: -1.0)
    bot = T.Bot(0, (0.0, 0.0, 0.0))
    bot.step(np.zeros(3))
    h = cslam.is_healthy(bot.m, Quantity(1, STEP))
    assert bot.m["converged"] is False and not h.converged and not h.healthy and h.cov_ok


def test_active_set_cycle_exit_is_not_converged_and_returns_the_solved_set(monkeypatch):
    """A kernel that rejects every closure at the solution with them and keeps them at the solution without them
    drives the cycle {c} -> {} -> {c}. The returned active set is the one y was solved with, flagged not converged,
    and the refined status follows that set (R5-71; §1.3)."""
    b0, b1 = T.two_robots_with_closure()
    solves = []
    gn = cslam._gauss_newton

    def counted(y, factors):
        solves.append(len(factors))
        return gn(y, factors)

    monkeypatch.setattr(cslam, "_gauss_newton", counted)
    b0.op.c2 = Quantity(9.0, DIMENSIONLESS)  # a finite kernel (test data)
    monkeypatch.setattr(cslam, "_norm2", lambda y, f: 1e6 if len(solves) % 2 else 0.0)
    b0.step(np.array([0.5, 0.0, 0.0]), deliveries=b1.send())
    assert cslam.attached(b0.m["graphs"]) == [(0, 1, 2)] and len(solves) == 2
    assert b0.m["active"] == () and b0.m["converged"] is False
    assert not cslam.is_healthy(b0.m, Quantity(3, STEP)).healthy
    assert cslam.get_transform(b0.m, 0, 1).status == "prior-only"


# ---------------------------------------------------------------- loop termination (M02-2), leaf flag (R5-72), R5-48

TWO_NODES = (np.zeros((2, 3)), [(None, 0, np.array([1.0, 2.0, 0.3]), T.S), (0, 1, np.array([1.0, 0.0, 0.4]), T.S)])


def scripted_kkt(monkeypatch, script):
    """Replace _kkt: call c (0-based) returns script(c, real system) and is counted."""
    calls, real = [], cslam._kkt

    def kkt(y, factors):
        calls.append(len(calls))
        return script(len(calls) - 1, *real(y, factors))

    monkeypatch.setattr(cslam, "_kkt", kkt)
    return calls


@pytest.mark.parametrize("nan_at", [0, 1])
def test_gauss_newton_non_finite_step_exits_not_converged_with_the_last_finite_iterate(monkeypatch, nan_at):
    """A NaN step made both exit tests false, so the loop never ended (M02-2). Now it exits, converged = false, and y
    is the last finite iterate. The NaN is scripted into the right-hand side of Gauss–Newton call nan_at."""
    y0, factors = TWO_NODES
    calls = scripted_kkt(monkeypatch, lambda c, k, rhs: (k, np.full_like(rhs, np.nan) if c == nan_at else rhs))
    y, sigma, converged = cslam._gauss_newton(y0, factors)
    assert converged is False and len(calls) == nan_at + 2  # nan_at finite steps, the NaN one, the covariance
    assert np.all(np.isfinite(y)) and np.all(np.isfinite(sigma))
    if nan_at == 0:
        assert np.array_equal(y, y0)
    else:  # one real step from y0
        monkeypatch.undo()
        k, rhs = cslam._kkt(y0, factors)
        expect = y0 + cslam.splu(k).solve(rhs)[:y0.size].reshape(-1, 3)
        expect[:, 2] = [cslam.wrap(t) for t in expect[:, 2]]
        assert np.array_equal(y, expect)


def test_gauss_newton_iteration_cap_stops_a_slowly_contracting_loop(monkeypatch):
    """Scripted steps 0.9^c never stall and reach the tolerance only after about 170 steps. The cap
    n_max = 1 + ⌈log2(s_1 / τ_1)⌉ stops the loop and reports converged = false (M02-2)."""
    y0 = np.zeros((2, 3))
    calls = scripted_kkt(monkeypatch, lambda c, k, rhs: (cslam.sparse.identity(6, format="csc"), np.full(6, 0.9 ** c)))
    _, _, converged = cslam._gauss_newton(y0, TWO_NODES[1])
    n_max = 1 + math.ceil(math.log2(1.0) - math.log2(cslam.convergence_tol(np.ones((2, 3)))))
    assert converged is False and len(calls) == n_max + 1 and n_max == 27


def test_active_set_loop_is_capped_at_l_plus_one_passes(monkeypatch):
    """Two closures, scripted kernel sets {a, b} -> {a} -> {b} -> {} never repeat within L + 1 = 3 passes. The cap
    returns the set solved in pass 3, not converged (M02-2). Without it the loop would run a fourth pass."""
    _, graphs, init = T.truth_graphs(n_robots=2, nodes=(0, 2, 4))
    assert cslam.attached(graphs) == [(0, 1, 2), (0, 1, 4)]
    solves, gn = [], cslam._gauss_newton

    def counted(y, factors):
        solves.append(len(factors))
        return gn(y, factors)

    keep = {1: {1}, 2: {2}, 3: set(), 4: {1, 2}}  # pass -> node index ia of the closures the kernel keeps
    monkeypatch.setattr(cslam, "_gauss_newton", counted)
    monkeypatch.setattr(cslam, "_norm2", lambda y, f: 0.0 if f[0] in keep[len(solves)] else 1e6)
    _, _, _, active, converged = cslam.solve_cs1(graphs, T.S, Quantity(9.0, DIMENSIONLESS), init)
    assert len(solves) == 3 and active == frozenset({(0, 1, 4)}) and converged is False


def test_leaf_extension_keeps_the_converged_flag_of_the_solve_it_extends(monkeypatch):
    """R5-72: stall the first solve, then add only leaf nodes. No re-solve runs, so the flag stays false."""
    monkeypatch.setattr(cslam, "convergence_tol", lambda y: -1.0)
    bot = T.Bot(0, (0.0, 0.0, 0.0))
    bot.step(np.zeros(3))
    assert bot.m["converged"] is False
    monkeypatch.undo()  # a re-solve now would converge, so a flag reset would show
    solves, solve = [], cslam.solve_cs1
    monkeypatch.setattr(cslam, "solve_cs1", lambda *a: solves.append(1) or solve(*a))
    key = bot.m["solved"]
    for _ in range(6):
        bot.step(np.array([0.5, 0.0, 0.1]))
    assert len(bot.m["graphs"][0]["nodes"]) == 4 and not solves and bot.m["solved"] == key
    assert bot.m["converged"] is False and not cslam.is_healthy(bot.m, Quantity(bot.k, STEP)).healthy


def test_tiny_positive_variance_is_a_soft_factor_not_an_equality_constraint():
    """R5-48 is an exact-zero test: a variance of 1e-12 is a soft factor (no row of A) and leaves its variance in Σ."""
    tiny = np.diag([1e-12, 0.01, 0.0025])
    y0, factors = np.zeros((2, 3)), [TWO_NODES[1][0], (0, 1, np.array([1.0, 0.0, 0.4]), tiny)]
    k, _ = cslam._kkt(y0, factors)
    assert k.shape == (6, 6)
    still = [TWO_NODES[1][0], (0, 1, np.array([1.0, 0.0, 0.4]), np.diag([0.0, 0.01, 0.0025]))]
    assert cslam._kkt(y0, still)[0].shape == (7, 7)  # the exact zero is a constraint row
