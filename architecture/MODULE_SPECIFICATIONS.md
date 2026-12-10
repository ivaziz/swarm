# Module Specifications (M01–M25)

Each module is specified by its responsibilities, inputs, outputs, internal state, mathematical dependencies, connections, communication requirements and failure conditions. Each responsibility belongs to exactly one module; the duplicate-responsibility audit is in [CONSISTENCY_AUDIT](../reports/CONSISTENCY_AUDIT.md). Every robot runs one instance of each module (identical code, D1). There is no team-level server module.

Layers: **P** = Perception & Mapping · **I** = Individual Intelligence · **S** = Social Intelligence · **C** = Communication · **A** = Action · **O** = Operations.

---

### M01 Perception (P)
- **Responsibilities:** Run the detection pipeline (detector → plate similarity → appearance → temporal track), produce observations with stage scores and calibrated LLRs.
- **Inputs:** camera frames, range data, pose from M04.
- **Outputs:** observation records o_e = (stage scores, LLR_e, relative position, covariance, observation time t^obs, viewpoint bin) → M21 [PROPOSED: t^obs is the time the TR-3 reception age is measured from]. Free/occupied returns → M02.
- **Internal state:** track buffer, calibration tables p_stage, c_LLR.
- **Math:** MAV-2a, MAV-2b.
- **Connections:** M02, M04, M21.
- **Comm:** none directly (evidence leaves via M10/M16).
- **Failure conditions:** sensor fault ⇒ health flag to M24. Calibration drift ⇒ self-trust decrease (M11).

### M02 Collaborative SLAM (P)
- **Responsibilities:** Local SLAM, inter-robot loop closures, pose-graph optimisation, per-robot submap maintenance. Implemented by the SLAM framework or emulator behind `IMapProvider`.
- **Inputs:** range data, odometry, map-channel messages.
- **Outputs:** poses with covariance, T^{ij} with covariance, submaps, keyframes.
- **Internal state:** pose graph, submaps, descriptors.
- **Math:** CS-1.
- **Connections:** M03, M04, M19 (map channel).
- **Comm:** map channel (separate from knowledge channel); sparse keyframe/descriptor exchange.
- **Failure conditions:** divergence or false loop closure ⇒ outlier rejection inside the framework. Exposed covariance grows.

### M03 Global Mapping (P)
- **Responsibilities:** Compute the fused map from per-robot submaps without double counting. Extract frontiers. Maintain the risk/accessibility layer. Re-derive anchored positions after graph updates.
- **Inputs:** submaps, transforms (M02); map-context weights ω_{fi}^{map}, which M11 holds in ξ_i and the caller passes to every IMapProvider operation that reads L_W (SOFTWARE_INTERFACES §1.2; ω^{map} ≡ 1 until P5; R5-22).
- **Outputs:** fused map m_i with version, frontier clusters, accessibility queries, derived positions p_W(e).
- **Internal state:** fused occupancy log-odds, frontier list, map version. The weights ω_{fi}^{map} are not M03 state: they are an input, so `get_fused_map`, `get_frontiers` and `accessibility` always fuse with the same weights.
- **Math:** CS-2 (ω-weighted fusion with per-submap and fused clamps [L_min, L_max]), CS-3.
- **Connections:** M02, M09, M11, M21, M16, M18 (place-reference modification events).
- **Comm:** none (local computation over map-channel data).
- **Failure conditions:** transform uncertainty too high ⇒ fused view flagged low-confidence.

### M04 Local State Estimation (P)
- **Responsibilities:** Own pose, battery, health, motion state. Publish own status.
- **Inputs:** odometry, IMU, battery sensor, motor feedback.
- **Outputs:** pose x_i (via M02), status record (single-writer register) → M16.
- **Internal state:** filter state, health flags.
- **Math:** none of its own. Supplies ΔE to RW-1 and the status evidence ev_2 to FR-2 [PROPOSED trace].
- **Connections:** M02, M06, M16, M24.
- **Comm:** status piggy-backed on heartbeats.
- **Failure conditions:** own critical condition ⇒ EMERGENCY via M19 and safe stop (M23).

