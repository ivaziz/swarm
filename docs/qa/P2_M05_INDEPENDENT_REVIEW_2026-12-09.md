# P2 Independent Review: M05 Independent Intelligence Core and IF-8

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-09. **Commit reviewed:** `b24a439` (M05 code from `9ee9a94`; IF-8 from `b24a439`; no change under `code/src/swarmsim/core/` since `9ee9a94`). **Mode:** A (code), with a reading of the code against the specification.

**Contracts.** M05: [P2_BRIEFS](../../implementation/P2_BRIEFS.md) §3 and ownership row 3; the acceptance criterion of [IMPLEMENTATION_ROADMAP](../../implementation/IMPLEMENTATION_ROADMAP.md) Phase 2; II-1 and (I1)–(I3) in [INDEPENDENT_INTELLIGENCE](../../mathematical_model/INDEPENDENT_INTELLIGENCE.md); SF-1 to SF-3 in [SYSTEM_FORMALIZATION](../../mathematical_model/SYSTEM_FORMALIZATION.md); M05 in [MODULE_SPECIFICATIONS](../../architecture/MODULE_SPECIFICATIONS.md); [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §9 and §10. IF-8: ownership row 4 and [DECISION_LOG](../../DECISION_LOG.md) 58. C0 is judged under DECISION_LOG 59: a temporary test-local oracle for D, re-run in P4 with M07.

The hand-back figures were not taken on trust. Every figure below was produced by the reviewer with the command shown.

## 1. Verdicts

| Item | Verdict | Evidence |
|---|---|---|
| M05 acceptance: "ξ_{i,0} hashes equal across robots except for the identity, pose and seed fields. Write-access audit passes." | **PASS** | `test_core_acceptance.py` (simulator, 3 robots, 40 steps) and the II-1 unit tests pass. Narrowing the exclusion set (drop seed: 2 fail; drop pose: 2 fail), widening it (add `b`: 1 fails; add `Theta`: 1 fails) and ignoring it (7 fail) are all caught |
| M05 (I1)–(I3) invariant property tests | **PASS** | 500 random (owner, writer, operator, field) cases plus targeted peer-write tests. A peer writer accepted: 4 fail. Field-owner check removed in `Xi.commit`: 2 fail; also removed in `Core._check`: 3 fail |
| M05 hidden shared state (deep-copy or isolation test) | **PASS**, with finding R5-2 | Copy removed from `fresh()`: 2 fail. Live dict returned by `snapshot()`: 2 fail. Operator instances cached across Cores: 3 fail. One shared `Generator`: caught only by C0 (2 fail), not by the isolation test (R5-2) |
| M05 SF-3 order and inputs | **PASS**, with finding R5-1 | `SF3_ORDER` = (map, verify, trust, recon, mem, learn, lex) is SF-3 read right to left. Loop reversed: 1 fails. Operators read the partly updated ξ: 1 fails. Earlier outputs withheld: 1 fails. Permuting the constant itself is not caught (R5-1) |
| M05 completion condition: C0 shows D ≈ 0 with stub strategy logic (temporary oracle, DECISION_LOG 59) | **PASS** | D == 0 nats exactly for ε_L ∈ {0.5, 1.0}. The oracle matches a separate hand-coded BD-1/BD-2 to 5.6e-17 over 200 random cases. The positive control can fail: constant seed gives 2 fails, π^B ignoring the generator gives 2 fails, a JS fixed at zero gives 2 fails |
| M05 F-20 unit tags in every comparison M05 makes | **PASS** | The only quantity comparison in `core/` is `elapsed >= macro_len` (STEP against STEP). Comparing raw values instead: 1 fails. No truth test of a `Quantity` (IF-7) in `core/`. The one `sum` (C0 oracle) has `start=Quantity(0.0, NATS)` |
| M05 doccheck 10 of 10 | **PASS** | `python3 tools/doccheck.py`: 10 PASS lines, exit 0 (before and after this review's edits) |
| M05 five CI jobs green | **OPEN (owner)** | Not readable from the sandbox (`gh` fails TLS, see F-20). Pending the project owner's report for the pushed HEAD |
| IF-8: `Quantity.__reduce__` rebuilds through the constructor; deepcopy and pickle keep value and unit for scalars and arrays; the copy stays immutable; mismatched units still raise; T-33 still passes | **PASS** (CI OPEN (owner)) | `test_units_copy.py` 15 passed. `__reduce__` removed: 15 of 15 fail. `__reduce__` dropping the unit: 10 fail. `__reduce__` returning the same object: 15 fail. Pickle protocols 0 to 5 round-trip a metres array. T-33 69 passed |

**Can M05 close?** Not yet, and only for the CI row. The smallest unblocking step is the owner's report of the five CI jobs on the pushed HEAD. R5-1 to R5-4 are Minor or Low and do not block under the P2 rule (no open Critical).

## 2. Commands and real output

All commands ran in `code/` with `.venv/bin/python`: Python 3.14.0 on arm64, macOS.

```
$ .venv/bin/python -m pytest tests/unit/test_core_invariants.py tests/integration/test_core_acceptance.py tests/integration/test_core_c0.py -q -p no:cacheprovider
33 passed in 2.36s
$ .venv/bin/python -m pytest tests/unit/test_units_copy.py -q -p no:cacheprovider
15 passed in 0.13s
$ .venv/bin/python -m pytest tests/unit/test_units.py -q -p no:cacheprovider        # T-33
69 passed in 0.13s
$ .venv/bin/python -m pytest -q -p no:cacheprovider                                 # full suite
510 passed in 50.33s
$ python3 tools/doccheck.py                                                         # repository root
10 PASS lines, exit=0
```

## 3. Mutation checks

**Method.** `src/`, `tests/`, `configs/` and `pyproject.toml` were copied to a scratch directory outside the repository (`$TMPDIR/m05mut`). Each mutant replaces one exact source string, checked to occur exactly once. The mutant runs with `PYTHONPATH` set to the scratch `src` (`import swarmsim` was checked to resolve there). The file is then restored. Baseline and post-restore runs: M05 33 passed, IF-8 15 passed. The working tree was not touched. "M05 tests" means the three M05 test files (33 tests).

| ID | Mutation | Tests run | Result |
|---|---|---|---|
| WA1 | `Xi.commit` accepts a peer writer | M05 | 4 failed, 29 passed |
| WA2 | `Xi.commit` drops the field-owner check | M05 | 2 failed, 31 passed |
| WA3 | WA2 plus `Core._check` disabled | M05 | 3 failed, 30 passed |
| H1 | II-1 exclusion set without seed | M05 | 2 failed, 30 passed |
| H2 | exclusion set without pose | M05 | 2 failed, 31 passed |
| H3 | exclusion set widened by `b` | M05 | 1 failed, 32 passed |
| H4 | exclusion set widened by `Theta` | M05 | 1 failed, 32 passed |
| H5 | `xi_hash` ignores `exclude` | M05 | 7 failed, 26 passed |
| H6 | `xi_hash` never hashes `Theta` | M05 | 1 failed, 32 passed |
| O1 | `SF3_ORDER` constant with verify before map | M05 | **33 passed (survives, R5-1)** |
| O2 | `SF3_ORDER` constant reversed | M05 | **33 passed (survives, R5-1)** |
| O3 | update loop runs operators in reverse | M05 | 1 failed, 32 passed |
| O4 | operators read the partly updated ξ | M05 | 1 failed, 32 passed |
| O5 | earlier operators' outputs not passed | M05 | 1 failed, 32 passed |
| I1 | `fresh()` returns the same object | M05 | 2 failed, 31 passed |
| I2 | `snapshot()` returns the live dict | M05 | 2 failed, 31 passed |
| I3 | operator instances cached module-wide | M05 | 3 failed, 30 passed |
| I4 | one `Generator` shared by all Cores | M05 | 2 failed, 31 passed; both failures are C0, the isolation test passes (R5-2) |
| C1 | ζ seeded from seed + identity (C0 must see D > 0) | M05 | 2 failed, 31 passed |
| C2 | ζ seeded constant (positive control must see D = 0) | M05 | 2 failed, 31 passed |
| C3 | stub π^B ignores the generator | M05 | 2 failed, 31 passed |
| C4 | oracle JS always zero | C0 file | 2 failed, 2 passed |
| C5 | oracle averages dimension 0 only | C0 file | **4 passed (survives, R5-4)** |
| U1 | termination compares raw values, not tagged quantities | M05 | 1 failed, 32 passed |
| F1 | IF-8 `__reduce__` removed | IF-8 + M05 | 15 failed, 33 passed (M05 does not use deepcopy or pickle) |
| F2 | IF-8 `__reduce__` drops the unit | IF-8 | 10 failed, 5 passed |
| F3 | IF-8 `__reduce__` returns the same object | IF-8 | 15 failed |

## 4. Reading against the specification

- **II-1.** Operators' `init()` takes no arguments, so ξ_{i,0} cannot depend on the robot. Only `identity`, `seed`, `x` and `z` are set by the Core, and `z` is `None` for all robots. The hash covers all nine SF-1 fields plus identity and seed, and excludes exactly (identity, x, seed). It is type-tagged and raises on an unknown type instead of hashing by identity. [ESTABLISHED by test]
- **(I1)–(I3).** `OWNER` gives each field one writer: Θ ← learn, 𝓗 ← mem, 𝓚 ← recon, z ← macro, identity and seed set once. `Xi.commit` rejects a foreign writer robot and a non-owning operator, and appends every accepted write to an audit. The Core holds no reference to any other robot. Peer records reach 𝓚_i only through i's own `StubRecon`.
- **SF-3.** The order matches SF-3 read right to left. Every operator receives the frozen ξ_{i,t} snapshot and copies of earlier outputs. Deliveries come in as part of o_{i,t+1}, as SYSTEM_FORMALIZATION §3 puts delivery inside P.
- **No master, no shared state.** All module-level objects in `core/` are immutable (`OWNER` is a `MappingProxyType`; `FIELDS`, `II1_EXCLUDED`, `SF3_ORDER`, `LEVELS` are tuples). No leader, server or global appears.
- **Parameters.** `LEVELS = (3, 3, 3, 3)`: [CONTEXTUAL_BANDITS](../../mathematical_model/CONTEXTUAL_BANDITS.md) §3 states "Default levels (L_d = 3 each)" over four dimensions (D5), so the source is verified. `macro_len` is documented in `StubStrategy` as a stub setting of the caller, not a model parameter. The test values 3, 4 and 5 steps are test inputs. ε_L ∈ {0.5, 1.0} is labelled "arbitrary test inputs, not calibrated values". The window is the whole run, which is allowed because W_D is uncalibrated and identical profiles give zero for any window. No invented model value was found.
- **C0 oracle (DECISION_LOG 59).** `diversity()` implements BD-1 with Laplace smoothing (n + ε_L)/(Σn + L_d ε_L), and BD-2 as the mean pairwise JS (natural log) per dimension, averaged over the four dimensions. It agrees with an independent hand implementation to 5.6e-17 over 200 random cases (1 to 29 selections, ε_L ∈ [0.01, 2]). Disjoint profiles with ε_L = 1e-9 give 0.69314718003, against ln 2 = 0.69314718056. The positive control fails under C2, C3 and C4, so it can fail.
- **IF-7 and `sum`.** No `Quantity` is truth-tested in `core/`; `terminate` returns the result of a scalar tagged comparison. The one `sum` (C0 oracle) has an explicit `NATS` start. One untagged comparison is in test code only (`len(sel[0]) == STEPS // 4`, a count of selections). It is not a comparison M05 makes, so it is not raised.
- **IF-8.** `__reduce__` returns `(Quantity, (self.value, self.unit))`. `deepcopy` deep-copies the arguments, so an array value is not shared (tested). Pickle protocols 0 to 5 round-trip. `copy.copy` shares the array, which is the expected shallow-copy semantics for an immutable wrapper.
- **ISimulator 1.0 (§9).** The acceptance and C0 tests use `reset(seed, scenario)` and `step(commands, messages)` and read `observations` and `deliveries` from `StepResult`. No interface version changed (§10).

## 5. Findings

| ID | Raised | Stage | Severity | Finding | What remains | Owner | Status |
|---|---|---|---|---|---|---|---|
| R5-1 | 2026-12-09 | P2 M05 review | Minor | The SF-3 order test compares the call order with the implementation's own `SF3_ORDER` constant, so permuting or reversing that constant passes all 33 M05 tests (O1, O2). The code matches SF-3 today | One assertion that `SF3_ORDER == ("map", "verify", "trust", "recon", "mem", "learn", "lex")`, written from SYSTEM_FORMALIZATION SF-3 (the composition read right to left), in `test_core_invariants.py` | ROLE2 | open |
| R5-2 | 2026-12-09 | P2 M05 review | Minor | The hidden-shared-state walker `_mutables` does not descend into objects that have neither `__dict__` nor `__slots__` (for example `numpy.random.Generator`, closure cells). One generator shared by all Cores (I4) passes `test_no_mutable_object_shared_between_cores` and is caught only by C0 | Extend the isolation test to cover the generator: for example, assert that the Cores' `rng` objects are distinct and that running one Core leaves the others' `bit_generator.state` unchanged. Alternatively, add a deep-copy or pickle isolation test, now possible after IF-8 | ROLE2 | open |
| R5-3 | 2026-12-09 | P2 M05 review | Low | The docstring of `fresh()` at `code/src/swarmsim/core/state.py:71` says "copy.deepcopy cannot be used: Quantity blocks the attribute writes". This is stale since IF-8 (`b24a439`): deepcopy of ξ-like values holding scalar and array `Quantity` objects now works and does not share arrays (reviewer check). Behaviour is unaffected. Also stale: the comment at `code/src/swarmsim/core/stubs.py:10` cites CONTEXTUAL_BANDITS §2 for L_d = 3, which is stated in §3 | Rewrite or drop the sentence and correct the section number. Keep `fresh()` or switch to `copy.deepcopy`; either choice is ROLE2's | ROLE2 | open |
| R5-4 | 2026-12-09 | P2 M05 review | Low | No test pins the C0 oracle to a known value of BD-2: an oracle that averages only dimension 0 passes all four C0 tests (C5). The reviewer verified the oracle by hand (5.6e-17 over 200 cases), so C0 holds at `b24a439` | One known-value case for the oracle (for example disjoint profiles approaching ln 2), or carry this as an explicit requirement of the P4 M07 re-run under DECISION_LOG 59 | ROLE2 (P2), or the M07 owner in P4 | open |

## 6. Scope note

The reviewer fixed nothing. `core/` and the tests belong to ROLE2, and `units.py` to ROLE6. CI was not read: the sandbox cannot reach the GitHub API, so the CI rows stay OPEN (owner), as they did for F-20.
