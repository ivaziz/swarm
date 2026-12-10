"""M03 global mapping in cslam.py (P3_BRIEFS §8; SOFTWARE_INTERFACES §1.1 to §1.3; COLLABORATIVE_SLAM CS-2; TEST_PLAN CS-2
and A19 #13, A18 #19). The map entries below are test data, not model values: §1.4 gives each a calibration method.
"""
import hashlib
import math
import struct
from types import MappingProxyType

import numpy as np
import pytest
from hypothesis import given, settings, strategies as st

from swarmsim import cslam, motion
from swarmsim.channel import BROADCAST, Message
from swarmsim.core import Core
from swarmsim.core.state import fresh
from swarmsim.core.stubs import StubStrategy, pose_of, stub_operators
from swarmsim.messages import MessageError, wire_size
from swarmsim.robot import Command, StateEstimate
from swarmsim.simulator import Observation, Outgoing, RelativePose, Scenario, Simulator
from swarmsim.streams import robot_seed
from swarmsim.units import COUNT, DIMENSIONLESS, METRES, NATS, STEP, Quantity

pytestmark = pytest.mark.gate("P3")
ELL = 1.0
MAP = {"shape": (8, 10), "cell_size": ELL, "dl_hit": 0.9, "dl_miss": -0.4, "l_0": 0.0, "l_min": -2.0, "l_max": 2.0,
       "l_free": -0.3, "l_occ": 0.3, "q_comm": 0.5, "min_frontier": 1}
PARAMS = {"s_kf": 2, "pose_sigma_xy": 0.0, "pose_sigma_theta": 0.0, "lc_kernel": math.inf, **MAP}
Z = RelativePose(Quantity(0.0, METRES), Quantity(0.0, METRES), Quantity(0.0, DIMENSIONLESS),
                 Quantity(np.zeros((2, 2)), METRES ** 2), Quantity(0.0, DIMENSIONLESS), Quantity(np.zeros((2, 1)), METRES))


class Bot:
    """Drives one CSlamMap like the M05 Core, standing still, with scripted scans (relative angle, range, hit)."""

    def __init__(self, i, start, params=PARAMS):
        self.i, self.op, self.k = i, cslam.CSlamMap(params), -1
        self.xi = {"m": self.op.init()["m"], "x": (Quantity(start[0], METRES), Quantity(start[1], METRES),
                                                  Quantity(start[2], DIMENSIONLESS))}

    @property
    def m(self):
        return self.xi["m"]

    def step(self, rays=(), deliveries=()):
        self.k += 1
        est = StateEstimate(self.i, math.nan, math.nan, math.nan, 100.0, True, True, True, True)
        a, r, h = (np.array(v, dtype=t) for v, t in zip(zip(*rays) if rays else ((), (), ()), (float, float, bool)))
        obs = Observation(self.i, 0.5 * self.k, self.k, est, a, r, h, (), Z if self.k else None)
        self.xi.update(fresh(self.op.update(MappingProxyType(fresh(self.xi)), None, obs, tuple(deliveries), {})))

    def payloads(self):
        return cslam.graph_payloads(self.m) + cslam.submap_payloads(self.m)


def msgs(sender, payloads):
    return [Message(sender, n, BROADCAST, p, 0.0) for n, p in enumerate(payloads)]


FAN = [(a, 2.6, True) for a in np.linspace(-1.0, 1.0, 7)] + [(math.pi, 2.0, False)]


def two_robots(deliveries=1):
    """Robot 1 scans and sends its graph and submap to robot 0 ``deliveries`` times."""
    b0, b1 = Bot(0, (1.5, 2.5, 0.0)), Bot(1, (6.5, 4.5, math.pi / 2))
    b0.step(FAN)
    b1.step(FAN)
    for _ in range(deliveries):
        b0.step(FAN[:3], msgs(1, b1.payloads()))
    return b0, b1


# ---------------------------------------------------------------- inverse sensor model and counts (R5-21)

