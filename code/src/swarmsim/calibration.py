"""Calibration of p_stage and c_LLR (MULTI_AGENT_VERIFICATION §3; DECISION_LOG 25, P4 and P5).

MAV §3: "The class-conditional densities p_stage are calibrated in simulation: histograms or a fitted parametric
model of each score for true vs. false targets, binned by range and viewing angle ... a single calibration scale
factor c_LLR ∈ (0,1] is fitted on held-out data so that predicted probabilities match observed frequencies".

Procedure CAL-PSTAGE-1 (calibration partition): labelled detections are emulated at viewpoints drawn uniformly over
the camera's visible region (range in [0, r_cam), bearing in [−φ_cam/2, φ_cam/2]), with the same measurement noise
and viewpoint bins as the simulator. For every viewpoint bin with at least n_min detections of each class, the
parametric model is one Gaussian per stage and class with a pooled within-class σ. MAV-2a then has the closed form
per bin. A bin without enough data contributes LLR = 0, which can never move the SPRT statistic.

Procedure CAL-CLLR-1 (pilot partition, disjoint from the calibration data): c_LLR is the maximum-likelihood slope of
P(real | e) = σ(λ₀ + c·LLR_e) (perception.fit_c_llr), clipped to (0, 1]. Maximising this likelihood minimises the
log-loss, a strictly proper scoring rule, so the fitted probabilities are the ones that best match the observed
frequencies. The reliability diagram (``reliability``) is the check of that match, run on fresh data.

The held-out partition of TESTING_STRATEGY §3.2 is not used here; it is reserved for the MAV-8 test (P8).
"""
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
from scipy import stats

from .perception import STAGES, GaussianStageModel, fit_c_llr, measure, view_quality, viewpoint_bin
from .streams import StreamFactory

REQUIRED_ENTRIES = {
    "MULTI_AGENT_VERIFICATION.p_stage": "table",
    "MULTI_AGENT_VERIFICATION.c_LLR": "(0,1]",
    "scenario.calibration.prior_real": "(0,1)",
    "scenario.calibration.n_samples": "int>=100",
    "scenario.calibration.n_min_per_bin": "int>=2",
    "scenario.calibration.pstage_seed": "int>=0",
    "scenario.calibration.cllr_seed": "int>=0",
}
ROW = 4 + 3 * len(STAGES)  # range bin, bearing bin, n_real, n_decoy, μ_real × 4, μ_decoy × 4, σ × 4


@dataclass(frozen=True)
class Labelled:
    scores: np.ndarray
    vbin: tuple[int, int]
    is_real: bool
    v: float  # true view quality, kept for diagnostics only


def emulate(model: GaussianStageModel, p: Mapping, n: int, prior_real: float, seed: int) -> list[Labelled]:
    """n labelled detections at uniform viewpoints over the visible region. The 'calibration' stream is never used by
    a run, so calibration randomness cannot coincide with an evaluation run of the same master seed (E14)."""
    rng = StreamFactory(seed).generator("calibration")
    out = []
    for _ in range(n):
        r = float(rng.uniform(0.0, p["cam_range"]))
        b = float(rng.uniform(-p["cam_fov"] / 2, p["cam_fov"] / 2))
        real = bool(rng.random() < prior_real)
        v = view_quality(r, b, p)
        scores = model.sample(real, rng, v)
        r_m, b_m = measure(r, b, p, rng.standard_normal(2))
        out.append(Labelled(scores, viewpoint_bin(r_m, b_m, p), real, v))
    return out


@dataclass(frozen=True)
class BinnedStageModel:
    """Calibrated p_stage: per viewpoint bin, Gaussian stage densities with a pooled σ (CAL-PSTAGE-1)."""
    bins: Mapping[tuple[int, int], tuple[np.ndarray, np.ndarray, np.ndarray]]

    def llr(self, scores: Sequence[float], vbin: tuple[int, int], c_llr: float) -> float:
        if not 0.0 < c_llr <= 1.0:
            raise ValueError(f"c_LLR must lie in (0, 1], got {c_llr}")
        s = np.asarray(scores, dtype=float)
        if s.shape != (len(STAGES),) or not np.all(np.isfinite(s)):
            raise ValueError(f"expected {len(STAGES)} finite stage scores, got {scores!r}")
        if tuple(vbin) not in self.bins:
            return 0.0  # uncalibrated viewpoint: no evidence
        mu1, mu0, sig = self.bins[tuple(vbin)]
        return c_llr * float(np.sum((mu1 - mu0) / sig**2 * (s - (mu1 + mu0) / 2)))

    def to_rows(self, counts: Mapping[tuple[int, int], tuple[int, int]]) -> list[list[float]]:
        rows = []
        for key in sorted(self.bins):
            mu1, mu0, sig = self.bins[key]
            rows.append([key[0], key[1], *counts[key], *map(float, mu1), *map(float, mu0), *map(float, sig)])
        return rows

    @classmethod
    def from_rows(cls, rows: Sequence[Sequence[float]]) -> "BinnedStageModel":
        bins, k = {}, len(STAGES)
        for row in rows:
            if len(row) != ROW:
                raise ValueError(f"p_stage row has {len(row)} fields, expected {ROW}")
            key = (int(row[0]), int(row[1]))
            if key in bins:
                raise ValueError(f"p_stage bin {key} appears twice")
            mu1, mu0, sig = (np.array(row[4 + i * k:4 + (i + 1) * k], dtype=float) for i in range(3))
            if not np.all(sig > 0):
                raise ValueError(f"p_stage bin {key} has a non-positive σ")
            bins[key] = (mu1, mu0, sig)
        return cls(bins)


