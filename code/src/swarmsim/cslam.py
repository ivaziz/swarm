"""M02 C-SLAM emulator, estimator side (IMapProvider 1.1, SOFTWARE_INTERFACES §1; COLLABORATIVE_SLAM CS-1 and §9;
D15 minimal variant; CL-16; P3_BRIEFS §5). 1.1 adds the optional factory input ``deployment_plan`` (DECISION_LOG 86).
M03 (P3_BRIEFS §8): submaps, CS-2 fusion, cell classes, frontiers, the risk layer and ``accessibility``, at the end.

The measurement generator runs in the simulator (ISimulator 1.1). This module is the robot-side part: the map
operator 𝕌^map in the M05 operator form, and the read operations of IMapProvider 1.0 that row 2 delivers, as pure
functions of the map state m. Nothing here reads the ground-truth tap or ``Observation.estimate`` position or heading
(read rule R5-20); the start pose comes from ξ_{i,0}'s x.

Pose graph. Robot j's keyframe nodes are the steps 0, s_kf, 2·s_kf, … (node id = step index). Each robot solves CS-1
on its own over the graphs it holds: its own, and the latest copy of every peer graph delivered on the map channel
(payload ``PoseGraph``). There is no master copy (hard rule 2). The solve variables are the world poses
y(j, k) = T^{Wj} ⊕ x_node(j, k); node (j, 0) is the origin of F_j, so T^{Wj} = y(j, 0) and
x_node(j, k) = y(j, 0)⁻¹ ⊕ y(j, k). Factors: a prior on y(j, 0) (mean: j's start pose, covariance Σ_{Wj}^0), one
odometry factor per keyframe interval, and the inter-robot closures (closure rules 1 to 6 of §1.1). The intra-robot
closure sum of CS-1 is empty in 1.0 (rule 6).

[PROPOSED] Solver: Gauss–Newton on the world poses with equality constraints (KKT system) for factor components
whose variance is exactly zero (the exact-zero-diagonal test, R5-48). The other components enter in information
form when their covariance block is diagonal, and otherwise in covariance form, rows J δy − S μ = −r with one
multiplier per component (R5-128): S is never inverted, so a block that is singular in a non-axis direction (q_xy = 0,
q_θ > 0) is an equality constraint in exactly that direction, with no rank test and no tolerance. Stopped when the
largest step component is at most √ε_mach · max(1, max |y|), a numerical setting derived from float64 precision, not a model value. The robust
kernel ϱ of CS-1 is the truncated quadratic on the normalised closure residual, applied to inter-robot closures only:
a closure whose squared Mahalanobis residual exceeds c_ϱ² gets zero weight, and the active set is iterated to a fixed
point (or the first repeated set, or L + 1 passes for L closures, which mark the solve not converged; Gauss–Newton
also stops not converged on a non-finite step or at its iteration cap, M02-2). The KKT system is assembled and factorised
sparse (scipy.sparse, R5-64). c_ϱ (``scenario.slam.lc_kernel``) has no value here; calibration method: the
smallest value that leaves every closure active at the CS-1 solution on outlier-free nominal pilot runs (1.1
generates no outliers, so there the robust solve equals the least-squares solve), re-estimated against the selected
framework's outlier rejection in P11.
"""
from __future__ import annotations

import hashlib
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, ClassVar

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu

from . import messages, motion
from .core.state import fresh
from .motion import plan as plan_path  # renamed: the static plan audit (R5-63) treats any `.plan` as the deployment plan
from .sensors import RAY_STEP_CELLS
from .simulator import RelativePose, invert
from .units import COUNT, DIMENSIONLESS, METRES, NATS, STEP, Quantity, UnitError

IMAPPROVIDER_VERSION = "1.2"

# Configuration entries the operator factory reads; scenario.slam.lc_kernel is ENG-0, class P (DECISION_LOG 88).
REQUIRED_ENTRIES = {
    "scenario.slam.s_kf": "int>=1",
    "scenario.slam.lc_kernel": ">0",
    "scenario.robot.pose_sigma_xy": ">=0",
    "scenario.robot.pose_sigma_theta": ">=0",
}

M2 = METRES ** 2


# ---------------------------------------------------------------- SE(2) helpers (plain float arrays)

def wrap(a: float) -> float:
    """Angle in (−π, π] (§1.3 get_pose)."""
    return -((math.pi - a) % (2 * math.pi) - math.pi)


def oplus(a, b):
    """a ⊕ b with its Jacobians J_1 = ∂/∂a and J_2 = ∂/∂b at the means (§1.1, §1.3)."""
    c, s = math.cos(a[2]), math.sin(a[2])
    out = np.array([a[0] + c * b[0] - s * b[1], a[1] + s * b[0] + c * b[1], wrap(a[2] + b[2])])
    j1 = np.array([[1.0, 0.0, -s * b[0] - c * b[1]], [0.0, 1.0, c * b[0] - s * b[1]], [0.0, 0.0, 1.0]])
    j2 = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    return out, j1, j2


def between(a, b):
    """a⁻¹ ⊕ b (pose of b in a's frame) with its Jacobians with respect to a and b."""
    c, s = math.cos(a[2]), math.sin(a[2])
    dx, dy = b[0] - a[0], b[1] - a[1]
    out = np.array([c * dx + s * dy, -s * dx + c * dy, wrap(b[2] - a[2])])
    ja = np.array([[-c, -s, -s * dx + c * dy], [s, -c, -c * dx - s * dy], [0.0, 0.0, -1.0]])
    jb = np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])
    return out, ja, jb


def _val(q: Any, unit) -> Any:
    if not isinstance(q, Quantity):
        raise UnitError(f"expected a Quantity in {unit}, got {type(q).__name__}")
    if q.unit != unit:
        raise UnitError(f"expected {unit}, got {q.unit}")
    return q.value


def measurement(p: RelativePose):
    """Mean (3,) and covariance (3, 3) of an ISimulator 1.1 RelativePose, unit tags checked."""
    cov = np.zeros((3, 3))
    cov[:2, :2] = _val(p.cov_xy, M2)
    cov[:2, 2] = cov[2, :2] = np.ravel(_val(p.cov_xy_theta, METRES))
    cov[2, 2] = _val(p.cov_theta, DIMENSIONLESS)
    return np.array([_val(p.dx, METRES), _val(p.dy, METRES), wrap(_val(p.dtheta, DIMENSIONLESS))]), cov


@dataclass(frozen=True)
class CovBlocks:
    """A covariance over (x, y, θ) as the three tagged blocks of §1.1."""
    pp: Quantity        # 2×2, METRES**2
    ptheta: Quantity    # 2×1, METRES
    thetatheta: Quantity  # scalar, DIMENSIONLESS


