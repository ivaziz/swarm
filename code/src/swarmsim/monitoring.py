"""M25 monitoring skeleton (ERROR_CONFIG_LOGGING §4.1, §4.4; MODULE_SPECIFICATIONS M25; task 1.11).

Every record carries run id, configuration hash, robot id, simulation time t, step k, module id, record type and a
payload whose field names are fixed by RECORD_SCHEMAS. Ground-truth records go to a separate stream that only M25
reads. M25 draws no randomness, never reads the wall clock and never blocks: records are appended to in-memory
lists and written out after the run. The log digest is SHA-256 over the canonical JSON lines of the header, the
main stream and the ground-truth stream, in that order (acceptance check of §4.4 item 6).
"""
from __future__ import annotations

import hashlib
import json
import math
import platform
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np

from . import __version__

# Every logged field name and its meaning. One name per symbol (A19 #17: Λ_i vs Λ_{i,g}, D_eff, n_dec distinct).
FIELD_REGISTRY: dict[str, str] = {
    "x": "x coordinate (m)", "y": "y coordinate (m)", "theta": "heading (rad)",
    "dist": "distance increment of the step (m)", "energy": "energy increment ΔE of the step",
    "battery": "battery level", "alive": "robot alive flag", "mobile": "robot mobile flag",
    "collided": "motion stopped by an obstacle", "goal": "current goal cell [row, col] or null",
    "idle": "no goal available", "bytes_sent": "payload bytes sent in the step",
    "msg_type": "message type", "sender": "sender id", "receiver": "receiver id", "seq": "sender sequence number",
    "size": "payload size (bytes)", "t_send": "send time", "channel_ok": "accepted by the channel (q·ℓ draw)",
    "outcome": "delivery outcome at arrival: delivered or receiver_dead",
    "bytes_by_type": "payload bytes sent in the step per channel/message type",
    "msgs_dropped_receiver_dead": "accepted transmissions dropped because the receiver was dead at arrival",
    "reason": "transmission outcome", "t_arrival": "arrival time", "q": "delivery probability q_ji",
    "hyp": "robot-local hypothesis id", "det_index": "index of the detection within its robot step", "scores": "stage scores (det, plate, app, trk)",
    "llr": "LLR_e of one observation (MAV-2a)", "Lambda_ig": "Λ_{i,g}: evidence statistic of hypothesis g (MAV-7)",
    "state": "hypothesis state", "viewpoint_bin": "(range bin, bearing bin)",
    "object_id": "ground-truth object id", "view_quality": "true view quality v(r, b) of a detection (P3; M25 only)", "is_real": "real target (true) or decoy (false)",
    "cell": "grid cell [row, col]", "region": "region class", "attributes": "(colour, plate prefix)",
    "kind": "fault kind", "robots": "robot ids", "groups": "partition groups", "t_start": "fault start",
    "t_end": "fault end", "mode": "failure mode", "sensor": "faulty sensor", "extra_loss": "extra loss probability",
    "n_cells": "number of cells", "cells_sha256": "SHA-256 of the sorted cell list",
    "coverage": "fraction of reachable cells known free in the union of robot maps",
    "n_confirmed": "hypotheses Confirmed", "n_confirmed_real": "distinct real objects confirmed",
    "n_confirmed_decoy": "distinct decoys confirmed", "n_real": "real objects placed", "n_decoy": "decoys placed",
    "distance_total": "total distance (m)", "energy_total": "total energy", "msgs_sent": "transmissions attempted",
    "msgs_delivered": "transmissions handed to a live receiver", "edges": "communication graph edges E_t",
    "cells_changed": "map cells changed by a merge",
    # reserved for later phases so their names cannot collide (A19 #17)
    "Lambda_i": "Λ_i (reserved, see NOTATION §15)", "D_eff": "design effect D_eff (reserved, MAV §13.1)",
    "n_dec": "number of decoy trials n_dec (reserved, MAV §13.1)",
}

RECORD_SCHEMAS: dict[str, frozenset[str]] = {
    "step": frozenset({"x", "y", "theta", "battery", "alive", "goal", "idle", "bytes_sent", "bytes_by_type"}),
    "detection": frozenset({"det_index", "hyp", "scores", "llr", "Lambda_ig", "state", "viewpoint_bin"}),
    "map_merge": frozenset({"sender", "cells_changed"}),
    "episode": frozenset({"coverage", "n_confirmed", "n_confirmed_real", "n_confirmed_decoy", "n_real", "n_decoy",
                          "distance_total", "energy_total", "msgs_sent", "msgs_delivered",
                          "msgs_dropped_receiver_dead"}),
}
GT_SCHEMAS: dict[str, frozenset[str]] = {
    "placement": frozenset({"object_id", "is_real", "cell", "x", "y", "region", "attributes"}),
    "reachable": frozenset({"n_cells", "cells_sha256"}),
    "pose": frozenset({"x", "y", "theta", "dist", "energy", "battery", "alive", "mobile", "collided"}),
    "transmission": frozenset({"msg_type", "sender", "receiver", "seq", "size", "t_send", "channel_ok", "reason",
                               "t_arrival", "q"}),
    "delivery": frozenset({"msg_type", "sender", "receiver", "seq", "t_arrival", "outcome"}),
    "detection_link": frozenset({"det_index", "object_id", "is_real", "view_quality"}),
    "fault_onset": frozenset({"kind", "robots", "groups", "t_start", "t_end", "mode", "sensor", "extra_loss"}),
    "graph": frozenset({"edges"}),
}
# Fields present only for some payload types: the CBBA round tag of a CBBA message (CL-17 rule 8 amendment G, R5-118).
OPTIONAL_FIELDS: dict[str, frozenset[str]] = {"transmission": frozenset({"round"}), "delivery": frozenset({"round"})}
FIELD_REGISTRY.setdefault("round", "CBBA round index r (CL-17 rule 5); on transmission and delivery records, the "
                                   "round tag of a CBBA payload")

