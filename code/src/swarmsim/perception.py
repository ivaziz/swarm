"""Perception emulator (M01 minimal) and the stage log-likelihood ratio MAV-2a (MULTI_AGENT_VERIFICATION §3).

Emulator (DECISION_LOG 25, P3, provisional): an object (real target or decoy) is visible to a robot if it lies within
r_cam, inside the camera field of view φ_cam and in line of sight. A visible object is detected with probability
p_det. A detection carries four stage scores (detector, plate similarity, appearance, track consistency). Each is
Gaussian with a per-stage σ that is the same for both classes. Decoys have mean μ_decoy. Real targets have mean
μ_decoy + v·(μ_real − μ_decoy), where the view quality

    v(r, b) = max(0, 1 − r / r_cam) · (1 − β_off · |b| / (φ_cam / 2))  ∈ [0, 1]

falls with range r and with the off-axis bearing b. So stage evidence weakens with distance and towards the image
edge, and the class-conditional densities differ between viewpoint bins: this is why MAV §3 calibrates p_stage
"binned by range and viewing angle" (calibration.py). The viewing angle used is the bearing in the camera frame,
which the robot observes; objects carry no orientation in P1.

MAV-2a:  LLR_e = Σ_stage ln[ p_stage(s | real) / p_stage(s | not real) ], then LLR_e ← c_LLR · LLR_e.
For equal-variance Gaussians the stage term has the closed form ((μ₁ − μ₀)/σ²)·(s − (μ₁ + μ₀)/2).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy import special, stats

from .maps import PlacedObject, UrbanMap
from .robot import RobotState, wrap
from .sensors import line_of_sight

STAGES = ("det", "plate", "app", "trk")

REQUIRED_ENTRIES = {
    "scenario.perception.cam_range": ">0",
    "scenario.perception.cam_fov": "(0,6.283185307179586]",
    "scenario.perception.p_detect": "[0,1]",
    "scenario.perception.pos_sigma": ">=0",
    "scenario.perception.bearing_sigma": ">=0",
    "scenario.perception.offaxis_degradation": "[0,1]",
    "scenario.perception.range_bin": ">0",
    "scenario.perception.bearing_bins": "int>=1",
    **{f"scenario.perception.mu_real_{s}": "(-inf,inf)" for s in STAGES},
    **{f"scenario.perception.mu_decoy_{s}": "(-inf,inf)" for s in STAGES},
    **{f"scenario.perception.sigma_{s}": ">0" for s in STAGES},
}


def view_quality(r: float, b: float, p: dict) -> float:
    """v(r, b) of the emulator (see module docstring), from the true range and camera-frame bearing."""
    radial = max(0.0, 1.0 - r / p["cam_range"])
    off_axis = min(1.0, abs(b) / (p["cam_fov"] / 2))
    return radial * (1.0 - p["offaxis_degradation"] * off_axis)


def measure(r: float, b: float, p: dict, noise: np.ndarray) -> tuple[float, float]:
    """Measured range and bearing from the true ones and two standard normals."""
    return max(0.0, r + p["pos_sigma"] * float(noise[0])), wrap(b + p["bearing_sigma"] * float(noise[1]))


def viewpoint_bin(r_meas: float, b_meas: float, p: dict) -> tuple[int, int]:
    """(range bin, bearing bin) of a measured relative pose (MAV-2b viewpoint bins)."""
    k = p["bearing_bins"]
    return int(r_meas // p["range_bin"]), int((b_meas + math.pi) / (2 * math.pi) * k) % k


@dataclass(frozen=True)
class GaussianStageModel:
    """Class-conditional stage densities N(μ_class, σ²) with equal variance across classes."""
    mu_real: np.ndarray
    mu_decoy: np.ndarray
    sigma: np.ndarray

    @classmethod
    def from_params(cls, p: dict) -> "GaussianStageModel":
        return cls(np.array([p[f"mu_real_{s}"] for s in STAGES], dtype=float),
                   np.array([p[f"mu_decoy_{s}"] for s in STAGES], dtype=float),
                   np.array([p[f"sigma_{s}"] for s in STAGES], dtype=float))

    def mean(self, is_real: bool, v: float = 1.0) -> np.ndarray:
        return self.mu_decoy + v * (self.mu_real - self.mu_decoy) if is_real else self.mu_decoy

    def sample(self, is_real: bool, rng: np.random.Generator, v: float = 1.0) -> np.ndarray:
        return self.mean(is_real, v) + self.sigma * rng.standard_normal(len(STAGES))

    def llr(self, scores: np.ndarray, c_llr: float = 1.0, v: float = 1.0) -> float:
        """MAV-2a in closed form at view quality v (the generating densities), scaled by c_LLR ∈ (0, 1].

        This is the oracle LLR, used by tests and by the calibration diagnostics only. Robot-side code uses the
        calibrated, binned p_stage of calibration.BinnedStageModel (DECISION_LOG 25, P5).
        """
        if not 0.0 < c_llr <= 1.0:
            raise ValueError(f"c_LLR must lie in (0, 1], got {c_llr}")
        s = np.asarray(scores, dtype=float)
        if s.shape != (len(STAGES),) or not np.all(np.isfinite(s)):
            raise ValueError(f"expected {len(STAGES)} finite stage scores, got {scores!r}")
        mu1, mu0 = self.mean(True, v), self.mu_decoy
        return c_llr * float(np.sum((mu1 - mu0) / self.sigma**2 * (s - (mu1 + mu0) / 2)))

    def llr_from_densities(self, scores: np.ndarray, v: float = 1.0) -> float:
        """MAV-2a evaluated from the log densities directly (independent check of the closed form)."""
        s = np.asarray(scores, dtype=float)
        return float(np.sum(stats.norm.logpdf(s, self.mean(True, v), self.sigma)
                            - stats.norm.logpdf(s, self.mu_decoy, self.sigma)))


@dataclass(frozen=True)
class Detection:
    robot_id: int
    t_obs: float
    scores: tuple[float, ...]
    rel_range: float      # measured range to the object (m)
    rel_bearing: float    # measured bearing relative to the robot heading (rad)
    viewpoint_bin: tuple[int, int]


def detect(s: RobotState, objects: tuple[PlacedObject, ...], m: UrbanMap, model: GaussianStageModel, p: dict,
           t: float, rng: np.random.Generator) -> tuple[list[Detection], list[int]]:
    """Detections of one robot at time t, and the ground-truth object id of each (the latter for M25 only)."""
    if not (s.alive and s.camera_ok):
        return [], []
    dets, links = [], []
    for o in objects:  # objects are in object-id order
        dx, dy = o.x - s.x, o.y - s.y
        rng_true = math.hypot(dx, dy)
        bearing = wrap(math.atan2(dy, dx) - s.theta)
        if rng_true > p["cam_range"] or abs(bearing) > p["cam_fov"] / 2:
            continue
        if not line_of_sight(m, s.x, s.y, o.x, o.y):
            continue
        v = view_quality(rng_true, bearing, p)
        u, scores, noise = rng.random(), model.sample(o.is_real, rng, v), rng.standard_normal(2)
        if u >= p["p_detect"]:
            continue
        r_meas, b_meas = measure(rng_true, bearing, p, noise)
        dets.append(Detection(s.robot_id, t, tuple(float(x) for x in scores), r_meas, b_meas,
                              viewpoint_bin(r_meas, b_meas, p)))
        links.append(o.object_id)
    return dets, links


@dataclass(frozen=True)
class Calibration:
    c_hat: float
    ci: tuple[float, float]
    level: float
    n: int


def fit_c_llr(llr: np.ndarray, is_real: np.ndarray, prior_logit: float = 0.0, level: float = 0.05,
              tol: float = 1e-12, max_iter: int = 100) -> Calibration:
    """Fit c_LLR (MULTI_AGENT_VERIFICATION §3) by maximum likelihood of P(real | e) = σ(λ₀ + c·LLR_e).

    One-parameter logistic model with the prior logit λ₀ as offset; Newton's method; Wald interval at ``level``.
    On correctly specified data the true value is c = 1. The returned estimate is not clipped to (0, 1]; the
    caller applies the domain of c_LLR. Raises ValueError if the data are separable (no finite maximum).
    """
    L, y = np.asarray(llr, dtype=float), np.asarray(is_real, dtype=float)
    if L.shape != y.shape or L.ndim != 1 or L.size < 2 or not np.all(np.isin(y, (0.0, 1.0))):
        raise ValueError("need matching 1-D arrays of LLRs and 0/1 labels")
    if not np.any(L * (2 * y - 1) < 0):
        raise ValueError("data are separable by the LLR sign: the maximum-likelihood c_LLR is infinite")
    c = 1.0
    for _ in range(max_iter):
        p = special.expit(prior_logit + c * L)
        score, info = float(np.sum((y - p) * L)), float(np.sum(p * (1 - p) * L * L))
        if info <= 0:
            raise ValueError("zero Fisher information: all LLRs are 0")
        step = score / info
        c += step
        if abs(step) <= tol * max(1.0, abs(c)):
            break
    else:
        raise ValueError("Newton iteration for c_LLR did not converge")
    p = special.expit(prior_logit + c * L)
    se = 1.0 / math.sqrt(float(np.sum(p * (1 - p) * L * L)))
    z = float(stats.norm.ppf(1 - level / 2))
    return Calibration(c, (c - z * se, c + z * se), level, int(L.size))
