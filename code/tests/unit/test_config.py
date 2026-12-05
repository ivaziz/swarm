"""Configuration validator checks 1-4 (ERROR_CONFIG_LOGGING §3.4) and the MAV-3 derivation (TEST_PLAN §2.8)."""
import copy
import math

import pytest

from swarmsim.config import Config, ConfigError, check_domain, derive

pytestmark = pytest.mark.gate("P1")


def entry(value, source="R", procedure="DECISION_LOG-1"):
    return {"value": value, "source": source, "procedure": procedure}


def base():
    raw = {
        "meta": {"config_version": "0.1.0", "purpose": "engineering"},
        "SYSTEM_FORMALIZATION": {"N": entry(3)},
        "MULTI_AGENT_VERIFICATION": {"alpha_err": entry(0.05, procedure="ENG-0"),
                                     "beta_err": entry(0.10, procedure="ENG-0")},
        "scenario": {"map": {"cell_size": entry(0.5, "T", "ENG-0")}},
    }
    vals = {"SYSTEM_FORMALIZATION.N": 3, "MULTI_AGENT_VERIFICATION.alpha_err": 0.05,
            "MULTI_AGENT_VERIFICATION.beta_err": 0.10}
    for path, v in derive(vals).items():
        raw["MULTI_AGENT_VERIFICATION"][path.split(".")[1]] = entry(v, "D", "MAV-3")
    return raw


REQ = {"SYSTEM_FORMALIZATION.N": "int>=1", "MULTI_AGENT_VERIFICATION.alpha_err": "(0,1)",
       "MULTI_AGENT_VERIFICATION.beta_err": "(0,1)", "MULTI_AGENT_VERIFICATION.A_SPRT": ">0",
       "scenario.map.cell_size": ">0"}


def rejects(raw, fragment, required=REQ):
    with pytest.raises(ConfigError) as e:
        Config(raw).validate(required)
    assert any(fragment in err for err in e.value.errors), e.value.errors


def test_valid_config_passes():
    Config(base()).validate(REQ)


@pytest.mark.label("MAV-3")
def test_mav3_fixture_values():
    d = derive({"SYSTEM_FORMALIZATION.N": 3, "MULTI_AGENT_VERIFICATION.alpha_err": 0.05,
                "MULTI_AGENT_VERIFICATION.beta_err": 0.10})
    # TEST_PLAN §2.8: alpha_rob = 1/60, beta_rob = 1/30, A = ln 58, B = ln(2/59); tolerance §5.1 with k = 4 ops
    tol = lambda x: 4 * 2**-53 / (1 - 4 * 2**-53) * abs(x)  # noqa: E731
    for key, exact in (("alpha_rob", 1 / 60), ("beta_rob", 1 / 30), ("A_SPRT", math.log(58)),
                       ("B_SPRT", math.log(2 / 59))):
        assert abs(d[f"MULTI_AGENT_VERIFICATION.{key}"] - exact) <= tol(exact) + 1e-300
    assert d["MULTI_AGENT_VERIFICATION.B_SPRT"] < 0 < d["MULTI_AGENT_VERIFICATION.A_SPRT"]


def test_check1_missing_entry():
    raw = base()
    del raw["scenario"]["map"]["cell_size"]
    rejects(raw, "check 1: missing entry scenario.map.cell_size")


def test_check1_symbol_with_two_homes():
    raw = base()
    raw["EXPERIMENTAL_DESIGN"] = {"N": entry(3)}
    rejects(raw, "two homes")


def test_check1_bad_source_and_requirement_without_decision():
    raw = base()
    raw["SYSTEM_FORMALIZATION"]["N"]["source"] = "X"
    rejects(raw, "has source 'X'")
    raw = base()
    raw["SYSTEM_FORMALIZATION"]["N"]["procedure"] = "because"
    rejects(raw, "must cite DECISION_LOG")


def test_check2_hand_edited_derived_entry():
    raw = base()
    raw["MULTI_AGENT_VERIFICATION"]["A_SPRT"]["value"] = 4.06
    rejects(raw, "differs from its recomputation")