### M05 Independent Intelligence Core (I)
- **Responsibilities:** Own ξ_i. Enforce independence invariants (I1)–(I3). Orchestrate the update order 𝕌_i (SF-3) and the macro-step lifecycle.
- **Inputs:** outputs of all I/S modules.
- **Outputs:** ordered calls. Macro-step start/end events.
- **Internal state:** ξ_i registry, macro-step clock, seed ζ_i.
- **Math:** SF-1, SF-2 (policy hierarchy it sequences), SF-3, II-1.
- **Connections:** all I and S modules.
- **Comm:** none.
- **Failure conditions:** invariant violation ⇒ assertion, logged to M25.

### M06 Adaptive Decision-Making (I)
- **Responsibilities:** Compute rewards R^col, R_i^ind, α_i. Assemble the bandit context φ and the macro-step reward rate G. Handle delayed reward corrections (route each ΔR to the arm and goal that earned it). Count N_conf, N_rej once per association cluster (first confirmation or rejection only) and charge N_fp to the macro-step and pivots of that first confirmation.
- **Inputs:** team record in 𝓚_i (M16), events and association-cluster ids from M21, energy from M04, frozen weights w_k and scales s_k from the configuration.
- **Outputs:** R_i(t), G_{i,k}, φ_{i,k} → M08, M09. Corrections (k_old, τ_old, φ_old, z^d_old, ψ_old, l, ΔR) → M08 (HL-1), M09 (HL-2).
- **Internal state:** first-observer cell bookkeeping, pivot flags, per-cluster first-confirmation/rejection ledger, correction queue (horizon H_corr).
- **Math:** RW-1 … RW-4, CB-3, HL-1/HL-2 (routing). RW-5 … RW-7 are evaluated once before training (pilot calibration) and enter only as frozen configuration values (see [ERROR_CONFIG_LOGGING](ERROR_CONFIG_LOGGING.md) §3) [PROPOSED].
- **Connections:** M08, M09, M16, M21, M07.
- **Comm:** none.
- **Failure conditions:** incomplete replica ⇒ noisy reward, corrected later.

### M07 Behavioural Diversity Regulator (I)
- **Responsibilities:** Maintain own profile p_{i,k}^d. Estimate D̂ from peer profiles. Adapt D* and η_i. Supply the diversity gate for M20.
- **Inputs:** selections (M08), peer profiles (heartbeats), team reward rate (M06).
- **Outputs:** η_{i,k} → M08. D̂_after evaluation → M20.
- **Internal state:** selection window, D*, P̄ history.
- **Math:** BD-1 … BD-5.
- **Connections:** M08, M06, M20, M19.
- **Comm:** profile in heartbeat (12 numbers).
- **Failure conditions:** no peer profiles (isolation) ⇒ hold η constant.

### M08 Contextual Bandit (I)
- **Responsibilities:** Strategy selection per macro-step (4 sub-bandits). Discounted updates. Export statistics for sharing and snapshots.
- **Inputs:** φ, G (M06), η (M07).
- **Outputs:** z_{i,k} → M09, M10 (z^info), M23 (risk parameters).
- **Internal state:** A_{i,z^d}, b_{i,z^d}.
- **Math:** CB-1 … CB-4, HL-1 (delayed correction applied to b of the earning arm z^d_old).
- **Connections:** M06, M07, M09, M15, M20.
- **Comm:** none directly.
- **Failure conditions:** ill-conditioned A ⇒ prevented by the λ_A regulariser.

### M09 Reinforcement Learning (I)
- **Responsibilities:** Candidate goal generation, features ψ(u; z), Q values as bids, SMDP TD updates, Monte-Carlo replay updates, delayed-correction updates.
- **Inputs:** frontiers and accessibility (M03), targets (M21), z (M08), R and corrections (M06), replay records with (ψ_ε, G_ε^MC, ω_ε) (M15), CBBA award (M22).
- **Outputs:** bids bid⁺ (common shift, frozen per CBBA round) → M22. TD errors → M15.
- **Internal state:** w_i, ε_i.
- **Math:** RL-1 … RL-5, HL-2.
- **Connections:** M03, M06, M08, M15, M21, M22.
- **Comm:** none directly.
- **Failure conditions:** weight divergence ⇒ clipping and monitoring (M25).

