"""M02 C-SLAM emulator, estimator side (P3_BRIEFS §5; SOFTWARE_INTERFACES §1, IMapProvider 1.0; TEST_PLAN CS-1).

Synthetic graphs and scripted observations; the ground truth below is test data, never an input of the estimator.
"""
import math
import re
from pathlib import Path
from types import MappingProxyType

import numpy as np
import pytest

from swarmsim import cslam
from swarmsim.channel import Message
from swarmsim.core.state import fresh, xi_hash
from swarmsim.messages import MessageError, wire_size
from swarmsim.robot import StateEstimate
from swarmsim.simulator import LoopClosure, Observation, RelativePose, invert
from swarmsim.units import COUNT, DIMENSIONLESS, METRES, STEP, Quantity, UnitError

pytestmark = pytest.mark.gate("P3")
INTERFACES = Path(__file__).resolve().parents[3] / "implementation" / "SOFTWARE_INTERFACES.md"
INF = Quantity(math.inf, DIMENSIONLESS)
S = np.diag([0.01, 0.01, 0.0025])  # synthetic factor covariance (test data)
PARAMS = {"s_kf": 2, "pose_sigma_xy": 0.1, "pose_sigma_theta": 0.05, "lc_kernel": math.inf}


# ---------------------------------------------------------------- helpers

def rp(d, cov=S):
    """RelativePose from a mean (3,) and covariance (3, 3)."""
    cov = np.asarray(cov, dtype=float)
    return RelativePose(Quantity(float(d[0]), METRES), Quantity(float(d[1]), METRES), Quantity(float(d[2]), DIMENSIONLESS),
                        Quantity(cov[:2, :2].copy(), METRES ** 2), Quantity(float(cov[2, 2]), DIMENSIONLESS),
                        Quantity(cov[:2, 2:].copy(), METRES))


def observation(i, k, odo, closures=(), range_ok=True):
    est = StateEstimate(i, float("nan"), float("nan"), float("nan"), 100.0, True, True, range_ok, True)
    z = np.zeros(0)
    return Observation(i, 0.5 * k, k, est, z, z, np.zeros(0, dtype=bool), (), odo, tuple(closures))


class Bot:
    """Drives one CSlamMap the way the M05 Core does: snapshot in, owned fields out."""

    def __init__(self, i, start, params=PARAMS):
        self.i, self.op = i, cslam.CSlamMap(params)
        self.xi = {"m": self.op.init()["m"], "x": (Quantity(float(start[0]), METRES), Quantity(float(start[1]), METRES),
                                                  Quantity(float(start[2]), DIMENSIONLESS))}
        self.k = 0

    @property
    def m(self):
        return self.xi["m"]

    def step(self, odo, closures=(), deliveries=(), range_ok=True):
        self.k += 1
        obs = observation(self.i, self.k, rp(odo[0], odo[1]) if isinstance(odo, tuple) else rp(odo), closures, range_ok)
        out = self.op.update(MappingProxyType(fresh(self.xi)), None, obs, tuple(deliveries), {})
        assert set(out) == {"m", "x"}
        self.xi.update(fresh(out))

    def send(self):
        return [Message(self.i, n, -1, p, 0.0) for n, p in enumerate(cslam.graph_payloads(self.m))]


def ang(d):
    d = np.array(d, dtype=float)
    d[..., 2] = np.vectorize(cslam.wrap)(d[..., 2])
    return d


def truth_graphs(n_robots=3, nodes=(0, 2, 4, 6), seed=1):
    rng = np.random.default_rng(seed)
    truth, graphs = {}, {}
    for j in range(n_robots):
        ys = [np.array([rng.uniform(-5, 5), rng.uniform(-5, 5), rng.uniform(-3, 3)])]
        for _ in nodes[1:]:
            ys.append(cslam.oplus(ys[-1], np.array([1.0, 0.2, 0.3 * (j + 1)]))[0])
        truth[j] = dict(zip(nodes, ys))
        graphs[j] = {"prior": ys[0], "nodes": nodes, "odom": tuple(cslam.between(a, b)[0] for a, b in zip(ys, ys[1:])),
                     "odom_cov": (S,) * (len(nodes) - 1), "lc": {}}
    for a in range(n_robots):
        for b in range(a + 1, n_robots):
            for k in nodes[1:]:
                graphs[a]["lc"][a, b, k] = (cslam.between(truth[a][k], truth[b][k])[0], S)
    init = {(j, k): truth[j][k] + rng.normal(0, 0.3, 3) for j in truth for k in nodes}
    return truth, graphs, init


