"""M22 CBBA (L_b = 1): conflict-freedom on connected graphs, RL-4 common shift, analytic bids from an
IMapProvider 1.0 test double, unit tags, and per-component behaviour on a disconnected graph (P3_BRIEFS §4)."""
import math
from collections import deque
from types import SimpleNamespace

import pytest
from hypothesis import given, settings, strategies as st

from swarmsim.allocation import Cbba, FrontierKey, analytic_bids, shifted_bid
from swarmsim.units import COUNT, DIMENSIONLESS, METRES, REWARD, Quantity, UnitError

# Test inputs only, not model parameters: RL-4 needs some w_max, d_q, ε_b to exercise the shift.
W_MAX, D_Q, EPS_B = Quantity(2.0, REWARD), 9, Quantity(0.5, REWARD)


def R(v):
    return Quantity(float(v), REWARD)


def diameter(n, edges):
    adj = {i: set() for i in range(n)}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    worst = 0
    for s in range(n):
        dist, q = {s: 0}, deque([s])
        while q:
            u = q.popleft()
            for v in adj[u] - dist.keys():
                dist[v] = dist[u] + 1
                q.append(v)
        if len(dist) < n:
            return None
        worst = max(worst, max(dist.values()))
    return worst


def run_cbba(bids, tasks, edges, order=None, max_iter=200):
    """Synchronous message rounds over `edges` until no replica changes. bids[i]: {task: bid}. `order`, if
    given, permutes the delivery order of each robot's inbox. Returns (robots, iterations to stability)."""
    robots = [Cbba(i) for i in range(len(bids))]
    for r, b in zip(robots, bids):
        r.set_bids(b)
        r.set_tasks(tasks)
    nbrs = {i: [] for i in range(len(bids))}
    for a, b in edges:
        nbrs[a].append(b)
        nbrs[b].append(a)
    for it in range(1, max_iter + 1):
        before = [r.message() for r in robots]
        for i, r in enumerate(robots):
            inbox = [before[j] for j in nbrs[i]]
            if order is not None:
                inbox = [inbox[k] for k in order(len(inbox))]
            for m in inbox:
                r.on_cbba_message(m)
        if [r.message() for r in robots] == before:
            return robots, it
    raise AssertionError("CBBA did not stabilise")


@st.composite
def connected_instance(draw):
    n = draw(st.integers(2, 6))
    n_tasks = draw(st.integers(1, 7))
    tasks = [f"t{k}" for k in range(n_tasks)]
    # random spanning tree, then random extra edges: connected by construction
    edges = {(draw(st.integers(0, i - 1)), i) for i in range(1, n)}
    for a in range(n):
        for b in range(a + 1, n):
            if draw(st.booleans()):
                edges.add((a, b))
    # bids from a small grid so that ties occur; some robots do not bid on some tasks
    bid = st.one_of(st.none(), st.integers(1, 5).map(R))
    bids = [{t: b for t in tasks if (b := draw(bid)) is not None} for _ in range(n)]
    perm = draw(st.randoms(use_true_random=False))
    return n, tasks, sorted(edges), bids, perm


@settings(max_examples=300, deadline=None)
@given(connected_instance())
def test_random_bids_connected_graphs_no_duplicate_winners(inst):
    n, tasks, edges, bids, rnd = inst
    robots, iters = run_cbba(bids, tasks, edges, order=lambda k: rnd.sample(range(k), k))
    awards = [r.current_award() for r in robots]
    held = [a for a in awards if a is not None]
    assert len(held) == len(set(held)), f"duplicate winners: {awards}"
    # every replica agrees, and agrees with what the robots hold
    views = [r.winners() for r in robots]
    assert all(v == views[0] for v in views)
    assert all(views[0][a] == i for i, a in enumerate(awards) if a is not None)
    assert all(r.conflicts() == Quantity(0, COUNT) for r in robots)
    # stable allocation: no idle robot has a bid on an unawarded task
    free = {t for t in tasks if views[0][t] is None}
    assert not any(a is None and free & bids[i].keys() for i, a in enumerate(awards))
    # [Choi2009] bound for CBAA: within (diameter × task count) exchanges; +1 for the final no-change check
    assert iters <= diameter(n, edges) * len(tasks) + 1