def _blocks(s) -> CovBlocks:
    return CovBlocks(Quantity(s[:2, :2].copy(), M2), Quantity(s[:2, 2:].copy(), METRES),
                     Quantity(float(s[2, 2]), DIMENSIONLESS))


# ---------------------------------------------------------------- map-channel payload

@dataclass(frozen=True)
class PoseGraph:
    """Map-channel payload: robot ``origin``'s pose graph as ``origin`` built it. Any robot may relay a copy.
    ``prior`` is origin's start pose (prior mean of T^{W origin}); ``nodes`` the keyframe steps, starting at 0;
    ``odom[n]`` the factor from nodes[n] to nodes[n + 1] as 3 mean + 9 row-major covariance values; ``closures``
    the inter-robot closures origin received, as (a, b, k, 12 values) with a < b: the pose of (b, k) in the frame
    of (a, k). Graphs are append-only, so of two copies of one origin the one with more nodes contains the other."""
    origin: int
    prior: tuple[float, ...]
    nodes: tuple[int, ...]
    odom: tuple[tuple[float, ...], ...]
    closures: tuple[tuple[Any, ...], ...]

    MTYPE: ClassVar[str] = "POSEGRAPH"
    CHANNEL: ClassVar[str] = "map"

    def __post_init__(self) -> None:
        def ints(*v):
            return all(isinstance(x, int) and not isinstance(x, bool) and x >= 0 for x in v)

        def reals(v, n):
            return isinstance(v, tuple) and len(v) == n and all(isinstance(x, float) and math.isfinite(x) for x in v)

        if not ints(self.origin) or not reals(self.prior, 3):
            raise messages.MessageError("PoseGraph needs an int origin and a 3-float prior")
        if not (isinstance(self.nodes, tuple) and self.nodes and self.nodes[0] == 0 and ints(*self.nodes)
                and all(b > a for a, b in zip(self.nodes, self.nodes[1:]))):
            raise messages.MessageError("PoseGraph nodes must be strictly increasing step indices from 0")
        if len(self.odom) != len(self.nodes) - 1 or not all(reals(f, 12) for f in self.odom):
            raise messages.MessageError("PoseGraph needs one 12-float odometry factor per keyframe interval")
        for f in self.closures:
            if not (len(f) == 4 and ints(*f[:3]) and f[0] < f[1] and self.origin in f[:2] and f[2] in self.nodes
                    and reals(f[3], 12)):
                raise messages.MessageError("PoseGraph closures must be (a < b, k on origin's nodes, 12 floats)")

    def to_wire(self) -> dict[str, Any]:
        return {"origin": self.origin, "prior": list(self.prior), "nodes": list(self.nodes),
                "odom": [list(f) for f in self.odom], "closures": [[a, b, k, list(z)] for a, b, k, z in self.closures]}

    @classmethod
    def from_wire(cls, d: dict[str, Any]) -> "PoseGraph":
        return cls(d["origin"], tuple(d["prior"]), tuple(d["nodes"]), tuple(tuple(f) for f in d["odom"]),
                   tuple((a, b, k, tuple(z)) for a, b, k, z in d["closures"]))


# shortcut: M02 registers its schema here because messages.py is outside the M02 brief; move into messages.SCHEMAS
# when messages.py is next edited.
messages.SCHEMAS.setdefault(PoseGraph.MTYPE, PoseGraph)


@dataclass(frozen=True)
class Submap:
    """Map-channel payload (M03): robot ``origin``'s own submap L_origin^sub and counts n_origin, observed cells only
    (flat row-major indices of the submap grid in F_origin; every other cell is L_0 with count 0). ``version`` counts
    origin's scan updates. Any robot may relay a copy; a receiver keeps the highest version per origin and never
    adds two copies, so no ray is counted twice (§1.1 R5-21)."""
    origin: int
    version: int
    cells: tuple[int, ...]
    logodds: tuple[float, ...]
    counts: tuple[int, ...]

    MTYPE: ClassVar[str] = "SUBMAP"
    CHANNEL: ClassVar[str] = "map"

    def __post_init__(self) -> None:
        def nat(x, lo=0):
            return isinstance(x, int) and not isinstance(x, bool) and x >= lo

        if not (nat(self.origin) and nat(self.version) and all(nat(c) for c in self.cells)
                and all(b > a for a, b in zip(self.cells, self.cells[1:]))
                and len(self.logodds) == len(self.counts) == len(self.cells)
                and all(isinstance(x, float) and math.isfinite(x) for x in self.logodds)
                and all(nat(c, 1) for c in self.counts)):
            raise messages.MessageError("Submap needs int origin and version, increasing cells, finite log-odds and "
                                        "counts >= 1 of equal length")

    def to_wire(self) -> dict[str, Any]:
        return {"origin": self.origin, "version": self.version, "cells": list(self.cells),
                "logodds": list(self.logodds), "counts": list(self.counts)}

    @classmethod
    def from_wire(cls, d: dict[str, Any]) -> "Submap":
        return cls(d["origin"], d["version"], tuple(d["cells"]), tuple(d["logodds"]), tuple(d["counts"]))


messages.SCHEMAS.setdefault(Submap.MTYPE, Submap)  # shortcut as for PoseGraph above


def _pack(mean, cov) -> tuple[float, ...]:
    return tuple(float(v) for v in np.concatenate([mean, np.ravel(cov)]))


def _unpack(z) -> tuple[np.ndarray, np.ndarray]:
    a = np.array(z, dtype=float)
    return a[:3], a[3:].reshape(3, 3)


def graph_payloads(m: Mapping[str, Any]) -> tuple[PoseGraph, ...]:
    """One payload per graph i holds (own and relayed), for π^C to send on the map channel."""
    out = []
    for j, g in sorted(m["graphs"].items()):
        out.append(PoseGraph(j, tuple(float(v) for v in g["prior"]), tuple(int(k) for k in g["nodes"]),
                             tuple(_pack(d, s) for d, s in zip(g["odom"], g["odom_cov"])),
                             tuple((a, b, k, _pack(*g["lc"][a, b, k])) for a, b, k in sorted(g["lc"]))))
    return tuple(out)


def submap_payloads(m: Mapping[str, Any]) -> tuple[Submap, ...]:
    """One payload per submap i holds (own and relayed), for π^C to send on the map channel (M03)."""
    out = []
    for j, s in sorted(m.get("sub", {}).items()):
        cells = np.flatnonzero(s["n"])
        out.append(Submap(j, int(s["v"]), tuple(int(c) for c in cells), tuple(float(x) for x in s["L"].flat[cells]),
                          tuple(int(c) for c in s["n"].flat[cells])))
    return tuple(out)


# ---------------------------------------------------------------- CS-1 solve

