# Phase Readiness Plan (P1–P11)

**Status:** [PROPOSED]. Planning document. *Update 2026-12-05:* MS0 was recorded on 2026-11-28 (DECISION_LOG 23), so CLAUDE.md rule 3 no longer blocks Python code in `code/`. P1 is in progress and MS1 is not recorded ([P1_ACCEPTANCE](P1_ACCEPTANCE.md)). Nothing below is code; the tables describe the target source tree.

**Role of this file.** [IMPLEMENTATION_ROADMAP](IMPLEMENTATION_ROADMAP.md) remains the single source of each phase's objectives, dependencies, acceptance criteria and completion condition. This file refines each phase into small tasks, ownership, tests and a definition of done, so that the first session after approval can start without new design work. Where this file adds an acceptance item, it is marked *added* and traced to its source. Where source documents disagree, the disagreement is listed in §5 and not silently resolved.

**Inputs used:** [MODULE_IMPLEMENTATION_PLAN](MODULE_IMPLEMENTATION_PLAN.md), [SOFTWARE_INTERFACES](SOFTWARE_INTERFACES.md), [ENVIRONMENT_PLAN](ENVIRONMENT_PLAN.md), [TESTING_STRATEGY](TESTING_STRATEGY.md), [TEST_PLAN](TEST_PLAN.md), [ROS2_GAZEBO_MIGRATION](ROS2_GAZEBO_MIGRATION.md), [MODULE_SPECIFICATIONS](../architecture/MODULE_SPECIFICATIONS.md), [ERROR_CONFIG_LOGGING](../architecture/ERROR_CONFIG_LOGGING.md), [PILOT_PROTOCOLS](../experiments/PILOT_PROTOCOLS.md), [PROJECT_ROADMAP](../PROJECT_ROADMAP.md), [PROJECT_MILESTONES](../project_management/PROJECT_MILESTONES.md), [MASTER_TIMELINE](../project_management/MASTER_TIMELINE.md), [T1_DECISION_BRIEF](../reports/T1_DECISION_BRIEF.md).

**Conventions.**
- Agent roles are those of PROJECT_ROADMAP §4: Orchestrator (ORC), Simulation/Infra Dev (SIM), Core-Swarm Dev (CORE), SLAM/Navigation Dev (SLAM), Test & QA (QA), Design Auditor (AUD), Docs (DOC), Research/Citation (RES).
- Every phase follows the gating protocol of PROJECT_ROADMAP §3 (plan, parallel execution with disjoint file ownership, orchestrator integration, independent QA verification, orchestrator re-verification, approval).
- Test references: label rows of TEST_PLAN §2 (oracle per equation label), defect rows of TEST_PLAN §3 (A18, A19), scenarios SCN-01 … SCN-13 of TEST_PLAN §4, CI gates of TESTING_STRATEGY §7. Gates are cumulative: each phase re-runs every earlier gate.
- QA writes tests from SOFTWARE_INTERFACES and TEST_PLAN, never from the code (PROJECT_ROADMAP §5), and never tests code it wrote.
- Pilots are P-1 … P-6 of PILOT_PROTOCOLS. Supervisor inputs are those of T1_DECISION_BRIEF: (1) reward-term ordering, (2) cost ratios C_FP/C_FN and c_obs/C_FN, (3) P8 decoy budget, (4) moving-target scope of the verification bound.

## 1. Proposed Source Tree (described, not created) [PROPOSED]

One code repository, separate from this design repository. The test tree mirrors TESTING_STRATEGY §3.1. *Update 2026-12-05:* for P1 the code lives in `code/` inside this design repository (DECISION_LOG 24 (a)); it can be split out later.

| Area | Content | First phase | Owner role |
|---|---|---|---|
| Environment files | Runtime input list, research input list, two hash-locked lock files, container description, CI job definitions (ENVIRONMENT_PLAN §4, §6) | P1 | SIM |
| Configuration | One versioned TOML document per configuration version, grouped by NOTATION §14 rows; seed lists for calibration, pilot, validation and test partitions; configuration validator (ERROR_CONFIG_LOGGING §3.4) | P1 | SIM |
| Simulator package | Map generator (train, validation, test, pilot families), kinematics and energy model, range sensor, emulated perception (M01 stage scores), channel model, fault injector, event queue, ground-truth tap (ISimulator) | P1 | SIM |
| Random streams | Versioned stream-index table and stream factory (ENVIRONMENT_PLAN §5.1) | P1 | SIM |
| Monitoring package (M25) | Log record schema, writers, ground-truth stream, metric extractors, MAV-8 rows | P1 onward | SIM |
| Robot core package (M05) | ξ_i container, SF-3 orchestration, invariant checks, macro-step lifecycle | P2 | CORE |
| Mapping and navigation package (M02–M04, M23) | C-SLAM emulator behind IMapProvider, fusion CS-2, anchoring CS-3, frontiers, grid A* with risk cost | P3 | SLAM |
| Allocation package (M22) | CBBA with analytic then learned bids (IAllocator) | P3 | see §5 item 3 |
| Learning package (M06–M09) | Reward bookkeeping, diversity regulator, bandit, RL (ILearner) | P4 | CORE |
| Social package (M10–M14, M19) | Sharing, trust (ITrust), negotiation and consensus (INegotiation, IConsensus), meetings, communication reliability (IComm) | P5 | CORE |
| Language package (M17, M18) | Lexicon (ILexicon), vocabulary versions, semantic consistency | P6 | CORE (EC lane) |
| Knowledge package (M15, M16, M20) | Memory, CRDT repository (IKnowledgeStore), reconciliation, transfer and strategy evolution | P7 | CORE (memory lane) |
| Verification and recovery package (M21, M24) | Belief, SPRT, verification tasks (IVerification), failure detector, recovery | P8 | CORE |
| Baselines | B1–B4 and B6 controllers (B5 conditional, see BASELINE_COMPARISONS) | P1–P5 | SIM / CORE |
| Experiment runner and analysis | Process-parallel seed runner, statistical scripts (ENVIRONMENT_PLAN §2.2) | P1 (runner), P10 (analysis) | SIM |
| Test tree | unit, property, sanity, integration, scenario, regression, statistical, fixtures (TESTING_STRATEGY §3.1) | P1 | QA |
| ROS 2 workspace | Packages of ROS2_GAZEBO_MIGRATION "Workspace Architecture" | P11 | SLAM + CORE |