def test_rl4_common_shift_is_constant_positive_and_keeps_winners():
    """TEST_PLAN RL-4 (P3, analytic bids): bid⁺ − bid = w_max d_q + ε_b for every robot and task;
    bid⁺ ≥ ε_b; CBBA winners unchanged by the shift. Negative control: a per-robot shift (A18 #3) changes them."""
    tasks = ["a", "b", "c"]
    # greedy hand solution: b→1 (4), then a→2 (−1), then c→0 (−18); a per-robot shift lifts robot 0 on a
    raw = [{"a": R(-3.0), "b": R(1.0), "c": R(-18.0)},
           {"a": R(-2.0), "b": R(4.0), "c": R(-18.0)},
           {"a": R(-1.0), "b": R(-1.5), "c": R(-2.0)}]
    shifted = [{t: shifted_bid(q, W_MAX, D_Q, EPS_B) for t, q in b.items()} for b in raw]
    for rb, sb in zip(raw, shifted):
        for t in tasks:
            assert sb[t] - rb[t] == W_MAX * D_Q + EPS_B
            assert sb[t] >= EPS_B
    edges = [(0, 1), (1, 2)]
    w_raw = run_cbba(raw, tasks, edges)[0][0].winners()
    w_shift = run_cbba(shifted, tasks, edges)[0][0].winners()
    assert w_raw == w_shift == {"a": 2, "b": 1, "c": 0}
    # per-robot shift: subtract each robot's own minimum bid, as the superseded rule did
    per_robot = [{t: q - min(b.values(), key=lambda x: x.value) for t, q in b.items()} for b in raw]
    assert run_cbba(per_robot, tasks, edges)[0][0].winners() != w_raw


def test_shift_refuses_q_outside_bound():
    with pytest.raises(ValueError):
        shifted_bid(R(18.5), W_MAX, D_Q, EPS_B)


def test_bids_and_comparisons_carry_reward_tags():
    r = Cbba(0)
    with pytest.raises(UnitError):
        r.set_bids({"a": Quantity(1.0, METRES)})
    with pytest.raises(UnitError):
        r.set_bids({"a": 1.0})
    assert Cbba(0).conflicts().unit == COUNT


def test_disconnected_components_allocate_separately_then_merge():
    """Per-component behaviour (documented in allocation.py): two components can both award task "a"; after
    they reconnect in the same round, one winner remains and the loser bids again."""
    tasks = ["a", "b"]
    bids = [{"a": R(5), "b": R(1)}, {"a": R(4), "b": R(1)}, {"a": R(6), "b": R(2)}]
    robots, _ = run_cbba(bids, tasks, [(0, 1)])  # robot 2 is isolated
    assert robots[0].current_award() == "a" and robots[2].current_award() == "a"
    for _ in range(4):  # reconnect: 0-1-2 path, a few exchanges
        msgs = [r.message() for r in robots]
        for i, j in [(0, 1), (1, 0), (1, 2), (2, 1)]:
            robots[j].on_cbba_message(msgs[i])
    awards = [r.current_award() for r in robots]
    assert awards[2] == "a" and awards.count("a") == 1 and awards[0] == "b"


def M(v):
    return Quantity(float(v), METRES)


def frontier(fid, x, y, size=10):
    """One `get_frontiers` record of IMapProvider 1.0 §1.3: id (label), centroid in F_W (METRES), size, v."""
    return SimpleNamespace(id=fid, centroid=(M(x), M(y)), size=Quantity(size, COUNT), v=Quantity(1, COUNT))


