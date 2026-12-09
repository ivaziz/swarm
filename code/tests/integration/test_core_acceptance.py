"""M05 acceptance on the Phase 1 simulator (IMPLEMENTATION_ROADMAP Phase 2): "ξ_{i,0} hashes equal across robots
except for the identity, pose and seed fields. Write-access audit passes." The completion condition, control C0, is
in test_core_c0.py."""
import pytest

from swarmsim.channel import BROADCAST
from swarmsim.core import II1_EXCLUDED, OWNER, SF3_ORDER, Core
from swarmsim.core.stubs import StubStrategy, pose_of, stub_operators
from swarmsim.messages import MapDelta
from swarmsim.simulator import Outgoing, Scenario, Simulator
from swarmsim.streams import robot_seed
from swarmsim.units import STEP, Quantity

pytestmark = [pytest.mark.gate("P2"), pytest.mark.integration]
SEED, STEPS = 3, 40


class Chatty(StubStrategy):
    """Stub that broadcasts an empty map record every step, so peers' records reach every robot."""

    def __init__(self, i):
        super().__init__(Quantity(5, STEP))
        self.i = i

    def communicate(self, xi):
        return (Outgoing(self.i, BROADCAST, MapDelta((), (), False)),)


def start(cfg):
    sim = Simulator(cfg)
    res = sim.reset(SEED, Scenario("train", 0))
    cores = [Core(i, robot_seed(SEED, i), pose_of(res.observations[i].estimate), stub_operators,
                  lambda i=i: Chatty(i)) for i in sim.robot_ids]
    return sim, cores


def test_initial_xi_hashes_equal_except_identity_pose_seed(eng_config):
    _, cores = start(eng_config)
    assert len({c.digest(II1_EXCLUDED) for c in cores}) == 1
    assert len({c.digest() for c in cores}) == len(cores)  # the excluded fields do differ


def test_write_access_audit_passes_over_an_episode(eng_config):
    sim, cores = start(eng_config)
    for _ in range(STEPS):
        acts = {c.identity: c.act() for c in cores}
        res = sim.step({i: a.u for i, a in acts.items()}, [m for a in acts.values() for m in a.c])
        for c in cores:
            c.update(res.observations[c.identity], res.deliveries[c.identity])
    for c in cores:
        audit = c.xi.audit
        assert all(w == c.identity and OWNER[f] == op for w, op, f in audit)
        assert {op for _, op, _ in audit} == set(SF3_ORDER) - {"trust", "learn", "lex"} | {"macro"}  # stubs that write
        assert {op for _, op, f in audit if f == "K"} == {"recon"}
        peers = {s for s, _ in c.xi.snapshot()["K"]}
        assert peers and c.identity not in peers  # peer records arrived, and only through i's own merge
