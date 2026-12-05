"""Pilot P-6: robot-level vs team-level guarantee check on synthetic decoys (PILOT_PROTOCOLS §P-6).

Every decoy produces evidence items whose true log-likelihood ratio under H0 is Z ~ N(−θ, 2θ), so E_0[e^Z] = 1.
The evidence statistic Λ is the weighted sum of MAV-7; a decoy "crosses" if Λ ever reaches A^SPRT within K_max
items. Nominal cases must stay below their bound, stress cases must exceed e^{−A} in the predicted way, and S1
is the negative control that must be flagged. Thresholds come from MAV-3, replicate counts from the stable-n rule of
TESTING_STRATEGY §5.2, and every rate is judged by the one-sided exact binomial direction rule at level a = 0.05.

The stress settings (c, k_dup, ρ_c, a_AR, ω_low, τ, the θ grid) are pilot sweep values chosen to make each
violation visible; they are not model parameters and are never used outside this pilot.

    python -m swarmsim.pilot_p6 --seed 1 --out results/P6.json
"""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from scipy import optimize, stats

from .experiments import clopper_pearson
from .streams import require_single_threaded_blas, seed_sequence

LEVEL = 0.05
POWER = 0.8
WINDOW = 400                       # stable-n window of the protocol
N_ROBOTS = 3
ROWS = ((0.01, 0.10), (0.05, 0.10), (0.05, 0.20), (0.10, 0.10))  # (α_err, β_err), MULTI_AGENT_VERIFICATION §13.1
THETAS = (0.1, 0.5, 2.0)
K_START, K_CAP = 100, 12800
S6_KS = (100, 400, 1600, 6400, 25600)  # far beyond the mission horizon, to test H-P6c (growth with the horizon)
S6_TAU = 20.0
MISSION_LOOKS = 18      # ≈ mean evidence items per decoy in a 300 s mission (Q3-E1: 17.5)
R_SCALE = 4             # the protocol allows R > R_MC ("synthetic draws are cheap"); the pass rule is unchanged
FOLLOWUP_SCALE = 16     # unflagged negative control: re-run at 16 · R = 64 · R_MC (protocol: "increase R_MC")


# ------------------------------------------------------------------ thresholds and the replicate rule
def thresholds(alpha_err: float, beta_err: float, n: int = N_ROBOTS) -> dict[str, float]:
    """MAV-3 with the Bonferroni shares, and α_W of MULTI_AGENT_VERIFICATION §4."""
    a_rob, b_rob = alpha_err / n, beta_err / n
    return {"A": math.log((1 - b_rob) / a_rob), "B": math.log(b_rob / (1 - a_rob)),
            "per_robot_bound": a_rob / (1 - b_rob), "alpha_W": alpha_err / (1 - beta_err / n)}


def x_crit(n: int, b: float, a: float = LEVEL) -> int:
    """Smallest x with P_b(X ≥ x) ≤ a; a rate fails bound b iff X ≥ x_crit (one-sided CP lower bound > b)."""
    x = int(stats.binom.ppf(1 - a, n, b)) + 1
    while x > 1 and stats.binom.sf(x - 2, n, b) <= a:
        x -= 1
    while stats.binom.sf(x - 1, n, b) > a:
        x += 1
    return x


def fails(k: int, n: int, b: float) -> bool:
    return b < 1.0 and k >= x_crit(n, b)


def stable_n(b: float) -> tuple[int, int]:
    """(first n with power ≥ 0.8, smallest n with power ≥ 0.8 on the whole window [n, n + 400]) for violation 2b."""
    n_max = int(20 / b) + WINDOW
    ns = np.arange(1, n_max + 1)
    xc = stats.binom.ppf(1 - LEVEL, ns, b) + 1
    for _ in range(2):  # exactness guard around the ppf edge, as in x_crit
        xc = np.where((xc > 1) & (stats.binom.sf(xc - 2, ns, b) <= LEVEL), xc - 1, xc)
        xc = np.where(stats.binom.sf(xc - 1, ns, b) > LEVEL, xc + 1, xc)
    ok = stats.binom.sf(xc - 1, ns, 2 * b) >= POWER
    first = int(ns[ok.argmax()])
    bad = np.flatnonzero(~ok)
    stable = next(int(n) for n in ns[first - 1:] if not ((bad >= n - 1) & (bad <= n - 1 + WINDOW)).any())
    return first, stable


