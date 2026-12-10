"""CL-17 unit cases u1-u12 for M22 (DECISION_LOG 85; CL17_M22_CHECK §2; P3_BRIEFS row 6).

Frontier centroids are given directly, as frozen `get_frontiers` records. d_f, bids and coordinates are test
inputs, not model values: d_f has no value before its offline calibration (CL-17, "the gate d_f")."""
import math

import pytest

from swarmsim.allocation import Cbba, CbbaMessage, Entry, FrontierKey, in_gate
from swarmsim.units import COUNT, METRES, REWARD, Quantity, UnitError

from .test_allocation import frontier

D_F = Quantity(1.5, METRES)  # test input


def R(v):
    return Quantity(float(v), REWARD)


def K(o, f):
    return FrontierKey(o, f)


def make(spec, content=(), d_f=D_F):
    """spec[i] = (frontiers of robot i as (id, x, y, bid), {content id: bid}). Starts round 1 on every robot."""
    robots = []
    for i, (fr, cb) in enumerate(spec):
        r = Cbba(i, d_f)
        r.set_bids({**{K(i, f): R(b) for f, _, _, b in fr}, **{t: R(b) for t, b in cb.items()}})
        r.set_tasks(content, [frontier(f, x, y) for f, x, y, _ in fr])
        robots.append(r)
    return robots


def exchange(robots, edges):
    """One synchronous exchange: every robot sends its table to its neighbours. Returns True if any replica changed."""
    before = [r.message() for r in robots]
    for a, b in edges:
        robots[b].on_cbba_message(before[a])
        robots[a].on_cbba_message(before[b])
    return [r.message() for r in robots] != before


def converge(robots, edges, max_iter=100):
    for _ in range(max_iter):
        if not exchange(robots, edges):
            return
    raise AssertionError("no convergence")


def awards(robots):
    return [r.current_award() for r in robots]


ALL3 = [(0, 1), (1, 2), (0, 2)]


@pytest.mark.parametrize("bi, bj", [((5, 4), 4.5), ((3, 2), 4.5), ((4, 4), 4), ((2, 6), 6)])
def test_u1_split_at_most_one_of_three(bi, bj):
    """u1: robot 0 has two clusters within d_f of robot 1's one cluster; at most one of the three is awarded."""
    robots = make([([("a", 0.0, 0.0, bi[0]), ("b", 1.0, 0.0, bi[1])], {}), ([("c", 0.5, 0.5, bj)], {})])
    converge(robots, [(0, 1)])
    assert sum(a is not None for a in awards(robots)) == 1
    assert all(r.frontier_conflicts() == Quantity(0, COUNT) for r in robots)


@pytest.mark.parametrize("bi, bj", [(5, (4, 4.5)), (3, (2, 4.5)), (4, (4, 4))])
def test_u2_merge_at_most_one_of_three(bi, bj):
    """u2: the converse, robot 1 has two clusters within d_f of robot 0's one cluster."""
    robots = make([([("c", 0.5, 0.5, bi)], {}), ([("a", 0.0, 0.0, bj[0]), ("b", 1.0, 0.0, bj[1])], {})])
    converge(robots, [(0, 1)])
    assert sum(a is not None for a in awards(robots)) == 1


def test_u3_relay_blocks_through_middle_robot():
    """u3: line 1-2-3 (robots 0-1-2), 0 and 2 not linked; 2's award reaches 0 through 1 and blocks 0's task."""
    robots = make([([("x", 0.0, 0.0, 3)], {}), ([("m", 10.0, 0.0, 1)], {}), ([("y", 1.0, 0.0, 7)], {})])
    assert robots[0].current_award() == K(0, "x")  # before any message, 0 takes its task
    converge(robots, [(0, 1), (1, 2)])
    assert awards(robots) == [None, K(1, "m"), K(2, "y")]
    relayed = robots[0]._table[K(2, "y")]
    assert relayed == robots[2]._table[K(2, "y")]  # forwarded unchanged, carried centroid included


