# Error Handling, Configuration and Logging

**Status:** [PROPOSED] (architecture layer, no new mathematics). **Requirements:** REQ-N04 (reproducibility from configuration + seed), REQ-N05 (inspectability), REQ-N01/REQ-N02 (bounded compute and memory), REQ-F01 (identical robots). **Modules:** all, with M05 (invariant checks), M19 (message loss), M24 (faults) and M25 (logging). **Related:** [MODULE_SPECIFICATIONS](MODULE_SPECIFICATIONS.md), [SOFTWARE_INTERFACES](../implementation/SOFTWARE_INTERFACES.md), [NOTATION](../mathematical_model/NOTATION.md) §14, [EXPERIMENTAL_DESIGN](../experiments/EXPERIMENTAL_DESIGN.md) §5, [EVALUATION_METRICS](../experiments/EVALUATION_METRICS.md).

This file states *how the architecture reacts* to errors, *where every parameter comes from*, and *what is logged* so that each metric and the MAV-8 acceptance test can be computed. It introduces no equation and no parameter value.

## 1. Principles

1. **Guards live in the mathematics, not in ad-hoc code.** Every numerical guard below is already part of a labelled equation. The architecture only requires that implementations evaluate the equation in the stated form (for example the log-domain form of FR-1).
2. **Missing data is not zero.** A lost message, a lost usefulness report or an unresolved hypothesis is recorded as *missing*, never imputed as 0 or as "false". This mirrors REQ-F43 (Unverified ≠ Rejected).
3. **Fail fast in simulation, degrade safely on hardware.** In simulation an invariant violation aborts the run, because a silently corrupted run would bias the evaluation. On hardware the affected robot logs the violation and performs a safe stop (M23). The hardware policy is refined in the ROS 2 migration phase.
4. **One configuration, frozen per run.** All robots read the same versioned configuration (REQ-F01). Only the robot id, the seed ζ_i and the initial pose differ (II-1).
5. **Logging never influences behaviour.** M25 is write-only from the decision modules' point of view and consumes no randomness (§5).

## 2. Error-Handling Strategy per Failure Class

### 2.1 Numerical failure classes (guards already in the model)

| Failure class | Where | Guard in the model | Architectural requirement |
|---|---|---|---|
| Degenerate heartbeat variance, underflow of the survival function | M24 | FR-1: σ̃_h = max(σ_h, σ_min), log-erfc evaluation | Evaluate φ in the log domain only. A non-finite φ is an invariant violation (§2.3). |
| Zero counts in likelihood tables | M24 | FR-2: Laplace-smoothed tables, empirical prior P̂(fail \| suspected) | Tables are initialised by the smoothing rule, never by zero. |
| Untried communication profile | M19 | MO-1: +∞ bonus when n_{i,h}(ctx) = 0, ties broken by ζ_i | Implement the +∞ bonus as "play every untried profile once first", without infinite arithmetic. |
| Zero-probability selection levels | M07 | BD-1: Laplace smoothing ε_L | The Jensen–Shannon terms of BD-2 are then always finite. |
| Ill-conditioned bandit matrix | M08 | CB-4: A ⪰ λ_A I | A Cholesky or solve failure is an invariant violation. |
| Weight divergence | M09 | RL-3, RL-5, HL-2: clip to [−w_max, w_max] | M25 logs the fraction of clipped updates (diagnostic of mis-scaled rewards). |
| Unbounded VoI scale or regression target | M10 | KS-2: κ_type ∈ [0, κ_max]; KS-6: y_obs clipped by y_max | Clipped values are logged together with their unclipped values (needed for the y_max calibration). |
| Zero reward-term scale | M06 | RW-5: structural mission bound replaces a zero median | Applied once, at calibration time (§3). |
| Undefined redundancy ratio | M06 | RW-4: ρ̂^red keeps its previous value when no cell was observed in W_ρ, ρ̂_{i,0}^red = 0 | No division is evaluated with a zero denominator. |
| Saturated occupancy | M03 | CS-2: per-submap and fused clamps [L_min, L_max] | — |
| Trust at the boundary | M11 | TR-1: (r+1)/(r+s+2) ∈ (0,1); TR-2: forgetting bounds r + s | — |
| Infinite SPRT thresholds | M21 | MAV-3: α^rob, β^rob ∈ (0,1) give finite A^SPRT, B^SPRT | The configuration validator rejects α_err, β_err outside (0,1) (§3.4). |
| Decode failure | M17, M19 | EC-2: ẑ = ∅ when the normaliser is 0 | Treated as a communication error, not a meaning: M19 runs repair (verbose re-send or re-introduction, CR-3 echo). The item is not passed to M11. |

