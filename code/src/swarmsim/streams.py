"""Seeded random streams (ENVIRONMENT_PLAN §5.1, §5.3; REPRODUCIBILITY §1; ERROR_CONFIG_LOGGING §4.4 item 1).

Stream ``i`` is ``Generator(PCG64(SeedSequence(master_seed, spawn_key=key)))`` where ``key = (i,)`` for a
run-wide stream and ``key = (i, robot_id)`` for a per-robot stream. Indices are fixed in a versioned table and
never change meaning, so adding a stream does not shift the draws of any other stream. Python's ``hash()`` and
the global NumPy / ``random`` state are never used.
"""
from __future__ import annotations

import os
from types import MappingProxyType

import numpy as np

STREAM_TABLE_VERSION = "1.2"

# name -> (fixed index, per_robot). New streams get new indices; existing indices are never reused.
STREAM_TABLE = MappingProxyType({
    "map_generation": (0, False),
    "target_placement": (1, False),
    "sensor_noise": (2, True),
    "channel": (3, False),
    "failure_injection": (4, False),
    "robot_seed": (5, True),
    "learner_exploration": (6, True),
    "cbba_tiebreak": (7, True),
    "perception": (8, True),
    "pose_noise": (9, True),
    "calibration": (10, False),  # CAL-* procedures only; never drawn by a run (E14)
    "pilot_p6": (11, False),  # synthetic pilot P-6 only (PILOT_PROTOCOLS §P-6); never drawn by a run
    "odometry_drift": (12, True),  # ISimulator 1.1 odometry increments (CL-16)
    "loop_closure": (13, True),  # ISimulator 1.1 inter-robot loop closures (CL-16)
})

BLAS_THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")


class StreamError(ValueError):
    """Raised for an unknown stream, a wrong robot argument or a stream requested twice."""


def _key(name: str, robot: int | None) -> tuple[int, ...]:
    if name not in STREAM_TABLE:
        raise StreamError(f"unknown stream {name!r}; add it to STREAM_TABLE with a new index")
    index, per_robot = STREAM_TABLE[name]
    if per_robot != (robot is not None):
        raise StreamError(f"stream {name!r} is {'per-robot' if per_robot else 'run-wide'}")
    if robot is not None and (not isinstance(robot, int) or robot < 0):
        raise StreamError(f"robot id must be a non-negative int, got {robot!r}")
    return (index,) if robot is None else (index, robot)


def seed_sequence(master_seed: int, name: str, robot: int | None = None) -> np.random.SeedSequence:
    if not isinstance(master_seed, int) or isinstance(master_seed, bool) or master_seed < 0:
        raise StreamError(f"master seed must be a non-negative int, got {master_seed!r}")
    return np.random.SeedSequence(master_seed, spawn_key=_key(name, robot))


class StreamFactory:
    """Hands out each named stream exactly once per run, so no two modules can share a generator."""

    def __init__(self, master_seed: int) -> None:
        seed_sequence(master_seed, "map_generation")  # validates the seed
        self.master_seed = master_seed
        self._issued: set[tuple[int, ...]] = set()

    def generator(self, name: str, robot: int | None = None) -> np.random.Generator:
        key = _key(name, robot)
        if key in self._issued:
            raise StreamError(f"stream {name!r} (robot {robot}) was already issued in this run")
        self._issued.add(key)
        return np.random.Generator(np.random.PCG64(seed_sequence(self.master_seed, name, robot)))


def robot_seed(master_seed: int, robot: int) -> int:
    """ζ_i, derived (class D) from the run seed and the robot id: the first 64 bits of the robot_seed stream."""
    hi, lo = seed_sequence(master_seed, "robot_seed", robot).generate_state(2, dtype=np.uint32)
    return (int(hi) << 32) | int(lo)


def blas_thread_report(environ: os._Environ | dict | None = None) -> dict[str, str | None]:
    env = os.environ if environ is None else environ
    return {v: env.get(v) for v in BLAS_THREAD_VARS}


def live_pool_report() -> list[dict] | None:
    """``threadpoolctl.threadpool_info()`` unchanged, or None where threadpoolctl is not importable.

    None means "not inspected" (runtime lock, robot side), never "no pools": an empty list is a real report.
    """
    try:
        from threadpoolctl import threadpool_info
    except ImportError:
        return None
    return threadpool_info()


def require_single_threaded_blas(
        environ: os._Environ | dict | None = None) -> tuple[dict[str, str | None], list[dict] | None]:
    """Refuse to start unless every BLAS/OpenMP pool is pinned to one thread (ENVIRONMENT_PLAN §5.3).

    Checks the environment variables and, where threadpoolctl is installed (research lock, DECISION_LOG 27),
    the live thread pools. threadpoolctl is optional because the runtime lock (robot side) does not include it.
    Returns (variable report, live pool report). The pool report is the one snapshot that was checked, so the
    run header records exactly what the refusal decision saw (F-15, IF-5).
    """
    report = blas_thread_report(environ)
    bad = {k: v for k, v in report.items() if v != "1"}
    if bad:
        raise RuntimeError(f"BLAS/OpenMP pools must be pinned to one thread before NumPy is imported: {bad}")
    pools = live_pool_report()
    busy = [p for p in pools or () if p.get("num_threads", 1) > 1]
    if busy:
        raise RuntimeError(f"thread pools use more than one thread: {busy}")
    return report, pools