def convergence_tol(y) -> float:
    """Stopping criterion of the Gauss–Newton loop, also the CS-1 test tolerance (TEST_PLAN CS-1)."""
    return math.sqrt(np.finfo(float).eps) * max(1.0, float(np.abs(y).max()) if np.size(y) else 1.0)


def _residual(y, f):
    ia, ib, z, _ = f
    if ia is None:  # prior on y(j, 0)
        r = y[ib] - z
        r[2] = wrap(r[2])
        return r, None, np.eye(3)
    r, ja, jb = between(y[ia], y[ib])
    r = r - z
    r[2] = wrap(r[2])
    return r, ja, jb


def _kkt(y, factors):
    """Sparse KKT system [[H, Aᵀ], [A, 0]] (CSC) and its right-hand side: each factor scatters its 3 × 3 blocks (R5-64)."""
    n = y.size
    ri, ci, vals, g, rhs = [], [], [], np.zeros(n), []
    for f in factors:
        r, ja, jb = _residual(y, f)
        s = f[3]
        zero = np.diag(s) == 0.0  # exact-zero test (R5-48): those components are equality constraints
        cols = np.arange(3 * f[1], 3 * f[1] + 3)
        jac = jb
        if ja is not None:
            cols, jac = np.concatenate([np.arange(3 * f[0], 3 * f[0] + 3), cols]), np.hstack([ja, jb])
        free = ~zero
        sf, jf = s[np.ix_(free, free)], jac[free]
        if free.any() and np.count_nonzero(sf - np.diag(np.diag(sf))) == 0:  # diagonal, > 0: information form
            om = np.diag(1.0 / np.diag(sf))
            ri.append(np.repeat(cols, cols.size))
            ci.append(np.tile(cols, cols.size))
            vals.append((jf.T @ om @ jf).ravel())
            np.add.at(g, cols, jf.T @ om @ r[free])
        elif free.any():  # covariance form (R5-128): rows J dx − S μ = −r, never inverts S, so null(S) is a constraint
            c = n + len(rhs) + np.arange(sf.shape[0])
            for row, cr, ck in zip(jf, r[free], c):
                ri += [np.full(cols.size, ck), cols]
                ci += [cols, np.full(cols.size, ck)]
                vals += [row, row]
                rhs.append(cr)
            ri.append(np.repeat(c, c.size))
            ci.append(np.tile(c, c.size))
            vals.append(-sf.ravel())
        for row, cr in zip(jac[zero], r[zero]):  # one constraint row of A, and its mirror in Aᵀ
            c = n + len(rhs)
            ri += [np.full(cols.size, c), cols]
            ci += [cols, np.full(cols.size, c)]
            vals += [row, row]
            rhs.append(cr)
    size = n + len(rhs)
    k = sparse.coo_matrix((np.concatenate(vals), (np.concatenate(ri), np.concatenate(ci))), shape=(size, size)).tocsc()
    return k, np.concatenate([-g, -np.array(rhs, dtype=float)])


def _gauss_newton(y, factors):
    """Gauss–Newton on the sparse KKT system (sparse LU). Returns y, its covariance and converged: false when the loop
    stopped because the step no longer shrank before reaching the convergence tolerance (R5-68), because the step was
    not finite (M02-2: y keeps the last finite iterate), or at the iteration cap n_max = 1 + ⌈log2(s_1 / τ_1)⌉, with
    s_1 the first step and τ_1 the tolerance after it. [PROPOSED] n_max is the iteration count of a loop whose step at
    least halves each iteration; a solve that needs more contracts at an average rate above 1/2, outside the fast
    local regime of Gauss–Newton, and is reported not converged, as a stall is. No model constant enters: s_1 ≤
    float64 max and τ_1 ≥ √ε_mach bound n_max by 1 + ⌈log2(1.8e308 / 1.5e-8)⌉ = 1051 in the worst case.
    shortcut: the covariance is the full 3N × 3N block, O(N²) memory, of which m keeps only blocks; recover selected
    blocks instead if a pilot-run profile shows this recovery dominating the update time."""
    prev, converged, n, n_max = math.inf, False, 0, math.inf
    while True:
        k, rhs = _kkt(y, factors)
        dx = splu(k).solve(rhs)[:y.size].reshape(-1, 3)
        step = float(np.abs(dx).max())
        if not math.isfinite(step):  # NaN or inf: both tests below would be false for NaN and never exit (M02-2)
            break
        n += 1
        y = y + dx
        y[:, 2] = [wrap(t) for t in y[:, 2]]
        tol = convergence_tol(y)
        if step <= tol:
            converged = True
            break
        if n == 1 and tol > 0:  # tol > 0 in use; the stall test scripts tol < 0 to force the stall exit
            n_max = 1 + math.ceil(math.log2(step) - math.log2(tol))  # difference: step / tol may overflow
        if step >= prev or n >= n_max:
            break
        prev = step
    k, _ = _kkt(y, factors)
    e = np.zeros((k.shape[0], y.size))
    e[:y.size] = np.eye(y.size)
    sigma = splu(k).solve(e)[:y.size]  # constrained covariance: top-left block of the KKT inverse
    return y, 0.5 * (sigma + sigma.T), converged


def _norm2(y, f) -> float:
    r, _, _ = _residual(y, f)
    free = np.diag(f[3]) != 0.0
    return float(r[free] @ np.linalg.inv(f[3][np.ix_(free, free)]) @ r[free]) if free.any() else 0.0


def closures_of(graphs) -> dict[tuple[int, int, int], tuple[np.ndarray, np.ndarray]]:
    """Every closure held in any graph, once per factor id (a, b, k) (rule 3); a's copy is the original draw."""
    out = {}
    for j in sorted(graphs):
        for fid, z in graphs[j]["lc"].items():
            if fid not in out or j == fid[0]:
                out[fid] = z
    return out


def attached(graphs) -> list[tuple[int, int, int]]:
    """Closures whose two nodes i holds (rule 4: the others wait in m)."""
    return sorted(f for f in closures_of(graphs)
                  if f[0] in graphs and f[1] in graphs and f[2] in graphs[f[0]]["nodes"] and f[2] in graphs[f[1]]["nodes"])


