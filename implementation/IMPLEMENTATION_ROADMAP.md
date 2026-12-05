# Implementation Roadmap (Phases 0–11)

> **Status (2026-12-05):** MS0 was recorded on 2026-11-28 (DECISION_LOG 23). Phase 1 is in progress in `code/`; MS1 is not recorded ([P1_ACCEPTANCE](P1_ACCEPTANCE.md)). Complexity scale: **S** (≤1 person-week), **M** (2–3), **L** (4–6), **XL** (>6). Calendar mapping: [MASTER_TIMELINE](../project_management/MASTER_TIMELINE.md).

```mermaid
flowchart LR
  P0[P0 Scientific design + approval] --> P1[P1 Simulation foundation]
  P1 --> P2[P2 Independent robot intelligence]
  P1 --> P3[P3 Navigation + C-SLAM emulator]
  P2 --> P4[P4 Adaptive decision-making]
  P3 --> P4
  P4 --> P5[P5 Intelligent communication]
  P5 --> P6[P6 Emergent communication]
  P5 --> P7[P7 Memory + strategy evolution]
  P5 --> P8[P8 Verification + fault tolerance]
  P6 --> P9[P9 Full integration]
  P7 --> P9
  P8 --> P9
  P9 --> P10[P10 Scientific experiments]
  P9 --> P11[P11 ROS 2 + Gazebo]
  P10 --> P11
```

---

## Phase 0 — Scientific Design and Supervisor Approval
- **Objectives:** Complete research, mathematics, architecture and documentation. Obtain approval.
- **Dependencies:** none.
- **Tasks:** literature verification; math model; architecture; algorithm; experiment design; audit; supervisor report.
- **Deliverables:** this repository.
- **Acceptance criteria:** supervisor signs [DESIGN_REVIEW_CHECKLIST](../reports/DESIGN_REVIEW_CHECKLIST.md). Every Tier-1 open question is resolved or explicitly accepted.
- **Testing:** consistency audit ([CONSISTENCY_AUDIT](../reports/CONSISTENCY_AUDIT.md)).
- **Risks:** scope judged too large ⇒ use the minimal-viable realisations. Supervisor rejects a clarification ⇒ revise the affected files.
- **Complexity:** L (done).
- **Completion condition:** signed approval recorded in DECISION_LOG.

## Phase 1 — Python Simulation Foundation
- **Objectives:** Deterministic 2-D urban simulator, robot model, channel model, failure injection, logging, and the interfaces of [SOFTWARE_INTERFACES](SOFTWARE_INTERFACES.md).
- **Dependencies:** P0.
- **Tasks:** procedural map generator (train/val/test families); differential-drive kinematics with energy model; range sensor and camera-detection emulation (stage scores per MAV-2a); channel model (range, loss, delay, partitions); seeded random streams; M25 logging skeleton; config system.
- **Deliverables:** simulator package; scenario configs; determinism test suite.
- **Acceptance criteria:** identical seed ⇒ bit-identical logs on the reference container (same build and platform, ENVIRONMENT_PLAN §5); across platforms, metric values agree within the floating-point tolerance of TESTING_STRATEGY §5. Each POSG element (SYSTEM_FORMALIZATION §3) maps to a simulator component. Channel statistics match configured parameters within sampling error.
- **Testing:** unit tests; determinism tests; statistical tests of the channel and sensor emulators.
- **Risks:** performance too slow for ≥30 seeds × variants ⇒ vectorised ray-casting and coarse grids. Over-engineering ⇒ strict scope.
- **Complexity:** L.
- **Completion condition:** baseline B1 runs end-to-end on all map families.

## Phase 2 — Independent Robot Intelligence
- **Objectives:** Per-robot stack skeleton with identical initialisation and independence invariants (M05).
- **Dependencies:** P1.
- **Tasks:** ξ_i container; update-order orchestration (SF-3); invariant assertions (I1)–(I3); macro-step lifecycle.
- **Deliverables:** robot-agent framework with stub modules.
- **Acceptance criteria:** ξ_{i,0} hashes equal across robots except for the identity, pose and seed fields. Write-access audit passes.
- **Testing:** unit tests and invariant property tests.
- **Risks:** hidden shared state between robot instances in one process ⇒ process isolation or deep-copy tests.
- **Complexity:** M.
- **Completion condition:** control C0 shows D ≈ 0 (with stub strategy logic).

