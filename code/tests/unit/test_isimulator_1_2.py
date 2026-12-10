"""ISimulator 1.2: ``deployment_plan()`` (DECISION_LOG 89). Oracles: the poses ``reset`` gives the robots, and
IMapProvider 1.1 ``CSlamMap.from_config(deployment_plan=...)`` with ``get_transform`` at k = 0 (DECISION_LOG 86 (a))."""
from pathlib import Path
from types import MappingProxyType

import numpy as np
import pytest

from swarmsim import cslam
from swarmsim.config import Config
from swarmsim.core.state import fresh
from swarmsim.simulator import Scenario, Simulator
from swarmsim.units import DIMENSIONLESS, METRES

pytestmark = pytest.mark.gate("P3")
CONFIG = Path(__file__).resolve().parents[2] / "configs" / "engineering_v0.toml"


def reset(seed=1):
    cfg = Config.load(CONFIG)
    sim = Simulator(cfg)
    return cfg, sim, sim.reset(seed, Scenario("train", 0))


def test_plan_equals_reset_poses_and_does_not_follow_the_robots():
    _, sim, _ = reset()
    plan = sim.deployment_plan()
    assert list(plan) == list(sim.robot_ids)
    for i, (x, y, th) in plan.items():
        assert (x.unit, y.unit, th.unit) == (METRES, METRES, DIMENSIONLESS)
        r = sim.robots[i]
        assert (x.value, y.value, th.value) == (r.x, r.y, r.theta) and th.value == 0.0
    for _ in range(5):
        sim.step({}, [])
    assert sim.deployment_plan() == plan  # the start plan, not a pose tap


def test_plan_is_accepted_by_cslam_and_gives_prior_only_transforms_at_k0():
    cfg, sim, res = reset()
    plan = sim.deployment_plan()
    for i in sim.robot_ids:
        op = cslam.CSlamMap.from_config(cfg, deployment_plan=plan)
        xi = {"m": op.init()["m"], "x": plan[i]}
        m = op.update(MappingProxyType(fresh(xi)), None, res.observations[i], (), {})["m"]
        assert m["k"] == 0 and set(m["graphs"]) == {i}
        for j in sim.robot_ids:
            if j == i:
                continue
            t = cslam.get_transform(m, i, j)
            want = cslam.between(np.array([q.value for q in plan[i]]), np.array([q.value for q in plan[j]]))[0]
            assert t.status == "prior-only"
            assert np.allclose([t.tx.value, t.ty.value, t.phi.value], want)