### 2.2 Communication failure classes

| Failure class | Detection | Response (existing mechanism) | What is *not* done |
|---|---|---|---|
| Lost critical message | No delivery ACK within T_ack | Retransmission up to n_retx (CR-1), link-quality update q̂ | No unbounded retries. After n_retx the item goes to the offline outbox. |
| Lost non-critical record | Vector-clock gap at the next summary | Anti-entropy requests the range vc_i[j]+1 … max buffered seq (PRIVATE_SHARED_KNOWLEDGE §3) | No timestamp-based novelty test. |
| Out-of-order or duplicate record | Id already in the G-Set, or seq above vc_i[j] + 1 | Duplicate: idempotent no-op. Out of order: integrate, hold seq in the gap buffer | vc_i[j] never jumps over a gap. |
| Lost usefulness ACK | Report not received | No KS-2 update for that item | The missing report is not treated as y_obs = 0. |
| Lost VOTE or DECIDE | Proposer deadline passes, or voter lock expires (T_lock) | Abort with status quo π_0 (NC-1). Locks are released by T_lock | No DECIDE after the proposer's deadline (NC-2). |
| Partition | φ-accrual suspicion (FR-1), FR-2 classification | Autonomous continuation, offline outbox (K_out), per-component CBBA, reconnection protocol (COMMUNICATION_ARCHITECTURE §6) | No collective decision below quorum (CL-5). |
| Peer crash or reboot | FR-2 posterior, status register | Recovery actions of M24. A rebooted robot stays silent for T_lock before voting (NC-2) | — |

### 2.3 Invariant violations

M05 checks the following invariants at the end of each update pass 𝕌_i (SF-3). In simulation any violation aborts the run (**fail-fast**). The run record is kept with its configuration hash, seed and the violating step, and the run is reported as invalid, never silently dropped.

| Invariant | Source |
|---|---|
| Independence invariants (I1)–(I3): no module writes another robot's private state | INDEPENDENT_INTELLIGENCE, REQ-F02 |
| Each hypothesis is in exactly one of the five states, and Unverified ≠ Rejected | REQ-F42, REQ-F43 |
| SPRT comparisons use Λ_{i,g}, never λ_{i,g} | MAV-7, NOTATION §15 |
| ω, Q^ev, C^ctx, ρ^ind, c^int ∈ [0,1]. Q^ev and ω of an item are not changed after reception | TR-3, TR-5 |
| For target evidence, conf = c^int = 1 inside TR-5 | MULTI_AGENT_VERIFICATION assumption (iii) |
| RETRACT reason ∈ {provenance, fault} | MULTI_AGENT_VERIFICATION assumption (iv) |
| Single-writer keys (own status, own-origin counts, coverage digest) are written only by their origin | PRIVATE_SHARED_KNOWLEDGE §3 |
| vc_i[j] equals the highest contiguous integrated seq from j; vc_i is monotone | PRIVATE_SHARED_KNOWLEDGE §3 |
| At most one YES lock per decision key; YES only under NC-2 | NC-2 |
| DECIDE only with quorum ⌊N/2⌋+1 and before the deadline | NC-1, NC-2 |
| N_conf, N_rej counted at most once per association cluster | RW-1 (HYBRID_REWARD_MODEL event table) |
| α_i ∈ [α_min, α_max]; all clipped quantities inside their clip range | RW-4, RL-3, KS-2 |
| No finite-valued quantity becomes non-finite | all |
| No decision module reads M25 output or simulator ground truth | EVALUATION_METRICS (metric isolation) |

## 3. Configuration Architecture

### 3.1 One versioned configuration