def solve_cs1(graphs, prior_cov, c2: Quantity, init=None):
    """CS-1 over ``graphs`` (robot -> {"prior", "nodes", "odom", "odom_cov", "lc"}). Returns the node labels in
    variable order, the world poses y (N, 3), their joint covariance (3N, 3N), the active closure ids (the set y was
    solved with) and converged. converged is true iff the last Gauss–Newton solve converged and the active set is a
    fixed point, i.e. equals the set the kernel keeps at y. On the cycle exit (a repeated set) it is false (R5-71).
    The loop ends: every pass that does not return adds a new set to ``seen``, so there are at most 2^L passes for L
    closures, and it is capped at L + 1 passes (M02-2), which returns as the cycle exit does. [PROPOSED] L + 1 is the
    pass count of a set that only shrinks, at least one closure per pass, plus the confirming pass; a longer run
    re-admits a dropped closure, i.e. oscillates, which is the regime the cycle exit already reports not converged."""
    keys = [(j, int(k)) for j in sorted(graphs) for k in graphs[j]["nodes"]]
    idx = {key: n for n, key in enumerate(keys)}
    y = np.zeros((len(keys), 3))
    factors = []
    for j in sorted(graphs):
        g = graphs[j]
        nodes = [int(k) for k in g["nodes"]]
        factors.append((None, idx[j, 0], np.asarray(g["prior"], dtype=float), prior_cov))
        for n, k in enumerate(nodes):
            if init is not None and (j, k) in init:
                y[idx[j, k]] = init[j, k]
            elif n == 0:
                y[idx[j, k]] = g["prior"]
            else:
                y[idx[j, k]] = oplus(y[idx[j, nodes[n - 1]]], g["odom"][n - 1])[0]
        factors += [(idx[j, a], idx[j, b], d, s) for a, b, d, s in zip(nodes, nodes[1:], g["odom"], g["odom_cov"])]
    lcs = closures_of(graphs)
    loops = {f: (idx[f[0], f[2]], idx[f[1], f[2]], *lcs[f]) for f in attached(graphs)}
    active, seen = frozenset(loops), set()
    while True:
        y, sigma, gn_ok = _gauss_newton(y, factors + [loops[f] for f in sorted(active)])
        new = frozenset(f for f in loops if Quantity(_norm2(y, loops[f]), DIMENSIONLESS) <= c2)
        if new == active or new in seen or len(seen) >= len(loops):
            return keys, y, sigma, active, gn_ok and new == active
        seen.add(active)
        active = new


# ---------------------------------------------------------------- the map operator 𝕌^map