# ---------------------------------------------------------------- version (§10)

def test_version_constant_matches_section_10_table():
    if not INTERFACES.exists():
        pytest.skip("design documents are not in this tree (reference container copies code/ only)")
    row = re.search(r"^\| IMapProvider \| ([0-9.]+) \|.*`IMAPPROVIDER_VERSION = \"([0-9.]+)\"`", INTERFACES.read_text(),
                    re.M)
    assert row and row.group(1) == row.group(2) == cslam.IMAPPROVIDER_VERSION == "1.2"


# ---------------------------------------------------------------- CS-1 rows (TEST_PLAN: CF, MR)

def test_cs1_consistent_graph_recovers_ground_truth_within_convergence_criterion():
    truth, graphs, init = truth_graphs()
    keys, y, _, active, _ = cslam.solve_cs1(graphs, S, INF, init)
    err = np.abs(ang(y - np.array([truth[j][k] for j, k in keys]))).max()
    print(f"CS-1 CF: max |y - truth| = {err:.3e}, criterion = {cslam.convergence_tol(y):.3e}")
    assert err <= cslam.convergence_tol(y) and len(active) == 9


def test_cs1_one_outlier_inter_robot_closure_stays_within_criterion_of_outlier_free_solution():
    _, graphs, init = truth_graphs()
    keys, clean, _, _, _ = cslam.solve_cs1(graphs, S, Quantity(9.0, DIMENSIONLESS), init)
    z, s = graphs[0]["lc"][0, 1, 4]
    graphs[0]["lc"][0, 1, 4] = (z + np.array([3.0, -2.0, 1.0]), s)
    keys2, y, _, active, _ = cslam.solve_cs1(graphs, S, Quantity(9.0, DIMENSIONLESS), init)
    err = np.abs(ang(y - clean)).max()
    print(f"CS-1 MR: max |y_outlier - y_clean| = {err:.3e}, criterion = {cslam.convergence_tol(y):.3e}")
    assert keys2 == keys and (0, 1, 4) not in active and len(active) == 8
    assert err <= cslam.convergence_tol(y)
    _, ls, _, _, _ = cslam.solve_cs1(graphs, S, INF, init)  # without the kernel the outlier does move the solution
    assert np.abs(ang(ls - clean)).max() > 1e3 * cslam.convergence_tol(ls)


def test_zero_variance_components_are_equality_constraints():
    still = np.zeros((3, 3))                       # stationary interval: no noise drawn (ISimulator 1.1)
    turn = np.diag([0.0, 0.0, 0.0025])              # turn on the spot: zero position block
    g = {0: {"prior": np.array([1.0, 2.0, 0.3]), "nodes": (0, 2, 4), "odom": (np.zeros(3), np.array([0, 0, 0.5])),
             "odom_cov": (still, turn), "lc": {}}}
    keys, y, sigma, _, _ = cslam.solve_cs1(g, S, INF)
    tol = cslam.convergence_tol(y)
    assert np.abs(y[1] - y[0]).max() <= tol and np.abs(y[2, :2] - y[0, :2]).max() <= tol
    assert np.allclose(sigma[3:6, 3:6], sigma[0:3, 0:3], atol=tol) and sigma[8, 8] > sigma[2, 2]


# ---------------------------------------------------------------- operator form, P0, II-1

def test_init_returns_only_m_and_is_robot_independent():
    a, b = cslam.CSlamMap(PARAMS).init(), cslam.CSlamMap(PARAMS).init()
    assert set(a) == {"m"} and a["m"]["v"] == 0
    xi = {f: None for f in ("identity", "seed", "x", "b", "T", "K", "H", "Theta", "Lambda", "z")}
    assert xi_hash({**xi, "m": a["m"]}) == xi_hash({**xi, "m": b["m"]})  # m is hashable by II-1 (§1.1 value types)


def test_p0_reads_raise_before_first_update_and_health_is_false():
    bot = Bot(0, (0.0, 0.0, 0.0))
    for f in (lambda m: cslam.get_pose(m), lambda m: cslam.get_transform(m, 0, 1),
              lambda m: cslam.graph_updates(m, Quantity(0, COUNT)), lambda m: cslam.derive_position(m, ())):
        with pytest.raises(RuntimeError):
            f(bot.m)
    assert cslam.is_healthy(bot.m, Quantity(0, STEP)).healthy is False


