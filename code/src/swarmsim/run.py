"""Episode runner: B1 on the simulator, logged by M25 (task 1.13 integration, task 1.15 v_sim).

The ground-truth tap goes to M25 only. Robot controllers receive their own observation and deliveries. Wall-clock
time is measured outside the logs (for v_sim only), so it cannot affect the log digest.

    python -m swarmsim.run --config configs/engineering_v0.toml --seed 1 --family train --index 0 [--out DIR]
"""
from __future__ import annotations

import argparse
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np

from . import calibration
from .baselines import b1
from .config import Config, merge_required
from .monitoring import SYSTEM, Monitor, make_header
from .simulator import REQUIRED_ENTRIES as SIM_REQUIRED
from .simulator import Scenario, Simulator, StepResult
from .streams import require_single_threaded_blas

REQUIRED_ENTRIES = merge_required(SIM_REQUIRED, b1.REQUIRED_ENTRIES, calibration.REQUIRED_ENTRIES)
KNOWN_ENTRIES = REQUIRED_ENTRIES  # every entry the P1 code base defines (E5)
# Robot-side configuration: thresholds and calibrated p_stage, the robot's own platform, and B1's parameters. World
# and emulator parameters (map, targets, perception, channel, calibration settings) never reach a controller (E15).
ROBOT_SIDE_PREFIXES = ("SYSTEM_FORMALIZATION.", "MULTI_AGENT_VERIFICATION.", "scenario.robot.", "scenario.b1.")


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


def run_episode(config: Config, seed: int, scenario: Scenario,
                controller_factory: Callable[..., Any] = b1.B1Controller.for_robot) -> EpisodeResult:
    # D6: refuse multi-threaded BLAS before any numerical-library call (ENVIRONMENT_PLAN §5.3, T-18)
    blas, pools = require_single_threaded_blas()
    config.validate(REQUIRED_ENTRIES, known=KNOWN_ENTRIES)
    sim = Simulator(config)
    wall0 = time.perf_counter()
    res = sim.reset(seed, scenario)
    mon = Monitor(make_header(config.content_hash, seed, scenario.scenario_id, blas, pools))
    _ingest(mon, res)
    robot_cfg = config.view(ROBOT_SIDE_PREFIXES)
    controllers = [controller_factory(i, sim.geometry, robot_cfg) for i in sim.robot_ids]  # no ground truth (E2, E15)
    while not sim.done:
        commands, outgoing = {}, []
        for i, ctrl in enumerate(controllers):
            cmd, out, logs = ctrl.act(res.observations[i], res.deliveries[i])
            commands[i] = cmd
            outgoing += out
            for rec in logs:
                mon.log(i, res.t, res.k, "B1", rec["type"], rec["payload"])
        res = sim.step(commands, outgoing)
        _ingest(mon, res)
    metrics = episode_metrics(mon, sim, controllers)
    mon.log(SYSTEM, res.t, res.k, "M25", "episode", metrics)
    wall = time.perf_counter() - wall0
    return EpisodeResult(mon.digest(), metrics, mon, sim.t / wall if wall > 0 else float("inf"), controllers)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--family", required=True)
    ap.add_argument("--index", type=int, required=True)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    cfg = Config.load(a.config)
    r = run_episode(cfg, a.seed, Scenario(a.family, a.index))
    if a.out:
        r.monitor.write(a.out)
    print(f"digest {r.digest}\nv_sim {r.v_sim:.1f} sim-s per wall-s")
    for k, v in r.metrics.items():
        print(f"{k} {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
