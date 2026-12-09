"""Frozen oracle T-33 (MS1_STAGE_A_FROZEN_DESIGN_v2; TESTING_STRATEGY §2 invariant 13, §5.4; finding F-20).

Every compared or summed quantity carries a unit tag; arithmetic propagates units; mismatched units cause
an error. Oracle: exact. Fault injection: compare metres with reward, or add reward rate to reward amount.
"""
import itertools
import operator

import numpy as np
import pytest

from swarmsim.units import (COUNT, DIMENSIONLESS, METRES, NATS, PROBABILITY, REWARD, REWARD_RATE, STEP,
                            TAGS, Quantity, UnitError)

pytestmark = pytest.mark.gate("P2")

COMPARISONS = (operator.lt, operator.le, operator.gt, operator.ge, operator.eq, operator.ne)
SEVEN = {REWARD: "reward amount", REWARD_RATE: "reward rate per primitive step", COUNT: "count",
         NATS: "nats", METRES: "metres", PROBABILITY: "probability", DIMENSIONLESS: "dimensionless"}


def test_the_seven_tags_of_5_4_exist_and_are_distinct():
    assert set(TAGS) == set(SEVEN) and len(set(TAGS)) == 7
    assert {str(t) for t in TAGS} == set(SEVEN.values())


@pytest.mark.parametrize("op", COMPARISONS)
def test_fault_metres_compared_with_reward_raises(op):
    with pytest.raises(UnitError):
        op(Quantity(1.0, METRES), Quantity(1.0, REWARD))


@pytest.mark.parametrize("op", (operator.add, operator.sub))
def test_fault_reward_rate_added_to_reward_amount_raises(op):
    with pytest.raises(UnitError):
        op(Quantity(0.5, REWARD_RATE), Quantity(3.0, REWARD))
    with pytest.raises(UnitError):
        op(Quantity(3.0, REWARD), Quantity(0.5, REWARD_RATE))


@pytest.mark.parametrize("a,b", list(itertools.permutations(TAGS, 2)))
def test_every_mismatched_pair_raises_on_sum_and_comparison(a, b):
    x, y = Quantity(1.0, a), Quantity(1.0, b)
    for op in (operator.add, operator.sub) + COMPARISONS:
        with pytest.raises(UnitError):
            op(x, y)


@pytest.mark.parametrize("tag", [t for t in TAGS if t != DIMENSIONLESS])
def test_plain_number_is_dimensionless_and_mismatches_a_tag(tag):
    q = Quantity(1.0, tag)
    for op in (operator.add, operator.sub) + COMPARISONS:
        with pytest.raises(UnitError):
            op(q, 0)
        with pytest.raises(UnitError):
            op(0, q)
    with pytest.raises(UnitError):
        sum([q, q])  # builtin sum starts from the dimensionless 0


@pytest.mark.parametrize("tag", TAGS)
def test_matched_sum_and_comparison_keep_the_tag(tag):
    a, b = Quantity(2.0, tag), Quantity(0.5, tag)
    assert a + b == Quantity(2.5, tag) and (a + b).unit == tag
    assert (a - b).unit == tag and (-a).unit == tag and abs(-a) == a
    assert sum([a, b], Quantity(0.0, tag)) == Quantity(2.5, tag)
    assert a > b and a >= b and b < a and b <= a and a != b and not a == b


def test_products_and_quotients_propagate_tags():
    rate, steps = Quantity(0.5, REWARD_RATE), Quantity(4, STEP)
    assert rate * steps == Quantity(2.0, REWARD)                # rate x duration = amount
    assert Quantity(2.0, REWARD) / steps == rate                 # amount / duration = rate
    assert (2 * Quantity(1.5, METRES)).unit == METRES           # dimensionless scale keeps the tag
    assert (Quantity(3.0, NATS) / 2).unit == NATS
    assert (Quantity(3.0, COUNT) / Quantity(1.0, COUNT)).unit == DIMENSIONLESS
    assert (1 / Quantity(2.0, STEP)) * Quantity(1.0, REWARD) == rate
    assert (Quantity(2.0, METRES) ** 2).unit == METRES * METRES
    assert (Quantity(2.0, METRES) ** 0).unit == DIMENSIONLESS
    # the MP-1 defect of audit A18 #4: a rate compared with a total is caught, the total over the window is not
    window = Quantity(10, STEP)
    with pytest.raises(UnitError):
        Quantity(0.5, REWARD_RATE) < Quantity(4.0, REWARD)
    assert Quantity(0.5, REWARD_RATE) * window > Quantity(4.0, REWARD)


def test_compound_units_also_refuse_mismatch():
    price = Quantity(0.2, REWARD / NATS)                       # e.g. a price in reward units per nat
    assert price * Quantity(5.0, NATS) == Quantity(1.0, REWARD)
    with pytest.raises(UnitError):
        price + Quantity(0.2, REWARD)
    with pytest.raises(UnitError):
        Quantity(0.5, PROBABILITY) * Quantity(2.0, REWARD) < Quantity(1.0, REWARD)


def test_non_integer_power_refused():
    with pytest.raises(UnitError):
        Quantity(4.0, METRES) ** 0.5


def test_numpy_values_and_operands():
    v = Quantity(np.array([1.0, 2.0]), REWARD)
    assert ((v + v).value == [2.0, 4.0]).all() and (v + v).unit == REWARD
    w = np.array([2.0, 3.0]) * v                                  # numpy defers to Quantity
    assert isinstance(w, Quantity) and w.unit == REWARD and (w.value == [2.0, 6.0]).all()
    with pytest.raises(UnitError):
        v + np.float64(1.0)
    with pytest.raises(UnitError):
        np.array([1.0, 1.0]) < v


def test_quantity_is_immutable_and_needs_a_unit():
    q = Quantity(1.0, REWARD)
    with pytest.raises(AttributeError):
        q.value = 2.0
    with pytest.raises(TypeError):
        Quantity(1.0, "reward")
    assert q != "reward" and hash(q) == hash(Quantity(1.0, REWARD))
