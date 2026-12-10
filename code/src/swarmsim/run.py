"""Episode runner: B1, B2 or B3 on the simulator, logged by M25 (task 1.13 integration, task 1.15 v_sim; row 7a).

The ground-truth tap goes to M25 only. Robot controllers receive their own observation and deliveries. Wall-clock
time is measured outside the logs (for v_sim only), so it cannot affect the log digest.

    python -m swarmsim.run --config configs/engineering_v0.toml --seed 1 --family train --index 0 [--out DIR] \
        [--baseline b1|b2|b3]
"""
from __future__ import annotations

import argparse
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np

from . import calibration
from . import monitoring
from .baselines import b1, b2, b3
from .config import Config, merge_required
from .monitoring import SYSTEM, Monitor, make_header
from .simulator import REQUIRED_ENTRIES as SIM_REQUIRED
from .simulator import Scenario, Simulator, StepResult
from .streams import require_single_threaded_blas

REQUIRED_ENTRIES = merge_required(SIM_REQUIRED, b1.REQUIRED_ENTRIES, calibration.REQUIRED_ENTRIES)
# Class R requirements read offline by M25 and the row 7b calibration, not by a controller (DECISION_LOG 107 (a))
EVAL_ENTRIES = {"scenario.eval.eps_free": "(0,1)", "scenario.eval.eps_occ": "(0,1)",
                "scenario.eval.count3_tolerance": "(0,1)"}
# every entry the code base defines (E5): B1's run, plus B2 and B3 (row 7a)
KNOWN_ENTRIES = merge_required(REQUIRED_ENTRIES, b3.REQUIRED_ENTRIES, EVAL_ENTRIES)
# Robot-side configuration: thresholds and calibrated p_stage, the robot's own platform, B1's parameters, and for B2
# and B3 the M02 entries the estimator reads, the M03 map entries, the round schedule and B2's and B3's parameters.
# World and emulator parameters (map, targets, perception, channel, calibration settings, the simulator's drift and
# closure noise) never reach a controller (E15).
ROBOT_SIDE_PREFIXES = ("SYSTEM_FORMALIZATION.", "MULTI_AGENT_VERIFICATION.", "scenario.robot.", "scenario.b1.",
                       "scenario.slam.s_kf", "scenario.slam.lc_kernel", "scenario.mapping.", "scenario.alloc.",
                       "scenario.b2.")

# M25 records of the row 7a baselines (ERROR_CONFIG_LOGGING §4.2, row 7a change note).
# shortcut: registered here because monitoring.py is outside the row 7a brief; move into monitoring.py when next edited.
for _name, _meaning in {
        "converged": "the live replicas agreed at an exchange x ≤ D_round (CL-17 rule 8 as amended, DECISION_LOG 109)",
        "exchanges": "the convergence exchange x, or null", "count2": "CL-17 integration count (2)",
        "awards": "per live robot: [robot, origin o, frontier id f, c_x, c_y] of its frontier award, or null",
        "flagged": "a failure or an active rule 7 filter anywhere in (k_r, k_{r+1}] (rule 8 amendment E)",
        "writer_connected": "the round-r delivery graph over (k_r, k_r + D_round] is writer-connected (amendment E)",
        "truncated": "the episode ended before the round's last exchange (R5-110)",
        "self_check": "C.2 self-check: the agreed replicas stayed agreed to k_{r+1}; null if flagged or not converged",
        "digests": "per exchange x = 1, 2, ...: [robot, digest] of each live robot's restricted table (amendment G)",
        "mapc_a": "M-MAPC (a): mean over robots of the share of classed cells whose class agrees with GT",
        "cap_exit_steps": "robot-steps whose last CS-1 solve reports converged = false (M02-2)",
        "map_bytes_mean": "map-channel bytes sent per step by all robots, mean over steps (R5-99)",
        "map_bytes_max": "map-channel bytes sent per step by all robots, maximum over steps (R5-99)"}.items():
    monitoring.FIELD_REGISTRY.setdefault(_name, _meaning)
