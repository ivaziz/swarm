# Supervisor Handoff: Mathematical Design Approval and Implementation Readiness

**Date:** 2026-11-23 · **Requested decision:** approve, approve with changes, or revise the mathematical model (milestone MS0).
**Status:** not approved. No system code exists. Implementation (P1) cannot start until the supervisor approves and the student confirms it to the project (CLAUDE.md rule 3). **Superseded (note added 2026-12-05) by [DECISION_LOG](../DECISION_LOG.md) entry 23:** MS0 was recorded on 2026-11-28 and Phase 1 code now exists in `code/`. The status above is kept as the snapshot of 2026-11-23.

## 1. The Design in One Page

Three identical robots each learn online and independently. They explore an unknown urban area, build a shared map, and search for and verify vehicles. There is no master robot, and shared knowledge lives in replicated CRDT stores on each robot.

| Layer | Method (all [PROPOSED] unless stated) | Key equations |
|---|---|---|
| Formalism | Partially observable stochastic game with communication actions | SF-1 … SF-4 |
| Strategy choice | Factored, discounted LinUCB over 4 strategy dimensions, centred rewards | CB-1 … CB-4 |
| Goal choice | Linear SMDP-SARSA; CBBA bids with a common positive shift; Monte-Carlo replay | RL-1 … RL-5, HL-1, HL-2 |
| Reward | Hybrid difference reward; weights from the priority ordering (G-1 closed) | RW-1 … RW-7 |
| Diversity | Performance-coupled target band; online-sign actuator | BD-1 … BD-5 |
| Trust and sharing | Context-specific Beta trust with leave-one-source-out checks; KL value of information | TR-1 … TR-7, KS-1 … KS-6 |
| Collective decisions | Quorum votes with per-key vote locks and ballots | NC-1, NC-2 |
| Verification | SPRT on the evidence log-likelihood ratio, Bonferroni share per robot, P8 acceptance test (G-2 closed) | MAV-1 … MAV-9 |
| Failure handling | φ-accrual detection with a Bayesian failure-vs.-comm-loss classifier | FR-1 … FR-4 |

**Full package:** [MATH_DESIGN_PACKAGE](MATH_DESIGN_PACKAGE.md), with 83 labelled equations in [MATHEMATICAL_MODEL_REPORT](MATHEMATICAL_MODEL_REPORT.md).

**Verification of the package:**
- Two independent verification rounds were run ([CONSISTENCY_AUDIT §9](CONSISTENCY_AUDIT.md)).
- Round 1 found 44 issues (4 critical), all fixed.
- Round 2 found 17 issues (no critical ones), all fixed.
- The documentation validator passes all 10 checks.
- All 67 references carry a verification status.

**What is claimed and what is not:**
- One result is established theory, given four assumptions that the design enforces: the team-level false-confirmation bound α_W.
- Everything about learning, diversity and cooperation is a hypothesis to be tested.
- No convergence is claimed (CL-3).

## 2. Decisions Requested from the Supervisor

| # | Decision | Where | Proposal |
|---|---|---|---|
| 1 | Approve clarifications CL-1 … CL-13 | [DESIGN_DECISIONS §3](../DESIGN_DECISIONS.md) | As written |
| 2 | **T1-3: reward priority ordering** | [T1_DECISION_BRIEF](T1_DECISION_BRIEF.md) | conf ≻ rej ≻ cov ≻ E ≻ t |
| 3 | **T1-4: cost ratios** C_FP/C_FN (false confirmation vs. missed vehicle) and c_obs/C_FN (one verification observation vs. a miss) | MAV §12.1 | Supervisor's judgement; these fix α_err and β_err through MAV-9 |
| 4 | **P8 decoy budget** (number of placed decoys affordable in simulation) | MAV §13.1, [PILOT_PROTOCOLS](../experiments/PILOT_PROTOCOLS.md) P-5 | A few hundred decoys suffice if the pilot shows a true FPR near α_err/2. If the system sits at α_err, 10⁴–10⁵ or more are needed. |
| 5 | Whether the verification bound must also cover moving targets | MAV §4 (iv) | Static targets only; moving targets tested as a hypothesis |
| 6 | Minimal-viable-first scope and cut lines (T1-2) | [MASTER_TIMELINE](../project_management/MASTER_TIMELINE.md) | As written |
| 7 | "Decentralised multi-robot team with swarm-inspired principles" framing (T1-5) | LITERATURE_REVIEW §1 | As written |
| 8 | Emergent "language" limited to a compression code over a fixed meaning space (T1-6) | EMERGENT_COMMUNICATION §9 | As written |
| 9 | Pilot conventions (Q-P4): design-point rule, worst-case design effect, weight-robustness threshold | [PILOT_PROTOCOLS](../experiments/PILOT_PROTOCOLS.md) | As written |

