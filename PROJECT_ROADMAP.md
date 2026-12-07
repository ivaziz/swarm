# Project Roadmap

> **Single source for phase content:** [implementation/IMPLEMENTATION_ROADMAP.md](implementation/IMPLEMENTATION_ROADMAP.md) defines each phase's objectives, tasks, dependencies, deliverables, acceptance criteria, tests, risks and complexity. [implementation/MODULE_IMPLEMENTATION_PLAN.md](implementation/MODULE_IMPLEMENTATION_PLAN.md) maps the modules M01–M25 to phases. [project_management/MASTER_TIMELINE.md](project_management/MASTER_TIMELINE.md) gives the calendar and the cut lines. This file adds only the execution layer: the gates, the agent team, and the parallel lanes. It does not restate phase content. Live state is in [PROJECT_STATUS.md](PROJECT_STATUS.md).

## 1. Number of Phases

There are **12 phases, P0–P11** [APPROVED structure, IMPLEMENTATION_ROADMAP]. The roadmap was re-derived from the module dependency graph during the 2026-11-22 assessment. No phase was found to be redundant and none was missing, so the existing structure is kept. P0 is split into two gates because part of it can be finished without the supervisor:

| Phase | Name | Gate to exit | Complexity |
|---|---|---|---|
| **P0a** | Design closure (work that needs no supervisor decision). **COMPLETE 2026-11-22.** | `tools/doccheck.py` passes; independent symbol audits of all folders have no open defects; Q-R3 citations verified; T1 decision brief and closure report written | S |
| **P0b** | Supervisor approval (MS0) | Signed [DESIGN_REVIEW_CHECKLIST](reports/DESIGN_REVIEW_CHECKLIST.md); Tier-1 questions T1-1…T1-7 resolved, including G-1 and G-2 ([T1_DECISION_BRIEF](reports/T1_DECISION_BRIEF.md)); the user confirms approval; DECISION_LOG entry | external |
| P1 | Python simulation foundation | B1 runs end-to-end; determinism suite green | L |
| | *Status 2026-12-07* | Done: **MS1 recorded 2026-12-07 with open findings** (DECISION_LOG 49). Environment, reference container and CI green (DECISION_LOG 35); independent QA accepted with recorded deviations (DECISION_LOG 36); row 2 cross-platform metrics identical. See [P1_ACCEPTANCE](implementation/P1_ACCEPTANCE.md). | |
| P2 | Independent robot intelligence | Invariant tests green; control C0 shows D ≈ 0 | M |
| P3 | Navigation + C-SLAM emulator + CBBA | B1–B3 pilots; CBBA conflict-freedom property | L |
| P4 | Adaptive decision-making | B4; AB1 and AB5 runnable | L |
| P5 | Intelligent communication (walking skeleton, MS5) | Quorum safety; faulty-peer trust test; AB3 and AB4 | XL |
| P6 | Emergent communication | Safety-type exclusion property; AB6 | L |
| P7 | Memory + strategy evolution | CRDT convergence property; AB2 and AB7 | XL |
| P8 | Verification + fault tolerance | Calibration report; AB8; fault-injection study | L |
| P9 | Full integration v1.0 | Integration scenarios and soak test pass; config frozen | L |
| P10 | Scientific experiments | Pre-registered plan followed; 10 % re-run check | XL |
| P11 | ROS 2 + Gazebo replication | Three-robot Gazebo mission end-to-end; replication report | XL |

**"Final product" definition.** The deliverable is a *research system plus evidence*: the integrated simulator v1.0 (P9), the experiment results (P10) and the Gazebo replication (P11). It is not a commercial product. "Production-ready" therefore means reproducible, tested and documented, under the acceptance criteria above.

## 2. Hard Gate Before Any Code

[APPROVED, CLAUDE.md rule 3] No Python, ROS 2 or Gazebo code is written until the user confirms supervisor approval of the mathematical model (P0b). P1 cannot start before then. This gate is not bypassed by any agent.

## 3. Phase Gating Protocol (applies to every phase)

1. **Plan:** the orchestrator splits the phase into tasks by module, using the roadmap and the module plan.
2. **Parallel execution:** independent tasks go to separate agents with disjoint file ownership (§5).
3. **Integration:** only the orchestrator merges, and resolves any interface conflicts against [implementation/SOFTWARE_INTERFACES.md](implementation/SOFTWARE_INTERFACES.md).
4. **Independent verification:** the QA agent runs the tests in the phase's "Testing" row of IMPLEMENTATION_ROADMAP. It did not write the code it tests.
5. **Review:** the orchestrator re-runs the tests itself and compares the results with the acceptance criteria. Agent claims are never accepted unverified.
6. **Approval:** the phase is marked COMPLETE in PROJECT_STATUS only by the orchestrator, with the test evidence linked. A failed criterion sends the phase back for rework.

## 4. Agent Team

