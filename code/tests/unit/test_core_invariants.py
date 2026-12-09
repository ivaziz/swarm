"""M05 key test "Invariant properties" (MODULE_IMPLEMENTATION_PLAN; INDEPENDENT_INTELLIGENCE II-1, (I1)-(I3); SF-3).

Property tests draw cases from a seeded generator (no hypothesis: the ros-floor CI job installs only pytest).
"""
import ast
from pathlib import Path

import numpy as np
import pytest

from swarmsim.channel import Message
from swarmsim.core import FIELDS, II1_EXCLUDED, OWNER, SF3_ORDER, Core, InvariantViolation
from swarmsim.core.stubs import StubStrategy, pose_of, stub_operators
from swarmsim.messages import MapDelta
from swarmsim.robot import StateEstimate
from swarmsim.simulator import Observation
from swarmsim.units import COUNT, STEP, Quantity, UnitError

pytestmark = pytest.mark.gate("P2")
SRC = Path(__file__).resolve().parents[2] / "src" / "swarmsim"


def obs(i=0, x=1.0, hits=(True, False)):
    est = StateEstimate(i, x, 2.0, 0.1, 100.0, True, True, True, True)
    return Observation(i, 0.0, 0, est, np.zeros(len(hits)), np.zeros(len(hits)), np.array(hits), ())


def strategy(n=3):
    return lambda: StubStrategy(Quantity(n, STEP))


def core(i, seed=7, x=1.0, **kw):
    return Core(i, seed, pose_of(obs(i, x).estimate), stub_operators, kw.pop("strat", strategy()), **kw)


def msg(sender, seq):
    return Message(sender, seq, -1, MapDelta((), (), False), 0.0)


def run(c, steps, deliveries=()):
    for _ in range(steps):
        c.act()
        c.update(obs(c.identity), deliveries)


# ---- II-1: identical initialisation except identity, pose and seed ----

def test_initial_hash_equal_except_identity_pose_seed():
    cores = [core(i, seed=100 + i, x=float(i)) for i in range(3)]
    assert len({c.digest(II1_EXCLUDED) for c in cores}) == 1
    assert len({c.digest() for c in cores}) == 3


@pytest.mark.parametrize("field", II1_EXCLUDED)
def test_each_excluded_field_alone_changes_the_full_hash(field):
    a = core(0)
    b = core(1 if field == "identity" else 0, seed=8 if field == "seed" else 7, x=5.0 if field == "x" else 1.0)
    assert a.digest() != b.digest() and a.digest(II1_EXCLUDED) == b.digest(II1_EXCLUDED)


@pytest.mark.parametrize("field", [f for f in FIELDS if OWNER[f] is not None and f not in II1_EXCLUDED])
def test_ii1_hash_sees_every_included_field(field):
    a, b = core(0), core(1)
    b.xi._v[field] = ("changed",)  # white-box: a non-identical ξ_0 must be detected
    assert a.digest(II1_EXCLUDED) != b.digest(II1_EXCLUDED)


# ---- (I1)-(I3): write access, as a property over random (owner, writer, operator, field) ----

def test_write_accepted_iff_own_robot_and_owning_operator():
    rng = np.random.default_rng(20261209)
    ops = SF3_ORDER + ("macro", "peer")
    c = [core(i) for i in range(3)]
    for _ in range(500):
        i, j = (int(v) for v in rng.integers(3, size=2))
        op, field = ops[rng.integers(len(ops))], FIELDS[rng.integers(len(FIELDS))]
        before = len(c[i].xi.audit)
        allowed = i == j and OWNER[field] == op
        if allowed:
            c[i].xi.commit(j, op, field, c[i].xi.snapshot()[field])
            assert c[i].xi.audit[-1] == (i, op, field)
        else:
            with pytest.raises(InvariantViolation):
                c[i].xi.commit(j, op, field, 0)
            assert len(c[i].xi.audit) == before


@pytest.mark.parametrize("field,invariant", [("Theta", "I1"), ("H", "I2"), ("K", "I3")])
def test_peer_write_is_rejected(field, invariant):
    c = core(0)
    with pytest.raises(InvariantViolation):
        c.xi.commit(1, OWNER[field], field, {})


def test_replica_written_only_by_own_merge_operator():
    c = core(0)
    for op in SF3_ORDER + ("macro",):
        if op != "recon":
            with pytest.raises(InvariantViolation):
                c.xi.commit(0, op, "K", frozenset())


def test_peer_records_reach_K_only_through_own_merge_and_audit_passes():
    c = core(0)
    run(c, 6, deliveries=(msg(1, 0), msg(2, 0)))
    assert c.xi.snapshot()["K"] == frozenset({(1, 0), (2, 0)})
    assert c.xi.audit and all(w == 0 and OWNER[f] == op for w, op, f in c.xi.audit)
    assert {op for _, op, f in c.xi.audit if f == "K"} == {"recon"}


def test_operator_returning_a_foreign_field_is_a_logged_violation():
    logged = []

    def ops():
        o = stub_operators()
        o["mem"].update = lambda xi, a, ob, d, e: {"K": frozenset({(9, 9)})}
        return o

    c = Core(0, 7, pose_of(obs().estimate), ops, strategy(), log=lambda kind, p: logged.append((kind, p)))
    c.act()
    with pytest.raises(InvariantViolation):
        c.update(obs(), ())
    assert logged and logged[0][0] == "invariant_violation" and logged[0][1]["robot"] == 0
    assert frozenset({(9, 9)}) != c.xi.snapshot()["K"]


