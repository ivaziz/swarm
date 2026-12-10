"""R5-20 read audit (DECISION_LOG 73 (c); SOFTWARE_INTERFACES §1.1 read rule) and the M02 run on the simulator.

Rule: no robot-side module other than 𝕌^map reads `Observation.estimate` position or heading (x, y, theta) after
k = 0; §1.1 adds that 𝕌^map does not read them either. The flags (battery, alive, mobile, range_ok, camera_ok) stay
readable. Two checks, like the M05 write audit: a dynamic one that records every attribute read of `estimate` by each
SF-3 operator over an episode on the simulator, and a static one over the source tree (default deny), so that a
module not yet wired into the Core is covered too. Exempt from the static check: the simulator, which builds the
estimate; the P1 baseline B1, kept unchanged by DECISION_LOG 73 (c); and the P2 `StubMap`, the map-operator stub
that this M02 operator replaces.
"""
import ast
import dataclasses
import math
from pathlib import Path

import numpy as np
import pytest

from swarmsim import cslam
from swarmsim.channel import BROADCAST
from swarmsim.core import Core
from swarmsim.core.state import fresh
from swarmsim.core.stubs import StubMem, StubStrategy, pose_of, stub_operators
from swarmsim.robot import Command
from swarmsim.simulator import Outgoing, Scenario, Simulator
from swarmsim.streams import robot_seed
from swarmsim.units import COUNT, METRES, STEP, Quantity

pytestmark = [pytest.mark.gate("P3"), pytest.mark.integration]
SRC = Path(__file__).resolve().parents[2] / "src" / "swarmsim"
SEED, STEPS = 3, 60
POSITION = {"x", "y", "theta"}


class Spy:
    """Stands in for `Observation.estimate` and records (reader, attribute, k) for every read."""

    def __init__(self, real, k, log, reader):
        self._real, self._k, self._log, self._reader = real, k, log, reader

    def __getattr__(self, name):
        self._log.append((self._reader[0], name, self._k))
        return getattr(self._real, name)


class Tagged:
    """Wraps an SF-3 operator so that reads of `estimate` are attributed to it."""

    def __init__(self, name, op, reader):
        self.name, self.op, self.reader = name, op, reader

    def init(self):
        return self.op.init()

    def update(self, xi, action, obs, deliveries, earlier):
        self.reader[0] = self.name
        try:
            return self.op.update(xi, action, obs, deliveries, earlier)
        finally:
            self.reader[0] = None


class Mover(StubStrategy):
    """Drives on a curve and broadcasts its pose graphs on the map channel every step (test strategy, not M22)."""

    def __init__(self, i):
        super().__init__(Quantity(5, STEP))
        self.i = i

    def act(self, xi, z, rng):
        return Command(0.5, 0.05 * (self.i + 1))

    def communicate(self, xi):
        m = xi["m"]
        return () if m.get("k") is None else tuple(Outgoing(self.i, BROADCAST, p) for p in cslam.graph_payloads(m))


def episode(cfg, extra_ops=None):
    """Runs the Core with the M02 operator on the simulator; returns the read log and the cores."""
    params = {"s_kf": cfg["scenario.slam.s_kf"], "pose_sigma_xy": cfg["scenario.robot.pose_sigma_xy"],
              "pose_sigma_theta": cfg["scenario.robot.pose_sigma_theta"],
              "lc_kernel": math.inf}  # ISimulator 1.1 draws no outlier closures, so no closure is truncated
    log, reader = [], [None]

    def ops():
        o = {**stub_operators(), "map": cslam.CSlamMap(params), **(extra_ops or {})}
        return {n: Tagged(n, op, reader) for n, op in o.items()}

    sim = Simulator(cfg)
    res = sim.reset(SEED, Scenario("train", 0))
    cores = [Core(i, robot_seed(SEED, i), pose_of(res.observations[i].estimate), ops, lambda i=i: Mover(i))
             for i in sim.robot_ids]

    for _ in range(STEPS):
        acts = {c.identity: c.act() for c in cores}
        res = sim.step({i: a.u for i, a in acts.items()}, [m for a in acts.values() for m in a.c])

        for c in cores:
            o = res.observations[c.identity]
            c.update(dataclasses.replace(o, estimate=Spy(o.estimate, o.k, log, reader)), res.deliveries[c.identity])
            check_step(c, o.k)
    return log, cores


def check_step(core, k):
    m = core.xi.snapshot()["m"]
    assert cslam.is_healthy(m, Quantity(k, STEP)).healthy
    w = cslam.get_pose(m, "W")
    assert core.xi.snapshot()["x"] == (w.x, w.y, w.theta)


def violations(log):
    return sorted({(r, a) for r, a, k in log if a in POSITION and k >= 1})


def test_dynamic_read_audit_no_module_reads_estimate_position_or_heading(eng_config):
    log, cores = episode(eng_config)
    assert violations(log) == []
    assert ("map", "range_ok") in {(r, a) for r, a, _ in log}  # the spy sees reads: flags are read by 𝕌^map only
    m = cores[0].xi.snapshot()["m"]
    assert len(m["graphs"]) == 3 and m["active"], "peers' graphs and closures must reach robot 0 in this run"


