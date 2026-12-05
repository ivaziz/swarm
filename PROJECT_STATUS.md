# Project Status

**Last updated:** 2026-12-05 (stale-document corrections; MS0 recorded 2026-11-28; P1 in progress) · **Roadmap:** [PROJECT_ROADMAP.md](PROJECT_ROADMAP.md) · **Phase details:** [implementation/IMPLEMENTATION_ROADMAP.md](implementation/IMPLEMENTATION_ROADMAP.md) · **Handoff:** [reports/PHASE_0A_CLOSURE_REPORT.md](reports/PHASE_0A_CLOSURE_REPORT.md)

## 1. Current Position

| Item | State |
|---|---|
| Current phase | **P1 in progress.** MS0 recorded 2026-11-28 on the user's confirmation of supervisor approval (DECISION_LOG 23). Code: [code/README.md](code/README.md). MS1 **not** recorded. |
| Completed | P0a closure; mathematical design package (CL-11…CL-13); **pre-implementation preparation** (architecture, environment, ROS 2, tests, pilots, phase readiness), independently reviewed |
| Blocked | P1 task 1.1, container part only (Docker socket denied, guard blocks a container recipe; the locks and the Python 3.14 environment exist since 2026-12-05) and task 1.2 (CI): no repository. Independent QA of P1 is provisional (same model family, DECISION_LOG 26). P2–P11 wait for MS1. |

| Progress dimension | Honest estimate |
|---|---|
| Documentation | Phase 0 complete. Supervisor PDFs are **outdated** (2026-11-18) and not regenerated. |
| Mathematical design | Complete as a proposal; supervisor inputs pending |
| Implementation preparation | Complete for everything that can be decided before approval. The remaining inputs are the supervisor's (handoff §2). |
| Implementation | P1: 12 of 15 tasks implemented with tests (1.3–1.13 and 1.15); 1.2 prepared (CI definition written, never run); 1.1 partly done (locks and Python 3.14 environment 2026-12-05; container blocked); 1.14 tests exist but are not independent QA. P2–P11: 0 %. |
| System testing | 370 tests pass on the development machine (2026-11-28): 203 by the developer and 167 by an independent QA agent of the same model family (provisional QA). Bit identity across 5 fresh processes on the development machine. Reference container, `ros-floor` and CI: BLOCKED. Acceptance matrix: [P1_ACCEPTANCE](implementation/P1_ACCEPTANCE.md); MS1 **not** achieved. |
| Final-product readiness | About 6–8 % of the roadmap by weight. Only P0 is done. |

## 2. Phase Log

| Phase | Status | Gate evidence |
|---|---|---|
| P0a Design closure | **COMPLETE** | CONSISTENCY_AUDIT §7–§8 |
| P0a+ Mathematical design package | **COMPLETE (proposal)** | CONSISTENCY_AUDIT §9; MATH_DESIGN_PACKAGE |
| P0a++ Pre-implementation preparation | **COMPLETE** | CONSISTENCY_AUDIT §10; PHASE_READINESS; SUPERVISOR_HANDOFF |
| P0b Supervisor approval | **MS0 RECORDED** 2026-11-28 | User confirmation (DECISION_LOG 23). Signed checklist and individual T1 outcomes not provided. |
| P1 Simulation foundation | **IN PROGRESS** | [code/README §3](code/README.md); MS1 needs CI, the reference-container check and independent QA |
| P2–P11 | NOT STARTED | Gated on MS1 |

## 3. Test Results (first run 2026-11-22; re-run 2026-12-05)

Command: `python3 tools/doccheck.py` (see [tools/README.md](tools/README.md); the tool exists under clarification CL-10, pending the supervisor). Last re-run 2026-12-05: 98 files, 67 citation keys, 83 labels defined and 83 catalogued; all ten checks PASS.

| Check | Result |
|---|---|
| Relative links and heading anchors (98 files) | PASS (0 broken) |
| Placeholder markers | PASS (0) |
| ACO/pheromone terms outside the reviewed allow-list | PASS (0) |
| Citation keys (single and grouped) in REFERENCES | PASS (67 keys, 0 unknown) |
| Mermaid sequence-message semicolons | PASS (0) |
| Equation labels: unique, catalogued, no dangling references | PASS (83 defined = 83 catalogued) |
| Mathematical verification, two independent rounds | Round 1: 44 findings (4 critical); round 2: 17 findings (0 critical). All resolved (CONSISTENCY_AUDIT §9). |
| Validator self-test and mutation test (6 injected defects) | PASS (all detected) |
| Symbol audit, all folders (manual, independent agent plus orchestrator re-read) | Clean after the local fixes A15–A17. The remaining overloads are documented (NOTATION §15, Q-N1). |