| Agent | Responsibility | Active in |
|---|---|---|
| Orchestrator | Plans, assigns, integrates, re-verifies and approves. Owns the decision logs and PROJECT_STATUS. | All |
| Research/Citation | Verifies references online and updates REFERENCES statuses | P0a, P10 (thesis) |
| Design Auditor | Independently checks notation, equation labels and traceability (read-only) | P0a, every phase end |
| Core-Swarm Dev | Modules M05–M22 and M24 for the current phase (including M22 in P3) | P2–P8 |
| SLAM/Navigation Dev | M02–M04, M23 (emulator, fusion, planner) | P3, P11 |
| Simulation/Infra Dev | Simulator, channel model, emulated perception M01, config, M25 logging, experiment runner | P1, P8 (M01 calibration data), P9, P10 |
| Test & QA | Unit, property, determinism, soak and fault-injection tests; never tests its own code | P1–P11 |
| Docs | Keeps the design files in step with the implementation; updates logs and the math report | All |

## 5. Parallel Lanes (dependency-aware)

```mermaid
flowchart LR
  P0a --> P0b --> P1
  P1 --> P2
  P1 --> P3
  P2 --> P4
  P3 --> P4
  P4 --> P5
  P5 --> P6
  P5 --> P7
  P7 --> P8
  P6 --> P9
  P7 --> P9
  P8 --> P9
  P9 --> P10
  P9 --> P11
  P10 --> P11
```

| Window | Lanes that may run concurrently | File-ownership rule |
|---|---|---|
| P0a | Citation research ∥ notation audit ∥ automated checks; later, folder symbol audit ∥ validator build ∥ reference verification | Agents are read-only; the orchestrator applies every edit |
| P2 ∥ P3 | Core-Swarm (robot core M05, then CBBA M22 for P3) ∥ SLAM/Navigation (emulator, fusion, planner) | `IMapProvider` is frozen before the lanes split |
| Inside each phase | Dev on module code ∥ QA writing tests against the interface specification | Tests are written from SOFTWARE_INTERFACES, not from the code |
| P6 ∥ P7 ∥ P8 (staged) | EC/language ∥ memory/CRDT ∥ verification and failure. P8 work that needs only P5 (failure detection M24, perception calibration) starts at P5's end; its integration with the replicated repository waits for P7's M16 (as in IMPLEMENTATION_ROADMAP P8 dependencies) | Disjoint module folders; shared schema changes only through the orchestrator |
| P10 ∥ P11 | Main experiments ∥ ROS 2 port of the frozen v1.0 | The P11 port never changes the P9 configuration |

## 6. Phase-0a Task List (current)

| # | Task | Owner | Depends on |
|---|---|---|---|
| 0a-1 | Automated checks: links, forbidden terms, placeholders, citation keys, Mermaid hazards | Orchestrator | — |
| 0a-2 | Verify Page–Hinkley and rank-order-centroid citations (Q-R3) and integrate them into REFERENCES | Research/Citation → Orchestrator | — |
| 0a-3 | Symbol-level notation and equation-label cross-check (CONSISTENCY_AUDIT §4, Tier-2 recommendation) | Design Auditor → Orchestrator | — |
| 0a-4 | Fix verified defects; record them in CONSISTENCY_AUDIT | Orchestrator | 0a-2, 0a-3 |
| 0a-5 | Make the validator permanent (`tools/doccheck.py`, CL-10), with a self-test and a mutation test | Orchestrator | 0a-1 |
| 0a-6 | Symbol audit of architecture/, experiments/ and implementation/; local fixes only (A15–A17) | Design Auditor → Orchestrator | 0a-4 |
| 0a-7 | Verify Hatefi2023 directly | Orchestrator | 0a-2 |
| 0a-8 | Regression against A1–A14; re-run the validator | Orchestrator | 0a-5, 0a-6 |
| 0a-9 | T1-3/T1-4 decision brief; checklist readiness; closure report | Orchestrator | 0a-8 |
| 0a-10 | Regenerate the PDFs and hand the package to the supervisor | User/team | 0a-9 |

| 0a-11 | Mathematical design package: G-1/G-2 resolutions, two-round independent verification, CL-11 … CL-13 | Research ×2, Verification ×2, Fix ×2 agents → Orchestrator | 0a-9 |

| 0a-12 | Pre-implementation preparation: architecture, environment, ROS 2, tests, pilots, phase readiness, independent review, supervisor handoff | Agents A–E, planning agent, G → Orchestrator | 0a-11 |

Tasks 0a-1 … 0a-9, 0a-11 and 0a-12 are done (2026-11-23). The per-phase implementation plan is [implementation/PHASE_READINESS.md](implementation/PHASE_READINESS.md). Task 0a-10 (regenerate the PDFs and hand over) lies with the team. The package index is [reports/MATH_DESIGN_PACKAGE.md](reports/MATH_DESIGN_PACKAGE.md). Evidence: [reports/PHASE_0A_CLOSURE_REPORT.md](reports/PHASE_0A_CLOSURE_REPORT.md).