class ReadsEstimate(StubMem):
    def update(self, xi, action, obs, deliveries, earlier):
        _ = obs.estimate.x
        return super().update(xi, action, obs, deliveries, earlier)


def test_dynamic_read_audit_detects_a_module_that_reads_estimate(eng_config):
    log, _ = episode(eng_config, {"mem": ReadsEstimate()})
    assert violations(log) == [("mem", "x")]


# B2/B3 (row 7a): `_start` reads the estimate once, at k = 0 only (ξ_{i,0} x), which the read rule permits.
ALLOWED = {"simulator.py", "baselines/b1.py", "core/stubs.py:StubMap.update", "baselines/b2.py:B2Controller._start"}


FLAGS = {"battery", "alive", "mobile", "range_ok", "camera_ok"}


def static_reads(src=SRC):
    """Every `.estimate` access in the source tree, as 'file:Class.method', except a direct read of one flag
    (`….estimate.range_ok`). Passing the whole estimate on counts, because the callee could read the position."""
    found = set()
    for path in sorted(src.rglob("*.py")):
        rel = path.relative_to(src).as_posix()
        tree = ast.parse(path.read_text())
        scopes, flag_reads = {}, set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
                for child in ast.walk(node):
                    scopes.setdefault(id(child), []).append(node.name)
            if isinstance(node, ast.Attribute) and node.attr in FLAGS and isinstance(node.value, ast.Attribute):
                flag_reads.add(id(node.value))
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr == "estimate" and id(node) not in flag_reads:
                found.add(f"{rel}:{'.'.join(scopes.get(id(node), []))}")
    return found


def test_static_read_audit_only_allowed_places_touch_estimate():
    bad = {f for f in static_reads() if f.split(":")[0] not in ALLOWED and f not in ALLOWED}
    assert bad == set()


def test_static_read_audit_detects_a_new_reader(tmp_path):
    (tmp_path / "newmod.py").write_text("def f(obs):\n    return obs.estimate.x\n\n\ndef g(obs):\n    return obs.estimate.range_ok\n")
    assert static_reads(tmp_path) == {"newmod.py:f"}


# Plan-use rule (DECISION_LOG 92 (a); SOFTWARE_INTERFACES §1.1): robot-side code reads the deployment plan only as
# plan[j] in get_transform's prior-only branch, never as a robot's own start pose. Same default-deny, syntactic style
# as above (R5-69 widened it). A plan expression is: an attribute, name or string constant called plan or
# deployment_plan (so getattr(x, "plan") and m["plan"] count), a subscript or a .get call keyed by one, and any local
# name assigned from a plan expression in the same file. Every touch of a plan expression is a place; a subscript or a
# .get(...) on one is an indexed read, and iteration over one (for, .items(), .values(), .keys()) is a read with index
# "*". Limit: it is syntactic. A plan reached through a computed string (vars, __dict__, getattr with a non-constant
# name), through an alias held in an attribute or a container, or through a function's return value is not seen. Nor,
# starting in an allowed function, are four forms (R5-73): a tuple-unpacking alias (p, _ = m["plan"], 0), the plan
# passed to a helper whose parameter has another name, m["plan"].__getitem__(i), and an index renamed (j = i; m["plan"][j] passes the
# by-name index check). The
# simulator, which builds the plan, is exempt; a harness that passes the plan to the factory must be added to
# PLAN_ALLOWED by name.
PLAN_NAMES = {"plan", "deployment_plan"}
PLAN_ALLOWED = {"simulator.py", "cslam.py:CSlamMap.__init__", "cslam.py:CSlamMap.from_config", "cslam.py:CSlamMap.update",
                "cslam.py:get_transform"}
PLAN_INDEX = ("cslam.py:get_transform", "j")  # the one place a plan entry is read, and its index
PLAN_COPIES = {("cslam.py:CSlamMap.__init__", "*"), ("cslam.py:CSlamMap.update", "*")}  # checking and copying the plan


