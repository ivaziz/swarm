"""CL-17 rule 8 as amended (DECISION_LOG 109; CL17_M22_CHECK "Rule 8 amendment" B, C, E, G): the M25 round monitor
`b3.RoundMonitor` judges convergence as agreement of the live replicas on the comparison key set.

Tests listed in amendment G:
- R5-103: a stale table delivered after a release is accepted by the old check, not by B;
- a lossy round in which the replicas agree while messages are lost converges;
- the C.2 self-check holds on unflagged rounds of the lossy CL-17 harness;
- a "failed" DECIDE after the convergence exchange flags the round, which is then exempt from the self-check (R5-115);
- on the lossless CL-17 harness the convergence exchange is one less than the old one, and equal (1) when the
  replicas agree at x = 0 (C.3, R5-117).
d_f, D_round, the schedule and the loss model are test inputs, not values of the system.
"""
import collections
import random
from types import SimpleNamespace

import pytest

from swarmsim.allocation import Cbba, FrontierKey, analytic_bids
from swarmsim.baselines.b3 import RoundMonitor, round_counts
from swarmsim.units import METRES, REWARD, Quantity

from ..unit.test_allocation import NORM, W0, frontier
from .test_allocation_cl17_counts import SEEDS, instance

D_F = Quantity(1.0, METRES)


def stub(i, cbba, frozen, d_round=20, spacing=20):
    """The controller attributes the monitor reads; no simulator."""
    return SimpleNamespace(robot_id=i, alive=True, cbba=cbba, frozen=frozen, heard=set(), k0=0, spacing=spacing,
                           d_round=d_round)


def setup(spec):
    """spec: robot -> [(frontier id, x, y, bid)]. Round 1 starts on every robot."""
    cs = []
    for i, fl in spec.items():
        cb = Cbba(i, D_F)
        fr = [frontier(fid, x, y) for fid, x, y, _ in fl]
        cb.set_bids({FrontierKey(i, fid): Quantity(b, REWARD) for fid, _, _, b in fl})
        cb.set_tasks((), fr)
        cs.append(stub(i, cb, {f.id: f.centroid for f in fr}))
    return cs


def deliver(cs, pairs, tables):
    """One exchange: tables[j] is delivered to i for each (j, i)."""
    for c in cs:
        c.heard = set()
    for j, i in pairs:
        cs[i].cbba.on_cbba_message(tables[j])
        cs[i].heard.add((j, tables[j].round))


def all_pairs(cs):
    live = [c.robot_id for c in cs if c.alive]
    return [(j, i) for j in live for i in live if i != j]


def finish_round(mon, cs, k_from, k_to=20):
    """Exchanges k_from .. k_to with every message lost; returns the round record's payload."""
    out = []
    for k in range(k_from, k_to + 1):
        deliver(cs, [], {})
        out += mon.check(cs, k)
    (rec,) = out
    return rec["payload"]


def test_r5_103_stale_table_after_a_release_is_not_agreement():
    cs = setup({0: [("a", 5.0, 5.0, 1.0)], 1: [("b", 5.2, 5.0, 2.0)]})
    mon = RoundMonitor()
    mon.check(cs, 0)
    t0 = [c.cbba.message() for c in cs]  # sent at k = 0: each robot holds its own task
    deliver(cs, [(1, 0), (0, 1)], t0)
    assert mon.check(cs, 1) == [] and cs[0].cbba.current_award() is None  # 0 is out-bid by 1 and releases a
    before = [c.cbba.message() for c in cs]
    deliver(cs, [(1, 0), (0, 1)], t0)  # the k = 0 tables again, two steps old
    # the R5-103 check accepts exchange 2: no replica changed and every robot heard a round-1 table from its peer
    assert [c.cbba.message() for c in cs] == before and all(c.heard == {(1 - c.robot_id, 1)} for c in cs)
    assert mon.check(cs, 2) == []
    deliver(cs, [(0, 1)], {0: cs[0].cbba.message()})  # the release reaches robot 1
    mon.check(cs, 3)
    p = finish_round(mon, cs, 4)
    assert p["converged"] and p["exchanges"] == 3 and p["self_check"] is True and not p["flagged"]
    assert p["writer_connected"] and not p["truncated"] and len(p["digests"]) == 20
    assert len({d for _, d in p["digests"][1]}) == 2 and len({d for _, d in p["digests"][2]}) == 1
    assert p["awards"] == [None, [1, 1, "b", 5.2, 5.0]] and p["count2"] == 0