### M10 Adaptive Knowledge Sharing (S)
- **Responsibilities:** Value of information per item and receiver (KL belief-shift proxy for target evidence), knapsack selection, query decisions, learning κ_type and κ_query^{type}, granularity choice in cooperation with M20.
- **Inputs:** candidate items (M15, M16, M21, M20), peer models in 𝓚_i (j's last vector-clock summary with gap seqs and coverage digest, from which λ̂_{j,g} is recomputed with ω = 1), profile (λ_c, B) from M19/MOAC, ACK feedback including the deferred usefulness report (used, decision-changed, ΔR_j^obs).
- **Outputs:** send list → M19.
- **Internal state:** κ_type, peer knowledge digests.
- **Math:** KS-1 … KS-6, KT-2.
- **Connections:** M15, M16, M19, M20, M21.
- **Comm:** originates most knowledge traffic.
- **Failure conditions:** stale peer models ⇒ over-sharing (bounded by budget).

### M11 Adaptive Trust (S)
- **Responsibilities:** Beta-reputation per peer and class, self-trust, acceptance weights ω computed once at reception (Q^ev frozen), leave-one-source-out consistency checks for target evidence.
- **Inputs:** check outcomes (M21, M16, M20), Λ_{i,g}^{−j} from M21 (TR-7), message metadata (t^obs, n_obs, sender confidence; conf ≡ 1 and c^int ≡ 1 for the target-evidence class), reception time t^rec (M19).
- **Outputs:** ω for every received item → M16, M20, M21, M12, M03 (map-context weight ω^{map}), M15 (ω_ε for replay).
- **Internal state:** r, s per (j, κ). Private reception table per item id: (t^rec, Q^ev, ω), never replicated.
- **Math:** TR-1 … TR-7.
- **Connections:** M03, M12, M15, M16, M20, M21.
- **Comm:** none (trust is private).
- **Failure conditions:** sparse checks ⇒ priors dominate.

### M12 Negotiation (S)
- **Responsibilities:** Proposal, counter-proposal and objection logic for collective decisions. Utility evaluation Û_i(π). Ballot assignment: b_π = (n_π, own id) with n_π above every counter seen for key(π), and the last-decided ballot for key(π) attached to each PROPOSE.
- **Inputs:** proposals and evidence (M19), ω (M11), beliefs (M21), constraints (M23, M04), last DECIDE per key (M16).
- **Outputs:** PROPOSE/ACCEPT/COUNTER/OBJECT messages, candidate π* → M13.
- **Internal state:** open negotiations, round counters, highest ballot counter seen per key.
- **Math:** NEGOTIATION_AND_CONSENSUS §4.1 (utility, no label), NC-2 (ballot fields it supplies).
- **Connections:** M11, M13, M14, M19, M21.
- **Comm:** ACKed protocol messages.
- **Failure conditions:** deadline ⇒ abort with status quo π_0.

### M13 Distributed Consensus (S)
- **Responsibilities:** Quorum vote and DECIDE broadcast for collective decisions. Voter-side vote locks per decision key with compare-and-set on the last-decided ballot. Current key value = DECIDE with the highest ballot. (CBBA's own consensus phase belongs entirely to M22. M13 does not take part in routine allocation.)
- **Inputs:** π* (M12), votes, connectivity (M19), DECIDE G-Set (M16).
- **Outputs:** VOTE (YES only if NC-2 holds), DECIDE records (key, ballot, votes) → M16. Decisions that change the task set (e.g., hazard flags, failure declarations) → M22.
- **Internal state:** vote tallies, decision log, lock_j(k) per key with expiry T_lock ≥ deadline + δ_clk (persisted across reboot, or silence for T_lock after reboot).
- **Math:** NC-1, NC-2.
- **Connections:** M12, M16, M22, M19.
- **Comm:** ACKed. Requires quorum.
- **Failure conditions:** below quorum ⇒ no decision (CL-5).

### M14 Meeting Protocol (S)
- **Responsibilities:** Evaluate fixed triggers ℱ^safe and the learned trigger. Run meetings (state exchange, dispute processing, CBBA restart). Learn ω_m.
- **Inputs:** failure states (M24), emergencies (M19), conflicts (M16), belief divergence (M21), diversity (M07), CBBA conflicts (M22).
- **Outputs:** MEETING_REQUEST, meeting sessions, labels for learning.
- **Internal state:** ω_m, V̄_change, cooldown timer.
- **Math:** MP-1 … MP-3.
- **Connections:** M07, M12, M13, M16, M21, M22, M24.
- **Comm:** bursty during meetings.
- **Failure conditions:** meeting storm ⇒ prevented by T_cool.

### M15 Memory (S/I)
- **Responsibilities:** Episodic buffer with priorities, semantic consolidation, procedural library storage, replay sampling, context retrieval.
- **Inputs:** experiences (M05/M06/M09), received experiences (M20), resolved knowledge (M16).
- **Outputs:** replay batches → M09. Priors S1 → M09/M21. Performance table S2 → M10/M20. Library → M20.
- **Internal state:** 𝓗^E, 𝓗^S, 𝓗^P.
- **Math:** MM-1, consolidation rules (MEMORY_MODEL, no label), SE-1 storage. Stores per record ψ_ε, G_ε^MC (own, or the sender's for peer records), ω_ε and the fields HL-1/HL-2 read (φ_old, z^d_old, ψ_old). A record is replay-eligible once H_MC steps have elapsed or the episode has ended (RL-5).
- **Connections:** M06, M09, M10, M16, M20, M21.
- **Comm:** none directly.
- **Failure conditions:** capacity pressure ⇒ eviction with compression.

### M16 Knowledge Reconciliation (S)
- **Responsibilities:** The 𝓚_i CRDT replica, merge, anti-entropy, conflict detection and classification, class resolvers (including trust-weighted pooling of own-origin Beta counts, private result), escalation, retraction handling (provenance or fault reasons only), resolution history, episode-end compaction into unweighted sealed summaries.
- **Inputs:** incoming records (M19), ω (M11), transform uncertainty (M02/M03).
- **Outputs:** merged 𝓚_i, resolution records, escalations → M21/M12, trust outcomes → M11, per-origin vector-clock gaps → M24 (FR-4 n̂^miss), M10 (peer models).
- **Internal state:** 𝓚_i, vector clock vc_i (vc_i[j] = highest contiguous seq from j), gap buffer per origin, offline outbox, private pooled counts r_i^pool, s_i^pool.
- **Math:** KR-1, KNOWLEDGE_RECONCILIATION §3 tests (no label), HPSM data model (PRIVATE_SHARED_KNOWLEDGE §3).
- **Connections:** M02, M03, M11, M12, M19, M21, M24.
- **Comm:** knowledge channel. Anti-entropy at reconnection.
- **Failure conditions:** unbounded growth ⇒ compaction. Data-association errors.

### M17 Emergent Communication (C)
- **Responsibilities:** Meaning-frequency tracking, invention, encoding (compressed vs. introduction), decoding with contextual prior, naming-game updates.
- **Inputs:** outgoing contents (M19), incoming symbols, echo results, map-region changes (M03).
- **Outputs:** encoded content, decoded meanings with c^int.
- **Internal state:** ς_i, f_i(z), private vocabulary.
- **Math:** EC-1 … EC-3.
- **Connections:** M18, M19, M03.
- **Comm:** reduces bytes.
- **Failure conditions:** decode failure ⇒ repair (M19).

### M18 Language Evolution (C)
- **Responsibilities:** Vocabulary lifecycle (promotion, modification, retirement), version control, drift estimation, adaptive digest synchronisation, historical decoding. Covers D20, D22, D23 and the team-level protocol of D25.
- **Inputs:** usage statistics (M17), DECIDE records (M16), digests (M19).
- **Outputs:** PROMOTE/RETIRE proposals (→ M12), active vocabulary views, Δ̂^sem.
- **Internal state:** versioned entries, semantic history view, protocol version.
- **Math:** VM-1, VM-2, SC-1, SC-2, MOAC §6.
- **Connections:** M12, M13, M16, M17, M19.
- **Comm:** digests (small).
- **Failure conditions:** drift above band ⇒ raised p^sync.

### M19 Communication Reliability (C)
- **Responsibilities:** Message transport abstraction, typed schema, ACK/retransmission, link-quality estimation, echo verification, MOAC profile selection, heartbeat.
- **Inputs:** send lists (M10, M12–M14, M16–M18, M24), radio.
- **Outputs:** delivered messages to the modules, q̂_{ij}, usefulness feedback, current profile h.
- **Internal state:** retransmission queues, q̂, MOAC statistics f̄_h.
- **Math:** CR-1 … CR-3, MO-1.
- **Connections:** all S and C modules, M24.
- **Comm:** owns the channel.
- **Failure conditions:** link down ⇒ offline outbox (M16) and suspicion events (M24).

### M20 Strategy Transfer (S)
- **Responsibilities:** Sender side: usefulness and granularity of transferable learning content (AKT). Receiver side: HAE gates, offline evaluation, trial adoption, adopt/integrate/modify/reject/archive (ASI). Library operations and change detection (ASE).
- **Inputs:** library and replay (M15), learners (M08, M09), ω (M11), diversity gate (M07), received items (M19).
- **Outputs:** learner modifications, trust outcomes (→ M11), transfer candidates (→ M10).
- **Internal state:** trial bookkeeping, probation state, Page–Hinkley statistics.
- **Math:** KT-1, KT-2, SI-1, SI-2, SE-1 … SE-3, BD-5.
- **Connections:** M07, M08, M09, M10, M11, M15.
- **Comm:** g3/g4 transfers.
- **Failure conditions:** bad adoption ⇒ restore.

### M21 Target Verification (S)
- **Responsibilities:** Hypothesis creation and data association (association clusters), belief recomputation, SPRT state machine on Λ_{i,g} (never on λ_{i,g}), verification-need decision, verification task creation, team-status proposals, pivot flags, leave-one-source-out statistics for M11.
- **Inputs:** observations (M01), evidence set (M16), frozen ω (M11), priors (M15), sensor models, thresholds A^SPRT, B^SPRT from the per-robot shares α^rob = α_err/N, β^rob = β_err/N (configuration).
- **Outputs:** verification tasks → M22, team-status proposals → M12, outcomes and Λ_{i,g}^{−j} → M11, events with association-cluster id → M06.
- **Internal state:** λ_{i,g}, Λ_{i,g}, hypothesis table with association clusters, reception order per cluster (for ρ^ind), budgets.
- **Math:** MAV-1 … MAV-7. MAV-8 (offline acceptance test) and MAV-9 (choice of α_err, β_err) are evaluated outside the robot, by M25 and the configuration process.
- **Connections:** M01, M06, M11, M12, M15, M16, M22.
- **Comm:** evidence via M10 / M16.
- **Failure conditions:** miscalibration ⇒ elevated FPR (monitored).

### M22 Task Allocation (A)
- **Responsibilities:** CBBA bundle construction with bids from M09, CBBA consensus on winners (owned here, not in M13), conflict resolution after reconnection.
- **Inputs:** tasks (frontiers M03, verification M21, assistance M24), bids (M09), peer CBBA messages.
- **Outputs:** awarded goal → M23. Allocation conflicts → M14.
- **Internal state:** y_i, winner lists, bundle.
- **Math:** CBBA [Choi2009], RL-4.
- **Connections:** M03, M09, M13, M14, M21, M23, M24.
- **Comm:** CBBA messages each iteration.
- **Failure conditions:** partition ⇒ per-component allocation and later merge.

### M23 Motion Planning (A)
- **Responsibilities:** Path planning and execution to the awarded goal, risk-aware cost (z^risk), accessibility, collision avoidance, safe stop.
- **Inputs:** goal (M22), map (M03), pose (M04), z^risk (M08).
- **Outputs:** velocity commands, goal-reached/aborted events, path length/risk estimates (for M09 features).
- **Internal state:** current path.
- **Math:** none of its own; standard planners (selection in TECHNOLOGY_STACK). Supplies d_j(g), risk_j(g), access_j(g) to MAV-6 and the RL features of RL-1 [PROPOSED trace].
- **Connections:** M03, M04, M08, M09, M22.
- **Comm:** none.
- **Failure conditions:** blocked path ⇒ abort event ⇒ macro-step interrupt.

### M24 Failure Recovery (O)
- **Responsibilities:** φ-accrual suspicion, failure-vs-comm-loss classification, recovery actions (reserve, re-auction, assistance, notify), recovery of returning robots.
- **Inputs:** heartbeats and q̂ (M19) including peers' `heard` lists (relay evidence, never forwarded frames), status (M16), semantic relations (M15).
- **Outputs:** state per peer, FAILURE messages, assistance tasks → M22, meeting trigger F1 → M14.
- **Internal state:** heartbeat statistics, posteriors.
- **Math:** FR-1 … FR-4 (FR-4 reads the vector-clock gap from M16 and κ_type, rel̄_type, Δ̄_type from M10).
- **Connections:** M14, M15, M16, M19, M22.
- **Comm:** core-safety vocabulary only.
- **Failure conditions:** misclassification (measured).

### M25 Monitoring and Evaluation (O)
- **Responsibilities:** Logging of every learned quantity and decision, metric computation (online estimates and offline ground truth in simulation), invariant checks, diagnostics for feedback loops (L1–L6). **Not** part of decision making: decision modules never read its output, so measurement cannot leak into behaviour.
- **Inputs:** read-only taps on all modules, simulator ground truth.
- **Outputs:** logs, metric files.
- **Internal state:** log buffers.
- **Math:** EVALUATION_METRICS definitions, SF-4 (team objective Γ_e, M-COLL), MAV-8 (acceptance test), the pilot statistics behind RW-5 … RW-7 and MAV-9. Logging content: [ERROR_CONFIG_LOGGING](ERROR_CONFIG_LOGGING.md) §4.
- **Connections:** read-only to all.
- **Comm:** none (logs stored locally, collected after runs).
- **Failure conditions:** log overflow ⇒ rotating buffers.

---

## Module Dependency Graph [PROPOSED]

An edge X → Y means that Y reads an output of X (data dependency, taken from the Inputs fields above). Cycles in this graph (for example M11 ⇄ M16, M11 ⇄ M21) are data cycles across steps, not call cycles: within one step the fixed update order SF-3, run by M05, makes evaluation acyclic. M05 (orchestration of all I and S modules) and M25 (read-only taps on all modules) are omitted for readability.

```mermaid
flowchart LR
  M01 --> M02
  M01 --> M21
  M04 --> M02
  M04 --> M06
  M04 --> M12
  M04 --> M16
  M04 --> M23
  M04 --> M24
  M02 --> M03
  M02 --> M16
  M03 --> M09
  M03 --> M16
  M03 --> M17
  M03 --> M21
  M03 --> M22
  M03 --> M23
  M06 --> M07
  M06 --> M08
  M06 --> M09
  M07 --> M08
  M07 --> M20
  M08 --> M09
  M08 --> M10
  M08 --> M20
  M08 --> M23
  M09 --> M15
  M09 --> M20
  M09 --> M22
  M10 --> M19
  M11 --> M03
  M11 --> M12
  M11 --> M15
  M11 --> M16
  M11 --> M20
  M11 --> M21
  M12 --> M13
  M12 --> M19
  M13 --> M16
  M13 --> M19
  M13 --> M22
  M14 --> M12
  M14 --> M19
  M15 --> M09
  M15 --> M10
  M15 --> M20
  M15 --> M21
  M15 --> M24
  M16 --> M06
  M16 --> M10
  M16 --> M11
  M16 --> M12
  M16 --> M13
  M16 --> M14
  M16 --> M15
  M16 --> M18
  M16 --> M21
  M16 --> M24
  M17 --> M18
  M17 --> M19
  M18 --> M12
  M18 --> M17
  M18 --> M19
  M19 --> M10
  M19 --> M11
  M19 --> M12
  M19 --> M14
  M19 --> M16
  M19 --> M17
  M19 --> M20
  M19 --> M22
  M19 --> M24
  M20 --> M08
  M20 --> M09
  M20 --> M10
  M20 --> M11
  M21 --> M06
  M21 --> M10
  M21 --> M11
  M21 --> M12
  M21 --> M14
  M21 --> M22
  M22 --> M09
  M22 --> M14
  M22 --> M23
  M23 --> M09
  M24 --> M14
  M24 --> M19
  M24 --> M22
```

## Traceability: Module → Equation Labels → Requirements [PROPOSED]

Labels are those of [MATHEMATICAL_MODEL_REPORT](../reports/MATHEMATICAL_MODEL_REPORT.md) (83 labels). Requirements are those of [PROJECT_REQUIREMENTS](../PROJECT_REQUIREMENTS.md). REQ-N07 applies to every module and is not repeated per row.

| Module | Equation labels | Requirements |
|---|---|---|
| M01 Perception | MAV-2a, MAV-2b | REQ-F16, REQ-F42 |
| M02 Collaborative SLAM | CS-1 | REQ-F40, REQ-F41 |
| M03 Global Mapping | CS-2, CS-3 | REQ-F40, REQ-F52 |
| M04 Local State Estimation | none (inputs to RW-1 ΔE and FR-2 ev_2) | REQ-F04, REQ-F50 |
| M05 Intelligence Core | SF-1, SF-2, SF-3, II-1 | REQ-F01, REQ-F02, REQ-N01 |
| M06 Adaptive Decision-Making | RW-1 … RW-4, CB-3, HL-1/HL-2 (routing); RW-5 … RW-7 as frozen configuration | REQ-F05 |
| M07 Diversity Regulator | BD-1 … BD-5 | REQ-F06 |
| M08 Contextual Bandit | CB-1 … CB-4, HL-1 | REQ-F03 |
| M09 Reinforcement Learning | RL-1 … RL-5, HL-2 | REQ-F04 |
| M10 Knowledge Sharing | KS-1 … KS-6, KT-2 | REQ-F10, REQ-N03 |
| M11 Trust | TR-1 … TR-7 | REQ-F11, REQ-F12 |
| M12 Negotiation | NC-2 (ballot fields); utility of NEGOTIATION_AND_CONSENSUS §4.1 (unlabelled) | REQ-F21 |
| M13 Consensus | NC-1, NC-2 | REQ-F21, REQ-F22, REQ-N06 |
| M14 Meeting Protocol | MP-1 … MP-3 | REQ-F23 |
| M15 Memory | MM-1, SE-1 (storage), RL-5 (eligibility) | REQ-F07, REQ-F13, REQ-N02 |
| M16 Knowledge Reconciliation | KR-1, HPSM data model (unlabelled) | REQ-F14, REQ-F15, REQ-F16, REQ-F41, REQ-F52 |
| M17 Emergent Communication | EC-1 … EC-3 | REQ-F32 |
| M18 Language Evolution | VM-1, VM-2, SC-1, SC-2 | REQ-F31, REQ-F32, REQ-F33 |
| M19 Communication Reliability | CR-1 … CR-3, MO-1 | REQ-F30, REQ-F31, REQ-F34, REQ-F35, REQ-N03 |
| M20 Strategy Transfer | KT-1, KT-2, SI-1, SI-2, SE-1 … SE-3, BD-5 | REQ-F07, REQ-F17 |
| M21 Target Verification | MAV-1 … MAV-7 | REQ-F42, REQ-F43, REQ-F44 |
| M22 Task Allocation | RL-4 (bids), CBBA [Choi2009] | REQ-F20, REQ-F51 |
| M23 Motion Planning | none (inputs to MAV-6 and RL-1 features) | REQ-F04 |
| M24 Failure Recovery | FR-1 … FR-4 | REQ-F50, REQ-F51 |
| M25 Monitoring and Evaluation | SF-4, MAV-8; pilot statistics for RW-5 … RW-7 and MAV-9 | REQ-N04, REQ-N05 |

**Coverage findings** (2026-11-22):
- Every one of the 83 labels has at least one module home, and every REQ-F and REQ-N requirement has at least one module.
- Labels with **no on-robot runtime home**: RW-5, RW-6, RW-7 and MAV-9 are evaluated once in the calibration process and enter as frozen configuration values; MAV-8 and SF-4 are evaluation-only (M25, offline). This is intended, not a defect.
- Modules with **no own equation**: M04 and M23. They trace to requirements and supply inputs to labelled equations.
- Mechanisms used by modules but **without an equation label**: the negotiation utility Û_i(π) (M12), memory consolidation rules (M15), the KNOWLEDGE_RECONCILIATION §3 class tests (M16), and the MOAC §6 protocol-update rule (M18, M19). Labelling them is a change to the mechanism files, recorded for the model owner.
