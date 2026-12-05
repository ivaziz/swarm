# Phase 1 Acceptance Matrix (MS1)

**Date:** 2026-11-28.

**Sources of the criteria:** [IMPLEMENTATION_ROADMAP](IMPLEMENTATION_ROADMAP.md) Phase 1, and [PHASE_READINESS](PHASE_READINESS.md) P1 (acceptance, the *added* items, and the definition of done).

**Statuses:** PASS, FAIL, BLOCKED, NOT TESTED, PROVISIONAL.

**Evidence:** "dev" is the developer's test suite. "QA" is the independent agent suite in `code/tests/qa_independent/`. "Exp" is an experiment of [P1_EXPERIMENTS](P1_EXPERIMENTS.md).

| # | Requirement | Evidence | Test or artifact | Status | Remaining gap |
|---|---|---|---|---|---|
| 1 | Identical seed ⇒ bit-identical logs **on the reference container** | Development machine: 5 fresh processes with a random hash seed give one identical digest (2,046 main and 3,000 ground-truth records). Fresh-interpreter test. | `test_digest_reproduces_*` (dev), QA-DET tests | **BLOCKED** | Container defined since 2026-12-06 (`code/Dockerfile`, base pinned by digest, DECISION_LOG 32); the CI `main` job builds it, runs the suite and the determinism check inside it. Pending: the first CI run, or the owner's local build. The sandbox cannot reach Docker. |
| 1a | Self-reproduction on the development machine (ENVIRONMENT_PLAN §5.3) | as above | dev, QA | **PASS** | — |
| 2 | Across platforms, metrics agree within floating-point tolerance | Python 3.13 / numpy 2.2.6 against Python 3.11 / numpy 2.4.4: identical metrics except energy_total (≈1e-14 relative). Logs not bit-identical. | developer probe | **PROVISIONAL** | Neither environment is a reference platform, and 3.11 is outside the supported range |
| 3 | Each POSG element maps to a simulator component | Mapping table with attribute existence checks; R_i and γ belong to the learner (P4) | `test_every_posg_element_*` (dev, existence only), QA | **PASS** | The check is structural, not behavioural |
| 4 | Channel statistics match the configuration within sampling error | Binomial and KS tests, a full-run check; QA hand values and binomial tests | dev, QA | **PASS** | — |
| 5 | B1 runs end to end on all map families | 4 families, plus 12-run invariant tests and 150 + 80 experiment runs without failure. Coverage 0.97–1.00. | `test_b1_end_to_end_*`, QA-B1, Exp Q3-E1 / Q4-E1 | **PASS** | — |
| 6 | Different master seed ⇒ different log hash | | dev, QA | **PASS** | — |
| 7 | Validator rejects a missing or hand-edited D entry | Checks 1–4, unknown entries, ENG-0 in an evaluation config | dev, QA (each rejection checked for the intended check number) | **PASS** | — |
| 8 | `ros-floor` job green (Python 3.12, NumPy 1.26) | CI job defined | `.github/workflows/ci.yml` | **BLOCKED** (CI result only) | The job runs on GitHub (setup-python 3.12, NumPy 1.26.4); the repository exists (DECISION_LOG 31), and the first CI result after a push of the current work is missing |
| 9 | MAV-2a emulator rows (TEST_PLAN §2.8) | Closed form against exact rationals and SciPy; c_LLR interval covers 1, and the negative control is flagged | dev, QA | **PASS** | — |
| 10 | Distribution checks: exact binomial for loss, KS for delays and sensor noise | | dev, QA | **PASS** | — |
| 11 | Determinism test of ENVIRONMENT_PLAN §5.4 | Development machine only | dev | **PASS (dev only)** | Reference platform: see row 1 |
| 12 | Logging-schema test; regression A19 #17 | | dev, QA (QA flags its own check as weak) | **PASS** | — |
| 13 | CI `main` and `dev` green | Workflow defined, never run | `ci.yml` | **FAIL** (first run, 2026-12-06) | `main` in the reference container (CPython 3.14.10): 385 passed, 1 failed (calibrated entries frozen on macOS, one unit in the last place; E36, DECISION_LOG 33). Fix: test made protocol-conform; entries re-frozen from the container's output of CI run 47578580887 (DECISION_LOG 34); CI re-run pending. Results of `dev` and `ros-floor` not yet reported. Since 2026-12-05 there is a git repository with remote `origin` (GitHub `ivaziz/swarm`), created and pushed by the owner on 2026-12-05 (DECISION_LOG 31). The CI result cannot be read from the sandbox. The jobs now install from `research.lock` with `--require-hashes` (2026-12-05, DECISION_LOG 27–28). |
| 14 | QA report, from tests written from the specifications by a tester who did not write the code | Separate agent; design written before seeing the API; signatures-only binding; 167 tests; 1 finding (F-1) plus 3 observations, all dealt with | `code/tests/qa_independent/QA_REPORT.md` | **PROVISIONAL** | The tester is an AI agent of the same model family, not a human. Exposures D-1 to D-3 are disclosed. Gaps: vehicle occlusion of beams and camera, the fault parser, the event tie rule. |
| 15 | Environment spec: Python 3.14 venv, two hash-locked locks, reference container (task 1.1) | 2026-12-05: CPython 3.14.0 venv `code/.venv` installed from `research.lock` with `--require-hashes`; `pip check` clean; full suite passes on it (386 tests after DECISION_LOG 29) | `code/requirements/*.lock`, DECISION_LOG 28 | **BLOCKED** (container run only) | Venv and both locks: done (wrapt now the final release 2.5.2, DECISION_LOG 32). Container recipe written (`code/Dockerfile`); every locked package has a Linux x86-64 wheel for Python 3.14. Pending: the first build and run (CI `main` or the owner's Mac) |
| 16 | v_sim recorded (task 1.15) | About 155–230 simulated seconds per wall-clock second on the development machine | B1 end-to-end test output | **PASS** | Measured on single runs; not on reference hardware |
| 17 | MS1 recorded (definition of done) | — | — | **NOT ACHIEVED** | Rows 1, 8, 13 and 15 are BLOCKED; rows 2 and 14 are PROVISIONAL |

## Behavioural dimension (not an MS1 criterion, reported for completeness)

| Claim | Evidence | Status |
|---|---|---|
| The swarm explores effectively | Coverage 0.97–1.00 on all families (300 s, 3 robots) | Supported (engineering configuration) |
| Targets can be confirmed by B1 | P(confirm) = 0.00 [0, 0.04] at the ENG-0 separation; it rises to 0.57 [0.47, 0.67] at κ = 3 | **No** at the ENG-0 values. The mechanism is explained (Q-SIM3, PROVISIONAL). |
| Decoys rarely cause false confirmations | 0/100 per κ, upper bound 0.036 | Bounded only at the 0.036 level. MAV-8 (P8) needs the pre-registered n_dec. |
| Calibration valid on robot viewpoints | Q4-E1: reliability p = 0.77 and 0.56 | Supported for the emulator (Q-SIM4) |

## What would complete MS1

1. **Network access:** ~~compile the locks with `pip-compile --generate-hashes`, create the Python 3.14 venv~~ done 2026-12-05 (DECISION_LOG 28); ~~record the base image digest~~ recorded in `code/Dockerfile` (DECISION_LOG 32).
2. **Container:** ~~decide whether the guard may allow `code/Dockerfile`~~ approved and done 2026-12-06 (DECISION_LOG 32); build the container and rerun row 1 inside it (CI `main` job, or locally).
3. **Repository:** ~~create it, add a remote~~ done by the owner 2026-12-05 (DECISION_LOG 31); the CI result remains to be read.
4. **QA:** a human tester, or another model family, should extend the agent suite to the uncovered areas.

## Independent review plan (owner decision D4, option A, DECISION_LOG 27)

**Status: planned, not started. QA is not complete; row 14 stays PROVISIONAL until this review reports.**

**Recorded deviation.** PHASE_READINESS step D-9 and PROJECT_ROADMAP §3 require QA tests written from the specifications *before* the code. In Phase 1 the code and the developer tests came first, and the provisional QA suite was written afterwards. This cannot be repaired after the fact; it is recorded in DECISION_LOG entry 27.

| Item | Plan |
|---|---|
| Reviewer | A human tester, or an AI model from a **different** model family than the one that wrote the code and the provisional QA suite. The reviewer has written none of the existing code or tests. |
| Information rule | The reviewer first reads only the specifications (TEST_PLAN, TESTING_STRATEGY, ERROR_CONFIG_LOGGING, SOFTWARE_INTERFACES) and `code/tests/qa_independent/API_SIGNATURES.md`, and writes a test design before reading any source code or results. Any exposure to implementation output is disclosed, as in QA_REPORT §1. |
| Scope 1: gaps listed in QA_REPORT §6 | Range-sensor noise KS test; beam and camera occlusion by vehicles; the fault-schedule parser; calibration reproducibility of the CAL-PSTAGE-1 / CAL-CLLR-1 procedure; the event-queue tie rule (time, then robot index, then event-type index). |
| Scope 2: weak oracles listed in QA_REPORT §6 | QA-MAV3-2 (α_W and β_W only as a rational identity), QA-DET-3 (header only records the BLAS report), QA-LOG-4 (name distinctness only); also the other limitations of §6: the 4-connectivity assumption of QA-P8-2, bit-identity tested on the development machine only, and no fresh-seed run with Holm correction. |
| Scope 3: review | Read the 167 provisional QA tests and the developer tests for oracles that restate the implementation. Include the D6 start-up refusal and the D9 revival behaviour added on 2026-12-05. |
| Output | A test design written before the tests, the tests in `code/tests/qa_independent/`, and a report with findings ranked by severity. |
| Acceptance | Every finding is resolved or recorded as an open defect. Then row 14 may become PASS *with the recorded deviation*. MS1 is recorded only by the orchestrator in PROJECT_STATUS with this evidence (PROJECT_ROADMAP §3). |
| Owner action | Choose the reviewer and give them the files above. |