def test_keyframe_nodes_and_one_composed_odometry_factor_per_interval():
    start = np.array([3.0, -1.0, 0.4])
    o = [np.array([0.5, 0.0, 0.1]), np.array([0.4, 0.1, -0.2]), np.array([0.3, 0.0, 0.0])]
    bot = Bot(0, start)
    for d in o:
        bot.step(d)
    g = bot.m["graphs"][0]
    assert g["nodes"] == (0, 2) and len(g["odom"]) == 1
    c, s = math.cos(o[0][2]), math.sin(o[0][2])  # δ_2 = o_1 ⊕ o_2, written out (§1.1)
    assert np.allclose(g["odom"][0], [o[0][0] + c * o[1][0] - s * o[1][1], o[0][1] + s * o[1][0] + c * o[1][1],
                                      o[0][2] + o[1][2]])
    j1 = np.array([[1, 0, -s * o[1][0] - c * o[1][1]], [0, 1, c * o[1][0] - s * o[1][1]], [0, 0, 1]])
    j2 = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    assert np.allclose(g["odom_cov"][0], j1 @ S @ j1.T + j2 @ S @ j2.T)
    p = cslam.get_pose(bot.m, "own")  # k = 3: node 2 composed with δ_3 = o_3
    assert p.node == 2 and p.k == Quantity(3, STEP) and np.allclose([p.dx.value, p.dy.value, p.dtheta.value], o[2])


def test_get_pose_world_frame_and_covariance_follow_section_1_3():
    start = np.array([3.0, -1.0, 0.4])
    bot = Bot(0, start)
    for d in ([0.5, 0.0, 0.1], [0.4, 0.1, -0.2], [0.3, 0.05, 0.1]):
        bot.step(np.array(d))
    m, w = bot.m, cslam.get_pose(bot.m, "W")
    a, sa = m["est"][0]["mean"][-1], m["est"][0]["cov"][-1]
    d, sd = m["delta"], m["delta_cov"]
    c, s = math.cos(a[2]), math.sin(a[2])
    ja = np.array([[1, 0, -s * d[0] - c * d[1]], [0, 1, c * d[0] - s * d[1]], [0, 0, 1]])
    jd = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    sig = ja @ sa @ ja.T + jd @ sd @ jd.T
    assert np.allclose(w.cov.pp.value, sig[:2, :2]) and np.allclose(w.cov.ptheta.value, sig[:2, 2:])
    assert math.isclose(w.cov.thetatheta.value, sig[2, 2])
    assert w.cov.pp.unit == METRES ** 2 and w.cov.ptheta.unit == METRES and w.cov.thetatheta.unit == DIMENSIONLESS
    own = cslam.get_pose(m, "own")
    expect = cslam.oplus(start, [own.x.value, own.y.value, own.theta.value])[0]
    assert np.allclose(expect, [w.x.value, w.y.value, w.theta.value])
    assert bot.xi["x"] == (w.x, w.y, w.theta)  # x stays in F_W (§1.1)
    assert -math.pi < w.theta.value <= math.pi


def test_version_increments_by_one_only_when_the_graph_changes():
    bot = Bot(0, (0.0, 0.0, 0.0))
    vs = []
    for _ in range(5):
        bot.step(np.array([0.2, 0.0, 0.0]))
        vs.append(bot.m["v"])
    assert vs == [1, 2, 2, 3, 3]  # first update, then the keyframes at k = 2 and 4 (s_kf = 2)


def two_robots_with_closure(z_noise=np.zeros(3)):
    """Robots 0 and 1 drive in parallel; one rendezvous closure at k = 2, delivered to both (rule 3)."""
    t0, t1 = np.array([0.0, 0.0, 0.0]), np.array([0.0, 3.0, 0.0])
    b0, b1 = Bot(0, t0), Bot(1, t1 + np.array([0.3, -0.2, 0.05]))  # robot 1's start estimate is off
    step = np.array([0.5, 0.0, 0.0])
    b0.step(step), b1.step(step)
    p0, p1 = cslam.oplus(cslam.oplus(t0, step)[0], step)[0], cslam.oplus(cslam.oplus(t1, step)[0], step)[0]
    z = rp(cslam.between(p0, p1)[0] + z_noise)
    b0.step(step, [LoopClosure(1, 2, 2, z)])
    b1.step(step, [LoopClosure(0, 2, 2, invert(z))])
    return b0, b1


def test_closure_waits_for_the_peer_node_then_enters_once():
    b0, b1 = two_robots_with_closure()
    assert b0.m["active"] == () and cslam.get_transform(b0.m, 0, 0).status == "refined"
    with pytest.raises(LookupError):  # robot 1 not yet known to robot 0: the hand-back blocker
        cslam.get_transform(b0.m, 0, 1)
    b0.step(np.array([0.5, 0.0, 0.0]), deliveries=b1.send() + b1.send())  # duplicates and relays are idempotent
    assert b0.m["active"] == ((0, 1, 2),) and cslam.get_transform(b0.m, 0, 1).status == "refined"
    assert len(cslam.closures_of(b0.m["graphs"])) == 1