def plan_uses(src=SRC):
    """(places that touch a plan, reads of a plan as (place, index source or "*" for iteration))."""
    places, reads = set(), set()
    for path in sorted(src.rglob("*.py")):
        rel = path.relative_to(src).as_posix()
        tree = ast.parse(path.read_text())
        scopes = {}
        for node in ast.walk(tree):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
                for child in ast.walk(node):
                    scopes.setdefault(id(child), []).append(node.name)
        aliases = set(PLAN_NAMES)

        def is_plan(n):
            if isinstance(n, ast.Subscript):
                return is_plan(n.slice)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args:
                return is_plan(n.args[0])
            return ((isinstance(n, ast.Attribute) and n.attr in PLAN_NAMES) or (isinstance(n, ast.Name) and n.id in aliases)
                    or (isinstance(n, ast.Constant) and n.value in PLAN_NAMES))

        grown = True
        while grown:  # local aliases, to a fixed point
            new = {t.id for node in ast.walk(tree) if isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr))
                   and node.value is not None and is_plan(node.value)
                   for t in (node.targets if isinstance(node, ast.Assign) else [node.target]) if isinstance(t, ast.Name)}
            grown = not new <= aliases
            aliases |= new
        for node in ast.walk(tree):
            where = f"{rel}:{'.'.join(scopes.get(id(node), []))}"
            if is_plan(node):
                places.add(where)
            if isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Load) and is_plan(node.value):
                reads.add((where, ast.unparse(node.slice)))
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and is_plan(node.func.value):
                if node.func.attr == "get" and node.args:
                    reads.add((where, ast.unparse(node.args[0])))
                elif node.func.attr in ("items", "values", "keys"):
                    reads.add((where, "*"))
            if isinstance(node, (ast.For, ast.comprehension)) and is_plan(node.iter):
                reads.add((where, "*"))
    return places, reads


def test_static_plan_audit_only_get_transform_reads_plan_j():
    places, reads = plan_uses()
    assert {p for p in places if p.split(":")[0] not in PLAN_ALLOWED and p not in PLAN_ALLOWED} == set()
    assert reads == {PLAN_INDEX} | PLAN_COPIES


def test_static_plan_audit_detects_own_start_pose_reads(tmp_path):
    (tmp_path / "cslam.py").write_text(
        "def get_transform(m, i, j):\n    return m['plan'][i]\n\n\nclass P:\n    def act(self, xi):\n"
        "        return self.plan[xi['me']]\n")
    places, reads = plan_uses(tmp_path)
    assert places == {"cslam.py:get_transform", "cslam.py:P.act"}
    assert reads == {("cslam.py:get_transform", "i"), ("cslam.py:P.act", "xi['me']")}


def test_static_plan_audit_sees_aliases_get_names_and_iteration(tmp_path):
    """The forms R5-69 found unflagged: a local alias, .get on m and on the plan, a bare name, and iteration."""
    (tmp_path / "cslam.py").write_text(
        "def a(m, i):\n    p = m['plan']\n    return p[i]\n\n\ndef b(m, i):\n    return m.get('plan')[i]\n\n\n"
        "def c(m, i):\n    return m['plan'].get(i)\n\n\ndef d(plan, i):\n    return plan[i]\n\n\n"
        "def e(m):\n    return [q for q in m['plan'].values()]\n\n\ndef f(x):\n    return getattr(x, 'plan')\n")
    places, reads = plan_uses(tmp_path)
    assert places == {f"cslam.py:{n}" for n in "abcdef"}
    assert reads == {("cslam.py:a", "i"), ("cslam.py:b", "i"), ("cslam.py:c", "i"), ("cslam.py:d", "i"),
                     ("cslam.py:e", "*")}


def test_m02_on_the_simulator_anchors_follow_closures_and_m_cost(eng_config):
    """Anchors formed through `get_pose` (o_rel = δ_k on node n) and re-derived after every update: a derived position
    changes only if `graph_updates` lists its node, and at least one closure moves an anchor. Reports the size of m."""
    params = {"s_kf": eng_config["scenario.slam.s_kf"], "pose_sigma_xy": eng_config["scenario.robot.pose_sigma_xy"],
              "pose_sigma_theta": eng_config["scenario.robot.pose_sigma_theta"], "lc_kernel": math.inf}
    sim = Simulator(eng_config)
    res = sim.reset(SEED, Scenario("train", 0))
    cores = [Core(i, robot_seed(SEED, i), pose_of(res.observations[i].estimate),
                  lambda: {**stub_operators(), "map": cslam.CSlamMap(params)}, lambda i=i: Mover(i))
             for i in sim.robot_ids]
    held, last, moved = [], {}, 0
    for _ in range(STEPS):
        acts = {c.identity: c.act() for c in cores}
        res = sim.step({i: a.u for i, a in acts.items()}, [m for a in acts.values() for m in a.c])
        for c in cores:
            c.update(res.observations[c.identity], res.deliveries[c.identity])
        m = cores[0].xi.snapshot()["m"]
        if held:
            upd = cslam.graph_updates(m, last["v"])
            now = cslam.derive_position(m, held)
            for an, d0, d1 in zip(held, last["d"], now):
                changed = not (d0.x == d1.x and d0.y == d1.y and np.array_equal(d0.cov.value, d1.cov.value))
                assert not changed or (an.robot, an.node) in upd.nodes
                moved += changed
        p = cslam.get_pose(m, "own")
        held.append(cslam.Anchor(0, p.node, p.dx, p.dy, p.offset_cov.pp))
        last = {"v": Quantity(m["v"], COUNT), "d": cslam.derive_position(m, held)}
    size = len(repr(fresh(cores[0].xi.snapshot()["m"])))
    print(f"M02 cost: repr size of m after {STEPS} steps = {size} characters, "
          f"{sum(len(g['nodes']) for g in m['graphs'].values())} nodes")
    assert moved > 0
