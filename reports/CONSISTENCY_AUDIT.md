# Final Scientific Quality Audit

**Date:** 2026-11-18 · **Scope:** the whole repository · **Method:** (a) automated checks (links, forbidden terms, diagram syntax), (b) manual review of every mathematical file against NOTATION and INTEGRATED_MODEL, (c) review of the ten interaction pairs named in the project directive.

## 1. Automated Checks

| Check | Result |
|---|---|
| Relative Markdown links resolve | All resolve after the report files were created. The only broken links found pointed to report files not yet written at check time. |
| ACO / pheromone terms appear only in allowed contexts (constraints, predecessor assessment, related work, baseline B5, audit/test checklists) | Pass. Occurrences are confined to DESIGN_DECISIONS, PROJECT_REQUIREMENTS, README, DECISION_LOG, RESEARCH_PROGRESS_LOG, research/PREDECESSOR_ACO_ASSESSMENT, research/RELATED_WORK_COMPARISON, experiments/BASELINE_COMPARISONS, INTEGRATED_MODEL §5 (negative check), TESTING_STRATEGY (invariant 9), RISK_REGISTER (R13). |
| Mermaid syntax hazards (semicolons inside sequence messages break parsing) | 12 occurrences found and fixed |
| No implementation code | Pass. Only equations, pseudocode, Mermaid and interface tables. |

## 2. Defects Found and Fixed During the Audit

| # | Defect class | Finding | Fix |
|---|---|---|---|
| A1 | Contradictory equations | TR-6 was written as an *incremental* belief update, while MAV-1 *recomputes* beliefs over unique evidence. Applied incrementally, TR-6 would double count relayed evidence. | TR-6 restated as a per-evidence contribution inside the MAV-1 recomputation |
| A2 | Duplicate module responsibility | M13 (consensus) was described as providing CBBA consensus, which M22 (allocation) also owned | CBBA consensus assigned solely to M22. M13 handles quorum decisions only. |
| A3 | Unbounded parameter | κ_type in KS-2 had only a lower bound | Upper clip κ_max added |
| A4 | Unjustified assumption behind a convergence citation | CBBA convergence [Choi2009] assumes fixed bids, but our bids change with learning | Bid-freezing rule per allocation round (TASK_ALLOCATION §3, PSEUDOCODE) |
| A5 | Communication bottleneck | Anti-entropy after a long partition could exceed the window budget and starve normal traffic | Prioritised streaming over windows with a budget fraction (PRIVATE_SHARED_KNOWLEDGE §5) |
| A6 | Undefined variables | T_hb, D_G, w_0, η_init, κ_max were used but not defined | Added to NOTATION §14 |
| A7 | Malformed equation text | Page–Hinkley statement in STRATEGY_EVOLUTION was garbled | Rewritten (SE-2) |
| A8 | Notation drift | NOTATION listed per-strategy weights w_{i,z}, while REINFORCEMENT_LEARNING used shared w_i | NOTATION updated; per-strategy weights marked as an extension |

## 3. Interaction Review (required pairs)

| Pair | Potential conflict | How the design resolves it | Residual risk |
|---|---|---|---|
| Independent vs. collective learning | Sharing could override independent learning | Receiver-only adoption (HAE gates H1–H6). Invariants (I1)–(I3). | Low |
| Behavioural diversity vs. coordination | Diverse behaviour could cause conflicts | CBBA keeps allocation conflict-free regardless of strategy. Diversity acts on *how* robots value tasks, not on *who* takes them. | Low |
| Adaptive trust vs. knowledge sharing | Senders might withhold from low-trust peers, causing isolation | Trust is receiver-side only. Senders filter by value, not by trust. | Low |
| Emergent communication vs. semantic consistency | Free invention causes drift | Grounded introductions, versioning, digests, frozen safety core (CL-1) | Medium. Drift during long partitions is measured (M-SEM). |
| Private memory vs. shared knowledge | Shared repository could leak or overwrite private state | Evidence is shared and beliefs are private. Private stores have no replication path. | Low |
| Strategy evolution vs. continual learning | Replacement and adoption could cause forgetting | Snapshot library + rehearsal + restore. EWC-style extension. | Medium. Linear EWC adaptation is a hypothesis. |
| Negotiation vs. autonomous decision-making | Collective decisions could micromanage | Collective scope limited to shared facts and conventions (DECISION_MAKING §2) | Low |
| Communication efficiency vs. accuracy | Compression increases decode errors | MOAC profiles, echo verification CR-3, non-inferiority test H5 | Medium |
| Adaptive meetings vs. communication cost | Meeting storms | MP-3 cost-benefit, cooldown, quorum | Low |
| Collaborative SLAM vs. knowledge reconciliation | Loop closures move positions and create false spatial conflicts | Anchored positions (CS-3) re-derive automatically. The spatial test defers to SLAM when transform uncertainty dominates. | Medium. Data-association errors remain. |

## 4. Checklist of Defect Classes

| Class | Status |
|---|---|
| Contradictory equations | A1 fixed. No others found. |
| Undefined variables | A6 fixed. Every symbol in the math files is listed in NOTATION. A symbol-level automated cross-check is recommended once the notation is final (Tier-2). |
| Circular dependencies | None within a step (INTEGRATED_MODEL §2). Cross-step loops L1–L6 are identified and bounded. |
| Unjustified assumptions | Listed explicitly: AS-1 … AS-6, the naive-Bayes assumptions in MAV-2a and FR-2, factorisation in CL-9. A4 fixed. |
| Duplicate module responsibilities | A2 fixed |
| Missing interfaces | Interfaces exist for map, knowledge, learner, trust, comm, lexicon, verification, allocation and simulator. Perception-calibration data format is to be fixed in Phase 8. |
| Unbounded parameters | A3 fixed. All other adaptive quantities are clipped or naturally bounded. |
| Computational bottlenecks | Ray-casting for information gain (mitigated by U_max and vectorisation). SLAM framework load (Phase 11). |
| Communication bottlenecks | Map channel volume, reconnection bursts (A5) |
| Unproven convergence claims | None claimed for learning. Claims for CBBA (with A4), CRDT convergence and quorum safety are argued from cited results or simple arguments, and are verified by property tests. |
| Unresolved synchronisation problems | Asynchronous macro-steps across robots are by design. Compaction vs. late evidence is open (Q-K2). Delayed reward correction horizon H_corr is a parameter. |

## 5. Items Needing Citation Verification Before Final Submission

Page–Hinkley test; rank-order-centroid weights (Q-R3). **Resolved 2026-11-22** (see §7): [Page1954], [Hinkley1971], [Barron1992], [BarronBarrett1996], [Hatefi2023].

## 6. Conclusion of the Audit

No blocking inconsistency remains. Tier-1 items in [OPEN_RESEARCH_QUESTIONS](../project_management/OPEN_RESEARCH_QUESTIONS.md) require supervisor decisions, not further design work.

## 7. Re-audit of 2026-11-22 (Phase P0a)

**Scope:** symbol-level notation cross-check (recommended in §4) and equation-label check over `mathematical_model/` and `algorithm/`. **Method:** an independent read-only audit agent used scripted extraction plus line-by-line reading, and the orchestrator re-read every finding before fixing it. `architecture/`, `experiments/` and `implementation/` were not scanned for symbols.

**Equation labels:** 69 labels are defined. None is defined twice, and all 69 are in MATHEMATICAL_MODEL_REPORT.

| # | Defect class | Finding | Fix |
|---|---|---|---|
| A9 | Undefined label | `MAV-2` was cited, but only MAV-2a and MAV-2b exist (KNOWLEDGE_RECONCILIATION) | Changed to MAV-2a/b, or to MAV-2b for the independence discount |
| A10 | Contradictory definitions | The bandit macro-step reward was a discounted sum in HYBRID_REWARD_MODEL §4 but an undiscounted rate in CB-3 | HYBRID_REWARD_MODEL now refers to CB-3. CB-3 is the defining equation and is unchanged. |
| A11 | Notation drift | NOTATION's ξ_{i,t} lacked x_{i,t} (SF); its episodic record ε disagreed with MEMORY_MODEL; INDEPENDENT_INTELLIGENCE used w_{i,z} for the shared w_i; NOTATION's band D_k^lo/D_k^hi differed from the constant D^lo/D^hi used in the files | NOTATION and INDEPENDENT_INTELLIGENCE aligned with the defining files |
| A12 | Symbol collisions | 𝒳 (conflict classes vs. candidate items); z (strategy vs. meaning); g (target vs. granularity); e (episode vs. evidence); c (action, cluster, map cell); q, φ, ε, ℓ, T overloads | Conflict classes renamed 𝒳^conf (used only in NOTATION). The other overloads are listed with their scope in NOTATION §15. Full renaming is deferred to Q-N1. |
| A13 | Inconsistent spellings | Failure posterior P(F_j \| evidence) vs. P(H_fail \| ev); t_last vs. t_last_meet; Ĝ_off vs. Ĝ_gain^off; T^{W,F_i} vs. T^{Wi}; FR-3 used the macro-step index k for the helper robot; MO-1 used an undefined index c | Unified on the forms in the defining equations (FR-2, MP-3, SI-1, T^{Wi}). FR-3 now writes d_i(j), risk_i(j); MO-1 writes h_i. |
| A14 | Undefined symbols | 𝒢𝓇, G_t, E_t, s^env/s^rob/s^net, o^sense, μ_{j→i}, UCB_{i,k}, t_k, E_π, E_obj, v_0, ℓ_0, ω_ε, φ̄_x, φ̄_j, Ḡ_{k′}, Ḡ_trial, Ḡ_own, G_ε^target, ψ_ε, t_last_meet, T^{Wi}, x_node, n_c, evidence index e | Added to NOTATION §12 and §14. ω_ε was used only in the pseudocode, so its definition is marked [PROPOSED]. |