def test_u4_tie_goes_to_lower_robot_id_on_both_sides():
    robots = make([([("p", 0.0, 0.0, 4)], {}), ([("q", 0.3, 0.0, 4)], {})])
    converge(robots, [(0, 1)])
    assert awards(robots) == [K(0, "p"), None]
    assert robots[0].winners()[K(0, "p")] == robots[1].winners()[K(0, "p")] == 0
    assert robots[0].winners()[K(1, "q")] == robots[1].winners()[K(1, "q")] is None


def test_u5_frontier_set_change_mid_round_has_no_effect():
    fr = [frontier("a", 0.0, 0.0)]
    r = Cbba(0, D_F)
    r.set_bids({K(0, "a"): R(2)})
    r.set_tasks((), fr)
    sent = r.message()
    fr.append(frontier("b", 5.0, 0.0))  # the provider's list changes
    fr[0].centroid = (Quantity(9.0, METRES), Quantity(9.0, METRES))
    r.set_bids({K(0, "a"): R(1), K(0, "b"): R(9)})  # and the learner pushes new bids
    peer = make([([], {}), ([("z", 20.0, 0.0, 1)], {})])[1]
    r.on_cbba_message(peer.message())
    assert r.current_award() == K(0, "a")
    assert r._table[K(0, "a")] == sent.entries[0]  # same frozen centroid, bid and sequence number
    assert K(0, "b") not in r.winners()


def test_u6_rounds_are_not_mixed():
    robots = make([([("a", 0.0, 0.0, 2)], {}), ([("b", 0.5, 0.0, 5)], {})])
    old = robots[1].message()  # round 1
    for r in robots:
        r.set_tasks((), [frontier("a", 0.0, 0.0)] if r.robot == 0 else [frontier("b", 0.5, 0.0)])  # round 2
    assert K(1, "b") not in robots[0].winners()  # the start of round 2 cleared round-1 entries
    robots[0].on_cbba_message(old)  # round r - 1: ignored
    assert K(1, "b") not in robots[0].winners() and robots[0].current_award() == K(0, "a")
    robots[1].set_tasks((), [frontier("b", 0.5, 0.0)])  # robot 1 in round 3: not mixed into round 2
    robots[0].on_cbba_message(robots[1].message())
    assert K(1, "b") not in robots[0].winners()
    # a round-3 entry relayed inside a round-2 message is ignored per entry
    e3 = robots[1].message().entries[0]
    robots[0].on_cbba_message(CbbaMessage(2, 2, (e3,)))
    assert K(1, "b") not in robots[0].winners()
    # converged round 2 entries of robot 1 are cleared by robot 0's start of round 3
    robots[0].on_cbba_message(CbbaMessage(1, 2, (Entry(K(1, "b"), R(5), 1, 2, 1, (Quantity(0.5, METRES),) * 2),)))
    assert K(1, "b") in robots[0].winners()
    robots[0].set_tasks((), [frontier("a", 0.0, 0.0)])
    assert K(1, "b") not in robots[0].winners()


def test_u7_chain_phantom_award_is_withdrawn():
    """u7: chain A-B-C on the line i-o-j. o's f' conflicts with i's f and with j's g; g does not conflict with f.
    o is out-bid by j and releases f'; i receives o's later entry, sees the award withdrawn, and takes f.
    A max-bid merge would keep o's old award in i's table, and i would stay idle (the phantom blocker)."""
    i, o, j = make([([("f", 0.0, 0.0, 3)], {}),
                    ([("fp", 1.0, 0.0, 5), ("h", 30.0, 0.0, 1)], {}),
                    ([("g", 2.5, 0.0, 9)], {})])
    assert not in_gate((Quantity(0.0, METRES),) * 2, (Quantity(2.5, METRES), Quantity(0.0, METRES)), D_F)
    edges = [(0, 1), (1, 2)]
    exchange([i, o, j], edges)
    assert i.current_award() is None  # i saw o's award on f' and released f
    assert o.current_award() == K(1, "h")  # o was out-bid by g, released f' and bid again
    converge([i, o, j], edges)
    assert i.winners()[K(1, "fp")] is None and i._table[K(1, "fp")].s == o._table[K(1, "fp")].s
    assert awards([i, o, j]) == [K(0, "f"), K(1, "h"), K(2, "g")]