## Phase 3 — Navigation and Collaborative SLAM (emulator)
- **Objectives:** C-SLAM emulator behind `IMapProvider`; fused map (CS-2); anchoring (CS-3); frontier extraction; motion planner; CBBA (M22) with analytic bids.
- **Dependencies:** P1 (parallel with P2).
- **Tasks:** odometry drift model; inter-robot loop-closure events; submap fusion; frontier clustering; planner (grid A* or similar) with risk cost; CBBA with L_b = 1.
- **Deliverables:** mapping + navigation + allocation; baselines B2 and B3 runnable.
- **Acceptance criteria:** M-MAPC (a) above a stated level on nominal runs. CBBA reaches conflict-free allocations in connected tests. Anchored positions move consistently under simulated loop closures.
- **Testing:** unit tests; CBBA property tests (random bids, connected graphs ⇒ no duplicate winners).
- **Risks:** SLAM team interface mismatch ⇒ freeze `IMapProvider` early, jointly with the SLAM sub-team.
- **Complexity:** L.
- **Completion condition:** B1–B3 evaluated in engineering runs (not the protocol pilots P-1…P-6).

## Phase 4 — Adaptive Decision-Making
- **Objectives:** Reward (M06), bandit (M08), RL (M09), diversity (M07).
- **Dependencies:** P2, P3.
- **Tasks:** RW-1…RW-4 bookkeeping; factored discounted LinUCB; linear SMDP-SARSA; RL bids into CBBA; replay hook; ADR. **Pilots in this phase:** P-1 (last P4 task), P-2 stage A, P-3 stage 0 ([PILOT_PROTOCOLS](../experiments/PILOT_PROTOCOLS.md)). **Provisional reward weights until P8:** RW-6 with the RW-5 structural-bound scales for the target terms, and κ_fp from RW-7 with r̂_1 = 1 (the most deterrent value). Coverage, energy and time scales come from the P4 π_ref pilot. All weights are re-derived and frozen after P8 calibration, before P10.
- **Deliverables:** learning robots without social learning, i.e., baseline B4.
- **Acceptance criteria:** learning curves increase on training maps in pilots (*if they do not, that is a finding to analyse, not hide*). Bandit sanity regret test passes. Weights are bounded.
- **Testing:** synthetic bandit and MDP sanity tests; reward-term unit tests; diversity metric tests (known distributions ⇒ known JS).
- **Risks:** no learning signal (rewards too sparse) ⇒ revisit feature and reward scaling. Instability ⇒ smaller α_q, clipping.
- **Complexity:** L.
- **Completion condition:** AB1 and AB5 runnable.

## Phase 5 — Intelligent Communication
- **Objectives:** Message schema and transport (M19 without EC), trust (M11), AKS (M10), negotiation/consensus (M12, M13), HAMP (M14), MOAC.
- **Dependencies:** P4.
- **Tasks:** typed messages; ACK/retransmission; q̂; minimal M21 belief and SPRT statistic (MAV-1, MAV-7, leave-one-out Λ^{−j}) needed by TR-7; TR-1…TR-7; KS-1…KS-4; collective protocol with quorum; meetings; profile selection.
- **Deliverables:** social robots without EC, memory hierarchy or transfer evaluation (B6-like when accept-all).
- **Acceptance criteria:** quorum safety property test (no contradictory DECIDEs under random partitions). Trust of an injected faulty peer decreases. Communication budget respected.
- **Testing:** protocol property tests with randomised loss and partitions; trust unit tests.
- **Risks:** protocol deadlocks ⇒ deadlines and aborts. Message storms ⇒ T_cool and budgets.
- **Complexity:** XL.
- **Completion condition:** AB3 and AB4 runnable.

## Phase 6 — Emergent Communication
- **Objectives:** M17, M18: naming game, vocabulary lifecycle, semantic consistency, echo verification.
- **Dependencies:** P5.
- **Tasks:** meaning catalogue from the schema; EC-1…EC-3; VM-1/VM-2; SC-1/SC-2; CR-2/CR-3; frozen safety core enforcement.
- **Deliverables:** language-capable robots.
- **Acceptance criteria:** safety-type messages are never compressed (property test). Decoding of historical messages is correct after version changes. Δ^sem returns to its band after reconnection in tests.
- **Testing:** unit and property tests; scripted dialogue tests.
- **Risks:** no compression gain because bandwidth is not a bottleneck ⇒ evaluate in the constrained-bandwidth condition.
- **Complexity:** L.
- **Completion condition:** AB6 runnable.

