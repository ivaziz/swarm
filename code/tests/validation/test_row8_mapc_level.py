"""Row 8: the SCN-01 M-MAPC (a) level equals a re-run of CAL-MAPC-1 (B1, minimum over the fixture's seeds)."""
import math

import pytest

from .row8_mapc_level import b1_mapc_a, load_fixture, scn01_mapc_pass

pytestmark = [pytest.mark.gate("P3"), pytest.mark.integration]


def test_scn01_level_is_the_b1_minimum():
    fx = load_fixture()
    sc, entry = fx["scenario"], fx["scenario"]["eval"]["mapc_a_level"]
    assert (entry["source"], entry["procedure"]) == ("P", "CAL-MAPC-1@train")
    vals = [b1_mapc_a(s, sc["family"], sc["index"])[0] for s in sc["seeds"]]
    assert entry["value"] == min(vals)
    assert 0.0 < entry["value"] <= 1.0


def test_scn01_pass_is_strictly_above():
    level = load_fixture()["scenario"]["eval"]["mapc_a_level"]["value"]
    assert not scn01_mapc_pass(level, level)
    assert scn01_mapc_pass(math.nextafter(level, 1), level)
    assert not scn01_mapc_pass(None, level)
