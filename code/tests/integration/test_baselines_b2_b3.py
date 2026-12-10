"""Row 7a (P3_BRIEFS §9): B2 and B3 through `run_episode`, the same path as B1.

- B2 and B3 content digests are identical across two runs of one seed, and each run on the pinned seed list
  logs its counts: CS-1 cap exits (M02-2), map-channel bytes per step (R5-99), M-MAPC (a), and for B3 the CL-17
  rounds under rule 8 as amended (DECISION_LOG 109): converged, (1a), (1b), flagged, count (2), the truncated last
  round (R5-110), and the round tag on CBBA transmission and delivery records (R5-118).
- R5-63: M-MAPC (a) with and without the deployment plan, one pair of runs.
- DECISION_LOG 107 (b): at k_{r+1} with spacing = D_round, the round-r messages are merged, then the round check runs,
  then `set_tasks` starts round r + 1.
- E15 for B2 and B3: the robot-side configuration holds no world or emulator parameter.

Digest values are not pinned: they differ between platforms. B1's pinned value is checked by test_isimulator_1_1.
"""
import tomllib
from types import SimpleNamespace

import pytest

from swarmsim.allocation import Cbba, FrontierKey
from swarmsim.baselines import b2, b3
from swarmsim.config import Config
from swarmsim.run import BASELINES, run_episode
from swarmsim.simulator import Scenario, Simulator
from swarmsim.units import METRES, REWARD, Quantity

from ..conftest import ENGINEERING_CONFIG
from ..unit.test_isimulator_1_1 import content_digest

pytestmark = [pytest.mark.gate("P3"), pytest.mark.integration]
PINNED_SEEDS = (1, 2, 3)  # row 7a engineering seed list, scenario train/0 (the B1 reference scenario)
SCENARIO = Scenario("train", 0)


def raw_config(**changes):
    with open(ENGINEERING_CONFIG, "rb") as f:
        raw = tomllib.load(f)
    for path, value in changes.items():
        node = raw
        for part in path.split("."):
            node = node[part]
        node["value"] = value
    return raw


@pytest.fixture(scope="module")
def runs():
    cfg = Config.load(ENGINEERING_CONFIG)
    out = {}
    for name in ("b2", "b3"):
        for seed in PINNED_SEEDS:
            out[name, seed] = run_episode(cfg, seed, SCENARIO, BASELINES[name])
    return cfg, out


@pytest.mark.parametrize("name", ["b2", "b3"])
def test_content_digest_identical_across_two_runs(runs, name):
    cfg, out = runs
    first = content_digest(out[name, 1].monitor)
    again = run_episode(cfg, 1, SCENARIO, BASELINES[name])
    second = content_digest(again.monitor)
    print(f"\n{name} seed 1 content digest run 1 {first} run 2 {second}; full digests {out[name, 1].digest} "
          f"{again.digest}")
    assert first == second and out[name, 1].digest == again.digest
    assert len({content_digest(out[name, s].monitor) for s in PINNED_SEEDS}) == len(PINNED_SEEDS)


@pytest.mark.parametrize("name", ["b2", "b3"])
def test_counts_logged_on_the_pinned_seeds(runs, name):
    _, out = runs
    for seed in PINNED_SEEDS:
        r = out[name, seed]
        (ep,) = r.monitor.records("episode_map")
        p = ep["payload"]
        rounds = [x["payload"] for x in r.monitor.records("cbba_round")]
        conv = [x for x in rounds if x["converged"]]
        print(f"\n{name} seed {seed}: cap_exit_steps {p['cap_exit_steps']} map_bytes_mean {p['map_bytes_mean']:.1f} "
              f"map_bytes_max {p['map_bytes_max']} mapc_a {p['mapc_a']} coverage {r.metrics['coverage']:.3f} "
              f"rounds {len(rounds)} converged {len(conv)} count2 {sum(x['count2'] for x in conv)} "
              f"max_exchanges {max((x['exchanges'] for x in conv), default=None)}")
        assert p["cap_exit_steps"] >= 0 and p["map_bytes_max"] >= p["map_bytes_mean"] > 0
        assert p["mapc_a"] is not None and 0.0 <= p["mapc_a"] <= 1.0
        assert {x["module"] for x in r.monitor.records("step")} == {name.upper()}
        if name == "b3":
            c = b3.round_counts(rounds)
            print(f"  rule 8 as amended (DECISION_LOG 109): {c}; convergence exchanges "
                  f"{[x['exchanges'] for x in rounds if not x['truncated']]}")
            assert rounds and all(x["exchanges"] is None or 1 <= x["exchanges"] <= 20 for x in rounds)
            assert [x["round"] for x in rounds] == list(range(1, len(rounds) + 1))  # one record per round
            assert [x["truncated"] for x in rounds] == [False] * (len(rounds) - 1) + [True]  # R5-110
            assert c["self_check_failures"] == 0 and c["count2"] == 0
            assert c["converged"] + c["count1a"] + c["count1b"] + c["flagged"] == c["rounds"] == len(rounds) - 1
        else:
            assert rounds == []


