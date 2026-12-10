"""SOFTWARE_INTERFACES §10 version table against the code constants (moved from tests/unit, M02-1).

Outside tests/ because the reference container copies code/ only and allows no skips; the CI dev job runs this file
from a full checkout. The docs-free pins stay in tests/unit/test_cslam.py and test_isimulator_1_1.py.
"""
import re
from pathlib import Path

import pytest

from swarmsim.cslam import IMAPPROVIDER_VERSION
from swarmsim.simulator import ISIMULATOR_VERSION

INTERFACES = Path(__file__).resolve().parents[2] / "implementation" / "SOFTWARE_INTERFACES.md"


@pytest.mark.parametrize("name, const, value", [("IMapProvider", "IMAPPROVIDER_VERSION", IMAPPROVIDER_VERSION),
                                                ("ISimulator", "ISIMULATOR_VERSION", ISIMULATOR_VERSION)])
def test_version_constant_matches_section_10_table(name, const, value):
    row = re.search(rf"^\| {name} \| ([0-9.]+) \|.*`{const} = \"([0-9.]+)\"`", INTERFACES.read_text(), re.M)
    assert row and row.group(1) == row.group(2) == value == "1.2"
