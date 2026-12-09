"""M05 Independent Intelligence Core: owns ξ_i, sequences SF-2 and SF-3, runs the macro-step lifecycle.

One Core per robot and nothing shared: each Core builds its own operators and strategy logic from factories, and
ξ_i values are copied in and out (state.fresh), so no mutable object is shared between robots
(IMPLEMENTATION_ROADMAP Phase 2 risk).
The Core has no reference to any other robot. Peers reach ξ_i only through delivered messages that i's own
operators evaluate ((I1)-(I3)).

Per primitive step: ``act()`` gives a_{i,t} = (u, c) from ξ_{i,t} (SF-2), the simulator steps, and
``update(obs, deliveries)`` applies ξ_{i,t+1} = 𝕌_i(ξ_{i,t}, a_{i,t}, o_{i,t+1}) (SF-1) as the composition SF-3.
Each operator reads the snapshot of ξ_{i,t} and the outputs of the operators before it, and returns new values for
the fields it owns (state.OWNER). The Core writes them; operators never write ξ themselves.

Operator interface: ``init() -> {field: value}`` (no arguments, so ξ_{i,0} cannot depend on the robot: II-1) and
``update(xi_t, action, obs, deliveries, earlier) -> {field: value}``. Strategy interface: ``init_z()``,
``select(xi, rng) -> z`` (π^B), ``act(xi, z, rng) -> command`` (π^Q), ``communicate(xi) -> messages`` (π^C) and
``terminate(xi, elapsed) -> bool`` with ``elapsed`` in primitive steps.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np

from ..units import STEP, Quantity
from .state import OWNER, InvariantViolation, Xi, fresh

SF3_ORDER = ("map", "verify", "trust", "recon", "mem", "learn", "lex")  # 𝕌^lex ∘ … ∘ 𝕌^map: map runs first


@dataclass(frozen=True)
class Action:
    u: Any                 # motion command towards the goal
    c: tuple[Any, ...]     # outgoing messages, empty for silence


class Core:
    def __init__(self, identity: int, seed: int, pose: Any, operators: Callable[[], Mapping[str, Any]],
                 strategy: Callable[[], Any], log: Callable[[str, dict], None] | None = None) -> None:
        self.identity = identity
        self.ops = dict(operators())
        if set(self.ops) != set(SF3_ORDER):
            raise InvariantViolation(f"operators must be exactly {SF3_ORDER}, got {tuple(self.ops)}")
        self.strategy = strategy()
        self._log = log
        self.rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed)))  # ζ_i only, never shared
        init: dict[str, Any] = {"identity": identity, "seed": seed, "x": pose, "z": self.strategy.init_z()}
        for name in SF3_ORDER:
            for f, v in self.ops[name].init().items():
                self._check(name, f)
                init.setdefault(f, v)
        self.xi = Xi(init)  # raises if an operator left a field uninitialised
        self.k = 0                                   # macro-step index
        self.elapsed = Quantity(0, STEP)              # primitive steps in the current macro-step
        self.active = False
        self.events: list[tuple[str, int, Any]] = []  # ("macro_start" | "macro_end", k, z)
        self._last: Action | None = None

    def _check(self, operator: str, field: str) -> None:
        if OWNER.get(field) != operator:
            self._violation(f"operator {operator!r} returned field {field!r} it does not own")

    def _violation(self, msg: str) -> None:
        if self._log is not None:
            self._log("invariant_violation", {"robot": self.identity, "reason": msg})  # M25 (M05 failure condition)
        raise InvariantViolation(msg)

    def _commit(self, operator: str, field: str, value: Any) -> None:
        try:
            self.xi.commit(self.identity, operator, field, value)
        except InvariantViolation as e:
            self._violation(str(e))

    def act(self) -> Action:
        if not self.active:
            self._commit("macro", "z", self.strategy.select(self.xi.snapshot(), self.rng))
            self.active, self.elapsed = True, Quantity(0, STEP)
            self.events.append(("macro_start", self.k, self.xi.snapshot()["z"]))
        xi = self.xi.snapshot()
        self._last = Action(self.strategy.act(xi, xi["z"], self.rng), tuple(self.strategy.communicate(xi)))
        return self._last

    def update(self, obs: Any, deliveries: Sequence[Any]) -> None:
        if self._last is None:
            raise InvariantViolation("update() before act(): SF-1 needs a_{i,t}")
        xi_t, earlier = self.xi.snapshot(), {}  # every operator reads ξ_{i,t}, not a partly updated ξ
        for name in SF3_ORDER:
            out = dict(self.ops[name].update(xi_t, self._last, obs, tuple(deliveries), fresh(earlier)))
            for f, v in out.items():
                self._check(name, f)
                self._commit(name, f, v)
            earlier[name] = fresh(out)
        self._last = None
        self.elapsed = self.elapsed + Quantity(1, STEP)
        if self.strategy.terminate(self.xi.snapshot(), self.elapsed):
            self.events.append(("macro_end", self.k, self.xi.snapshot()["z"]))
            self.k += 1
            self.active = False

    def digest(self, exclude: tuple[str, ...] = ()) -> str:
        return self.xi.digest(exclude)

