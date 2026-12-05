"""Channel model, fault injector and event queue (tasks 1.8, 1.9; TESTING_STRATEGY §5.2)."""
import math

import numpy as np
import pytest
from scipy import stats

from swarmsim.channel import BROADCAST, Channel, Message, components
from swarmsim.events import EventQueue
from swarmsim.faults import Fault, FaultError, FaultState, parse_fault, parse_schedule
from swarmsim.maps import UrbanMap
from swarmsim.messages import MapDelta
from swarmsim.robot import RobotState
from swarmsim.streams import StreamFactory

pytestmark = pytest.mark.gate("P1")
LEVEL = 0.05


def open_map(h=30, w=60, walls=()):
    occ = np.zeros((h, w), dtype=bool)
    for c in walls:
        occ[:, c] = True
    return UrbanMap("train", 0, 1.0, occ, np.ones((h, w), dtype=np.int8), ~occ, ((1, 1),))


CP = {"comm_range": 20.0, "distance_exponent": 2.0, "occlusion_factor": 0.5, "delay_min": 0.5, "delay_mean": 1.5}
EMPTY = MapDelta((), (), False)
# spec-formula oracle (DECISION_LOG 25, P2): distance factor at d = 10 m, R = 20 m, b = 2
DIST = 1 - (10 / 20) ** 2


def robots(*xs, alive=True):
    return [RobotState(i, x, 5.5, 0.0, 1.0, alive=alive) for i, x in enumerate(xs)]


def chan(seed=1, p_loss=0.2, params=CP):
    return Channel(params, p_loss, 0.5, StreamFactory(seed).generator("channel"))


def msg(seq, sender=0, dest=1):
    return Message(sender, seq, dest, EMPTY, 0.0)


@pytest.mark.statistical
def test_loss_rate_matches_configuration_binomial():
    c, rs, m, n = chan(), robots(2.5, 12.5), open_map(), 3000
    tr = c.transmit([msg(s) for s in range(n)], rs, m, FaultState(), 0.0)
    assert stats.binomtest(sum(t.channel_ok for t in tr), n, 0.8 * DIST).pvalue > LEVEL
    assert all(t.q == pytest.approx(0.8 * DIST) for t in tr)


@pytest.mark.statistical
def test_occlusion_attenuation_binomial():
    c, rs, n = chan(2), robots(2.5, 12.5), 3000
    tr = c.transmit([msg(s) for s in range(n)], rs, open_map(walls=(5, 8)), FaultState(), 0.0)
    q = 0.8 * DIST * 0.5**2
    assert all(t.q == pytest.approx(q) for t in tr)
    assert stats.binomtest(sum(t.channel_ok for t in tr), n, q).pvalue > LEVEL


@pytest.mark.statistical
def test_delay_distribution_ks():
    c, rs = chan(3, p_loss=0.0), robots(2.5, 12.5)
    tr = c.transmit([msg(s) for s in range(2000)], rs, open_map(), FaultState(), 10.0)
    d = np.array([t.t_arrival - 10.0 for t in tr if t.channel_ok])  # delays exist only for accepted messages
    assert len(d) > 1000 and all(t.t_arrival is None for t in tr if not t.channel_ok)
    assert d.min() >= CP["delay_min"]
    scale = CP["delay_mean"] - CP["delay_min"]
    assert stats.kstest(d, "expon", args=(CP["delay_min"], scale)).pvalue > LEVEL


def test_link_rules():
    c, m = chan(p_loss=0.0), open_map()
    far = c.transmit([msg(0)], robots(2.5, 40.5), m, FaultState(), 0.0)
    assert [t.reason for t in far] == ["no_link"]
    dead = c.transmit([msg(1)], robots(2.5, 5.5, alive=False), m, FaultState(), 0.0)
    assert dead[0].reason == "no_link"
    part = FaultState([Fault("partition", 0.0, 10.0, groups=((0,), (1,)))])
    assert c.transmit([msg(2)], robots(2.5, 5.5), m, part, 1.0)[0].reason == "no_link"
    assert c.transmit([msg(3)], robots(2.5, 5.5), m, part, 10.0)[0].channel_ok  # partition over at t_end


def test_broadcast_order_and_draw_count_are_deterministic():
    rs, m = robots(2.5, 5.5, 8.5), open_map()
    msgs = [Message(1, 0, BROADCAST, EMPTY, 0.0), Message(0, 0, BROADCAST, EMPTY, 0.0)]
    a = chan(7).transmit(msgs, rs, m, FaultState(), 0.0)
    b = chan(7).transmit(list(reversed(msgs)), rs, m, FaultState(), 0.0)
    assert [(t.msg.msg_id, t.receiver) for t in a] == [((0, 0), 1), ((0, 0), 2), ((1, 0), 0), ((1, 0), 2)]
    assert a == b
    # an unlinked pair still consumes its two draws, so the outcome of later pairs does not depend on links
    c1, c2 = chan(8), chan(8)
    c1.transmit([msg(0)], robots(2.5, 40.5), m, FaultState(), 0.0)
    c2.transmit([msg(0)], robots(2.5, 5.5), m, FaultState(), 0.0)
    assert c1.rng.random() == c2.rng.random()


