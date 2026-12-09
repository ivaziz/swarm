"""ξ_i container with write-access control and the II-1 hash (M05; INDEPENDENT_INTELLIGENCE II-1, (I1)-(I3)).

ξ_{i,t} = (m, x, b^𝒢, 𝓗, 𝓚, T, Λ, Θ, z) (SF-1), plus the identity i and the seed ζ_i. Every field has exactly
one writer, an operator of SF-3 or the macro-step lifecycle, and only the robot that owns ξ_i may write it. A write
that breaks either rule raises InvariantViolation. Every accepted write is appended to an audit log. Values are
copied (fresh) on the way in and on the way out, so no caller can keep a reference into ξ_i.
"""
from __future__ import annotations

import dataclasses
import hashlib
from collections.abc import Mapping
from types import MappingProxyType
from typing import Any

import numpy as np

from ..units import Quantity

# field -> the only operator allowed to write it (SF-3 operators, plus "macro" for z_{i,k}). None: set once at init.
OWNER: Mapping[str, str | None] = MappingProxyType({
    "identity": None, "seed": None,
    "m": "map", "x": "map",     # 𝕌^map: map belief and own pose
    "b": "verify",              # 𝕌^verify: b^𝒢 target beliefs
    "T": "trust",               # 𝕌^trust
    "K": "recon",               # 𝕌^recon: the replica is written by i's merge operator only (I3)
    "H": "mem",                 # 𝕌^mem: private memory (I2)
    "Theta": "learn",           # 𝕌^learn: learner parameters (I1)
    "Lambda": "lex",            # 𝕌^lex
    "z": "macro",               # active strategy, set by the macro-step lifecycle from π^B (SF-2)
})
FIELDS = tuple(OWNER)
II1_EXCLUDED = ("identity", "x", "seed")  # II-1: identity label, start pose, seed


class InvariantViolation(AssertionError):
    """A write broke (I1)-(I3) or the SF-3 field ownership."""


class Xi:
    __slots__ = ("_v", "audit")

    def __init__(self, values: Mapping[str, Any]) -> None:
        if set(values) != set(FIELDS):
            raise InvariantViolation(f"ξ needs exactly the fields {FIELDS}, got {sorted(values)}")
        self._v = {f: fresh(values[f]) for f in FIELDS}
        self.audit: list[tuple[int, str, str]] = []  # (writer robot, operator, field)

    @property
    def identity(self) -> int:
        return self._v["identity"]

    def snapshot(self) -> Mapping[str, Any]:
        """Read-only copy: mutating it never reaches ξ."""
        return MappingProxyType(fresh(self._v))

    def commit(self, writer: int, operator: str, field: str, value: Any) -> None:
        if writer != self.identity:
            raise InvariantViolation(f"robot {writer} tried to write {field} of robot {self.identity} ((I1)-(I3))")
        if field not in OWNER or OWNER[field] is None or OWNER[field] != operator:
            raise InvariantViolation(f"operator {operator!r} may not write {field!r} (owner {OWNER.get(field)!r})")
        self._v[field] = fresh(value)
        self.audit.append((writer, operator, field))

    def digest(self, exclude: tuple[str, ...] = ()) -> str:
        return xi_hash(self._v, exclude)


def fresh(v: Any) -> Any:
    """Copy that shares no mutable object with `v`, over the same value types as _canon.
    copy.deepcopy cannot be used: Quantity blocks the attribute writes deepcopy reconstructs it with."""
    if v is None or isinstance(v, (bool, int, float, str, np.generic)):
        return v
    if isinstance(v, Quantity):
        return Quantity(fresh(v.value), v.unit)
    if isinstance(v, np.ndarray):
        return v.copy()
    if isinstance(v, Mapping):
        return {fresh(k): fresh(x) for k, x in v.items()}
    if isinstance(v, (tuple, list, set, frozenset)):
        return type(v)(fresh(x) for x in v)
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        return dataclasses.replace(v, **{f.name: fresh(getattr(v, f.name)) for f in dataclasses.fields(v) if f.init})
    raise TypeError(f"ξ cannot hold a {type(v).__name__}")


def _canon(v: Any) -> Any:
    """Deterministic, type-tagged form of a value; anything unknown raises rather than hashing by identity."""
    if v is None or isinstance(v, (bool, str)):
        return v
    if isinstance(v, (int, np.integer)):
        return ("i", int(v))
    if isinstance(v, (float, np.floating)):
        return ("f", float(v).hex())
    if isinstance(v, Quantity):
        return ("Q", _canon(v.value), v.unit.exponents)
    if isinstance(v, np.ndarray):
        return ("A", str(v.dtype), v.shape, v.tobytes().hex())
    if isinstance(v, Mapping):
        return ("D", tuple(sorted(((_canon(k), _canon(x)) for k, x in v.items()), key=repr)))
    if isinstance(v, (set, frozenset)):
        return ("S", tuple(sorted((_canon(x) for x in v), key=repr)))
    if isinstance(v, (tuple, list)):
        return (type(v).__name__, tuple(_canon(x) for x in v))
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        return (type(v).__name__, tuple((f.name, _canon(getattr(v, f.name))) for f in dataclasses.fields(v)))
    raise TypeError(f"no canonical form for {type(v).__name__}")


def xi_hash(values: Mapping[str, Any], exclude: tuple[str, ...] = ()) -> str:
    return hashlib.sha256(repr(tuple((f, _canon(values[f])) for f in FIELDS if f not in exclude)).encode()).hexdigest()
