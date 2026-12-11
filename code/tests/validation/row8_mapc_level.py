"""Row 8 (P3_BRIEFS): the M-MAPC (a) level of SCN-01 from the B1 runs, and B2/B3 scored against it.

Not collected by pytest (no test_ prefix). Procedure CAL-MAPC-1 [PROPOSED]: run B1 on the fixture's scenario and seeds
with the shipped configuration, score each run with run.map_metrics (the M-MAPC (a) of B2 and B3), applied to B1's
own map classes, and take the minimum over the runs. B2 and B3 are then run through row7b_harness at ENG-0 drift
(``eng0``) and at zero drift (``drift0``). Ground truth is read offline, on the M25 side.

    cd code && PYTHONPATH=src .venv/bin/python -m tests.validation.row8_mapc_level > results/ROW8-MAPC-LEVEL.log
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import tomllib  # noqa: E402
from pathlib import Path  # noqa: E402
from types import SimpleNamespace  # noqa: E402

FIXTURE = Path(__file__).resolve().parents[2] / "configs" / "scenarios" / "SCN-01.toml"


def load_fixture():
    with open(FIXTURE, "rb") as f:
        return tomllib.load(f)


def scn01_mapc_pass(m, level):
    """SCN-01 M-MAPC (a) pass rule (CAL-MAPC-1): strictly above the level. A missing value (None) fails."""
    return m is not None and m > level


def b1_mapc_a(seed, family, index):
    """M-MAPC (a) of one B1 run. B1 classes every seen cell of its combined grid (own and peers) occupied or free."""
    from swarmsim.baselines import b1
    from swarmsim.config import Config
    from swarmsim.run import map_metrics, run_episode
    from swarmsim.simulator import Scenario, Simulator

    from .row7b_harness import CONFIG

    cfg = Config.load(CONFIG)
    r = run_episode(cfg, seed, Scenario(family, index))
    sim = Simulator(cfg)
    sim.reset(seed, Scenario(family, index))  # GT occupancy only; the same seed gives the same placed map
    views = [SimpleNamespace(classes=lambda c=c: (c.map.grid == b1.OCC, c.map.grid == b1.FREE), cap_exit_steps=0)
             for c in r.controllers]
    return map_metrics(r.monitor, sim, views)["mapc_a"], r.metrics["coverage"]


def main():
    from .row7b_harness import run

    fx = load_fixture()
    sc, level = fx["scenario"], fx["scenario"]["eval"]["mapc_a_level"]["value"]
    seeds, family, index = sc["seeds"], sc["family"], sc["index"]
    vals = {}
    for s in seeds:
        vals[s], cov = b1_mapc_a(s, family, index)
        print(f"B1 seed {s} {family}/{index} coverage {cov!r} mapc_a {vals[s]!r}")
    print(f"CAL-MAPC-1 level = min over seeds = {min(vals.values())!r}; fixture value {level!r}; "
          f"{'equal' if min(vals.values()) == level else 'DIFFERENT'}")
    for name in ("b2", "b3"):
        for variant in ("eng0", "drift0"):
            for s in seeds:
                out = run(name, s, variant, family, index)
                verdict = "above" if scn01_mapc_pass(out["mapc_a_raw"], level) else "NOT above"
                print(f"SCORE {name} {variant} seed {s} mapc_a {out['mapc_a']} {verdict} {level!r}")


if __name__ == "__main__":
    main()