Robot-side packages must import on Python 3.12 with NumPy 1.26 and SciPy 1.11 (ENVIRONMENT_PLAN §2.6), checked by the `ros-floor` CI job from P1.

## 2. Phase Readiness Sheets

### P1 — Python Simulation Foundation

**Objective and acceptance source:** IMPLEMENTATION_ROADMAP Phase 1. Milestone MS1.

**Tasks**

| # | Task | Role | Parallel group |
|---|---|---|---|
| 1.1 | Environment per ENVIRONMENT_PLAN §4: re-verify versions, interpreter, venv, two locks, reference container; record the environment spec | SIM | A |
| 1.2 | CI jobs `doc`, `main`, `dev`, `ros-floor` (ENVIRONMENT_PLAN §6) | SIM | A |
| 1.3 | Random-stream table and factory; thread-pool check at start-up (ENVIRONMENT_PLAN §5.1, §5.3) | SIM | B |
| 1.4 | Configuration schema, source classes R/P/T/D, validator checks 1–4 (ERROR_CONFIG_LOGGING §3) | SIM | B |
| 1.5 | Procedural map generator with disjoint seed ranges for train, validation, test, pilot (EXPERIMENTAL_DESIGN §3) | SIM | C |
| 1.6 | Differential-drive kinematics with energy model; range sensor | SIM | C |
| 1.7 | Perception emulator: stage scores from ground truth per MAV-2a (M01 minimal) | SIM | C |
| 1.8 | Channel model: range, loss, delay, partitions, deterministic delivery order (ERROR_CONFIG_LOGGING §4.4 item 5) | SIM | D |
| 1.9 | Fault injector and fault-schedule format | SIM | D |
| 1.10 | ISimulator facade and ground-truth tap restricted to M25 | SIM | integration |
| 1.11 | M25 skeleton: record format, run header, ground-truth stream (ERROR_CONFIG_LOGGING §4.1, §4.4) | SIM | B |
| 1.12 | M04 minimal: ground truth plus noise | SLAM | C |
| 1.13 | Baseline B1 controller (independent greedy frontier) on a trivial map adapter | SIM | after 1.5–1.10 |
| 1.14 | Tests (see below), fixtures for scripted maps and fault schedules | QA | parallel with all |
| 1.15 | Measure v_sim on the B1 completion run (input to the pilot budget C_pilot, PILOT_PROTOCOLS §0) | SIM | last |

Groups A–D have disjoint file ownership and run in parallel after the repository skeleton exists.

**Modules and labels:** M01 (emulated), M04 (minimal), M25 (skeleton); MAV-2a (emulator side).

**Dependencies:** MS0 recorded; supervisor confirmation of T1-2 (minimal-viable strategy) so that scope is fixed. No pilot input needed.

**Acceptance (IMPLEMENTATION_ROADMAP, unchanged):** identical seed ⇒ bit-identical logs; each POSG element maps to a simulator component; channel statistics match configuration within sampling error; B1 runs end-to-end on all map families.
*Added:* bit-identity is required on the reference platform only, self-reproduction plus metric tolerance on the development machine (ENVIRONMENT_PLAN §5.3, §5.4); a different master seed gives a different log hash; the configuration validator rejects a run with a missing or hand-edited D entry; `ros-floor` job green.

**Tests:** TESTING_STRATEGY §7 gate P1. Unit: MAV-2a emulator rows (TEST_PLAN §2.8, gate P1). Distribution checks: exact binomial for loss rates, Kolmogorov–Smirnov for delays and sensor noise (TESTING_STRATEGY §5.2). Determinism test of ENVIRONMENT_PLAN §5.4. Logging-schema test. Regression: A19 #17 (distinct logged field names) as a schema test. Integration: B1 smoke run per map family.

**Pilots:** none. P-6 may start in parallel (needs no simulator, §3).

**Deliverables:** simulator package, configuration and validator, scenario configs, determinism suite, environment spec, CI, B1.

**Definition of done:** all acceptance items green in CI `main` and `dev`; QA report linked in PROJECT_STATUS; MS1 recorded; v_sim recorded.

**Risks:** simulation too slow for ≥30 seeds per variant (vectorised ray casting; numba only on profiling evidence, ENVIRONMENT_PLAN §2.1); hidden nondeterminism from set iteration or BLAS threads (§5.2, §5.3 rules); scope creep in the simulator.

### P2 — Independent Robot Intelligence

**Objective and acceptance source:** IMPLEMENTATION_ROADMAP Phase 2. Milestone MS2.

**Tasks**

| # | Task | Role | Parallel group |
|---|---|---|---|
| 2.1 | ξ_i container with per-robot generator injection (no global randomness) | CORE | A |
| 2.2 | SF-3 orchestration with stub operators in the order map → verify → trust → recon → mem → learn → lex | CORE | A |
| 2.3 | Invariant checks (I1)–(I3) and invariants 1–3 of TESTING_STRATEGY §2, fail-fast (ERROR_CONFIG_LOGGING §2.3) | CORE | A |
| 2.4 | Macro-step lifecycle with stub strategy logic | CORE | A |
| 2.5 | II-1 initialisation: shared configuration, per-robot id, seed ζ_i and pose only | CORE | A |
| 2.6 | Tests: II-1 hash test, SF-1, SF-2, SF-3 rows, write-access audit, process-isolation test (TESTING_STRATEGY §3.3) | QA | B |
| 2.7 | Control C0 run (EXPERIMENTAL_DESIGN §4) | CORE + QA | last |

Runs in parallel with P3 (lane CORE ∥ SLAM). IMapProvider must be frozen before the split (PROJECT_ROADMAP §5).

**Modules and labels:** M05; SF-1, SF-2, SF-3, II-1.

**Dependencies:** P1; IMapProvider frozen (SOFTWARE_INTERFACES §1, semantic version recorded).

**Acceptance (IMPLEMENTATION_ROADMAP):** ξ_{i,0} hashes equal except identity, pose and seed; write-access audit passes; C0 shows D ≈ 0 with stub logic. *Added:* same-seed logs identical with robots in one process and in separate processes (TESTING_STRATEGY §3.3).

