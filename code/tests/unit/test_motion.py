"""M23 planner (P3_BRIEFS §6; SOFTWARE_INTERFACES §1.1 R5-19, R5-23, R5-37 (b)): optimality and the canonical
path against brute force, independence of the neighbour order, admissible heuristic, endpoints, path-risk bounds
and unit tags."""
from fractions import Fraction
import itertools

import numpy as np
import pytest
from hypothesis import example, given, settings, strategies as st

from swarmsim import motion
from swarmsim.motion import plan
from swarmsim.units import DIMENSIONLESS, METRES, Quantity, UnitError

pytestmark = pytest.mark.gate("P3")
ELL = 0.5  # test input, not a model parameter


def M(v):
    return Quantity(float(v), METRES)


def lam(v):
    return Quantity(float(v), DIMENSIONLESS)


def centre(c, ell=ELL):
    return (M((c[1] + 0.5) * ell), M((c[0] + 0.5) * ell))


@st.composite
def grids(draw, max_rows=3, max_cols=4):
    rows, cols = draw(st.integers(1, max_rows)), draw(st.integers(1, max_cols))
    bits = st.lists(st.integers(0, 1), min_size=rows * cols, max_size=rows * cols)
    occ, u, r, l = (np.array(draw(bits)).reshape(rows, cols) for _ in range(4))
    occ = occ & np.array(draw(bits)).reshape(rows, cols)  # about a quarter occupied
    cells = [(i, j) for i in range(rows) for j in range(cols)]
    s, g = draw(st.sampled_from(cells)), draw(st.sampled_from(cells))
    occ[s] = occ[g] = 0
    lp = draw(st.one_of(st.sampled_from([0.0, 0.5, 1.0, 2.0, 1 / 3]), st.floats(0, 4)))
    return occ.astype(bool), u, r, l, s, g, lp


def brute(occ, u, r, l, s, g, lp):
    """Every simple 4-connected path; minimum N + λ R, then the lexicographically smallest cell sequence."""
    rows, cols = occ.shape
    rho, lp, out = u + r + l, Fraction(lp), []

    def dfs(path):
        c = path[-1]
        if c == g:
            out.append((len(path) - 1 + lp * sum(int(rho[m]) for m in path[1:]), path[:]))
            return
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            n = (c[0] + dr, c[1] + dc)
            if 0 <= n[0] < rows and 0 <= n[1] < cols and not occ[n] and n not in path:
                path.append(n)
                dfs(path)
                path.pop()

    dfs([s])
    return min(out) if out else None


def _layers(occ, rho, s, g, lp):
    """A grid case from an occupancy and a ρ grid, with u = [ρ ≥ 1], r = [ρ ≥ 2], l = [ρ ≥ 3]."""
    rho = np.array(rho)
    return (np.array(occ, bool), *((rho >= k).astype(int) for k in (1, 2, 3)), s, g, lp)


@settings(max_examples=300, deadline=None)
@given(grids())
# R5-81, ROLE5 review §4.3: kills a stop at f ≥ C* (mutant M2) and a float λ_path (mutant M3)
@example(_layers([[0, 0, 0], [0, 0, 1], [0, 0, 0], [0, 0, 1]], [[2, 0, 2], [2, 0, 2], [2, 1, 2], [3, 1, 2]],
                 (0, 0), (3, 0), 1.0))
@example(_layers([[0, 0, 0, 0], [1, 0, 0, 0], [0, 0, 0, 0], [1, 1, 0, 0]],
                 [[2, 3, 2, 1], [1, 1, 2, 1], [3, 2, 1, 0], [1, 1, 2, 1]], (0, 0), (3, 3), 1 / 3))
def test_matches_brute_force_and_risk_bounds(case):
    occ, u, r, l, s, g, lp = case
    res = plan(occ, u, r, l, M(ELL), lam(lp), centre(s), centre(g))
    ref = brute(occ, u, r, l, s, g, lp)
    assert res.reachable == (ref is not None)
    if ref is None:
        assert res.path == () and res.length is None and res.risk is None
        return
    assert list(res.path) == ref[1]
    n = len(res.path) - 1
    assert res.length.unit == METRES and res.length.value == ELL * n
    parts = (res.risk_unknown, res.risk_narrow, res.risk_comm)
    for q, layer in zip(parts, (u, r, l)):
        assert q.unit == METRES and 0 <= q.value <= res.length.value
        assert q.value == ELL * sum(int(layer[m]) for m in res.path[1:])
    assert res.risk.unit == METRES and res.risk.value == sum(q.value for q in parts)
    assert 0 <= res.risk.value <= 3 * res.length.value


_OPEN = np.zeros((3, 3), int)


@settings(max_examples=200, deadline=None)
@given(grids(max_rows=4, max_cols=4))
@example((_OPEN.astype(bool), _OPEN, _OPEN, _OPEN, (0, 0), (2, 2), 0.0))  # six tied minimum-cost paths
def test_canonical_path_independent_of_neighbour_order(case):
    occ, u, r, l, s, g, lp = case
    base = plan(occ, u, r, l, M(ELL), lam(lp), centre(s), centre(g))
    orig = motion._MOVES
    try:
        for perm in itertools.permutations(orig):
            motion._MOVES = perm
            assert plan(occ, u, r, l, M(ELL), lam(lp), centre(s), centre(g)) == base
    finally:
        motion._MOVES = orig


