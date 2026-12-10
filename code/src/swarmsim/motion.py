"""M23 motion planner: grid A* with a risk cost (SOFTWARE_INTERFACES §1.1 "Risk layer and path risk" R5-23 and
"Planner" R5-19, R5-37 (b); P3_BRIEFS §6).

A pure function of its inputs; it does not read M03. Cells are (row, column) = (y index, x index) of F_W, as in
`UrbanMap.to_cell`. Moves are 4-connected (DECISION_LOG 48); every non-occupied cell is traversable. A move into c′
costs ℓ (1 + λ_path ρ(c′)) with ρ = u + r + l, and costs are compared as N(P) + λ_path R(P), held exactly as
`Fraction`s so that ties between minimum-cost paths are decided exactly. A backward A* from the goal (Manhattan
heuristic to the start) gives the cost-to-go of every cell on a minimum-cost path; the forward walk then takes, at
each cell, the lowest-index neighbour on a minimum-cost path, which yields the lexicographically smallest one.

F-20 tags: ℓ, the endpoints, d(P), risk(P) and its components are `METRES`; λ_path is `DIMENSIONLESS`.
"""
from dataclasses import dataclass
from fractions import Fraction
import heapq
import math

import numpy as np

from .units import DIMENSIONLESS, METRES, Quantity, UnitError

# Neighbour expansion order. The result must not depend on it (canonical-path rule); tests permute it.
_MOVES = ((-1, 0), (0, -1), (0, 1), (1, 0))


@dataclass(frozen=True)
class PlanResult:
    reachable: bool
    path: tuple            # cells (row, column) from the start cell to the goal cell; () if not reachable
    length: Quantity | None    # d(P), METRES
    risk: Quantity | None      # risk(P), METRES, in [0, 3 d(P)]
    risk_unknown: Quantity | None   # Σ ℓ u(c_m), METRES
    risk_narrow: Quantity | None    # Σ ℓ r(c_m), METRES
    risk_comm: Quantity | None      # Σ ℓ l(c_m), METRES


_UNREACHABLE = PlanResult(False, (), None, None, None, None, None)


def _val(q, unit):
    if not isinstance(q, Quantity) or q.unit != unit:
        raise UnitError(f"expected a Quantity in {unit}, got {q!r}")
    return q.value


def _index(p: float, cell: float, n: int) -> int | None:
    """Cell index of coordinate p; a point on a shared cell boundary goes to the lower index (§1.1 Endpoints).

    Decided on the exact values of the floats p and ℓ (R5-80), so no rounding of p/ℓ enters: p lies in cell k iff
    k·ℓ < p ≤ (k+1)·ℓ, cell 0 also takes p = 0, and p outside [0, n·ℓ] gives None (never index n).
    A non-finite p (nan, ±inf) lies in no cell and gives None (R5-91)."""
    if not math.isfinite(p):
        return None
    t = Fraction(p) / Fraction(cell)
    if not (0 <= t <= n):
        return None
    return max(math.ceil(t) - 1, 0)


def plan(occupied, u, r, l, cell_size: Quantity, lambda_path: Quantity, a, b) -> PlanResult:
    """Canonical minimum-cost path from point a = (x, y) to point b = (x, y), both in F_W (`METRES`)."""
    ell = float(_val(cell_size, METRES))
    lam = _val(lambda_path, DIMENSIONLESS)
    if not ell > 0 or not lam >= 0 or not math.isfinite(lam):
        raise ValueError(f"need ℓ > 0 and finite λ_path ≥ 0, got {ell}, {lam}")
    occ = np.asarray(occupied, dtype=bool)
    layers = [np.asarray(x) for x in (u, r, l)]
    for x in layers:
        if x.shape != occ.shape or not np.isin(x, (0, 1)).all():
            raise ValueError("risk indicators must have the grid shape and values in {0, 1}")
    u, r, l = (x.astype(int) for x in layers)
    rho = u + r + l
    rows, cols = occ.shape
    ends = []
    for p in (a, b):
        x, y = _val(p[0], METRES), _val(p[1], METRES)
        c = (_index(y, ell, rows), _index(x, ell, cols))
        if None in c or occ[c]:
            return _UNREACHABLE
        ends.append(c)
    start, goal = ends
    lam = Fraction(lam)

    def cost(c):  # cost of entering c, in units of ℓ
        return 1 + lam * int(rho[c])

    def nbrs(c):
        for dr, dc in _MOVES:
            n = (c[0] + dr, c[1] + dc)
            if 0 <= n[0] < rows and 0 <= n[1] < cols and not occ[n]:
                yield n

    # Backward A*: D(c) = cost-to-go from c to goal; h(c) = Manhattan distance from c to start (consistent).
    def h(c):
        return abs(c[0] - start[0]) + abs(c[1] - start[1])

    dist, done, heap = {goal: Fraction(0)}, set(), [(h(goal), goal)]
    best = None
    while heap:
        f, c = heapq.heappop(heap)
        if c in done:
            continue
        if best is not None and f > best:
            break  # every cell with f ≤ C* is settled, which covers every cell on a minimum-cost path
        done.add(c)
        if c == start:
            best = dist[c]
        for n in nbrs(c):  # a move n → c costs cost(c)
            d = dist[c] + cost(c)
            if n not in done and d < dist.get(n, math.inf):
                dist[n] = d
                heapq.heappush(heap, (d + h(n), n))
    if best is None:
        return _UNREACHABLE

    path, c = [start], start
    while c != goal:
        c = min(n for n in nbrs(c) if n in done and cost(n) + dist[n] == dist[c])
        path.append(c)
    moves = path[1:]

    def metres(layer):
        return Quantity(ell * sum(int(layer[m]) for m in moves), METRES)

    cu, cr, cl = metres(u), metres(r), metres(l)
    return PlanResult(True, tuple(path), Quantity(ell * len(moves), METRES), Quantity(cu.value + cr.value + cl.value, METRES),
                      cu, cr, cl)
