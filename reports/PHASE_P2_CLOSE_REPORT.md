# Phase P2 Close Report - Independent Robot Intelligence

Phase: P2 | Gate: "Invariant tests green; control C0 shows D ≈ 0" (PROJECT_ROADMAP.md §1)
Window: 2026-12-09 to 2026-12-10 | Commits: `da7c9d6`..the commit that carries this report
CI: run 48370350902 on `0947a67`: doc, security, reference-platform (main), dev, ros-floor and t18-container all green, **owner-reported** (the session sandbox cannot reach the GitHub API)
Seats active: ROLE1 Orchestrator, ROLE2 Swarm module owner, ROLE4 Simulation / infra owner, ROLE5 Independent reviewer, ROLE6 Findings owner
Status: COMPLETE WITH CARRIED ITEMS (DECISION_LOG 68)

## 1. What the phase promised

| ID | Criterion (verbatim) | Source |
|---|---|---|
| P2-A | "ξ_{i,0} hashes equal across robots except for the identity, pose and seed fields. Write-access audit passes." | IMPLEMENTATION_ROADMAP, Phase 2 |
| P2-G | "Invariant tests green; control C0 shows D ≈ 0" | PROJECT_ROADMAP §1, P2 row |
| P2-C1 | F-20 closed: frozen oracle T-33 passes against a public unit-tag interface, re-run by the independent reviewer, CI green | DECISION_LOG 51, 53; [P2_BRIEFS](../implementation/P2_BRIEFS.md) row 1 |
| P2-C2 | F-15 with IF-5 closed: "Startup refuses if any BLAS/OpenMP pool reports more than one thread, before numerical-library use. Header report must include the live pool identities and their reported thread counts, not merely a generic statement or a single value." | Frozen design T-18; P2_BRIEFS row 2 and §4, amended by DECISION_LOG 63 |
| P2-C3 | M05 to its definition of done, reviewed independently by ROLE5 | P2_BRIEFS row 3 |
| P2-R | No phase closes with an open Critical finding | DECISION_LOG 51; F-13 rescoped to P4 by DECISION_LOG 54 |

## 2. What shipped, against those criteria

| ID | Verdict | Evidence |
|---|---|---|
| P2-A | PASS | ROLE5 review at `b24a439`: acceptance test on the simulator (3 robots, 40 steps) and the II-1 unit tests pass. All exclusion-set mutants caught ([M05 review](../docs/qa/P2_M05_INDEPENDENT_REVIEW_2026-12-09.md)). Orchestrator re-run: `cd code && .venv/bin/python -m pytest -q tests/unit/test_core_invariants.py tests/integration/test_core_acceptance.py tests/integration/test_core_c0.py` printed `33 passed in 2.30s` (PHASE-STATUS round 10). CI on `b6b2fc2`, owner-reported green (DECISION_LOG 60) |
| P2-G | PASS (C0 against a temporary oracle) | (I1)–(I3) property tests over 500 seeded cases pass. C0 gives D = 0 nats exactly at ε_L 0.5 and 1.0, and the positive control gives D > 0. The oracle agrees with ROLE5's own BD-1/BD-2 to 5.6e-17. D is computed by a test-local oracle, not by M07, and the C0 re-run with M07 is a P4 close condition (DECISION_LOG 59) |
| P2-C1 | PASS | T-33 at `a6142ae`: `69 passed`, full suite `462 passed`, by ROLE5 and by the orchestrator. CI five of five green on `a6142ae`, owner-reported (DECISION_LOG 57; PHASE-STATUS round 9) |
| P2-C2 | PASS | Run 48370350902 log: `sched_getaffinity = 2`; T-18 file `8 passed in 12.53s`, no skip, including `PASSED tests/unit/test_blas_pools.py::test_refuses_a_real_multithreaded_live_pool`; full suite `518 passed` in both container jobs; main seed 1 digest `131524bd…8130` twice; t18-container digest gate passed. ROLE5 container verdict PASS ([F-15 review §12](../docs/qa/P2_F15_INDEPENDENT_REVIEW_2026-12-09.md)); DECISION_LOG 66 |
| P2-C3 | PASS | ROLE5 PASS on every row; 27 mutants, 24 killed. Full suite `510 passed in 48.43s` at `dc84f04` (PHASE-STATUS round 11) |
| P2-R | PASS | F-13 is Critical and open, but it is a P4 close condition by owner decision (DECISION_LOG 54), not a P2 item. No other Critical finding is open |
| IF-8 (row 4) | PASS | `15 passed`; 15 of 15 fail without `__reduce__`; ROLE5 PASS; CI on a commit that contains `b24a439` (DECISION_LOG 65) |