- A run is fully specified by **(configuration version, run seed, scenario id, dependency lock-file hash, container image digest)** (REQ-N04, [REPRODUCIBILITY](../experiments/REPRODUCIBILITY.md) §1). The configuration is a single document with a semantic version and a content hash. It is read once at start-up and is immutable during a run.
- The same document is loaded by every robot. Per-robot entries are limited to robot id, seed ζ_i (derived from the run seed and the robot id) and initial pose (II-1, REQ-F01).
- Parameter groups mirror the rows of [NOTATION](../mathematical_model/NOTATION.md) §14, one group per mechanism file, so each symbol has exactly one configuration home and the configuration cannot redefine a symbol.
- Every entry records its **source class** and, for non-requirement entries, the id of the procedure that produced it (pilot data set, tuning run or derivation step).

### 3.2 Source classes

These classes follow the calibration protocol of [EXPERIMENTAL_DESIGN](../experiments/EXPERIMENTAL_DESIGN.md) §5. No class allows an invented number.

| Class | Meaning | Who may change it |
|---|---|---|
| **R** requirement | Set by the team or the supervisor as a requirement or experimental condition | Only through a DECISION_LOG entry |
| **P** pilot-calibrated | Estimated from pilot or calibration runs that are disjoint from evaluation runs, then frozen | Re-run of the named calibration procedure |
| **T** tuned | Chosen by the equal-budget search on validation maps | Re-run of the tuning procedure |
| **D** derived | Computed from other entries by a labelled equation or a stated rule. Never edited by hand | Recomputed by the configuration validator |

### 3.3 Parameter groups (mapped to NOTATION §14)

The table assigns the source class of the main parameters of each group. Where a mechanism file gives the calibration method, the class follows it. Remaining symbols of a row default to **T**.

| NOTATION §14 row | R | P | T | D |
|---|---|---|---|---|
| SYSTEM_FORMALIZATION, INDEPENDENT_INTELLIGENCE | N, run seed, γ_Γ | — | — | ζ_i (from run seed and id) |
| HYBRID_REWARD_MODEL | priority ranking rank(k), mission bounds for RW-5 | s_k (RW-5, frozen after the pilot with π_ref), r̂_1, π_0, π_1 | α_min, α_max, W_ρ | w_k (RW-6), κ_fp and w_fp (RW-7) |
| CONTEXTUAL_BANDITS | — | — | λ_A, γ_b, η_init | — |
| REINFORCEMENT_LEARNING | U_max (compute budget, REQ-N01) | range_max, risk_max (pilot min–max) | α_q, γ, w_max, ε_min, ε_b | H_MC (tail-bound rule of RL-5), w_0 (from the MAV-6 coefficients) |
| HYBRID_LEARNING_MODEL | — | — | H_corr, B_replay | — |
| BEHAVIORAL_DIVERSITY | — | — | ε_L, W_D, W_P, κ_*, κ_D, Δη_probe, D^lo, D^hi, λ_div | — |
| ADAPTIVE_TRUST | — | σ_ctx^κ, n_0, τ_age | λ_T, w_o, θ_acc | — |
| ADAPTIVE_KNOWLEDGE_SHARING | B (budget, via the profile set) | y_max (high quantile of unclipped ΔR_j^obs) | α_κ, κ_max, W_KS, θ_query | — |
| NEGOTIATION_AND_CONSENSUS | quorum rule | δ_clk (measured clock offset), R_max (rounds quantile) | ε_neg, deadline, L_b | T_lock ≥ deadline + δ_clk |
| ADAPTIVE_MEETING_PROTOCOL | reserve_crit, T_sep | — | T_cool, α_m, ε_m, W_pre, W_post, P_fail | — |
| MEMORY_MODEL, PRIVATE_SHARED_KNOWLEDGE | K_E, K_S, K_P (REQ-N02), K_out | — | ν, a_p, anti-entropy budget fraction | — |
| KNOWLEDGE_RECONCILIATION | τ_temp^prop = ∞ for static target properties | — | a_s, θ_esc, θ_conf, other τ_temp^prop | — |
| EMERGENT_COMMUNICATION, VOCABULARY_MANAGEMENT, SEMANTIC_CONSISTENCY, LANGUAGE_EVOLUTION | 𝒱^core_safe (frozen, CL-1), v_0 | — | θ_inv, θ_use, ς_0, n_min, θ_prom, q, θ_ret, W_ret, p_min^sync, κ_s | — |
| COMMUNICATION_RELIABILITY, MULTI_OBJECTIVE_COMMUNICATION | profile set ℋ, h_0 | — | n_retx, T_ack, β_q, κ_v, q_min, W_c, η_c | — |
| STRATEGY_EVOLUTION, KNOWLEDGE_TRANSFER, ADAPTIVE_STRATEGY_INTEGRATION | a_trial | — | λ_sw, n_sw, δ_PH, λ_PH, T_trial, p_trial, B_blk, T_prob, ρ_b, θ_ctx, θ_nov, c_se, H_use | — |
| MULTI_AGENT_VERIFICATION | α_err, β_err (or the MAV-9 costs C_FP, C_FN, c_obs from which they are chosen), K_ver, T_ver, n_dec and level a (pre-registered) | p_stage, c_LLR, ρ_c, λ_0(g), P_D,j, P_FA,j | κ_EIG, λ_d, λ_r, λ_det | α^rob, β^rob (MAV-3), A^SPRT, B^SPRT, α_W, β_W |
| FAILURE_RECOVERY | — | P̂(fail \| suspected), likelihood tables (calibration runs) | σ_min, T_hold, P_fail | — |
| COLLABORATIVE_SLAM | — | Σ_{Wi}^0 | L_0, L_min, L_max | — |
| PSEUDOCODE / ALGORITHM | T_hb | — | D_G, η_init | — |
| EXPERIMENTAL_DESIGN, EVALUATION_METRICS | E_train, E_test, p_loss, p_fault, L_drop, T_end | — | — | — |