None of these fixes changes an approved decision (D1–D29) or a clarification (CL-1–CL-9).

## 8. Closure Audit of 2026-11-22 (Phase P0a closure)

**Scope:** symbol audit of `architecture/`, `experiments/` and `implementation/` (17 files), which §7 did not cover. Regression of A1–A14 over the whole repository. A spot check of `reports/` for stale notation. **Method:** an independent read-only audit agent read every line of the 17 files. The orchestrator re-read each cited line before any fix, applied only local single-occurrence edits (no global renaming), and re-ran the automated validator ([tools/doccheck.py](../tools/doccheck.py), CL-10).

### 8.1 New Findings

| # | Class | Finding | Resolution |
|---|---|---|---|
| A15 | Undefined symbols | T_end (EVALUATION_METRICS, STATISTICAL_ANALYSIS); o_e (MODULE_SPECIFICATIONS); E_train, E_test, p_loss, p_fault (EXPERIMENTAL_DESIGN, ADAPTIVE_TRUST); per-dimension profile p_{i,k}^d(ℓ) (BD-1) not in NOTATION | Added to NOTATION §14 (new EXPERIMENTAL_DESIGN and EVALUATION_METRICS rows) |
| A16 | Inconsistent spellings | Λ_priv → 𝒱_i^priv; v_sender → v_i; T_ij (a transform, but a subscripted T is trust) → T^ij; ρ_ind → ρ^ind; c_int → c^int; bare κ for κ_type; bare α for α_i; p_i^d → p_{i,k}^d; A_{z^d}, b_{z^d} → A_{i,z^d}, b_{i,z^d}; blend ρ → ρ_b; T_{ij}^{target} → T_{ij}^{target-evidence}; bare SPRT thresholds A, B → A^SPRT, B^SPRT (also in MAV §5–§6 and the MAV-4 catalogue row); informal ε field lists in INTEGRATED_MODEL and REINFORCEMENT_LEARNING | Aligned locally to the defining equation; every edit is a single exact occurrence |
| A17 | Ambiguous symbols | H1–H6 (adoption gates) vs. H1–H7 (hypotheses); c as a policy-component argument; α = 0.05 as significance level; L as dropout length; bare φ for φ-accrual suspicion; NOTATION §3 described q_{ij,t} as an estimate although the files use q̂_{ij,t}; loop names L1–L6 vs. language invariants (L1)–(L4) | Local fixes: "HAE gates H1–H4/H6", `component`, "significance level 0.05", L_drop, φ_{ij}; NOTATION now separates q_{ij,t} (true) from q̂_{ij,t} (estimate, CR-1); the H/L/SPRT conventions are added to §15 |

**Not changed (documented instead):** the library entry ℓ in STRATEGY_EVOLUTION keeps the robot-free A_{z^d}, b_{z^d}, because a library entry can originate from a peer. The §15 overloads stay deferred to Q-N1.

### 8.2 Regression Against Earlier Findings

| Earlier findings | Regression result (2026-11-22) |
|---|---|
| A1–A8 (§2) | Still resolved. No contradiction re-introduced; the validator passes. |
| A9–A14 (§7) | Still resolved. A whole-repository search for the stale forms (`MAV-2` without suffix, P(F_j …), t_last, Ĝ_off, T^{W,F_i}, w_{i,z} = w_0, D_k^lo/hi, discounted bandit reward, h_{i,c}, d_k(j), 𝒳 = {…}) finds them only in this audit's own quotations. One residue of A11, informal ε field lists, was found and fixed (A16). |
| Q-R3 citations | Still resolved. Hatefi2023 is upgraded to **V** after the orchestrator verified it directly (publisher metadata, Crossref, open-access full text). Barron1992 and BarronBarrett1996 remain **V-partial**, because the closed-access originals have not been inspected. |

### 8.3 Validator Result After the Fixes

`python3 tools/doccheck.py` checks 79 Markdown files, 57 reference keys, 69 defined labels and 69 catalogue labels. All ten checks pass (exit 0). A mutation test on a throw-away copy confirmed that each check detects its defect ([tools/README](../tools/README.md)).

### 8.4 Readiness Gaps Found (not notation)

- **G-1:** the conversion from the RW-1 priority ordering to numerical weights is unspecified. **G-2:** the Phase 8 FPR acceptance tolerance is unspecified. Both are in [T1_DECISION_BRIEF](T1_DECISION_BRIEF.md).
- The supervisor PDFs (`reports/*.pdf`, generated 2026-11-18) predate the Markdown edits of 2026-11-22 and must be regenerated before sending.

## 9. Mathematical Verification of 2026-11-22 (two independent rounds)

**Scope:** the mathematics itself (units, domains, numerical stability, cross-equation consistency, correct use of cited results), not the notation, plus the new G-1 and G-2 resolutions.

**Method:**
- Round 1: an independent verification agent reviewed every mechanism file (read-only).
- The orchestrator re-read all four CRITICAL findings before any change.
- Fixes were made by two agents with disjoint file ownership. The orchestrator owned HYBRID_REWARD_MODEL, MULTI_AGENT_VERIFICATION, NOTATION and the reports.
- Round 2: a second independent verification agent re-checked every changed equation and recomputed the sample-size table.
- The orchestrator re-derived RW-6/RW-7, re-ran the sample-size search after the Bonferroni change, and re-ran the validator.

### 9.1 Round 1 (A18): 44 findings: 4 CRITICAL, 24 MAJOR, 16 MINOR

| Severity | Findings (numbering of the round-1 report) | Resolution |
|---|---|---|
| CRITICAL | #1 BD-3 target could never move; #2 BD-4 likely wrong sign (between- vs. within-robot spread); #3 RL-4 per-robot bid shift broke CBBA comparability; #4 MP-1/MP-3 compared a rate with a total | BD-3 direction memory; BD-4 online sign estimate with probe [HYPOTHESIS]; common shift bid⁺ = Q + w_max d_q + ε_b; MP-1 as a total over W_post·N_reach |
| MAJOR | #5–#8, #12 unit mismatches (KT-1, SI-1 vs. BD-5, KS-1 sign, KS-2, FR-3); #9–#11 domain guards (MO-1, FR-1, FR-2); #13 SPRT guarantee misstated; #14 KR threshold; #15 pivot definition; #16 re-confirmation loophole; #17 double time decay; #18 trust self-confirmation; #19 CS-2 without ω; #20 rumour amplification; #21 private ω in shared compaction; #22 vector-clock loss; #23 unsafe concurrent votes; #24 off-policy replay; #25 delayed correction credited to the wrong arm; #26 MAV-6 vs. RL features; #27 RW-4 division by zero; #28 EC-2 0/0 | All fixed locally: KS-5, KS-6, FR-4, TR-7, NC-2, RL-5, HL-1, HL-2 and MAV-7 added; equations corrected in place |
| MINOR | #29–#44, itemised below so that each can have a regression test | Fixed (#42 was already present) |

**Round-1 MINOR findings, itemised** (recorded 2026-11-22 from the round-1 report, so that TEST_PLAN can give each a regression row):

