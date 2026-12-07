"""Procedural urban map generator (EXPERIMENTAL_DESIGN §3; PHASE_READINESS task 1.5).

Block grid with random street widths, parking lots, alleys and occluders. Train, validation, test and pilot map
sets come from disjoint seed ranges. A map is a function of (family, index) only, never of the run seed, so the
same scenario id always gives the same map. Target and decoy placement uses the run's ``target_placement`` stream.

Coordinates: cell (r, c) covers x ∈ [c·s, (c+1)·s), y ∈ [r·s, (r+1)·s) with s = cell_size in metres.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from types import MappingProxyType

import numpy as np

from .streams import seed_sequence

# Versioned, disjoint seed ranges [start, stop) per family (EXPERIMENTAL_DESIGN §3).
MAP_FAMILY_SEED_RANGES = MappingProxyType({
    "train": (0, 1_000_000),
    "validation": (1_000_000, 2_000_000),
    "test": (2_000_000, 3_000_000),
    "pilot": (3_000_000, 4_000_000),
})

BUILDING, STREET, PARKING, ALLEY = 0, 1, 2, 3
REGION_NAMES = ("building", "street", "parking", "alley")

REQUIRED_ENTRIES = {
    "scenario.map.width_cells": "int>=8",
    "scenario.map.height_cells": "int>=8",
    "scenario.map.cell_size": ">0",
    "scenario.map.street_width_min": "int>=1",
    "scenario.map.street_width_max": "int>=1",
    "scenario.map.block_size_min": "int>=3",
    "scenario.map.block_size_max": "int>=3",
    "scenario.map.p_parking": "[0,1]",
    "scenario.map.p_alley": "[0,1]",
    "scenario.map.alley_width": "int>=1",
    "scenario.map.occluder_density": "[0,1)",
    "scenario.targets.n_targets": "int>=0",
    "scenario.targets.n_decoys": "int>=0",
    "scenario.targets.weight_street": ">=0",
    "scenario.targets.weight_parking": ">=0",
    "scenario.targets.weight_alley": ">=0",
    "scenario.targets.n_attribute_values": "int>=1",
}


class MapError(ValueError):
    pass


def map_seed(family: str, index: int) -> int:
    if family not in MAP_FAMILY_SEED_RANGES:
        raise MapError(f"unknown map family {family!r}; expected one of {tuple(MAP_FAMILY_SEED_RANGES)}")
    start, stop = MAP_FAMILY_SEED_RANGES[family]
    if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < stop - start:
        raise MapError(f"map index {index!r} outside family {family!r} (size {stop - start})")
    return start + index


@dataclass(frozen=True)
class UrbanMap:
    family: str
    index: int
    cell_size: float
    occupied: np.ndarray      # bool (H, W)
    region: np.ndarray        # int8 (H, W), one of BUILDING/STREET/PARKING/ALLEY
    reachable: np.ndarray     # bool (H, W): free and 4-connected to the depot
    depot: tuple[tuple[int, int], ...]  # start cells, one per robot slot, in robot-id order

    @property
    def shape(self) -> tuple[int, int]:
        return self.occupied.shape

    def to_cell(self, x: float, y: float) -> tuple[int, int]:
        return int(np.floor(y / self.cell_size)), int(np.floor(x / self.cell_size))

    def cell_center(self, r: int, c: int) -> tuple[float, float]:
        return (c + 0.5) * self.cell_size, (r + 0.5) * self.cell_size

    def in_bounds(self, r: int, c: int) -> bool:
        h, w = self.shape
        return 0 <= r < h and 0 <= c < w

    def is_free(self, x: float, y: float) -> bool:
        r, c = self.to_cell(x, y)
        return self.in_bounds(r, c) and not self.occupied[r, c]

    def corner_blocked(self, a: tuple[int, int], b: tuple[int, int]) -> bool:
        """True iff cells a and b touch only at a corner and both cells they share as edge-neighbours are occupied
        (out of the grid counts as occupied). Passing between them would cross a gap the 4-connected reachable set
        treats as closed (P1_ENGINEERING_DECISIONS P8, IF-4)."""
        if abs(a[0] - b[0]) != 1 or abs(a[1] - b[1]) != 1:
            return False
        return all(not self.in_bounds(r, c) or self.occupied[r, c] for r, c in ((a[0], b[1]), (b[0], a[1])))


def _bands(rng: np.random.Generator, length: int, p: dict) -> np.ndarray:
    """Street mask along one axis: street, block, street, ..., street, with every street width in
    [street_width_min, street_width_max] and every block size in [block_size_min, block_size_max] (E4).

    ok[r] says whether a remainder of r cells can be completed as street (block street)*. Each width and block size
    is drawn uniformly among the values that keep the remainder completable, so the bounds hold exactly.
    """
    ws = range(p["street_width_min"], p["street_width_max"] + 1)
    bs = range(p["block_size_min"], p["block_size_max"] + 1)
    ok = [False] * (length + 1)
    for r in range(1, length + 1):
        ok[r] = any(w == r or (r - w - b >= 1 and ok[r - w - b]) for w in ws for b in bs if w <= r)
    if not ok[length]:
        raise MapError(f"no street/block sequence fits {length} cells with the configured widths")
    mask = np.zeros(length, dtype=bool)
    cursor = 0
    while True:
        rem = length - cursor
        w_ok = [w for w in ws if w == rem or any(rem - w - b >= 1 and ok[rem - w - b] for b in bs)]
        w = w_ok[int(rng.integers(len(w_ok)))]
        mask[cursor:cursor + w] = True
        cursor += w
        if cursor == length:
            return mask
        rem = length - cursor
        b_ok = [b for b in bs if rem - b >= 1 and ok[rem - b]]
        cursor += b_ok[int(rng.integers(len(b_ok)))]


def _flood(free: np.ndarray, start: tuple[int, int]) -> np.ndarray:
    seen = np.zeros_like(free)
    if not free[start]:
        return seen
    h, w = free.shape
    seen[start] = True
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and free[nr, nc] and not seen[nr, nc]:
                seen[nr, nc] = True
                queue.append((nr, nc))
    return seen


def generate_map(family: str, index: int, params: dict, n_robots: int) -> UrbanMap:
    """Generate the map of scenario (family, index). ``params`` is the ``scenario.map`` configuration group."""
    p = dict(params)
    if p["street_width_min"] > p["street_width_max"] or p["block_size_min"] > p["block_size_max"]:
        raise MapError("street_width_min/block_size_min must not exceed the corresponding max")
    rng = np.random.Generator(np.random.PCG64(seed_sequence(map_seed(family, index), "map_generation")))
    h, w = p["height_cells"], p["width_cells"]
    rows, cols = _bands(rng, h, p), _bands(rng, w, p)
    region = np.full((h, w), BUILDING, dtype=np.int8)
    region[rows, :] = STREET
    region[:, cols] = STREET
    occupied = region == BUILDING

    def spans(mask: np.ndarray) -> list[tuple[int, int]]:
        out, start = [], None
        for i, street in enumerate(mask):
            if not street and start is None:
                start = i
            elif street and start is not None:
                out.append((start, i))
                start = None
        return out

    for r0, r1 in spans(rows):
        for c0, c1 in spans(cols):
            if rng.random() < p["p_parking"]:
                region[r0:r1, c0:c1] = PARKING
                occupied[r0:r1, c0:c1] = False
                inner = rng.random((r1 - r0, c1 - c0)) < p["occluder_density"]
                inner[[0, -1], :] = False  # keep a free margin so the lot stays connected to its streets
                inner[:, [0, -1]] = False
                occupied[r0:r1, c0:c1] |= inner
            elif rng.random() < p["p_alley"]:
                aw = min(p["alley_width"], (r1 - r0) - 2, (c1 - c0) - 2)
                if aw >= 1:
                    if rng.random() < 0.5:  # shortcut: fair coin for the alley orientation (no spec value needed)
                        m = (r0 + r1 - aw) // 2
                        region[m:m + aw, c0:c1], occupied[m:m + aw, c0:c1] = ALLEY, False
                    else:
                        m = (c0 + c1 - aw) // 2
                        region[r0:r1, m:m + aw], occupied[r0:r1, m:m + aw] = ALLEY, False

    street_cells = [(r, c) for r in range(h) for c in range(w) if region[r, c] == STREET and not occupied[r, c]]
    if not street_cells:
        raise MapError("generated map has no street cell")
    first = street_cells[0]
    reachable = _flood(~occupied, first)
    # depot: the first n_robots reachable street cells of the top street row, spaced two cells apart
    row_cells = [rc for rc in street_cells if rc[0] == first[0] and reachable[rc]]
    depot = tuple(row_cells[2 * i] for i in range(n_robots) if 2 * i < len(row_cells))
    if len(depot) < n_robots:
        raise MapError(f"map too small to place {n_robots} robots at the depot")
    for a in (occupied, region, reachable):
        a.setflags(write=False)
    return UrbanMap(family, index, float(p["cell_size"]), occupied, region, reachable, depot)


@dataclass(frozen=True)
class PlacedObject:
    object_id: int
    is_real: bool          # True: real target vehicle; False: decoy
    cell: tuple[int, int]
    x: float
    y: float
    region: str
    attributes: tuple[int, int]  # (colour, plate prefix); decoys copy them from a real target to stress verification


def place_objects(m: UrbanMap, params: dict, rng: np.random.Generator) -> tuple[PlacedObject, ...]:
    """Place real targets and decoys on reachable cells by region-class weights (EXPERIMENTAL_DESIGN §3).

    Vehicles are physical obstacles (DECISION_LOG 25, P8): a cell is eligible only if occupying it leaves every
    other reachable cell reachable, so no street, alley or parking cell is ever cut off. Objects are drawn one at a
    time, without replacement, with probability proportional to the region weight among the eligible cells.
    """
    n_real, n_dec = params["n_targets"], params["n_decoys"]
    weight = {STREET: params["weight_street"], PARKING: params["weight_parking"], ALLEY: params["weight_alley"]}
    depot = set(m.depot)
    cells = [tuple(int(v) for v in rc) for rc in np.argwhere(m.reachable)]  # row-major: deterministic
    cand = [c for c in cells if c not in depot and weight.get(int(m.region[c]), 0.0) > 0]
    occupied = m.occupied.copy()
    n_reach = len(cells)
    chosen: list[tuple[int, int]] = []
    while len(chosen) < n_real + n_dec:
        if not cand:
            raise MapError(f"cannot place {n_real + n_dec} objects without disconnecting the map "
                           f"(placed {len(chosen)})")
        wts = np.array([weight[int(m.region[c])] for c in cand])
        c = cand.pop(int(rng.choice(len(cand), p=wts / wts.sum())))
        occupied[c] = True
        if int(np.count_nonzero(_flood(~occupied, m.depot[0]))) == n_reach - len(chosen) - 1:
            chosen.append(c)
        else:
            occupied[c] = False  # would cut off part of the map: not eligible
    k = params["n_attribute_values"]
    real_attrs = [(int(rng.integers(k)), int(rng.integers(k))) for _ in range(n_real)]
    out = []
    for oid, (r, c) in enumerate(chosen):
        is_real = oid < n_real
        if is_real:
            attrs = real_attrs[oid]
        elif n_real:
            attrs = real_attrs[int(rng.integers(n_real))]
        else:
            attrs = (int(rng.integers(k)), int(rng.integers(k)))
        x, y = m.cell_center(r, c)
        out.append(PlacedObject(oid, is_real, (r, c), x, y, REGION_NAMES[m.region[r, c]], attrs))
    return tuple(out)


def with_objects(m: UrbanMap, objects: tuple[PlacedObject, ...]) -> UrbanMap:
    """The physical map: object cells are occupied (obstacles for motion and range sensing, occluders for the
    camera and the channel) and the reachable set is recomputed (DECISION_LOG 25, P8)."""
    occupied = m.occupied.copy()
    for o in objects:
        occupied[o.cell] = True
    reachable = _flood(~occupied, m.depot[0])
    for a in (occupied, reachable):
        a.setflags(write=False)
    return UrbanMap(m.family, m.index, m.cell_size, occupied, m.region, reachable, m.depot)
