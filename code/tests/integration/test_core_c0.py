"""M05 completion condition (IMPLEMENTATION_ROADMAP Phase 2): control C0 shows D ≈ 0 with stub strategy logic.

C0 (EXPERIMENTAL_DESIGN §4; INDEPENDENT_INTELLIGENCE §6): identical seeds and start poses, no communication. The
simulator places robots at distinct depot cells, so each robot runs in its own copy of the world (same run seed,
same scenario) as robot 0. That gives identical start poses and observation noise and no channel between robots.

D is BD-1/BD-2, written here as the test oracle; M07 (P4) owns the production estimator. With identical profiles
every JS term is exactly 0, for any ε_L > 0 and any window, so the check is D == 0 nats, not a tolerance. The ε_L
values below are arbitrary test inputs, not calibrated values. The window is the whole run.
"""
import numpy as np
import pytest

from swarmsim.core import Core
from swarmsim.core.stubs import LEVELS, StubStrategy, pose_of, stub_operators
from swarmsim.simulator import Scenario, Simulator
from swarmsim.streams import robot_seed
from swarmsim.units import NATS, STEP, Quantity

pytestmark = [pytest.mark.gate("P2"), pytest.mark.integration]
SEED, STEPS, N = 4, 80, 3
ZERO = Quantity(0.0, NATS)


def js(p, q):
    m = 0.5 * (p + q)
    return Quantity(float(0.5 * np.sum(p * np.log(p / m)) + 0.5 * np.sum(q * np.log(q / m))), NATS)


def diversity(selections, eps_l):
    """BD-2 over BD-1 profiles; selections[i] is robot i's list of strategies z."""
    d = ZERO
    for dim, L in enumerate(LEVELS):
        p = [(np.bincount([z[dim] for z in sel], minlength=L) + eps_l) / (len(sel) + L * eps_l) for sel in selections]
        pairs = sum((js(p[a], p[b]) for a in range(N) for b in range(a + 1, N)), start=ZERO)
        d = d + pairs * (2 / (N * (N - 1)))
    return d * (1 / len(LEVELS))


def run_c0(cfg, seeds):
    cores, sims, res = [], [], []
    for i in range(N):
        sim = Simulator(cfg)
        r = sim.reset(SEED, Scenario("train", 1))
        sims.append(sim)
        res.append(r)
        cores.append(Core(i, seeds[i], pose_of(r.observations[0].estimate), stub_operators,
                          lambda: StubStrategy(Quantity(4, STEP))))
    for _ in range(STEPS):
        for i, c in enumerate(cores):
            a = c.act()
            assert a.c == ()  # no communication
            r = sims[i].step({0: a.u}, [])
            c.update(r.observations[0], r.deliveries[0])
    return cores, [[z for kind, _, z in c.events if kind == "macro_start"] for c in cores]


@pytest.mark.parametrize("eps_l", [0.5, 1.0])
def test_c0_identical_seeds_and_poses_give_zero_diversity(eng_config, eps_l):
    zeta = robot_seed(SEED, 0)
    cores, sel = run_c0(eng_config, [zeta] * N)
    assert len(sel[0]) == STEPS // 4
    assert diversity(sel, eps_l) == ZERO
    assert len({c.digest(("identity",)) for c in cores}) == 1  # the whole ξ_T agrees, pose and seed included


@pytest.mark.parametrize("eps_l", [0.5, 1.0])
def test_control_independent_seeds_give_positive_diversity(eng_config, eps_l):
    """Sensitivity: the same set-up with ζ_i from the run seed must show D > 0, or the C0 check proves nothing."""
    _, sel = run_c0(eng_config, [robot_seed(SEED, i) for i in range(N)])
    assert diversity(sel, eps_l) > ZERO