**Tests:** gate P2 of TESTING_STRATEGY §7; TEST_PLAN rows SF-1, SF-2, SF-3, II-1. Property tests for invariants 1–3.

**Pilots:** none.

**Deliverables:** robot-agent framework with stub modules; invariant suite.

**Definition of done:** gates P1 and P2 green; C0 result logged; MS2 recorded.

**Risks:** hidden shared state between robot instances in one process (process-isolation test); SF-3 order drifting when real modules replace stubs (read-set audit stays in the regression suite).

### P3 — Navigation and Collaborative SLAM (emulator)

**Objective and acceptance source:** IMPLEMENTATION_ROADMAP Phase 3. Milestone MS3.

**Tasks**

| # | Task | Role | Parallel group |
|---|---|---|---|
| 3.1 | Freeze IMapProvider jointly with the SLAM sub-team (first task, before 2.x and 3.x split) | ORC + SLAM | gate |
| 3.2 | Odometry drift model and pose graph; inter-robot loop-closure events (M02 emulator, CS-1 conformance) | SLAM | A |
| 3.3 | Submap fusion CS-2 with per-submap clamp and ω_{fi}^{map} input (stub ω = 1 until P5) | SLAM | A |
| 3.4 | Anchoring CS-3 and `derive_position` | SLAM | A |
| 3.5 | Frontier extraction and clustering with content-derived ids | SLAM | B |
| 3.6 | Grid A* with risk cost and `accessibility` (M23) | SLAM | B |
| 3.7 | CBBA with L_b = 1 and analytic bids (M22), common bid shift RL-4 | see §5 item 3 | C |
| 3.8 | Baselines B2 and B3 | SIM | after 3.5–3.7 |
| 3.9 | Tests: CS-1, CS-2, CS-3, RL-4 rows; CBBA conflict-freedom property; SCN-11 loop-closure jump (mapping part) | QA | D |
| 3.10 | B1–B3 pilot-scale evaluation runs and M-MAPC (a) level | SIM + QA | last |

**Modules and labels:** M02 (emulator), M03, M04, M22, M23; CS-1, CS-2, CS-3, RL-4.

**Dependencies:** P1. Interface IMapProvider (frozen), IAllocator.

**Acceptance (IMPLEMENTATION_ROADMAP):** M-MAPC (a) above a stated level on nominal runs; CBBA conflict-free in connected tests; anchored positions move consistently under loop closures; B1–B3 evaluated. *Added:* the "stated level" of M-MAPC (a) is fixed before the P3 gate from the B1 runs of P1 and written into the scenario fixture of SCN-01, so the later SCN-01 check has a value to compare against (TEST_PLAN §4 references "its P3 level").

**Tests:** gate P3 of TESTING_STRATEGY §7; regression A18 #3, A18 #19, A18 #42 (bid freezing, needs bids only), A19 #13.

**Pilots:** none of P-1 … P-6. The B1–B3 runs are engineering pilots, not protocol pilots (see §5 item 9).

**Deliverables:** mapping, navigation and allocation; B2, B3 runnable.

**Definition of done:** gates P1–P3 green; M-MAPC (a) level recorded; MS3 recorded.

**Risks:** IMapProvider mismatch with the later C-SLAM framework (freeze early, version every change, SOFTWARE_INTERFACES §10); CBBA non-convergence on disconnected graphs (per-component CBBA; property test only claims connected graphs).

### P4 — Adaptive Decision-Making

**Objective and acceptance source:** IMPLEMENTATION_ROADMAP Phase 4. Milestone MS4.

**Tasks**

| # | Task | Role | Parallel group |
|---|---|---|---|
| 4.1 | Reward bookkeeping RW-1 … RW-4 with association-cluster counting stub (M06) | CORE | A |
| 4.2 | Calibration procedure for RW-5 … RW-7 as a configuration-producing step (frozen values, source class P/D) | CORE | A |
| 4.3 | Factored discounted LinUCB CB-1 … CB-4 with Cholesky solves (M08) | CORE | B |
| 4.4 | Linear SMDP-SARSA RL-1 … RL-3, clipping; RL bids into CBBA (RL-4) (M09) | CORE | C |
| 4.5 | Replay hook RL-5 and delayed corrections HL-1, HL-2 (ILearner) | CORE | C |
| 4.6 | Diversity regulator BD-1 … BD-5 (M07; BD-5 needs transfer, stub until P7) | CORE | D |
| 4.7 | Episode return SF-4 in M25 | SIM | E |
| 4.8 | Dimensional unit tags (TESTING_STRATEGY §5.4) | QA + CORE | E |
| 4.9 | Synthetic bandit and MDP fixtures; oracle tests | QA | F |
| 4.10 | Baseline B4 assembly | CORE | last |
| 4.11 | Run P-1 (stage at P4), P-2 Stage 0 and Stage A, P-3 Stage 0 with V2/V5 for coverage, energy and time terms | SIM + QA | last |

Groups A–F are disjoint folders; 4.4 and 4.5 share the RL folder and go to one agent.

**Modules and labels:** M06, M07, M08, M09; RW-1 … RW-7, CB-1 … CB-4, RL-1 … RL-5, HL-1, HL-2, BD-1 … BD-5, SF-4.

**Entry condition carried from P3 (DECISION_LOG 113 (c)):** ROLE2 calibrates d_f, then evaluates CL-17 count (3) and H-CL17 (iii) against the approved tolerance of 0.05 (one-sided 95 % Clopper–Pearson upper bound on the share of converged rounds with count (3) ≥ 1). Neither was part of the P3 acceptance.

**Dependencies:** P2, P3. **Supervisor input (1)**, the reward-term ordering (T1-3), is needed for RW-6; until then the proposed ordering conf ≻ rej ≻ cov ≻ E ≻ t is configured as source class R and flagged as unconfirmed. RW-7 needs α_W, hence inputs (2) and (3) (T1-4); in P4 κ_fp is computed for each candidate pair of the MAV-9 grid, not fixed.