def test_prior_only_transform_is_the_composition_of_the_priors():
    b0, b1 = Bot(0, (1.0, 2.0, 0.3)), Bot(1, (4.0, -1.0, -0.6))
    b1.step(np.zeros(3))
    b0.step(np.zeros(3), deliveries=b1.send())
    t = cslam.get_transform(b0.m, 0, 1)
    mean, ja, jb = cslam.between(np.array([1.0, 2.0, 0.3]), np.array([4.0, -1.0, -0.6]))
    p = np.diag([0.01, 0.01, 0.0025])
    sig = ja @ p @ ja.T + jb @ p @ jb.T
    assert t.status == "prior-only" and np.allclose([t.tx.value, t.ty.value, t.phi.value], mean)
    assert np.allclose(t.cov.pp.value, sig[:2, :2]) and math.isclose(t.cov.thetatheta.value, sig[2, 2])
    assert t.v == Quantity(b0.m["v"], COUNT)


def plan_of(poses):
    return {j: (Quantity(p[0], METRES), Quantity(p[1], METRES), Quantity(p[2], DIMENSIONLESS)) for j, p in poses.items()}


def test_deployment_plan_gives_prior_only_transform_before_the_peer_graph_arrives():
    """IMapProvider 1.1 (DECISION_LOG 86 (a)): T^{ij} = T^{iW}·T^{Wj} from the plan, before j's graph reaches i."""
    poses = {0: (1.0, 2.0, 0.3), 1: (4.0, -1.0, -0.6), 2: (-3.0, 0.5, 2.0)}
    b0 = Bot(0, poses[0], {**PARAMS, "deployment_plan": plan_of(poses)})
    b0.step(np.zeros(3))
    assert set(b0.m["graphs"]) == {0}  # no peer graph has arrived
    p = np.diag([0.01, 0.01, 0.0025])
    for j in (1, 2):
        t = cslam.get_transform(b0.m, 0, j)
        mean, ja, jb = cslam.between(np.array(poses[0]), np.array(poses[j]))
        sig = ja @ p @ ja.T + jb @ p @ jb.T
        assert t.status == "prior-only" and np.allclose([t.tx.value, t.ty.value, t.phi.value], mean)
        assert np.allclose(t.cov.pp.value, sig[:2, :2]) and np.allclose(t.cov.ptheta.value, sig[:2, 2:])
        assert math.isclose(t.cov.thetatheta.value, sig[2, 2])
    with pytest.raises(LookupError):  # not in the plan, not delivered
        cslam.get_transform(b0.m, 0, 3)
    # once j's graph arrives, its own prior takes over, as in 1.0
    b1 = Bot(1, (4.5, -1.2, -0.5))
    b1.step(np.zeros(3))
    b0.step(np.zeros(3), deliveries=b1.send())
    t = cslam.get_transform(b0.m, 0, 1)
    assert t.status == "prior-only"
    assert np.allclose([t.tx.value, t.ty.value, t.phi.value], cslam.between(np.array(poses[0]), np.array([4.5, -1.2, -0.5]))[0])


def test_without_deployment_plan_m_is_unchanged_from_1_0():
    a, b = Bot(0, (1.0, 2.0, 0.3)), Bot(0, (1.0, 2.0, 0.3), {**PARAMS, "deployment_plan": None})
    a.step(np.zeros(3))
    b.step(np.zeros(3))
    xi = {f: None for f in ("identity", "seed", "x", "b", "T", "K", "H", "Theta", "Lambda", "z")}
    assert "plan" not in a.m and xi_hash({**xi, "m": a.m}) == xi_hash({**xi, "m": b.m})


def test_deployment_plan_input_is_checked():
    for bad in ({0: (1.0, 2.0, 0.3)}, {0: (Quantity(1.0, METRES), Quantity(2.0, METRES), Quantity(0.3, METRES))}):
        with pytest.raises(UnitError):
            cslam.CSlamMap({**PARAMS, "deployment_plan": bad})
    for bad in ({-1: plan_of({0: (0.0, 0.0, 0.0)})[0]}, plan_of({0: (math.nan, 0.0, 0.0)})):
        with pytest.raises(ValueError):
            cslam.CSlamMap({**PARAMS, "deployment_plan": bad})