**Row 7a entries in `code/configs/engineering_v0.toml` (P3_BRIEFS §9).** The table lists each entry with its class, its procedure and its source. ENG-0 marks an engineering start value, refused by the validator in an evaluation configuration (§3.4 check 4). No entry carries a new number. Each ENG-0 value repeats an existing ENG-0 value, and the configuration file states which one. Details are in the [row 7a change note](../docs/handoffs/ROW7A_B2_B3_CHANGE_NOTE.md) §2.

| Entry | Symbol | Class | Procedure | Source of the class or value; calibration method |
|---|---|---|---|---|
| `scenario.eval.eps_free`, `scenario.eval.eps_occ` | ε_free, ε_occ | R | DECISION_LOG-107 | [DECISION_LOG](../DECISION_LOG.md) 107 (a). Read by the row 7b calibration of L_free and L_occ, never by a controller |
| `scenario.eval.count3_tolerance` | tolerance of CL-17 count (3) | R | DECISION_LOG-107 | 107 (a): one-sided 95 % Clopper–Pearson upper bound ≤ 0.05 |
| `scenario.alloc.D_round` | D_round | R | DECISION_LOG-107 | 107 (a); CL-17 rule 8 |
| `scenario.alloc.k_0`, `scenario.alloc.k_spacing` | (k_r): k_r = k_0 + r · spacing | R | DECISION_LOG-107 | 107 (a); CL-17 rule 5. The B2 and B3 factories refuse spacing < D_round (rule 8) |
| `scenario.mapping.dl_hit`, `scenario.mapping.dl_miss` | ΔL_hit, ΔL_miss | P | ENG-0 | SOFTWARE_INTERFACES §1.4 (log-likelihood ratios on simulated scans of training-seed maps) |
| `scenario.mapping.l_0` | L_0 | T | ENG-0 | Class from the COLLABORATIVE_SLAM row above; §1.4 method (occupied fraction of training-seed maps) |
| `scenario.mapping.l_min`, `scenario.mapping.l_max` | L_min, L_max | T | ENG-0 | Class from the COLLABORATIVE_SLAM row above; §1.4 method |
| `scenario.mapping.l_free`, `scenario.mapping.l_occ` | L_free, L_occ | P | CAL-LTHR-1@train | §1.4, conditions (i) bounded error rates against ε_free and ε_occ and (ii) the margin condition (R5-125 option A, DECISION_LOG 111), applied on `train`/1 to `train`/10 in the zero-drift regime; current values −0.35 and 0.85, valid only for the ENG-0 ΔL_hit, ΔL_miss ([row 7b note](../docs/handoffs/ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md) §7.4; the L_occ value 0.05 of note §3 is the result of (i) alone and is superseded) |
| `scenario.mapping.q_comm` | q_comm | P | ENG-0 | §1.4. Inert in row 7a, because λ_path = 0 |
| `scenario.mapping.min_frontier` | minimum frontier size | P | ENG-0 | §1.4 |
| `scenario.alloc.d_f` | d_f | P | ENG-0 | CL17_M22_CHECK, "truly matched" (ROLE2) |
| `scenario.b2.beta`, `scenario.b2.discount_radius` | β and the utility-discount radius of [Burgard2005] | T | ENG-0 | Equal tuning budget per baseline (BASELINE_COMPARISONS, fairness rules). B3 uses the same β |