def test_lossy_round_that_agrees_converges():
    cs = setup({0: [("a", 0.0, 0.0, 1.0)], 1: [("b", 20.0, 0.0, 1.0)], 2: [("c", 0.0, 20.0, 1.0)]})
    mon = RoundMonitor()
    mon.check(cs, 0)
    deliver(cs, [], {})  # exchange 1: every message lost
    mon.check(cs, 1)
    deliver(cs, [(1, 0), (2, 0), (0, 1), (0, 2)], [c.cbba.message() for c in cs])
    mon.check(cs, 2)
    deliver(cs, [(0, 1), (0, 2)], [c.cbba.message() for c in cs])  # 4 of 6 directed messages lost
    assert cs[1].heard == {(0, 1)}  # robot 1 never heard robot 2: the R5-103 relaxation would not fire
    mon.check(cs, 3)
    p = finish_round(mon, cs, 4)
    assert p["converged"] and p["exchanges"] == 3 and p["self_check"] is True and p["writer_connected"]


def harness_round(robots, frozen, mon, r_idx, spacing, step):
    """Drive round r_idx + 1 of the monitor over its `spacing` exchanges (D_round = spacing); `step(x, cs)` performs
    exchange x."""
    cs = [stub(i, r, frozen[i], d_round=spacing, spacing=spacing) for i, r in enumerate(robots)]
    out = []
    for x in range(1, spacing + 1):
        for c in cs:
            c.heard = set()
        step(x, cs)
        out += mon.check(cs, spacing * r_idx + x)
    (rec,) = out
    return rec["payload"]


def start_round(rng, robots, doubles, content):
    shift = (NORM["w_max"] * NORM["d_q"] + NORM["eps_b"]).value
    frozen = []
    for i, (r, m) in enumerate(zip(robots, doubles)):
        m.pose = (rng.uniform(0, 30), rng.uniform(0, 30))
        bids = analytic_bids(m, i, W0, **NORM)
        bids.update({t: Quantity(shift + rng.uniform(-1, 1), REWARD) for t in content if rng.random() < 0.7})
        r.set_bids(bids)
        fl = m.get_frontiers()
        r.set_tasks(content, fl)
        frozen.append({f.id: f.centroid for f in fl})
    return frozen


@pytest.mark.parametrize("d_f", [Quantity(1.5, METRES), Quantity(4.0, METRES)])
def test_c2_self_check_on_the_lossy_harness(d_f):
    """CL-17 harness instances, each directed message sent with probability 0.5 and delayed 0 to 2 exchanges, 60
    exchanges per round. Agreement is absorbing on every converged round (C.2); no round here is flagged."""
    payloads = []
    for seed in range(40):
        rng = random.Random(seed)
        n, doubles, edges = instance(rng)
        robots = [Cbba(i, d_f) for i in range(n)]
        content = [f"verify-{c}" for c in range(rng.randint(0, 3))]
        mon = RoundMonitor()
        directed = [(a, b) for a, b in edges] + [(b, a) for a, b in edges]
        for r_idx in range(3):
            frozen = start_round(rng, robots, doubles, content)
            lrng, queue = random.Random(10_000 + seed * 7 + r_idx), collections.defaultdict(list)

            def step(x, cs):
                for a, b in directed:
                    if lrng.random() < 0.5:
                        queue[x + lrng.randint(0, 2)].append((a, b, robots[a].message()))
                for a, b, msg in queue.pop(x, []):
                    robots[b].on_cbba_message(msg)
                    cs[b].heard.add((a, msg.round))

            payloads.append(harness_round(robots, frozen, mon, r_idx, 60, step))
    c = round_counts(payloads)
    print(f"\nd_f={d_f.value} lossy harness: {c}")
    assert c["rounds"] == 120 and c["flagged"] == 0 and c["converged"] > 0
    assert c["self_check_failures"] == 0 and all(p["self_check"] is True for p in payloads if p["converged"])
    assert c["count2"] == 0  # implied by agreement and a correct rule 3 release (amendment E, R5-120)


