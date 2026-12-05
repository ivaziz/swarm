"""QA-CFG-* (QA_DESIGN §8): ERROR_CONFIG_LOGGING §3.4 checks 1–4."""
import pytest

from swarmsim import run
from swarmsim.config import Config, ConfigError, derive
from swarmsim.simulator import Scenario


def _node(raw, path):
    *head, last = path.split(".")
    d = raw
    for h in head:
        d = d[h]
    return d, last


def set_value(raw, path, value):
    d, last = _node(raw, path)
    d[last]["value"] = value


def get_value(raw, path):
    d, last = _node(raw, path)
    return d[last]["value"]


def refresh_derived(raw):
    """Recompute D entries with the documented rule, so that only the check under test is violated."""
    # Developer change after F-1 (recorded in QA_REPORT.md): derive() now refuses out-of-domain inputs, so the documented
    # MAV-3 rule is evaluated here directly. This keeps the D entries consistent while only check 3 is violated.
    import math

    mav = "MULTI_AGENT_VERIFICATION."
    n = get_value(raw, "SYSTEM_FORMALIZATION.N")
    a, b = get_value(raw, mav + "alpha_err") / n, get_value(raw, mav + "beta_err") / n
    set_value(raw, mav + "alpha_rob", a)
    set_value(raw, mav + "beta_rob", b)
    if a > 0 and b > 0 and 1 - b > 0 and 1 - a > 0:
        set_value(raw, mav + "A_SPRT", math.log((1 - b) / a))
        set_value(raw, mav + "B_SPRT", math.log(b / (1 - a)))


def rejected_by(raw, check):
    e = validate_raw(raw)
    assert e is not None, "configuration accepted"
    assert f"check {check}" in str(e), f"rejected for another reason: {e}"
    return e


def validate_raw(raw):
    """Returns None if accepted, else the error."""
    try:
        Config(raw).validate(run.REQUIRED_ENTRIES, run.KNOWN_ENTRIES)
    except (ConfigError, ValueError, KeyError, TypeError) as e:
        return e
    return None


def test_qa_cfg_0_shipped_config_validates(raw):
    assert validate_raw(raw) is None


def test_qa_cfg_1a_missing_entry_rejected(raw):
    del raw["scenario"]["robot"]["v_max"]
    rejected_by(raw, 1)


def test_qa_cfg_1b_entry_without_source_class_rejected(raw):
    del raw["scenario"]["robot"]["e_move"]["source"]
    assert validate_raw(raw) is not None


def test_qa_cfg_1c_invalid_source_class_rejected(raw):
    raw["scenario"]["robot"]["e_move"]["source"] = "X"
    rejected_by(raw, 1)


def test_qa_cfg_1d_unknown_entry_rejected(raw):
    raw["scenario"]["robot"]["wheel_radius"] = {"value": 0.1, "source": "R", "procedure": "ENG-0"}
    rejected_by(raw, 1)


def test_qa_cfg_1e_unknown_group_rejected(raw):
    raw["UNKNOWN_GROUP"] = {"x": {"value": 1, "source": "R", "procedure": "ENG-0"}}
    rejected_by(raw, 1)


@pytest.mark.parametrize("path,delta", [("MULTI_AGENT_VERIFICATION.A_SPRT", 0.01),
                                        ("MULTI_AGENT_VERIFICATION.B_SPRT", -0.01),
                                        ("MULTI_AGENT_VERIFICATION.alpha_rob", 1e-6),
                                        ("MULTI_AGENT_VERIFICATION.beta_rob", 1e-6)])
def test_qa_cfg_2_hand_edited_derived_entry_rejected(raw, path, delta):
    set_value(raw, path, get_value(raw, path) + delta)
    rejected_by(raw, 2)


def test_qa_cfg_2b_input_changed_without_rederiving_rejected(raw):
    set_value(raw, "MULTI_AGENT_VERIFICATION.alpha_err", 0.04)
    rejected_by(raw, 2)


def test_qa_cfg_2c_missing_derived_entry_rejected(raw):
    del raw["MULTI_AGENT_VERIFICATION"]["A_SPRT"]
    rejected_by(raw, 2)


def test_qa_cfg_2d_derived_entry_declared_as_requirement_rejected(raw):
    raw["MULTI_AGENT_VERIFICATION"]["A_SPRT"]["source"] = "R"
    rejected_by(raw, 2)


@pytest.mark.parametrize("path,value", [("MULTI_AGENT_VERIFICATION.alpha_err", 1.5),
                                        ("scenario.robot.v_max", -1.0),
                                        ("EXPERIMENTAL_DESIGN.p_loss", 1.2),
                                        ("scenario.perception.offaxis_degradation", 1.5)])
def test_qa_cfg_3_domain_violation_rejected(raw, path, value):
    set_value(raw, path, value)
    try:
        refresh_derived(raw)
    except Exception:
        pass
    rejected_by(raw, 3)


def test_qa_cfg_4a_parameter_from_evaluation_partition_rejected(raw):
    raw["MULTI_AGENT_VERIFICATION"]["c_LLR"]["procedure"] = "CAL-CLLR-1@test"
    rejected_by(raw, 4)


def test_qa_cfg_4b_tuned_from_evaluation_partition_rejected(raw):
    raw["scenario"]["b1"]["share_period"]["procedure"] = "TUNE-1@evaluation"
    rejected_by(raw, 4)


def test_qa_cfg_4c_eng0_in_evaluation_config_rejected(raw):
    raw["meta"]["purpose"] = "evaluation"
    rejected_by(raw, 4)


def test_qa_cfg_5_failed_check_stops_run_before_step_0(raw):
    set_value(raw, "MULTI_AGENT_VERIFICATION.A_SPRT", 5.0)
    with pytest.raises(Exception) as ei:
        run.run_episode(Config(raw), 1, Scenario("train", 0))
    assert isinstance(ei.value, ConfigError)