**Acceptance (IMPLEMENTATION_ROADMAP):** learning curves increase on training maps in pilots, or the absence is reported as a finding; bandit sanity regret test; weights bounded; AB1 and AB5 runnable.

**Tests:** gate P4 of TESTING_STRATEGY §7; TEST_PLAN rows RW-1 … RW-7, CB-1 … CB-4, RL-1 … RL-3, RL-5, HL-1, HL-2, BD-1 … BD-5, SF-4; regression A18 #1, #2, #4–#6 (unit tags), #24, #25, #27, #30–#32, #34, #38, A19 #7, #9, #11.

**Pilots:** P-1 (BD-4 sign), P-2 Stage 0 and A (H_MC, replay), P-3 Stage 0 partial.

**Deliverables:** learning robots without social learning (B4); pilot reports P-1, P-2 (A), P-3 (partial).

**Definition of done:** gates P1–P4 green; pilot decisions recorded with the fallback rows of PILOT_PROTOCOLS triggered where applicable; MS4 recorded.

**Risks:** sparse rewards give no learning signal (feature and reward scaling); instability (smaller α_q, clipping); BD-4 sign not identifiable (P-1 fallback); the [HYPOTHESIS] status of BD-4 and RL-5 must not be turned into a gating claim (TEST_PLAN §5 item 2, CL-3).

### P5 — Intelligent Communication (walking skeleton)

**Objective and acceptance source:** IMPLEMENTATION_ROADMAP Phase 5. Milestone MS5 (walking skeleton).

**Tasks**

| # | Task | Role | Parallel group |
|---|---|---|---|
| 5.1 | Typed message schema (frozen dataclasses, msgpack sizes) and transport; ACK and retransmission CR-1; c^int CR-2; echo policy CR-3 (M19, IComm) | CORE | A |
| 5.2 | MOAC profile selection MO-1 with a fixed profile first (M19) | CORE | A |
| 5.3 | Trust TR-1 … TR-7 with frozen reception table (M11, ITrust) | CORE | B |
| 5.4 | Knowledge sharing KS-1 … KS-6 with fixed κ_type first; usefulness reports (M10) | CORE | C |
| 5.5 | Negotiation and consensus NC-1, NC-2: ballots, locks, T_lock, DECIDE (M12, M13, INegotiation, IConsensus) | CORE | D |
| 5.6 | Meetings MP-1 … MP-3 with ℱ^safe and fixed threshold first (M14) | CORE | D |
| 5.7 | Wire ω_{fi}^{map} from M11 into CS-2 (replace the P3 stub) | SLAM | E |
| 5.8 | Baseline B6 (accept-all, share-everything) | CORE | last |
| 5.9 | Tests: TR, KS, NC, MP, CR, MO rows; NC-2 model-checked schedules; faulty-peer test; budget compliance; SCN-02, SCN-05, SCN-10, SCN-12 | QA | F |

Groups B, C and D touch different module folders; the shared message schema is changed only through the orchestrator (PROJECT_ROADMAP §5).

**Modules and labels:** M10, M11, M12, M13, M14, M19; TR-1 … TR-7, KS-1 … KS-6, NC-1, NC-2, MP-1 … MP-3, CR-1 … CR-3, MO-1.

**Dependencies:** P4. TR-7 needs Λ from M21; until P8 a minimal Λ = Σ ω·LLR over unique ids (MAV-1, MAV-7 form) is provided as part of the M21 minimal-viable version (MODULE_IMPLEMENTATION_PLAN lists MAV-1/3/6 as M21 minimal; see §5 item 7). δ_clk is measured on the simulator clock model (source class P).

**Acceptance (IMPLEMENTATION_ROADMAP):** quorum safety property (no contradictory DECIDEs under random partitions); trust of an injected faulty peer decreases; communication budget respected; AB3 and AB4 runnable. *Added:* safety types bypass the budget and are never delayed (SOFTWARE_INTERFACES §5, SCN-10); a separate non-gating run with clock offset beyond δ_clk documents the assumption (TEST_PLAN NC-2 row, SCN-12).

**Tests:** gate P5 of TESTING_STRATEGY §7; regression A18 #7–#9, #17, #18, #23, #35, #36, #39–#41, A19 #1 (κ_fp form), #6, #10, #12, #14.

**Pilots:** none of P-1 … P-6. MASTER_TIMELINE cut line applies if P5 ends after W22.

**Deliverables:** social robots without EC, memory hierarchy or transfer; B6; walking skeleton end-to-end (MODULE_IMPLEMENTATION_PLAN order principle).

**Definition of done:** gates P1–P5 green; SCN-02 and SCN-05 pass; MS5 recorded.

**Risks:** protocol deadlocks (deadlines and aborts); message storms (T_cool, budgets); lock persistence across reboot not modelled (reboot test stays silent for T_lock, SOFTWARE_INTERFACES §7a).

### P6 — Emergent Communication

**Objective and acceptance source:** IMPLEMENTATION_ROADMAP Phase 6. Milestone MS6.

**Tasks**

| # | Task | Role | Parallel group |
|---|---|---|---|
| 6.1 | Meaning catalogue derived from the message schema; frozen safety core 𝒱^core_safe (CL-1) | CORE (EC lane) | A |
| 6.2 | Naming game EC-1 … EC-3 with partitioned code space (M17, ILexicon) | CORE (EC lane) | A |
| 6.3 | Vocabulary versions and promotion VM-1, VM-2; historical decoding (M18) | CORE (EC lane) | B |
| 6.4 | Semantic consistency SC-1, SC-2 and lexicon digests | CORE (EC lane) | B |
| 6.5 | Integrate decode failures with CR-2/CR-3 repair (M19 hook, orchestrator-owned schema change) | ORC | after 6.2 |
| 6.6 | Tests: EC, VM, SC rows; safety-type non-compression property; scripted dialogue fixtures; SCN-04 (lexicon part), SCN-11 (place-word part) | QA | C |

Runs in parallel with P7 (lane EC ∥ memory, PROJECT_ROADMAP §5).

**Modules and labels:** M17, M18; EC-1 … EC-3, VM-1, VM-2, SC-1, SC-2.

**Dependencies:** P5. Supervisor confirmation of T1-6 (compression code over a fixed meaning space).