def test_snapshot_mutation_does_not_reach_xi():
    c = core(0)
    snap = c.xi.snapshot()
    with pytest.raises(TypeError):
        snap["H"] = 1  # read-only mapping
    snap["T"]["x"] = 1  # a nested mutable copy
    assert c.xi.snapshot()["T"] == {}


# ---- SF-3: fixed order; each operator reads ξ_t and the outputs of earlier operators only ----

def test_sf3_order_and_inputs():
    seen = []

    def ops():
        o = stub_operators()
        for name in SF3_ORDER:
            inner = o[name].update

            def rec(xi, a, ob, d, earlier, _n=name, _inner=inner):
                seen.append((_n, tuple(earlier), xi["H"]))
                return _inner(xi, a, ob, d, earlier)
            o[name].update = rec
        return o

    c = Core(0, 7, pose_of(obs().estimate), ops, strategy())
    c.act()
    c.update(obs(), ())
    assert [s[0] for s in seen] == list(SF3_ORDER)
    assert all(s[1] == SF3_ORDER[:n] for n, s in enumerate(seen))
    assert {s[2] for s in seen} == {Quantity(0, COUNT)}  # 𝓗 is still ξ_t's value after 𝕌^mem has run


# ---- hidden shared state between robot instances (roadmap risk): deep-copy isolation ----

def _mutables(obj, visited=None, found=None):
    """ids of every mutable object (dict, list, set, array, object with attributes) reachable from obj."""
    visited, found = (set(), set()) if visited is None else (visited, found)
    if id(obj) in visited or obj is None or isinstance(obj, (bool, int, float, str, bytes, type, np.generic)):
        return found
    visited.add(id(obj))
    attrs = getattr(obj, "__dict__", None)
    frozen = getattr(getattr(type(obj), "__dataclass_params__", None), "frozen", False)  # e.g. the Unit constants
    if isinstance(obj, (dict, list, set, np.ndarray)) or (attrs is not None and not frozen):
        found.add(id(obj))
    if frozen:
        attrs = None
        children = [getattr(obj, f) for f in obj.__dataclass_fields__]
    else:
        children = []
    if isinstance(obj, dict):
        children += list(obj.keys()) + list(obj.values())
    elif isinstance(obj, (list, tuple, set, frozenset)):
        children += list(obj)
    children += [getattr(obj, s) for s in getattr(type(obj), "__slots__", ()) if hasattr(obj, s)]
    if attrs is not None:
        children.append(attrs)
    for ch in children:
        _mutables(ch, visited, found)
    return found


def test_no_mutable_object_shared_between_cores():
    one_ops = stub_operators()  # a careless caller handing the same instances to every robot
    cores = [Core(i, 7, pose_of(obs(i).estimate), stub_operators, strategy()) for i in range(3)]
    for c in cores:
        run(c, 4, deliveries=(msg(1, 0),))
    owned = [_mutables(c) for c in cores]
    assert all(owned) and not (owned[0] & owned[1]) and not (owned[0] & owned[2]) and not (owned[1] & owned[2])
    with pytest.raises(TypeError):
        Core(0, 7, pose_of(obs().estimate), one_ops, strategy())  # factories, not instances, are what a Core takes
    leaky = [Core(i, 7, pose_of(obs(i).estimate), lambda: one_ops, strategy()) for i in range(2)]
    assert _mutables(leaky[0]) & _mutables(leaky[1])  # the check detects a factory that hands out shared instances


def test_running_one_core_leaves_the_others_unchanged():
    cores = [core(i) for i in range(3)]
    before = [c.digest() for c in cores[1:]]
    run(cores[0], 10, deliveries=(msg(2, 3),))
    assert [c.digest() for c in cores[1:]] == before


# ---- macro-step lifecycle and unit tags ----

def test_macro_step_events_alternate_and_count():
    c = core(0, strat=strategy(3))
    run(c, 9)
    kinds = [e[0] for e in c.events]
    assert kinds == ["macro_start", "macro_end"] * 3 and c.k == 3
    assert [e[1] for e in c.events] == [0, 0, 1, 1, 2, 2]


def test_update_before_act_is_rejected():
    with pytest.raises(InvariantViolation):
        core(0).update(obs(), ())


def test_termination_compares_with_unit_tags():
    bad = Core(0, 7, pose_of(obs().estimate), stub_operators, lambda: StubStrategy(Quantity(3, COUNT)))
    bad.act()
    with pytest.raises(UnitError):
        bad.update(obs(), ())  # elapsed is in primitive steps, the limit in counts


# ---- code-level write-access audit: only state.Xi writes ξ ----

def test_only_xi_touches_its_storage():
    offenders = []
    for path in SRC.rglob("*.py"):
        if path.name == "state.py" and path.parent.name == "core":
            continue
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Attribute) and node.attr == "_v":
                offenders.append(f"{path.relative_to(SRC)}:{node.lineno}")
            if isinstance(node, ast.Attribute) and node.attr == "commit" and path.parent.name != "core":
                offenders.append(f"{path.relative_to(SRC)}:{node.lineno}")
    assert not offenders
