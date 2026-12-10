# Design Decisions — Approved Baseline, Clarifications and Traceability

> **Purpose.** This file records the 29 **[APPROVED]** project decisions verbatim in intent, the **minimal-viable realisation** chosen for each, the clarifications (constraints) discovered during scientific design, and a traceability matrix linking each decision to its mathematics, module, algorithm step and validation.
>
> **Rule.** Approved decisions are not replaced. Where scientific analysis revealed a limitation, the decision is kept and a *clarification* is added and flagged **[SUPERVISOR]** for approval. Chronology of changes is in [DECISION_LOG.md](DECISION_LOG.md).

Status tags used: **[APPROVED]** · **[ESTABLISHED]** · **[PROPOSED]** · **[HYPOTHESIS]** · **[OPEN]** · **[SUPERVISOR]** (see [README.md](README.md#status-tags)).

---

## 1. Global Constraints (Non-Negotiable)

| ID | Constraint | Status |
|---|---|---|
| GC-1 | No Ant Colony Optimisation, no pheromone(-like) fields, no hidden ACO dependence | [APPROVED] |
| GC-2 | No master robot; fully decentralised decision authority | [APPROVED] |
| GC-3 | No implementation code before supervisor approval of the mathematical design | [APPROVED] |
| GC-4 | No fabricated literature, results, proofs, constants or novelty claims | [APPROVED] |
| GC-5 | Exactly three robots initially; architecture must not prevent scaling | [APPROVED] |
| GC-6 | Prefer lightweight, interpretable learners; no large neural networks without justification | [APPROVED] |

---

## 2. The 29 Approved Decisions and Their Realisation

Each row: decision → minimal-viable realisation (what will be built first) → optional extension → primary specification file.

### A. Core Intelligence

| # | Decision | Minimal-viable realisation [PROPOSED] | Extension | Spec |
|---|---|---|---|---|
| D1 | Identical architecture + independent learning | Identical initial ξ_{i,0}; separate parameter copies Θ_i; separate memories; independent RNG seeds | — | [INDEPENDENT_INTELLIGENCE](mathematical_model/INDEPENDENT_INTELLIGENCE.md) |
| D2 | Adaptive Knowledge Sharing (AKS) | Value-of-Information minus price-of-communication gate; budgeted greedy selection of items | Learned VoI regressor | [ADAPTIVE_KNOWLEDGE_SHARING](mathematical_model/ADAPTIVE_KNOWLEDGE_SHARING.md) |
| D3 | Adaptive Trust | Context-conditioned Beta reputation × evidence quality × context compatibility × confidence | Subjective-logic opinions | [ADAPTIVE_TRUST](mathematical_model/ADAPTIVE_TRUST.md) |
| D4 | Hybrid negotiation + distributed consensus | Contract-Net-style proposals/objections; CBBA for allocation; trust-weighted 2-of-3 quorum for collective decisions | Argumentation-based negotiation | [NEGOTIATION_AND_CONSENSUS](mathematical_model/NEGOTIATION_AND_CONSENSUS.md) |
| D5 | Adaptive Diversity Regulation (ADR) | 4-D discrete strategy space; JS-divergence diversity metric; feedback on bandit exploration | SND-style continuous metric | [BEHAVIORAL_DIVERSITY](mathematical_model/BEHAVIORAL_DIVERSITY.md) |

### B. Learning and Reward

| # | Decision | Minimal-viable realisation | Extension | Spec |
|---|---|---|---|---|
| D6 | Individual + collective reward, α + β = 1 | R_i^ind = difference reward; α_i bounded rule of measured redundancy | Exact 3-agent Shapley credit in simulation | [HYBRID_REWARD_MODEL](mathematical_model/HYBRID_REWARD_MODEL.md) |
| D7 | Hybrid RL + contextual bandits, online | Discounted LinUCB over strategies (macro-steps) + linear Q-learning over goals within a strategy (options / semi-MDP) | Thompson sampling; linear actor-critic | [HYBRID_LEARNING_MODEL](mathematical_model/HYBRID_LEARNING_MODEL.md) |
| D8 | Adaptive Experience + Policy Sharing (AEPS) | Shareable items: episodic records, semantic summaries, bandit statistics, Q-weight blocks; receiver-side evaluation | — | [KNOWLEDGE_TRANSFER](mathematical_model/KNOWLEDGE_TRANSFER.md) |
| D9 | Adaptive Strategy Evolution (ASE) | Strategy library with snapshots; modify/replace/restore driven by Page–Hinkley change detection | EWC-style regularisation | [STRATEGY_EVOLUTION](mathematical_model/STRATEGY_EVOLUTION.md) |

### C. Memory and Knowledge

| # | Decision | Minimal-viable realisation | Extension | Spec |
|---|---|---|---|---|
| D10 | Hybrid Self-Correction + Collective Verification (HSCV) | Local consistency checks + provenance; collective verification via AMAV/ADKR; confidence revision by Bayesian update | — | [KNOWLEDGE_RECONCILIATION](mathematical_model/KNOWLEDGE_RECONCILIATION.md) §6 |
| D11 | Adaptive Hierarchical Memory (AHM) | Bounded episodic buffer with priority retention; semantic counts/graph; procedural strategy library | Learned retention policy | [MEMORY_MODEL](mathematical_model/MEMORY_MODEL.md) |
| D12 | Hybrid Private + Shared Memory (HPSM) | Private memory + per-robot CRDT replica of the Shared Team Knowledge Repository (separate from the map) | — | [PRIVATE_SHARED_KNOWLEDGE](mathematical_model/PRIVATE_SHARED_KNOWLEDGE.md) |
| D13 | Adaptive Distributed Knowledge Reconciliation (ADKR) | Vector clocks + typed conflict classifier (6 classes) + class-specific evidence-weighted resolvers; history kept; no universal LWW | — | [KNOWLEDGE_RECONCILIATION](mathematical_model/KNOWLEDGE_RECONCILIATION.md) |

### D. Vehicle Detection and Verification

| # | Decision | Minimal-viable realisation | Extension | Spec |
|---|---|---|---|---|
| D14 | Adaptive Multi-Agent Verification (AMAV) | Log-odds target belief; Wald SPRT thresholds; verifier selection by EIG − distance − risk with independence discount; 5 target states | Non-myopic verification planning | [MULTI_AGENT_VERIFICATION](mathematical_model/MULTI_AGENT_VERIFICATION.md) |

### E. Environment and Mapping

| # | Decision | Minimal-viable realisation | Extension | Spec |
|---|---|---|---|---|
| D15 | Hybrid Collaborative SLAM | Simulation: ground-truth-noised odometry + occupancy fusion behind an `ISLAMProvider`-style interface; ROS 2: decentralised C-SLAM framework selected by criteria (candidates: Swarm-SLAM, Kimera-Multi, DOOR-SLAM) | Full decentralised pose-graph optimisation | [COLLABORATIVE_SLAM](mathematical_model/COLLABORATIVE_SLAM.md) |

### F. Fault Tolerance

| # | Decision | Minimal-viable realisation | Extension | Spec |
|---|---|---|---|---|
| D16 | Hybrid failure recovery | φ-accrual detector + corroborating evidence → Bayesian failure-vs-comm-loss classification; CBBA re-auction; safe assistance rule | — | [FAILURE_RECOVERY](mathematical_model/FAILURE_RECOVERY.md) |

### G. Intelligent Communication

| # | Decision | Minimal-viable realisation | Extension | Spec |
|---|---|---|---|---|
| D17 | Structured intelligent communication | Typed message schema (PROPOSE, COUNTER, OBJECT, EVIDENCE, INFORM, QUERY, ACK, EMERGENCY, …) | — | [COMMUNICATION_ARCHITECTURE](architecture/COMMUNICATION_ARCHITECTURE.md) |
| D18 | Hybrid Adaptive Meeting Protocol (HAMP) | Fixed safety trigger set ℱ^safe + learned trigger ΔÛ_meet > C_meet (logistic estimator) | — | [ADAPTIVE_MEETING_PROTOCOL](mathematical_model/ADAPTIVE_MEETING_PROTOCOL.md) |
| D19 | Emergent Communication (EC) | Naming game over a discrete meaning space for *non-critical* message content | Neural EC (not planned) | [EMERGENT_COMMUNICATION](mathematical_model/EMERGENT_COMMUNICATION.md) |
| D20 | Hybrid Language Evolution (HLE) | Shared core language + private symbols; promotion via quorum | — | [LANGUAGE_EVOLUTION](mathematical_model/LANGUAGE_EVOLUTION.md) |
| D21 | Hybrid Communication Reliability (HCRM) | ACK + confidence + contextual interpretation + adaptive echo verification | — | [COMMUNICATION_RELIABILITY](mathematical_model/COMMUNICATION_RELIABILITY.md) |
| D22 | Hybrid Adaptive Vocabulary (HAV) | Core/private vocab; promotion/modification/retirement rules; semantic history log | — | [VOCABULARY_MANAGEMENT](mathematical_model/VOCABULARY_MANAGEMENT.md) |
| D23 | Hybrid Semantic Consistency (HSC) | Versioned lexicons; drift metric; event-driven alignment; historical meaning table | — | [SEMANTIC_CONSISTENCY](mathematical_model/SEMANTIC_CONSISTENCY.md) |
| D24 | Multi-Objective Adaptive Communication (MOAC) | Scalarised utility with context-dependent weight vector chosen from a finite set by a bandit | Pareto-front methods | [MULTI_OBJECTIVE_COMMUNICATION](mathematical_model/MULTI_OBJECTIVE_COMMUNICATION.md) |
| D25 | Hybrid Communication Adaptation (HCA) | Per-robot adaptation of MOAC/lexicon; team adoption of protocol changes via quorum and A/B evidence | — | [MULTI_OBJECTIVE_COMMUNICATION](mathematical_model/MULTI_OBJECTIVE_COMMUNICATION.md) §6 |
| D26 | Hybrid Autonomous Communication Recovery (HACR) | Offline operation with local logs; anti-entropy sync on reconnection; reconciliation; lexicon re-alignment | — | [PRIVATE_SHARED_KNOWLEDGE](mathematical_model/PRIVATE_SHARED_KNOWLEDGE.md) §5 |
| D27 | Adaptive Strategy Integration (ASI) | Trial adoption with sequential test; integrate/modify/reject; no forced convergence | — | [ADAPTIVE_STRATEGY_INTEGRATION](mathematical_model/ADAPTIVE_STRATEGY_INTEGRATION.md) |
| D28 | Adaptive Knowledge Transfer (AKT) | Sender chooses item granularity (raw / extracted / strategy / policy component) by expected receiver usefulness | — | [KNOWLEDGE_TRANSFER](mathematical_model/KNOWLEDGE_TRANSFER.md) |
| D29 | Hybrid Adaptive Evaluation (HAE) | Gated evaluation pipeline: compatibility → reliability → risk → expected gain → trial validation → long-term retention | — | [ADAPTIVE_STRATEGY_INTEGRATION](mathematical_model/ADAPTIVE_STRATEGY_INTEGRATION.md) §4 |

---

## 3. Clarifications Requiring Supervisor Approval

These do **not** replace any decision; they constrain how decisions are realised. Each is justified in the referenced file and listed in [OPEN_RESEARCH_QUESTIONS](project_management/OPEN_RESEARCH_QUESTIONS.md) Tier 1.

*Note (2026-12-10, DECISION_LOG 99 (c), 107 (d)):* no clarification in this table carries an individual supervisor approval, and the supervisor reviews nothing on this project. From entry 99 on, each is settled seat to seat: the owning seat opens it, ROLE5 reviews it, the orchestrator records it, and a row closes only on green CI. The heading above is kept as history.

| ID | Affects | Clarification | Reason | Status |
|---|---|---|---|---|
| CL-1 | D19–D23 | Safety- and emergency-critical message types use only the frozen core vocabulary 𝒱^core_safe; emergent/private symbols apply to non-critical content only | A mis-interpreted emergency message is a safety failure; emergent meanings are by definition not yet verified | [SUPERVISOR] |
| CL-2 | D12 | The "Shared Team Knowledge Repository" is *logically* shared but *physically* replicated on every robot as a CRDT; no server | A physical shared store would be a single point of failure and a de-facto master (violates GC-2) | [SUPERVISOR] |
| CL-3 | D1, D7, D8 | No convergence guarantee is claimed for the coupled learners; stability is a testable hypothesis | Independent learners face a non-stationary environment (Tan 1993; Hernandez-Leal et al. 2019) | [SUPERVISOR] |
| CL-4 | D6 | α_i(t) is set by a bounded deterministic rule of measured team state, not learned by the policy it rewards | A policy that tunes its own reward weight can increase reward without improving behaviour (reward manipulation) | [SUPERVISOR] |
| CL-5 | D4, D18 | Collective decisions require a quorum of ≥2 of 3 robots; an isolated robot takes only autonomous, safety-bounded decisions and defers collective ones | Prevents split-brain decisions under network partition | [SUPERVISOR] |
| CL-6 | D18, D22 | Learned meeting triggers and vocabulary promotion start from transparent heuristic priors and learn across episodes | Too few events per mission for within-mission learning | [SUPERVISOR] |
| CL-7 | Evaluation | The 29 mechanisms are ablated in 8 subsystem groups, not individually | 29 one-at-a-time ablations × repeated trials is computationally infeasible and statistically under-powered | [SUPERVISOR] |
| CL-8 | D1, D5 | Behavioural diversity emerges from different experiences and independent random seeds; seeds are *not* roles | Symmetric learners with identical data would stay identical; stochastic symmetry breaking is legitimate and documented | [SUPERVISOR] |
| CL-9 | D5 | Strategy space default is factored (4 independent sub-bandits) rather than the full product 𝒵 | Full product with 3 levels gives 81 arms — slow to learn online | [SUPERVISOR] |
| CL-10 | Process (CLAUDE.md rule 3), no decision | Documentation tooling (`tools/doccheck.py`, a standard-library documentation checker) is not implementation code. It may live in the repository before approval. The no-code gate still applies in full to all system code (Python, ROS 2, Gazebo). | The required pre-finish checks (links, citations, labels) must be repeatable without temporary files. The tool contains no system logic. | [SUPERVISOR] |
| CL-11 | D4, D6, D7, D8, D12, D14, D16, D18, D19, D22, D24 (realisation only) | Equation-level corrections from the 2026-11-22 mathematical verification (CONSISTENCY_AUDIT §9, A18): BD-3 direction memory; BD-4 online sign; common CBBA bid shift; unit-consistent MP-1, KT-1, BD-5, KS-6, FR-4; KL value KS-5; Monte-Carlo replay RL-5; arm-correct delayed correction HL-1/HL-2; centred CB-4; frozen evidence freshness; leave-one-source-out trust TR-7; ω-weighted clamped CS-2; own-origin Beta counts; contiguous vector clocks; per-key vote lock NC-2; numeric guards (FR-1, FR-2, MO-1, EC-2, EC-3, SC-1, RW-4, MAV-5). No decision changes *what* mechanism is used. | Defects would have made mechanisms inert (BD-3), unstable (BD-4), unfair (RL-4), unit-inconsistent (MP, KT, BD-5) or unsafe (NC) | [SUPERVISOR] |
| CL-12 | D6 (T1-3) | Reward weights come from the priority ordering by rank-order-centroid weights on robust pilot magnitudes (RW-5, RW-6). w_fp = κ_fp·w_conf with κ_fp = 1 + π_1 r̂_1/(π_0 α_W), so confirming is profitable only while the false fraction stays within the verification requirement (RW-7). N_conf and N_rej count *first* confirmations and rejections per association cluster. A false confirmation nets w_conf − w_fp once and is attributed to the robots pivotal for the confirmation. Proposed ordering: conf ≻ rej ≻ cov ≻ E ≻ t. | Resolves G-1 without free constants. Closes the confirm-everything, re-confirmation and split-hypothesis incentives, and does not punish honest contradiction. | [SUPERVISOR] |
| CL-13 | D14 (T1-4) | (a) The SPRT is applied to the evidence log-likelihood ratio Λ = λ − λ_0 (MAV-7), not to the posterior. (b) Each robot uses the Bonferroni share α_err/N, β_err/N, so that the team-level bound is α_W = α_err/(1−β_err/N). (c) The assumptions of the bound are enforced by design: conf ≡ 1 for target evidence in TR-5, ρ^ind ordered by reception, target-evidence RETRACT only for provenance or fault reasons, and the bound claimed only for static target properties. (d) P8 tests the per-placed-decoy false-confirmation probability against α_W with a pre-registered one-sided Clopper–Pearson bound, a design effect and a cluster bootstrap (MAV-8). The false-rejection analogue uses β_W. (e) α_err and β_err come from the Bayes-risk procedure MAV-9, given cost ratios supplied by the supervisor. | Resolves G-2 with a derived reference value instead of an arbitrary tolerance. Restores a valid frequentist guarantee at team level. | [SUPERVISOR] |
| CL-14 | none (TESTING_STRATEGY §2 invariant 13, §5.4) | Dimensional tags follow the standard exponent model: a unit is a vector of integer exponents over reward, primitive step, count, nat, metre and probability; a product adds exponents and a quotient subtracts them; a sum, difference or comparison requires identical units. §5.4 stated the rule for sums and comparisons and was silent on products and quotients; this fills that silence and changes nothing §5.4 states. An expectation formed as a probability-weighted sum of rewards carries reward·probability; M06 (P4) re-tags it to reward explicitly | Without a product rule, a reward rate times a duration has no defined tag, and T-33 cannot test it. Implemented in `swarmsim.units` (F-20) | [SUPERVISOR] |
| CL-15 | D6 (ENVIRONMENT_PLAN §5.3, §5.4) | The live BLAS/OpenMP pool report is recorded as follows. (a) `require_single_threaded_blas` returns the four-variable report and the `threadpool_info()` snapshot it checked. The refusal uses the full snapshot: start-up is refused if any pool reports `num_threads` > 1, and a pool without that key counts as one thread. (b) The run header stores `environment.blas_pools`. For each pool in the snapshot it holds only `user_api`, `internal_api`, `prefix` and `num_threads`, which are the pool identity and the reported thread count. `filepath`, `architecture`, `version` and every other key are not recorded, because they vary with the host and would make the log digest host-dependent (R5-6). (c) Where threadpoolctl cannot be imported (the robot-side runtime lock), `blas_pools` is `null` and only the four variables are checked. (d) An empty list `[]` is a real report, not a missing one. On macOS arm64 with Apple Accelerate, threadpoolctl (3.8.0) does not see the Accelerate pool and returns `[]`. There, the four environment variables are the only guard against a multi-threaded pool (R5-8). (e) Only `swarmsim.run` writes a header; other entry points only run the check. The sentence "The live pool list is checked but neither returned nor recorded" and the IF-5 disagreement item are removed from §5.3. The alternative of adding the host CPU class to the §5.4 run identity is rejected, because it would change the determinism rule | F-15 and IF-5 require the live report in the header (T-18); recording it unchanged broke the §5.4 rule that the same commit, configuration, seed and image give identical hashes across runner CPUs (R5-6) | [SUPERVISOR] |
| CL-16 | D15 (COLLABORATIVE_SLAM §9) | The measurement generator of the C-SLAM emulator runs on the simulator side. It produces odometry increments with drift, and inter-robot loop closures when two robots' true positions lie within the loop-closure range and the link is up. Each robot receives only its own measurements, as `Observation` fields (ISimulator 1.1). The estimator (CS-1, CS-2, CS-3) stays robot-side behind IMapProvider 1.0 (DECISION_LOG 72) | D15 needs ground-truth-noised odometry, and E2 forbids robot-side access to ground truth. Adding the noise where ground truth is visible satisfies both | [SUPERVISOR] |
| CL-17 | D4 (TASK_ALLOCATION §1, §3) | Frontier tasks are named (originator, frontier id) and related across robots by a many-to-many centroid conflict relation under a gate d_f, not by id equality. The originator is the single writer of its entries, which merge by (round, sequence number). Rounds start on a common step schedule from the run configuration. Ties go to the lower robot id. A failed originator is filtered until it recovers. A CommLoss originator keeps its started award until the next round. The [Choi2009] conflict-freedom claim is limited to verify, assist and relay tasks; no-duplicate frontier awards are hypothesis H-CL17. Full text: [CL17_M22_CHECK](docs/handoffs/CL17_M22_CHECK.md) §2 (DECISION_LOG 85) | Fused views differ between robots, so content-derived frontier ids are not shared, and one frontier can be awarded twice | [SUPERVISOR] |
| CL-18 | D15 (IMapProvider §1.4; REINFORCEMENT_LEARNING §3; MAV-6) | d_nar = 0 in P3 to P10, so the narrow-passage indicator r(c) is 0 and risk(P) ∈ [0, 2 d(P)]. The simulated robot is a point with no footprint. From the first P11 run, d_nar = ℓ/2 + r_fp + d_clr, measured once from the centre of the nearest occupied cell, with no costmap inflation radius added; risk_max and w_0 are then re-derived. Full text: [SOFTWARE_INTERFACES](implementation/SOFTWARE_INTERFACES.md) §1.4 (DECISION_LOG 103) | A footprint-free point robot has no physical narrow-passage risk, and any d_nar > 0 before P11 would be an unmeasured cost | Settled seat to seat (DECISION_LOG 99 (c)) |

---

## 4. Traceability Matrix

Module IDs are defined in [MODULE_SPECIFICATIONS](architecture/MODULE_SPECIFICATIONS.md); procedure IDs in [PSEUDOCODE](algorithm/PSEUDOCODE.md); metric IDs in [EVALUATION_METRICS](experiments/EVALUATION_METRICS.md); ablation IDs in [ABLATION_STUDIES](experiments/ABLATION_STUDIES.md).

| Decision | Math file | Module(s) | Pseudocode | Metric(s) | Ablation |
|---|---|---|---|---|---|
| D1 | INDEPENDENT_INTELLIGENCE | M05 | ALG-0, ALG-1 | M-DIV, M-COLL | AB1 |
| D2 | ADAPTIVE_KNOWLEDGE_SHARING | M10 | PROC-COMM-DECIDE | M-COMM, M-KTE | AB2 |
| D3 | ADAPTIVE_TRUST | M11 | PROC-RECEIVE, PROC-TRUST-UPDATE | M-KTE, M-FPR | AB3 |
| D4 | NEGOTIATION_AND_CONSENSUS | M12, M13, M22 | PROC-ALLOCATE, PROC-NEGOTIATE | M-TAE | AB4 |
| D5 | BEHAVIORAL_DIVERSITY | M07 | PROC-DIVERSITY | M-DIV, M-COLL | AB5 |
| D6 | HYBRID_REWARD_MODEL | M06 | PROC-LEARN | M-COLL, M-DIV | AB1 (reward variants) |
| D7 | HYBRID_LEARNING_MODEL, CONTEXTUAL_BANDITS, REINFORCEMENT_LEARNING | M08, M09 | PROC-SELECT-STRATEGY, PROC-SELECT-GOAL, PROC-LEARN | M-COV, M-TTD, M-COLL | AB1 |
| D8 | KNOWLEDGE_TRANSFER | M20 | PROC-COMM-DECIDE, PROC-TRANSFER-EVAL | M-KTE | AB2 |
| D9 | STRATEGY_EVOLUTION | M15, M20 | PROC-STRATEGY-EVOLVE | M-KTE, M-COLL | AB7 |
| D10 | KNOWLEDGE_RECONCILIATION §6 | M16, M21 | PROC-RECEIVE, PROC-RECONNECT | M-FPR, M-MAPC | AB7 |
| D11 | MEMORY_MODEL | M15 | PROC-MEMORY | M-KTE | AB7 |
| D12 | PRIVATE_SHARED_KNOWLEDGE | M15, M16 | PROC-RECEIVE, PROC-RECONNECT | M-FRT, M-MAPC | AB7 |
| D13 | KNOWLEDGE_RECONCILIATION | M16 | PROC-RECONNECT | M-MAPC, M-FPR | AB7 |
| D14 | MULTI_AGENT_VERIFICATION | M21 | PROC-VERIFY | M-DACC, M-PR, M-FPR, M-TTD | AB8 |
| D15 | COLLABORATIVE_SLAM | M02, M03, M04 | PROC-PERCEIVE, PROC-MAP-SYNC | M-MAPC, M-COV | — (enabling) |
| D16 | FAILURE_RECOVERY | M24 | PROC-FAILURE | M-FRT | Fault-injection study |
| D17 | COMMUNICATION_ARCHITECTURE | M19, M12 | PROC-COMM-DECIDE | M-COMM, M-CREL | AB4, AB6 |
| D18 | ADAPTIVE_MEETING_PROTOCOL | M14 | PROC-MEETING | M-COMM, M-TAE | AB4 |
| D19 | EMERGENT_COMMUNICATION | M17 | PROC-LEXICON | M-SEM, M-COMM | AB6 |
| D20 | LANGUAGE_EVOLUTION | M18 | PROC-LEXICON | M-SEM | AB6 |
| D21 | COMMUNICATION_RELIABILITY | M19 | PROC-RECEIVE | M-CREL | AB6 |
| D22 | VOCABULARY_MANAGEMENT | M18 | PROC-LEXICON | M-SEM | AB6 |
| D23 | SEMANTIC_CONSISTENCY | M18 | PROC-LEXICON, PROC-RECONNECT | M-SEM | AB6 |
| D24 | MULTI_OBJECTIVE_COMMUNICATION | M10, M19 | PROC-COMM-DECIDE | M-COMM, M-CREL | AB2 |
| D25 | MULTI_OBJECTIVE_COMMUNICATION §6 | M18, M19 | PROC-LEXICON | M-COMM | AB6 |
| D26 | PRIVATE_SHARED_KNOWLEDGE §5 | M16, M24 | PROC-RECONNECT | M-FRT, M-MAPC | Fault-injection study |
| D27 | ADAPTIVE_STRATEGY_INTEGRATION | M20 | PROC-TRANSFER-EVAL | M-KTE, M-DIV | AB2 |
| D28 | KNOWLEDGE_TRANSFER | M20 | PROC-COMM-DECIDE | M-KTE, M-COMM | AB2 |
| D29 | ADAPTIVE_STRATEGY_INTEGRATION §4 | M20, M11 | PROC-TRANSFER-EVAL | M-KTE | AB2, AB3 |

Coverage check: all 29 decisions have ≥1 math file, ≥1 module, ≥1 pseudocode procedure and ≥1 metric. D15 is an enabling subsystem evaluated by map-quality metrics rather than an ablation, because removing mapping removes the task itself.
