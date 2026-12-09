"""Phase 1 acceptance (IMPLEMENTATION_ROADMAP Phase 1; PHASE_READINESS P1 'Acceptance' and 'added' items)."""
import copy
import dataclasses
import importlib
import inspect
import os
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from swarmsim import simulator as sim_mod
from swarmsim.baselines.b1 import B1Controller
from swarmsim.config import Config, ConfigError
from swarmsim.faults import Fault
from swarmsim.messages import MapDelta
from swarmsim.robot import Command
from swarmsim.run import REQUIRED_ENTRIES, run_episode
from swarmsim.simulator import Observation, Outgoing, Scenario, Simulator

from ..conftest import ENGINEERING_CONFIG

pytestmark = [pytest.mark.gate("P1"), pytest.mark.integration]
FAMILIES = ("train", "validation", "test", "pilot")
SRC = Path(__file__).resolve().parents[2] / "src"


def short(cfg: Config, t_end: float) -> Config:
    raw = tomllib.loads(ENGINEERING_CONFIG.read_text())
    raw["EVALUATION_METRICS"]["T_end"]["value"] = t_end
    return Config(raw)


# ---- acceptance 1: identical seed => identical logs; different seed => different hash ----

def test_same_seed_same_digest_different_seed_different_digest(eng_config):
    cfg = short(eng_config, 60.0)
    a, b = run_episode(cfg, 11, Scenario("train", 2)), run_episode(cfg, 11, Scenario("train", 2))
    assert a.digest == b.digest and a.monitor.main == b.monitor.main
    assert run_episode(cfg, 12, Scenario("train", 2)).digest != a.digest
    assert run_episode(cfg, 11, Scenario("train", 3)).digest != a.digest


def test_digest_reproduces_in_a_fresh_interpreter_with_random_hash_seed(eng_config):
    """Self-reproduction on the development machine (ENVIRONMENT_PLAN §5.3, §5.4): separate process, other hash seed."""
    cfg = short(eng_config, 40.0)
    here = run_episode(cfg, 5, Scenario("validation", 1)).digest
    code = ("import tomllib,sys; from pathlib import Path; from swarmsim.config import Config; "
            "from swarmsim.run import run_episode; from swarmsim.simulator import Scenario; "
            f"raw=tomllib.loads(Path({str(ENGINEERING_CONFIG)!r}).read_text()); "
            "raw['EVALUATION_METRICS']['T_end']['value']=40.0; "
            "print(run_episode(Config(raw),5,Scenario('validation',1)).digest)")
    env = dict(os.environ, PYTHONHASHSEED="random", PYTHONPATH=str(SRC), PYTHONDONTWRITEBYTECODE="1")
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        env[v] = "1"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, check=True)
    assert out.stdout.strip() == here


# ---- acceptance 2: every POSG element maps to a simulator component ----

def test_every_posg_element_maps_to_a_component():
    elements = {"N", "S^env", "S^rob", "S^net", "A_i", "P", "O_i", "Gr", "R_i", "gamma"}
    mapped, learner_side = set(sim_mod.POSG_COMPONENTS), set(sim_mod.POSG_NOT_IN_SIMULATOR)
    assert mapped | learner_side == elements and not mapped & learner_side  # SYSTEM_FORMALIZATION §3
    assert learner_side == {"R_i", "gamma"}
    for refs in sim_mod.POSG_COMPONENTS.values():
        assert refs
        for ref in refs:
            module, *attrs = ref.split(".")
            obj = importlib.import_module(f"swarmsim.{module}")
            for name in attrs:
                obj = getattr(obj, name)  # raises if the component does not exist


# ---- acceptance 3: channel statistics match the configuration (unit-level tests in test_channel_*) ----

def test_channel_rates_in_a_full_run_match_q(eng_config):
    r = run_episode(short(eng_config, 120.0), 3, Scenario("train", 0))
    trans = [t["payload"] for t in r.monitor.records("transmission", ground_truth=True)]
    linked = [t for t in trans if t["reason"] != "no_link"]
    assert linked, "no linked transmissions in the run"
    expected = sum(t["q"] for t in linked)  # Poisson-binomial mean; variance bound below
    var = sum(t["q"] * (1 - t["q"]) for t in linked)
    observed = sum(t["channel_ok"] for t in linked)
    assert abs(observed - expected) <= 1.96 * var**0.5 + 1  # two-sided 5 % normal bound, +1 continuity


# ---- completion condition: B1 runs end-to-end on all map families ----

@pytest.mark.parametrize("family", FAMILIES)
def test_b1_end_to_end_on_every_family(eng_config, family):
    r = run_episode(eng_config, 1, Scenario(family, 0))
    m = r.metrics
    assert 0.3 < m["coverage"] <= 1.0 and m["distance_total"] > 0 and m["msgs_sent"] > 0
    assert m["n_real"] == 4 and m["n_decoy"] == 4
    assert m["n_confirmed_real"] + m["n_confirmed_decoy"] <= m["n_confirmed"]
    links = {(x["robot"], x["k"], x["payload"]["det_index"]) for x in r.monitor.records("detection_link", True)}
    assert all((d["robot"], d["k"], d["payload"]["det_index"]) in links for d in r.monitor.records("detection"))
    assert r.monitor.records("episode")[0]["payload"] == m
    print(f"{family}: v_sim = {r.v_sim:.0f} simulated s per wall s, metrics {m}")


