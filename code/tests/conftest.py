"""Shared test setup. BLAS pools are pinned before NumPy is imported (ENVIRONMENT_PLAN §5.3)."""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

from pathlib import Path  # noqa: E402

import pytest  # noqa: E402

ENGINEERING_CONFIG = Path(__file__).resolve().parents[1] / "configs" / "engineering_v0.toml"


@pytest.fixture
def eng_config():
    from swarmsim.config import Config

    return Config.load(ENGINEERING_CONFIG)
