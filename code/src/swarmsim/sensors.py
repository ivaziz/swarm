"""Range sensor and line-of-sight queries on the occupancy grid (PHASE_READINESS task 1.6).

Rays are marched in steps of RAY_STEP_CELLS cells; cells outside the map count as occupied. A beam that hits an
obstacle within r_max returns the hit range plus N(0, σ_r²) noise clipped to [0, r_max]; a beam without a hit
returns r_max with ``hit = False`` and no noise. One normal is drawn per beam, so the draw count depends on the
beam count only.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .maps import UrbanMap

RAY_STEP_CELLS = 0.25  # ray-marching resolution in cells: geometric discretisation, not a physical parameter
BISECTION_STEPS = 20   # hit refinement: error ≤ RAY_STEP_CELLS·cell / 2^20 (about 2.4e-7 m for 1 m cells)
# shortcut: a ray that clips a cell corner along a chord shorter than one marching step can miss that cell;
# upgrade to exact grid traversal (DDA) if corner hits matter for a later phase.

REQUIRED_ENTRIES = {
    "scenario.range_sensor.n_beams": "int>=1",
    "scenario.range_sensor.fov": "(0,6.283185307179586]",
    "scenario.range_sensor.r_max": ">0",
    "scenario.range_sensor.sigma_r": ">=0",
}


@dataclass(frozen=True)
class RangeScan:
    angles: np.ndarray   # beam angles relative to the robot heading (rad)
    ranges: np.ndarray   # measured ranges (m)
    hits: np.ndarray     # bool: True if the beam hit an obstacle within r_max
    true_ranges: np.ndarray  # noise-free ranges; kept for the M25 tap and tests, never given to robot modules


def beam_angles(n: int, fov: float) -> np.ndarray:
    full = math.isclose(fov, 2 * math.pi)
    return np.linspace(-fov / 2, fov / 2, n, endpoint=not full) if n > 1 else np.zeros(1)


def _occupied(m: UrbanMap, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    r = np.floor(ys / m.cell_size).astype(np.int64)
    c = np.floor(xs / m.cell_size).astype(np.int64)
    h, w = m.shape
    inside = (r >= 0) & (r < h) & (c >= 0) & (c < w)
    out = np.ones(xs.shape, dtype=bool)
    out[inside] = m.occupied[r[inside], c[inside]]
    return out


def cast(m: UrbanMap, x: float, y: float, angles: np.ndarray, r_max: float) -> tuple[np.ndarray, np.ndarray]:
    """Noise-free ranges and hit flags for world-frame beam angles."""
    step = RAY_STEP_CELLS * m.cell_size
    ts = np.arange(1, math.ceil(r_max / step) + 1) * step
    ts = ts[ts <= r_max]
    xs = x + np.cos(angles)[:, None] * ts[None, :]
    ys = y + np.sin(angles)[:, None] * ts[None, :]
    occ = _occupied(m, xs, ys)
    hit = occ.any(axis=1)
    first = np.argmax(occ, axis=1)
    # Refine each hit by bisection between the last free sample and the first occupied one, so the range error is
    # step / 2^BISECTION_STEPS instead of up to one step (audit finding: 0.25 m against σ_r = 0.05 m).
    hi = ts[first].astype(float)
    lo = np.where(first > 0, ts[np.maximum(first - 1, 0)], 0.0)
    c, s = np.cos(angles), np.sin(angles)
    for _ in range(BISECTION_STEPS):
        mid = 0.5 * (lo + hi)
        inside = _occupied(m, x + c * mid, y + s * mid)
        hi, lo = np.where(inside, mid, hi), np.where(inside, lo, mid)
    return np.where(hit, hi, r_max), hit


def scan(m: UrbanMap, x: float, y: float, theta: float, p: dict, rng: np.random.Generator) -> RangeScan:
    rel = beam_angles(p["n_beams"], p["fov"])
    true, hit = cast(m, x, y, theta + rel, p["r_max"])
    noise = rng.standard_normal(rel.shape[0]) * p["sigma_r"]
    measured = np.where(hit, np.clip(true + noise, 0.0, p["r_max"]), p["r_max"])
    return RangeScan(rel, measured, hit, true)


def occluding_cells(m: UrbanMap, x0: float, y0: float, x1: float, y1: float) -> int:
    """Number of distinct occupied cells strictly between the two points' cells."""
    d = math.hypot(x1 - x0, y1 - y0)
    n = max(1, math.ceil(d / (RAY_STEP_CELLS * m.cell_size)))
    ts = np.arange(1, n) / n
    xs, ys = x0 + ts * (x1 - x0), y0 + ts * (y1 - y0)
    if xs.size == 0:
        return 0
    end_cells = {m.to_cell(x0, y0), m.to_cell(x1, y1)}
    occ = _occupied(m, xs, ys)
    cells = {m.to_cell(float(xs[i]), float(ys[i])) for i in np.flatnonzero(occ)}
    return len(cells - end_cells)


def line_of_sight(m: UrbanMap, x0: float, y0: float, x1: float, y1: float) -> bool:
    """True if no occupied cell lies strictly between the two points' cells."""
    return occluding_cells(m, x0, y0, x1, y1) == 0