def test_round_tag_on_cbba_transmission_and_delivery_records(runs):
    """R5-118: every CBBA transmission and delivery record carries the payload's round tag, and no other record does.
    The round-r delivery graph rebuilt from the log: where every robot reaches every robot in it, the cbba_round record
    says writer-connected (the log does not say which robots froze a non-empty frontier set, so only this direction is
    checked)."""
    _, out = runs
    for name in ("b2", "b3"):
        mon = out[name, 1].monitor
        for rtype in ("transmission", "delivery"):
            recs = [x["payload"] for x in mon.records(rtype, ground_truth=True)]
            assert all(("round" in p) == (p["msg_type"] == "CBBA") for p in recs)
            assert any("round" in p for p in recs) == (name == "b3")
    mon = out["b3", 1].monitor
    k0, sp, d = 0, 20, 20
    edges: dict = {}
    for x in mon.records("delivery", ground_truth=True):
        p, k = x["payload"], x["k"]
        if p["msg_type"] == "CBBA" and p["outcome"] == "delivered" and k > k0:
            r = (k - 1 - k0) // sp + 1
            if p["round"] == r and k - (k0 + (r - 1) * sp) <= d:
                edges.setdefault(r, set()).add((p["sender"], p["receiver"]))
    everyone = [SimpleNamespace(robot_id=i, frozen=True) for i in range(3)]  # no failure in this run
    checked = 0
    for x in mon.records("cbba_round"):
        p = x["payload"]
        if not p["truncated"] and b3.writer_connected(everyone, edges.get(p["round"], set())):
            assert p["writer_connected"], p["round"]
            checked += 1
    assert checked


def test_r5_63_mapc_with_and_without_the_deployment_plan(runs):
    """One pair of runs (R5-63): B3, seed 1, the 1.1 factory input given and not given. Reported, no threshold."""
    cfg, out = runs
    sim = Simulator(cfg)
    sim.reset(1, SCENARIO)
    plan = sim.deployment_plan()  # the simulator's depot start poses (ISimulator 1.2)

    def with_plan(i, geometry, conf):
        return b3.B3Controller.for_robot(i, geometry, conf, extra_map_params={"deployment_plan": plan})

    r = run_episode(cfg, 1, SCENARIO, with_plan)
    without = out["b3", 1].metrics["mapc_a"]
    print(f"\nR5-63 B3 seed 1: M-MAPC (a) without plan {without} with plan {r.metrics['mapc_a']}")
    assert 0.0 <= r.metrics["mapc_a"] <= 1.0 and 0.0 <= without <= 1.0


class Spy(b3.B3Controller):
    events: list = []

    def receive(self, obs, delivered):
        Spy.events.append((obs.k, "receive", self.robot_id, self.cbba.round))
        return super().receive(obs, delivered)


class SpyCbba(Cbba):
    def set_tasks(self, tasks, frontiers=()):
        super().set_tasks(tasks, frontiers)
        Spy.events.append((None, "set_tasks", self.robot, self.round))


class SpyMonitor(b3.RoundMonitor):
    def check(self, controllers, k):
        Spy.events.append((k, "check", None, tuple(c.cbba.round for c in controllers)))
        return super().check(controllers, k)


Spy.team_monitor = SpyMonitor


