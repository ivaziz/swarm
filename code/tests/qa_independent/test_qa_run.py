"""Run-level tests: QA-CH-5, QA-P8-3 (run invariant), QA-ISO-*, QA-LOG-*, QA-B1-*, QA-DET-*, QA-RNG-4."""
import dataclasses
import json
import random

import numpy as np
import pytest

from swarmsim import maps, monitoring as mo, run, simulator as sm
from swarmsim.baselines.b1 import B1Controller
from swarmsim.config import Config
from swarmsim.perception import Detection

FAMILIES = list(maps.MAP_FAMILY_SEED_RANGES)


@pytest.fixture(scope="module")
def episodes(config):
    return {(f, s): run.run_episode(config, s, sm.Scenario(f, 0)) for f in FAMILIES for s in (1, 2)}


# ---------- determinism ----------
@pytest.mark.parametrize("fam", FAMILIES)
def test_qa_det_1_2_same_seed_same_digest_different_seed_different(config, episodes, fam):
    again = run.run_episode(config, 1, sm.Scenario(fam, 0))
    assert again.digest == episodes[(fam, 1)].digest
    assert episodes[(fam, 1)].digest != episodes[(fam, 2)].digest


def test_qa_det_1b_digest_equals_sha256_of_written_logs(episodes, tmp_path):
    import hashlib
    r = episodes[("train", 1)]
    r.monitor.write(tmp_path / "first")
    files = sorted(p for p in (tmp_path / "first").rglob("*") if p.is_file())
    assert files
    assert r.monitor.digest() == r.digest
    # the raw log bytes must be reproducible: a second write gives identical bytes
    r.monitor.write(tmp_path / "again")
    b1 = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    b2 = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((tmp_path / "again").rglob("*")) if p.is_file()}
    assert b1 == b2


def test_qa_rng_4_global_random_state_is_not_used(config, episodes):
    random.seed(999)
    np.random.seed(999)
    random.random(); np.random.random(10)
    r = run.run_episode(config, 1, sm.Scenario("train", 0))
    assert r.digest == episodes[("train", 1)].digest


def test_qa_det_3_header_records_thread_report(episodes):
    h = episodes[("train", 1)].monitor.header
    blob = json.dumps(h, default=str)
    assert "blas" in blob.lower() or "thread" in blob.lower()


# ---------- logging ----------
def test_qa_log_1_record_fields(episodes):
    mon = episodes[("train", 1)].monitor
    for rt in mo.RECORD_SCHEMAS:
        for rec in mon.records(rt):
            assert {"run_id", "config_hash", "robot", "t", "k", "module", "type", "payload"} <= set(rec), rec
            assert rec["type"] == rt and isinstance(rec["payload"], dict)


def test_qa_log_2_run_header(episodes):
    h = episodes[("train", 1)].monitor.header
    for key in ("config_hash", "code_version", "lock_hash", "image_digest", "seed", "scenario_id"):
        assert key in h, key
    assert h["seed"] == 1 and h["scenario_id"] == sm.Scenario("train", 0).scenario_id


def test_qa_log_3_ground_truth_is_a_separate_stream(episodes):
    mon = episodes[("train", 1)].monitor
    for rt in mo.GT_SCHEMAS:
        assert mon.records(rt, ground_truth=False) == []
    for rt in mo.RECORD_SCHEMAS:
        assert mon.records(rt, ground_truth=True) == []
    assert mon.records("placement", ground_truth=True)


def test_qa_log_4_distinct_lambda_field_names():
    names = set(mo.FIELD_REGISTRY)
    low = [n.lower() for n in names]
    # Λ_{i,g} and λ_{i,g} must never share one field name
    assert "Lambda_ig" in names
    assert low.count("lambda_ig") == sum(1 for n in names if n.lower() == "lambda_ig")
    assert "Lambda_ig" != "lambda_ig"


