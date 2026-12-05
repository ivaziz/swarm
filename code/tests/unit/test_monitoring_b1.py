"""M25 schema and determinism rules (ERROR_CONFIG_LOGGING §4.1, §4.4) and B1 building blocks."""
import math

import numpy as np
import pytest

from swarmsim import monitoring
from swarmsim.baselines.b1 import FREE, OCC, UNKNOWN, B1Controller, GridMap
from swarmsim.monitoring import Monitor, SchemaError, canonical

pytestmark = pytest.mark.gate("P1")

HEADER = {"run_id": "r", "config_hash": "c", "code_version": "v", "seed": 1, "scenario_id": "s",
          "lock_hash": "l", "image_digest": "i"}
STEP = {"x": 1.0, "y": 2.0, "theta": 0.0, "battery": 3.0, "alive": True, "goal": None, "idle": True,
        "bytes_sent": 0, "bytes_by_type": {}}


def test_record_carries_the_required_fields():
    m = Monitor(HEADER)
    m.log(0, 0.5, 1, "B1", "step", STEP)
    r = m.records("step")[0]
    assert {k: r[k] for k in ("run_id", "config_hash", "robot", "t", "k", "module", "type")} == {
        "run_id": "r", "config_hash": "c", "robot": 0, "t": 0.5, "k": 1, "module": "B1", "type": "step"}


def test_schema_violations_rejected():
    m = Monitor(HEADER)
    with pytest.raises(SchemaError):
        m.log(0, 0.0, 0, "B1", "nope", {})
    with pytest.raises(SchemaError):
        m.log(0, 0.0, 0, "B1", "step", {**STEP, "extra": 1})
    with pytest.raises(SchemaError):
        m.log_ground_truth(0, 0.0, 0, "step", STEP)  # main-stream type in the ground-truth stream
    with pytest.raises(SchemaError):
        Monitor({"run_id": "r"})
    with pytest.raises(SchemaError):
        canonical({"x": object()})


@pytest.mark.regression("A19-17")
def test_logged_field_names_are_registered_and_distinct():
    used = set().union(*monitoring.RECORD_SCHEMAS.values(), *monitoring.GT_SCHEMAS.values())
    assert used <= set(monitoring.FIELD_REGISTRY)
    reserved = ["Lambda_i", "Lambda_ig", "D_eff", "n_dec"]
    assert len({n.casefold() for n in reserved}) == 4 and all(n in monitoring.FIELD_REGISTRY for n in reserved)
    meanings = list(monitoring.FIELD_REGISTRY.values())
    assert len(meanings) == len(set(meanings))


def test_canonical_json_and_digest():
    assert canonical({"b": np.float64(1.5), "a": (np.int64(2), math.nan)}) == '{"a":[2,null],"b":1.5}'
    a, b = Monitor(HEADER), Monitor(HEADER)
    a.log(0, 0.0, 0, "B1", "step", STEP)
    b.log(0, 0.0, 0, "B1", "step", STEP)
    assert a.digest() == b.digest()
    b.log_ground_truth(-1, 0.0, 0, "graph", {"edges": []})
    assert a.digest() != b.digest()


def test_write(tmp_path):
    m = Monitor(HEADER)
    m.log(0, 0.0, 0, "B1", "step", STEP)
    d = m.write(tmp_path / "log")
    assert (d / "main.jsonl").read_text().count("\n") == 1 and (d / "ground_truth.jsonl").read_text() == ""


def gm(shape=(4, 4)):
    return GridMap(shape, 1.0, 0.85, -0.4, 3.5)


def test_peer_layer_is_latest_per_sender_and_occupied_dominates():
    from swarmsim.messages import MapDelta

    a = gm()
    a.merge(MapDelta((0, 1), (FREE, OCC), False), sender=1, seq=5)
    a.merge(MapDelta((0, 1), (OCC, FREE), False), sender=1, seq=3)   # older report arrives late: ignored
    assert a.grid.reshape(-1)[0] == FREE and a.grid.reshape(-1)[1] == OCC
    a.merge(MapDelta((1,), (FREE,), False), sender=1, seq=9)          # the sender corrects itself
    a.merge(MapDelta((0,), (OCC,), False), sender=2, seq=1)           # another peer says occupied
    assert a.grid.reshape(-1)[1] == FREE and a.grid.reshape(-1)[0] == OCC
    with pytest.raises(ValueError):
        a.merge(MapDelta((99,), (FREE,), False), sender=1, seq=10)