def fit_binned(data: Sequence[Labelled], n_min: int) -> tuple[BinnedStageModel, dict[tuple[int, int], tuple[int, int]]]:
    groups: dict[tuple[int, int], list[Labelled]] = {}
    for d in data:
        groups.setdefault(d.vbin, []).append(d)
    bins, counts = {}, {}
    for key in sorted(groups):
        real = np.array([d.scores for d in groups[key] if d.is_real])
        dec = np.array([d.scores for d in groups[key] if not d.is_real])
        if len(real) < n_min or len(dec) < n_min:
            continue
        mu1, mu0 = real.mean(axis=0), dec.mean(axis=0)
        ss = ((real - mu1) ** 2).sum(axis=0) + ((dec - mu0) ** 2).sum(axis=0)
        sig = np.sqrt(ss / (len(real) + len(dec) - 2))  # pooled within-class standard deviation
        if not np.all(sig > 0):
            continue
        bins[key], counts[key] = (mu1, mu0, sig), (len(real), len(dec))
    return BinnedStageModel(bins), counts


@dataclass(frozen=True)
class Reliability:
    edges: np.ndarray
    mean_pred: np.ndarray
    freq: np.ndarray
    count: np.ndarray
    statistic: float
    dof: int
    pvalue: float


def reliability(p_pred: np.ndarray, y: np.ndarray, n_bins: int = 10) -> Reliability:
    """Reliability diagram over equal-width probability bins, with the Hosmer–Lemeshow-type statistic
    Σ (O − E)² / (E (1 − E/n)) over non-empty bins. On data not used for fitting it is referred to χ² with one degree
    of freedom per non-empty bin."""
    p, y = np.asarray(p_pred, dtype=float), np.asarray(y, dtype=float)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    idx = np.clip(np.digitize(p, edges[1:-1]), 0, n_bins - 1)
    mp, fr, ct, stat, dof = [], [], [], 0.0, 0
    for k in range(n_bins):
        sel = idx == k
        n = int(sel.sum())
        ct.append(n)
        if n == 0:
            mp.append(math.nan), fr.append(math.nan)
            continue
        e, o = float(p[sel].sum()), float(y[sel].sum())
        mp.append(e / n), fr.append(o / n)
        var = e * (1 - e / n)
        if var > 0:
            stat += (o - e) ** 2 / var
            dof += 1
    return Reliability(edges, np.array(mp), np.array(fr), np.array(ct), stat, dof,
                       float(stats.chi2.sf(stat, dof)) if dof else 1.0)


def calibrate(model: GaussianStageModel, p_perc: Mapping, p_cal: Mapping) -> tuple[list[list[float]], float, float]:
    """Run CAL-PSTAGE-1 and CAL-CLLR-1. Returns (p_stage rows, c_LLR clipped to (0, 1], unclipped estimate)."""
    cal = emulate(model, p_perc, p_cal["n_samples"], p_cal["prior_real"], p_cal["pstage_seed"])
    binned, counts = fit_binned(cal, p_cal["n_min_per_bin"])
    pilot = emulate(model, p_perc, p_cal["n_samples"], p_cal["prior_real"], p_cal["cllr_seed"])
    llr = np.array([binned.llr(d.scores, d.vbin, 1.0) for d in pilot])
    y = np.array([d.is_real for d in pilot])
    prior_logit = math.log(p_cal["prior_real"] / (1 - p_cal["prior_real"]))
    c_hat = fit_c_llr(llr, y, prior_logit=prior_logit).c_hat
    return binned.to_rows(counts), min(1.0, c_hat), c_hat


def _main(argv: Sequence[str]) -> int:
    """``python -m swarmsim.calibration <config.toml>``: print the calibrated p_stage and c_LLR entries."""
    from .config import Config

    if len(argv) != 1:
        print("usage: python -m swarmsim.calibration <config.toml>")
        return 2
    cfg = Config.load(argv[0])
    p_perc = cfg.group("scenario.perception")
    rows, c, c_hat = calibrate(GaussianStageModel.from_params(p_perc), p_perc, cfg.group("scenario.calibration"))
    print(f"# CAL-PSTAGE-1: {len(rows)} calibrated viewpoint bins; CAL-CLLR-1: unclipped c_LLR = {c_hat!r}")
    print("[MULTI_AGENT_VERIFICATION.p_stage]\nvalue = [")
    for r in rows:
        print("  [" + ", ".join(repr(int(v)) if i < 4 else repr(float(v)) for i, v in enumerate(r)) + "],")
    print("]\nsource = \"P\"\nprocedure = \"CAL-PSTAGE-1@calibration\"\n")
    print(f"[MULTI_AGENT_VERIFICATION.c_LLR]\nvalue = {c!r}\nsource = \"P\"\nprocedure = \"CAL-CLLR-1@pilot\"")
    return 0


if __name__ == "__main__":
    import sys

    raise SystemExit(_main(sys.argv[1:]))