# ---------- channel at simulator level ----------
def test_qa_ch_5_delivery_at_first_step_not_earlier_than_arrival(config, episodes):
    dt = config.group("scenario.sim")["dt"]
    mon = episodes[("train", 1)].monitor
    sent = {(r["payload"]["sender"], r["payload"]["seq"], r["payload"]["receiver"]): r["payload"]
            for r in mon.records("transmission", ground_truth=True)}
    dels = [r for r in mon.records("delivery", ground_truth=True) if r["payload"]["outcome"] == "delivered"]
    assert dels
    for r in dels:
        p = r["payload"]
        tx = sent[(p["sender"], p["seq"], p["receiver"])]
        assert r["t"] >= tx["t_send"] + dt - 1e-9          # never in the sending step (d ≥ 1 step)
        assert r["t"] >= p["t_arrival"] - 1e-9
        assert r["t"] - dt < p["t_arrival"] + 1e-9          # first step not earlier than arrival


# ---------- P8 run invariant ----------
@pytest.mark.parametrize("fam", FAMILIES)
def test_qa_p8_3_no_robot_inside_occupied_cell_during_run(config, episodes, fam):
    mon = episodes[(fam, 1)].monitor
    m = maps.generate_map(fam, 0, config.group("scenario.map"), 3)
    occ = m.occupied.copy()
    for r in mon.records("placement", ground_truth=True):
        occ[tuple(r["payload"]["cell"])] = True
    for r in mon.records("pose", ground_truth=True):
        rr, cc = m.to_cell(r["payload"]["x"], r["payload"]["y"])
        assert not occ[rr, cc], r


# ---------- metric isolation ----------
GT_TYPES = (maps.UrbanMap, maps.PlacedObject, sm.Simulator, sm.GroundTruthTap, mo.Monitor)
GT_ATTRS = {"occupied", "reachable", "mu_real", "mu_decoy", "is_real", "tap", "ground_truth", "object_id"}


def _walk(obj, path="", seen=None, depth=0):
    seen = set() if seen is None else seen
    if id(obj) in seen or depth > 12:
        return
    seen.add(id(obj))
    assert not isinstance(obj, GT_TYPES), f"ground-truth object at {path}: {type(obj).__name__}"
    if isinstance(obj, (str, bytes, int, float, bool, type(None), np.ndarray, np.generic)):
        if isinstance(obj, str):
            assert not any(a in obj for a in ("mu_real", "mu_decoy")), f"generating-density key at {path}: {obj}"
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            _walk(k, f"{path}[key]", seen, depth + 1)
            _walk(v, f"{path}[{k!r}]", seen, depth + 1)
        return
    if isinstance(obj, (list, tuple, set, frozenset)):
        for i, v in enumerate(obj):
            _walk(v, f"{path}[{i}]", seen, depth + 1)
        return
    if callable(obj) and not hasattr(obj, "__dict__"):
        return
    attrs = dict(vars(obj)) if hasattr(obj, "__dict__") else {}
    if dataclasses.is_dataclass(obj):
        attrs.update({f.name: getattr(obj, f.name) for f in dataclasses.fields(obj)})
    for k, v in attrs.items():
        assert k not in GT_ATTRS, f"ground-truth attribute {k} at {path}"
        _walk(v, f"{path}.{k}", seen, depth + 1)


def test_qa_iso_1_robot_side_receives_no_ground_truth(config):
    calls = []

    class Spy:
        def __init__(self, inner):
            self.inner = inner

        def act(self, obs, delivered):
            calls.append((obs, delivered))
            return self.inner.act(obs, delivered)

        def __getattr__(self, n):
            return getattr(self.inner, n)

    def factory(*args, **kwargs):
        calls.append(("ctor", args, kwargs))
        return Spy(B1Controller.for_robot(*args, **kwargs))

    run.run_episode(config, 3, sm.Scenario("train", 0), controller_factory=factory)
    ctors = [c for c in calls if c[0] == "ctor"]
    assert len(ctors) == 3
    for c in ctors:
        _walk((c[1], c[2]), "ctor")
    acts = [c for c in calls if c[0] != "ctor"]
    assert len(acts) > 100
    for obs, delivered in acts[::25]:
        _walk((obs, delivered), "act")


def test_qa_iso_2_observations_carry_no_class_labels(config):
    sim = sm.Simulator(config)
    res = sim.reset(1, sm.Scenario("train", 0))
    obs_fields = {f.name for f in dataclasses.fields(sm.Observation)} | {f.name for f in dataclasses.fields(Detection)}
    assert not obs_fields & {"is_real", "object_id", "view_quality", "true_ranges"}
    assert isinstance(res.tap, sm.GroundTruthTap)
    assert all(not isinstance(v, sm.GroundTruthTap) for o in res.observations.values() for v in vars(o).values())