@pytest.mark.parametrize("dies", [True, False])
def test_failed_decide_after_the_convergence_exchange_flags_the_round(dies):
    """R5-115 (ROLE5 probe R8-DECIDE): agreement at x, then robot 0 dies (or not) and robot 1 receives the quorum
    DECIDE "0 failed". The live replicas stop agreeing; the round is flagged, not an implementation finding."""
    cs = setup({0: [("a", 5.0, 5.0, 3.0)], 1: [("b", 5.2, 5.0, 2.0)], 2: [("c", 20.0, 20.0, 1.0)]})
    mon = RoundMonitor()
    mon.check(cs, 0)
    for k in (1, 2, 3):
        deliver(cs, all_pairs(cs), [c.cbba.message() for c in cs])
        mon.check(cs, k)
    cs[0].alive = not dies
    cs[1].cbba.on_failed(0)
    deliver(cs, [], {})
    mon.check(cs, 4)
    p = finish_round(mon, cs, 5)
    assert p["converged"] and p["exchanges"] <= 3 and p["flagged"] and p["self_check"] is None
    assert len({d for _, d in p["digests"][3]}) > 1  # agreement broken after x: a violation if it were unflagged
    assert round_counts([p]) == {"rounds": 1, "flagged": 1, "converged": 0, "count1a": 0, "count1b": 0,
                                 "count2": 0, "self_check_failures": 0}


def test_c3_one_exchange_shift_on_the_lossless_harness():
    """C.3: lossless delivery at the next exchange on a connected graph. The old criterion fires at the first
    exchange that changes no replica; B gives one exchange less, or 1 when the replicas agree at x = 0."""
    shifts, zero = collections.Counter(), 0
    for seed in SEEDS:
        rng = random.Random(seed)
        n, doubles, edges = instance(rng)
        robots = [Cbba(i, Quantity(1.5, METRES)) for i in range(n)]
        content = [f"verify-{c}" for c in range(rng.randint(0, 3))]
        mon = RoundMonitor()
        for r_idx in range(3):
            frozen = start_round(rng, robots, doubles, content)
            old = []

            def step(x, cs):
                before = [r.message() for r in robots]
                for a, b in edges:
                    robots[b].on_cbba_message(before[a])
                    robots[a].on_cbba_message(before[b])
                    cs[b].heard.add((a, before[a].round))
                    cs[a].heard.add((b, before[b].round))
                if not old and [r.message() for r in robots] == before:
                    old.append(x)

            p = harness_round(robots, frozen, mon, r_idx, 40, step)
            assert old and p["converged"]
            shifts[old[0] - p["exchanges"]] += 1
            zero += old[0] == 1
            assert p["exchanges"] == max(1, old[0] - 1) and p["self_check"] is True
    print(f"\nlossless harness: shift old - new {dict(shifts)}, rounds agreeing at x = 0: {zero}")
    assert set(shifts) <= {0, 1} and shifts[0] == zero


def test_c3_zero_shift_when_the_replicas_agree_at_x_0():
    """R5-117: no robot holds a frozen frontier and no robot bids on a content task, so `set_tasks` leaves every table
    equal. The old criterion fires at exchange 1 and B gives 1: the shift is 0."""
    robots = [Cbba(i, D_F) for i in range(3)]
    for r in robots:
        r.set_bids({})
        r.set_tasks(("verify-0", "verify-1"), ())
    cs = [stub(i, r, {}) for i, r in enumerate(robots)]
    mon = RoundMonitor()
    before = [r.message() for r in robots]
    deliver(cs, all_pairs(cs), before)
    assert [r.message() for r in robots] == before  # the old criterion fires at exchange 1
    mon.check(cs, 1)
    p = finish_round(mon, cs, 2)
    assert p["converged"] and p["exchanges"] == 1 and p["awards"] == [None] * 3