| # | Location | Finding | Fix applied |
|---|---|---|---|
| 29 | SC-1 | Undefined when the shared vocabulary is empty | Δ^sem = 0 |
| 30 | CB-4 | Positive-definiteness bound stated loosely; complexity understated (the discounted update is not rank-1) | A ⪰ λ_A I by induction; O(d_b³) per macro-step |
| 31 | RW-1 with CB-3 | The constant time cost has no effect on the rate-based bandit | Noted in CONTEXTUAL_BANDITS |
| 32 | CB-4 | Discounting shrinks unchosen θ̂ to 0, which looks optimistic when rewards are negative | Centring on Ḡ^b |
| 33 | MAV-5 | 0/0 when P(pos) ∈ {0,1} | Convention 0·H_b = 0 |
| 34 | RL and CB features | Battery margin can be negative; the slope sign is outside [0,1] | Clipped; mapped to {0, ½, 1} |
| 35 | MO §4 | ROC weight symbol clashed with the risk price λ_r; partial orders unspecified | λ_r^ROC; ties share the mean weight |
| 36 | MO f_cost | Can be negative; online values can fall outside the pilot range | Clipped to [0,1] |
| 37 | SE-2 | No reset after an alarm or a Replace | Reset of g and the running mean |
| 38 | SYSTEM_FORMALIZATION | Alignment claim overstated for the episode-level Γ | Restricted to the per-step R^col |
| 39 | TR-4 | "Mahalanobis uncertainty" is not a distance | d_ctx = √tr(J Σ_T J^⊤) |
| 40 | KS-1 | Entropy written on log-odds | H_b(σ(λ)) |
| 41 | KS-4 | One κ_query for topics with mixed units | κ_query per topic type |
| 42 | RL-4 / CBBA | Bid freezing per round | Already present; cross-referenced |
| 43 | SI-2 | Interleaved A/B samples are autocorrelated | Welch test on block means |
| 44 | EC-3 | δ_+^eff can be negative; "adds or reinforces" undefined | Clipped at 0; ς ← max(ς, ς_0) |

### 9.2 Round 2 (A19): 0 CRITICAL, 6 MAJOR, 11 MINOR

| # | Finding | Resolution |
|---|---|---|
| 1 | RW-7 used a posterior bound that ignores λ_0 and the trust weights | Replaced by a frequentist bound: κ_fp = 1 + π_1 r̂_1/(π_0 α_W) |
| 2 | Netting reversals double-charged false confirmations and punished honest contradiction | First-confirmation counting per association cluster; N_fp charged once, to the confirmation's pivots |
| 3 | The SPRT bound's assumptions were violated by construction (conf in ω, decay, value-based RETRACT, ρ order) | conf ≡ 1 for target evidence; RETRACT only for provenance or fault reasons; ρ ordered by reception; bound claimed for static properties only |
| 4 | Union over proposers contradicted the test against α_W | Bonferroni shares α_err/N, β_err/N in MAV-3; α_W redefined; sample-size table recomputed |
| 5 | FR-4 units | Δ̄_type factor added |
| 6 | MP-2 sign inversion when r̄_R < 0 | Opportunity cost max(0, r̄_R − r̄_R^pause) |
| 7–17 | Shared scale s_tgt; split-hypothesis loophole; BD index edge cases; NC lock release; HL-1 approximation; KS-6 censoring; CS-2 per-submap clamp; σ_ctx per class; compaction timing; pseudocode reversal branch; symbol collisions | All fixed; the collisions Λ_i vs. Λ_{i,g} and the design effect are documented in NOTATION §15 or renamed (D_eff, n_dec) |

**Residual (not defects, stated as limitations):**
- BD-4's sign estimate and RL-5's behaviour-policy bias are [HYPOTHESIS], tested in pilots (AB5, AB1).
- NC-2 safety assumes bounded clock offset and persistent locks.
- The SPRT bound for moving targets is a hypothesis.
- No convergence claim is made for the coupled learners (CL-3).

### 9.3 Validator After Both Rounds

`python3 tools/doccheck.py`: 79 files, 67 reference keys, 83 labels defined and catalogued. All ten checks pass.

## 10. Pre-Implementation Preparation Review (2026-11-22/23)

**Scope:** the architecture, environment, ROS 2, test, pilot and phase-readiness deliverables. Independent reviewer: Agent G (read-only). The planning agent reported 11 cross-document inconsistencies.

| Source | Findings | Resolution |
|---|---|---|
| Planning agent (PHASE_READINESS §5) | 11 sequencing and ownership inconsistencies, e.g. P8 dependency, minimal M21 needed in P5, owner of M22, bit-identity scope | All resolved by orchestrator planning decisions (PHASE_READINESS §5; DECISION_LOG 21). No mathematics changed. |
| Agent G | 0 blocking, 6 major, 10 minor | All fixed by the owning agents, using shared field names fixed by the orchestrator. |
| Major findings | (1) TR-3/TR-5 inputs missing outside EVIDENCE; (2) failure evidence not carried by HEARTBEAT; (3) frame counter conflated with msg_id; (4) lockstep replay not bit-identical across builds; (5) P-6 pass rule would fail correct code; (6) pilots not scheduled in the roadmap | (1) `t_obs`, `n_obs` on all records, `ctx_mean` on strategy TRANSFER. (2) HEARTBEAT `heard`, `current_goal`; frames never re-sent; FAILURE_RECOVERY updated. (3) `frame_seq` vs. `msg_id = (sender, msg_seq)`. (4) Reference run inside the Phase 11 image. (5) Lower-bound direction rule with a negative control. (6) Pilots added to the P4/P8 tasks and gates; provisional reward weights before P8. |
| Orchestrator checks | KS-6 clip contradiction and window truncation; a P-6 R_MC value recomputed and found inconsistent | KS-6 fixed. R_MC corrected by the owning agent (stable-n definition) and matched the orchestrator's independent value (492 first, 588 stable for the 0.05/0.10 row). |

Kilted Kaiju end of life: the official sources disagree (REP 2000: November 2026; distributions table: December 2026). Both are recorded. The choice is unaffected.

## 11. Phase 1 Self-Audit and Corrections (2026-11-28)

This audit was a review of the agent's own implementation. It is **not** independent QA. Details are in [P1_ENGINEERING_DECISIONS](../implementation/P1_ENGINEERING_DECISIONS.md) and DECISION_LOG 25.

| ID | Defect | Fix | Regression test |
|---|---|---|---|
| E1 | Ground truth recorded `delivered` for messages dropped because the receiver died | `delivery` record with its outcome; metrics counted from it | `test_e1_*` |
| E2 | Controllers received the ground-truth map and the true densities | `MapGeometry` only; B1 uses the calibrated p_stage | `test_e2_*` |
| E3 | `inject` skipped validation, and a malformed partition crashed the run | `validate_fault`, and a defined `FaultError` | `test_e3_*` |
| E4 | The last street band could exceed street_width_max (13 cells against 4) | Band generator with exact feasibility | `test_e4_*` |
| E5 | Unknown or misspelt entries were accepted | Validator rejects them | `test_e5_*` |
| E6 | Turn energy used the wrapped heading change | Integrated \|ω\| | `test_e6_*` |
| E7 | Cancellation near ω → 0 (error up to 6.2e-7 m) | Stable sinc form | `test_e7_*` (exact rational oracle) |
| E8 | Status count "11 of 15" (actually 12), and outdated security texts | Documents and guard message corrected | doccheck; guard suite |
| E9 | Untyped message payloads (D17) | Typed schemas in the `messages` module | `test_untyped_or_malformed_payloads_are_rejected` |
| E10 | M25 lacked bytes per channel and message type | `bytes_by_type` in the step record | schema tests |
| E11 | Ad hoc test tolerances | Derived per TESTING_STRATEGY §5.1 | updated tests |
| E12 | Simulator symbols missing from NOTATION | NOTATION §14 row SIMULATOR | doccheck |
| E13 | B1 adapter never cleared OCCUPIED; robots stopped; earlier coverage 0.66 was an artifact | Log-odds evidence adapter | `test_e13_*` |
| E14 (second audit) | Calibration drew from the run stream `perception`, so a run whose seed equals a calibration seed reused the calibration's random numbers | Dedicated `calibration` stream (index 10); p_stage and c_LLR re-calibrated (c_LLR 1.0061 → 0.977) | `test_e14_*` |
| E15 (second audit) | Controllers received the whole configuration, including the true emulator means; the E2 test checked object attributes only | `Config.view(ROBOT_SIDE_PREFIXES)` | `test_e15_*` |
| E16 (independent QA, O-1) | Energy and odometry charged the sub-step chord instead of the arc length (−1 % at v = ω = 1, dt = 0.5) | Arc length \|v\|·dt per completed sub-step | `test_e16_*` |
| E17 (independent QA, O-2) | P1_ENGINEERING_DECISIONS P4 stated the obsolete c_LLR = 1.0 | Document corrected | — |
| F-1 (independent QA) | `derive()` returned thresholds for α^rob + β^rob ≥ 1 and crashed for α_err = 0 | MAV-3 domain guard in `derive()` | `test_qa_mav3_3a_*` |

## 12. Stale-Document Corrections (2026-12-05)

Source: DECISIONS-NEEDED.md, "Actions, not decisions". Each formula was replaced verbatim from its defining equation. No approved design decision, equation label or symbol changed.