## 3. What went wrong

| Finding | Severity | Raised by | Owner | How it was resolved | Evidence | Status |
|---|---|---|---|---|---|---|
| F-20 | Critical | MS1 QA (2026-12-07) | ROLE6 | `swarmsim.units` and the T-33 oracle; CL-14 for products and quotients | DECISION_LOG 55, 57 | closed |
| F-15 | Critical | MS1 QA | ROLE6 | Live `threadpool_info()` report in the header; refusal before numerical calls; T-18 oracle | DECISION_LOG 66 | closed |
| IF-5 | Major | P1 work | ROLE6 | Same change as F-15 | DECISION_LOG 66 | closed |
| F-13 | Critical | MS1 QA | owner | Rescoped to P4: reward and discount do not exist before P4 | DECISION_LOG 54 | carried to P4 |
| IF-7 | Minor | ROLE1 during F-20 | ROLE6 | Not resolved: `Quantity` has no `__bool__` | DECISION_LOG 56 | carried |
| IF-8 | not rated | ROLE2 during M05 | ROLE6 | `Quantity.__reduce__` | DECISION_LOG 58, 65 | closed |
| R5-1 | Minor | ROLE5 | ROLE2 | Not resolved: SF-3 order test compares against the code's own constant | [register](../docs/qa/FINDINGS_REGISTER.md) | carried |
| R5-2 | Minor | ROLE5 | ROLE2 | Not resolved: isolation walker misses a shared numpy Generator | register | carried |
| R5-3 | Low | ROLE5 | ROLE2 | Not resolved: stale comments in `core/` | register | carried |
| R5-4 | Low | ROLE5 | ROLE2, or M07 owner in P4 | Not resolved: no known-value test pins the C0 oracle | register | carried |
| R5-5 | Minor | ROLE5 | ROLE6 | Not resolved: a numerical call at import time is not caught by the T-18 oracle | register | carried |
| R5-6 | Major | ROLE5 | ROLE1, ROLE6 | Introduced by the first F-15 fix (host fields in the digest). Settled by projecting the report (CL-15 (b)); cross-CPU evidence in run 48370350902 | DECISION_LOG 61, 62, 66 | closed |
| R5-7 | Low | ROLE5 | ROLE1 (assign) | Not resolved: `API_SIGNATURES.md` lists pre-F-15 signatures | register | carried |
| R5-8 | Minor | ROLE5 | ROLE1 | Stated in ENVIRONMENT_PLAN §5.3 through CL-15 (d) | DECISION_LOG 61, 66 | closed |
| R5-9 | Low | ROLE5 | ROLE6 | Not resolved: first bullet of §5.3 does not say the report is projected | register | carried |
| R5-10 | Major | ROLE5 | ROLE4 | Introduced by ROLE4: the added output line disabled `main`'s determinism check. Fixed before push | review §9, §10 | fixed and verified |
| R5-11 | Major | ROLE5 | ROLE4 | Live-pool step imported no BLAS user; the error began in ROLE5's own command text. Fixed before push | review §9, §10 | fixed and verified |
| R5-12 | Low | ROLE5 | ROLE4 | T-18 step now requires the real-pool test's PASSED line | review §10; run 48370350902 | fixed and verified |
| R5-13 | Low | ROLE5 | owner, then ROLE4 | Not resolved: SciPy's own OpenBLAS may be missing from the live-pool step | review §12 | carried |
| R5-14 | Low | ROLE5 | ROLE4 | Not resolved: `::error::` text still says `nproc` | review §11 | carried |
| R5-15 | Low | ROLE5 | ROLE1 | DECISION_LOG 64 claimed more than its sources. Corrected by entry 67; OpenBLAS sizing stays [HYPOTHESIS] | DECISION_LOG 67 | closed |