monitoring.RECORD_SCHEMAS.setdefault("cbba_round", frozenset({"round", "converged", "exchanges", "awards", "count2",
                                                              "flagged", "writer_connected", "truncated",
                                                              "self_check", "digests"}))
monitoring.RECORD_SCHEMAS.setdefault("episode_map", frozenset({"mapc_a", "cap_exit_steps", "map_bytes_mean",
                                                               "map_bytes_max"}))
BASELINES = {"b1": b1.B1Controller.for_robot, "b2": b2.B2Controller.for_robot, "b3": b3.B3Controller.for_robot}


@dataclass(frozen=True)
class EpisodeResult:
    digest: str
    metrics: dict[str, Any]
    monitor: Monitor
    v_sim: float          # simulated seconds per wall-clock second (not logged)
    controllers: list


def _ingest(mon: Monitor, res: StepResult) -> None:
    for robot_id, rtype, payload in res.tap.records:
        mon.log_ground_truth(robot_id, res.t, res.k, rtype, payload)


def episode_metrics(mon: Monitor, sim: Simulator, controllers: list) -> dict[str, Any]:
    """M25 metrics computed from ground truth and read-only taps on the controllers' maps."""
    known_free = np.zeros(sim.map.shape, dtype=bool)
    for c in controllers:
        known_free |= c.map.grid == b1.FREE
    reach = sim.map.reachable
    links = {(r["robot"], r["k"], r["payload"]["det_index"]): r["payload"]
             for r in mon.records("detection_link", ground_truth=True)}
    confirmed: set[tuple[int, int]] = set()
    real_hit, decoy_hit = set(), set()
    for r in mon.records("detection"):
        p = r["payload"]
        key = (r["robot"], p["hyp"])
        if p["state"] == "Confirmed" and key not in confirmed:
            confirmed.add(key)
            link = links[(r["robot"], r["k"], p["det_index"])]
            (real_hit if link["is_real"] else decoy_hit).add(link["object_id"])
    poses = mon.records("pose", ground_truth=True)
    trans = mon.records("transmission", ground_truth=True)
    deliv = [r["payload"]["outcome"] for r in mon.records("delivery", ground_truth=True)]
    return {"coverage": float(np.count_nonzero(known_free & reach) / max(1, np.count_nonzero(reach))),
            "n_confirmed": len(confirmed), "n_confirmed_real": len(real_hit), "n_confirmed_decoy": len(decoy_hit),
            "n_real": sum(o.is_real for o in sim.objects), "n_decoy": sum(not o.is_real for o in sim.objects),
            "distance_total": sum(r["payload"]["dist"] for r in poses),
            "energy_total": sum(r["payload"]["energy"] for r in poses),
            "msgs_sent": len(trans), "msgs_delivered": deliv.count("delivered"),
            "msgs_dropped_receiver_dead": deliv.count("receiver_dead")}


def map_metrics(mon: Monitor, sim: Simulator, controllers: list) -> dict[str, Any]:
    """M25 metrics of the mapped baselines (B2, B3), from ground truth and read-only taps on the controllers' maps.

    M-MAPC (a): for each robot, the cells its fused map classes occupied or free, compared with GT occupancy in the
    robot's believed F_W (first order, as CL17_M22_CHECK "truly matched"); the mean over robots with a classed cell."""
    agree = []
    for c in controllers:
        occ, free = c.classes()
        n = int(np.count_nonzero(occ | free))
        if n:
            agree.append(float(np.count_nonzero((occ & sim.map.occupied) | (free & ~sim.map.occupied)) / n))
    per_k: dict[int, int] = {}
    for r in mon.records("step"):
        b = sum(v for key, v in r["payload"]["bytes_by_type"].items() if key.startswith("map/"))
        per_k[r["k"]] = per_k.get(r["k"], 0) + b
    steps = [per_k.get(k, 0) for k in range(sim.k)]
    return {"mapc_a": float(np.mean(agree)) if agree else None,
            "cap_exit_steps": sum(c.cap_exit_steps for c in controllers),
            "map_bytes_mean": float(np.mean(steps)) if steps else 0.0, "map_bytes_max": max(steps, default=0)}