**Acceptance (IMPLEMENTATION_ROADMAP):** safety-type messages never compressed; historical messages decoded correctly after version changes; Δ^sem returns to its band after reconnection; AB6 runnable.

**Tests:** gate P6 of TESTING_STRATEGY §7; regression A18 #28, #29, #44.

**Pilots:** none. The constrained-bandwidth condition is used for AB6 (IMPLEMENTATION_ROADMAP P6 risk).

**Deliverables:** language-capable robots.

**Definition of done:** gates P1–P6 green; MS6 recorded.

**Risks:** no compression gain when bandwidth is not a bottleneck; vocabulary churn after loop-closure jumps (SCN-11).

### P7 — Memory and Strategy Evolution

**Objective and acceptance source:** IMPLEMENTATION_ROADMAP Phase 7. Milestone MS7.

**Tasks**

| # | Task | Role | Parallel group |
|---|---|---|---|
| 7.1 | CRDT data model: G-Sets, single-writer registers, contiguous vector clocks, gap buffer, DECIDE fold (M16, IKnowledgeStore) | CORE (memory lane) | A |
| 7.2 | Anti-entropy with delta streaming and priority order; offline outbox | CORE (memory lane) | A |
| 7.3 | Reconciliation KR-1, conflict classes (evidence and spatial resolvers first), RETRACT rules | CORE (memory lane) | B |
| 7.4 | Episodic memory MM-1, consolidation S1/S2, end-of-episode compaction (M15) | CORE (memory lane) | C |
| 7.5 | Transfer KT-1, KT-2; HAE gates; offline gain SI-1; trial test SI-2 (M20) | CORE (transfer lane) | D |
| 7.6 | Strategy evolution SE-1 … SE-3 (library, Page–Hinkley, EWC-style penalty) | CORE (transfer lane) | D |
| 7.7 | Replace the BD-5 stub of P4 | CORE (transfer lane) | after 7.5 |
| 7.8 | Tests: (HPSM) row, MM, KR, KT, SI, SE rows; relay-loop test; compaction tests; SCN-03, SCN-06, SCN-04 (delta part) | QA | E |
| 7.9 | Run P-2 Stage B (peer records) | SIM + QA | last |

**Modules and labels:** M15, M16, M20; MM-1, KR-1, KT-1, KT-2, SI-1, SI-2, SE-1 … SE-3, BD-5 (full).

**Dependencies:** P5.