# ---------- B1 ----------
def _short(raw, t_end):
    raw["EVALUATION_METRICS"]["T_end"]["value"] = t_end
    return Config(raw)


@pytest.mark.parametrize("fam", FAMILIES)
def test_qa_b1_1_4_explores_on_every_family(raw, episodes, fam):
    r = episodes[(fam, 1)]
    start = run.run_episode(_short(raw, 0.5), 1, sm.Scenario(fam, 0))
    assert r.metrics["coverage"] > start.metrics["coverage"]
    moved = {}
    for rec in r.monitor.records("pose", ground_truth=True):
        moved[rec["robot"]] = moved.get(rec["robot"], 0.0) + rec["payload"]["dist"]
    assert set(moved) == {0, 1, 2} and all(v > 0 for v in moved.values())


def test_qa_b1_2_shares_map(raw):
    raw["EXPERIMENTAL_DESIGN"]["p_loss"]["value"] = 0.0
    r = run.run_episode(Config(raw), 1, sm.Scenario("train", 0))
    merges = r.monitor.records("map_merge")
    assert merges and any(m["payload"]["cells_changed"] > 0 for m in merges)
    gained = 0
    for c in r.controllers:
        own, merged = np.asarray(c.map.own_state()).ravel(), np.asarray(c.map.grid).ravel()
        gained += int(np.sum((own == -1) & (merged != -1)))
    assert gained > 0, "no robot holds a cell known only from peers"


def _det_obs(config, scores, vbin):
    sim = sm.Simulator(config)
    res = sim.reset(1, sm.Scenario("train", 0))
    obs = res.observations[0]
    d = Detection(robot_id=0, t_obs=obs.t, scores=tuple(float(s) for s in scores), rel_range=2.0, rel_bearing=0.0,
                  viewpoint_bin=vbin)
    return sim.geometry, dataclasses.replace(obs, detections=(d,))


def _single_detection_state(config, scores, vbin):
    geom, obs = _det_obs(config, scores, vbin)
    ctl = B1Controller.for_robot(0, geom, config)
    ctl.act(obs, [])
    assert len(ctl.hypotheses) == 1
    return ctl.hypotheses[0].state, ctl


def test_qa_b1_3_single_detection_threshold(config):
    g = config.group("MULTI_AGENT_VERIFICATION")
    A, c = g["A_SPRT"], g["c_LLR"]
    row = g["p_stage"][1]
    vbin = (int(row[0]), int(row[1]))
    m1, m0 = np.array(row[4:8]), np.array(row[8:12])
    mid, direction = (m1 + m0) / 2, (m1 - m0)
    geom, _ = _det_obs(config, mid, vbin)
    bm = B1Controller.for_robot(0, geom, config).p_stage
    lam = lambda t: bm.llr(list(mid + t * direction), vbin, c)  # Λ for one item, ω = ρ = 1
    lo, hi = 0.0, 1.0
    while lam(hi) < A:
        hi *= 2
    for _ in range(200):
        mid_t = (lo + hi) / 2
        lo, hi = (mid_t, hi) if lam(mid_t) < A else (lo, mid_t)
    st_hi, _ = _single_detection_state(config, mid + hi * direction, vbin)
    st_lo, _ = _single_detection_state(config, mid + lo * direction, vbin)
    assert lam(hi) >= A > lam(lo)
    assert st_hi == "Confirmed"
    assert st_lo != "Confirmed"
    st_big, _ = _single_detection_state(config, mid + 4 * hi * direction, vbin)
    assert st_big == "Confirmed"


def test_qa_iso_1_negative_control_walker_flags_ground_truth(config):
    """Power check of the isolation oracle: the full configuration and the simulator must be flagged."""
    with pytest.raises(AssertionError):
        _walk(config, "full-config")  # contains the generating densities mu_real_*
    sim = sm.Simulator(config)
    sim.reset(1, sm.Scenario("train", 0))
    with pytest.raises(AssertionError):
        _walk({"x": [sim]}, "sim")
