"""M02 C-SLAM emulator, estimator side (IMapProvider 1.1, SOFTWARE_INTERFACES §1; COLLABORATIVE_SLAM CS-1 and §9;
D15 minimal variant; CL-16; P3_BRIEFS §5). 1.1 adds the optional factory input ``deployment_plan`` (DECISION_LOG 86).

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
whose variance is exactly zero (the exact-zero-diagonal test, R5-48), stopped when the largest step component is at
most √ε_mach · max(1, max |y|), a numerical setting derived from float64 precision, not a model value. The robust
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

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, ClassVar

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

from . import messages
from .core.state import fresh
from .simulator import RelativePose, invert
from .units import COUNT, DIMENSIONLESS, METRES, STEP, Quantity, UnitError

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
        if free.any():
            om = np.linalg.inv(s[np.ix_(free, free)])
            jf = jac[free]
            ri.append(np.repeat(cols, cols.size))
            ci.append(np.tile(cols, cols.size))
            vals.append((jf.T @ om @ jf).ravel())
            np.add.at(g, cols, jf.T @ om @ r[free])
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
    every robot (II-1)."""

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

    @classmethod
    def from_config(cls, config, deployment_plan=None) -> "CSlamMap":
        return cls({"s_kf": config["scenario.slam.s_kf"], "lc_kernel": config["scenario.slam.lc_kernel"],
                    "pose_sigma_xy": config["scenario.robot.pose_sigma_xy"],
                    "pose_sigma_theta": config["scenario.robot.pose_sigma_theta"], "deployment_plan": deployment_plan})

    def init(self):
        return {"m": {"v": 0, "k": None}}  # empty map state, v = 0, no x (§1.1 initialisation)

    def update(self, xi, action, obs, deliveries, earlier):
        m = fresh(xi["m"])  # deep copy: the steps below write into nested objects, and ξ_{i,t} must stay unchanged (R5-61)
        first = m["k"] is None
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
        if changed:
            m["v"] += 1
            self._estimate(m)
        m["k"], m["range_ok"] = k, bool(obs.estimate.range_ok)
        p = get_pose(m, "W")
        return {"m": m, "x": (p.x, p.y, p.theta)}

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