def test_u8_reconnection_leaves_at_most_one_award_per_conflicting_pair():
    spec = [([("a", 0.0, 0.0, 4), ("a2", 20.0, 0.0, 1)], {}),
            ([("b", 0.5, 0.0, 6), ("b2", 40.0, 0.0, 1)], {}),
            ([("c", 1.0, 0.0, 5), ("c2", 60.0, 0.0, 2)], {})]
    robots = make(spec)
    converge(robots, [(0, 1)])  # components {0, 1} and {2}
    assert awards(robots) == [K(0, "a2"), K(1, "b"), K(2, "c")]  # b and c conflict, held in two components
    s2 = robots[2]._seq
    converge(robots, ALL3)  # the link returns
    held = {r.robot: r._table[r.current_award()] for r in robots if isinstance(r.current_award(), FrontierKey)}
    for x in held.values():
        for y in held.values():
            assert x is y or not in_gate(x.c, y.c, D_F)
    assert robots[2].current_award() == K(2, "c2") and robots[2]._seq > s2  # outbid robot released and bid again
    assert all(r.frontier_conflicts() == Quantity(0, COUNT) for r in robots)


def _line_ijo():
    # robots: i = 0, j = 1, o = 2 on the line i-j-o; o's task blocks i's
    return make([([("f", 0.0, 0.0, 3)], {}), ([("k", 50.0, 0.0, 1)], {}), ([("q", 0.5, 0.0, 8)], {})])


def test_u9a_failed_originator_filter():
    i, j, o = robots = _line_ijo()
    edges = [(0, 1), (1, 2)]
    converge(robots, edges)
    assert i.current_award() is None
    i.on_failed(2)  # i's DECIDE comes first; o stops sending, j keeps relaying o's entries
    assert i.current_award() == K(0, "f") and K(2, "q") not in i.winners()
    for _ in range(3):
        exchange([i, j], [(0, 1)])
    assert i.current_award() == K(0, "f") and K(2, "q") not in i.winners()
    j.on_failed(2)  # j's DECIDE later
    exchange([i, j], [(0, 1)])
    assert i.current_award() == K(0, "f") and K(2, "q") not in i.winners()
    # a heartbeat from o lifts the filter: o's award re-enters and blocks i's task again
    i.on_alive(2)
    j.on_alive(2)
    converge(robots, edges)
    assert i.current_award() is None and i.winners()[K(2, "q")] == 2


def test_u9c_filter_lifts_at_next_round():
    """R5-56: the rule 7 filter also lifts at k_{r+1}. o recovers, but no heartbeat or "recovered" DECIDE reaches
    i (o is two hops away); once every robot starts round r + 1, o's round r + 1 entry is accepted and blocks i."""
    i, j, o = robots = _line_ijo()
    edges = [(0, 1), (1, 2)]
    converge(robots, edges)
    i.on_failed(2)
    j.on_failed(2)
    converge(robots, edges)
    assert i.current_award() == K(0, "f") and K(2, "q") not in i.winners()
    for r, fr in zip(robots, ([frontier("f", 0.0, 0.0)], [frontier("k", 50.0, 0.0)], [frontier("q", 0.5, 0.0)])):
        r.set_tasks((), fr)  # k_{r+1}, no on_alive
    converge(robots, edges)
    assert i.winners()[K(2, "q")] == 2 and i.current_award() is None


