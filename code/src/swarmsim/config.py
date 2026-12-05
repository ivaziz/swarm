"""Versioned configuration and its validator (ERROR_CONFIG_LOGGING §3; REPRODUCIBILITY §2).

A configuration is one TOML document. ``[meta]`` holds ``config_version`` and ``purpose`` ("engineering" or
"evaluation"). Every other leaf table is one entry::

    [MULTI_AGENT_VERIFICATION.alpha_err]
    value = 0.05
    source = "R"            # R requirement | P pilot-calibrated | T tuned | D derived (§3.2)
    procedure = "ENG-0"     # DECISION_LOG-<n> for R; "<ID>@<partition>" for P/T; the rule label for D

NOTATION §14 groups use the mechanism-file name as table name, so each symbol has one configuration home.
Simulator scenario factors live under ``scenario.*``. The procedure ``ENG-0`` marks an engineering value that has
not been decided or calibrated; it is accepted only when ``purpose = "engineering"`` [PROPOSED, DECISION_LOG 24].

Validator checks 1-4 of §3.4 run before step 0; any failure raises ConfigError.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import tomllib
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SOURCE_CLASSES = ("R", "P", "T", "D")
PURPOSES = ("engineering", "evaluation")
ENGINEERING = "ENG-0"
FORBIDDEN_PARTITIONS = ("test", "evaluation")  # check 4: no P/T entry may come from evaluation runs
NOTATION_GROUPS = (
    "SYSTEM_FORMALIZATION", "MULTI_AGENT_VERIFICATION", "EXPERIMENTAL_DESIGN", "EVALUATION_METRICS",
)


class ConfigError(ValueError):
    """Raised when a configuration fails to load or fails a validator check. ``errors`` lists every failure."""

    def __init__(self, errors: list[str]) -> None:
        super().__init__("configuration rejected:\n  " + "\n  ".join(errors))
        self.errors = errors


@dataclass(frozen=True)
class Entry:
    path: str
    value: Any
    source: str
    procedure: str


# Derived (class D) entries: output -> (inputs, rule, label). Evaluated in this order.
DERIVED: dict[str, tuple[tuple[str, ...], Callable[..., float], str]] = {
    "MULTI_AGENT_VERIFICATION.alpha_rob": (
        ("MULTI_AGENT_VERIFICATION.alpha_err", "SYSTEM_FORMALIZATION.N"), lambda a, n: a / n, "MAV-3"),
    "MULTI_AGENT_VERIFICATION.beta_rob": (
        ("MULTI_AGENT_VERIFICATION.beta_err", "SYSTEM_FORMALIZATION.N"), lambda b, n: b / n, "MAV-3"),
    "MULTI_AGENT_VERIFICATION.A_SPRT": (
        ("MULTI_AGENT_VERIFICATION.alpha_rob", "MULTI_AGENT_VERIFICATION.beta_rob"),
        lambda a, b: math.log((1.0 - b) / a), "MAV-3"),
    "MULTI_AGENT_VERIFICATION.B_SPRT": (
        ("MULTI_AGENT_VERIFICATION.alpha_rob", "MULTI_AGENT_VERIFICATION.beta_rob"),
        lambda a, b: math.log(b / (1.0 - a)), "MAV-3"),
}

_INTERVAL = re.compile(r"^([\[(])\s*(-?[\d.]+|-inf)\s*,\s*(-?[\d.]+|inf)\s*([\])])$")


def check_domain(value: Any, spec: str) -> str | None:
    """Return None if ``value`` satisfies ``spec``, else a message. Specs: int>=k, >0, >=0, intervals, str, bool."""
    if spec == "bool":
        return None if isinstance(value, bool) else "must be a boolean"
    if spec == "table":  # p_stage rows (calibration.BinnedStageModel.from_rows checks the row layout)
        ok = isinstance(value, list) and all(isinstance(r, list) and r and all(
            isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) for x in r) for r in value)
        return None if ok else "must be a non-empty list of finite numeric rows"
    if spec == "str":
        return None if isinstance(value, str) and value else "must be a non-empty string"
    if spec.startswith("int>="):
        ok = isinstance(value, int) and not isinstance(value, bool) and value >= int(spec[5:])
        return None if ok else f"must be an integer {spec[3:]}"
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
        return "must be a finite number"
    if spec == ">0":
        return None if value > 0 else "must be > 0"
    if spec == ">=0":
        return None if value >= 0 else "must be >= 0"
    m = _INTERVAL.match(spec)
    if not m:
        raise ValueError(f"unknown domain spec {spec!r}")
    lo_b, lo, hi, hi_b = m.groups()
    lo_v, hi_v = float(lo), float(hi)
    ok = (value > lo_v if lo_b == "(" else value >= lo_v) and (value < hi_v if hi_b == ")" else value <= hi_v)
    return None if ok else f"must lie in {spec}"


def _flatten(table: Mapping[str, Any], prefix: str, out: dict[str, Entry], errors: list[str]) -> None:
    for name in sorted(table):
        node, path = table[name], f"{prefix}.{name}" if prefix else name
        if not isinstance(node, Mapping):
            errors.append(f"{path}: expected an entry table with value/source/procedure")
        elif "value" in node or "source" in node:
            extra = set(node) - {"value", "source", "procedure"}
            if extra or not {"value", "source", "procedure"} <= set(node):
                errors.append(f"{path}: an entry needs exactly value, source and procedure (got {sorted(node)})")
                continue
            out[path] = Entry(path, node["value"], node["source"], node["procedure"])
        else:
            _flatten(node, path, out, errors)


class Config:
    """Immutable, validated-on-demand configuration. Read once at start-up (§3.1)."""

    def __init__(self, raw: Mapping[str, Any]) -> None:
        errors: list[str] = []
        meta = raw.get("meta")
        if not isinstance(meta, Mapping):
            raise ConfigError(["missing [meta] table"])
        self.version = meta.get("config_version")
        self.purpose = meta.get("purpose")
        if not isinstance(self.version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", self.version):
            errors.append("meta.config_version must be a semantic version string")
        if self.purpose not in PURPOSES:
            errors.append(f"meta.purpose must be one of {PURPOSES}")
        self.entries: dict[str, Entry] = {}
        _flatten({k: v for k, v in raw.items() if k != "meta"}, "", self.entries, errors)
        if errors:
            raise ConfigError(errors)
        canonical = json.dumps(raw, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        self.content_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    @classmethod
    def load(cls, path: str | Path) -> "Config":
        try:
            with open(path, "rb") as f:
                return cls(tomllib.load(f))
        except tomllib.TOMLDecodeError as e:  # duplicate keys are rejected here (check 1: exactly one entry)
            raise ConfigError([f"{path}: {e}"]) from e

    def view(self, prefixes: tuple[str, ...]) -> "Config":
        """Read-only view holding only the entries under ``prefixes`` (robot-side configuration, E15). The content
        hash stays that of the full configuration, which identifies the run."""
        v = object.__new__(Config)
        v.version, v.purpose, v.content_hash = self.version, self.purpose, self.content_hash
        v.entries = {p: e for p, e in self.entries.items() if p.startswith(prefixes)}
        return v

    def __getitem__(self, path: str) -> Any:
        try:
            return self.entries[path].value
        except KeyError:
            raise KeyError(f"configuration has no entry {path!r}") from None

    def group(self, prefix: str) -> dict[str, Any]:
        """Values of ``prefix.<name>`` entries, keyed by ``<name>``."""
        n = len(prefix) + 1
        return {p[n:]: e.value for p, e in self.entries.items() if p.startswith(prefix + ".") and "." not in p[n:]}

    # ---------------- validator (ERROR_CONFIG_LOGGING §3.4) ----------------

    def validate(self, required: Mapping[str, str], known: Mapping[str, str] | None = None) -> None:
        """``required`` maps every entry path used by the enabled modules to its domain spec.

        ``known`` is the registry of every entry path the code base defines. When given, an entry outside it is
        rejected (E5): a misspelt key would otherwise be ignored while its intended entry silently falls back.
        """
        errors: list[str] = []
        if known is not None:
            errors += [f"check 1: unknown entry {p} (misspelt, or not used by any module)"
                       for p in sorted(set(self.entries) - set(known))]
        # check 1: every used symbol has exactly one entry with a source class
        for path in sorted(required):
            if path not in self.entries:
                errors.append(f"check 1: missing entry {path}")
        seen: dict[str, str] = {}
        for path in sorted(self.entries):
            group, _, name = path.partition(".")
            if group in NOTATION_GROUPS:
                if name in seen:
                    errors.append(f"check 1: symbol {name} has two homes: {seen[name]} and {path}")
                seen[name] = path
        for e in self.entries.values():
            errors += self._provenance(e)
        # check 2: every D entry equals its recomputation
        errors += self._check_derived(required)
        # check 3: domain constraints
        for path, spec in sorted(required.items()):
            if path in self.entries:
                msg = check_domain(self.entries[path].value, spec)
                if msg:
                    errors.append(f"check 3: {path} {msg}")
        a, b = (self.entries.get(f"MULTI_AGENT_VERIFICATION.{s}_rob") for s in ("alpha", "beta"))
        if a and b and isinstance(a.value, float) and isinstance(b.value, float) and a.value + b.value >= 1:
            errors.append("check 3: alpha_rob + beta_rob must be < 1 (MAV-3)")
        if errors:
            raise ConfigError(errors)

    def _provenance(self, e: Entry) -> list[str]:
        out = []
        if e.source not in SOURCE_CLASSES:
            return [f"check 1: {e.path} has source {e.source!r}, expected one of {SOURCE_CLASSES}"]
        if not isinstance(e.procedure, str) or not e.procedure:
            return [f"check 1: {e.path} needs a procedure id"]
        if e.procedure == ENGINEERING:
            if self.purpose != "engineering":
                out.append(f"check 4: {e.path} is an uncalibrated engineering value (ENG-0) in an evaluation config")
            return out
        if e.source == "R" and not re.fullmatch(r"DECISION_LOG-\d+", e.procedure):
            out.append(f"check 1: requirement {e.path} must cite DECISION_LOG-<n>, got {e.procedure!r}")
        if e.source in ("P", "T"):
            m = re.fullmatch(r"[A-Za-z0-9_\-.]+@([a-z]+)", e.procedure)
            if not m:
                out.append(f"check 4: {e.path} procedure must be '<ID>@<partition>', got {e.procedure!r}")
            elif m.group(1) in FORBIDDEN_PARTITIONS:
                out.append(f"check 4: {e.path} was produced from the {m.group(1)} partition")
        if e.source == "D" and e.path not in DERIVED:
            out.append(f"check 2: {e.path} is marked D but no derivation rule exists")
        return out

    def _check_derived(self, required: Mapping[str, str]) -> list[str]:
        out, values = [], {p: e.value for p, e in self.entries.items()}
        for path, (inputs, rule, label) in DERIVED.items():
            present = path in self.entries
            if not present and path not in required:
                continue
            if not present:
                out.append(f"check 2: derived entry {path} ({label}) is missing")
                continue
            if self.entries[path].source != "D":
                out.append(f"check 2: {path} must have source D ({label})")
            missing = [i for i in inputs if i not in values]
            if missing:
                out.append(f"check 2: cannot recompute {path}: missing {missing}")
                continue
            try:
                expected = rule(*(values[i] for i in inputs))
            except (ArithmeticError, TypeError, ValueError) as err:
                out.append(f"check 2: cannot recompute {path}: {err}")
                continue
            if values[path] != expected:
                out.append(f"check 2: {path} = {values[path]!r} differs from its recomputation {expected!r} "
                           f"({label}); D entries are never edited by hand")
        return out


def derive(raw_values: Mapping[str, Any]) -> dict[str, float]:
    """Compute every derivable D value from the given entry values (used to write D entries, never by hand).

    The MAV-3 domain is checked here too (independent QA finding F-1): α_err, β_err ∈ (0, 1), N ≥ 1 and
    α^rob + β^rob < 1, so that B^SPRT < 0 < A^SPRT. Violations raise ConfigError instead of returning thresholds.
    """
    errors = []
    for key, spec in (("SYSTEM_FORMALIZATION.N", "int>=1"), ("MULTI_AGENT_VERIFICATION.alpha_err", "(0,1)"),
                      ("MULTI_AGENT_VERIFICATION.beta_err", "(0,1)")):
        if key in raw_values:
            msg = check_domain(raw_values[key], spec)
            if msg:
                errors.append(f"{key} {msg}")
    if not errors and all(k in raw_values for k in ("SYSTEM_FORMALIZATION.N", "MULTI_AGENT_VERIFICATION.alpha_err",
                                                    "MULTI_AGENT_VERIFICATION.beta_err")):
        n = raw_values["SYSTEM_FORMALIZATION.N"]
        if raw_values["MULTI_AGENT_VERIFICATION.alpha_err"] / n + raw_values["MULTI_AGENT_VERIFICATION.beta_err"] / n >= 1:
            errors.append("alpha_rob + beta_rob must be < 1 (MAV-3)")
    if errors:
        raise ConfigError(errors)
    values, out = dict(raw_values), {}
    for path, (inputs, rule, _) in DERIVED.items():
        if all(i in values for i in inputs):
            values[path] = out[path] = rule(*(values[i] for i in inputs))
    return out


def merge_required(*parts: Mapping[str, str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for part in parts:
        for k, v in part.items():
            if k in out and out[k] != v:
                raise ValueError(f"two modules declare different domains for {k}: {out[k]} vs {v}")
            out[k] = v
    return out


def _main(argv: Iterable[str]) -> int:
    """``python -m swarmsim.config <file>``: print the D entries recomputed from the file's other entries."""
    args = list(argv)
    if len(args) != 1:
        print("usage: python -m swarmsim.config <config.toml>")
        return 2
    with open(args[0], "rb") as f:
        raw = tomllib.load(f)
    entries: dict[str, Entry] = {}
    _flatten({k: v for k, v in raw.items() if k != "meta"}, "", entries, [])
    for path, value in derive({p: e.value for p, e in entries.items() if e.source != "D"}).items():
        print(f"[{path}]\nvalue = {value!r}\nsource = \"D\"\nprocedure = \"{DERIVED[path][2]}\"\n")
    return 0


if __name__ == "__main__":
    import sys

    raise SystemExit(_main(sys.argv[1:]))