def test_own_evidence_overrides_peers_and_snapshots_share_only_own_cells():
    from swarmsim.messages import MapDelta

    a = gm((5, 10))
    a.merge(MapDelta((20, 21, 22), (OCC, OCC, OCC), False), sender=1, seq=1)
    a.integrate_scan(0.5, 2.5, 0.0, np.array([0.0]), np.array([4.0]), np.array([True]))
    row = a.grid[2]
    assert list(row[:4]) == [FREE] * 4 and row[4] == OCC   # own scan wins over the peer's cells 20-22
    snap = a.snapshot()
    assert snap.full and set(snap.cells) == {20, 21, 22, 23, 24}  # own observations only, no relayed peer cells


def test_one_wrong_hit_is_corrected_by_later_free_observations():
    """E13 mechanism: a hit (+0.85) followed by three pass-throughs (−0.4 each) leaves the cell FREE."""
    a = gm((5, 10))
    a.integrate_scan(0.5, 2.5, 0.0, np.array([0.0]), np.array([2.0]), np.array([True]))  # wrong hit in cell 2
    assert a.grid[2, 2] == OCC
    for _ in range(3):
        a.integrate_scan(0.5, 2.5, 0.0, np.array([0.0]), np.array([6.0]), np.array([True]))
    assert a.grid[2, 2] == FREE and a.grid[2, 6] == OCC


def test_frontier_path_is_shortest_to_nearest_frontier():
    g = gm((5, 5))
    g.seen[:] = True
    g.logodds[:] = -1.0
    g.seen[[0 * 5 + 4, 4 * 5 + 0]] = False  # unknown cells (0, 4) and (4, 0)
    path = g.frontier_path((1, 1))
    # both unknown cells are 3 steps from the nearest frontier cell; BFS order breaks the tie deterministically
    assert path[0] == (1, 1) and len(path) - 1 == 3 and path == g.frontier_path((1, 1))
    r, c = path[-1]
    grid = g.grid
    assert grid[r, c] == FREE and UNKNOWN in (grid[min(r + 1, 4), c], grid[r, max(c - 1, 0)],
                                              grid[r, min(c + 1, 4)], grid[max(r - 1, 0), c])
    g.seen[:] = True
    assert g.frontier_path((2, 2)) is None


def test_gridmap_scan_marks_free_then_hit():
    g = gm((5, 10))
    g.integrate_scan(0.5, 2.5, 0.0, np.array([0.0]), np.array([4.0]), np.array([True]))
    row = g.grid[2]
    assert list(row[:4]) == [FREE] * 4 and row[4] == OCC and row[5] == UNKNOWN


def test_b1_single_detection_rule(eng_config):
    from swarmsim.calibration import BinnedStageModel
    from swarmsim.perception import Detection

    one_bin = BinnedStageModel({(1, 4): (np.ones(4), np.zeros(4), np.ones(4))})
    ctrl = B1Controller(0, (10, 10), 1.0, eng_config.group("scenario.b1"), eng_config.group("scenario.robot"),
                        one_bin, eng_config["MULTI_AGENT_VERIFICATION.A_SPRT"], 1.0)
    est = type("E", (), {"x": 1.0, "y": 1.0, "theta": 0.0})()
    weak = Detection(0, 0.0, (0.0, 0.0, 0.0, 0.0), 2.0, 0.0, (1, 4))
    strong = Detection(0, 0.0, (4.0, 4.0, 4.0, 4.0), 2.0, 0.0, (1, 4))
    r1 = ctrl._detection(0, weak, est)
    assert r1["state"] == "Detected" and r1["Lambda_ig"] < ctrl.a_sprt
    r2 = ctrl._detection(0, strong, est)
    # hand value: per stage (1/1)·(4 − 1/2) = 3.5, four stages: Λ = 14 > A^SPRT
    assert r2["hyp"] == r1["hyp"] and r2["Lambda_ig"] == 14.0 and r2["state"] == "Confirmed"
    uncal = Detection(0, 0.0, (4.0, 4.0, 4.0, 4.0), 2.0, 0.0, (2, 4))  # no calibrated bin: no evidence
    assert ctrl._detection(0, uncal, est)["Lambda_ig"] == 0.0
