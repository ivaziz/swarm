"""Unit-tagged quantities for decision rules (TESTING_STRATEGY §2 invariant 13, §5.4; finding F-20).

A unit is a vector of integer exponents over six base dimensions: reward, primitive step, count, nat,
metre, probability. Multiplication and division add and subtract exponents, so a reward rate (reward per
primitive step) times a duration in primitive steps is a reward amount. Addition, subtraction and every
comparison require identical units and raise UnitError otherwise. A plain number counts as dimensionless.
"""
from dataclasses import dataclass
import numbers
import operator

import numpy as np

BASES = ("reward", "step", "count", "nat", "metre", "probability")


class UnitError(TypeError):
    """Two quantities with different unit tags were compared, added or subtracted."""


@dataclass(frozen=True)
class Unit:
    exponents: tuple  # one int per entry of BASES

    def __mul__(self, other):
        return Unit(tuple(a + b for a, b in zip(self.exponents, other.exponents)))

    def __truediv__(self, other):
        return Unit(tuple(a - b for a, b in zip(self.exponents, other.exponents)))

    def __pow__(self, n):
        return Unit(tuple(a * n for a in self.exponents))

    def __str__(self):
        if self in _NAMES:
            return _NAMES[self]
        return "·".join(b if e == 1 else f"{b}^{e}" for b, e in zip(BASES, self.exponents) if e)


def _base(name):
    return Unit(tuple(int(b == name) for b in BASES))


# The seven tags of TESTING_STRATEGY §5.4, plus the primitive step that the reward rate is defined per.
DIMENSIONLESS = Unit((0,) * len(BASES))
REWARD = _base("reward")
STEP = _base("step")
REWARD_RATE = REWARD / STEP
COUNT = _base("count")
NATS = _base("nat")
METRES = _base("metre")
PROBABILITY = _base("probability")
_NAMES = {DIMENSIONLESS: "dimensionless", REWARD: "reward amount", STEP: "primitive step",
          REWARD_RATE: "reward rate per primitive step", COUNT: "count", NATS: "nats",
          METRES: "metres", PROBABILITY: "probability"}
TAGS = (REWARD, REWARD_RATE, COUNT, NATS, METRES, PROBABILITY, DIMENSIONLESS)

_PLAIN = (numbers.Number, np.ndarray, np.generic)


class Quantity:
    """A value (number or numpy array) with a unit tag. The value is read as `.value`; there is no implicit
    float conversion, so a tag is never dropped silently."""

    __slots__ = ("value", "unit")
    __array_ufunc__ = None  # make numpy defer to the reflected operators below instead of looping per element

    def __init__(self, value, unit):
        if not isinstance(unit, Unit):
            raise TypeError(f"unit must be a Unit, got {type(unit).__name__}")
        object.__setattr__(self, "value", value)
        object.__setattr__(self, "unit", unit)

    def __setattr__(self, name, value):
        raise AttributeError("Quantity is immutable")

    def __reduce__(self):
        # rebuild through the constructor: the default protocol sets slots via the blocked __setattr__ (IF-8)
        return (Quantity, (self.value, self.unit))

    def __repr__(self):
        return f"Quantity({self.value!r}, {self.unit})"

    def __hash__(self):
        return hash((self.value, self.unit))

    def _match(self, other, op):
        """Value of `other` after checking that its unit equals ours; NotImplemented for foreign types."""
        if isinstance(other, Quantity):
            unit, value = other.unit, other.value
        elif isinstance(other, _PLAIN):
            unit, value = DIMENSIONLESS, other
        else:
            return NotImplemented
        if unit != self.unit:
            raise UnitError(f"{op} of mismatched units: {self.unit} and {unit}")
        return value

    @staticmethod
    def _split(other):
        if isinstance(other, Quantity):
            return other.value, other.unit
        if isinstance(other, _PLAIN):
            return other, DIMENSIONLESS
        return NotImplemented, None

    def _linear(op, name):
        def f(self, other):
            v = self._match(other, name)
            return v if v is NotImplemented else Quantity(op(self.value, v), self.unit)
        return f

    def _compare(op):
        def f(self, other):
            v = self._match(other, "comparison")
            return v if v is NotImplemented else op(self.value, v)
        return f

    __add__ = _linear(operator.add, "sum")
    __radd__ = _linear(lambda a, b: b + a, "sum")
    __sub__ = _linear(operator.sub, "difference")
    __rsub__ = _linear(lambda a, b: b - a, "difference")
    __lt__ = _compare(operator.lt)
    __le__ = _compare(operator.le)
    __gt__ = _compare(operator.gt)
    __ge__ = _compare(operator.ge)
    __eq__ = _compare(operator.eq)
    __ne__ = _compare(operator.ne)
    del _linear, _compare

    def __neg__(self):
        return Quantity(-self.value, self.unit)

    def __abs__(self):
        return Quantity(abs(self.value), self.unit)

    def __mul__(self, other):
        v, u = self._split(other)
        return v if v is NotImplemented else Quantity(self.value * v, self.unit * u)

    __rmul__ = __mul__

    def __truediv__(self, other):
        v, u = self._split(other)
        return v if v is NotImplemented else Quantity(self.value / v, self.unit / u)

    def __rtruediv__(self, other):
        v, u = self._split(other)
        return v if v is NotImplemented else Quantity(v / self.value, u / self.unit)

    def __pow__(self, n):
        if not isinstance(n, int):
            raise UnitError(f"only integer powers keep a unit tag, got {n!r}")
        return Quantity(self.value ** n, self.unit ** n)