class CSlamMap:
    """𝕌^map for one robot. ``params``: s_kf (steps), pose_sigma_xy, pose_sigma_theta (Σ_{Wi}^0, §1.4) and
    lc_kernel (c_ϱ). Optional (1.1): deployment_plan, robot id -> (x, y in METRES, θ DIMENSIONLESS) in F_W, the
    approximate start pose of every robot; its covariance is Σ_{Wi}^0. The same params give the same operator for
    every robot (II-1).

    M03 map entries (P3_BRIEFS §8), all or none; without them the operator is the M02 pose-graph estimator alone:
    ``shape`` (rows, cols) and ``cell_size`` ℓ of MapGeometry; ``dl_hit`` > 0 > ``dl_miss`` (ΔL_hit, ΔL_miss);
    ``l_0``, ``l_min``, ``l_max``, ``l_free``, ``l_occ`` (nats, L_min ≤ L_free < L_0 < L_occ ≤ L_max); ``q_comm`` in
    [0, 1]; ``min_frontier`` (cells, int ≥ 1). None has a value in this module (§1.4 gives each a calibration
    method). The own submap is a square grid in F_i, axis-aligned with F_i, of side 2·⌈√(rows² + cols²)⌉ + 1 cells,
    with the origin of F_i at the centre of its middle cell: every world cell lies within ⌈√(rows² + cols²)⌉ cells of
    the start pose, so it covers the area whatever the start heading, and a start on a cell centre with heading 0
    maps world cell centres onto submap cell centres, not onto the boundaries where nearest-cell resampling is
    ambiguous."""

    MAP_KEYS = ("shape", "cell_size", "dl_hit", "dl_miss", "l_0", "l_min", "l_max", "l_free", "l_occ", "q_comm",
                "min_frontier")

    def __init__(self, params: Mapping[str, Any]) -> None:
        self.s_kf = int(params["s_kf"])
        if self.s_kf < 1:
            raise ValueError("s_kf must be an int >= 1")
        sxy, sth, c = (float(params[k]) for k in ("pose_sigma_xy", "pose_sigma_theta", "lc_kernel"))
        if sxy < 0 or sth < 0 or not c > 0:
            raise ValueError("pose sigmas must be >= 0 and lc_kernel > 0")
        self.prior_cov = np.diag([sxy * sxy, sxy * sxy, sth * sth])
        self.c2 = Quantity(c * c, DIMENSIONLESS)
        self.plan = None
        if params.get("deployment_plan") is not None:
            self.plan = {}
            for j, p in params["deployment_plan"].items():
                if not (isinstance(j, int) and not isinstance(j, bool) and j >= 0) or len(p) != 3:
                    raise ValueError("deployment_plan maps a robot id (int >= 0) to (x, y, theta)")
                q = np.array([_val(p[0], METRES), _val(p[1], METRES), _val(p[2], DIMENSIONLESS)], dtype=float)
                if not np.all(np.isfinite(q)):
                    raise ValueError(f"deployment_plan pose of robot {j} is not finite")
                q[2] = wrap(q[2])
                self.plan[j] = q
        self.cfg = None
        if any(k in params for k in self.MAP_KEYS):
            c = {k: float(params[k]) for k in self.MAP_KEYS[1:-1]}
            rows, cols = (int(v) for v in params["shape"])
            c.update(rows=rows, cols=cols, min_frontier=int(params["min_frontier"]), side=2 * math.ceil(math.hypot(rows, cols)) + 1)
            if not (rows >= 1 and cols >= 1 and c["cell_size"] > 0 and c["dl_hit"] > 0 > c["dl_miss"]
                    and c["l_min"] <= c["l_free"] < c["l_0"] < c["l_occ"] <= c["l_max"] and 0 <= c["q_comm"] <= 1
                    and c["min_frontier"] >= 1 and all(map(math.isfinite, c.values()))):
                raise ValueError(f"invalid M03 map entries: {c}")
            self.cfg = c

    @classmethod
    def from_config(cls, config, deployment_plan=None) -> "CSlamMap":
        return cls({"s_kf": config["scenario.slam.s_kf"], "lc_kernel": config["scenario.slam.lc_kernel"],
                    "pose_sigma_xy": config["scenario.robot.pose_sigma_xy"],
                    "pose_sigma_theta": config["scenario.robot.pose_sigma_theta"], "deployment_plan": deployment_plan})

    def init(self):
        return {"m": {"v": 0, "k": None}}  # empty map state, v = 0, no x (§1.1 initialisation)

    def update(self, xi, action, obs, deliveries, earlier):
        m = fresh(xi["m"])  # deep copy: the steps below write into nested objects, and ξ_{i,t} must stay unchanged (R5-61)
        v0, first = m["v"], m["k"] is None
        if first:
            if obs.k not in (0, 1):
                raise ValueError(f"first update must ingest step 0 or 1, got {obs.k}")
            me = obs.robot_id
            x0 = np.array([_val(xi["x"][0], METRES), _val(xi["x"][1], METRES), wrap(_val(xi["x"][2], DIMENSIONLESS))])
            m.update(me=me, delta=np.zeros(3), delta_cov=np.zeros((3, 3)), last_lc={}, tf_v={}, solved=None,
                     active=(), graphs={me: {"prior": x0, "nodes": (0,), "odom": (), "odom_cov": (), "lc": {}}},
                     est={})
            if self.plan is not None:  # 1.1: kept in m so the read operations stay pure functions of m
                m.update(plan={j: q.copy() for j, q in self.plan.items()}, plan_cov=self.prior_cov.copy())
            if self.cfg is not None:  # M03 state; the entries are kept in m so the read operations stay pure
                c, grid = self.cfg, (self.cfg["rows"], self.cfg["cols"])
                m.update(cfg=dict(c), link_s=np.zeros(grid, np.int64), link_d=np.zeros(grid, np.int64),
                         sub={me: {"L": np.full((c["side"],) * 2, c["l_0"]), "n": np.zeros((c["side"],) * 2, np.int64),
                                   "v": 0}})
        elif obs.k != m["k"] + 1:
            raise ValueError(f"steps must be ingested in order: got {obs.k} after {m['k']}")
        me, k, graphs = m["me"], obs.k, m["graphs"]
        changed = first
        if k > 0:
            if obs.odometry is None:
                raise ValueError("ISimulator 1.1 odometry missing")
            o, so = measurement(obs.odometry)
            d, j1, j2 = oplus(m["delta"], o)
            m["delta"], m["delta_cov"] = d, j1 @ m["delta_cov"] @ j1.T + j2 @ so @ j2.T
            if k % self.s_kf == 0:  # keyframe: δ_k becomes the odometry factor, the offset restarts (§1.1)
                g = graphs[me]
                g.update(nodes=g["nodes"] + (k,), odom=g["odom"] + (m["delta"],),
                         odom_cov=g["odom_cov"] + (0.5 * (m["delta_cov"] + m["delta_cov"].T),))
                m["delta"], m["delta_cov"] = np.zeros(3), np.zeros((3, 3))
                changed = True
        for lc in obs.loop_closures:
            if not (lc.k_own == lc.k_peer == k and k % self.s_kf == 0):
                raise ValueError("closure outside closure rule 1 (rendezvous at a keyframe step)")
            a, b = sorted((me, lc.peer))
            graphs[me]["lc"][a, b, k] = measurement(lc.pose if me == a else invert(lc.pose))
            m["last_lc"][lc.peer] = k
            changed = True
        for msg in deliveries:
            p = msg.payload
            if isinstance(p, Submap) and "sub" in m and p.origin != me:
                old, side = m["sub"].get(p.origin), m["cfg"]["side"]
                if (old is None or p.version > old["v"]) and (not p.cells or p.cells[-1] < side * side):
                    s = {"L": np.full((side, side), m["cfg"]["l_0"]), "n": np.zeros((side, side), np.int64),
                         "v": p.version}
                    s["L"].flat[list(p.cells)], s["n"].flat[list(p.cells)] = p.logodds, p.counts
                    m["sub"][p.origin] = s  # the latest copy replaces the old one, never adds to it (R5-21)
                    changed = True
                continue
            if not isinstance(p, PoseGraph) or p.origin == me:
                continue  # only map-channel pose graphs of peers enter (§1.1 write path)
            old = graphs.get(p.origin)
            lc = {(a, b, kk): _unpack(z) for a, b, kk, z in p.closures}
            if old is None or len(p.nodes) > len(old["nodes"]):
                odom = [_unpack(f) for f in p.odom]
                graphs[p.origin] = {"prior": np.array(p.prior), "nodes": tuple(p.nodes),
                                    "odom": tuple(d for d, _ in odom), "odom_cov": tuple(s for _, s in odom),
                                    "lc": {**lc, **(old["lc"] if old else {})}}
                changed = True
            elif set(lc) - set(old["lc"]):
                old["lc"] = {**lc, **old["lc"]}
                changed = True
        scan = "sub" in m and bool(obs.estimate.range_ok) and obs.scan_ranges.size > 0
        if changed or scan:
            m["v"] += 1
            self._estimate(m)
        m["k"], m["range_ok"] = k, bool(obs.estimate.range_ok)
        if scan:
            self._integrate(m, obs)
        p = get_pose(m, "W")
        if "sub" in m:  # link record of the risk layer: the cell of x at this step (§1.1 l(c))
            c = m["cfg"]
            cell = (motion._index(p.y.value, c["cell_size"], c["rows"]), motion._index(p.x.value, c["cell_size"], c["cols"]))
            if None not in cell:
                m["link_s"][cell] += 1
                m["link_d"][cell] += any(msg.sender != me for msg in deliveries)
            if m["v"] != v0:  # l(c) enters the reads only through this snapshot, taken when v changes (DECISION_LOG 105 (b))
                s, d = m["link_s"], m["link_d"]
                m["link_l"] = (s > 0) & (d < c["q_comm"] * s)
        return {"m": m, "x": (p.x, p.y, p.theta)}

    @staticmethod
    def _integrate(m, obs) -> None:
        """Inverse-sensor update of the own submap at the own-frame pose of this step (§1.1 R5-21): each ray adds
        ΔL_hit to its end cell if it hit, ΔL_miss to every other cell it passes (sampled as in B1, sensors.RAY_STEP_CELLS),
        and 1 to the count of each cell it touched, once per ray. The submap is then clamped to [L_min, L_max] (CS-2)."""
        c, s = m["cfg"], m["sub"][m["me"]]
        p = get_pose(m, "own")
        x, y, th = p.x.value, p.y.value, p.theta.value
        ell, side = c["cell_size"], c["side"]
        o, step = -0.5 * side * ell, RAY_STEP_CELLS * ell
        rng, hits = np.asarray(obs.scan_ranges, float), np.asarray(obs.scan_hits, bool)
        ang = th + np.asarray(obs.scan_angles, float)
        ts = np.arange(0.0, float(rng.max()) + step, step)
        inside = ts[None, :] < (rng[:, None] - step)  # samples stop short of the end cell, as in B1

        def keys(t, ok):  # ray index · side² + flat cell, for samples inside the submap
            col = np.floor((x + np.cos(ang)[:, None] * t - o) / ell)
            row = np.floor((y + np.sin(ang)[:, None] * t - o) / ell)
            ok = ok & (row >= 0) & (row < side) & (col >= 0) & (col < side)
            ray = np.broadcast_to(np.arange(ang.size)[:, None], ok.shape)
            return np.unique(ray[ok] * side * side + (row[ok] * side + col[ok]).astype(np.int64))

        hit = keys((rng + 0.5 * step)[:, None], hits[:, None])
        miss = np.setdiff1d(keys(ts[None, :], inside), hit)
        add, cnt = np.zeros(side * side), np.zeros(side * side, np.int64)
        for kk, dl in ((hit, c["dl_hit"]), (miss, c["dl_miss"])):
            np.add.at(add, kk % (side * side), dl)
            np.add.at(cnt, kk % (side * side), 1)
        s["L"] = np.clip(s["L"] + add.reshape(side, side), c["l_min"], c["l_max"])
        s["n"] = s["n"] + cnt.reshape(side, side)
        s["v"] += 1

    def _estimate(self, m) -> None:
        """Re-solve CS-1 when a robot or an attached closure is new; otherwise new nodes are leaves of their chain
        and are composed exactly (mean and first-order covariance), which leaves every other node untouched."""
        graphs, est, me, v = m["graphs"], m["est"], m["me"], m["v"]
        key = (tuple(sorted(graphs)), tuple(attached(graphs)))
        if key != m["solved"]:
            init = {(j, int(k)): e["mean"][n] for j, e in est.items() for n, k in enumerate(graphs[j]["nodes"][:len(e["mean"])])}
            keys, y, sigma, active, converged = solve_cs1(graphs, self.prior_cov, self.c2, init)
            idx = {kk: n for n, kk in enumerate(keys)}

            def blk(a, b):
                return sigma[3 * idx[a]:3 * idx[a] + 3, 3 * idx[b]:3 * idx[b] + 3]

            new = {}
            for j in sorted(graphs):
                nodes = [int(k) for k in graphs[j]["nodes"]]
                mean = np.array([y[idx[j, k]] for k in nodes])
                cov = np.array([blk((j, k), (j, k)) for k in nodes])
                old = est.get(j)
                nv = []
                for n in range(len(nodes)):
                    same = old is not None and n < len(old["mean"]) and np.array_equal(old["mean"][n], mean[n]) \
                        and np.array_equal(old["cov"][n], cov[n])
                    nv.append(old["node_v"][n] if same else v)
                if old is None or nv[0] == v:
                    m["tf_v"][j] = v
                new[j] = {"mean": mean, "cov": cov, "node_v": tuple(nv)}
            origins = [(j, 0) for j in sorted(graphs)]
            m["origins"] = np.block([[blk(a, b) for b in origins] for a in origins])
            m["cross0"] = blk((me, 0), (me, int(graphs[me]["nodes"][-1])))
            m["est"], m["solved"], m["active"], m["converged"] = new, key, tuple(sorted(active)), bool(converged)
            return
        for j, g in graphs.items():
            e = est[j]
            for n in range(len(e["mean"]), len(g["nodes"])):
                y, j1, j2 = oplus(e["mean"][-1], g["odom"][n - 1])
                p = j1 @ e["cov"][-1] @ j1.T + j2 @ g["odom_cov"][n - 1] @ j2.T
                e.update(mean=np.vstack([e["mean"], y]), cov=np.concatenate([e["cov"], [0.5 * (p + p.T)]]),
                         node_v=e["node_v"] + (v,))
                if j == me:
                    m["cross0"] = m["cross0"] @ j1.T


