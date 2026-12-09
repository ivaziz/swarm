# Phase 2: Module Ownership and Task Briefs

Written by the Orchestrator on 2026-12-09 ([DECISION_LOG](../DECISION_LOG.md) entries 51–54). Each definition of done was written before its work started. The rows record the current state, not evidence: evidence goes into [PHASE-STATUS](../PHASE-STATUS.md) when a row returns.

**Rule for this phase** [APPROVED] (owner, DECISION_LOG 51): P2 does not close while any Critical finding is open. F-15 and F-20 are the first work of the phase. MS1 stays closed and is not reopened. F-13 was rescoped to P4 (DECISION_LOG 54): it is a P4 close condition, not a P2 one.

## 1. Ownership table

| # | Module or row | Phase | Owner role | Definition of done | Status |
|---|---|---|---|---|---|
| 1 | F-20 (Critical): unit-tag interface | P2 | ROLE6 Findings owner | Done when the frozen oracle T-33 (TESTING_STRATEGY §2 invariant 13, §5.4) runs against a public unit-tag interface and passes: tags propagate through arithmetic, and comparing or summing mismatched tags (metres with reward; reward rate with reward amount) raises an error. The independent reviewer re-runs T-33 and gives PASS. Serves P2 exit (DECISION_LOG 51) | closed 2026-12-09 (DECISION_LOG 57) |
| 2 | F-15 (Critical), with IF-5: live BLAS/OpenMP pool evidence | P2 | ROLE6 Findings owner | Done when the M25 log header carries the live `threadpool_info()` report specified in ENVIRONMENT_PLAN §5.3, and a test shows that startup refuses a multi-threaded live pool before any numerical-library call. The reviewer re-runs T-18 on the reference container and gives PASS. Serves P2 exit and acceptance item 15 | unblocked, next for ROLE6 |
| 3 | M05 Independent Intelligence Core | P2 | ROLE2 Swarm module owner | Done when, verbatim from IMPLEMENTATION_ROADMAP Phase 2, "ξ_{i,0} hashes equal across robots except for the identity, pose and seed fields. Write-access audit passes.", the invariant property tests for (I1)–(I3) pass, control C0 shows D ≈ 0 with stub strategy logic, all five CI jobs are green and doccheck is 10 of 10. Uses the F-20 unit tags in every comparison it makes. ROLE5 reviews it independently and gives PASS, the same way as F-20 (owner decision, 2026-12-09). C0 counts only against a temporary oracle and is re-run in P4 with M07 (DECISION_LOG 59) | closed 2026-12-09 (DECISION_LOG 60); R5-1 to R5-4 open with ROLE2 |
| 4 | IF-8: `Quantity` survives `copy.deepcopy` and `pickle` | P2 | ROLE6 Findings owner | Done when `Quantity` has a `__reduce__` that rebuilds it through its constructor (DECISION_LOG 58). Tests must show that deepcopy and a pickle round trip keep value and unit for scalars and arrays, that the copy is still immutable, and that mismatched units still raise `UnitError` after the round trip. T-33 must still pass. ROLE5 reviews it together with M05 | fixed at `b24a439`, ROLE5 PASS; waiting for CI on a commit that contains it |

F-13 is not a P2 row (P4 close condition, DECISION_LOG 54). The other carried rows (F-14, F-16, F-17, F-19, F-21, IF-2, IF-3, IF-6, F-18, F-9, IF-1, and IF-7 raised in P2 (DECISION_LOG 56); IF-5 is inside row 2) are given a brief after rows 1 and 2 are closed. Order: rows 1 and 2 first. M05 starts after row 1, because it must use the unit tags rather than add them later.

## 2. Brief: F-20

```
Module: F-20 (Critical finding; unit-tag interface)   Phase: P2   Owner: ROLE6 Findings owner
Read: implementation/TESTING_STRATEGY.md §2 invariant 13 and §5.4; docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md, row T-33;
      docs/qa/MS1_INDEPENDENT_QA_REPORT_2026-12-07.md, F-20; mathematical_model/NOTATION.md for units
Acceptance criterion: "Every quantity that enters a comparison carries a unit tag, and both sides of the
      comparison carry the same tag (§5.4)" (TESTING_STRATEGY §2, invariant 13)
Definition of done: frozen oracle T-33 passes; the seven tags of §5.4 (reward amount, reward rate per
      primitive step, count, nats, metres, probability, dimensionless) exist; mismatched comparison and
      mismatched sum raise an error; full suite green on all five CI jobs; doccheck 10 of 10;
      register row F-20 updated with the command and its output
Files you may write: code/src/swarmsim/units.py (new); code/tests/unit/test_units.py (new);
      docs/qa/FINDINGS_REGISTER.md (row F-20 only); implementation/TESTING_STRATEGY.md §5.4 (only if the
      interface needs a specification change, recorded as a CL-n)
Hand back: code + the T-33 test + a change note
Blocked by: nothing
```