def test_unknown_robot_and_bad_params():
    with pytest.raises(ValueError):
        chan().transmit([msg(0, dest=9)], robots(2.5, 5.5), open_map(), FaultState(), 0.0)
    with pytest.raises(ValueError):
        Channel(dict(CP, delay_min=0.1), 0.0, 0.5, StreamFactory(1).generator("channel"))
    with pytest.raises(ValueError):
        Channel(dict(CP, delay_mean=0.4), 0.0, 0.5, StreamFactory(1).generator("channel"))


def test_graph_and_components():
    c = chan()
    rs = robots(2.5, 12.5, 50.5)
    edges = c.graph(rs, FaultState(), 0.0)
    assert edges == {(0, 1)}
    assert components(3, edges) == [(0, 1), (2,)]
    assert components(3, set()) == [(0,), (1,), (2,)]


def test_message_size_is_msgpack_bytes():
    import msgpack

    m = Message(0, 0, 1, MapDelta((1, 2, 3), (0, 1, 0), False), 0.0)
    wire = {"cells": [1, 2, 3], "vals": [0, 1, 0], "full": False}
    assert m.size == len(msgpack.packb(wire, use_bin_type=True)) and m.mtype == "MAP" and m.channel == "map"


def test_untyped_or_malformed_payloads_are_rejected():
    from swarmsim.messages import MessageError

    for bad in (lambda: Message(0, 0, 1, {"cells": []}, 0.0), lambda: MapDelta((2, 1), (0, 0), False),
                lambda: MapDelta((1,), (0, 1), False), lambda: MapDelta((1,), (5,), False),
                lambda: MapDelta((-1,), (0,), False), lambda: MapDelta([1], [0], False)):
        with pytest.raises(MessageError):
            bad()


def test_distance_factor_is_continuous_and_monotone():
    """Properties of P2 that do not restate its formula: q(0) = 1, q(R) = 0, non-increasing, continuous."""
    from swarmsim.channel import distance_factor

    ds = np.linspace(0.0, 25.0, 2501)
    q = np.array([distance_factor(d, 20.0, 2.0) for d in ds])
    assert q[0] == 1.0 and distance_factor(20.0, 20.0, 2.0) == 0.0 and np.all(q[ds >= 20.0] == 0.0)
    assert np.all(np.diff(q) <= 0) and np.max(np.abs(np.diff(q))) < 0.01


def test_parse_valid_faults():
    s = parse_schedule([
        {"kind": "partition", "t_start": 10.0, "t_end": 40.0, "groups": [[2, 1], [0]]},
        {"kind": "robot_failure", "t_start": 5.0, "robots": [1], "mode": "dead"},
        {"kind": "loss", "t_start": 0.0, "t_end": 20.0, "extra_loss": 0.5},
        {"kind": "sensor_fault", "t_start": 5.0, "robots": [2], "sensor": "camera"},
    ], 3)
    assert [f.kind for f in s] == ["loss", "robot_failure", "sensor_fault", "partition"]
    assert s[3].groups == ((0,), (1, 2)) and s[1].t_end == math.inf


@pytest.mark.parametrize("bad", [
    {"kind": "meteor", "t_start": 0.0},
    {"kind": "loss", "t_start": 5.0, "t_end": 5.0, "extra_loss": 0.1},
    {"kind": "loss", "t_start": -1.0, "extra_loss": 0.1},
    {"kind": "loss", "t_start": 0.0, "extra_loss": 1.5},
    {"kind": "robot_failure", "t_start": 0.0, "robots": [3], "mode": "dead"},
    {"kind": "robot_failure", "t_start": 0.0, "robots": [1], "mode": "sleepy"},
    {"kind": "partition", "t_start": 0.0, "groups": [[0, 1]]},
    {"kind": "partition", "t_start": 0.0, "groups": [[0], [1]]},
    {"kind": "sensor_fault", "t_start": 0.0, "robots": [0], "sensor": "nose"},
    {"kind": "loss", "t_start": 0.0, "extra_loss": 0.1, "colour": "red"},
])
def test_parse_rejects_bad_faults(bad):
    with pytest.raises(FaultError):
        parse_fault(bad, 3)


def test_fault_state_queries():
    fs = FaultState([Fault("loss", 0.0, 10.0, extra_loss=0.5), Fault("loss", 0.0, 10.0, robots=(1,), extra_loss=0.5),
                     Fault("partition", 2.0, 4.0, groups=((0, 2), (1,)))])
    assert fs.extra_loss(0, 2, 1.0) == 0.5 and fs.extra_loss(0, 1, 1.0) == 0.75 and fs.extra_loss(0, 1, 10.0) == 0
    assert fs.separated(0, 1, 3.0) and not fs.separated(0, 2, 3.0) and not fs.separated(0, 1, 4.0)


def test_event_queue_tie_break():
    q = EventQueue()
    q.push(2.0, 1, "delivery", "c")
    q.push(1.0, 2, "delivery", "b")
    q.push(1.0, 0, "fault_end", "a2")
    q.push(1.0, 0, "delivery", "a1")
    q.push(1.0, 0, "delivery", "a1-second")
    assert [e.payload for e in q.pop_until(1.5)] == ["a1", "a1-second", "a2", "b"]
    assert len(q) == 1 and [e.payload for e in q.pop_until(2.0)] == ["c"]
    for bad in ((math.nan, "delivery"), (-1.0, "delivery"), (1.0, "teleport")):
        with pytest.raises(ValueError):
            q.push(bad[0], 0, bad[1], None)