def test_graph_updates_lists_exactly_the_moved_nodes():
    b0, b1 = two_robots_with_closure()
    v_before = Quantity(b0.m["v"], COUNT)
    before = fresh(b0.m["est"][0])
    b0.step(np.array([0.5, 0.0, 0.0]), deliveries=b1.send())
    u = cslam.graph_updates(b0.m, v_before)
    assert u.complete and u.v == Quantity(b0.m["v"], COUNT) and 1 in u.transforms
    assert set(u.nodes) >= {(1, 0), (1, 2)}  # robot 1 is new to robot 0
    after = b0.m["est"][0]
    for n, k in enumerate(b0.m["graphs"][0]["nodes"]):
        same = n < len(before["mean"]) and np.array_equal(before["mean"][n], after["mean"][n]) \
            and np.array_equal(before["cov"][n], after["cov"][n])
        assert ((0, k) in u.nodes) == (not same)
    assert cslam.graph_updates(b0.m, u.v) == cslam.GraphUpdates(u.v, (), (), True)
    with pytest.raises(UnitError):
        cslam.graph_updates(b0.m, 0)


def test_relayed_graphs_reach_a_robot_out_of_contact():
    b0, b1, b2 = Bot(0, (0.0, 0.0, 0.0)), Bot(1, (1.0, 0.0, 0.0)), Bot(2, (2.0, 0.0, 0.0))
    b0.step(np.zeros(3)), b2.step(np.zeros(3))
    b1.step(np.zeros(3), deliveries=b0.send())
    b2.step(np.zeros(3), deliveries=b1.send())  # 0 → 1 → 2
    assert sorted(b2.m["graphs"]) == [0, 1, 2]
    assert np.array_equal(b2.m["graphs"][0]["prior"], b0.m["graphs"][0]["prior"])


def test_is_healthy_conditions():
    bot = Bot(0, (0.0, 0.0, 0.0))
    bot.step(np.zeros(3))
    h = cslam.is_healthy(bot.m, Quantity(1, STEP))
    assert h.healthy and h.cov_ok and h.k_last == Quantity(1, STEP) and h.v == Quantity(1, COUNT)
    assert not cslam.is_healthy(bot.m, Quantity(2, STEP)).healthy  # the last update did not ingest k = 2
    bot.step(np.zeros(3), range_ok=False)
    assert not cslam.is_healthy(bot.m, Quantity(2, STEP)).healthy
    bad = fresh(bot.m)
    bad["est"][0]["cov"][0][0, 0] = -1.0
    assert not cslam.is_healthy(bad, Quantity(2, STEP)).cov_ok
    b0, _ = two_robots_with_closure()
    assert cslam.is_healthy(b0.m, Quantity(2, STEP)).since_closure == {1: Quantity(0, STEP)}


def test_out_of_order_steps_and_off_keyframe_closures_are_refused():
    bot = Bot(0, (0.0, 0.0, 0.0))
    bot.step(np.zeros(3))
    with pytest.raises(ValueError):
        bot.op.update(MappingProxyType(fresh(bot.xi)), None, observation(0, 5, rp(np.zeros(3))), (), {})
    with pytest.raises(ValueError):
        bot.op.update(MappingProxyType(fresh(bot.xi)), None,
                      observation(0, 2, rp(np.zeros(3)), [LoopClosure(1, 1, 1, rp(np.zeros(3)))]), (), {})


def test_payload_is_a_registered_map_channel_schema_with_checks():
    b0, _ = two_robots_with_closure()
    (p,) = cslam.graph_payloads(b0.m)
    assert cslam.PoseGraph.from_wire(p.to_wire()) == p and p.CHANNEL == "map" and wire_size(p) > 0
    Message(0, 0, -1, p, 0.0)  # accepted by the D17 registry
    with pytest.raises(MessageError):
        cslam.PoseGraph(0, (0.0, 0.0, 0.0), (1,), (), ())
    with pytest.raises(MessageError):
        cslam.PoseGraph(0, (0.0, 0.0, 0.0), (0,), (), ((1, 2, 0, (0.0,) * 12),))  # origin not in the closure


def test_operator_input_units_are_checked():
    bot = Bot(0, (0.0, 0.0, 0.0))
    bad = rp(np.zeros(3))
    bad = RelativePose(Quantity(0.0, DIMENSIONLESS), bad.dy, bad.dtheta, bad.cov_xy, bad.cov_theta, bad.cov_xy_theta)
    with pytest.raises(UnitError):
        bot.op.update(MappingProxyType(fresh(bot.xi)), None, observation(0, 1, bad), (), {})