## Phase 7 — Memory and Strategy Evolution
- **Objectives:** M15 (AHM), M16 (CRDT repository + ADKR + HSCV), M20 (AKT, HAE/ASI, ASE).
- **Dependencies:** P5.
- **Tasks:** episodic priorities; consolidation; library; Page–Hinkley; CRDT data model; anti-entropy; conflict classes; retraction; transfer granularity; HAE gates; trial adoption.
- **Deliverables:** full individual and social learning stack.
- **Acceptance criteria:** CRDT convergence property test (random partitions ⇒ equal replicas). No double counting (relay-loop test). Forgetting study runnable.
- **Testing:** property tests (convergence, idempotence, commutativity); conflict-injection tests with ground truth.
- **Risks:** growth of G-Sets ⇒ compaction. Complexity of ADKR ⇒ minimal resolvers first.
- **Complexity:** XL.
- **Completion condition:** AB2 and AB7 runnable.

## Phase 8 — Verification and Fault Tolerance
- **Objectives:** M21 (AMAV), M24 (failure recovery), HACR end-to-end.
- **Dependencies:** P5 (and P7 for the repository).
- **Tasks:** perception likelihood calibration runs; MAV-1…MAV-6; team-status protocol; FR-1…FR-3; likelihood tables from fault injection; reconnection pipeline. **Pilots in this phase:** P-6 (synthetic bound check, must pass first), then P-4, which fixes the pre-registered n_dec for the MAV-8 acceptance test, and P-5 if the decoy budget is short.
- **Deliverables:** verification and recovery subsystems; calibration datasets.
- **Acceptance criteria:** the pre-registered error-rate test of [MULTI_AGENT_VERIFICATION §13.1](../mathematical_model/MULTI_AGENT_VERIFICATION.md#131-p8-acceptance-criterion-for-the-error-rates-resolves-g-2-proposed-supervisor) passes for both M-FPR (against α_W) and M-FRR (against β_W) on calibration-held-out data. The test uses a one-sided Clopper–Pearson bound with design effect, plus an episode-cluster bootstrap. Recall and Unverified rates are reported alongside. Failure-vs-comm-loss classification accuracy reported.
- **Testing:** calibration reliability diagrams; fault-injection integration tests.
- **Risks:** miscalibrated likelihoods ⇒ recalibration with c_LLR.
- **Complexity:** L.
- **Completion condition:** AB8 and the fault-injection study runnable.

## Phase 9 — Full System Integration
- **Objectives:** All modules together. Profiling. Loop diagnostics.
- **Dependencies:** P6, P7, P8.
- **Tasks:** integration; end-to-end scenarios; profiling against the INTEGRATED_MODEL §6 budget; diagnostics L1–L6; bug fixing.
- **Deliverables:** integrated system v1.0; integration test report.
- **Acceptance criteria:** all integration scenarios pass. Compute per macro-step within budget. No invariant violations over a long soak run.
- **Testing:** system tests; soak tests; regression suite.
- **Risks:** emergent bad interactions (oscillation in loops) ⇒ diagnostics and parameter damping.
- **Complexity:** L.
- **Completion condition:** frozen configuration for experiments.

## Phase 10 — Scientific Experiments
- **Objectives:** Test H1–H7.
- **Dependencies:** P9.
- **Tasks:** pilots → power analysis → pre-registration → main runs → statistics → reports.
- **Deliverables:** pre-registration, results tables and figures, experiment report, released artefacts.
- **Acceptance criteria:** the statistical plan is followed; deviations are documented; the re-run check passes.
- **Testing:** analysis-script tests; independent re-run of 10 % of runs.
- **Risks:** compute time ⇒ cluster or parallel runs; prioritise the main design.
- **Complexity:** XL.
- **Completion condition:** results chapter drafted.

## Phase 11 — ROS 2 and Gazebo
- **Objectives:** Port to a realistic robotics stack and replicate key results. Details: [ROS2_GAZEBO_MIGRATION](ROS2_GAZEBO_MIGRATION.md).
- **Dependencies:** P9 (P10 for which results to replicate).
- **Tasks:** ROS 2 node mapping; C-SLAM framework integration; Nav2; Gazebo urban world; reduced replication experiments.
- **Deliverables:** ROS 2 packages; Gazebo worlds; replication report.
- **Acceptance criteria:** the full mission runs end-to-end in Gazebo with three robots. Selected metrics are reported side by side with simulation results.
- **Testing:** launch tests; scenario tests.
- **Risks:** real C-SLAM failures; compute load; sim-to-sim gap.
- **Complexity:** XL.
- **Completion condition:** replication report delivered.