# ---- added items: validator, metric isolation, stream isolation, faults ----

def test_run_refuses_hand_edited_derived_entry_and_evaluation_with_eng_values():
    raw = tomllib.loads(ENGINEERING_CONFIG.read_text())
    bad = copy.deepcopy(raw)
    bad["MULTI_AGENT_VERIFICATION"]["A_SPRT"]["value"] = 4.0
    with pytest.raises(ConfigError, match="recomputation"):
        run_episode(Config(bad), 1, Scenario("train", 0))
    bad = copy.deepcopy(raw)
    bad["meta"]["purpose"] = "evaluation"
    with pytest.raises(ConfigError, match="ENG-0"):
        run_episode(Config(bad), 1, Scenario("train", 0))
    missing = copy.deepcopy(raw)
    del missing["MULTI_AGENT_VERIFICATION"]["B_SPRT"]
    with pytest.raises(ConfigError, match="B_SPRT"):
        run_episode(Config(missing), 1, Scenario("train", 0))
    assert set(REQUIRED_ENTRIES) <= set(Config(raw).entries)


def test_robot_side_never_receives_ground_truth():
    params = list(inspect.signature(B1Controller.act).parameters)
    assert params == ["self", "obs", "delivered"]
    fields = {f.name for f in dataclasses.fields(Observation)}
    assert fields == {"robot_id", "t", "k", "estimate", "scan_angles", "scan_ranges", "scan_hits", "detections",
                      "odometry", "loop_closures"}  # ISimulator 1.1: noisy measurements (DECISION_LOG 74 (a))
    from swarmsim.monitoring import GT_SCHEMAS
    from swarmsim.perception import Detection
    from swarmsim.robot import RobotState
    from swarmsim.simulator import LoopClosure, RelativePose

    assert "object_id" not in {f.name for f in dataclasses.fields(Detection)}
    # ground-truth names: every ground-truth tap payload field and every true robot state field
    truth = set().union(*GT_SCHEMAS.values()) | {f.name for f in dataclasses.fields(RobotState)}
    for rec in (RelativePose, LoopClosure):
        assert not {f.name for f in dataclasses.fields(rec)} & truth, rec.__name__


def test_messages_do_not_shift_sensor_streams(eng_config):
    """ERROR_CONFIG_LOGGING §4.4 item 1: channel draws never shift sensor or perception draws."""
    def observe(with_messages):
        s = Simulator(eng_config)
        s.reset(8, Scenario("train", 1))
        seen = []
        for _ in range(20):
            msgs = [Outgoing(0, -1, MapDelta((1,), (0,), False))] if with_messages else []
            res = s.step({i: Command(0.0, 0.2) for i in s.robot_ids}, msgs)
            seen.append([(o.scan_ranges.tobytes(), o.detections, o.estimate) for o in res.observations.values()])
        return seen

    assert observe(True) == observe(False)


def test_faults_take_effect_in_the_simulator(eng_config):
    sc = Scenario("train", 0, (Fault("robot_failure", 5.0, robots=(1,), mode="dead"),
                               Fault("sensor_fault", 0.0, robots=(2,), sensor="camera"),
                               Fault("partition", 0.0, 50.0, groups=((0,), (1, 2)))))
    s = Simulator(eng_config)
    res = s.reset(4, sc)
    s.inject(Fault("robot_failure", 0.0, robots=(0,), mode="immobile"))
    x0 = s.robots[0].x
    delivered_across = 0
    for _ in range(40):
        res = s.step({i: Command(1.0, 0.0) for i in s.robot_ids},
                     [Outgoing(i, -1, MapDelta((), (), False)) for i in s.robot_ids])
        delivered_across += sum(1 for m in res.deliveries[0] if m.sender != 0)
        assert res.observations[2].detections == ()
    assert not s.robots[1].alive and s.robots[0].x == x0 and s.robots[0].alive
    assert delivered_across == 0
    onsets = [r for _, t, r in res.tap.records if t == "fault_onset"]
    assert onsets == []  # all onsets were reported earlier, once each


def test_simulator_guards(eng_config):
    s = Simulator(eng_config)
    with pytest.raises(sim_mod.SimulatorError):
        s.step({}, [])
    s.reset(1, Scenario("train", 0))
    with pytest.raises(sim_mod.SimulatorError):
        s.step({7: Command(0, 0)}, [])
    with pytest.raises(sim_mod.SimulatorError):
        s.step({}, [Outgoing(9, -1, MapDelta((), (), False))])
    with pytest.raises(sim_mod.SimulatorError):
        s.step({}, [Outgoing(0, -1, {"cells": []})])  # untyped payload (E9)
    with pytest.raises(sim_mod.SimulatorError):
        s.inject(Fault("robot_failure", 0.0, robots=(5,), mode="dead"))
