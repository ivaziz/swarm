"""Anchored positions under loop closures (P3 acceptance: "Anchored positions move consistently under simulated loop
closures"; TEST_PLAN SCN-11, mapping part; CS-3 through `derive_position` and `graph_updates`, SOFTWARE_INTERFACES §1.3).

SCN-11 here is a scripted inter-robot closure that shifts robot 1's graph. Derived positions must (a) move only on
the nodes `graph_updates` lists, (b) equal CS-3 on the new graph, (c) move rigidly per node and (d) move towards the
ground truth, which only the test knows. The vocabulary part of SCN-11 is P6, and the reconciliation part P5.
"""
import math

import numpy as np
import pytest

from swarmsim import cslam
from swarmsim.simulator import LoopClosure, invert
from swarmsim.units import COUNT, METRES, Quantity

from .test_cslam import Bot, rp

pytestmark = pytest.mark.gate("P3")
STEP = np.array([0.5, 0.0, 0.0])
OFFSETS = ((1.0, 0.5), (-0.5, 2.0))  # two pieces of evidence per node, in the node's frame (test data)


def anchors(nodes):
    return [cslam.Anchor(1, k, Quantity(dx, METRES), Quantity(dy, METRES), Quantity(np.eye(2) * 0.01, METRES ** 2))
            for k in nodes for dx, dy in OFFSETS]


def xy(d):
    return np.array([d.x.value, d.y.value])


def test_scn11_scripted_closure_moves_derived_positions_consistently():
    t0, t1 = np.array([0.0, 0.0, 0.0]), np.array([0.0, 3.0, 0.0])
    b0, b1 = Bot(0, t0), Bot(1, t1 + np.array([0.3, -0.2, 0.05]))  # robot 1's start estimate is off
    truth = {0: t1, 2: cslam.oplus(cslam.oplus(t1, STEP)[0], STEP)[0]}
    b0.step(STEP), b1.step(STEP)
    p0 = cslam.oplus(cslam.oplus(t0, STEP)[0], STEP)[0]
    z = rp(cslam.between(p0, truth[2])[0])
    b0.step(STEP, [LoopClosure(1, 2, 2, z)])
    b1.step(STEP, [LoopClosure(0, 2, 2, invert(z))])  # closure held: robot 0's node 2 not yet received
    a = anchors((0, 2))
    before, v0 = cslam.derive_position(b1.m, a), Quantity(b1.m["v"], COUNT)
    assert [d.status for d in before] == ["ok"] * 4 and b1.m["active"] == ()

    b1.step(STEP, deliveries=b0.send())  # robot 0's graph arrives: the closure attaches (rule 4)
    after, upd = cslam.derive_position(b1.m, a), cslam.graph_updates(b1.m, v0)
    assert b1.m["active"] == ((0, 1, 2),) and upd.complete and 1 in upd.transforms
    for an, d0, d1 in zip(a, before, after):
        moved = not np.array_equal(xy(d0), xy(d1))
        assert moved == ((1, an.node) in upd.nodes)                                    # (a)
        y = b1.m["est"][1]["mean"][list(b1.m["graphs"][1]["nodes"]).index(an.node)]
        assert np.allclose(xy(d1), cslam.oplus(y, [an.dx.value, an.dy.value, 0.0])[0][:2])  # (b) CS-3
        assert d1.v == Quantity(b1.m["v"], COUNT) > d0.v
    for n in range(0, 4, 2):                                                           # (c) rigid per node
        assert math.isclose(np.linalg.norm(xy(before[n]) - xy(before[n + 1])),
                            np.linalg.norm(xy(after[n]) - xy(after[n + 1])), rel_tol=1e-12)
    err = [[np.linalg.norm(xy(d) - cslam.oplus(truth[an.node], [an.dx.value, an.dy.value, 0.0])[0][:2])
            for an, d in zip(a, ds)] for ds in (before, after)]
    print("SCN-11 anchor error to truth before / after the closure:", np.round(err, 4).tolist())
    assert all(e1 < e0 for e0, e1 in zip(*err))                                        # (d)


def test_anchor_on_a_node_not_yet_received_is_node_unknown():
    b1 = Bot(1, (0.0, 0.0, 0.0))
    b1.step(STEP)
    (d,) = cslam.derive_position(b1.m, [cslam.Anchor(0, 0, Quantity(0.0, METRES), Quantity(0.0, METRES),
                                                     Quantity(np.zeros((2, 2)), METRES ** 2))])
    assert d.status == "node-unknown" and d.x is None and d.v == Quantity(b1.m["v"], COUNT)
