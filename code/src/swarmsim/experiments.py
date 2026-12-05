"""Phase 1 engineering experiments for Q-SIM3 and Q-SIM4 (DECISION_LOG 26).

Q3-E1 (separation sweep): how B1's single-detection confirmation rule behaves as the class separation of the stage
scores grows. The stage-score separation is scaled by κ (μ_real ← μ_decoy + κ·(μ_real − μ_decoy)); p_stage and
c_LLR are re-calibrated for every κ by CAL-PSTAGE-1 / CAL-CLLR-1. Runs use the **validation** map family. This is
a sensitivity analysis, not a tuning step: no κ is adopted from it.

Q4-E1 (calibration population): whether p_stage calibrated on uniformly sampled viewpoints (CAL-PSTAGE-1) is
calibrated for the viewpoints robots actually see. B1 detections from **pilot**-family runs, labelled from ground
truth, are split by seed into a fit half and an evaluation half. On the evaluation half the uniform model and a
trajectory-fitted model are compared by mean log-loss and by the reliability test.

Uncertainty: Clopper–Pearson intervals at level a = 0.05 (TESTING_STRATEGY §5.2).

    python -m swarmsim.experiments qsim3 --config configs/engineering_v0.toml --kappas 1 1.5 2 2.5 3 --seeds 25
    python -m swarmsim.experiments qsim4 --config configs/engineering_v0.toml --seeds 40
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import tomllib
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np
from scipy import special, stats

from . import calibration
from .config import Config
from .perception import STAGES, GaussianStageModel, fit_c_llr
from .run import run_episode
from .simulator import Scenario

LEVEL = 0.05


def clopper_pearson(k: int, n: int, level: float = LEVEL) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    lo = float(stats.beta.ppf(level / 2, k, n - k + 1)) if k > 0 else 0.0
    hi = float(stats.beta.ppf(1 - level / 2, k + 1, n - k)) if k < n else 1.0
    return lo, hi


def separation(p_perc: dict) -> float:
    """S = Σ_k ((μ_real,k − μ_decoy,k)/σ_k)²: single-detection information at view quality v = 1."""
    return float(sum(((p_perc[f"mu_real_{s}"] - p_perc[f"mu_decoy_{s}"]) / p_perc[f"sigma_{s}"]) ** 2
                     for s in STAGES))


def single_look_crossing(S: float, A: float, v: float = 1.0) -> tuple[float, float]:
    """Closed form for the oracle LLR at known v: LLR | real ~ N(v²S/2, v²S), LLR | decoy ~ N(−v²S/2, v²S).
    Returns (P(LLR ≥ A | real), P(LLR ≥ A | decoy))."""
    if v <= 0:
        return 0.0, 0.0
    sd = v * math.sqrt(S)
    return float(stats.norm.sf((A - v * v * S / 2) / sd)), float(stats.norm.sf((A + v * v * S / 2) / sd))


def scaled_config(raw: dict, kappa: float) -> Config:
    """Configuration with the stage-score separation scaled by κ and p_stage, c_LLR re-calibrated for it."""
    r = copy.deepcopy(raw)
    perc = r["scenario"]["perception"]
    for s in STAGES:
        mu0 = perc[f"mu_decoy_{s}"]["value"]
        perc[f"mu_real_{s}"]["value"] = mu0 + kappa * (perc[f"mu_real_{s}"]["value"] - mu0)
    cfg = Config(r)
    p_perc = cfg.group("scenario.perception")
    rows, c, _ = calibration.calibrate(GaussianStageModel.from_params(p_perc), p_perc,
                                       cfg.group("scenario.calibration"))
    r["MULTI_AGENT_VERIFICATION"]["p_stage"]["value"] = rows
    r["MULTI_AGENT_VERIFICATION"]["c_LLR"]["value"] = c
    return Config(r)


def object_outcomes(result) -> dict[str, Any]:
    """Per-object and per-detection outcomes of one episode, from M25 records only."""
    mon = result.monitor
    links = {(x["robot"], x["k"], x["payload"]["det_index"]): x["payload"] for x in mon.records("detection_link", True)}
    placed = {x["payload"]["object_id"]: x["payload"]["is_real"] for x in mon.records("placement", True)}
    looks = {oid: 0 for oid in placed}
    confirmed_at: dict[int, float] = {}
    per_look = []
    seen_conf: set[tuple[int, int]] = set()
    for d in mon.records("detection"):
        link = links[(d["robot"], d["k"], d["payload"]["det_index"])]
        oid = link["object_id"]
        looks[oid] += 1
        per_look.append((link["is_real"], link["view_quality"], d["payload"]["Lambda_ig"]))
        key = (d["robot"], d["payload"]["hyp"])
        if d["payload"]["state"] == "Confirmed" and key not in seen_conf:
            seen_conf.add(key)
            confirmed_at.setdefault(oid, d["t"])
    return {"placed": placed, "looks": looks, "confirmed_at": confirmed_at, "per_look": per_look}


def qsim3(raw: dict, kappas: Sequence[float], seeds: Sequence[int], family: str = "validation") -> dict[str, Any]:
    out = {"experiment": "Q3-E1", "family": family, "seeds": list(seeds), "level": LEVEL, "rows": []}
    for kappa in kappas:
        cfg = scaled_config(raw, kappa)
        A = cfg["MULTI_AGENT_VERIFICATION.A_SPRT"]
        S = separation(cfg.group("scenario.perception"))
        tally = {"real": [0, 0, 0], "decoy": [0, 0, 0]}  # placed, detected, confirmed
        looks_cross = {"real": [0, 0], "decoy": [0, 0]}
        ttc, looks_per_decoy = [], []
        by_v = {b: [0, 0] for b in range(4)}  # real detections per v quartile: [n, crossings]
        for seed in seeds:
            o = object_outcomes(run_episode(cfg, seed, Scenario(family, seed)))
            for oid, is_real in o["placed"].items():
                cls = "real" if is_real else "decoy"
                tally[cls][0] += 1
                tally[cls][1] += o["looks"][oid] > 0
                tally[cls][2] += oid in o["confirmed_at"]
                if is_real and oid in o["confirmed_at"]:
                    ttc.append(o["confirmed_at"][oid])
                if not is_real:
                    looks_per_decoy.append(o["looks"][oid])
            for is_real, v, lam in o["per_look"]:
                cls = "real" if is_real else "decoy"
                looks_cross[cls][0] += 1
                looks_cross[cls][1] += lam >= A
                if is_real:
                    b = min(3, int(v * 4))
                    by_v[b][0] += 1
                    by_v[b][1] += lam >= A
        p_real_best, p_dec_best = single_look_crossing(S, A, 1.0)
        row = {
            "kappa": kappa, "S": S, "A_SPRT": A, "c_LLR": cfg["MULTI_AGENT_VERIFICATION.c_LLR"],
            "analytic_best_view": {"p_cross_real": p_real_best, "p_cross_decoy": p_dec_best},
            "per_look": {cls: {"n": n, "crossings": k, "rate": k / n if n else None, "ci": clopper_pearson(k, n)}
                         for cls, (n, k) in looks_cross.items()},
            "real_per_look_by_view_quartile": {f"v in [{b / 4:.2f},{(b + 1) / 4:.2f})": {
                "n": n, "crossings": k, "ci": clopper_pearson(k, n),
                "analytic_at_upper_v": single_look_crossing(S, A, (b + 1) / 4)[0]} for b, (n, k) in by_v.items()},
            "targets": {"placed": tally["real"][0], "detected": tally["real"][1], "confirmed": tally["real"][2],
                        "p_confirm": tally["real"][2] / tally["real"][0],
                        "p_confirm_ci": clopper_pearson(tally["real"][2], tally["real"][0]),
                        "p_detected_ci": clopper_pearson(tally["real"][1], tally["real"][0]),
                        "time_to_confirmation_median": float(np.median(ttc)) if ttc else None},
            "decoys": {"placed": tally["decoy"][0], "detected": tally["decoy"][1], "false_confirmed": tally["decoy"][2],
                       "p_false_confirm": tally["decoy"][2] / tally["decoy"][0],
                       "p_false_confirm_ci": clopper_pearson(tally["decoy"][2], tally["decoy"][0]),
                       "mean_looks": float(np.mean(looks_per_decoy)),
                       "union_bound_mean": min(1.0, float(np.mean(looks_per_decoy)) * math.exp(-A))},
        }
        out["rows"].append(row)
    return out


def _labelled(result) -> list[calibration.Labelled]:
    mon = result.monitor
    links = {(x["robot"], x["k"], x["payload"]["det_index"]): x["payload"] for x in mon.records("detection_link", True)}
    out = []
    for d in mon.records("detection"):
        link = links[(d["robot"], d["k"], d["payload"]["det_index"])]
        out.append(calibration.Labelled(np.array(d["payload"]["scores"]), tuple(d["payload"]["viewpoint_bin"]),
                                        bool(link["is_real"]), float(link["view_quality"])))
    return out


def _score(binned: calibration.BinnedStageModel, c: float, data, prior_logit: float) -> dict[str, float]:
    llr = np.array([binned.llr(d.scores, d.vbin, c) for d in data])
    y = np.array([d.is_real for d in data], dtype=float)
    p = special.expit(prior_logit + llr)
    eps = 1e-300
    logloss = float(-np.mean(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps)))
    rel = calibration.reliability(p, y)
    return {"mean_log_loss": logloss, "reliability_statistic": rel.statistic, "reliability_dof": rel.dof,
            "reliability_pvalue": rel.pvalue}


def qsim4(raw: dict, seeds: Sequence[int], family: str = "pilot", kappa: float = 1.0) -> dict[str, Any]:
    cfg = scaled_config(raw, kappa) if kappa != 1.0 else Config(raw)
    half = len(seeds) // 2
    fit_seeds, eval_seeds = list(seeds[:half]), list(seeds[half:])
    fit = [d for s in fit_seeds for d in _labelled(run_episode(cfg, s, Scenario(family, s)))]
    ev = [d for s in eval_seeds for d in _labelled(run_episode(cfg, s, Scenario(family, s)))]
    n_min = cfg["scenario.calibration.n_min_per_bin"]
    prior = float(np.mean([d.is_real for d in fit]))
    prior_logit = math.log(prior / (1 - prior))
    traj, _ = calibration.fit_binned(fit, n_min)
    traj_llr = np.array([traj.llr(d.scores, d.vbin, 1.0) for d in fit])
    traj_c = min(1.0, fit_c_llr(traj_llr, np.array([d.is_real for d in fit]), prior_logit).c_hat)
    uniform = calibration.BinnedStageModel.from_rows(cfg["MULTI_AGENT_VERIFICATION.p_stage"])
    uniform_c = cfg["MULTI_AGENT_VERIFICATION.c_LLR"]
    return {"experiment": "Q4-E1", "family": family, "kappa": kappa, "fit_seeds": fit_seeds, "eval_seeds": eval_seeds,
            "n_fit": len(fit), "n_eval": len(ev), "prior_fit": prior,
            "uniform_calibration": {"bins": len(uniform.bins), "c_LLR": uniform_c,
                                    **_score(uniform, uniform_c, ev, prior_logit)},
            "trajectory_calibration": {"bins": len(traj.bins), "c_LLR": traj_c,
                                       **_score(traj, traj_c, ev, prior_logit)},
            "eval_bins_without_uniform_calibration": int(sum(1 for d in ev if tuple(d.vbin) not in uniform.bins)),
            "eval_bins_without_trajectory_calibration": int(sum(1 for d in ev if tuple(d.vbin) not in traj.bins))}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("experiment", choices=("qsim3", "qsim4"))
    ap.add_argument("--config", required=True)
    ap.add_argument("--seeds", type=int, required=True, help="number of seeds (1..n)")
    ap.add_argument("--kappas", type=float, nargs="*", default=[1.0])
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    raw = tomllib.loads(Path(a.config).read_text())
    seeds = list(range(1, a.seeds + 1))
    res = qsim3(raw, a.kappas, seeds) if a.experiment == "qsim3" else qsim4(raw, seeds, kappa=a.kappas[0])
    text = json.dumps(res, indent=1, sort_keys=True)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