| ID | Defect | Fix | Check |
|---|---|---|---|
| E18 | README banner said no implementation code exists; repository map lacked `code/`, `docs/`, `.github/` | Banner set to the Phase 1 status; three map rows added | `sed -n 3p README.md`; doccheck |
| E19 | Line-3 status of IMPLEMENTATION_ROADMAP, PHASE_READINESS, TESTING_STRATEGY, TEST_PLAN and ENVIRONMENT_PLAN denied that code or tests exist; PHASE_READINESS §1 placed the code in a separate repository | Dated status updates; code location noted (DECISION_LOG 24 (a)) | `sed -n 3p` per file |
| E20 | SOFTWARE_INTERFACES §9 said `reset` returns initial observations; the code returns a full step result at k = 0 | Return description corrected | `simulator.py` `reset` |
| E21 | MATH_DESIGN_PACKAGE, SUPERVISOR_HANDOFF and PHASE_0A_CLOSURE_REPORT stated that MS0 is not recorded and no code exists | Dated note: superseded by DECISION_LOG entry 23 | grep "Superseded" |
| E22 | SUPERVISOR_PROPOSAL status outdated; SPRT thresholds without the division by N (MAV-3); older forms of BD-4, MP-1/MP-3, FR-1 and FR-3 | Status updated; the four lines now quote the defining equations | grep for the labels |
| E23 | PROJECT_STATUS: 87 files (now 97); QA row ignored the provisional QA suite and cited PROJECT_ROADMAP §5 instead of §3; §6 still listed pre-MS0 steps | Counts, QA row and §6 refreshed | doccheck; pytest |
| E24 | OPEN_RESEARCH_QUESTIONS Q-V2 gave α_W = α_err/(1−β_err); the definition is α_err/(1−β_err/N) (MULTI_AGENT_VERIFICATION §4) | Corrected | grep |
| E25 | RESEARCH_PROGRESS_LOG: C-SLAM framework choice "Before Phase 1", and criteria cited as COLLABORATIVE_SLAM §7 (actually §8) | "Before Phase 3" (`IMapProvider` freeze); §8 | grep |

## 13. Owner Decisions D1–D12 Applied (2026-12-05)

Source: the owner's answers to DECISIONS-NEEDED.md, recorded in DECISION_LOG entries 27 and 28. The conflicts D1–D12 are closed by those answers; the rows below list only the defects found while applying them.

| ID | Defect | Fix | Check |
|---|---|---|---|
| E26 | Locked SciPy 1.18.1 raises a TypeError for `kstest(x, "norm", args=(loc, scale))`, so three QA tests failed on Python 3.14 | Frozen CDF passed instead; same hypothesis and negative control; disclosed in QA_REPORT | 373 passed on 3.14, 3.13; 372 + 1 skipped on 3.11 |
| E27 | `tools/doccheck.py` scanned third-party Markdown inside `code/.venv/` (100 files instead of 98) | `.venv` skipped like `.git` | doccheck `files=98`; `--selftest` ok |
| E28 | PHASE_READINESS §6 still required the signed checklist and T1-1 for step D-1 after the D1 amendment | Both rows aligned with D1 | grep "DECISION_LOG 27" in PHASE_READINESS |

## 14. Round-1 Questions Answered (2026-12-05)

Source: the owner's answers to the round-1 questions (DECISION_LOG entry 29).

| ID | Defect | Fix | Check |
|---|---|---|---|
| E29 | SOFTWARE_INTERFACES §9 wrote the `step` return as a tuple, while the code returns the same `StepResult` as `reset` | Return described as a full step result | `Simulator.step` is annotated `-> StepResult` |
| E30 | SUPERVISOR_PROPOSAL §24 gave the belief without indices, retraction or the MAV-1/MAV-2b/MAV-7 labels; §34 did not reflect MS0 and owner decision D1 | §24 quotes MAV-1, MAV-2b and the Λ comparison of MAV-7; §34 updated | doccheck `undefined_label_reference` 0 |

## 15. Independent Test, Round 3 (2026-12-05)

Source: the independent test report of round 3 (DECISION_LOG entry 31).

| ID | Defect | Fix | Check |
|---|---|---|---|
| E31 | P1_EXPERIMENTS P-6 finding 3 said every unflagged stress setting has a rate at or below e^{−A}; 4 of 17 have point rates slightly above it (not significant). The decision paragraph did not state the protocol's literal rule for an unflagged control | Finding 3 reworded ("not significantly above"); the decision states that P-4 and P8 stay blocked until Q-P6 is decided | numbers recomputed from `code/results/P6.json` |
| E32 | Test counts 373 left in PROJECT_STATUS §6, TESTING_STRATEGY, TEST_PLAN, P1_ACCEPTANCE row 15 and code/README after the suite grew to 386; several places still said there is no git repository | Counts and repository status updated | full suite on 3.14, 3.13, 3.11 |
| E33 | Pilot P-6 deviated from its protocol: T-noBonf also dropped the β share; only the overshoot mean was stored; the 64 · R_MC control re-run was not reproducible from the repository | All three fixed in the pilot module; results re-generated; counts unchanged | byte-identical re-run |

## 16. Owner Approvals, Round 3 (2026-12-06)

Source: DECISION_LOG entry 32.

| ID | Defect | Fix | Check |
|---|---|---|---|
| E34 | "Map family" still meant the map layout in ABLATION_STUDIES, STRATEGY_EVOLUTION §11 and TESTING_STRATEGY §1, against the D11 convention | Renamed to "map layout"; TEST_PLAN SCN-13 kept, as it means the train partition | grep of the four files |
| E35 | The research lock pinned the pre-release wrapt 2.6.0.dev1, admitted by formulaic's specifier `wrapt>=1.17.0rc1` | `research.in` keeps wrapt below 2.6 pre-releases; lock recompiled, only wrapt changed (2.5.2) | `pip check`; 386 tests pass |

## 17. First CI Result (2026-12-06)

| ID | Defect | Fix | Check |
|---|---|---|---|
| E36 | The class P entries p_stage and c_LLR were frozen on macOS, not on the reference platform, so their exact provenance test failed in the reference container (one unit in the last place); the test also demanded exactness on every platform, which ENVIRONMENT_PLAN §5.3 does not claim | Test exact on the reference platform, stated tolerance elsewhere (ENVIRONMENT_PLAN §5.3); entries to be re-frozen from the reference output (pending, owner) | negative controls; CI `main` after re-freezing |

## 18. CI Evidence Recorded (2026-12-07)