def run_episode(config: Config, seed: int, scenario: Scenario,
                controller_factory: Callable[..., Any] = b1.B1Controller.for_robot) -> EpisodeResult:
    # D6: refuse multi-threaded BLAS before any numerical-library call (ENVIRONMENT_PLAN §5.3, T-18)
    blas, pools = require_single_threaded_blas()
    cls = getattr(controller_factory, "__self__", None)
    config.validate(merge_required(REQUIRED_ENTRIES, getattr(cls, "REQUIRED_ENTRIES", {})), known=KNOWN_ENTRIES)
    sim = Simulator(config)
    wall0 = time.perf_counter()
    res = sim.reset(seed, scenario)
    mon = Monitor(make_header(config.content_hash, seed, scenario.scenario_id, blas, pools))
    _ingest(mon, res)
    robot_cfg = config.view(ROBOT_SIDE_PREFIXES)
    controllers = [controller_factory(i, sim.geometry, robot_cfg) for i in sim.robot_ids]  # no ground truth (E2, E15)
    module = getattr(type(controllers[0]), "MODULE", "B1")
    two_phase = hasattr(controllers[0], "receive")  # B2, B3: every robot merges before any robot acts
    team = getattr(type(controllers[0]), "team_monitor", None)
    team = team() if team else None
    while not sim.done:
        commands, outgoing = {}, []
        if two_phase:  # DECISION_LOG 107 (b): 1. deliver and merge, 2. the M25 round check, 3. act (set_tasks at k_r)
            for i, ctrl in enumerate(controllers):
                for rec in ctrl.receive(res.observations[i], res.deliveries[i]):
                    mon.log(i, res.t, res.k, module, rec["type"], rec["payload"])
            for rec in team.check(controllers, res.k) if team else ():
                mon.log(SYSTEM, res.t, res.k, "M25", rec["type"], rec["payload"])
        for i, ctrl in enumerate(controllers):
            cmd, out, logs = ctrl.act(res.observations[i], res.deliveries[i])
            commands[i] = cmd
            outgoing += out
            for rec in logs:
                mon.log(i, res.t, res.k, module, rec["type"], rec["payload"])
        res = sim.step(commands, outgoing)
        _ingest(mon, res)
    for rec in team.finish() if team else ():  # the round cut off by the episode end (R5-110)
        mon.log(SYSTEM, res.t, res.k, "M25", rec["type"], rec["payload"])
    metrics = episode_metrics(mon, sim, controllers)
    mon.log(SYSTEM, res.t, res.k, "M25", "episode", metrics)
    if two_phase:
        mm = map_metrics(mon, sim, controllers)
        mon.log(SYSTEM, res.t, res.k, "M25", "episode_map", mm)
        metrics = {**metrics, **mm}
    wall = time.perf_counter() - wall0
    return EpisodeResult(mon.digest(), metrics, mon, sim.t / wall if wall > 0 else float("inf"), controllers)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--family", required=True)
    ap.add_argument("--index", type=int, required=True)
    ap.add_argument("--out")
    ap.add_argument("--baseline", choices=sorted(BASELINES), default="b1")
    a = ap.parse_args(argv)
    cfg = Config.load(a.config)
    r = run_episode(cfg, a.seed, Scenario(a.family, a.index), BASELINES[a.baseline])
    if a.out:
        r.monitor.write(a.out)
    print(f"digest {r.digest}\nv_sim {r.v_sim:.1f} sim-s per wall-s")
    for k, v in r.metrics.items():
        print(f"{k} {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