Robot-side view (E15). The B2 and B3 controllers receive `scenario.mapping.*`, `scenario.alloc.*` and `scenario.b2.*`. They also receive `scenario.slam.s_kf` and `scenario.slam.lc_kernel`, which the M02 estimator reads. The simulator's drift and closure-noise entries and `scenario.eval.*` never reach a controller.

### 3.4 Configuration validator

Before any run, a validator (documentation-level rule, implemented in Phase 1) checks:
1. every symbol of NOTATION §14 used by an enabled module has exactly one entry, with a source class;
2. every **D** entry equals its recomputation from its inputs (for example A^SPRT from α_err and N, κ_fp from π_0, π_1, r̂_1 and α_W);
3. domain constraints stated in the mechanism files (for example 0 < α_min ≤ α_max < 1, α_err, β_err ∈ (0,1), T_lock ≥ deadline + δ_clk);
4. no **P** or **T** entry was produced from evaluation runs.

A failed check stops the run before step 0.

## 4. Logging and Monitoring (M25)

### 4.1 Record format

Each log record carries: run id, configuration hash, robot id, simulation time t, macro-step k, module id, record type, payload. Logs are append-only, stored locally on each robot and collected after the run. Ground-truth records come from the simulator tap and are stored in a separate stream that only M25 reads.

**Raw-log bytes (QA finding F-11) [APPROVED] (owner, DECISION_LOG 46).** Specified as written by `monitoring.canonical`, `Monitor.write` and `Monitor.digest`.