# ---------------------------------------------------------------- read operations (pure functions of m)

@dataclass(frozen=True)
class Pose:
    x: Quantity
    y: Quantity
    theta: Quantity
    cov: CovBlocks
    node: int
    dx: Quantity
    dy: Quantity
    dtheta: Quantity
    offset_cov: CovBlocks
    v: Quantity
    k: Quantity


@dataclass(frozen=True)
class Transform:
    tx: Quantity
    ty: Quantity
    phi: Quantity
    cov: CovBlocks
    status: str  # "prior-only" | "refined"
    v: Quantity


@dataclass(frozen=True)
class GraphUpdates:
    v: Quantity
    nodes: tuple[tuple[int, int], ...]
    transforms: tuple[int, ...]
    complete: bool


@dataclass(frozen=True)
class Health:
    healthy: bool
    k_last: Quantity | None
    range_ok: bool | None
    cov_ok: bool
    since_closure: Mapping[int, Quantity | None]
    v: Quantity
    converged: bool = False  # the last CS-1 solve converged (R5-68, R5-71)


@dataclass(frozen=True)
class Anchor:
    robot: int
    node: int
    dx: Quantity       # METRES, in the node's frame
    dy: Quantity
    cov: Quantity      # 2×2, METRES**2


@dataclass(frozen=True)
class Derived:
    x: Quantity | None
    y: Quantity | None
    cov: Quantity | None  # 2×2, METRES**2
    status: str           # "ok" | "node-unknown"
    v: Quantity


def _p0(m) -> None:
    if m.get("k") is None:
        raise RuntimeError("IMapProvider pre-condition P0: no update has run")


def get_pose(m, frame: str = "own") -> Pose:
    """Current pose at the last ingested step: x_node(n) ⊕ δ_k (own) or T^{Wi} ⊕ x_node(n) ⊕ δ_k (W), §1.3."""
    _p0(m)
    e = m["est"][m["me"]]
    yn, pn = e["mean"][-1], e["cov"][-1]
    if frame == "W":
        a, sa = yn, pn
    elif frame == "own":
        a, ja, jb = between(e["mean"][0], yn)
        c = m["cross0"]
        sa = ja @ e["cov"][0] @ ja.T + jb @ pn @ jb.T + ja @ c @ jb.T + jb @ c.T @ ja.T
    else:
        raise ValueError(f"frame must be 'own' or 'W', got {frame!r}")
    d, sd = m["delta"], m["delta_cov"]
    p, j1, j2 = oplus(a, d)
    s = j1 @ sa @ j1.T + j2 @ sd @ j2.T
    return Pose(Quantity(float(p[0]), METRES), Quantity(float(p[1]), METRES), Quantity(float(p[2]), DIMENSIONLESS),
                _blocks(0.5 * (s + s.T)), int(m["graphs"][m["me"]]["nodes"][-1]), Quantity(float(d[0]), METRES),
                Quantity(float(d[1]), METRES), Quantity(float(d[2]), DIMENSIONLESS), _blocks(sd),
                Quantity(m["v"], COUNT), Quantity(m["k"], STEP))


def _refined(m, j) -> bool:
    """True iff an active closure path links i's graph and j's graph."""
    reach, todo = {m["me"]}, [m["me"]]
    while todo:
        r = todo.pop()
        for a, b, _ in m["active"]:
            for u, w in ((a, b), (b, a)):
                if u == r and w not in reach:
                    reach.add(w)
                    todo.append(w)
    return j in reach