def test_canonical_path_on_open_grid():
    z = np.zeros((3, 3), int)
    res = plan(z.astype(bool), z, z, z, M(ELL), lam(0), centre((0, 0)), centre((2, 2)))
    assert res.path == ((0, 0), (0, 1), (0, 2), (1, 2), (2, 2))


@settings(max_examples=60, deadline=None)
@given(grids(max_rows=4, max_cols=4))
def test_heuristic_admissible(case):
    occ, u, r, l, _, g, lp = case
    for c in zip(*np.nonzero(~occ)):
        res = plan(occ, u, r, l, M(ELL), lam(lp), centre(c), centre(g))
        if res.reachable:
            h = ELL * (abs(c[0] - g[0]) + abs(c[1] - g[1]))
            assert h <= res.length.value + lp * res.risk.value


def test_unreachable_goal():
    occ = np.array([[0, 1, 0], [0, 1, 0]], bool)
    z = np.zeros(occ.shape, int)
    assert not plan(occ, z, z, z, M(1), lam(1), centre((0, 0), 1), centre((1, 2), 1)).reachable


def test_occupied_or_outside_endpoint():
    occ = np.array([[0, 1], [0, 0]], bool)
    z = np.zeros(occ.shape, int)
    args = (occ, z, z, z, M(1), lam(0))
    assert not plan(*args, centre((0, 0), 1), centre((0, 1), 1)).reachable
    assert not plan(*args, centre((0, 1), 1), centre((0, 0), 1)).reachable
    assert not plan(*args, (M(-0.1), M(0.5)), centre((0, 0), 1)).reachable
    assert not plan(*args, (M(0.5), M(2.1)), centre((0, 0), 1)).reachable


def test_nan_endpoint_unreachable():
    """R5-91: a nan coordinate lies in no cell, so plan refuses it instead of raising from Fraction."""
    z = np.zeros((2, 2), int)
    args = (z.astype(bool), z, z, z, M(1), lam(0))
    assert not plan(*args, (M(float("nan")), M(0.5)), centre((0, 0), 1)).reachable
    assert not plan(*args, centre((0, 0), 1), (M(0.5), M(float("nan")))).reachable


def test_inf_endpoint_unreachable():
    """R5-91: an infinite coordinate lies outside the grid, so plan refuses it instead of raising from Fraction."""
    z = np.zeros((2, 2), int)
    args = (z.astype(bool), z, z, z, M(1), lam(0))
    assert not plan(*args, (M(float("inf")), M(0.5)), centre((0, 0), 1)).reachable
    assert not plan(*args, centre((0, 0), 1), (M(0.5), M(float("-inf")))).reachable


def test_same_cell_and_boundary_lower_index():
    occ = np.zeros((2, 3), bool)
    u = np.ones(occ.shape, int)
    z = np.zeros(occ.shape, int)
    res = plan(occ, u, z, z, M(1), lam(1), (M(0.2), M(0.2)), (M(0.9), M(0.7)))
    assert res.reachable and res.path == ((0, 0),) and res.length.value == 0 and res.risk.value == 0
    # x = 1.0 lies on the boundary of columns 0 and 1, y = 2.0 on the outer edge of row 1
    res = plan(occ, u, z, z, M(1), lam(0), (M(1.0), M(1.0)), (M(3.0), M(2.0)))
    assert res.path[0] == (0, 0) and res.path[-1] == (1, 2)


def test_mistagged_units_rejected():
    occ = np.zeros((2, 2), bool)
    z = np.zeros(occ.shape, int)
    a, b = centre((0, 0)), centre((1, 1))
    with pytest.raises(UnitError):
        plan(occ, z, z, z, Quantity(ELL, DIMENSIONLESS), lam(1), a, b)
    with pytest.raises(UnitError):
        plan(occ, z, z, z, M(ELL), M(1), a, b)
    with pytest.raises(UnitError):
        plan(occ, z, z, z, M(ELL), lam(1), (0.25, 0.25), b)
    with pytest.raises(UnitError):
        plan(occ, z, z, z, M(ELL), lam(1), a, (lam(0.75), lam(0.75)))
    with pytest.raises(ValueError):
        plan(occ, z, z, z, M(ELL), lam(-1), a, b)
    with pytest.raises(ValueError):
        plan(occ, z + 2, z, z, M(ELL), lam(1), a, b)


def test_boundary_decided_on_exact_float_values():
    """R5-80: the cell follows from the exact binary values of p and ℓ, never from the rounding of p/ℓ, and a point
    beyond the outer edge is refused instead of raising IndexError."""
    assert motion._index(0.3, 0.1, 9) == 2         # 0.3 < 3·0.1 exactly: cell 2
    assert motion._index(3 * 0.1, 0.1, 9) == 3     # 0.30000000000000004 > 3·0.1 exactly: cell 3
    assert motion._index(0.0, 0.1, 9) == 0
    assert motion._index(0.5, 0.5, 1) == 0         # exact outer edge (dyadic ℓ) stays on the grid
    for x, n in ((2.1, 7), (1.8, 6)):              # float x lies beyond n·ℓ, exactly, for ℓ = 0.3
        assert motion._index(x, 0.3, n) is None
        z = np.zeros((1, n), int)
        res = plan(z.astype(bool), z, z, z, M(0.3), lam(0), (M(0.15), M(0.15)), (M(x), M(0.15)))
        assert not res.reachable