# ------------------------------------------------------------------ S4 exponent and the trend test
def s4_exponent(theta: float, w_low: float) -> float | None:
    """r* > 0 solving E_0[e^{rW}] = 1 for W = Z (Z > 0), w_low·Z (Z ≤ 0); None if E_0[W] ≥ 0 (rate → 1)."""
    mu, s = -theta, math.sqrt(2 * theta)

    def part(t: float, upper: bool) -> float:  # E[e^{tZ}; Z > 0] or E[e^{tZ}; Z ≤ 0], closed form
        z = (mu + t * s * s) / s
        return math.exp(t * mu + 0.5 * t * t * s * s) * stats.norm.cdf(z if upper else -z)

    pos = s * stats.norm.pdf(mu / s) + mu * stats.norm.cdf(mu / s)          # E[Z; Z > 0]
    if pos + w_low * (mu - pos) >= 0:
        return None
    g = lambda r: part(r, True) + part(r * w_low, False) - 1.0  # noqa: E731
    return float(optimize.brentq(g, 1e-9, 1.0)) if g(1.0) > 0 else None


def trend_test(ks: list[int], ns: list[int], xs: list[float]) -> float:
    """One-sided Cochran–Armitage test for a rate increasing in x; returns the p-value."""
    k, n, x = (np.asarray(v, dtype=float) for v in (ks, ns, xs))
    p = k.sum() / n.sum()
    var = p * (1 - p) * ((n * x * x).sum() - (n * x).sum() ** 2 / n.sum())
    return 1.0 if var <= 0 else float(stats.norm.sf((x * (k - n * p)).sum() / math.sqrt(var)))


# ------------------------------------------------------------------ the synthetic evidence model
@dataclass(frozen=True)
class Case:
    name: str
    weight: str = "one"      # one | uniform | scale | s4 | s5
    factor: float = 1.0      # c (S1) or 1 + (k_dup − 1)ρ_c (S2)
    w_low: float = 1.0       # S4
    ar: float = 0.0          # S3
    decay: float = 1.0       # S6: e^{−1/τ}
    robots: int = 1          # independent proposers (team cases)


def _rng(seed: int, key: tuple[int, ...]) -> np.random.Generator:
    base = seed_sequence(seed, "pilot_p6")
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(base.entropy, spawn_key=base.spawn_key + key)))


def simulate(case: Case, theta: float, A: float, B: float, r: int, rng: np.random.Generator,
             k_fixed: int | None = None) -> dict[str, Any]:
    """Ever-cross counts with and without absorption at B, over r decoys × robots evidence streams.

    K_max doubles from K_START until the free-run rate changes by at most its Monte-Carlo standard error
    (truncation can only under-count crossings), capped at K_CAP; k_fixed runs exactly that many items.
    """
    m = r * case.robots
    lam = np.zeros(m)
    eps = rng.standard_normal(m)                     # AR(1) state (S3), unit stationary variance
    free = np.zeros(m, bool)
    absorbed_cross = np.zeros(m, bool)
    alive = np.ones(m, bool)                         # not yet absorbed at B or A (N1 variant)
    over = np.full(m, np.nan)
    sd = math.sqrt(2 * theta)
    k_done, target, prev_rate = 0, (k_fixed or K_START), None
    while True:
        for _ in range(target - k_done):
            if case.ar:
                eps = case.ar * eps + math.sqrt(1 - case.ar ** 2) * rng.standard_normal(m)
            else:
                eps = rng.standard_normal(m)
            z = -theta + sd * eps
            if case.weight == "uniform":
                w = rng.random(m) * z                # weight drawn independently of the value (predictable)
            elif case.weight == "scale":
                w = case.factor * z
            elif case.weight == "s4":
                w = np.where(z > 0, z, case.w_low * z)
            elif case.weight == "s5":
                w = np.where(z >= 0, z, 0.0)
            else:
                w = z
            # shortcut: Λ is the MAV-7 sum accumulated inline; M21 (P8) does not exist yet. In P8, compute Λ with
            # M21's own function here, so this pilot becomes M21's property test (H-P6a proper).
            lam = case.decay * lam + w
            hit = lam >= A
            new = hit & ~free
            over[new] = lam[new] - A
            free |= hit
            absorbed_cross |= hit & alive
            alive &= (lam > B) & ~hit
        k_done = target
        team = free.reshape(r, case.robots).any(axis=1)
        rate = team.mean()
        if k_fixed is not None:
            break
        se = math.sqrt(rate * (1 - rate) / r)
        # "≤" rather than the protocol's "<", so a rate of 0 (SE = 0) stops; the cap only binds where the rate → 1
        if (prev_rate is not None and abs(rate - prev_rate) <= se) or target >= K_CAP:
            break
        prev_rate, target = rate, target * 2
    per_robot = free.reshape(r, case.robots)[:, 0]
    return {"n": r, "K_max": k_done, "cap_hit": k_fixed is None and k_done >= K_CAP,
            "team_cross": int(team.sum()), "robot_cross": int(per_robot.sum()),
            "absorbing_cross": int(absorbed_cross.reshape(r, case.robots)[:, 0].sum()),
            "overshoot_mean": float(np.nanmean(over)) if free.any() else None,
            "overshoot_deciles": ([float(q) for q in np.nanquantile(over, np.linspace(0.1, 0.9, 9))]
                                  if free.any() else None)}


