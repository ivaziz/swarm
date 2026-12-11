"""Row 7b harness (P3_BRIEFS §10): B2/B3 diagnosis runs (Part 1) and the §1.4 L_free / L_occ calibration (Part 2).

Not collected by pytest (no test_ prefix). Ground truth is read here only, offline, on the M25 side: the controllers
are the shipped B2/B3 controllers, and the wrappers below only record what they did.

    cd code && .venv/bin/python -m tests.validation.row7b_harness run BASELINE SEED VARIANT [FAMILY INDEX DUMP.npz]
    cd code && .venv/bin/python -m tests.validation.row7b_harness calibrate DUMP.npz ...

VARIANT is ``eng0`` or tokens joined by ``+``: ``row7a`` (the row 7a start thresholds L_free = -0.4, L_occ = 0.85),
``drift0`` (q_xy = q_θ = 0), ``th0`` (q_θ = 0), ``xy0`` (q_xy = 0), ``anchored`` (scans re-rendered at the current
CS-1 node estimates instead of the rigid own submap), ``stalloff`` (the B2/B3 stall rule disabled).
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import tomllib  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

CONFIG = Path(__file__).resolve().parents[2] / "configs" / "engineering_v0.toml"
ROW7A_THRESHOLDS = {"scenario.mapping.l_free": -0.4, "scenario.mapping.l_occ": 0.85}  # as committed at c2593ad


def raw_config(changes):
    with open(CONFIG, "rb") as f:
        raw = tomllib.load(f)
    for path, value in changes.items():
        node = raw
        for part in path.split("."):
            node = node[part]
        node["value"] = value
    return raw


# ---------------------------------------------------------------- Part 2: §1.4 selection rule

def levels(L, occ, digits=9):
    """Attained values of L_W on observed cells, each with its cell count and its count of GT-occupied cells.
    L_W is a clamped sum of ΔL_hit and ΔL_miss steps, so rounding merges float noise into its levels."""
    L = np.round(np.asarray(L, float), digits)
    vals, inv = np.unique(L, return_inverse=True)
    return [(float(v), int(c), int(o)) for v, c, o in zip(vals, np.bincount(inv), np.bincount(inv, weights=occ))]


MARGIN_LEVEL = 0.10  # clopper_pearson level of a one-sided 95 % bound (DECISION_LOG 107 (a)); its default is two-sided


def n_eps(eps):
    """Smallest n at which zero errors give a one-sided 95 % Clopper-Pearson upper bound <= eps (§1.4 (ii))."""
    return math.ceil(math.log(0.05) / math.log(1 - eps))


def margin_ok(window, eps):
    """§1.4 (ii): fill the window level by level, from the threshold outward, to at least n_eps(eps) cells (or all
    levels), then require the one-sided 95 % upper bound of its error rate <= eps. window yields (cells, errors)."""
    from swarmsim.experiments import clopper_pearson

    n = k = 0
    for c, err in window:
        n, k = n + c, k + err
        if n >= n_eps(eps):
            break
    return n > 0 and clopper_pearson(k, n, level=MARGIN_LEVEL)[1] <= eps


def select(lv, eps_free, eps_occ, l_0, l_min, l_max):
    """SOFTWARE_INTERFACES §1.4: L_free is the largest attained value in [L_min, L_0) that meets (i) its false-free
    rate (occupied share of cells with L_W ≤ t) is ≤ eps_free, and (ii) the margin condition (margin_ok); L_occ the
    smallest attained value in (L_0, L_max] that meets (i) its false-occupied rate (free share of cells with
    L_W ≥ t) is ≤ eps_occ, and (ii). Each is (t, k, n) with the counts of (i), or None if no attained value meets
    both."""
    lv = sorted(lv)
    free = occ = None
    for i, (t, _, _) in enumerate(lv):
        n = sum(c for v, c, _ in lv if v <= t)
        k = sum(o for v, _, o in lv if v <= t)
        if (l_min <= t < l_0 and n and k / n <= eps_free
                and margin_ok(((c, o) for _, c, o in reversed(lv[:i + 1])), eps_free)):
            free = (t, k, n)
        n = sum(c for v, c, _ in lv if v >= t)
        k = sum(c - o for v, c, o in lv if v >= t)
        if (occ is None and l_0 < t <= l_max and n and k / n <= eps_occ
                and margin_ok(((c, c - o) for _, c, o in lv[i:]), eps_occ)):
            occ = (t, k, n)
    return free, occ


def calibrate(paths):
    from swarmsim.experiments import clopper_pearson

    raw = tomllib.load(open(CONFIG, "rb"))
    m, e = raw["scenario"]["mapping"], raw["scenario"]["eval"]
    eps = (e["eps_free"]["value"], e["eps_occ"]["value"])
    Ls, occs, maps = [], [], 0
    for p in paths:
        d = np.load(p)
        for L, n in zip(d["L"], d["n"]):
            Ls.append(L[n > 0])
            occs.append(d["occ"][n > 0])
            maps += 1
    lv = levels(np.concatenate(Ls), np.concatenate(occs))
    free, occ = select(lv, *eps, m["l_0"]["value"], m["l_min"]["value"], m["l_max"]["value"])
    n_all = sum(c for _, c, _ in lv)
    print(f"maps {maps} observed cells {n_all} attained values {len(lv)} eps_free {eps[0]} eps_occ {eps[1]}")
    print("levels", json.dumps(lv))
    for name, r in (("L_free", free), ("L_occ", occ)):
        if r is None:
            print(f"{name}: no attained value meets its bound")
        else:
            t, k, n = r
            print(f"{name} {t} k {k} n {n} rate {k / n:.6f} one-sided 95% CP upper {clopper_pearson(k, n, level=0.10)[1]:.6f}")
    if free and occ:
        unc = sum(c for v, c, _ in lv if free[0] < v < occ[0])
        print(f"uncertain fraction of observed cells {unc / n_all:.6f}")
    best_ff = min((sum(o for v, _, o in lv if v <= t) / sum(c for v, c, _ in lv if v <= t), t) for t, _, _ in lv if t < 0)
    best_fo = min((sum(c - o for v, c, o in lv if v >= t) / sum(c for v, c, _ in lv if v >= t), t) for t, _, _ in lv if t > 0)
    print(f"lowest false-free rate {best_ff[0]:.4f} at {best_ff[1]}; lowest false-occupied rate {best_fo[0]:.4f} at {best_fo[1]}")


# ---------------------------------------------------------------- Part 1: one factor at a time

def run(name, seed, variant, family="train", index=0, dump=None):
    from swarmsim import cslam
    from swarmsim.baselines import b2, b3
    from swarmsim.config import Config
    from swarmsim.run import run_episode
    from swarmsim.simulator import Scenario, Simulator

    class Anchored(cslam.CSlamMap):
        """Counterfactual to the rigid own submap: every scan is kept with its keyframe node and offset, and the own
        submap is re-rendered at the current CS-1 node estimates whenever a re-solve moved an own node."""

        def __init__(self, params):
            super().__init__(params)
            self.scans, self.rendered = [], None

        def update(self, xi, action, obs, deliveries, earlier):
            out = super().update(xi, action, obs, deliveries, earlier)
            m = out["m"]
            if m.get("range_ok") and obs.scan_ranges.size > 0:
                self.scans.append((int(m["graphs"][m["me"]]["nodes"][-1]), m["delta"].copy(), obs))
            mean = m["est"][m["me"]]["mean"]
            if self.rendered is not None and np.array_equal(self.rendered, mean[:len(self.rendered)]):
                self.rendered = mean.copy()
                return out  # no own node moved, so the incremental submap equals the re-rendered one
            self.rendered = mean.copy()
            s, c = m["sub"][m["me"]], m["cfg"]
            s["L"], s["n"] = np.full_like(s["L"], c["l_0"]), np.zeros_like(s["n"])
            nodes, saved = list(m["graphs"][m["me"]]["nodes"]), (m["est"], m["delta"])
            for node, d, o in self.scans:  # re-integrate through the shipped _integrate at the re-solved pose
                n = nodes.index(node)
                m["est"] = {**saved[0], m["me"]: {**saved[0][m["me"]], "mean": saved[0][m["me"]]["mean"][:n + 1],
                                                  "cov": saved[0][m["me"]]["cov"][:n + 1]}}
                m["delta"] = d
                self._integrate(m, o)
            m["est"], m["delta"] = saved
            return out

    class NoAdd(set):
        def add(self, x):
            pass

    changes = dict(ROW7A_THRESHOLDS) if "row7a" in variant else {}
    if "drift0" in variant or "xy0" in variant:
        changes["scenario.slam.odom_var_rate_xy"] = 0.0
    if "drift0" in variant or "th0" in variant:
        changes["scenario.slam.odom_var_rate_theta"] = 0.0
    cfg = Config(raw_config(changes))
    base = {"b2": b2.B2Controller, "b3": b3.B3Controller}[name]
    stalls, dr, sig = {}, {}, {}

    def make(i, geometry, config):
        c = base.for_robot(i, geometry, config)
        if "anchored" in variant:
            c.op = Anchored(c.mp)
        if "stalloff" in variant:
            c.blocked, c.stalled = NoAdd(), (lambda: None)
        else:
            orig = c.stalled
            c.stalled = lambda: (stalls.__setitem__(i, stalls.get(i, 0) + 1), orig())
        rec = c.receive

        def receive(obs, delivered):  # records dead reckoning and the estimator's own sigma, offline
            out = rec(obs, delivered)
            if obs.k == 0:
                dr[i] = {0: np.array([q.value for q in c.xi["x"]])}
            else:
                o = obs.odometry
                dr[i][obs.k] = cslam.oplus(dr[i][obs.k - 1], np.array([o.dx.value, o.dy.value, o.dtheta.value]))[0]
            p = cslam.get_pose(c.m, "W")
            sig[i] = (float(np.sqrt(np.trace(p.cov.pp.value))), float(np.sqrt(p.cov.thetatheta.value)))
            return out
        c.receive = receive
        return c

    make.__self__ = base  # run_episode reads REQUIRED_ENTRIES from the factory's class
    r = run_episode(cfg, seed, Scenario(family, index), make)
    gt = {(x["robot"], x["k"]): x["payload"] for x in r.monitor.records("pose", ground_truth=True)}
    err = {}
    for s in r.monitor.records("step"):
        g = gt.get((s["robot"], s["k"]))
        if g is None:  # the tap logs no pose record at k = 0
            continue
        err.setdefault(s["robot"], []).append((s["k"], math.hypot(s["payload"]["x"] - g["x"], s["payload"]["y"] - g["y"])))
    kend = {i: v[-1][0] for i, v in err.items()}
    out = {"b": name, "seed": seed, "variant": variant, "family": family, "index": index,
           "cov": round(r.metrics["coverage"], 3), "mapc_a": round(r.metrics["mapc_a"], 3),
           "final_err": {i: round(v[-1][1], 2) for i, v in err.items()},
           "mean_err": round(float(np.mean([e for v in err.values() for _, e in v])), 2),
           "dr_final_err": {i: round(math.hypot(dr[i][k][0] - gt[i, k]["x"], dr[i][k][1] - gt[i, k]["y"]), 2)
                            for i, k in kend.items()},
           "sigma_xy_final": {i: round(s[0], 2) for i, s in sig.items()},
           "sigma_th_final": {i: round(s[1], 3) for i, s in sig.items()},
           "idle": round(float(np.mean([s["payload"]["idle"] for s in r.monitor.records("step")])), 2),
           "stalls": sum(stalls.values()), "cap_exit_steps": r.metrics["cap_exit_steps"]}
    out["final_err_max"] = max(out["final_err"].values())
    print(json.dumps(out), flush=True)
    out["mapc_a_raw"] = r.metrics["mapc_a"]  # unrounded, for pass rules; "mapc_a" is for display (R5-144)
    if dump:  # Part 2: per robot, the final fused L_W and n_W, and GT occupancy from a fresh reset (offline)
        sim = Simulator(cfg)
        sim.reset(seed, Scenario(family, index))
        fm = [cslam.get_fused_map(c.m) for c in r.controllers]
        np.savez_compressed(dump, L=np.stack([f.L.value for f in fm]), n=np.stack([f.n.value for f in fm]),
                            occ=sim.map.occupied)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "calibrate":
        calibrate(a[1:])
    else:
        run(a[1], int(a[2]), a[3], a[4] if len(a) > 4 else "train", int(a[5]) if len(a) > 5 else 0,
            a[6] if len(a) > 6 else None)
