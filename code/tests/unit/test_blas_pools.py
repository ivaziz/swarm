"""T-18 (frozen design v2; F-15, IF-5): live BLAS/OpenMP pool report, refusal, and refusal before numerical use.

ENVIRONMENT_PLAN §5.3: at start-up a run reads ``threadpoolctl.threadpool_info()``, refuses if any pool reports
more than one thread, and writes the report, projected onto the pool identity and thread count (CL-15), into the
M25 log header. "Numerical-library use" is observed as any
call into NumPy or SciPy code (Python functions in those packages and their C builtins and ndarray methods)
made after the run's entry point is called. Operators on arrays that already exist are not observed; a run
creates its arrays through such calls first. Imports are not use: threadpoolctl can only see a loaded library.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from swarmsim import run, streams
from swarmsim.config import Config
from swarmsim.simulator import Scenario

CODE = Path(__file__).resolve().parents[2]
CONFIG = CODE / "configs" / "engineering_v0.toml"
PINNED = {v: "1" for v in streams.BLAS_THREAD_VARS}
# Three distinct pools, as threadpool_info() reports them (threadpoolctl README, S11), all at one thread.
FAKE_POOLS = [
    {"user_api": "blas", "internal_api": "openblas", "prefix": "libscipy_openblas", "filepath": "/x/libopenblas.so",
     "version": "0.3.30", "threading_layer": "pthreads", "architecture": "Haswell", "num_threads": 1},
    {"user_api": "openmp", "internal_api": "openmp", "prefix": "libgomp", "filepath": "/x/libgomp.so.1",
     "version": None, "num_threads": 1},
    {"user_api": "blas", "internal_api": "mkl", "prefix": "libmkl_rt", "filepath": "/x/libmkl_rt.so.2",
     "version": "2025.0", "threading_layer": "intel", "num_threads": 1},
]


# CL-15 (b): the header keeps only these keys of each pool, written out here independently of the code under test.
KEPT = ("user_api", "internal_api", "prefix", "num_threads")
HOST_ONLY = ("filepath", "architecture", "version", "threading_layer")


def projection(pools):
    return [{k: p[k] for k in KEPT if k in p} for p in pools]


CHECK = "<require_single_threaded_blas>"


def numeric_calls(fn):
    """Run fn() under a profiler; return (NumPy/SciPy calls, with CHECK where the start-up check was entered,
    made before fn returned or raised; the exception or None)."""
    import numpy
    roots = [os.path.dirname(numpy.__file__) + os.sep]
    try:
        import scipy
        roots.append(os.path.dirname(scipy.__file__) + os.sep)
    except ImportError:
        pass
    roots_t, calls = tuple(roots), []

    def prof(frame, event, arg):
        if event == "call" and frame.f_code.co_name == "require_single_threaded_blas":
            calls.append(CHECK)
        elif event == "call" and frame.f_code.co_filename.startswith(roots_t):
            calls.append(f"{frame.f_code.co_filename.rsplit(os.sep, 2)[-1]}:{frame.f_code.co_name}")
        elif event == "c_call":
            mod = getattr(arg, "__module__", None) or type(getattr(arg, "__self__", None)).__module__
            if mod and mod.split(".")[0] in ("numpy", "scipy"):
                calls.append(f"{mod}.{arg.__name__}")

    err = None
    sys.setprofile(prof)
    try:
        fn()
    except BaseException as e:  # noqa: BLE001 - the caller asserts on the type
        err = e
    finally:
        sys.setprofile(None)
    return calls, err


class _HeaderSeen(Exception):
    pass


def _header_of_run(monkeypatch) -> dict:
    """Start run_episode and stop it at the M25 header, which is returned unchanged."""
    seen = {}

    def monitor(header):
        seen["h"] = header
        raise _HeaderSeen

    monkeypatch.setattr(run, "Monitor", monitor)
    with pytest.raises(_HeaderSeen):
        run.run_episode(Config.load(CONFIG), 1, Scenario("train", 0))
    return seen["h"]


def _fake_pools(monkeypatch, pools):
    tpc = pytest.importorskip("threadpoolctl")
    monkeypatch.setattr(tpc, "threadpool_info", lambda: [dict(p) for p in pools])


# --- header carries the live report (IF-5) ---------------------------------------------------------------------

def test_header_records_the_live_pool_report_of_a_real_run(tmp_path):
    """Complete run header written by run.main equals the CL-15 projection of an independent threadpool_info()
    read in this process."""
    tpc = pytest.importorskip("threadpoolctl")
    run.main(["--config", str(CONFIG), "--seed", "1", "--family", "train", "--index", "0", "--out", str(tmp_path)])
    env = json.loads((tmp_path / "header.json").read_text())["environment"]
    assert env["blas_pools"] == json.loads(json.dumps(projection(tpc.threadpool_info())))
    assert env["blas_threads"] == PINNED


def test_header_records_every_pool_identity_and_count_exactly(monkeypatch):
    """Mock complement: no pool omitted, reordered or altered (frozen mutants 2 and 3)."""
    _fake_pools(monkeypatch, FAKE_POOLS)
    assert _header_of_run(monkeypatch)["environment"]["blas_pools"] == projection(FAKE_POOLS)


def test_header_drops_the_host_dependent_pool_keys(monkeypatch):
    """CL-15 (b): only the four kept keys appear; filepath, architecture, version and every other key do not.
    A pool without num_threads is recorded without it (the refusal counts it as one thread)."""
    pools = [*FAKE_POOLS, {"user_api": "openmp", "internal_api": "openmp", "prefix": "libomp", "filepath": "/y"}]
    _fake_pools(monkeypatch, pools)
    header = _header_of_run(monkeypatch)["environment"]["blas_pools"]
    assert [list(p) for p in header] == [list(KEPT)] * 3 + [list(KEPT[:3])]
    assert not any(k in p for p in header for k in HOST_ONLY)


def test_digest_does_not_change_with_host_only_pool_fields(monkeypatch):
    """R5-6: two complete runs whose pool reports differ only in filepath, architecture and version give the same
    log digest. Control: a change in a kept key (prefix) does change it."""
    other_host = [dict(p, filepath=f"/elsewhere{i}/lib.so", architecture="SkylakeX", version="9.9")
                  for i, p in enumerate(FAKE_POOLS)]
    digests = []
    for pools in (FAKE_POOLS, other_host, [dict(FAKE_POOLS[0], prefix="libopenblas64_"), *FAKE_POOLS[1:]]):
        _fake_pools(monkeypatch, pools)
        digests.append(run.run_episode(Config.load(CONFIG), 1, Scenario("train", 0)).digest)
    assert digests[0] == digests[1] != digests[2]


# --- refusal, and refusal before numerical use (F-15) ----------------------------------------------------------

def test_refuses_a_multithreaded_pool_before_any_numerical_call(monkeypatch):
    """Mock complement: one pool at 4 threads among one-thread pools (frozen mutant 1) is refused, first."""
    busy = [*FAKE_POOLS[:2], dict(FAKE_POOLS[2], num_threads=4)]
    _fake_pools(monkeypatch, busy)
    calls, err = numeric_calls(lambda: run.run_episode(Config.load(CONFIG), 1, Scenario("train", 0)))
    assert isinstance(err, RuntimeError) and repr([busy[2]]) in str(err)
    assert calls == [CHECK]


def test_the_check_precedes_the_first_numerical_call_of_a_run(monkeypatch):
    calls, err = numeric_calls(lambda: _header_of_run(monkeypatch))
    assert err is None
    assert calls[0] == CHECK and calls.count(CHECK) == 1 and len(calls) > 1  # NumPy is used, after the check


def test_refuses_a_real_multithreaded_live_pool(tmp_path):
    """Honest route: BLAS is loaded with the thread variables unset, so its pools start at their default count.
    The variables are then set to "1", so only the live check can see the pools. The run must refuse, name the
    busy pools exactly as an independent threadpool_info() read reports them, and make no numerical call first."""
    pytest.importorskip("threadpoolctl")
    script = (
        "import json, os, sys\n"
        "import numpy, scipy\n"
        "from swarmsim import run\n"
        "from threadpoolctl import threadpool_info\n"
        f"for v in {streams.BLAS_THREAD_VARS!r}: os.environ[v] = '1'\n"
        "from tests.unit.test_blas_pools import numeric_calls\n"
        "live = threadpool_info()\n"
        f"calls, err = numeric_calls(lambda: run.main(['--config', {str(CONFIG)!r}, '--seed', '1',"
        " '--family', 'train', '--index', '0']))\n"
        "print(json.dumps({'live': live, 'calls': calls,"
        " 'error': None if err is None else [type(err).__name__, str(err)]}, default=str))\n")
    env = {k: v for k, v in os.environ.items() if k not in streams.BLAS_THREAD_VARS}
    env["PYTHONPATH"] = os.pathsep.join([str(CODE / "src"), str(CODE)])
    out = subprocess.run([sys.executable, "-c", script], cwd=CODE, env=env, capture_output=True, text=True,
                         timeout=600, check=True)
    res = json.loads(out.stdout.strip().splitlines()[-1])
    busy = [p for p in res["live"] if p.get("num_threads", 1) > 1]
    if not busy:
        pytest.skip(f"no live BLAS/OpenMP pool above one thread on this platform: {res['live']}")
    assert res["error"] is not None and res["error"][0] == "RuntimeError", res
    assert repr(busy) in res["error"][1]
    assert res["calls"] == [CHECK]


# --- threadpoolctl absent (runtime lock, robot side) -----------------------------------------------------------

def test_without_threadpoolctl_only_the_variables_are_checked_and_the_header_says_not_inspected(monkeypatch):
    monkeypatch.setitem(sys.modules, "threadpoolctl", None)  # import now raises ImportError
    assert streams.live_pool_report() is None
    assert streams.require_single_threaded_blas(PINNED) == (PINNED, None)
    with pytest.raises(RuntimeError, match="pinned to one thread"):
        streams.require_single_threaded_blas({**PINNED, "MKL_NUM_THREADS": "2"})
    env = _header_of_run(monkeypatch)["environment"]
    assert env["blas_pools"] is None and env["blas_threads"] == PINNED
