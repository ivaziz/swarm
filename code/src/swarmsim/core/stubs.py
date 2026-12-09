"""Stub operators and stub strategy logic for P2 (IMPLEMENTATION_ROADMAP Phase 2 deliverable: "robot-agent framework
with stub modules"). They are replaced module by module from P3 on. They hold no model parameter: each stub either
records a count from its own robot's observation or delivered messages, or leaves its field unchanged.
"""
from __future__ import annotations

from ..robot import Command
from ..units import COUNT, DIMENSIONLESS, METRES, Quantity

# CONTEXTUAL_BANDITS §2: four dimensions (exp, risk, plan, info), default L_d = 3 levels each.
LEVELS = (3, 3, 3, 3)


def pose_of(estimate) -> tuple[Quantity, Quantity, Quantity]:
    """x_{i,t} from the M04 estimate: metres, metres, radians (dimensionless)."""
    return Quantity(estimate.x, METRES), Quantity(estimate.y, METRES), Quantity(estimate.theta, DIMENSIONLESS)


class StubMap:
    def init(self):
        return {"m": Quantity(0, COUNT)}

    def update(self, xi, action, obs, deliveries, earlier):
        return {"m": xi["m"] + Quantity(int(obs.scan_hits.sum()), COUNT), "x": pose_of(obs.estimate)}


class StubVerify:
    def init(self):
        return {"b": Quantity(0, COUNT)}

    def update(self, xi, action, obs, deliveries, earlier):
        return {"b": xi["b"] + Quantity(len(obs.detections), COUNT)}


class StubRecon:
    """𝓚_i as a grow-only set of received record ids: a peer's record is a proposal that i's merge joins (I3)."""

    def init(self):
        return {"K": frozenset()}

    def update(self, xi, action, obs, deliveries, earlier):
        return {"K": xi["K"] | {m.msg_id for m in deliveries}}


class StubMem:
    def init(self):
        return {"H": Quantity(0, COUNT)}

    def update(self, xi, action, obs, deliveries, earlier):
        return {"H": xi["H"] + Quantity(1, COUNT)}


class StubUnchanged:
    def __init__(self, field):
        self.field = field

    def init(self):
        return {self.field: {}}

    def update(self, xi, action, obs, deliveries, earlier):
        return {}


def stub_operators():
    return {"map": StubMap(), "verify": StubVerify(), "trust": StubUnchanged("T"), "recon": StubRecon(),
            "mem": StubMem(), "learn": StubUnchanged("Theta"), "lex": StubUnchanged("Lambda")}


class StubStrategy:
    """π^B draws each dimension's level uniformly from ζ_i's generator, π^Q stands still, π^C stays silent.
    ``macro_len`` (primitive steps per macro-step, a Quantity in STEP) is a stub setting of the caller, not a model
    parameter: real termination is the option termination of M09 (P4)."""

    def __init__(self, macro_len: Quantity):
        self.macro_len = macro_len

    def init_z(self):
        return None

    def select(self, xi, rng):
        return tuple(int(rng.integers(n)) for n in LEVELS)

    def act(self, xi, z, rng):
        return Command(0.0, 0.0)

    def communicate(self, xi):
        return ()

    def terminate(self, xi, elapsed):
        return elapsed >= self.macro_len