- **Files.** A run directory holds `header.json` (one line: the header object), `main.jsonl` and `ground_truth.jsonl` (one record per line, in emission order). A stream without records is an empty file of zero bytes.
- **Line.** Each line is one JSON object (RFC 8259) with no whitespace outside strings: separators `,` and `:`. Keys are sorted at every nesting level by Python string order (Unicode code point), so field order is alphabetical. The envelope order is `config_hash`, `k`, `module`, `payload`, `robot`, `run_id`, `t`, `type`. Object keys that are not strings are converted with `str` before sorting, so `10` sorts before `3`.
- **Scalars.** `true` and `false`. Integers in decimal, NumPy integers included. Floats as Python `repr` of the 64-bit value: the shortest string that reads back to the same double, so `0.1`, `1e-05`, `1e+16`, `1.0` and `-0.0`. A NumPy float32 is widened to float64 first, so 0.1 in float32 is written `0.10000000149011612`. A non-finite float (NaN, ±∞) is written `null`. Tuples and arrays are written as arrays. A value of any other type is refused (`SchemaError`).
- **Strings.** UTF-8, with non-ASCII characters written literally (not `\u` escapes). `"` and `\` are escaped, as are control characters: `\n`, `\r`, `\t`, `\b`, `\f`, and `\u00XX` with lower-case hex for the rest.
- **Time.** No line carries a wall-clock time. The only time fields are simulated seconds (`t`, and `t_send`, `t_arrival` and so on), written as floats by the rule above. The header contains no timestamp.
- **Terminator.** Every line, the last included, ends with one LF (0x0A). There is no byte-order mark. The files are written in text mode, so this holds on platforms whose line separator is LF, which include the reference (Linux) and development (macOS) platforms. Windows is not a supported platform.
- **Digest.** SHA-256 over the bytes of `header.json`, then `main.jsonl`, then the line `--ground-truth--` with its LF, then `ground_truth.jsonl`. It is the digest of the run directory's files with that separator line inserted.
- **Header values (open implementation finding IF-6).** §4.4 item 6 requires the header to record the dependency lock-file hash and the container image digest. The writer emits fixed placeholders, `"lock_hash":"none:unlocked-development-environment"` and `"image_digest":"none"`, so two runs in different environments can have equal headers.

### 4.2 What is logged

| Level | Content | Used by |
|---|---|---|
| Per primitive step | Pose, distance increment, energy increment; current goal and CBBA award; idle flag; reward components of RW-1 and R_i; bytes sent per channel and message type | M-PATH, M-ENERGY, M-COMM, M-TAE (a, b), M-DIV-2, M-COLL |
| Per message | Type, sender, receiver, size, send time, delivery or loss, retransmissions, t^rec, decode result ẑ (or ∅), echo outcome, delivery and usefulness ACKs (used, decision-changed, ΔR_j^obs, clipped and unclipped y_obs) | M-COMM, M-CREL, y_max calibration, KS-2 diagnostics |
| Per received item | (t^rec, t^obs, Q^ev, C^ctx, ω) at reception, route, acceptance or rejection | Trust diagnostics, M-KTE (rejection of faulty-peer items) |
| Per evidence or hypothesis event | LLR_e, ρ_e^ind, Λ_{i,g} and λ_{i,g} after each update, state transitions, association-cluster id, Λ_{i,g}^{−j} and TR-7 outcomes, RETRACT with reason | M-TTD, M-DACC, M-PR, trust trajectory, MAV-9 (E_0N, E_1N: observations until decision) |
| Per collective decision | PROPOSE (key, ballot, last-decided ballot), votes with lock state, DECIDE or abort, rounds, duration | Negotiation abort rate, rounds per decision, R_max calibration, NC-2 invariant |
| Per macro-step | z_{i,k}, φ_{i,k}, G_{i,k}, UCB scores, η_{i,k}, D̂, D*, D_k, α_i, ρ̂^red, w_i norm and clip fraction, delayed corrections applied (HL-1, HL-2), selected MOAC profile h | M-DIV, learning curves, loop diagnostics L1–L6, M-KTE (reward-rate windows) |
| Per transfer | HAE gate results, offline gain, trial statistics, adopt / blend / reject / restore | M-KTE |
| Per failure event | φ_{ij}, FR-2 posterior, classification, recovery actions, reallocation completion | M-FRT |
| Per meeting | Trigger, features f, duration, outcome label | Meeting count and duration, ω_m diagnostics |
| Periodic snapshot (period set in the logging group of the configuration) | Fused map of each robot, lexicon of each robot, q̂_{ij}, library size | M-COV, M-MAPC, M-SEM, lexicon statistics |
| Per episode | Episode totals X_k^{(e)} of every RW-1 term, Γ_e (SF-4), final state of every hypothesis, compute time per macro-step | RW-5 (pilot episodes), M-COLL, profiling |
| Ground truth (simulator tap) | Target and decoy placement, hypothesis-to-object linkage, fault onset, reachable cells, true meanings of sent symbols, true redundancy ρ^red | M-COV, M-DACC, M-PR, M-FPR, M-FRR, M-FRT, M-SEM, M-TAE (d) |

**Phase 1 record schemas (QA finding F-8) [APPROVED] (owner, DECISION_LOG 45).** These are the record types the Phase 1 code writes (`monitoring.RECORD_SCHEMAS`, `GT_SCHEMAS`, the `run` module, the `simulator` and the B1 baseline). Field names come from `monitoring.FIELD_REGISTRY`. The writer rejects a payload whose key set differs from its schema, and it checks no type or value range. Validating the meaning of a record against the public surface is QA finding F-17, which stays open.

- **Envelope** (every record): `run_id` (string), `config_hash` (string, hex), `robot` (integer robot id, or −1 = SYSTEM for records of no robot), `t` (simulated seconds), `k` (integer step), `module` (`B1`, `B2`, `B3`, `M25` or `SIM`), `type`, `payload`. A robot-side record carries the t and k of the observation the controller acted on. A ground-truth record carries the t and k at the end of the simulator call that emitted it: 0 and 0 for `reset`, otherwise the new step. A transmission sent at step k therefore carries k + 1, with its own send time in `t_send`.
- **Main stream:**

  | Type | Emitted | Fields (type, unit) |
  |---|---|---|
  | `step` | B1, robot i: once per control step in which i's estimate says alive | `x`, `y` (float, m), `theta` (float, rad): the robot's *estimated* pose. `battery` (float, estimated). `alive` (bool). `goal` ([row, col] of the path's end, or null). `idle` (bool, true iff no path). `bytes_sent` (int, bytes: the sum of the wire sizes of the messages queued in this step). `bytes_by_type` (object: `"channel/MTYPE"` → int bytes) |
  | `detection` | B1, robot i: one per camera detection in the observation, in detection order | `det_index` (int, index within the observation). `hyp` (int, robot-local hypothesis id). `scores` (4 floats: det, plate, app, trk). `llr` (float, LLR_e of MAV-2a with c_LLR). `Lambda_ig` (float). In B1 it equals `llr` of this one detection and is not cumulative (single-detection rule, BASELINE_COMPARISONS B1). `state` (`Detected` or `Confirmed`, after this detection; never reverts). `viewpoint_bin` ([range bin, bearing bin], int) |
  | `map_merge` | B1, robot i: one per delivered map message, logged in the step i processes it, alive or not | `sender` (int robot id). `cells_changed` (int, cells whose planning view changed) |
  | `episode` | M25, SYSTEM: once, after the last step | `coverage` (float in [0, 1]: reachable cells known free in the union of the robots' maps, over reachable cells). `n_confirmed` (int, distinct (robot, hypothesis) pairs ever logged Confirmed). `n_confirmed_real`, `n_confirmed_decoy` (int, distinct objects linked to the first Confirmed detection of such a pair). `n_real`, `n_decoy` (int, objects placed). `distance_total` (float, m), `energy_total` (float): sums over `pose` records. `msgs_sent` (int, `transmission` records, one per (message, receiver) attempt). `msgs_delivered`, `msgs_dropped_receiver_dead` (int, `delivery` records by outcome) |
  | `cbba_round` | M25, SYSTEM: B3 only, once per CL-17 round r, written after the round's last exchange k_{r+1} (the flag covers all of (k_r, k_{r+1}]), and once more after the episode's last step for the round it cuts off. Convergence is CL-17 rule 8 as amended ([DECISION_LOG](../DECISION_LOG.md) 109): the first exchange x ≤ D_round after whose merges the live replicas, restricted to the comparison key set, are identical; `awards` and `count2` are taken there, or at exchange D_round if there is no such x. Exchange x is step k_r + x; at k_{r+1} the round check runs after the merges and before `set_tasks` (107 (b)) | `round` (int, r). `converged` (bool: a convergence exchange exists). `exchanges` (int x, or null). `awards` (one entry per live robot: [robot, o, f, c_x, c_y] of its frontier award, centroid in F_W as frozen at k_r, or null). `count2` (int, CL-17 integration count (2): pairs of held awards of different robots within d_f). `flagged` (bool: an alive change of any robot, or a rule 7 filter active on a round-r replica, at any exchange). `writer_connected` (bool: every live robot with a non-empty own frontier set reaches every live robot through round-r deliveries in (k_r, k_r + D_round]. The content-bidder clause of amendment E is not evaluated, because B3 auctions no content tasks; it is added at P4). `truncated` (bool: the episode ended before k_{r+1}). `self_check` (bool: the agreed replicas stayed agreed to k_{r+1}, C.2; null if flagged or not converged). `digests` (per exchange x = 1, 2, ...: a list of [robot, digest], the first 16 hex digits of SHA-256 over the sorted canonical JSON rows of the live robot's restricted table) |
  | `episode_map` | M25, SYSTEM: B2 and B3, once, after `episode` | `mapc_a` (float, M-MAPC (a): for each robot, the share of the cells its fused map classes occupied or free whose class agrees with ground-truth occupancy, compared cell by cell in the robot's believed F_W, then averaged over robots; null if no robot classes a cell). `cap_exit_steps` (int: robot-steps at which the last CS-1 solve reports converged = false. That covers the iteration cap, the active-set pass cap, the cycle exit and a non-finite step (M02-2), so 0 means that no cap exit occurred). `map_bytes_mean`, `map_bytes_max` (float, int: map-channel bytes sent by all robots in one step, the mean and the maximum over steps (R5-99)) |

  B2 and B3 write the `step` and `detection` records of B1 under their own module ids (`B2`, `B3`). They write no `map_merge` record. Their map is the M02 + M03 operator, which reports no per-merge cell count. The fields above are registered by `swarmsim.run` (shortcut: `monitoring.py` was outside the row 7a brief).

- **Ground-truth stream** (module `SIM`):

  | Type | Simulator event | Fields (type, unit) |
  |---|---|---|
  | `placement` | `reset`: one per placed object, robot −1, in object order | `object_id` (int). `is_real` (bool). `cell` ([row, col]). `x`, `y` (float, m). `region` (string). `attributes` ([colour, plate prefix], int) |
  | `reachable` | `reset`: once, robot −1 | `n_cells` (int). `cells_sha256` (hex SHA-256 of the UTF-8 bytes of Python `repr` of the row-major list of (row, col) integer tuples, e.g. `[(0, 1), (0, 2)]`) |
  | `pose` | each step: one per robot, after motion | true `x`, `y` (m), `theta` (rad). `dist` (float, m, this step). `energy` (float, ΔE of this step). `battery` (float). `alive`, `mobile`, `collided` (bool) |
  | `transmission` | each step: one per (message, receiver) attempt, robot = sender | `msg_type` (string). `sender`, `receiver` (int). `seq` (int, sender sequence number). `size` (int, bytes). `t_send` (float, s). `channel_ok` (bool, accepted by the q·ℓ draw). `reason` (`ok`, `no_link` or `lost`). `t_arrival` (float, s, or null if not accepted). `q` (float, q_ji). `round` (int, present only for a CBBA message: its CBBA round tag, R5-118) |
  | `delivery` | arrival of an accepted message, robot = sender | `msg_type`, `sender`, `receiver`, `seq`. `t_arrival` (float, s). `outcome` (`delivered` or `receiver_dead`). `round` (int, present only for a CBBA message: its CBBA round tag) |
  | `detection_link` | each observation: one per detection, robot = observer | `det_index` (int; joins the `detection` record of the same robot and k). `object_id` (int). `is_real` (bool). `view_quality` (float, true v(r, b)) |
  | `fault_onset` | first step at which a fault is active, robot −1 | `kind`, `robots`, `groups`, `t_start`, `t_end` (null if permanent), `mode`, `sensor`, `extra_loss`: the fault entry of TESTING_STRATEGY §4. Fields the kind does not use take the parser defaults: `[]` for `robots` and `groups`, `""` for `mode` and `sensor`, 0.0 for `extra_loss` |
  | `graph` | each step: once, robot −1 | `edges` (sorted list of [i, j], i < j, with ℓ_ij = 1) |

### 4.3 Records for the MAV-8 acceptance test

For every placed decoy g ∈ 𝒟^dec, M25 stores one row: episode id, decoy id, FP_g (1 iff some hypothesis linked to g ever reached team status Confirmed, taken from the DECIDE G-Set and the ground-truth linkage), and the time of that DECIDE. The episode id gives m̄ and the intra-episode correlation for D_eff and the clusters for U_boot. The same row layout for placed real targets (ever team-Rejected) gives M-FRR against β_W. Pilot runs additionally store r̂_1, π_0 and π_1 for RW-7. These rows are written only from ground truth and DECIDE records, so the test cannot be influenced by any learner.

### 4.4 Determinism requirements

1. Each robot and the simulator use separate random streams derived from the run seed. Each module that needs randomness has its own sub-stream, so that enabling or disabling a module or a log level does not shift the draws of the others.
2. M25 consumes no randomness and performs no blocking operation inside the control loop.
3. Decisions use simulation time only, never wall-clock time.
4. Every fold over a set (G-Set folds, DECIDE fold, knapsack candidates, CBBA ties, profile ties in MO-1) iterates in a fixed order: sorted by record id, ballot or robot id.
5. Message delivery, delay and loss are decided by the simulator's network stream, so the delivery order is reproducible.
6. The run header records configuration hash, code version, dependency lock-file hash, container image digest, seed and scenario id. **Acceptance check:** two runs with the same header produce identical log hashes (REQ-N04). Floating-point determinism is required only on the same build and platform.

## 5. Limitations

- Fail-fast aborts can bias the evaluation if violations correlate with difficult scenarios. The abort rate per condition is therefore reported with the results.
- Per-message and per-item logging is heavy. If it measurably slows the simulation, per-message records may be sampled, except for the MAV-8 rows and all ACK and DECIDE records, which are always complete.
- The hardware safe-stop policy is stated only in principle here.