| ID | Defect | Fix | Check |
|---|---|---|---|
| E37 | Status documents still described the CI as pending or failed after the green run 47579430994: P1_ACCEPTANCE row 13 said FAIL while PHASE-STATUS A13 said BLOCKED; PHASE-STATUS §5 item 1 said nothing after `e544c93` was committed; PROJECT_STATUS said 370 tests and the CI result invisible; the PROJECT_ROADMAP P1 status was dated 2026-11-28 | Rows and status lines updated from the run's job conclusions and logs (DECISION_LOG 35) | `python3 tools/doccheck.py` 10 of 10 PASS |
| E38 | After the independent QA was registered, status documents still described item 14 as awaiting a reviewer (P1_ACCEPTANCE row 17 and "What would complete MS1" item 4; PHASE-STATUS summary, A14, P1-4, D-9, §5 item 2; PROJECT_STATUS "Blocked", system testing, phase log, known issue QA, next steps) | Updated to the owner acceptance with its deviations (DECISION_LOG 36) | doccheck 10 of 10 PASS |
| E39 | The findings register listed F-1 to F-12 as "not stated in the report", and the frozen design was not in the repository, so the report's claim that the design predates the API could not be checked | Design stored as `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md`; F-1 to F-12 graded from its Part 3; the "Part 1" numbering difference explained in its retained-copy note (DECISION_LOG 37) | doccheck 10 of 10 PASS |
| E40 | QA findings F-5, F-3, F-10: the specifications did not state metric agreement tolerances, the event-type index contract, or the delay-to-step conversion | Added ENVIRONMENT_PLAN §5.3 "Metric agreement tolerances", §5.2 "Event-type index", P1_ENGINEERING_DECISIONS P2 "Delivery step" (DECISION_LOG 38); log digests restricted to one platform to stay consistent with §5.3 | Text checked against the `events` and `simulator` modules and `run.episode_metrics`; doccheck 10 of 10 PASS |
| E41 | QA finding F-1: the range-sensor noise model and its test null were unspecified. The first proposal for it (DECISION_LOG 38) prescribed a linear σ(r), which differs from the implementation, and a truncated-normal KS null over all samples, which is wrong under clamping (censoring) | Model specified as implemented in P1_ENGINEERING_DECISIONS P9; nulls in TESTING_STRATEGY §5.2 "Range-sensor noise" separate uncensored, censored and no-hit beams (DECISION_LOG 39) | Text checked against the `sensors` module; doccheck 10 of 10 PASS |
| E42 | The F-1 test symbols e_i, u_i, p_low,i, p_high,i were used in TESTING_STRATEGY §5.2 without a NOTATION entry, and e and u are already in use | NOTATION §14 row added, marked local, overloads stated (DECISION_LOG 40) | doccheck 10 of 10 PASS |
| E43 | QA finding F-2: the fault-schedule document format was not specified; the parser accepts booleans as robot ids and raises `KeyError` for a scenario without `family` or `index` | Format specified in TESTING_STRATEGY §4; deviations recorded as IF-1 (DECISION_LOG 41) | Text checked against the `faults` module and `Scenario.from_dict`; doccheck 10 of 10 PASS |
| E44 | QA finding F-4: binning, fitting, clip and partition conventions of CAL-PSTAGE-1 and CAL-CLLR-1 were left to the code; the code applies only the upper clip of c_LLR although P4 says (0, 1], and nothing checks that the calibration and pilot seeds differ | Conventions specified in P1_ENGINEERING_DECISIONS P4; disagreements recorded as IF-2 and IF-3 (DECISION_LOG 42) | Text checked against the calibration and perception modules; doccheck 10 of 10 PASS |
| E45 | QA finding F-6: the adjacency rule of the reachable set was unstated; the map uses 4-connectivity while point motion checked at half-cell sub-steps can pass a diagonal gap | Rule specified in P1_ENGINEERING_DECISIONS P8; disagreement recorded as IF-4 (DECISION_LOG 43) | Text checked against the map flood fill and `robot.move`; doccheck 10 of 10 PASS |
| E46 | QA finding F-7: the BLAS thread report had no schema; ENVIRONMENT_PLAN §5.3 says the live threadpool_info() report goes into the header, but the code records only the four environment variables | Schema specified in ENVIRONMENT_PLAN §5.3; disagreement recorded as IF-5 (DECISION_LOG 44) | Text checked against the streams and monitoring modules; doccheck 10 of 10 PASS |
| E47 | QA finding F-8: record types had key sets in code but no specified field types, units, meaning or simulator event; the stamping of t and k on ground-truth records was undocumented | Schemas specified in ERROR_CONFIG_LOGGING §4.2 (DECISION_LOG 45) | Text checked against the monitoring, run, simulator and B1 modules; doccheck 10 of 10 PASS |
| E48 | QA finding F-11: the canonical bytes of the raw logs (key order, separators, float format, escaping, terminator) were defined only by the code; §4.4 item 6 requires the lock-file hash and image digest in the header, but the writer emits placeholders | Bytes specified in ERROR_CONFIG_LOGGING §4.1; placeholder header values recorded as IF-6 (DECISION_LOG 46) | Edge values serialised with `canonical` and compared with the text; doccheck 10 of 10 PASS |
| E49 | QA finding F-9: the nightly Holm family was described per module but never listed, and no rule covered a missing result; the code has no nightly run | Manifest version 1 and missing-result policy written in TESTING_STRATEGY §5.2; implementation left to F-21 (DECISION_LOG 47) | Member list checked against the `statistical` markers in `code/tests`; doccheck 10 of 10 PASS |
| E50 | IF-4: the mover could cross a diagonal gap between two occupied cells that the 4-connected reachable set treats as closed; latent (0 of 21,600 poses outside the reachable set in 12 runs) | `UrbanMap.corner_blocked` called from `robot.move` through the existing collision path; P8 updated (DECISION_LOG 48) | Full suite 393 passed (venv); 6 new test cases fail with the predicate disabled; seed 1 `train` 0 metrics unchanged, logs identical apart from `run_id`; doccheck 10 of 10 PASS |
| E51 | P1_ACCEPTANCE row 2 lacked the container's metrics, so MS1 (row 17) could not be recorded; status documents said MS1 was blocked | Row 2 compared and PASS, MS1 recorded with open findings, carried findings listed; PHASE-STATUS, PROJECT_STATUS and PROJECT_ROADMAP updated (DECISION_LOG 49) | Owner-supplied outputs of both runs checked against §5.3; doccheck 10 of 10 PASS |
| E52 | Implementation findings IF-1, IF-2, IF-3, IF-5, IF-6 were carried into Phase 2 unrated | Severities and reasons recorded in the findings register (DECISION_LOG 50) | No `unrated` entry left in the register; doccheck 10 of 10 PASS |
| E53 | doccheck `aco_term_new_file` failed on the nine new role briefs in `.claude/roles/`, which restate hard rule 1 verbatim | Directory added to `ACO_ALLOWED_DIRS`; the briefs are unchanged (DECISION_LOG 52) | `python3 tools/doccheck.py`: 10 of 10 PASS; `--selftest` ok |
| E54 | F-20 (Critical): no unit-tag interface, so frozen oracle T-33 could not run (TESTING_STRATEGY §2 invariant 13, §5.4) | `swarmsim.units`: a unit is a vector of integer exponents over reward, primitive step, count, nat, metre and probability; a sum or comparison of different units raises `UnitError`; a plain number is dimensionless | `pytest tests/unit/test_units.py`: 69 passed, 59 of them fail with the check disabled; full suite 462 passed; doccheck 10 of 10 PASS |
| E55 | TESTING_STRATEGY §5.4 gave no rule for products and quotients of tagged quantities; `Quantity` has no `__bool__`, so a truth test is always true | Exponent model recorded as CL-14 (DECISION_LOG 55); truth test recorded as IF-7, Minor, open (56) | `bool(Quantity(0.0, REWARD))` returns `True`; doccheck 10 of 10 PASS |
| E56 | IF-8: `copy.deepcopy` and `pickle` of a `Quantity` raised `AttributeError: Quantity is immutable`, because `__setattr__` blocks reconstruction | `Quantity.__reduce__` returns `(Quantity, (self.value, self.unit))` (DECISION_LOG 58); `Unit` unchanged, it already survived both | `pytest tests/unit/test_units_copy.py`: 15 passed, 15 of 15 fail without `__reduce__`; T-33 69 passed; full suite 510 passed; doccheck 10 of 10 PASS |
| E57 | ROLE5 review of M05 and IF-8 at `b24a439`: the SF-3 order test checks the code's own constant (R5-1); the isolation walker misses a shared `numpy` Generator (R5-2); two stale comments in `core/` (R5-3); the C0 oracle is not pinned to a known BD-2 value (R5-4) | Raised to ROLE2 in [FINDINGS_REGISTER](../docs/qa/FINDINGS_REGISTER.md) and not fixed by the reviewer. M05 PASS except CI; IF-8 PASS ([review](../docs/qa/P2_M05_INDEPENDENT_REVIEW_2026-12-09.md)) | 27 mutants on a scratch copy, 24 killed. M05 tests 33 passed, IF-8 15 passed, T-33 69 passed, full suite 510 passed; doccheck 10 of 10 PASS |
| E58 | F-15 and IF-5: the run header recorded only the four BLAS variables, not the live `threadpool_info()` report the refusal checked, and nothing showed that the refusal comes before numerical use (ENVIRONMENT_PLAN §5.3, T-18) | `environment.blas_pools` records the checked snapshot (`null` without threadpoolctl); T-18 oracle `code/tests/unit/test_blas_pools.py` profiles NumPy and SciPy calls around the check. **Still open:** the ENVIRONMENT_PLAN §5.3 items "Asserted" and "Disagreement" describe the old code until the proposed CL-15 is recorded; `code/tests/qa_independent/API_SIGNATURES.md` lists the old `make_header` and `environment_info` signatures (frozen QA input, not changed) | `pytest tests/unit/test_blas_pools.py`: 5 passed, 1 skipped (arm64, no Accelerate pool visible); 10 of 10 in-memory mutants caught; full suite 515 passed, 1 skipped; seed 1, `train` 0 metrics unchanged |
| E59 | ROLE5 review of F-15 and IF-5 at `4f3c0f7`: the T-18 oracle does not observe import time (R5-5); the run digest depends on host BLAS `filepath` and `architecture`, against ENVIRONMENT_PLAN §5.4 (R5-6); `API_SIGNATURES.md` is stale (R5-7); on macOS arm64 the live report is `[]` (R5-8) | Raised in [FINDINGS_REGISTER](../docs/qa/FINDINGS_REGISTER.md), not fixed by the reviewer; R5-6 and R5-8 go to ROLE1 with CL-15 ([review](../docs/qa/P2_F15_INDEPENDENT_REVIEW_2026-12-09.md)) | T-18 5 passed, 1 skipped; full suite 515 passed, 1 skipped; 19 mutants, 15 killed by the suite; two digests `11e8561d…`, `21b66d1e…` with identical records; doccheck 10 of 10 PASS |
| E60 | R5-6 and the §5.3 wording of E58: the header kept host-dependent pool keys (`filepath`, `architecture`, `version`), so the digest depended on the runner CPU (ENVIRONMENT_PLAN §5.4); §5.3 still said the pool list was "neither returned nor recorded" and carried the IF-5 "Disagreement" item; R5-8 (arm64 `[]`) was unstated | CL-15 implemented (DECISION_LOG 61, 62): `monitoring.environment_info` projects each pool onto `user_api`, `internal_api`, `prefix`, `num_threads`; §5.3 "Asserted" reworded to CL-15 with the arm64 statement, "Disagreement" deleted. Fixed in code, awaiting ROLE5. `API_SIGNATURES.md` (R5-7) unchanged | T-18 7 passed, 1 skipped; full suite 517 passed, 1 skipped; 26 mutants, 24 killed (MOV-4, MOV-5 survive, R5-5); `OPENBLAS_CORETYPE` NEOVERSEN1 and ARMV8 give one digest `4f31a749…530b` |
| E61 | ROLE5 verification of E60 at `cd6c7a1`. ENVIRONMENT_PLAN §5.3 matches CL-15 (a) to (e) and §5.4 is unchanged. The first bullet of §5.3 still says the run "writes the report" into the header, without the projection (R5-9, Low) | R5-6 and R5-8 verified, PASS. R5-9 raised in [FINDINGS_REGISTER](../docs/qa/FINDINGS_REGISTER.md) and not fixed by the reviewer ([review §8](../docs/qa/P2_F15_INDEPENDENT_REVIEW_2026-12-09.md#8-verification-of-cl-15-and-r5-6-at-cd6c7a1-2026-12-09)) | T-18 7 passed, 1 skipped; full suite 517 passed, 1 skipped; 25 reviewer mutants, 24 killed (HDR-2 equivalent); `OPENBLAS_CORETYPE` gives one digest `4f31a749…530b` (control on `4f3c0f7`: two digests); doccheck 10 of 10 PASS |
| E62 | ROLE5 review of the CI job `t18-container` at `1a82a2a` (DECISION_LOG 63). The `main` determinism step no longer fails when two seed-1 runs disagree, because a line was appended after its `&&` list (R5-10, Major). The live-pool step loads no BLAS, so `threadpool_info()` is `[]` and the job cannot pass (R5-11, Major). The same mistake is in review §8.7 command 3. The T-18 count is not gated (R5-12, Low) | Raised in [FINDINGS_REGISTER](../docs/qa/FINDINGS_REGISTER.md), owner ROLE4, not fixed by the reviewer. Review §8.7 command 3 corrected in [review §9.3](../docs/qa/P2_F15_INDEPENDENT_REVIEW_2026-12-09.md#9-review-of-the-ci-job-t18-container-at-1a82a2a-2026-12-09) | `bash -eo pipefail` with a≠b: parent shape exit 1, `1a82a2a` shape exit 0. `threadpool_info()` gives `[]` before loading OpenBLAS and `[('openblas', 8)]` after. Ruby Psych parses `ci.yml`; 19 of 19 run blocks pass `bash -n`; doccheck 10 of 10 PASS |
| E63 | ROLE5 re-review of E62 at `80d6616`. R5-10, R5-11 and R5-12 are fixed and verified. New defect in the reviewer's own §9.3: `import scipy` does not load `scipy.linalg`, so the live-pool step probably lists only NumPy's OpenBLAS on Linux, not every pool a run sees (R5-13, Low) | R5-10 to R5-12 verified, see [review §10](../docs/qa/P2_F15_INDEPENDENT_REVIEW_2026-12-09.md#10-re-review-of-the-fixes-at-80d6616-2026-12-09). R5-13 raised in [FINDINGS_REGISTER](../docs/qa/FINDINGS_REGISTER.md) and checked against the pasted CI log | `bash -eo pipefail -c`: a≠b exit 1 (nothing written), a=b≠c exit 0 (writes `seed1`), a=b=c exit 1, empty a exit 1. Local `pytest -q -rs -rA`: the `PASSED tests/unit/test_blas_pools.py::…` format holds and the last line is `7 passed, 1 skipped`. Ruby Psych parses the file; 19 of 19 `bash -n` pass; `main` diff since `c04ea83` is the output and the R5-10 clause only |
| E64 | ROLE5 review of the `t18-container` CPU gate at `0e2adaf` (DECISION_LOG 64). Diagnosis and gate PASS. Two Low defects: the `::error::` text still says `nproc` (R5-14), and DECISION_LOG 64 claims more than its sources show, both on the manual's "minimum" wording and on how OpenBLAS sizes its pool (R5-15) | Raised in [FINDINGS_REGISTER](../docs/qa/FINDINGS_REGISTER.md), see [review §11](../docs/qa/P2_F15_INDEPENDENT_REVIEW_2026-12-09.md#11-review-of-the-cpu-gate-change-at-0e2adaf-2026-12-09). Cause confirmed by the next run's `nproc without OMP vars` line | GNU coreutils 9.12 manual "nproc invocation" and `NEWS` (9.8 cgroup v2 quotas), OpenBLAS `docs/faq.md`. Stubbed `docker` under `bash -eo pipefail`: affinity 4 exit 0, even with `nproc` and `env` missing; affinity 1, empty or `abc` exit 1. Ruby Psych parses the file and 19 of 19 `bash -n` pass. The diff since `80d6616` is this one hunk |
| E65 | ROLE5 container verdict for F-15 and IF-5 on CI run 48370350902 at `0947a67` (DECISION_LOG 63). No new defect. The owner's log filter dropped `t18-container`'s two digest lines, but they are not needed: the last step is fail-closed and the job is green. R5-13 cannot be decided from this log, and R5-14 and R5-15 stay open (Low) | Container items PASS, see [review §12](../docs/qa/P2_F15_INDEPENDENT_REVIEW_2026-12-09.md#12-container-verdict-on-ci-run-48370350902-2026-12-10). Closing F-15 and IF-5 is ROLE1's decision | Owner paste: `sched_getaffinity = 2`, `8 passed in 12.53s` with the real-pool test `PASSED`, `518 passed`, `main` seed 1 `digest 131524bd…8130`, `architecture` SkylakeX against Haswell. `git diff --stat cd6c7a1 0947a67 -- code/` is empty. The stubbed digest step exits 0 only when the values are equal and non-empty (7 cases) |
| E66 | Orchestrator check of the D-8 hand-back (DECISION_LOG 71). Two documents lag behind IMapProvider 1.0. (a) ROS2_INTERFACE_CONTRACTS §7.1 still lists `on_graph_update(callback)`, not `graph_updates(since)`, and it lacks the unit tags and the covariance blocks. (b) NOTATION does not yet define the map version v, the covariance blocks Σ_pp, Σ_pθ and Σ_θθ, or the odometry increment | Open, assigned to ROLE3 with the M02 brief | `grep -n on_graph_update implementation/ROS2_INTERFACE_CONTRACTS.md` gives line 193 |
| E67 | ROLE5 independent review of the D-8 freeze (IMapProvider 1.0 at `2d60874`, recorded at `d5e0bb5`, DECISION_LOG 71) and of CL-16 (DECISION_LOG 72). Verdict FAIL. Five Major findings: the free, occupied and unobserved classification of L_W is undefined and has no parameter (R5-16); frontier ids are not equal across robots whose fused views differ, so CBBA can award one frontier twice (R5-17); `graph_updates` returns bare node ids and may omit transform-only moves (R5-18); `accessibility` has no z^risk input, so "the planner's path" is undetermined (R5-19); CL-16 keeps the absolute `Observation.estimate` available to robot-side code, which bypasses the emulated drift (R5-20). Plus seven Minor (R5-21 to R5-27) and three Low (R5-28 to R5-30). No number invented, none of D1–D29 reopened, the CL-16 telescoping argument holds, and no code calls `on_graph_update` | Raised in [the D-8 review](../docs/qa/P3_D8_INDEPENDENT_REVIEW_2026-12-10.md) §3 for ROLE6 to register. Owners: ROLE3 (R5-16 to R5-19, R5-21 to R5-30), ROLE1 with ROLE4 (R5-20, inside ISimulator 1.1). Not fixed by the reviewer | Dead reckoning from differenced GT-plus-noise estimates (σ = 0.1, 4000 paths): error std 0.1017, 0.1008, 0.1005 at k = 10, 100, 1999, against 0.331, 1.03, 4.454 for a random walk; increment noise lag-1 correlation −0.499. M05: a class instance in m raises `no canonical form`, and m is copied 11 times per step. `grep -rn on_graph_update code/` exit 1. doccheck 10 of 10 PASS |
| E68 | ROLE5 re-review of the D-8 revision at `9a27de4` (DECISION_LOG 73 and 77), proposed CL-17 included. Verdict FAIL. Of R5-16 to R5-30, eleven are fixed and four partly fixed (R5-17, R5-23, R5-26, R5-28). Two new Major findings. The keyframe rule leaves `get_pose`, x and new anchors on the newest keyframe node, with no current pose and no offset from that node (R5-31). CL-17 does not fix round freezing, relayed awards, split and merge, the tie rule or the d_f ground-truth pairing, and its duplicate-award hypothesis has no acceptance row (R5-32). Four Minor: the λ_path, d_nar and s_kf methods are not usable as written, "M-COV per unit energy" is not a defined metric, and the RL §3 z-scale factors at levels 1 and 3 do not exist (R5-33); the L_free, L_occ objective is degenerate (R5-34); path risk as a mean contradicts the RL §3 sum (R5-35); the past-trajectory gate cites CS-1 instead of §9 and names P3 row 2 instead of row 3, and the empty intra-LC term is unstated (R5-36). One Low: stale change-note rows and loose text (R5-37). No number invented, none of D1–D29 reopened | Raised in [the re-review](../docs/qa/P3_D8_INDEPENDENT_REVIEW_2026-12-10.md#re-review-of-9a27de4) for ROLE6 to register. Owners: ROLE3 (R5-31, R5-33 to R5-37), ROLE3 with ROLE2 (R5-32), ROLE1 (the R5-32 test row and the R5-35 decision). Not fixed by the reviewer | `grep -rn -i "per unit energy"` over the Markdown, `docs/qa` excluded: only SOFTWARE_INTERFACES line 82. `grep -rn -i "z-scal\|scaled by z"` over `mathematical_model`: REINFORCEMENT_LEARNING lines 26, 28, 31 and 38 only, with no level-1 or level-3 value. MODULE_IMPLEMENTATION_PLAN M22 row: "Conflict-freedom property" only. `grep -n on_graph_update .claude/roles/*.md`: line 91 of the owner's file. doccheck 10 of 10 PASS |
| E69 | ROLE5 independent review of ISimulator 1.1 (P3_BRIEFS row 1a) at `4e6b67e`, `bbcb1d5` and `0ced686`, reviewed at `21ac6db` (DECISION_LOG 74 to 79), `cov_xy_theta` included. Verdict PASS. No Critical or Major finding. One Minor: the per-step odometry σ is proportional to the step distance, so the accumulated drift depends on dt and `odom_drift_*` is not a per-metre value as the change note §4 and the config comment say (R5-38). Three Low: exact ground-truth functions reach the robot wherever a σ is zero, and heading drift does not grow with distance (R5-39); the σ-only stream test cannot detect a shared stream (R5-40); SOFTWARE_INTERFACES §9 states a narrower content-digest definition than DECISION_LOG 76 (R5-41). R5-31 and R5-32 do not affect 1.1. No number invented, none of D1–D29 reopened | Raised in [the review](../docs/qa/P3_ISIM11_INDEPENDENT_REVIEW_2026-12-10.md) for ROLE6 to register. Owners: ROLE3 (R5-38, R5-39 model choice), ROLE4 (R5-40, R5-41, and the code side of R5-38 and R5-39). Not fixed by the reviewer | Full suite `538 passed, 1 skipped`; the 14 row 1a tests pass. Content digest recomputed by the reviewer's own code for `d5e0bb5` and HEAD: both `498cdfe5…ff912bc`. Mutations on a scratch copy: inverse withheld from the higher id (2 tests fail), odometry on `pose_noise` (2 digest tests fail, the σ-only stream test passes), cross block dropped (Jacobian test fails). doccheck 10 of 10 PASS |
| E70 | ROLE5 third review of the D-8 second revision at `b255c07`, held at `cf976a2` (DECISION_LOG 79 and 81), amended CL-17 included, with ROLE2's CL-17 check (`770f652`) taken in. Verdict PASS: no Critical or Major finding remains. R5-31 and R5-32 are fixed, the remainders of R5-17, R5-23, R5-26 and R5-28 are fixed or lie with the project owner, and R5-33 to R5-37 are fixed. CL-17 does not reopen D4, and its H-CL17 (ii) argument holds once convergence is defined. Five Minor: CL-17 protocol gaps, ROLE2 points 2, 9, 10, 11, 13, 16 and 17 (R5-42, a condition on recording CL-17); a duplicate-award pass criterion that contradicts the d_f calibration, and missing unit cases (R5-43); the `get_pose` covariance adds Σ_δ,k unrotated (R5-44); d_nar = 0 removes an approved risk term without a CL (R5-45); a one-standard-deviation s_kf tolerance with no basis (R5-46). Four Low (R5-47 to R5-50): limits of the λ_path derivation and ROS2 §7.2 line 204; exact-zero singular blocks and an untested cross term; d_f calibration details; stale A14 and a stale `simulator.py` docstring | Raised in [the third review](../docs/qa/P3_D8_INDEPENDENT_REVIEW_2026-12-10.md#third-review-of-b255c07) for ROLE6 to register. Owners: ROLE3 with ROLE2 (R5-42), ROLE3 and ROLE1 (R5-43, R5-45 to R5-47, R5-49), ROLE3 (R5-44, R5-48, R5-50 (a)), ROLE4 (R5-50 (b)). Not fixed by the reviewer | `git diff --stat b255c07 HEAD` over the two reviewed files is empty. Pose recursion against 40 000 Monte Carlo draws: largest entry difference 0.00809. At node heading 1 rad the position block is [[0.043, 0.066], [0.066, 0.375]] with the Jacobian, against [[0.338, 0.123], [0.123, 0.079]] by the literal reading. A straight-only interval gives an exactly zero θ row (rank 2). CL-17 rules 3 and 6 on 20 000 random instances: 0 not converged and 0 conflicting awards at a fixed point. `simulator.py:368` names "P3 row 2". doccheck 10 of 10 PASS |
| E71 | ROLE5 review of the final CL-17 text by ROLE2 at `f04d319`, held at `4debf1b` (DECISION_LOG 84), checked also against IMapProvider 1.0 as frozen at `7f5dbe5`. Verdict PASS: no Critical or Major finding remains. R5-42 is fixed except point 11 (stale originator), which is partly fixed. R5-43 is fixed except the reconnection and stale-originator unit cases, which are partly fixed. The CL-17 parts of R5-49 are fixed. The text is consistent with the frozen §1, does not reopen D4 and keeps hard rule 2. The H-CL17 (ii) argument is valid at fixed points under rules 2, 3, 6 and 8. No number is invented: D_round and the count (3) tolerance are class R with no value, and (k_r) has no value. Three Minor: rule 7 drops a CommLoss originator's started award, against FAILURE_RECOVERY §4 (R5-51); rule 7's one-shot drop is undone by a relay (R5-52); exchanges per step, mid-round idle time and task wait, and the class of (k_r) are not stated (R5-53). Two Low: the d_f cell sets are not an IMapProvider 1.0 output, and two SOFTWARE_INTERFACES references go stale at the record (R5-54); the u8 assertion, the mixed-bundle case and a content-task duplicate count (R5-55) | Raised in [the CL-17 final text review](../docs/qa/P3_D8_INDEPENDENT_REVIEW_2026-12-10.md#cl-17-final-text-review-f04d319) for ROLE6 to register. Owners: ROLE2 (R5-51 to R5-53, R5-54 (a)), ROLE1 (u9 topology in R5-52, (k_r) trade-off in R5-53, R5-54 (b)), ROLE2 with ROLE1 (R5-55). Rewriting rule 7 before the record is recommended, not required. Not fixed by the reviewer | `git diff --stat 7f5dbe5 HEAD -- implementation/SOFTWARE_INTERFACES.md` is empty. Message-passing script, 20 000 runs per setting, triangle and line, lossless and lossy: with the (r_o, s_o) merge, 0 phantom entries, 0 robots idled by a phantom, 0 conflicting frontier pairs, 0 duplicated content awards and 0 runs not converged. With the max-bid merge, 7 084 to 10 920 phantom entries and 50 to 81 phantom-idled robots per 20 000 runs. u7 chain: i idle with the max-bid merge, and i takes f after 4 exchanges with the (r_o, s_o) merge. Rule 7 on the line i–j–o: a one-shot drop leaves i idle, a filter lets i take its task. doccheck 10 of 10 PASS |
| E72 | ROLE5 independent review of M22 with CL-17 (P3_BRIEFS row 6) at `d608e14`, reviewed at `6059d99` and re-run at `49902bf`. Verdict PASS: no Critical or Major finding. Rules 1 to 9, the entry 85 points (u12, count (5), the rule 7 filter wording), u1 to u12, integration counts (1), (2), (4) and (5), IF-10, IF-11, F-20, E2, hard rule 2, the Hypothesis property and A18 #42 all PASS. R5-52 is closed by the rule 7 filter on receipt. Two Minor: the k_{r+1} lift of the rule 7 filter is untested, and mutation M3 survives all 32 M22 tests (R5-56); rule 7 covers a failed originator's frontier entries but not its content claims, which stay under the [Choi2009] max-bid merge (R5-57). Three Low: rule 7 wording in the CL-17 row and the "started task" statement (R5-58); `in_gate` does not check the unit tag of the y difference (R5-59); count (5) counts surplus holders, not tasks, and the u9 (b) text names a T_hold input that IAllocator does not have (R5-60) | Raised in [the M22 review](../docs/qa/P3_M22_INDEPENDENT_REVIEW_2026-12-10.md) for ROLE6 to register. Owners: ROLE2 (R5-56, R5-59, R5-60, R5-58 (b)), ROLE1 (R5-57 decision before the M24 brief, R5-58 (a)). Row 6 can close from the reviewer's side once R5-56 has its test case. Not fixed by the reviewer | `git diff --stat d608e14 49902bf` over the module, its four test files and NOTATION is empty; SOFTWARE_INTERFACES §8 is byte-identical at `6059d99` and `49902bf`. M22 tests: `32 passed`; integration d_f = 1.5 m and 4.0 m with D_round = 40: 180 of 180 converged, counts (1), (2), (5) = 0, count (4) = 29 and 37; D_round = 2: 47 converged, count (2) = 0, count (5) = 0. Full suite `591 passed, 1 skipped` at `49902bf`. Mutations: 12 of 13 killed, M3 survives. Probes P1 (600 lossy runs, counts (2) and (5) = 0; 368 under M2), P2, P3. doccheck 10 of 10 PASS |
| E73 | ROLE5 independent review of M02 (IMapProvider 1.1, P3_BRIEFS row 2) at `0e674e8` + `1acc387` and of ISimulator 1.2 at `1ea3731`, held at `68f7397` (DECISION_LOG 86 to 90). Verdict FAIL for row 2, on one Major finding: `CSlamMap.update` changes the ξ_{i,t} snapshot it receives in place (shallow copy of m), so every later SF-3 operator in the same pass reads a mixed m, and `get_pose` on it gave x = 1.5 m where ξ_{i,t} holds 0.5 m and the new state 1.0 m (R5-61). All other row 2 items PASS: R5-44 `get_pose`, odometry factor composition, closure rules 1–6, the CS-1 solve, CS-3 and the anchoring test, 1.1 `get_transform` with and without the plan, the R5-20 audit, R5-48, F-20, no invented number. Three Minor: six covariance and plan mutants survive all tests (R5-62); the exact plan gives each robot its own exact start pose, and the prior-only transform is conservative (NEES 1.46 against 3), not optimistic as DECISION_LOG 86 states (R5-63); the dense KKT takes 21.9 s per solve at 3 × 200 poses (R5-64). Four Low (R5-65 to R5-68). ISimulator 1.2: PASS | Raised in [the M02 review](../docs/qa/P3_M02_INDEPENDENT_REVIEW_2026-12-10.md) for ROLE6 to register. Owners: ROLE3 (R5-61, R5-62, R5-64, R5-65, R5-67, R5-68, R5-66 (a) (b)), ROLE2 (M05 audit gap behind R5-61), ROLE1 (R5-63 wording, R5-66 (d)), ROLE4 (R5-66 (c) (e)). Row 2 closes from the reviewer's side once R5-61 is fixed and tested. Not fixed by the reviewer | M02 and 1.2 tests `29 passed`. Code-only export of `68f7397`: `591 passed, 3 skipped`; repository at `aadfd7c`: `594 passed, 1 skipped`. Probes P1–P3 match numeric propagation to ≤ 1.8e-11; P4 reproduces R5-61; P5 300 seeds; P6 solve timings. Mutations: 2 of 11 killed (both in the read audit), M11 is the R5-61 fix. doccheck 10 of 10 PASS |
| E74 | ROLE5 re-review of the M02 fix round (P3_BRIEFS row 2) at `f6b5fa8`, held at `3388282` (DECISION_LOG 92 and 93). Verdict PASS: no Critical or Major finding remains. R5-61 is closed: `update` deep-copies m with `fresh`, no path in `update` aliases the caller's ξ, and the live-snapshot test drives 15 re-solves and 9 leaf extensions and kills the reverted fix and four partial copies; the plan path was checked by a reviewer probe. R5-62 is closed: the new oracles kill M1, M2, M6, M7, M8 and M9; they take the joint covariance from a separate `solve_cs1` call, so they check the read and leaf paths against the solver, not the solver itself. R5-66 (a), (b) and (d) are closed. Three Low: the static plan audit's stated limit is inaccurate, flagging `getattr` strings while missing local aliases, `.get` and bare `plan` names (R5-69); §1.1 tags the internal NEES probe [ESTABLISHED] (R5-70); on the cycle exit of the CS-1 active-set loop, the returned active set is not the set the kernel keeps at the returned solution (R5-71) | Raised in [the M02 review](../docs/qa/P3_M02_INDEPENDENT_REVIEW_2026-12-10.md) §6 for ROLE6 to register. Owner ROLE3 (R5-69, R5-70, R5-71, the last with R5-68). R5-64 remains a row 7 entry condition. Not fixed by the reviewer | Repository at `3388282`: `602 passed, 1 skipped`. Code-only export: `600 passed, 3 skipped`. The five M02 and 1.2 files: `37 passed`. Mutations: 11 of 13 killed; M3 and M10 survive, and neither is a defect. doccheck 10 of 10 PASS |
| E75 | ROLE5 review of the M02 R5-64 round at `cd36402` (DECISION_LOG 95, change note §9.9), with the IMapProvider 1.2 bump at `f97b133` (change note §9.10), held at `bcb670c`. Verdict PASS: no Critical or Major finding. R5-64 is closed: the sparse KKT solve agrees with the dense `b4ef5ed` solve to 8.9e-16 in y and 2.2e-16 relative in Σ over 33 solves, the R5-48 exact-zero constraint path is unchanged, and one 3 × 200 solve takes about 0.4 s against a 10 s budget. The O(N²) Σ recovery is acceptable for row 7 (at most 3 × 61 nodes at ENG-0). R5-68 and R5-71 are closed: the stall and cycle exits set converged = false, the leaf path keeps the flag, and `is_healthy` requires it. R5-69 and R5-70 are closed. IMapProvider 1.2 as MINOR is acceptable under the two conditions of DECISION_LOG 95. Five Low: the leaf-path flag is untested (R5-72); four plan-audit forms are neither flagged nor named in the limit (R5-73); the exactness of the R5-48 zero test is not pinned (R5-74); the §10 rule bullets and the ROS2_INTERFACE_CONTRACTS `is_healthy` row were not updated for 1.2 (R5-75); the §9.9 reason why the linear active-set loop cannot cycle is incomplete (R5-76) | Raised in [the M02 review](../docs/qa/P3_M02_INDEPENDENT_REVIEW_2026-12-10.md) §7 for ROLE6 to register. Owner ROLE3 (R5-72, R5-73, R5-74, R5-76); ROLE1 and the ROS2_INTERFACE_CONTRACTS owner (R5-75). R5-63 remains due at row 7. Not fixed by the reviewer | Repository at `bcb670c`: `607 passed, 1 skipped`. Code-only exports of `191213d` and `bcb670c`: `605 passed, 3 skipped` each. The six M02 and 1.2 files: `41 passed, 1 skipped`. Mutations: 10 of 13 killed; L1 (R5-72) and Z2 (R5-74) survive, and S1 is equivalent. doccheck 10 of 10 PASS |
| E76 | ROLE5 review of the M02-2 round at `01e389f` (DECISION_LOG 96 and 97, change note §9.11), held at `b2793c3`. Verdict PASS: no Critical or Major finding. M02-2 is closed: a non-finite Gauss–Newton step exits not converged before it is applied, Gauss–Newton stops by n_max = 1 + ⌈log2(s_1/τ_1)⌉ ≤ 1051 passes, and the active-set loop by L + 1 passes; `_refined` is the only other loop and terminates. Neither cap fired on any healthy solve probed: CS-1, oracle and anchoring tests (at most 13 iterations against n_max 27), 3 × 61 and 3 × 200 graphs (at most 6 against 25), and 30 ENG-0 episodes with full graph sharing (3006 calls, all converged, at most 13 against 25, smallest margin 11). The `tol > 0` guard is acceptable: τ > 0 for every y in production. R5-72, R5-73, R5-74, R5-75 (a) and R5-76 are closed; the R5-76 descent argument is correct. Folding the caps into IMapProvider 1.2 (DECISION_LOG 97) is acceptable. Three Low: a finite step that overflows y to inf is reported converged (R5-77); the n_max argument calls a rate above 1/2 outside the fast regime of Gauss–Newton, while the probed solves converge linearly with ratios up to 0.40 (R5-78); the L + 1 argument equates a re-admission with an oscillation, and a scripted non-repeating sequence that reaches a fixed point at pass 4 is cut at pass 3 (R5-79) | Raised in [the M02 review](../docs/qa/P3_M02_INDEPENDENT_REVIEW_2026-12-10.md) §8 for ROLE6 to register. Owner ROLE3 (R5-77, R5-78, R5-79). R5-75 (b) stays queued for P11; R5-63 and the count of cap exits on the pinned seeds are due at row 7. Not fixed by the reviewer | Repository at `b2793c3`: `613 passed, 1 skipped`. Code-only export of `01e389f`: `611 passed, 3 skipped`. The six M02 and 1.2 files: `47 passed, 1 skipped`. Mutations: 10 of 10 killed (NaN, NaN2, CAPGN, CAPGN+1, CAPGN-flag, TOLG, CAPAS, CAPAS+1, L1, Z2). doccheck 10 of 10 PASS |