SYSTEM = -1  # robot id of records that belong to no robot


class SchemaError(ValueError):
    pass


def _plain(v: Any) -> Any:
    """Canonical JSON value: numpy scalars to Python, tuples to lists, non-finite floats to null."""
    if isinstance(v, (np.bool_, bool)):
        return bool(v)
    if isinstance(v, (np.integer, int)):
        return int(v)
    if isinstance(v, (np.floating, float)):
        return float(v) if math.isfinite(v) else None
    if isinstance(v, (list, tuple, np.ndarray)):
        return [_plain(x) for x in v]
    if isinstance(v, Mapping):
        return {str(k): _plain(x) for k, x in v.items()}
    if v is None or isinstance(v, str):
        return v
    raise SchemaError(f"value of type {type(v).__name__} cannot be logged")


def canonical(obj: Any) -> str:
    return json.dumps(_plain(obj), sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def source_hash() -> str:
    """Code version: SHA-256 of the package source files (the design repository has no commit to cite)."""
    h = hashlib.sha256()
    root = Path(__file__).resolve().parent
    for p in sorted(root.rglob("*.py")):
        h.update(p.relative_to(root).as_posix().encode())
        h.update(p.read_bytes())
    return h.hexdigest()


# Pool identity and reported thread count only; filepath, architecture, version etc. vary with the host (CL-15, R5-6).
HEADER_POOL_KEYS = ("user_api", "internal_api", "prefix", "num_threads")


def environment_info(blas: Mapping[str, str | None], pools: list[Mapping[str, Any]] | None = None) -> dict[str, Any]:
    """``blas_pools`` projects the live threadpool_info() report checked at start-up onto HEADER_POOL_KEYS, in the
    reported order, or is None if not inspected (ENVIRONMENT_PLAN §5.3, CL-15)."""
    return {"python": platform.python_version(), "numpy": np.__version__, "machine": platform.machine(),
            "system": platform.system(), "blas_threads": dict(blas),
            "blas_pools": None if pools is None else [{k: p[k] for k in HEADER_POOL_KEYS if k in p} for p in pools]}


def make_header(config_hash: str, seed: int, scenario_id: str, blas: Mapping[str, str | None],
                pools: list[Mapping[str, Any]] | None = None) -> dict[str, Any]:
    code = f"swarmsim {__version__} src:{source_hash()[:16]}"
    run_id = hashlib.sha256(f"{config_hash}|{seed}|{scenario_id}|{code}".encode()).hexdigest()[:16]
    return {"run_id": run_id, "config_hash": config_hash, "code_version": code, "seed": seed,
            "scenario_id": scenario_id,
            # shortcut: no hash-locked environment or reference container exists yet (DECISION_LOG 24);
            # replace with the lock-file hash and image digest when ENVIRONMENT_PLAN §4 is set up.
            "lock_hash": "none:unlocked-development-environment", "image_digest": "none",
            "environment": environment_info(blas, pools)}


class Monitor:
    def __init__(self, header: Mapping[str, Any]) -> None:
        for k in ("run_id", "config_hash", "code_version", "seed", "scenario_id", "lock_hash", "image_digest"):
            if k not in header:
                raise SchemaError(f"run header lacks {k}")
        self.header = dict(header)
        self.main: list[str] = []
        self.ground_truth: list[str] = []

    def _record(self, schemas: Mapping[str, frozenset[str]], robot: int, t: float, k: int, module: str,
                rtype: str, payload: Mapping[str, Any]) -> str:
        if rtype not in schemas:
            raise SchemaError(f"unknown record type {rtype!r}")
        if not schemas[rtype] <= set(payload) <= schemas[rtype] | OPTIONAL_FIELDS.get(rtype, frozenset()):
            raise SchemaError(f"{rtype} payload fields {sorted(payload)} != schema {sorted(schemas[rtype])}")
        return canonical({"run_id": self.header["run_id"], "config_hash": self.header["config_hash"],
                          "robot": robot, "t": t, "k": k, "module": module, "type": rtype, "payload": payload})

    def log(self, robot: int, t: float, k: int, module: str, rtype: str, payload: Mapping[str, Any]) -> None:
        self.main.append(self._record(RECORD_SCHEMAS, robot, t, k, module, rtype, payload))

    def log_ground_truth(self, robot: int, t: float, k: int, rtype: str, payload: Mapping[str, Any]) -> None:
        self.ground_truth.append(self._record(GT_SCHEMAS, robot, t, k, "SIM", rtype, payload))

    def digest(self) -> str:
        h = hashlib.sha256()
        for line in [canonical(self.header), *self.main, "--ground-truth--", *self.ground_truth]:
            h.update(line.encode("utf-8"))
            h.update(b"\n")
        return h.hexdigest()

    def records(self, rtype: str, ground_truth: bool = False) -> list[dict[str, Any]]:
        lines = self.ground_truth if ground_truth else self.main
        return [r for r in map(json.loads, lines) if r["type"] == rtype]

    def write(self, directory: str | Path) -> Path:
        d = Path(directory)
        d.mkdir(parents=True, exist_ok=True)
        (d / "header.json").write_text(canonical(self.header) + "\n", encoding="utf-8")
        (d / "main.jsonl").write_text("".join(x + "\n" for x in self.main), encoding="utf-8")
        (d / "ground_truth.jsonl").write_text("".join(x + "\n" for x in self.ground_truth), encoding="utf-8")
        return d