def get_transform(m, i: int, j: int) -> Transform:
    """T^{ij} = T^{iW} · T^{Wj} from i's solve, with its covariance and status (§1.3). 1.1: for j in the deployment
    plan whose graph has not reached i, T^{Wj} is the plan pose with Σ_{Wj}^0, independent of i's solve."""
    _p0(m)
    if i != m["me"]:
        raise ValueError("get_transform: i must be the calling robot")
    v = Quantity(m["v"], COUNT)
    if j == i:
        z = Quantity(0.0, METRES)
        return Transform(z, z, Quantity(0.0, DIMENSIONLESS), _blocks(np.zeros((3, 3))), "refined", v)
    order = sorted(m["graphs"])
    a = order.index(i)
    o = m["origins"]
    oaa = o[3 * a:3 * a + 3, 3 * a:3 * a + 3]
    if j in m["graphs"]:
        b = order.index(j)
        t, ja, jb = between(m["est"][i]["mean"][0], m["est"][j]["mean"][0])
        joint = np.block([[oaa, o[3 * a:3 * a + 3, 3 * b:3 * b + 3]],
                          [o[3 * b:3 * b + 3, 3 * a:3 * a + 3], o[3 * b:3 * b + 3, 3 * b:3 * b + 3]]])
        status = "refined" if _refined(m, j) else "prior-only"
    elif j in m.get("plan", {}):  # the only plan read: plan[j], j ≠ i; T^{iW} stays i's solve (DECISION_LOG 92 (a))
        t, ja, jb = between(m["est"][i]["mean"][0], m["plan"][j])
        joint = np.block([[oaa, np.zeros((3, 3))], [np.zeros((3, 3)), m["plan_cov"]]])
        status = "prior-only"
    else:
        # 1.0 behaviour without a deployment plan (change note §9.4 item 1): no prior mean of T^{Wj} has reached i
        raise LookupError(f"robot {j} is not yet known to robot {i}: no T^(W{j}) prior has been delivered")
    jab = np.hstack([ja, jb])
    s = jab @ joint @ jab.T
    return Transform(Quantity(float(t[0]), METRES), Quantity(float(t[1]), METRES), Quantity(float(t[2]), DIMENSIONLESS),
                     _blocks(0.5 * (s + s.T)), status, v)


def graph_updates(m, since: Quantity) -> GraphUpdates:
    """Nodes whose world pose (mean or covariance) changed, or that are new, after version ``since`` (§1.3).
    Each node keeps the version of its last change, so the history is never truncated: complete is always true."""
    _p0(m)
    s = Quantity(_val(since, COUNT), COUNT)
    if s > Quantity(m["v"], COUNT):
        raise ValueError("graph_updates: since > v")
    nodes = sorted((j, int(k)) for j, e in m["est"].items()
                   for k, nv in zip(m["graphs"][j]["nodes"], e["node_v"]) if Quantity(nv, COUNT) > s)
    moved = sorted(j for j, tv in m["tf_v"].items() if Quantity(tv, COUNT) > s)
    return GraphUpdates(Quantity(m["v"], COUNT), tuple(nodes), tuple(moved), True)


def derive_position(m, anchors: Sequence[Anchor]) -> tuple[Derived, ...]:
    """CS-3 on i's current graph: p_W = T^{Wj}(x_node) ⊕ o_rel = y(j, node) ⊕ o_rel (§1.3). The covariance is the
    first-order propagation of the node's world-pose covariance plus o_rel's covariance rotated into F_W."""
    _p0(m)
    v, out = Quantity(m["v"], COUNT), []
    for an in anchors:
        g = m["graphs"].get(an.robot)
        if g is None or an.node not in g["nodes"]:
            out.append(Derived(None, None, None, "node-unknown", v))
            continue
        n = list(g["nodes"]).index(an.node)
        y, p = m["est"][an.robot]["mean"][n], m["est"][an.robot]["cov"][n]
        o = np.array([_val(an.dx, METRES), _val(an.dy, METRES), 0.0])
        q, j1, j2 = oplus(y, o)
        s = (j1 @ p @ j1.T)[:2, :2] + j2[:2, :2] @ _val(an.cov, M2) @ j2[:2, :2].T
        out.append(Derived(Quantity(float(q[0]), METRES), Quantity(float(q[1]), METRES),
                           Quantity(0.5 * (s + s.T), M2), "ok", v))
    return tuple(out)


def _psd(s) -> bool:
    if not np.all(np.isfinite(s)):
        return False
    if s.size == 0:
        return True
    w = np.linalg.eigvalsh(0.5 * (s + s.T))
    # eigenvalues are computed to within about n·ε_mach·‖S‖, so a tie at zero counts as PSD
    return bool(w.min() >= -s.shape[0] * np.finfo(float).eps * max(1.0, float(np.abs(w).max())))


def is_healthy(m, k: Quantity) -> Health:
    """healthy iff P0 holds, the last update ingested k, the range sensor is usable and every exposed covariance is
    finite and positive semi-definite, and the last CS-1 solve converged (§1.3)."""
    kk = Quantity(_val(k, STEP), STEP)
    if m.get("k") is None:
        return Health(False, None, None, False, {}, Quantity(m.get("v", 0), COUNT))
    covs = [m["origins"], m["delta_cov"]] + [c for e in m["est"].values() for c in e["cov"]]
    cov_ok = all(_psd(c) for c in covs) and bool(np.all(np.isfinite(m["cross0"])))
    last = Quantity(m["k"], STEP)
    since = {j: (kk - Quantity(m["last_lc"][j], STEP) if j in m["last_lc"] else None)
             for j in sorted(set(m["graphs"]) | set(m["last_lc"])) if j != m["me"]}
    conv = m["converged"]
    return Health(bool(last == kk and m["range_ok"] and cov_ok and conv), last, m["range_ok"], cov_ok, since,
                  Quantity(m["v"], COUNT), conv)


# ---------------------------------------------------------------- M03: submaps, CS-2 fusion, cell classes, frontiers, risk

@dataclass(frozen=True)
class SubmapView:
    robot: int
    L: Quantity          # L_j^sub, NATS, grid in F_j
    n: Quantity          # n_j, COUNT
    cell_size: Quantity  # METRES
    origin: tuple[Quantity, Quantity]  # lower-left corner of the grid in F_j, METRES
    version: Quantity    # COUNT


@dataclass(frozen=True)
class FusedMap:
    L: Quantity  # L_W, NATS, (rows, cols) in F_W
    n: Quantity  # n_W, COUNT
    v: Quantity


@dataclass(frozen=True)
class Frontier:
    id: str
    centroid: tuple[Quantity, Quantity]  # (x, y) in F_W, METRES
    size: Quantity  # COUNT
    v: Quantity