## 3. Brief: M05

```
Module: M05   Phase: P2   Owner: ROLE2 Swarm module owner
Read: mathematical_model/INDEPENDENT_INTELLIGENCE.md (II-1); mathematical_model/SYSTEM_FORMALIZATION.md
      (SF-1, SF-2, SF-3); architecture/MODULE_SPECIFICATIONS.md, M05; implementation/SOFTWARE_INTERFACES.md
      §9 ISimulator and §10 versioning; MODULE_IMPLEMENTATION_PLAN.md, row M05
Acceptance criterion: "ξ_{i,0} hashes equal across robots except for the identity, pose and seed fields.
      Write-access audit passes." (IMPLEMENTATION_ROADMAP, Phase 2)
Definition of done: the acceptance criterion as a test; invariant property tests for (I1)–(I3) (key test
      "Invariant properties"); a deep-copy or process-isolation test against hidden shared state (roadmap
      risk); control C0 with D ≈ 0 using stub strategy logic; every comparison uses the F-20 unit tags;
      all five CI jobs green; doccheck 10 of 10
Files you may write: code/src/swarmsim/core/ (new package); code/tests/unit/test_core_*.py (new);
      code/tests/integration/test_core_*.py (new)
Hand back: code + the key tests from the module row + a change note
Blocked by: F-20 (row 1). D-8 does not block M05; it blocks the P2/P3 lane split
```

## 4. Brief: F-15 with IF-5

```
Module: F-15 (Critical finding) with IF-5 (Major)   Phase: P2   Owner: ROLE6 Findings owner
Read: implementation/ENVIRONMENT_PLAN.md §5.1–5.3; implementation/ERROR_CONFIG_LOGGING.md §4.4;
      docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md, row T-18 and strengthening 2;
      docs/qa/MS1_INDEPENDENT_QA_REPORT_2026-12-07.md, F-15; docs/qa/FINDINGS_REGISTER.md, F-15 and IF-5;
      the current check in code/src/swarmsim/streams.py and its callers in run.py, monitoring.py, pilot_p6.py
Acceptance criterion: "Startup refuses if any BLAS/OpenMP pool reports more than one thread, before
      numerical-library use. Header report must include the live pool identities and their reported
      thread counts, not merely a generic statement or a single value." (frozen design, T-18; its
      mutants: report all pools as one thread while one actual pool has more than one; omit a pool;
      alter a pool's reported count)
Definition of done: the M25 log header carries the live threadpool_info() report (pool identities and
      reported thread counts), not only the four variables (closes IF-5); a test drives a multi-threaded
      live pool and shows startup refuses it; a test shows the refusal happens before any numerical-library
      call; the three T-18 mutants, and a mutant that removes the check or moves it after the first
      numerical call, are each caught; the
      behaviour where threadpoolctl is absent (robot-side runtime lock, ENVIRONMENT_PLAN §5.3) is stated
      and tested, or recorded as a CL-n if the specification must change; full suite green; doccheck 10
      of 10; register rows F-15 and IF-5 updated with the command and its output. Closes only after ROLE5
      re-runs T-18 on the reference container and gives PASS, and CI is green on all five jobs.
      Amended 2026-12-09 (DECISION_LOG 63): the container re-run is the CI job t18-container. ROLE5
      gives the container verdict on its log, and "all five jobs" means all CI jobs including it
Files you may write: code/src/swarmsim/streams.py; code/src/swarmsim/run.py and code/src/swarmsim/monitoring.py
      (header and startup order only); code/tests/unit/test_streams.py; new code/tests/unit/test_blas_*.py;
      docs/qa/FINDINGS_REGISTER.md (rows F-15 and IF-5 only); implementation/ENVIRONMENT_PLAN.md §5.3 (only
      through a CL-n); RESEARCH_PROGRESS_LOG.md; reports/CONSISTENCY_AUDIT.md; your STATE.md seat row
Hand back: code + the T-18 tests + the mutation count + a change note
Blocked by: nothing. The log header schema changes, so any recorded run digest moves; record that, as
      DECISION_LOG 48 did
```

**Note from ROLE5 (2026-12-09), read before starting M05.** `sum()` over a list of tagged quantities raises `UnitError`, because its default start value is the dimensionless 0. Write every sum in M05 with an explicit zero of the summed unit: `sum(xs, start=Quantity(0, REWARD))` for rewards, and the matching unit otherwise (a `REWARD` start on a list of metres also raises). Checked on `2b77660`: the default `sum` raises, the `REWARD` start returns the sum, the mismatched start raises.