def test_u9b_commloss_award_stays_until_next_round():
    """IAllocator has no T_hold input, so the test cannot inject a T_hold event: silent exchanges (o sends
    nothing) stand for T_hold elapsing at i and at j. Under CommLoss nothing is dropped before k_{r+1} (rule 7)."""
    i, j, o = robots = _line_ijo()
    converge(robots, [(0, 1), (1, 2)])
    for _ in range(10):  # o silent
        exchange([i, j], [(0, 1)])
    assert i.current_award() is None and i.winners()[K(2, "q")] == 2
    for r, fr in zip((i, j), ([frontier("f", 0.0, 0.0)], [frontier("k", 50.0, 0.0)])):
        r.set_tasks((), fr)  # k_{r+1}
    assert K(2, "q") not in i.winners() and i.current_award() == K(0, "f")


def test_u10_gate_boundary():
    d = D_F.value
    for x, blocked in ((d, True), (math.nextafter(d, math.inf), False)):
        robots = make([([("a", 0.0, 0.0, 1)], {}), ([("b", x, 0.0, 9)], {})])
        converge(robots, [(0, 1)])
        assert (robots[0].current_award() is None) is blocked
        # symmetry: the gate gives the same answer from either side
        c0, c1 = robots[0]._table[K(0, "a")].c, robots[1]._table[K(1, "b")].c
        assert in_gate(c0, c1, D_F) == in_gate(c1, c0, D_F) == blocked


def test_u10_gate_refuses_untagged_centroids():
    with pytest.raises(UnitError):
        in_gate((Quantity(0.0, METRES),) * 2, (Quantity(0.0, REWARD),) * 2, D_F)
    # R5-59: only the y components are mistagged
    with pytest.raises(UnitError):
        in_gate((Quantity(0.0, METRES), R(0)), (Quantity(1.0, METRES), R(0)), D_F)


def test_u11_winner_is_originator():
    robots = make([([("a", 0.0, 0.0, 2)], {}), ([("b", 5.0, 0.0, 3)], {"t": 1}), ([], {"t": 2})], content=("t",))
    converge(robots, ALL3)
    for r in robots:
        for k, w in r.winners().items():
            if isinstance(k, FrontierKey):
                assert w in (k.robot, None)
    # an incoming entry for (1, b) that names robot 2 as winner is rejected, even with a newer sequence number
    bad = Entry(K(1, "b"), R(99), 2, 1, 50, (Quantity(5.0, METRES), Quantity(0.0, METRES)))
    before = robots[0]._table[K(1, "b")]
    robots[0].on_cbba_message(CbbaMessage(2, 1, (bad,)))
    assert robots[0]._table[K(1, "b")] == before
    # and nobody writes another robot's entry for it: robot 1's own entry ignores relayed copies
    robots[1].on_cbba_message(CbbaMessage(0, 1, (replace_s(before, 99, None),)))
    assert robots[1]._table[K(1, "b")] == before


def replace_s(e, s, winner):
    return Entry(e.key, None if winner is None else e.bid, winner, e.r, s, e.c)


def test_u12_mixed_bundle():
    """u12: i (0) holds frontier fa and is out-bid by robot 2's fb; it releases fa and bids on content t held
    by j (1) with a lower bid; j is out-bid on t, releases it and bids on its own frontier fj."""
    robots = make([([("fa", 0.0, 0.0, 6)], {"t": 4}),
                   ([("fj", 20.0, 0.0, 2)], {"t": 3}),
                   ([("fb", 0.5, 0.0, 8)], {})], content=("t",))
    assert awards(robots) == [K(0, "fa"), "t", K(2, "fb")]
    converge(robots, ALL3)
    assert awards(robots) == ["t", K(1, "fj"), K(2, "fb")]
    held = [a for a in awards(robots) if a is not None]
    assert len(held) == len(set(held))  # count (5) = 0
    assert all(r.frontier_conflicts() == Quantity(0, COUNT) for r in robots)  # count (2) = 0


def test_d_f_required_with_frontiers_and_tagged():
    r = Cbba(0)
    r.set_bids({K(0, "a"): R(1)})
    with pytest.raises(ValueError):
        r.set_tasks((), [frontier("a", 0.0, 0.0)])
    with pytest.raises(UnitError):
        Cbba(0, Quantity(1.0, REWARD))