Red or failed CI and wrong assumptions during the phase:
- Run 48318416607 on `2b77660`: the dev job never acquired a macOS arm64 runner (infra, not a test result). The owner moved dev to `macos-15-intel` (`a6142ae`), so CI no longer covers macOS arm64.
- First run of `t18-container`: it stopped at `nproc 1 < 2`. DECISION_LOG 63 had attributed `nproc` = 1 to the owner's Docker Desktop. The cause was `OMP_NUM_THREADS=1` in the image (DECISION_LOG 64, 67). One red run and one correction entry. The run ID of that red run was not recorded.
- ROLE4 claimed that `main` fails calibration while the re-freeze is open. That was stale (DECISION_LOG 34) and was corrected by ROLE5.

## 4. What blocked, and what it cost

| Blocker | Owner | Days lost | What unblocked it |
|---|---|---|---|
| `gh` fails TLS verification inside the sandbox, so no seat can read CI | project owner | under one day; every CI result needed an owner paste | Owner pastes. Still in force |
| Docker socket denied inside the sandbox | project owner | under one day | T-18 container run moved to CI (DECISION_LOG 63) |
| `nproc` = 1 misread as a CPU limit | ROLE1 | under one day; one red CI run | Gate changed to `sched_getaffinity` (`0e2adaf`); DECISION_LOG 64, 67 |
| dev job not acquired by a hosted runner | project owner | under one day | Re-run on `macos-15-intel` |
| Usage limit stopped one ROLE5 run before it wrote anything | ROLE1 | under one day | Same task re-dispatched after the reset |
| D-8, `IMapProvider` freeze | ROLE1 with ROLE3 | none in P2; it gates the P3 lane | Not unblocked; carried |

## 5. Decisions taken

| DECISION_LOG # | Type | What changed | File it changed |
|---|---|---|---|
| 51 | APPROVED | No phase closes with an open Critical | P2_BRIEFS |
| 52 | APPROVED | doccheck allow-list for prohibited terms extended to `.claude/roles/` | tools/doccheck.py |
| 53 | DESIGN | P2 ownership and order | P2_BRIEFS |
| 54 | APPROVED | F-13 rescoped to P4; T-04 amended | P2_BRIEFS; frozen design |
| 55 | CLARIFICATION | CL-14, exponent model for unit tags | DESIGN_DECISIONS §3 |
| 56 | APPROVED | IF-7 raised, Minor | FINDINGS_REGISTER |
| 57 | APPROVED | F-20 closed | P2_BRIEFS |
| 58 | APPROVED | IF-8 raised, fix by `__reduce__` | units.py |
| 59 | DEFERRED | C0 oracle temporary; re-run with M07 in P4 | P2_BRIEFS |
| 60 | APPROVED | M05 closed | P2_BRIEFS |
| 61 | CLARIFICATION | CL-15, recording of the live pool report | DESIGN_DECISIONS §3; ENVIRONMENT_PLAN §5.3 |
| 62 | APPROVED | R5-6 settled by projection; CPU class in run identity rejected | monitoring.py |
| 63 | APPROVED | T-18 container run moved into CI job `t18-container` | ci.yml; P2_BRIEFS |
| 64 | CLARIFICATION | Correction of the cause of `nproc` = 1 | ci.yml |
| 65 | APPROVED | IF-8 closed | P2_BRIEFS |
| 66 | APPROVED | F-15, IF-5, R5-6, R5-8 closed | P2_BRIEFS |
| 67 | CLARIFICATION | Evidence and limit of entry 64; R5-15 closed | DECISION_LOG |
| 68 | APPROVED | Phase 2 COMPLETE with carried items | PHASE-STATUS; this report |

## 6. What changed in the repository

- `code/src/swarmsim/units.py`: new unit-tag interface (F-20), then `__reduce__` (IF-8).
- `code/src/swarmsim/core/`: new package for M05 (ξ container with per-field write audit, SF-3 orchestration, stubs).
- `code/src/swarmsim/streams.py`, `run.py`, `monitoring.py`: live pool snapshot returned by the start-up check and recorded, projected, in the header (F-15, IF-5, CL-15).
- `code/tests/`: `test_units.py` (T-33), `test_units_copy.py` (IF-8), `test_core_invariants.py`, `test_core_acceptance.py`, `test_core_c0.py` (M05), `test_blas_pools.py` (T-18).
- `.github/workflows/ci.yml`: dev on `macos-15-intel`; `main` exposes its seed 1 digest; new job `t18-container`.
- `implementation/ENVIRONMENT_PLAN.md` §5.3: reworded to CL-15; the IF-5 disagreement item removed.
- `DESIGN_DECISIONS.md` §3: CL-14 and CL-15 added for supervisor approval; `project_management/OPEN_RESEARCH_QUESTIONS.md` T1-1 now covers CL-1 to CL-15.
- `implementation/P2_BRIEFS.md`: ownership table and briefs for F-20, M05, F-15, IF-8.
- `docs/qa/`: two independent reviews (M05, F-15) and the register rows above.
- `DECISION_LOG.md` 51–68, `PHASE-STATUS.md` rounds 7–13, `RESEARCH_PROGRESS_LOG.md`, `reports/CONSISTENCY_AUDIT.md`, `STATE.md`.