def test_one_ray_adds_miss_to_passed_cells_and_hit_to_the_end_cell_once():
    b = Bot(0, (0.5, 0.5, 0.0))
    b.step([(0.0, 3.0, True)])
    f = cslam.get_fused_map(b.m)
    assert f.L.unit == NATS and f.n.unit == COUNT and f.v == Quantity(1, COUNT)
    assert f.L.value[0, :5].tolist() == [-0.4, -0.4, -0.4, 0.9, 0.0]
    assert f.n.value[0, :5].tolist() == [1, 1, 1, 1, 0] and f.n.value.sum() == 4


def test_cs2_own_submap_is_clamped_in_its_update():
    b = Bot(0, (0.5, 0.5, 0.0))
    for _ in range(6):
        b.step([(0.0, 3.0, True)])
    (s,) = cslam.get_submaps(b.m)
    assert s.L.value.max() == MAP["l_max"] and s.L.value.min() == MAP["l_min"] and s.n.value.max() == 6


# ---------------------------------------------------------------- CS-2 rows (TEST_PLAN CS-2, A18 #19, A19 #13)

def test_cs2_all_weights_zero_give_the_prior():
    b0, _ = two_robots()
    L, n = cslam._fuse(b0.m, {0: 0.0, 1: 0.0})
    assert (L == MAP["l_0"]).all() and n.sum() > 0


def test_cs2_weight_zero_removes_one_submap():
    b0, _ = two_robots()
    alone = fresh(b0.m)
    del alone["sub"][1]
    assert np.array_equal(cslam._fuse(b0.m, {0: 1.0, 1: 0.0})[0], cslam._fuse(alone)[0])
    assert not np.array_equal(cslam._fuse(b0.m)[0], cslam._fuse(alone)[0])


def test_cs2_saturated_peer_submap_cannot_push_beyond_its_clamped_value():
    """A19 #13: cell (0, 2) is a pass-through for robot 0 (−0.4) and a hit for robot 1, whose copy claims 100 × the
    log-odds. Clamped first, the peer adds at most L_max − L_0, so L_W = 2 − 0.4, not the outer clamp 2."""
    b0, b1 = Bot(0, (0.5, 0.5, 0.0)), Bot(1, (0.5, 0.5, 0.0))
    b0.step([(0.0, 3.0, True)])
    b1.step([(0.0, 1.4, True)])
    g1, sm = b1.payloads()
    raw = cslam.get_submaps(b1.m)[0].L.value
    mid = raw.shape[0] // 2  # the origin of F_1 is the centre of the middle cell
    assert raw[mid, mid + 2] == MAP["dl_hit"] and raw[mid, mid + 1] == MAP["dl_miss"]
    loud = cslam.Submap(1, sm.version + 1, sm.cells, tuple(100.0 * x for x in sm.logodds), sm.counts)
    b0.step((), msgs(1, [g1, loud]))
    L = cslam._fuse(b0.m)[0]
    assert L[0, 2] == pytest.approx(MAP["l_max"] + MAP["dl_miss"]) and L.min() >= MAP["l_min"] and L.max() <= MAP["l_max"]


@settings(max_examples=25, deadline=None)
@given(st.lists(st.integers(0, 3), min_size=1, max_size=6), st.randoms(use_true_random=False))
def test_no_double_count_under_replication_and_relay(versions, rnd):
    """Copies of robot 1's submaps (any versions, repeated, relayed through robot 2, in any order) leave L_W and n_W
    equal to the single latest copy, and n_W equals the counts of the two distinct submaps where both are read."""
    b1 = Bot(1, (6.5, 4.5, math.pi / 2))
    snaps = []
    for _ in range(4):
        b1.step(FAN)
        snaps.append(cslam.submap_payloads(b1.m)[0])
    g1 = cslam.graph_payloads(b1.m)[0]
    once, many = Bot(0, (1.5, 2.5, 0.0)), Bot(0, (1.5, 2.5, 0.0))
    once.step(FAN, msgs(1, [g1, snaps[max(versions)]]))
    batch = [(1, g1)] + [(rnd.choice((1, 2)), snaps[v]) for v in versions] + [(2, snaps[max(versions)])]
    rnd.shuffle(batch)
    many.step(FAN, [Message(s, n, BROADCAST, p, 0.0) for n, (s, p) in enumerate(batch)])
    (La, na), (Lb, nb) = cslam._fuse(once.m), cslam._fuse(many.m)
    assert np.array_equal(La, Lb) and np.array_equal(na, nb)
    own = fresh(once.m)
    del own["sub"][1]
    peer = fresh(once.m)
    del peer["sub"][0]
    assert np.array_equal(na, cslam._fuse(own)[1] + cslam._fuse(peer)[1])