The checklist to sign is [DESIGN_REVIEW_CHECKLIST](DESIGN_REVIEW_CHECKLIST.md).

## 3. Remaining Academic Questions (do not block approval)

| ID | Question |
|---|---|
| R-LIT-1 | A systematic literature search (Scopus/IEEE Xplore) to confirm the research gap |
| Q-N1 | Renaming the overloaded symbols at the notation freeze |
| Q-SLAM, Q-SLAM2 | C-SLAM framework. Swarm-SLAM documents only ROS 2 Foxy, so a port is needed; the emulator is the fallback. |
| Q-ART | Statistical method for the non-parametric factorial analysis in Phase 10 |
| Hypotheses | BD-4 sign estimate (pilot P-1); RL-5 replay bias (P-2); weight robustness (P-3) |

## 4. Implementation Readiness (prepared, not started)

| Area | Deliverable | State |
|---|---|---|
| Architecture | 25 modules, dependency graph, traceability to labels and requirements, error handling, configuration, logging | Ready: [MODULE_SPECIFICATIONS](../architecture/MODULE_SPECIFICATIONS.md), [ERROR_CONFIG_LOGGING](../architecture/ERROR_CONFIG_LOGGING.md) |
| Interfaces | Python interfaces and inter-robot message contracts | Ready: [SOFTWARE_INTERFACES](../implementation/SOFTWARE_INTERFACES.md), [ROS2_INTERFACE_CONTRACTS](../implementation/ROS2_INTERFACE_CONTRACTS.md) |
| Environment | Python 3.14 (tested floor 3.12); numpy, scipy, msgpack core; pinned and seeded for determinism | Ready: [ENVIRONMENT_PLAN](../implementation/ENVIRONMENT_PLAN.md) |
| Robotics | ROS 2 Lyrical with Gazebo Jetty (fallback Jazzy with Harmonic); Nav2; channel emulation without a master | Ready: [ROS2_GAZEBO_MIGRATION](../implementation/ROS2_GAZEBO_MIGRATION.md) |
| Tests | All 83 equations have a test oracle; all 61 audit defects have a regression test; 13 system scenarios | Ready: [TEST_PLAN](../implementation/TEST_PLAN.md) |
| Experiments | Pilots P-1 … P-6 with success criteria fixed in advance | Ready: [PILOT_PROTOCOLS](../experiments/PILOT_PROTOCOLS.md) |
| Phase plan | Tasks, files, agents, tests and done-criteria per phase P1–P11 | [PHASE_READINESS](../implementation/PHASE_READINESS.md) |

## 5. Timeline (weeks after approval, W0)

These are the planned durations from [MASTER_TIMELINE](../project_management/MASTER_TIMELINE.md), not commitments; they must be mapped onto the university calendar once deadlines are known.

| Milestone | Weeks |
|---|---|
| Simulation foundation and baseline B1 (P1) | W1–W5 |
| Robot core (P2) ∥ mapping and allocation (P3) | W5–W10 |
| Learning robots, B4 (P4) | W10–W14 |
| Communication: walking skeleton (P5) | W14–W20 |
| Language (P6), memory (P7), verification and P8 test (P8) | W20–W27 |
| Integration v1.0 (P9) | W27–W30 |
| Experiments (P10) | W30–W36 |
| ROS 2 / Gazebo replication (P11) | W32–W38 |
| Thesis | W34–W40 |

Pilot P-6 (the synthetic check of the verification bound) needs no simulator and can run in the first week after approval.

## 6. Risks and Mitigation

| Risk | Mitigation |
|---|---|
| Decoy budget too small for the P8 test | Pilot P-4 estimates the true rate; P-5 decision table; re-solve MAV-9 under the budget |
| Diversity actuator sign unstable | P-1. Fallback: fixed η, as specified in BD-4. |
| Learning shows no gain over baselines | Reported as a finding (CL-3); baselines and ablations are designed for that |
| Swarm-SLAM port fails | C-SLAM emulator fallback at gate P11.4 |
| Compute too slow for ≥ 30 seeds | Vectorised ray casting, parallel runs; cut lines in MASTER_TIMELINE |
| Supervisor PDFs are outdated | The Markdown files are authoritative. The PDFs date from 2026-11-18 and must be regenerated by the team, because the original conversion tool is not available here. |