@dataclass(frozen=True)
class Access:
    """The §1.3 `accessibility` record (DECISION_LOG 105 (a)); length and the risks are None when not reachable."""
    reachable: bool
    length: Quantity | None        # d(P), METRES
    risk: Quantity | None          # risk(P), METRES
    risk_unknown: Quantity | None  # Σ ℓ u(c_m), METRES
    risk_narrow: Quantity | None   # Σ ℓ r(c_m), METRES
    risk_comm: Quantity | None     # Σ ℓ l(c_m), METRES
    v: Quantity


def _cfg(m):
    _p0(m)
    if "cfg" not in m:
        raise RuntimeError("no M03 map entries were given to the operator factory")
    return m["cfg"]


def get_submaps(m) -> tuple[SubmapView, ...]:
    """The submaps i holds, own and latest delivered copies, each in its own frame (§1.3)."""
    c = _cfg(m)
    o = Quantity(-0.5 * c["side"] * c["cell_size"], METRES)
    return tuple(SubmapView(j, Quantity(s["L"].copy(), NATS), Quantity(s["n"].copy(), COUNT), Quantity(c["cell_size"], METRES),
                            (o, o), Quantity(int(s["v"]), COUNT)) for j, s in sorted(m["sub"].items()))


def _fuse(m, omega=None):
    """CS-2 with per-robot weights ω_j (default 1, §1.2) over every robot whose submap and T^{Wj} i holds: the centre of
    each cell of F_W is mapped by the mean of T^{jW} into j's grid, the cell containing it is read (lower index on a
    boundary, the motion._index rule), a centre outside j's grid adds L_0 and count 0 (§1.1 R5-22). Each L_j^sub is
    clamped to [L_min, L_max] before it enters, then the sum is clamped."""
    c = _cfg(m)
    ell, side, o = c["cell_size"], c["side"], -0.5 * c["side"] * c["cell_size"]
    rows, cols = np.indices((c["rows"], c["cols"]))
    px, py = (cols + 0.5) * ell, (rows + 0.5) * ell
    acc, cnt = np.zeros(px.shape), np.zeros(px.shape, np.int64)
    idx = np.frompyfunc(lambda p: motion._index(p, ell, side), 1, 1)
    for j in sorted(set(m["sub"]) & set(m["est"])):
        t = m["est"][j]["mean"][0]  # T^{Wj} = y(j, 0)
        ct, st = math.cos(t[2]), math.sin(t[2])
        dx, dy = px - t[0], py - t[1]
        ci, ri = idx(ct * dx + st * dy - o), idx(-st * dx + ct * dy - o)
        ok = (ci != None) & (ri != None)  # noqa: E711 (object arrays)
        r_, c_ = ri[ok].astype(np.int64), ci[ok].astype(np.int64)
        w = 1.0 if omega is None else float(omega[j])
        acc[ok] += w * (np.clip(m["sub"][j]["L"][r_, c_], c["l_min"], c["l_max"]) - c["l_0"])
        cnt[ok] += m["sub"][j]["n"][r_, c_]
    return np.clip(c["l_0"] + acc, c["l_min"], c["l_max"]), cnt


_MEMO: dict[bytes, tuple] = {}  # outside m (R5-96); the key is a digest of every input, so a hit is never stale
_MEMO_MAX = 16


def _fused(m):
    """L_W, n_W, the cell classes of §1.1 (R5-16) and the risk layer u, r, l (R5-23), computed once per distinct input
    (fusion inputs and the l(c) snapshot) and returned read-only. Still a pure function of m."""
    c = m["cfg"]
    h = hashlib.sha256(repr(sorted(c.items())).encode() + m["link_l"].tobytes())
    for j in sorted(set(m["sub"]) & set(m["est"])):
        h.update(j.to_bytes(8, "big") + np.asarray(m["est"][j]["mean"][0], float).tobytes())
        h.update(m["sub"][j]["L"].tobytes() + m["sub"][j]["n"].tobytes())
    key = h.digest()
    out = _MEMO.get(key)
    if out is None:
        L, n = _fuse(m)
        seen = n > 0
        occ, free = seen & (L >= c["l_occ"]), seen & (L <= c["l_free"])
        u = ~(occ | free)  # unobserved or uncertain
        r = np.zeros_like(u)  # CL-18: d_nar = 0 in P3 to P10, so r ≡ 0
        out = (L, n, occ, free, u, r, m["link_l"].copy())
        for a in out:
            a.flags.writeable = False
        if len(_MEMO) >= _MEMO_MAX:
            _MEMO.pop(next(iter(_MEMO)))
        _MEMO[key] = out
    return out


def get_fused_map(m) -> FusedMap:
    """L_W by CS-2 with ω^map ≡ 1 (§1.2) and the fused count n_W (§1.3)."""
    _cfg(m)
    L, n = _fused(m)[:2]
    return FusedMap(Quantity(L.copy(), NATS), Quantity(n.copy(), COUNT), Quantity(m["v"], COUNT))


def _layers(m):
    """Cell classes occupied, free, and the risk layer u, r, l on L_W (read-only arrays)."""
    return _fused(m)[2:]


def get_frontiers(m) -> tuple[Frontier, ...]:
    """Free cells with an edge neighbour that is unobserved or uncertain, grouped 8-connected; id = SHA-256 of the
    cluster's (row, column) pairs in sorted order as 32-bit unsigned big-endian; sorted by id (§1.3, R5-17, R5-34)."""
    c = _cfg(m)
    _, free, u, _, _ = _layers(m)
    nb = np.zeros_like(u)
    nb[1:] |= u[:-1]
    nb[:-1] |= u[1:]
    nb[:, 1:] |= u[:, :-1]
    nb[:, :-1] |= u[:, 1:]
    labels, k = ndimage.label(free & nb, structure=np.ones((3, 3)))
    v, ell, out = Quantity(m["v"], COUNT), c["cell_size"], []
    for lab in range(1, k + 1):
        cells = np.argwhere(labels == lab)  # row-major, so already sorted by (row, column)
        if len(cells) < c["min_frontier"]:
            continue
        fid = hashlib.sha256(cells.astype(">u4").tobytes()).hexdigest()
        out.append(Frontier(fid, (Quantity(float(((cells[:, 1] + 0.5) * ell).mean()), METRES),
                                  Quantity(float(((cells[:, 0] + 0.5) * ell).mean()), METRES)), Quantity(len(cells), COUNT), v))
    return tuple(sorted(out, key=lambda f: f.id))


def accessibility(m, a, b, lambda_path: Quantity) -> Access:
    """motion.plan on L_W at version v with the same λ_path (§1.3, R5-19)."""
    c = _cfg(m)
    occ, _, u, r, l_ = _layers(m)
    p = plan_path(occ, u, r, l_, Quantity(c["cell_size"], METRES), lambda_path, a, b)
    return Access(p.reachable, p.length, p.risk, p.risk_unknown, p.risk_narrow, p.risk_comm, Quantity(m["v"], COUNT))