## 7. Carried into the next phase

| Item | Kind (finding / blocker / decision) | ID | Owner | Why it could not close here |
|---|---|---|---|---|
| Reward and discount observability | finding (Critical) | F-13 | owner | M06 and M09 are built in P4 (DECISION_LOG 54) |
| C0 with the production estimator | decision | DECISION_LOG 59 | M07 owner | M07 is built in P4 |
| `IMapProvider` freeze | blocker | D-8 | ROLE1 with ROLE3 | Needs the SLAM lane; gates P3 |
| P2 review findings | finding | R5-1, R5-2, R5-5 (Minor); R5-3, R5-4, R5-7, R5-9, R5-13, R5-14 (Low) | ROLE2, ROLE6, ROLE4, ROLE1 | Not blocking; queued |
| Truth test on `Quantity` | finding (Minor) | IF-7 | ROLE6 | Queued after F-15 |
| Phase 1 carry-overs not touched in P2 | finding | F-14, F-16, F-17, F-19, F-21, IF-2, IF-3, IF-6 (Major); F-18, IF-1 (Minor); F-9 | ROLE6 | Not P2 close conditions (P2_BRIEFS, note under the ownership table) |
| macOS arm64 not covered by CI | decision | open decision on STATE.md | project owner | Owner has not decided |
| Register status cells for F-15, IF-5, IF-8, R5-6, R5-8, R5-15 | finding bookkeeping | as listed | ROLE6 | The register is not an orchestrator file; closures are recorded in DECISION_LOG 65–67 |

## 8. Visual evidence

None, because P2 delivers a robot-agent framework with stub modules and no behaviour worth plotting. The one quantity of interest, the C0 divergence D, is exactly 0 under identical conditions. A plot of D against ε_L would show a constant. A meaningful figure belongs to P4, when M07 estimates D on learned policies.

## 9. Honest accounting

- Claimed and not independently verified: every CI job conclusion in this phase is owner-reported. No seat read GitHub Actions directly, because `gh` fails TLS in the sandbox. The t18-container digest lines `this runner` and `main job` were not pasted. Their equality is inferred from the job's success and the fail-closed step that ROLE5 checked. That OpenBLAS sizes its pool from the affinity count is [HYPOTHESIS] (DECISION_LOG 67).
- Waived, and on whose decision: no acceptance item was waived. F-13 was rescoped, not waived, by the owner (DECISION_LOG 54). C0 counts against a temporary oracle by owner decision (DECISION_LOG 59).
- Cut, and what the cut costs later: macOS arm64 left CI when dev moved to `macos-15-intel`, so arm64 regressions are caught only on the developer's machine. On that machine threadpoolctl does not see Accelerate (`[]`), and the four environment variables are the only guard (CL-15 (d)).
- Known to be fragile, and what would expose it: R5-6 has one CPU pair (SkylakeX and Haswell), one seed and one episode as cross-CPU evidence. R5-5: an import-time numerical call would not be caught by T-18. R5-1 and R5-2: the SF-3 order test and the isolation test have known blind spots. CL-14 and CL-15 await supervisor approval.

## 10. Pointers

PHASE-STATUS rows: §1 Phase 2 row; §7 rounds 7–13
Findings register rows: F-13, F-15, F-20, IF-5, IF-7, IF-8, R5-1 to R5-15
DECISION_LOG entries: 51–68
CI runs: 48318416607 (`2b77660`, dev not run), owner-reported runs on `a6142ae` and `b6b2fc2` (IDs not supplied), 48370350902 (`0947a67`)
Figures: none (§8)
