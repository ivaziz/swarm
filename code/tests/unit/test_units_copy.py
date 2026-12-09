"""IF-8 (DECISION_LOG 58): a Quantity survives copy.deepcopy and a pickle round trip with value and unit
kept, stays immutable, and still raises UnitError on a mismatched unit."""
import copy
import pickle

import numpy as np
import pytest

from swarmsim.units import METRES, REWARD, REWARD_RATE, TAGS, Quantity, UnitError

pytestmark = pytest.mark.gate("P2")

COPIES = {"deepcopy": copy.deepcopy, "pickle": lambda q: pickle.loads(pickle.dumps(q))}
VALUES = {"scalar": 2.5, "array": np.array([0.0, 1.5, -3.0])}


@pytest.fixture(params=list(COPIES))
def roundtrip(request):
    return COPIES[request.param]


@pytest.mark.parametrize("value", list(VALUES.values()), ids=list(VALUES))
def test_value_and_unit_kept(roundtrip, value):
    q = Quantity(value, REWARD_RATE)
    c = roundtrip(q)
    assert type(c) is Quantity and c.unit == REWARD_RATE and str(c.unit) == str(REWARD_RATE)
    np.testing.assert_array_equal(c.value, value)
    assert type(c.value) is type(value)


def test_deepcopy_does_not_share_the_array():
    q = Quantity(np.array([1.0, 2.0]), METRES)
    assert copy.deepcopy(q).value is not q.value


@pytest.mark.parametrize("value", list(VALUES.values()), ids=list(VALUES))
def test_copy_is_still_immutable(roundtrip, value):
    c = roundtrip(Quantity(value, REWARD))
    for name in ("value", "unit", "other"):
        with pytest.raises(AttributeError, match="immutable"):
            setattr(c, name, 0)


@pytest.mark.parametrize("value", list(VALUES.values()), ids=list(VALUES))
def test_mismatched_units_still_raise_after_copy(roundtrip, value):
    c = roundtrip(Quantity(value, REWARD))
    with pytest.raises(UnitError):
        c + Quantity(value, REWARD_RATE)
    with pytest.raises(UnitError):
        c < roundtrip(Quantity(value, METRES))


def test_every_tag_and_nested_container_roundtrip(roundtrip):
    qs = {str(u): [Quantity(1.0, u)] for u in TAGS}
    assert {k: v[0].unit for k, v in roundtrip(qs).items()} == {k: v[0].unit for k, v in qs.items()}