**Acceptance (IMPLEMENTATION_ROADMAP):** CRDT convergence property; no double counting in relay loops; forgetting study runnable; AB2 and AB7 runnable. *Added:* compaction summaries contain no ω (A18 #21) and compaction happens only at episode end (A19 #15).

**Tests:** gate P7 of TESTING_STRATEGY §7; regression A18 #20–#22, #37, #43, A19 #15.

**Pilots:** P-2 Stage B.

**Deliverables:** full individual and social learning stack; P-2 report complete.

**Definition of done:** gates P1–P7 green; MS7 recorded.

**Risks:** G-Set growth (compaction); ADKR complexity (minimal resolvers first); P8 waits on the repository (§5 item 1).

### P8 — Verification and Fault Tolerance

**Objective and acceptance source:** IMPLEMENTATION_ROADMAP Phase 8. Milestone MS8.

**Tasks**

| # | Task | Role | Parallel group |
|---|---|---|---|
| 8.1 | Perception calibration runs on the calibration seed partition; fit c_LLR (MAV-2a), stage probabilities, ρ_c | SIM + CORE | A |
| 8.2 | Belief and statistic MAV-1, MAV-2b, MAV-7; thresholds MAV-3 from configuration; state machine MAV-4; EIG MAV-5; verification value MAV-6 (M21, IVerification) | CORE | B |
| 8.3 | Team-status protocol through DECIDE; association clusters and first resolution | CORE | B |
| 8.4 | Failure detector FR-1 (log domain), classification FR-2 with Laplace tables from fault-injection calibration, assist FR-3, reconnection FR-4 (M24) | CORE | C |
| 8.5 | MAV-8 acceptance procedure and MAV-9 risk computation as offline statistical code (M25) | SIM | D |
| 8.6 | Tests: MAV and FR rows; Ville Monte-Carlo test with negative control; MAV-8 equivalence test; SCN-07, SCN-08, SCN-09 | QA | E |
| 8.7 | Run P-3 remaining terms (conf, rej, N_fp; V3, V4), then P-4, then P-5 | SIM + QA | after 8.1–8.6 |
| 8.8 | MAV-8 acceptance test on held-out seeds with the pre-registered n_dec | QA | last |

**Modules and labels:** M01 (calibration), M21, M24, M25 (MAV-8 rows); MAV-1 … MAV-9, FR-1 … FR-4.

**Dependencies:** P5 and the P7 repository (§5 item 1). P-6 passed (required before P-4). **Supervisor inputs (2) and (3)** fix α_err, β_err via MAV-9 and the decoy budget for P-5; input (4) fixes whether the moving-target bound is required. Without (2) and (3), P-4 can run per candidate pair of the MAV-9 grid but 8.8 cannot be pre-registered.

**Acceptance (IMPLEMENTATION_ROADMAP):** MAV-8 rule passes for M-FPR (against α_W) and M-FRR (against β_W) on calibration-held-out data, with Clopper–Pearson with design effect and episode-cluster bootstrap; recall and Unverified rates reported; failure-versus-comm-loss classification accuracy reported; AB8 and the fault-injection study runnable.

**Tests:** gate P8 of TESTING_STRATEGY §7; regression A18 #10, #11, #12, #13–#16, #26, #33, A19 #2–#5, #8, #16.

**Pilots:** P-3 (rest), P-4, P-5; P-6 must already have passed.

**Deliverables:** verification and recovery subsystems; calibration datasets and report; pilot reports P-3, P-4, P-5; MAV-8 result.

**Definition of done:** gates P1–P8 green; if P-5 lands in a row other than "feasible", the pre-written supervisor message is sent and the decision recorded before 8.8; MS8 recorded.

**Risks:** miscalibrated likelihoods (recalibrate c_LLR); decoy budget insufficient (P-5 decision rows); data leakage between calibration, pilot and held-out partitions (seed lists fixed in configuration, TESTING_STRATEGY §3.2).

### P9 — Full System Integration

**Objective and acceptance source:** IMPLEMENTATION_ROADMAP Phase 9. Milestone MS9.

**Tasks**

| # | Task | Role | Parallel group |
|---|---|---|---|
| 9.1 | Merge the P6, P7 and P8 branches; resolve interface conflicts against SOFTWARE_INTERFACES | ORC | first |
| 9.2 | Full scenario catalogue SCN-01 … SCN-13 | QA | A |
| 9.3 | Profiling against the INTEGRATED_MODEL §6 compute budget per macro-step | SIM | B |
| 9.4 | Loop diagnostics L1–L6 (INTEGRATED_MODEL §4) from the per-macro-step log | SIM | B |
| 9.5 | Soak run SCN-13 with zero invariant violations | QA | A |
| 9.6 | Repeat the P-1 stage with sharing and BD-5 enabled (PILOT_PROTOCOLS P-1) | SIM + QA | C |
| 9.7 | Bug fixing; every fix gets a regression test | CORE, SLAM | as found |
| 9.8 | Freeze configuration v1.0 (all P and T entries filled by their named procedure; validator green) | ORC | last |

**Modules and labels:** all M01–M25; all 83 labels through the cumulative gates.

**Dependencies:** P6, P7, P8; all pilot decisions so far recorded.

**Acceptance (IMPLEMENTATION_ROADMAP):** all integration scenarios pass; compute per macro-step within budget; no invariant violations over a long soak run; configuration frozen. *Added:* label coverage 83/83 and defect coverage per TESTING_STRATEGY §6 reported from test markers; fail-fast abort rate per condition reported (ERROR_CONFIG_LOGGING §5).

**Tests:** gate P9 of TESTING_STRATEGY §7 (full scenario catalogue, soak, full regression suite).

**Pilots:** P-1 re-check.

**Deliverables:** integrated system v1.0; integration test report; frozen configuration with hash.

**Definition of done:** gates P1–P9 green; configuration hash recorded in DECISION_LOG; MS9 recorded.

**Risks:** oscillation in feedback loops (diagnostics and damping); compute over budget (profile, then reduce ray-casting cost); MASTER_TIMELINE cut line if P9 ends after W32.

### P10 — Scientific Experiments

**Objective and acceptance source:** IMPLEMENTATION_ROADMAP Phase 10. Milestone MS10.

**Tasks**

| # | Task | Role | Parallel group |
|---|---|---|---|
| 10.1 | Analysis scripts per STATISTICAL_ANALYSIS; tests on synthetic data with known effects; ART-ANOVA alignment checked against a published worked example (ENVIRONMENT_PLAN §2.2, [OPEN] item) | SIM + QA | A |
| 10.2 | Power analysis from pilot variances; C_pilot extrapolation with v_sim | SIM | A |
| 10.3 | Pre-registration document (REPRODUCIBILITY §4) | ORC + DOC | after 10.2 |
| 10.4 | Main runs: baselines B1–B4, B6 (B5 conditional), ablations AB1–AB8, factorials AB2 × AB3 and AB2 × AB5 | SIM | B |
| 10.5 | Statistics and figures | SIM | after 10.4 |
| 10.6 | Independent 10 % re-run by a member not involved in implementation (REPRODUCIBILITY §5) | QA | after 10.4 |
| 10.7 | Citation checks for the results chapter | RES | parallel |

**Modules and labels:** none new; M25 metric extractors.

**Dependencies:** P9 frozen configuration; no lock-file upgrade during main runs (ENVIRONMENT_PLAN §4 step 4).

**Acceptance (IMPLEMENTATION_ROADMAP):** statistical plan followed; deviations documented; re-run check passes.

**Tests:** gate P10 of TESTING_STRATEGY §7.

**Pilots:** none new; uses P-1 … P-5 outputs.

**Deliverables:** pre-registration, results tables and figures, experiment report, released artefacts (REPRODUCIBILITY §3).

**Definition of done:** gates green; re-run bit-identical on the reference platform; MS10 recorded.

**Risks:** compute time (process-parallel seeds, prioritise H1, H3, H6, the minimal publishable core of MASTER_TIMELINE).

### P11 — ROS 2 and Gazebo

**Objective and acceptance source:** IMPLEMENTATION_ROADMAP Phase 11; details in ROS2_GAZEBO_MIGRATION ("Integration Plan (P11 steps)", P11.0 … P11.9). Milestone MS11. This sheet does not restate the migration plan; it maps its steps onto roles and gates.

**Tasks**

| # | Task (migration step) | Role | Parallel group |
|---|---|---|---|
| 11.1 | Toolchain freeze (P11.0): re-verify the chosen ROS 2 distribution and Gazebo release named in ROS2_GAZEBO_MIGRATION "Toolchain", and its fallback | SIM | first |
| 11.2 | Interfaces package and byte-parity test (P11.1), per ROS2_INTERFACE_CONTRACTS | CORE | A |
| 11.3 | Single robot: world export, robot model, state node, Nav2 with risk layer, map adapter on emulator backend (P11.2) | SLAM | B |
| 11.4 | Three robots and radio emulators, fault scheduler, ground-truth recorder (P11.3) | SIM | B (after 11.3) |
| 11.5 | C-SLAM integration or emulator fallback decision (P11.4) | SLAM | C |
| 11.6 | Perception shortcut or detector with MAV-2a/b recalibration (P11.5) | SIM | C |
| 11.7 | Intelligence node wrapping the frozen v1.0 stack; lockstep replay test (P11.6) | CORE | C |
| 11.8 | End-to-end mission (P11.7), fault scenarios (P11.8), replication (P11.9) | QA + SIM | last |

**Modules and labels:** M01 (real or shortcut), M02 (framework), M23 (Nav2); MAV-2a, MAV-2b recalibrated; all other labels reused unchanged.

**Dependencies:** P9 (frozen v1.0, never changed by the port, PROJECT_ROADMAP §5); P10 for the choice of replicated results; `ros-floor` or `ros-lyrical` CI job green for the selected distribution (ENVIRONMENT_PLAN §6).

**Acceptance (IMPLEMENTATION_ROADMAP):** full mission end-to-end in Gazebo with three robots; selected metrics side by side with simulation results. Step gates as in ROS2_GAZEBO_MIGRATION.

**Tests:** gate P11 of TESTING_STRATEGY §7 (launch tests, Gazebo scenario subset, message-interface conformance); NC-2 check in fault scenarios.

**Pilots:** none.

**Deliverables:** ROS 2 packages, Gazebo worlds, replication report.

**Definition of done:** P11.9 gate passed; MS11 recorded.

**Risks:** C-SLAM framework version gap and failures (emulator fallback); compute load; sim-to-sim gap; non-determinism across processes (more seeds, power stated).

## 3. Day-One Checklist (first session after the user confirms supervisor approval) [PROPOSED]

Nothing on this list may happen before the user's confirmation. Rule 3 is lifted only by that confirmation, never by an agent message.

| # | Step | Owner | Evidence |
|---|---|---|---|
| D-1 | Record MS0 in DECISION_LOG with the date and the user's confirmation of the supervisor's global approval. *Amended 2026-12-05 (owner decision D1, option B, [DECISION_LOG](../DECISION_LOG.md) entry 27):* the signed DESIGN_REVIEW_CHECKLIST and the individual Tier-1 outcomes are not required for MS0. T1-1 … T1-7 stay open; the owner records each answer in DECISION_LOG when it is given, together with any rejected clarification as a revision item. Open blockers: T1-3 (reward ordering) blocks Phase 4, and T1-4 (cost ratios and decoy budget) blocks Phase 8 (§6). | ORC | DECISION_LOG entry; PROJECT_STATUS phase changed to P1 |
| D-2 | Freeze the configuration inputs received from the supervisor: ordering (input 1), cost ratios (input 2), decoy budget (input 3), moving-target scope (input 4), P-4/P-3 conventions of Q-P4. Each enters as source class R with its DECISION_LOG id. Missing inputs are listed as open, with the phases they block (§6) | ORC | Configuration input register in DECISION_LOG |
| D-3 | Update the design repository: CLAUDE.md rule 3 status note, PROJECT_STATUS, RESEARCH_PROGRESS_LOG | DOC | Logs updated; `tools/doccheck.py` exits 0 |
| D-4 | Re-verify every version of ENVIRONMENT_PLAN §2 and §3 against its sources S1–S12; record differences | SIM | Environment spec v0 |
| D-5 | Install the interpreter and create the venv; compile both locks with hashes; build the reference container by digest (ENVIRONMENT_PLAN §4) | SIM | Lock hashes, image digest |
| D-6 | Create the code repository skeleton of §1 (empty packages, test tree folders, configuration folder, stream-index table) | SIM | First commit |
| D-7 | Set up CI jobs `doc`, `main`, `dev`, `ros-floor` with BLAS threads pinned to one | SIM | CI green on the empty skeleton |
| D-8 | Freeze IMapProvider and ISimulator versions 1.0 jointly with the SLAM sub-team (SOFTWARE_INTERFACES §10) | ORC + SLAM | Interface versions in DECISION_LOG |
| D-9 | First tests, written by QA before the code: configuration validator checks 1–4, random-stream independence (adding a stream does not shift others), determinism harness (ENVIRONMENT_PLAN §5.4) running on a stub simulator, logging-schema test | QA | Tests present and failing for the right reason |
| D-10 | Assign P1 groups A–D to agents with disjoint file ownership (PROJECT_ROADMAP §3, §5) | ORC | Task list in PROJECT_STATUS |
| D-11 | Start P-6 (synthetic, no simulator) as a parallel lane | QA | P-6 plan registered |

## 4. Cross-Phase Critical Path [PROPOSED]

Durations are those of MASTER_TIMELINE (weeks after W0). The critical path there is P1 → P2 → P4 → P5 → P7 → P9 → P10.

| Step | Phase | Weeks | Blocks | Blocking external input | Slack |
|---|---|---|---|---|---|
| 1 | P1 | W1–W5 | everything | MS0, T1-2 | none |
| 2 | P2 | W5–W7 | P4 | none | 3 weeks against P3 (P4 waits for P3) |
| 3 | P3 | W5–W10 | P4 | IMapProvider freeze (D-8) | none: in the timeline P4 starts at W10 when P3 ends, so P3 is effectively critical (§5 item 4) |
| 4 | P4 | W10–W14 | P5 | ordering (input 1) for RW-6 | none |
| 5 | P5 | W14–W20 | P6, P7, P8 | none | none; cut line at W22 |
| 6 | P7 | W20–W26 | P8 repository, P9 | none | none |
| 7 | P8 | W23–W27 | P9 | inputs (2), (3), (4); P-6 passed | depends on resolution of §5 item 1 |
| 8 | P9 | W27–W30 | P10, P11 | none | cut line at W32 |
| 9 | P10 | W30–W36 | thesis, P11 replication choice | pre-registration needs P-4/P-5 outcome | none |
| 10 | P11 | W32–W38 | final report | toolchain freeze P11.0 | overlaps P10 by design |

Off-path lanes: P6 (W20–W23) runs beside P7; P-6 runs from day one; P11 preparation (toolchain checks, world export) may start once v1.0 is frozen.

## 5. Inconsistencies Found Between Source Documents

**Resolved by the orchestrator on 2026-11-23** (planning decisions only; no mathematics changed; DECISION_LOG entry 21):
1. P8 is staged: M24 and calibration start after P5, and repository integration follows P7 (PROJECT_ROADMAP §5).
2. SE rows gate at P7 (TESTING_STRATEGY §7).
3. Core-Swarm builds M22 in P3.
4. P3 has zero slack (MASTER_TIMELINE).
5. M01 belongs to Simulation/Infra.
6. Bit-identity holds on the reference container only (IMPLEMENTATION_ROADMAP P1).
7. A minimal M21 (MAV-1, MAV-7, Λ^{−j}) moves forward to P5 (MODULE_IMPLEMENTATION_PLAN, IMPLEMENTATION_ROADMAP P5).
8. RL-4 is tested in P3 and re-run in P4 (TEST_PLAN).
9. "Pilot" is renamed to "engineering runs" for non-protocol runs.
10. P-1 runs as the last P4 task and takes effect from P5.
11. BD-5 is split between P4 and P7 (TEST_PLAN).

Original findings as reported: Each needs an orchestrator decision or a clarification for supervisor approval; none reopens D1–D29.

1. **P8 dependency.** IMPLEMENTATION_ROADMAP's diagram draws P5 → P8 and its text says "P5 (and P7 for the repository)". PROJECT_ROADMAP §5 draws only P7 → P8 and says "P8 starts once the P7 repository exists". MASTER_TIMELINE schedules P8 at W23–W27 while P7 runs to W26, so P8 starts before the repository is complete. Proposed reading: P8 tasks 8.1, 8.4 and 8.5 may start at W23; 8.2–8.3 and the pilots wait for the P7 repository (IKnowledgeStore).
2. **SE rows gate.** TESTING_STRATEGY §7 lists "SE oracle rows" in the P4 gate; TEST_PLAN §2.4 gates SE-1, SE-2, SE-3 at P7, and IMPLEMENTATION_ROADMAP places strategy evolution (M20) in P7. This file follows TEST_PLAN (P7).
3. **Owner of M22 (CBBA).** PROJECT_ROADMAP §4 assigns M05–M22 to Core-Swarm Dev, which is not active in P3; its §5 lane table gives "emulator, planner, CBBA" to the SLAM/Navigation lane; MODULE_IMPLEMENTATION_PLAN assigns M22 to the Swarm sub-team in Phase 3. The P3 owner of M22 must be named.
4. **When IMapProvider must exist.** PROJECT_ROADMAP §5 requires it frozen before P2 ∥ P3 split; MASTER_TIMELINE requires it delivered before P4 starts. Compatible (freeze the contract early, deliver the implementation by W10), but MASTER_TIMELINE lists P3 as parallel and off the critical path while its end date equals P4's start, so P3 has no slack.
5. **Owner of M01.** No role in PROJECT_ROADMAP §4 lists M01 (Core-Swarm: M05–M22, M24; SLAM: M02–M04, M23; Simulation/Infra: simulator and M25). MODULE_IMPLEMENTATION_PLAN gives "Swarm (+ perception)". This file assigns the P1 emulator and P8 calibration to SIM pending a decision.
6. **Bit-identity scope.** IMPLEMENTATION_ROADMAP P1 and REPRODUCIBILITY §5 say "bit-identical" without qualification; ENVIRONMENT_PLAN §5.3 and ERROR_CONFIG_LOGGING §4.4 restrict it to the same build and platform. This file uses the restricted form.
7. **Λ needed before P8.** TR-7 (gate P5) and KR-1 (gate P7) need Λ_{i,g} and Λ_{i,g}^{−j} from M21, but M21 is scheduled for P8. MODULE_IMPLEMENTATION_PLAN's M21 minimal version (MAV-1/3/6) does not list MAV-7, which defines Λ. A minimal M21 with MAV-1 and MAV-7 must be brought forward to P5.
8. **RL-4 gate.** TEST_PLAN gates RL-4 at P3, while IMPLEMENTATION_ROADMAP introduces RL bids in P4 ("RL bids into CBBA") and P3 uses analytic bids. The common-shift test can run on analytic bids in P3; the d_q term needs the P4 learner. Proposed: run the shift test in P3 and re-run it in P4.
9. **"Pilot runs" in P3 and P4.** IMPLEMENTATION_ROADMAP P3 completion ("B1–B3 evaluated in pilot runs") and PROJECT_MILESTONES MS3/MS4 ("pilot metrics", "learning curves from pilots") use "pilot" for engineering runs that are not among P-1 … P-6 of PILOT_PROTOCOLS. They should use the pilot map set but are not protocol pilots.
10. **P-1 dependency wording.** PILOT_PROTOCOLS P-1 depends on "AB5 runnable", which is the P4 completion condition, so P-1 runs at the very end of P4 and its result cannot change the P4 gate. This is consistent but means the P-1 fallback is applied in P5 at the earliest.
11. **BD-5 in P4.** IMPLEMENTATION_ROADMAP P4 includes the diversity module (BD-1 … BD-5 per MODULE_SPECIFICATIONS M07), but BD-5 compares adoption gains of transfer (M20, P7); TEST_PLAN gates BD-5 at P4. Only the unit-tag and boundary test of BD-5 can pass in P4.

## 6. External Inputs Still Required

| Input | Source | Needed by | Blocks if missing |
|---|---|---|---|
| Supervisor approval (MS0); the signed DESIGN_REVIEW_CHECKLIST is no longer required for MS0 (D1, DECISION_LOG 27) | Supervisor via the user | D-1 | All implementation (rule 3) |
| T1-1 approval of CL-1 … CL-13 (open; not required for MS0 since D1, DECISION_LOG 27) | Supervisor | before the affected phase | Revision of the affected files before P1 |
| T1-2 minimal-viable strategy | Supervisor | P1 | Scope of every phase |
| (1) Reward-term ordering, and the most contested adjacent pair for P-3 V3 | Supervisor (T1-3, Q-P4) | P4 (RW-6), P8 (P-3 V3) | Frozen weights; P-3 V3 |
| (2) Cost ratios C_FP/C_FN and c_obs/C_FN | Supervisor (T1-4) | P8 (MAV-9 → α_err, β_err, α_W) and κ_fp (RW-7) | Pre-registration of the MAV-8 test |
| (3) P8 decoy budget | Supervisor (T1-4) | P8 (P-5) | n_dec feasibility |
| (4) Moving-target scope of the verification bound | Supervisor (T1-4) | P8 | Scope of the MAV-8 claim |
| P-4 design-point rule, worst-case D_eff substitute, P-3 robustness threshold 1/2 | Supervisor (Q-P4) | P8 | P-4, P-3 decisions |
| T1-5, T1-6, T1-7 framing and claims | Supervisor | P6 (T1-6), reporting | Scope of the EC evaluation and claims |
| University deadlines | University | MASTER_TIMELINE calendar mapping | Cut-line dates |
| Compute budget (machines, cluster) | Team | P1 (v_sim), P10, P11 | Seed counts, C_pilot |
| SLAM sub-team agreement on IMapProvider 1.0 | SLAM sub-team | D-8 | P2 ∥ P3 split |