def _judge(k: int, n: int, bound: float) -> dict[str, Any]:
    lo, hi = clopper_pearson(k, n)
    return {"crossings": k, "n": n, "rate": k / n, "ci95": [lo, hi], "bound": bound,
            "x_crit": x_crit(n, bound) if bound < 1 else None, "fails_bound": fails(k, n, bound)}


# ------------------------------------------------------------------ the pilot
def run(seed: int = 1, thetas=THETAS, rows=ROWS) -> dict[str, Any]:
    out: dict[str, Any] = {"protocol": "PILOT_PROTOCOLS §P-6", "seed": seed, "level": LEVEL, "N": N_ROBOTS,
                           "thetas": list(thetas), "rows": []}
    for ri, (a_err, b_err) in enumerate(rows):
        th = thresholds(a_err, b_err)
        A, B, b_rob, a_w = th["A"], th["B"], th["per_robot_bound"], th["alpha_W"]
        r_mc_rob, r_mc_team = stable_n(b_rob)[1], stable_n(a_w)[1]
        n_rob, n_team = R_SCALE * r_mc_rob, R_SCALE * r_mc_team
        a_nb = math.log((1 - b_err / N_ROBOTS) / a_err)          # T-noBonf: α_err instead of α_err/N, β share kept
        row: dict[str, Any] = {"alpha_err": a_err, "beta_err": b_err, **th, "R_MC_robot": r_mc_rob,
                               "R_MC_team": r_mc_team, "R_robot": n_rob, "R_team": n_team, "by_theta": []}
        for ti, theta in enumerate(thetas):
            def go(ci: int, case: Case, r: int, a: float = A, **kw) -> dict[str, Any]:
                return simulate(case, theta, a, B, r, _rng(seed, (ri, ti, ci)), **kw)

            res: dict[str, Any] = {"theta": theta, "cases": {}}
            c = res["cases"]
            s = go(0, Case("N0"), n_rob)
            c["N0"] = {**_judge(s["robot_cross"], n_rob, b_rob), "K_max": s["K_max"], "cap_hit": s["cap_hit"],
                       "overshoot_mean": s["overshoot_mean"], "overshoot_deciles": s["overshoot_deciles"],
                       "nominal": True}
            c["N1"] = {**_judge(s["absorbing_cross"], n_rob, b_rob), "K_max": s["K_max"], "nominal": True,
                       "not_above_N0": s["absorbing_cross"] <= s["robot_cross"]}
            s = go(1, Case("N2", weight="uniform"), n_rob)
            c["N2"] = {**_judge(s["robot_cross"], n_rob, b_rob), "K_max": s["K_max"], "nominal": True}
            s = go(2, Case("T-ind", robots=N_ROBOTS), n_team)
            c["T-ind"] = {**_judge(s["team_cross"], n_team, a_w), "K_max": s["K_max"], "nominal": True,
                          "independence_approx": 1 - (1 - b_rob) ** N_ROBOTS}
            s = go(3, Case("T-shared"), n_team)  # one shared evidence set: every robot holds the same Λ
            c["T-shared"] = {**_judge(s["robot_cross"], n_team, b_rob), "K_max": s["K_max"], "nominal": True}
            s = go(4, Case("T-noBonf", robots=N_ROBOTS), n_team, a=a_nb)
            c["T-noBonf"] = {**_judge(s["team_cross"], n_team, a_err), "K_max": s["K_max"], "design_check": True}
            stress = [("S1 c=1.5", Case("S1", "scale", factor=1.5), A / 1.5),
                      ("S1 c=2", Case("S1", "scale", factor=2.0), A / 2.0),
                      ("S1 c=3", Case("S1", "scale", factor=3.0), A / 3.0),
                      ("S2 k=2 rho=0.5", Case("S2", "scale", factor=1.5), A / 1.5),
                      ("S2 k=2 rho=1", Case("S2", "scale", factor=2.0), A / 2.0),
                      ("S3 a=0.3", Case("S3", ar=0.3), A * 0.7 / 1.3),
                      ("S3 a=0.6", Case("S3", ar=0.6), A * 0.4 / 1.6)]
            for w_low in (0.8, 0.5):
                rs = s4_exponent(theta, w_low)
                stress.append((f"S4 w_low={w_low}", Case("S4", "s4", w_low=w_low), None if rs is None else rs * A))
            stress.append(("S5 cut=0", Case("S5", "s5"), None))
            for j, (name, case, expo) in enumerate(stress):
                s = go(10 + j, case, n_rob)
                pred = 1.0 if expo is None else math.exp(-expo)
                e = {**_judge(s["robot_cross"], n_rob, b_rob), "K_max": s["K_max"], "predicted_bound": pred,
                     "fails_predicted": fails(s["robot_cross"], n_rob, pred), "stress": True}
                if name.startswith("S3"):
                    e["approximation"] = True
                    e["ratio_to_prediction"] = e["rate"] / pred
                    e["as_predicted"] = e["fails_bound"]
                else:
                    e["as_predicted"] = e["fails_bound"] and not e["fails_predicted"]
                if name.startswith("S4"):
                    e["r_star"] = None if expo is None else expo / A
                if name.startswith("S1") and not e["fails_bound"]:
                    # protocol remedy for an unflagged negative control: increase R (to 64 · R_MC)
                    n_up = FOLLOWUP_SCALE * n_rob
                    f = go(50 + j, case, n_up)
                    e["followup"] = {**_judge(f["robot_cross"], n_up, b_rob), "K_max": f["K_max"]}
                c[name] = e
            decay = math.exp(-1 / S6_TAU)
            ks = [go(30 + j, Case("S6", decay=decay), n_rob, k_fixed=k)["robot_cross"] for j, k in enumerate(S6_KS)]
            p = trend_test(ks, [n_rob] * len(ks), [math.log2(k) for k in S6_KS])
            mission = go(40, Case("S6", decay=decay), n_rob, k_fixed=MISSION_LOOKS)["robot_cross"]
            free = go(41, Case("N0"), n_rob, k_fixed=MISSION_LOOKS)["robot_cross"]
            c["S6 tau=20"] = {"K_grid": list(S6_KS), "crossings": ks, "n": n_rob,
                              "rates": [k / n_rob for k in ks], "trend_p": p, "increasing": p < LEVEL,
                              "mission_K": MISSION_LOOKS, "mission_rate": mission / n_rob,
                              "mission_rate_without_decay": free / n_rob,
                              "mission_exceeds_bound": fails(mission, n_rob, b_rob)}
            nominal_ok = all(not v["fails_bound"] for v in c.values() if v.get("nominal"))
            control = all(v["fails_bound"] for k, v in c.items() if k.startswith("S1"))
            res["summary"] = {
                "nominal_pass": nominal_ok and c["N1"]["not_above_N0"],
                "negative_control_flagged": control,
                "stress_as_predicted": {k: v["as_predicted"] for k, v in c.items() if v.get("stress")},
                "S6_increasing": c["S6 tau=20"]["increasing"],
                "T_noBonf_exceeds_alpha_err": c["T-noBonf"]["fails_bound"]}
            row["by_theta"].append(res)
        out["rows"].append(row)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    require_single_threaded_blas()
    text = json.dumps(run(a.seed), indent=1, sort_keys=True)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
