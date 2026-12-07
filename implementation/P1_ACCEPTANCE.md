# Phase 1 Acceptance Matrix (MS1)

**Date:** 2026-11-28; CI rows updated 2026-12-07 from CI run 47579430994, read with the GitHub API (DECISION_LOG 35).

**Sources of the criteria:** [IMPLEMENTATION_ROADMAP](IMPLEMENTATION_ROADMAP.md) Phase 1, and [PHASE_READINESS](PHASE_READINESS.md) P1 (acceptance, the *added* items, and the definition of done).

**Statuses:** PASS, FAIL, BLOCKED, NOT TESTED, PROVISIONAL.

**Evidence:** "dev" is the developer's test suite. "QA" is the independent agent suite in `code/tests/qa_independent/`. "Exp" is an experiment of [P1_EXPERIMENTS](P1_EXPERIMENTS.md).

| # | Requirement | Evidence | Test or artifact | Status | Remaining gap |
|---|---|---|---|---|---|
| 1 | Identical seed ⇒ bit-identical logs **on the reference container** | Development machine: 5 fresh processes with a random hash seed give one identical digest (2,046 main and 3,000 ground-truth records). Fresh-interpreter test. | `test_digest_reproduces_*` (dev), QA-DET tests; CI run 47579430994 (commit `31db2b7`), job `reference-platform (main)`, step `Determinism in the container`: seed 1 gives `9f08c8fb…6fad` in two separate container runs, seed 2 gives `ab20bf65…d4e7`; the step asserts both | **PASS** | — |
| 1a | Self-reproduction on the development machine (ENVIRONMENT_PLAN §5.3) | as above | dev, QA | **PASS** | — |
| 2 | Across platforms, metrics agree within floating-point tolerance | Python 3.13 / numpy 2.2.6 against Python 3.11 / numpy 2.4.4: identical metrics except energy_total (≈1e-14 relative). Logs not bit-identical. | developer probe | **PROVISIONAL** | The reference container now runs (row 1), but CI run 47579430994 prints only its digests, not its metrics. The digests differ across platforms (seed 1, `train` 0: container `9f08c8fb…`, macOS venv `1d94c658…`), which is allowed; the metric comparison itself is missing. Needed: the full output of `python -m swarmsim.run --config configs/engineering_v0.toml --seed 1 --family train --index 0` inside the container, compared line by line with the development machine's output (PHASE-STATUS §5) |
| 3 | Each POSG element maps to a simulator component | Mapping table with attribute existence checks; R_i and γ belong to the learner (P4) | `test_every_posg_element_*` (dev, existence only), QA | **PASS** | The check is structural, not behavioural |
| 4 | Channel statistics match the configuration within sampling error | Binomial and KS tests, a full-run check; QA hand values and binomial tests | dev, QA | **PASS** | — |
| 5 | B1 runs end to end on all map families | 4 families, plus 12-run invariant tests and 150 + 80 experiment runs without failure. Coverage 0.97–1.00. | `test_b1_end_to_end_*`, QA-B1, Exp Q3-E1 / Q4-E1 | **PASS** | — |
| 6 | Different master seed ⇒ different log hash | | dev, QA | **PASS** | — |
| 7 | Validator rejects a missing or hand-edited D entry | Checks 1–4, unknown entries, ENG-0 in an evaluation config | dev, QA (each rejection checked for the intended check number) | **PASS** | — |
| 8 | `ros-floor` job green (Python 3.12, NumPy 1.26) | CI run 47579430994, job `ros-floor` (ubuntu-26.04, Python 3.12, NumPy 1.26.4, SciPy 1.11.4): `137 passed, 1 skipped` | `.github/workflows/ci.yml` | **PASS** | The one skip is the `importorskip` of threadpoolctl in `tests/unit/test_streams.py`; the job does not install threadpoolctl (the same skip as on Python 3.11, DECISION_LOG 28) |
| 9 | MAV-2a emulator rows (TEST_PLAN §2.8) | Closed form against exact rationals and SciPy; c_LLR interval covers 1, and the negative control is flagged | dev, QA | **PASS** | — |
| 10 | Distribution checks: exact binomial for loss, KS for delays and sensor noise | | dev, QA | **PASS** | — |
| 11 | Determinism test of ENVIRONMENT_PLAN §5.4 | Development machine and reference container | dev; CI run 47579430994 (row 1) | **PASS** | — |
| 12 | Logging-schema test; regression A19 #17 | | dev, QA (QA flags its own check as weak) | **PASS** | — |
| 13 | CI `main` and `dev` green | CI run 47579430994 (commit `31db2b7`): `reference-platform (main)` in the container (CPython 3.14.10, linux/amd64) `386 passed`, and the step fails on any skip; `dev` (macos-26-arm64, Python 3.14, `research.lock` with `--require-hashes`) `386 passed`; `doc` 10 of 10 PASS; `security` `Ran 18 tests … OK`, guard identical to its known-good copy | `ci.yml` | **PASS** | The earlier runs 47571187748, 47577763196 and 47578580887 failed (E36, DECISION_LOG 33–34). Run 47579430994 is the first green run, on the current HEAD |
| 14 | QA report, from tests written from the specifications by a tester who did not write the code | Independent review, 2026-12-07, by OpenAI GPT-6 (a different model family; identity as declared in the report, registered by the owner). Stage A test design v2.0 (43 cases) written from the specifications and frozen before the API was seen; Stage B binding to `API_SIGNATURES` with no amendment; report verdict for item 14: SATISFIED. Findings F-1 to F-21 recorded in the [findings register](../docs/qa/FINDINGS_REGISTER.md): F-12 resolved at oracle level, all others open (F-13, F-15, F-20 Critical). Earlier provisional suite: 167 tests, `code/tests/qa_independent/QA_REPORT.md` | [MS1_INDEPENDENT_QA_REPORT_2026-12-07](../docs/qa/MS1_INDEPENDENT_QA_REPORT_2026-12-07.md) | **PASS** (owner acceptance, with recorded deviations) | Deviations: the QA tests came after the code (DECISION_LOG 27). Against the review plan below: no executable tests were written or run (report Part 6, limit 1); Scope 3 (review of the existing tests) was not performed, since no test source was supplied; the Stage A design is not stored in the repository; prior project context was disclosed by the reviewer. |
| 15 | Environment spec: Python 3.14 venv, two hash-locked locks, reference container (task 1.1) | 2026-12-05: CPython 3.14.0 venv `code/.venv` installed from `research.lock` with `--require-hashes`; `pip check` clean; full suite passes on it (386 tests after DECISION_LOG 29) | `code/requirements/*.lock`, DECISION_LOG 28; CI run 47579430994, job `reference-platform (main)`: image built `FROM python:3.14.10-slim@sha256:f57c4c23…a604`, image id `sha256:148dc626…abc5`, `research.lock` installed with `--require-hashes`, numpy 2.5.5, scipy 1.18.1, OpenBLAS with 1 thread, `SWARMSIM_REFERENCE_PLATFORM = 1` | **PASS** | — |
| 16 | v_sim recorded (task 1.15) | About 155–230 simulated seconds per wall-clock second on the development machine | B1 end-to-end test output | **PASS** | Measured on single runs; not on reference hardware |
| 17 | MS1 recorded (definition of done) | — | — | **NOT ACHIEVED** (2026-12-07) | Rows 1, 8, 13 and 15 passed in CI run 47579430994. Row 14 passed by owner acceptance on 2026-12-07 (DECISION_LOG 36). MS1 is still not recorded because row 2 is PROVISIONAL: it needs the container's metrics compared with the development machine's |

