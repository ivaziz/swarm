# Phase 1 Independent QA: Reviewer Handover

**Date:** 2026-12-07. **Governs:** [P1_ACCEPTANCE](P1_ACCEPTANCE.md) row 14 and "Independent review plan" (owner decision D4, option A, DECISION_LOG 27); PHASE_READINESS step D-9 and PROJECT_ROADMAP §3 rule 4. **Status:** not started. A reviewer has not been appointed.

## 1. Who may review

A human tester, or an AI model from a **different model family** than the one that wrote the code and the provisional QA suite. The reviewer must not have written any of the existing code or tests. A new session of the same model family does **not** count as independent. The owner appoints the reviewer. The developer and the orchestrator may not sign row 14.

## 2. Reading order (information rule)

Read **only** these files first, and write a test design before opening any source code, test, log or result:

1. [TEST_PLAN](TEST_PLAN.md)
2. [TESTING_STRATEGY](TESTING_STRATEGY.md)
3. [ERROR_CONFIG_LOGGING](../architecture/ERROR_CONFIG_LOGGING.md)
4. [SOFTWARE_INTERFACES](SOFTWARE_INTERFACES.md)
5. [API_SIGNATURES](../code/tests/qa_independent/API_SIGNATURES.md): the only binding to the code, signatures only

Disclose any exposure to implementation output in the report, as [QA_REPORT](../code/tests/qa_independent/QA_REPORT.md) §1 does.

## 3. Scope

| Scope | Items |
|---|---|
| 1. Gaps (QA_REPORT §6) | Range-sensor noise KS test; beam and camera occlusion by vehicles; the fault-schedule parser; calibration reproducibility of CAL-PSTAGE-1 / CAL-CLLR-1; the event-queue tie rule (time, then robot index, then event-type index) |
| 2. Weak oracles (QA_REPORT §6) | QA-MAV3-2 (α_W, β_W only as a rational identity); QA-DET-3 (header only records the BLAS report); QA-LOG-4 (name distinctness only); the 4-connectivity assumption of QA-P8-2; no fresh-seed run with Holm correction. Bit-identity on the reference container is now covered by CI run 47579430994 (DECISION_LOG 35); the reviewer may still test it independently |
| 3. Review | Read the 167 provisional QA tests and the developer tests for oracles that restate the implementation. Include the D6 start-up refusal (multi-threaded BLAS) and the D9 revival behaviour |

## 4. Deliverables

1. A test design, dated, written before the tests.
2. The tests, in `code/tests/qa_independent/`.
3. A report with findings ranked by severity.

## 5. How the result is accepted

Every finding is either resolved or recorded as an open defect. Row 14 then becomes PASS *with the recorded deviation* (QA tests were written after the code in Phase 1; DECISION_LOG 27). The orchestrator records MS1 in PROJECT_STATUS only once every MS1 row is PASS.

## 6. How to run the suite

From `code/`, on the locked environment: `.venv/bin/python -m pytest -q -p no:cacheprovider` (386 passed on 2026-12-07). Run it only after the test design is written.