# ---------------------------------------------------------------- cell classes and frontiers (R5-16, R5-17, R5-34)

def spec_id(cells):
    return hashlib.sha256(b"".join(struct.pack(">II", r, c) for r, c in sorted(cells))).hexdigest()


def test_frontiers_follow_the_written_definition():
    b0, _ = two_robots()
    L, n = cslam._fuse(b0.m)
    seen = n > 0
    free, unknown = seen & (L <= MAP["l_free"]), ~(seen & ((L <= MAP["l_free"]) | (L >= MAP["l_occ"])))
    rows, cols = L.shape
    cand = {(r, c) for r in range(rows) for c in range(cols) if free[r, c] and any(
        0 <= r + dr < rows and 0 <= c + dc < cols and unknown[r + dr, c + dc] for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    clusters = []
    while cand:  # 8-connected components, by flood fill
        todo, comp = [cand.pop()], set()
        while todo:
            r, c = todo.pop()
            comp.add((r, c))
            for nb in [(r + dr, c + dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1)]:
                if nb in cand:
                    cand.remove(nb)
                    todo.append(nb)
        clusters.append(comp)
    fr = cslam.get_frontiers(b0.m)
    assert len(fr) == len(clusters) >= 2
    assert [f.id for f in fr] == sorted(spec_id(c) for c in clusters)
    by_id = {spec_id(c): c for c in clusters}
    for f in fr:
        c = by_id[f.id]
        x, y = f.centroid
        assert f.size == Quantity(len(c), COUNT) and x.unit == y.unit == METRES and f.v == Quantity(b0.m["v"], COUNT)
        assert x.value == pytest.approx(np.mean([(cc + 0.5) * ELL for _, cc in c]))
        assert y.value == pytest.approx(np.mean([(r + 0.5) * ELL for r, _ in c]))


@settings(max_examples=20, deadline=None)
@given(st.permutations(range(4)), st.permutations(range(4)))
def test_frontier_ids_deterministic_under_permutation(p, q):
    """Two robots holding the same submaps, received in different orders and from different relays, give the same
    frontier list, ids included."""
    senders = [Bot(j, (1.5 + 2 * j, 2.5 + j, 0.4 * j)) for j in (1, 2, 3, 4)]
    for s in senders:
        s.step(FAN)
    pay = [x for s in senders for x in s.payloads()]
    out = []
    for perm in (p, q):
        b = Bot(0, (1.5, 2.5, 0.0))
        order = [pay[2 * k + h] for k in perm for h in (0, 1)]
        b.step(FAN, msgs(perm[0] + 1, order))
        out.append(cslam.get_frontiers(b.m))
    assert out[0] == out[1] and out[0]


def test_min_frontier_drops_small_clusters():
    b0, _ = two_robots()
    sizes = [f.size.value for f in cslam.get_frontiers(b0.m)]
    big = fresh(b0.m)
    big["cfg"]["min_frontier"] = min(sizes) + 1
    kept = [f for f in cslam.get_frontiers(b0.m) if f.size.value > min(sizes)]
    assert cslam.get_frontiers(big) == tuple(kept) and len(kept) < len(sizes)


# ---------------------------------------------------------------- risk layer and accessibility (R5-23, R5-19, CL-18)

def test_risk_layer_u_r_l():
    b = Bot(0, (1.5, 2.5, 0.0))
    for _ in range(3):
        b.step(FAN)
    occ, free, u, r, l_ = cslam._layers(b.m)
    assert not r.any()  # CL-18
    assert (u == ~(occ | free)).all()
    assert l_[2, 1] and l_.sum() == 1  # three steps in cell (2, 1), none with a peer delivery
    for _ in range(2):  # a delivery from a peer, on any channel and with any content, counts for the step
        b.step(FAN, [Message(1, 0, BROADCAST, cslam.submap_payloads(b.m)[0], 0.0)])
    assert b.m["link_s"][2, 1] == 5 and b.m["link_d"][2, 1] == 2 and cslam._layers(b.m)[4][2, 1]
    b.step(FAN, [Message(2, 0, BROADCAST, cslam.submap_payloads(b.m)[0], 0.0)])
    assert not cslam._layers(b.m)[4][2, 1]  # 3 of 6 steps: not below q_comm · s


@settings(max_examples=25, deadline=None)
@given(st.integers(0, 79), st.integers(0, 79), st.sampled_from([0.0, 0.5, 1.0, 3.0]))
def test_accessibility_equals_motion_plan_on_the_fused_grid(ca, cb, lam):
    b0, _ = two_robots()
    f = cslam.get_fused_map(b0.m)
    L, n = f.L.value, f.n.value
    occ = (n > 0) & (L >= MAP["l_occ"])
    u = ~(occ | ((n > 0) & (L <= MAP["l_free"])))
    s, d = b0.m["link_s"], b0.m["link_d"]
    l_ = (s > 0) & (d < MAP["q_comm"] * s)
    a, b = [(Quantity((c % 10 + 0.5) * ELL, METRES), Quantity((c // 10 + 0.5) * ELL, METRES)) for c in (ca, cb)]
    lp = Quantity(lam, DIMENSIONLESS)
    got = cslam.accessibility(b0.m, a, b, lp)
    assert got.v == f.v
    p = motion.plan(occ, u, np.zeros_like(u), l_, Quantity(ELL, METRES), lp, a, b)
    assert got == cslam.Access(p.reachable, p.length, p.risk, p.risk_unknown, p.risk_narrow, p.risk_comm, f.v)


def test_link_record_enters_accessibility_only_at_a_v_change():
    """R5-95, DECISION_LOG 105 (b): steps with no scan, keyframe or map delivery leave v fixed while the link record
    changes; l(c) and `accessibility` stay those of the snapshot taken at the last v change."""
    b = Bot(0, (1.5, 2.5, 0.0), {**PARAMS, "s_kf": 100})
    b.step(FAN)  # v = 1; cell (2, 1): 1 step, no peer delivery, so l = 1 in the snapshot
    a, goal, lp = (Quantity(0.5, METRES), Quantity(2.5, METRES)), (Quantity(1.5, METRES), Quantity(2.5, METRES)), \
        Quantity(0.5, DIMENSIONLESS)
    before = cslam.accessibility(b.m, a, goal, lp)
    assert before.reachable and before.risk_comm == Quantity(ELL, METRES) and before.v == Quantity(1, COUNT)
    for _ in range(3):  # a peer delivery that is not map content: link record moves, v does not
        b.step((), [Message(1, 0, BROADCAST, cslam.submap_payloads(b.m)[0], 0.0)])
    s, d = b.m["link_s"][2, 1], b.m["link_d"][2, 1]
    assert (s, d) == (4, 3) and not d < MAP["q_comm"] * s  # the live record would now give l = 0
    assert b.m["v"] == 1 and cslam.accessibility(b.m, a, goal, lp) == before
    b.step(FAN)  # a scan moves v, and the snapshot follows the record
    after = cslam.accessibility(b.m, a, goal, lp)
    assert after.v == Quantity(2, COUNT) and after.risk_comm == Quantity(0.0, METRES)


def test_analytic_bids_run_on_m03_records():
    """R5-94: M22's `analytic_bids` reads M03's `get_frontiers` and `accessibility` records without an adapter."""
    from types import SimpleNamespace

    from swarmsim.allocation import analytic_bids
    from swarmsim.units import REWARD

    b0, _ = two_robots()
    prov = SimpleNamespace(get_pose=lambda frame: cslam.get_pose(b0.m, frame), get_frontiers=lambda: cslam.get_frontiers(b0.m),
                           accessibility=lambda a, b, lp: cslam.accessibility(b0.m, a, b, lp))
    w0 = {k: Quantity(v, REWARD) for k, v in (("ig", 1.0), ("travel", -1.0), ("risk", -0.5))}  # test data, as M22's
    bids = analytic_bids(prov, 0, w0, lambda_path=Quantity(0.5, DIMENSIONLESS), range_max=Quantity(10.0, METRES),
                         risk_max=Quantity(2.0, METRES), ig_max=Quantity(20, COUNT), w_max=Quantity(2.0, REWARD), d_q=9,
                         eps_b=Quantity(0.5, REWARD))
    assert bids and {(k.robot, k.id) for k in bids} <= {(0, f.id) for f in cslam.get_frontiers(b0.m)}


def test_reads_reuse_one_fusion_per_input_and_stay_pure():
    """R5-96: repeated reads of one m fuse once; a copy of m hits the same entry; results equal an uncached rebuild."""
    b0, _ = two_robots()
    cslam._MEMO.clear()
    calls = []
    orig = cslam._fuse
    cslam._fuse = lambda m, omega=None: calls.append(1) or orig(m, omega)
    try:
        f1, fr = cslam.get_fused_map(b0.m), cslam.get_frontiers(fresh(b0.m))
        cslam.accessibility(fresh(b0.m), *(f.centroid for f in fr[:2]), Quantity(0.5, DIMENSIONLESS))
    finally:
        cslam._fuse = orig
    assert len(calls) == 1
    L, n = cslam._fuse(b0.m)
    assert np.array_equal(f1.L.value, L) and np.array_equal(f1.n.value, n)
    f1.L.value[:] = 99.0  # the caller's copy, not the memo
    assert np.array_equal(cslam.get_fused_map(b0.m).L.value, L)


# ---------------------------------------------------------------- CS-2 geometry pins (R5-92, R5-93)

def test_cs2_rotated_peer_ray_lands_on_the_world_cells_it_crossed():
    """R5-92: robot 1 at heading π/2 casts one ray along its own +x, i.e. world +y. In robot 0's L_W the ray must
    lie on world column 6, misses on rows 3 to 5 and the hit on row 6, and touch no other cell (kills R(+θ))."""
    b0, b1 = Bot(0, (1.5, 2.5, 0.0)), Bot(1, (6.5, 3.5, math.pi / 2))
    b0.step()
    b1.step([(0.0, 3.0, True)])
    b0.step((), msgs(1, b1.payloads()))
    f = cslam.get_fused_map(b0.m)
    L, n = f.L.value, f.n.value
    assert L[3:8, 6].tolist() == [-0.4, -0.4, -0.4, 0.9, 0.0] and n[3:8, 6].tolist() == [1, 1, 1, 1, 0]
    assert n.sum() == 4


def test_cs2_start_on_a_cell_corner_reads_the_lower_index():
    """R5-93, §1.1 R5-22 (c): a start at x = 1.0 puts every world cell centre on a submap cell boundary in x. The
    lower-index rule reads the hit (own x in (2.5, 3.5]) at world column 4, not 3 (kills the floor rule)."""
    b = Bot(0, (1.0, 2.5, 0.0))
    b.step([(0.0, 2.6, True)])
    assert cslam.get_fused_map(b.m).L.value[2, :6].tolist() == [0.0, -0.4, -0.4, -0.4, 0.9, 0.0]


# ---------------------------------------------------------------- payload, P0, configuration

def test_submap_payload_schema_and_checks():
    b0, _ = two_robots()
    (p,) = [x for x in cslam.submap_payloads(b0.m) if x.origin == 0]
    assert cslam.Submap.from_wire(p.to_wire()) == p and wire_size(p) > 0
    for bad in ((0, 1, (2, 1), (0.0, 0.0), (1, 1)), (0, 1, (1,), (math.nan,), (1,)), (0, 1, (1,), (0.0,), (0,)),
                (0, 1, (1, 2), (0.0,), (1,))):
        with pytest.raises(MessageError):
            cslam.Submap(*bad)
    b = Bot(0, (1.5, 2.5, 0.0))
    b.step(FAN, msgs(1, [cslam.Submap(1, 9, (10 ** 9,), (0.5,), (1,))]))  # cell outside the grid: ignored
    assert set(b.m["sub"]) == {0}


def test_p0_missing_entries_and_bad_entries():
    with pytest.raises(RuntimeError):
        cslam.get_fused_map(Bot(0, (0.5, 0.5, 0.0)).m)
    plain = Bot(0, (0.5, 0.5, 0.0), {k: v for k, v in PARAMS.items() if k not in MAP})
    plain.step(FAN)
    with pytest.raises(RuntimeError):
        cslam.get_frontiers(plain.m)
    for bad in ({"l_free": 0.0}, {"l_occ": 3.0}, {"dl_miss": 0.1}, {"q_comm": 1.5}, {"min_frontier": 0}):
        with pytest.raises(ValueError):
            cslam.CSlamMap({**PARAMS, **bad})
    with pytest.raises(KeyError):  # all map entries or none
        cslam.CSlamMap({k: v for k, v in PARAMS.items() if k != "q_comm"})


# ---------------------------------------------------------------- on the simulator

class Mover(StubStrategy):
    def __init__(self, i):
        super().__init__(Quantity(5, STEP))
        self.i = i

    def act(self, xi, z, rng):
        return Command(0.5, 0.05 * (self.i + 1))

    def communicate(self, xi):
        m = xi["m"]
        if m.get("k") is None:
            return ()
        return tuple(Outgoing(self.i, BROADCAST, p) for p in cslam.graph_payloads(m) + cslam.submap_payloads(m))


def test_m03_on_the_simulator(eng_config):
    """Three robots exchange graphs and submaps for 30 steps; prints the agreement of the fused classes with the
    ground-truth occupancy (test-side read of the simulator map, never an estimator input)."""
    g = eng_config
    params = {"s_kf": g["scenario.slam.s_kf"], "pose_sigma_xy": g["scenario.robot.pose_sigma_xy"],
              "pose_sigma_theta": g["scenario.robot.pose_sigma_theta"], "lc_kernel": math.inf,
              **MAP, "shape": (g["scenario.map.height_cells"], g["scenario.map.width_cells"]),
              "cell_size": g["scenario.map.cell_size"]}
    sim = Simulator(g)
    res = sim.reset(3, Scenario("train", 0))
    cores = [Core(i, robot_seed(3, i), pose_of(res.observations[i].estimate),
                  lambda: {**stub_operators(), "map": cslam.CSlamMap(params)}, lambda i=i: Mover(i)) for i in sim.robot_ids]
    for _ in range(30):
        acts = {c.identity: c.act() for c in cores}
        res = sim.step({i: a.u for i, a in acts.items()}, [x for a in acts.values() for x in a.c])
        for c in cores:
            c.update(res.observations[c.identity], res.deliveries[c.identity])
    m = cores[0].xi.snapshot()["m"]
    f = cslam.get_fused_map(m)
    L, n = f.L.value, f.n.value
    assert set(m["sub"]) == {0, 1, 2} and f.v == Quantity(30, COUNT)  # one scan per update
    assert L.shape == sim.map.shape and L.min() >= MAP["l_min"] and L.max() <= MAP["l_max"]
    assert (L[n == 0] == MAP["l_0"]).all()
    occ, free = (n > 0) & (L >= MAP["l_occ"]), (n > 0) & (L <= MAP["l_free"])
    truth = sim.map.occupied
    print(f"M03 on the simulator, 30 steps, robot 0: observed {int((n > 0).sum())} cells, occupied class "
          f"{int(occ.sum())} ({int((occ & ~truth).sum())} free in truth), free class {int(free.sum())} "
          f"({int((free & truth).sum())} occupied in truth), frontiers {len(cslam.get_frontiers(m))}")