def test_check2_missing_derived_entry():
    raw = base()
    del raw["MULTI_AGENT_VERIFICATION"]["A_SPRT"]
    rejects(raw, "derived entry MULTI_AGENT_VERIFICATION.A_SPRT (MAV-3) is missing")


def test_check2_derived_must_be_class_d():
    raw = base()
    raw["MULTI_AGENT_VERIFICATION"]["A_SPRT"]["source"] = "T"
    raw["MULTI_AGENT_VERIFICATION"]["A_SPRT"]["procedure"] = "X@validation"
    rejects(raw, "must have source D")


def test_check3_domain():
    raw = base()
    raw["SYSTEM_FORMALIZATION"]["N"]["value"] = 0
    rejects(raw, "check 3: SYSTEM_FORMALIZATION.N")
    raw = base()
    for k, v in (("alpha_err", 0.9), ("beta_err", 0.9)):
        raw["MULTI_AGENT_VERIFICATION"][k]["value"] = v
    raw["SYSTEM_FORMALIZATION"]["N"]["value"] = 1
    # D entries from the documented MAV-3 rule (derive() itself refuses these inputs since F-1)
    mav = raw["MULTI_AGENT_VERIFICATION"]
    mav["alpha_rob"]["value"], mav["beta_rob"]["value"] = 0.9, 0.9
    mav["A_SPRT"]["value"], mav["B_SPRT"]["value"] = math.log(0.1 / 0.9), math.log(0.9 / 0.1)
    rejects(raw, "alpha_rob + beta_rob must be < 1")
    with pytest.raises(ConfigError, match="alpha_rob \\+ beta_rob"):
        derive({"SYSTEM_FORMALIZATION.N": 1, "MULTI_AGENT_VERIFICATION.alpha_err": 0.9,
                "MULTI_AGENT_VERIFICATION.beta_err": 0.9})
    with pytest.raises(ConfigError):
        derive({"SYSTEM_FORMALIZATION.N": 3, "MULTI_AGENT_VERIFICATION.alpha_err": 0.0,
                "MULTI_AGENT_VERIFICATION.beta_err": 0.1})


def test_check4_evaluation_partition_and_engineering_values():
    raw = base()
    raw["scenario"]["map"]["cell_size"] = entry(0.5, "T", "TUNE-1@test")
    rejects(raw, "produced from the test partition")
    raw = base()
    raw["meta"]["purpose"] = "evaluation"
    rejects(raw, "uncalibrated engineering value")
    raw = base()
    raw["scenario"]["map"]["cell_size"] = entry(0.5, "T", "TUNE-1@validation")
    Config(raw).validate(REQ)


def test_malformed_documents():
    for raw in ({}, {"meta": {"config_version": "1", "purpose": "engineering"}},
                {"meta": {"config_version": "0.1.0", "purpose": "fun"}},
                {"meta": {"config_version": "0.1.0", "purpose": "engineering"}, "x": {"value": 1}}):
        with pytest.raises(ConfigError):
            Config(raw)


def test_content_hash_changes_with_content():
    a, b = base(), base()
    b["scenario"]["map"]["cell_size"]["value"] = 0.25
    assert Config(a).content_hash == Config(copy.deepcopy(a)).content_hash != Config(b).content_hash


@pytest.mark.parametrize("value,spec,ok", [
    (3, "int>=1", True), (True, "int>=1", False), (0.5, "(0,1)", True), (1.0, "(0,1)", False),
    (1.0, "(0,1]", True), (0.0, "[0,1]", True), (-1e-9, ">=0", False), (float("nan"), ">0", False),
    ("x", "str", True), (False, "bool", True),
])
def test_domain_specs(value, spec, ok):
    assert (check_domain(value, spec) is None) == ok


def test_engineering_config_file_validates(eng_config):
    from swarmsim.simulator import REQUIRED_ENTRIES

    eng_config.validate(REQUIRED_ENTRIES)
    assert eng_config.purpose == "engineering"