def test_step_order_at_k_r_plus_1_with_spacing_equal_to_d_round():
    """DECISION_LOG 107 (b): spacing = D_round = 20, so exchange 20 of round 1 falls on k_1 = 20. At that step every
    robot merges the round-1 messages, then the round check runs on round-1 replicas, then set_tasks starts round 2."""
    cfg = Config(raw_config(**{"EVALUATION_METRICS.T_end": 10.5}))  # 21 steps: k = 0 .. 20
    assert cfg["scenario.alloc.k_spacing"] == cfg["scenario.alloc.D_round"] == 20 and cfg["scenario.alloc.k_0"] == 0
    Spy.events = []

    def factory(i, geometry, conf):
        c = Spy.for_robot(i, geometry, conf)
        c.cbba = SpyCbba(i, c.cbba.d_f)
        return c

    r = run_episode(cfg, 1, SCENARIO, factory)
    at20, seen = [], False
    for ev in Spy.events:  # set_tasks events carry no k; they belong to the step of the last receive or check
        seen = seen or ev[0] == 20
        if seen:
            at20.append(ev)
    assert [e[1] for e in at20] == ["receive"] * 3 + ["check"] + ["set_tasks"] * 3
    assert all(e[3] == 1 for e in at20[:3]) and at20[3][3] == (1, 1, 1)
    assert [e[3] for e in at20[4:]] == [2, 2, 2]
    (rec,) = [x for x in r.monitor.records("cbba_round") if x["payload"]["round"] == 1]
    assert rec["k"] <= 20 and (rec["payload"]["converged"] or rec["k"] == 20)


def test_round_check_logs_an_unconverged_round_at_exchange_d_round():
    """A round whose live replicas never agree is logged not converged, with its awards taken at exchange D_round,
    after its last exchange k_{r+1} = 20. A round whose replicas agree at x = 1 converges there. A round cut off by the
    episode end is logged by `finish` as truncated (R5-110)."""
    d_f = Quantity(1.0, METRES)

    def ctrl(i):
        c = Cbba(i, d_f)
        c.set_bids({FrontierKey(i, "f"): Quantity(1.0, REWARD)})
        c.set_tasks((), [SimpleNamespace(id="f", centroid=(Quantity(10.0 * i, METRES), Quantity(0.0, METRES)))])
        return SimpleNamespace(robot_id=i, alive=True, heard=set(), k0=0, spacing=20, d_round=20, cbba=c,
                               frozen={"f": (Quantity(10.0 * i, METRES), Quantity(0.0, METRES))})

    mon, cs = b3.RoundMonitor(), [ctrl(i) for i in range(3)]
    assert all(mon.check(cs, k) == [] for k in range(0, 20))  # no message delivered: each holds only its own entry
    (rec,) = mon.check(cs, 20)
    p = rec["payload"]
    assert {k: p[k] for k in ("round", "converged", "exchanges", "count2", "flagged", "writer_connected", "truncated",
                              "self_check")} == {"round": 1, "converged": False, "exchanges": None, "count2": 0,
                                                 "flagged": False, "writer_connected": False, "truncated": False,
                                                 "self_check": None}
    assert p["awards"] == [[i, i, "f", 10.0 * i, 0.0] for i in range(3)] and len(p["digests"]) == 20
    for c in cs:
        c.cbba.set_bids({})
        c.cbba.set_tasks((), ())  # round 2: empty tables, equal at once
    assert mon.check(cs, 21) == []
    (rec,) = mon.finish()
    p = rec["payload"]
    assert p["round"] == 2 and p["converged"] and p["exchanges"] == 1 and p["truncated"] and p["self_check"] is True
    assert mon.finish() == []


def test_schedule_below_d_round_is_refused():
    cfg = Config(raw_config(**{"scenario.alloc.k_spacing": 19}))
    with pytest.raises(ValueError, match="rule 8"):
        run_episode(cfg, 1, SCENARIO, BASELINES["b3"])


@pytest.mark.regression("E15")
@pytest.mark.parametrize("name", ["b2", "b3"])
def test_e15_robot_side_config_of_b2_b3_holds_no_world_parameters(name):
    seen = []

    def spy(i, geometry, conf):
        seen.append(conf)
        return BASELINES[name](i, geometry, conf)

    run_episode(Config(raw_config(**{"EVALUATION_METRICS.T_end": 2.0})), 1, SCENARIO, spy)
    forbidden = ("scenario.perception.", "scenario.map.", "scenario.targets.", "scenario.channel.",
                 "scenario.calibration.", "scenario.range_sensor.", "EXPERIMENTAL_DESIGN.", "scenario.eval.",
                 "scenario.slam.odom_var_rate", "scenario.slam.lc_sigma")
    assert seen and all(not p.startswith(forbidden) for conf in seen for p in conf.entries)
    assert set(b2.MAP_ENTRIES) <= set(seen[0].entries)