class MapDouble:
    """IMapProvider 1.0 test double, as frozen at 7f5dbe5 (SOFTWARE_INTERFACES §1.3): the operations the bids
    need, with the §1.1 unit tags, over a fixed frontier set. It has no ground-truth tap, and any other attribute
    access fails the test (E2). `blocked`: centroids with no path (reachable = 0)."""

    def __init__(self, pose=(1.0, 0.0), frontiers=None, blocked=((0.0, 5.0),)):
        self.calls, self.lambda_paths = [], []
        self.pose = pose
        self.blocked = set(blocked)
        self.frontiers = sorted(frontiers if frontiers is not None else
                                [frontier("f-near", 3, 0), frontier("f-far", 9, 0), frontier("f-wall", 0, 5, 40)],
                                key=lambda f: f.id)  # §1.3: the list is sorted by id

    def __getattr__(self, name):
        raise AssertionError(f"allocation read {name!r}, which is not an IMapProvider 1.0 operation")

    def get_pose(self, frame="own"):
        self.calls.append(("get_pose", frame))
        assert frame in ("own", "W")
        # the double's own frame coincides with F_W; only frame = W is a world position (§1.3)
        return SimpleNamespace(x=M(self.pose[0]), y=M(self.pose[1]), theta=Quantity(0.0, DIMENSIONLESS), node=7,
                               v=Quantity(1, COUNT), k=0)

    def get_frontiers(self):
        self.calls.append(("get_frontiers",))
        return list(self.frontiers)

    def accessibility(self, a, b, lambda_path):
        self.calls.append(("accessibility",))
        assert lambda_path.unit == DIMENSIONLESS and lambda_path.value >= 0  # §1.3 pre-condition
        self.lambda_paths.append(lambda_path)
        if (b[0].value, b[1].value) in self.blocked:
            return SimpleNamespace(reachable=0, v=Quantity(1, COUNT))
        length = M(math.hypot((b[0] - a[0]).value, (b[1] - a[1]).value))
        return SimpleNamespace(reachable=1, length=length, risk=M(0.1 * length.value), v=Quantity(1, COUNT))


W0 = {"ig": R(1.0), "travel": R(-1.0), "risk": R(-0.5)}
NORM = dict(lambda_path=Quantity(0.5, DIMENSIONLESS), range_max=M(10.0), risk_max=M(2.0),
            ig_max=Quantity(20, COUNT), w_max=W_MAX, d_q=D_Q, eps_b=EPS_B)


def test_analytic_bids_use_only_imapprovider_outputs():
    m = MapDouble()
    bids = analytic_bids(m, 0, W0, **NORM)
    assert {c[0] for c in m.calls} <= {"get_pose", "get_frontiers", "accessibility"}
    assert ("get_pose", "W") in m.calls  # world position from §1.3 get_pose(frame = W)
    assert m.lambda_paths and all(lp == NORM["lambda_path"] for lp in m.lambda_paths)  # IF-10
    near, far = FrontierKey(0, "f-near"), FrontierKey(0, "f-far")
    assert set(bids) == {near, far}  # unreachable frontier excluded; keys are (robot, f.id), CL-17 rule 1
    # hand values: ψ_ig = 0.5; near: d = 2 m → ψ_t = 0.2, risk 0.2 m → ψ_r = 0.1; far: d = 8 m, ψ_t 0.8, ψ_r 0.4
    shift = W_MAX * D_Q + EPS_B
    assert abs((bids[near] - shift).value - (0.5 - 0.2 - 0.05)) < 1e-12
    assert abs((bids[far] - shift).value - (0.5 - 0.8 - 0.2)) < 1e-12
    assert all(b.unit == REWARD and b >= EPS_B for b in bids.values())
    assert bids[near] > bids[far]


def test_analytic_bids_refuse_risk_normaliser_not_in_metres():
    """§1.3 gives risk(P) in METRES; a DIMENSIONLESS risk_max (the pre-freeze double) is refused."""
    with pytest.raises(UnitError):
        analytic_bids(MapDouble(), 0, W0, **{**NORM, "risk_max": Quantity(2.0, DIMENSIONLESS)})


def test_analytic_bids_refuse_mismatched_normaliser_units():
    with pytest.raises(UnitError):
        analytic_bids(MapDouble(), 0, W0, **{**NORM, "range_max": Quantity(10.0, DIMENSIONLESS)})
