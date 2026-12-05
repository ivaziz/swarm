"""Shared helpers for the independent QA suite (oracles are in QA_DESIGN.md)."""
import copy
import tomllib
from pathlib import Path

import pytest

CONFIG_PATH = Path(__file__).resolve().parents[2] / "configs" / "engineering_v0.toml"
U = 2.0 ** -53
A_LEVEL = 0.05


def gamma(k: int) -> float:
    """TESTING_STRATEGY §5.1 forward-error factor."""
    return k * U / (1 - k * U)


def close(x, exact, k, scale=None):
    scale = abs(float(exact)) if scale is None else scale
    return abs(float(x) - float(exact)) <= gamma(k) * max(scale, 1e-300)


@pytest.fixture(scope="session")
def raw_config():
    with open(CONFIG_PATH, "rb") as f:
        return tomllib.load(f)


@pytest.fixture
def raw(raw_config):
    return copy.deepcopy(raw_config)


@pytest.fixture(scope="session")
def config():
    from swarmsim.config import Config
    return Config.load(CONFIG_PATH)