## Behavioural dimension (not an MS1 criterion, reported for completeness)

| Claim | Evidence | Status |
|---|---|---|
| The swarm explores effectively | Coverage 0.97–1.00 on all families (300 s, 3 robots) | Supported (engineering configuration) |
| Targets can be confirmed by B1 | P(confirm) = 0.00 [0, 0.04] at the ENG-0 separation; it rises to 0.57 [0.47, 0.67] at κ = 3 | **No** at the ENG-0 values. The mechanism is explained (Q-SIM3, PROVISIONAL). |
| Decoys rarely cause false confirmations | 0/100 per κ, upper bound 0.036 | Bounded only at the 0.036 level. MAV-8 (P8) needs the pre-registered n_dec. |
| Calibration valid on robot viewpoints | Q4-E1: reliability p = 0.77 and 0.56 | Supported for the emulator (Q-SIM4) |

## What would complete MS1

1. **Network access:** ~~compile the locks with `pip-compile --generate-hashes`, create the Python 3.14 venv~~ done 2026-12-05 (DECISION_LOG 28); ~~record the base image digest~~ recorded in `code/Dockerfile` (DECISION_LOG 32).
2. **Container:** ~~decide whether the guard may allow `code/Dockerfile`~~ approved and done 2026-12-06 (DECISION_LOG 32); ~~build the container and rerun row 1 inside it~~ done in CI run 47579430994 (DECISION_LOG 35).
3. **Repository:** ~~create it, add a remote~~ done by the owner 2026-12-05 (DECISION_LOG 31); ~~the CI result remains to be read~~ green in CI run 47579430994 (DECISION_LOG 35).
4. **QA:** ~~a human tester, or another model family, should extend the agent suite to the uncovered areas~~ independent review by OpenAI GPT-6 reported 2026-12-07; row 14 accepted by the owner with recorded deviations (DECISION_LOG 36).
5. **Row 2:** the container's metrics for one run, compared with the development machine's (PHASE-STATUS §5).

## Independent review plan (owner decision D4, option A, DECISION_LOG 27)

**Status: reported 2026-12-07 ([MS1_INDEPENDENT_QA_REPORT_2026-12-07](../docs/qa/MS1_INDEPENDENT_QA_REPORT_2026-12-07.md)); findings recorded as open defects in the [findings register](../docs/qa/FINDINGS_REGISTER.md); row 14 PASS by owner acceptance, with the deviations listed in row 14.**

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
| Owner action | Choose the reviewer and give them [P1_QA_HANDOVER](P1_QA_HANDOVER.md). |
