"""Random streams: ENVIRONMENT_PLAN §5.1, §5.3 (gate P1, determinism family)."""
import numpy as np
import pytest

from swarmsim import streams
from swarmsim.streams import StreamError, StreamFactory

pytestmark = pytest.mark.gate("P1")


def draws(seed, name, robot=None, n=5):
    return StreamFactory(seed).generator(name, robot).random(n)


def test_same_seed_same_stream():
    assert np.array_equal(draws(7, "channel"), draws(7, "channel"))


def test_streams_are_distinct():
    seen = [draws(7, name, 0 if per_robot else None).tobytes() for name, (_, per_robot) in streams.STREAM_TABLE.items()]
    assert len(set(seen)) == len(seen)
    assert not np.array_equal(draws(7, "sensor_noise", 0), draws(7, "sensor_noise", 1))
    assert not np.array_equal(draws(7, "channel"), draws(8, "channel"))


def test_adding_a_stream_does_not_shift_others(monkeypatch):
    before = draws(11, "channel")
    extended = dict(streams.STREAM_TABLE)
    extended["new_stream"] = (max(i for i, _ in extended.values()) + 1, False)
    monkeypatch.setattr(streams, "STREAM_TABLE", extended)
    factory = StreamFactory(11)
    factory.generator("new_stream").random(100)
    assert np.array_equal(factory.generator("channel").random(5), before)


def test_indices_are_unique_and_stable():
    indices = [i for i, _ in streams.STREAM_TABLE.values()]
    assert len(indices) == len(set(indices))
    assert streams.STREAM_TABLE["map_generation"] == (0, False) and streams.STREAM_TABLE["channel"] == (3, False)


def test_uses_pcg64_not_default_rng():
    assert isinstance(StreamFactory(1).generator("channel").bit_generator, np.random.PCG64)


@pytest.mark.parametrize("bad", [
    lambda f: f.generator("nope"),
    lambda f: f.generator("channel", 0),
    lambda f: f.generator("sensor_noise"),
    lambda f: f.generator("sensor_noise", -1),
])
def test_bad_requests_rejected(bad):
    with pytest.raises(StreamError):
        bad(StreamFactory(1))


def test_stream_issued_once():
    f = StreamFactory(1)
    f.generator("channel")
    with pytest.raises(StreamError):
        f.generator("channel")


@pytest.mark.parametrize("seed", [-1, 1.5, True, "3"])
def test_bad_seed(seed):
    with pytest.raises(StreamError):
        StreamFactory(seed)


def test_robot_seed_is_derived_and_distinct():
    zetas = {streams.robot_seed(5, i) for i in range(3)}
    assert len(zetas) == 3 and streams.robot_seed(5, 1) == streams.robot_seed(5, 1)
    assert all(0 <= z < 2**64 for z in zetas)


def test_blas_check():
    assert streams.require_single_threaded_blas({v: "1" for v in streams.BLAS_THREAD_VARS})
    with pytest.raises(RuntimeError):
        streams.require_single_threaded_blas({"OMP_NUM_THREADS": "4"})


def test_blas_check_reads_live_pools_when_threadpoolctl_exists(monkeypatch):
    tpc = pytest.importorskip("threadpoolctl")
    monkeypatch.setattr(tpc, "threadpool_info", lambda: [{"internal_api": "openblas", "num_threads": 2}])
    with pytest.raises(RuntimeError, match="more than one thread"):
        streams.require_single_threaded_blas({v: "1" for v in streams.BLAS_THREAD_VARS})


def test_run_episode_refuses_multithreaded_blas(monkeypatch, eng_config):
    """D6 (DECISION_LOG 27): a run started without the thread pins must not proceed."""
    from swarmsim.run import run_episode
    from swarmsim.simulator import Scenario

    monkeypatch.setenv("OMP_NUM_THREADS", "4")
    with pytest.raises(RuntimeError, match="pinned to one thread"):
        run_episode(eng_config, 1, Scenario("train", 0))