## 4. Work Record

| Date | Task | Agent | Verified by orchestrator |
|---|---|---|---|
| 2026-11-22 | Automated checks; roadmap and status | Orchestrator | Yes |
| 2026-11-22 | Q-R3 citations | Citation agent (read-only) | Yes: Crossref, every DOI |
| 2026-11-22 | Notation and label audit, math and algorithm folders (A9–A14) | Design-auditor agent (read-only) | Yes: each finding re-read |
| 2026-11-22 | Permanent validator `tools/doccheck.py` (CL-10) | Orchestrator | Self-test and mutation test |
| 2026-11-22 | Symbol audit, architecture/experiments/implementation (A15–A17) | Design-auditor agent (read-only) | Yes: every cited line re-read; fixes local only |
| 2026-11-22 | Hatefi2023 verification (upgraded to V) | Orchestrator, directly | Crossref, publisher metadata, full text |
| 2026-11-22 | T1-3/T1-4 decision brief; closure report | Orchestrator | No choices made on the supervisor's behalf |

The files changed are listed in [CONSISTENCY_AUDIT §7–§8](reports/CONSISTENCY_AUDIT.md) and [DECISION_LOG](DECISION_LOG.md) entries 14–17.

## 5. Known Issues

| ID | Severity | Issue | Owner |
|---|---|---|---|
| PDF | **High (before sending)** | `reports/*.pdf` date from 2026-11-18. Not regenerated: the original conversion workflow is undocumented and no converter is installed (DECISION_LOG 22). | Team: regenerate with their original tool |
| G-1 | Closed (proposal) | CL-12. The ordering itself awaits the supervisor. | Supervisor |
| G-2 / Q-V2 | Closed (proposal) | CL-13. Cost ratios and the decoy budget await the supervisor. | Supervisor |
| IMapProvider | Medium | No record of the SLAM sub-team's agreement | SLAM sub-team |
| Calendar | Low | MASTER_TIMELINE not mapped to university deadlines | Team |
| Q-N1 | Low | Overloaded letters documented but not yet renamed | Team, at the notation freeze |
| Q-R3 residual | Low | The ROC formula has not been read in the closed-access originals (V-partial kept) | Team (library) |
| T1-1…T1-7 | **Open** | Approval reported as a whole; individual outcomes not recorded. T1-4 inputs block P8; T1-3 blocks P4 weights. | Supervisor / team |
| WRAPT | Low | The research lock pins the pre-release `wrapt==2.6.0.dev1` (through formulaic, a statsmodels dependency; DECISION_LOG 28). Replace it with a final release at the next deliberate lock upgrade (ENVIRONMENT_PLAN §4 step 4). | Team |
| ENV | **High (P1)** | Hash-locked locks and the Python 3.14 environment exist since 2026-12-05 (DECISION_LOG 28). The reference container does not: the sandbox denies the Docker socket and the guard blocks a container recipe in `code/`. | Owner (container build outside the sandbox) |
| QA | **High (P1)** | Provisional only: 167 tests in `code/tests/qa_independent/` were written from the specifications by a separate agent of the same model family (DECISION_LOG 26; [P1_ACCEPTANCE](implementation/P1_ACCEPTANCE.md) row 14 PROVISIONAL). PROJECT_ROADMAP §3 (rule 4) requires independent QA before MS1; a human tester or another model family is still needed (P1_ACCEPTANCE, "What would complete MS1" item 4). | Team / QA agent |

## 6. Next Execution Steps

1. **Done 2026-11-28:** MS0 recorded (DECISION_LOG 23) and P1 started. The earlier handoff steps remain in [PHASE_0A_CLOSURE_REPORT §7](reports/PHASE_0A_CLOSURE_REPORT.md); the PDFs are still not regenerated (known issue PDF, DECISION_LOG 22).
2. **To complete MS1** ([P1_ACCEPTANCE](implementation/P1_ACCEPTANCE.md), "What would complete MS1"): the reference container (hash-locked locks and the Python 3.14 environment done 2026-12-05, DECISION_LOG 28), a git repository with a remote so that CI can run, and non-provisional QA. Development tests: 373 pass on Python 3.11, 3.13 and 3.14 (2026-12-05, after DECISION_LOG 27–28; `python3 -m pytest -q tests` in `code/`).
3. **Owner choices:** D1–D12 in [DECISIONS-NEEDED.md](DECISIONS-NEEDED.md) are open and are not decided here.
