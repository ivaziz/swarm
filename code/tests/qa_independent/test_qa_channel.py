"""QA-CH-1..4, 6, 7 (QA_DESIGN §4). QA-CH-5 is in test_qa_run.py (needs the simulator)."""
from fractions import Fraction as F

import numpy as np
import pytest
from scipy import stats

from conftest import A_LEVEL, close
from swarmsim import channel as ch, maps, robot as rb
from swarmsim.faults import Fault, FaultState
from swarmsim.messages import MapDelta

PARAMS = {"comm_range": 10.0, "distance_exponent": 2.0, "occlusion_factor": 0.5, "delay_min": 0.5, "delay_mean": 1.0}
DT = 0.5


def world(n_wall=1, n=12):
    occ = np.zeros((n, n), bool)
    for k in range(n_wall):
        occ[5, 5 + k] = True
    return maps.UrbanMap("test", 0, 1.0, occ, np.zeros((n, n), int), ~occ, ((0, 0),))


def robots(xb=8.5):
    return [rb.RobotState(0, 2.5, 5.5, 0.0, 100.0), rb.RobotState(1, xb, 5.5, 0.0, 100.0),
            rb.RobotState(2, 2.5, 9.5, 0.0, 100.0)]


def q_exact(d, n_occ, p_loss, p_extra=0.0, P=PARAMS):
    d, R, b = F(d), F(P["comm_range"]), int(P["distance_exponent"])
    if d >= R:
        return F(0)
    return (1 - F(p_loss)) * (1 - (d / R) ** b) * F(P["occlusion_factor"]) ** n_occ * (1 - F(p_extra))


def chan(p_loss=0.1, seed=7, params=PARAMS):
    return ch.Channel(dict(params), p_loss, DT, np.random.default_rng(seed))


def test_qa_ch_1_hand_value():
    c = chan()
    a, b, _ = robots()
    q = c.quality(a, b, world(1), FaultState(), 0.0)
    # binding note B-1: Fraction(0.1) is the binary double, not 1/10, so compare with the exact-double oracle
    assert close(q_exact(6, 1, 0.1), F(288, 1000), 8, 1)
    assert close(q, q_exact(6, 1, 0.1), 16, 1)
    q2 = c.quality(a, b, world(2), FaultState(), 0.0)
    assert close(q2, q_exact(6, 2, 0.1), 16, 1)


def test_qa_ch_1b_extra_loss_fault():
    c = chan()
    a, b, _ = robots()
    fs = FaultState([Fault("loss", 0.0, float("inf"), robots=(0, 1), extra_loss=0.25)])
    q = c.quality(a, b, world(1), fs, 1.0)
    assert close(q, q_exact(6, 1, 0.1, 0.25), 16, 1)


def test_qa_ch_2_boundaries_and_monotonicity():
    R, b = PARAMS["comm_range"], PARAMS["distance_exponent"]
    assert ch.distance_factor(0.0, R, b) == 1.0
    assert ch.distance_factor(R, R, b) == 0.0
    assert ch.distance_factor(R * 1.5, R, b) == 0.0
    assert close(ch.distance_factor(5.0, R, b), F(3, 4), 4, 1)
    ds = np.linspace(0, 2 * R, 401)
    vals = [ch.distance_factor(float(d), R, b) for d in ds]
    assert all(x >= y for x, y in zip(vals, vals[1:]))
    # full quality at d = 0, no occluder
    c = chan()
    a = rb.RobotState(0, 2.5, 2.5, 0.0, 100.0)
    a2 = rb.RobotState(1, 2.5, 2.5, 0.0, 100.0)
    assert close(c.quality(a, a2, world(0), FaultState(), 0.0), F(9, 10), 8, 1)
    far = rb.RobotState(1, 2.5 + R, 2.5, 0.0, 100.0)
    big = world(0, n=20)
    assert c.quality(a, far, big, FaultState(), 0.0) == 0.0
    assert not c.link(a, far, FaultState(), 0.0) or c.quality(a, far, big, FaultState(), 0.0) == 0.0


def _send_many(c, m, rs, n, sender=0, dest=1, fs=None, t0=0.0):
    fs = fs or FaultState()
    out = []
    for k in range(n):
        msg = ch.Message(sender, k, dest, MapDelta((), (), False), t0)
        out.extend(tr for tr in c.transmit([msg], rs, m, fs, t0) if tr.receiver == dest)
    return out


def test_qa_ch_3_delivery_rate_binomial():
    n = 4000
    c = chan(seed=11)
    trs = _send_many(c, world(1), robots(), n)
    assert len(trs) == n
    k = sum(tr.channel_ok for tr in trs)
    q = float(q_exact(6, 1, 0.1))
    assert stats.binomtest(k, n, q).pvalue > A_LEVEL, (k / n, q)
    assert stats.binomtest(k, n, q + 0.05).pvalue < A_LEVEL  # negative control


def test_qa_ch_4_delay_distribution_ks():
    c = chan(p_loss=0.0, seed=13)
    a = rb.RobotState(0, 2.5, 2.5, 0.0, 100.0)
    b = rb.RobotState(1, 3.5, 2.5, 0.0, 100.0)
    trs = [tr for tr in _send_many(c, world(0), [a, b], 2500, t0=3.0) if tr.channel_ok]
    assert len(trs) >= 2000
    dmin, dbar = PARAMS["delay_min"], PARAMS["delay_mean"]
    z = np.array([(tr.t_arrival - 3.0 - dmin) / (dbar - dmin) for tr in trs[:2000]])
    assert z.min() >= -1e-12
    assert stats.kstest(z, "expon").pvalue > A_LEVEL
    assert stats.kstest(z, "expon", args=(0, 2.0)).pvalue < A_LEVEL  # negative control


def test_qa_ch_6_partition_blocks_both_directions_only_across_groups():
    c = chan(p_loss=0.0, seed=17)
    rs = [rb.RobotState(i, 2.5 + i, 2.5, 0.0, 100.0) for i in range(3)]
    fs = FaultState([Fault("partition", 0.0, float("inf"), groups=((0,), (1, 2)))])
    m = world(0)
    assert not any(tr.channel_ok for tr in _send_many(c, m, rs, 300, 0, 1, fs))
    assert not any(tr.channel_ok for tr in _send_many(c, m, rs, 300, 1, 0, fs))
    assert any(tr.channel_ok for tr in _send_many(c, m, rs, 300, 1, 2, fs))
    assert not c.link(rs[0], rs[1], fs, 0.0) and not c.link(rs[1], rs[0], fs, 0.0)
    assert (0, 1) not in c.graph(rs, fs, 0.0)
    comps = ch.components(3, c.graph(rs, fs, 0.0))
    assert sorted(map(tuple, map(sorted, comps))) == [(0,), (1, 2)]


def _trace(seed):
    c = chan(seed=seed)
    return [(tr.msg.msg_id, tr.receiver, tr.channel_ok, tr.t_arrival)
            for tr in _send_many(c, world(1), robots(), 300)]


def test_qa_ch_7_delivery_determinism():
    assert _trace(5) == _trace(5)
    assert _trace(5) != _trace(6)
