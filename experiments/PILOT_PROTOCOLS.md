# Pilot Protocols (P-1 … P-6)

> **Results exist for P-6 only** (2026-12-05, [P1_EXPERIMENTS](../implementation/P1_EXPERIMENTS.md#p-6-robot-level-vs-team-level-guarantee-check-synthetic-pilot-2026-12-05)); for P-1 … P-5 no results exist. This file specifies the pilots that must run before the main experiments are pre-registered (REPRODUCIBILITY §4). Every outcome below is a prediction or a decision rule, not a finding. All protocols are [PROPOSED] and need supervisor approval together with the mathematical model.

## 0. Common Rules

**Purpose of the pilots.** Several mechanisms carry an explicit [HYPOTHESIS] (BD-4 sign estimate, RL-5 replay bias, RW-5 … RW-7 weight robustness) or need a pilot-estimated number before the main runs can be sized (the design point p_1 and design effect D_eff of MAV-8). These pilots supply those inputs and decide, in advance, which fallback is triggered when a hypothesis fails.

**Maps and data separation.**
- Pilots use a dedicated **pilot map set**, produced by the seeded generator of [EXPERIMENTAL_DESIGN](EXPERIMENTAL_DESIGN.md) §3 from a master-seed range disjoint from the train, validation and test ranges. Pilot data never enters a test-set analysis.
- P-4 data is also disjoint from the perception calibration runs that fit c_LLR (MULTI_AGENT_VERIFICATION §3), so that the design-point estimate is not optimistic about calibration.
- The one exception is V2 in P-3, which by definition re-scores the frozen *validation* episodes (HYBRID_REWARD_MODEL §9.1). Validation maps are already disjoint from test maps.
- Map layouts and communication conditions follow [EXPERIMENTAL_DESIGN](EXPERIMENTAL_DESIGN.md) §2. Each pilot states which ones it uses.

**Seeds.** At least 10 independent seeds per pilot condition ([STATISTICAL_ANALYSIS](STATISTICAL_ANALYSIS.md) §2). The unit of analysis is the run (seed), never the episode or window, unless a protocol says otherwise and accounts for clustering.

**Claim classification.** Each protocol has a three-column table: what is established theory (with citation), what is a design assumption of ours, and what the pilot actually tests. Only the third column can be confirmed or refuted by the pilot.

**Pre-commitment.** Success and failure criteria, and the decision each outcome triggers, are fixed here before any pilot runs. A changed criterion needs a new clarification in DECISION_LOG.

**Compute estimate method (shared).** No wall-clock number is assumed. The cost of a pilot is

C_pilot = Σ_{conditions} n_seeds · (E_train + E_eval) · T̄_ep / v_sim,

where T̄_ep is the mean simulated episode length and v_sim is the simulated-seconds-per-wall-second throughput measured on the Phase 1 completion run (baseline B1 end-to-end, [IMPLEMENTATION_ROADMAP](../implementation/IMPLEMENTATION_ROADMAP.md) Phase 1), re-measured when a phase adds modules. The pilot budget is reported as C_pilot, and the main-experiment budget is extrapolated from the same v_sim.

**Summary.**

| ID | Question | Runnable from phase | Feeds |
|---|---|---|---|
| P-1 | Is the sign of ∂D̂/∂η identifiable online (BD-4)? | P4 (re-checked at P9) | AB5; Δη_probe, D^lo, D^hi, κ_D |
| P-2 | Does RL-5 Monte-Carlo replay help without unacceptable behaviour-policy bias? | P4 (own records), P7 (peer records) | AB1; H_MC |
| P-3 | Are results robust to ordering-consistent reward weights; does κ_fp act as RW-7 predicts (V2–V5)? | P4 (cov, E, t terms), P8 (all terms) | RW-5 scales, H1 robustness statement |
| P-4 | What are p_1, ICC and D_eff, and what n_dec gives joint power for P8? | P8 | pre-registered n_dec |
| P-5 | Is the decoy budget sufficient, and what is told to the supervisor if not? | after P-4 | T1-4, MAV-9 feasibility |
| P-6 | Does the robot-level and team-level bound hold on synthetic data, and fail as predicted when (i)–(iv) are violated? | after approval, before P8 (no simulator needed) | interpretation of P8, P-4 |

---

## P-1. BD-4 Sign Estimate

**Objective.** Test whether the online sign estimate ŝ_η of BD-4 ([BEHAVIORAL_DIVERSITY](../mathematical_model/BEHAVIORAL_DIVERSITY.md) §4) recovers the true sign of the between-robot response ∂D/∂η, and calibrate Δη_probe, D^lo, D^hi and κ_D on the way.

| [ESTABLISHED] theory | [PROPOSED] assumption | [HYPOTHESIS] tested |
|---|---|---|
| Jensen–Shannon divergence is bounded in [0, ln 2] and symmetric, so D_k is well defined; diversity measured from selection distributions [Balch2000; Bettini2025] | A larger η raises *within-robot* dispersion (BD §5); D responds to η smoothly enough that a finite-difference sign over W_P is meaningful; peers changing η at the same time are a confound, not a bias with a fixed direction | H-P1a: the sign of ∂D/∂η is consistent across seeds within a map layout and η region. H-P1b: ŝ_η agrees with that sign more often than chance, despite peer confounding |

**Design.**
- Stage A (offline response curve, ADR off): fixed η on a grid of G_η levels spanning [η_min, η_max], all three robots at the same η. G_η is the number of levels that the compute budget allows at 10 seeds each; the grid is uniform in η.
- Stage B (single-robot probe): two robots held at a fixed η, the third switched between adjacent grid levels every W_P macro-steps. This removes peer confounding and gives a clean local sign.
- Stage C (online, ADR on): full BD-3 and BD-4 with the probe start rule of BD-4.
- Map layouts: all three; communication: reliable and limited range (the two that change how profiles are shared).
- No social learning (B4 stack); the stage is repeated once at P9 with sharing and BD-5 enabled, because adoption can change the sign.

**Measurements.** D_k (M-DIV) and D̂_{i,k} per window; σ_ΔD, the standard deviation of window-to-window differences of D̂ at fixed η; the slope b̂ of D̄ against η per η region (Stage A) and per probe (Stage B); the sequence ŝ_{η,i,k} and its flip count (Stage C); η trajectories; M-COLL.

**Analysis.**
- Stage A: seed-level mean D̄ per η level; local slopes between adjacent levels with 95 % cluster-bootstrap CIs over seeds [Efron1993]. A region where the slope CI excludes 0 has a defined sign; the curve may be non-monotone, so the reference sign is local.
- Calibration by-products: Δη_probe = the smallest grid step δ with |b̂|·δ ≥ σ_ΔD (BD-4 calibration rule); D^lo, D^hi = 10th and 90th percentiles of D_k over Stage A (BD §9); κ_D from step responses in Stage B, the largest gain without sign-alternating overshoot of η.
- Stage C: for each seed, the agreement fraction between ŝ_η and the local Stage-A sign at the current η. Test the seed-level agreement fractions against 1/2 with a one-sided Wilcoxon signed-rank test at 0.05.

**Success / failure criteria (fixed in advance).**
- Sign identifiable: the Stage-A slope CI excludes 0 in the η region where Stage C operates, AND the Stage-C agreement test rejects 1/2.
- Sign not identifiable: either condition fails. This is the operational meaning of "the estimated sign flips often" in BD-4: flips are no better than chance relative to the true local sign.

**Decision triggered.**

| Outcome | Decision |
|---|---|
| Identifiable | Keep BD-4 as specified; freeze Δη_probe, D^lo, D^hi, κ_D in the config |
| Stage-A sign defined but Stage-C agreement fails | Peer confounding dominates. BD-4 fallback: hold η at the best fixed value from the ADR-off pilots (AB5 condition (b)); report as a finding |
| Stage-A slope CI includes 0 everywhere | D does not respond to η at this noise level. Same fallback; the H2 claim is reported as "ADR actuator ineffective", not tested further |
| Identifiable at P4 but not at P9 | The fallback applies to the integrated system only; recorded as a new clarification |

**Dependencies.** End of Phase P4 (M07 and the bandit exist; AB5 runnable). P-1 therefore runs as the last P4 task, and its outcome (including the fixed-η fallback) applies from P5 onward. Re-check after P9.

**Compute estimate.** Stage A: G_η · 3 layouts · 2 comm conditions · 10 seeds runs; Stage B: (G_η − 1) probes · the same factors; Stage C: 3 · 2 · 10 runs. Each run is costed with the shared formula.

---

## P-2. RL-5 Replay Hypothesis

**Objective.** Test whether Monte-Carlo replay of stored and peer records (RL-5, [REINFORCEMENT_LEARNING](../mathematical_model/REINFORCEMENT_LEARNING.md) §3) improves learning without a behaviour-policy bias that outweighs the gain, and calibrate H_MC.

| [ESTABLISHED] theory | [PROPOSED] assumption | [HYPOTHESIS] tested |
|---|---|---|
| Linear SMDP TD control over options [Sutton1999]; off-policy learning with function approximation and bootstrapping is a known instability risk, and removing bootstrapping removes one leg of it (REINFORCEMENT_LEARNING §3) | Recency in prio (MM-1) keeps replayed records close enough to the current policy; peer records weighted by ω_ε = ω_{ij} (TR-5) are close enough to i's own reward weights α_i; the truncation error γ^{H_MC} w_max d_q is negligible once below the TD-error noise | H-P2a: replay reduces TD-error variance relative to no replay. H-P2b: the bias of replay toward old or peer behaviour policies is not larger than the on-policy-only control by more than the noise margin. H-P2c: replay does not lower M-COLL learning-curve AUC |

**Conditions.**
- (a) Full RL-5: own and peer records, ω_ε as specified.
- (b) No replay: on-policy SARSA updates (RL-2, RL-3) only.
- (c) On-policy-only replay: RL-5 restricted to own records generated in the current episode, so the behaviour policy differs from the current one only by within-episode updates. This isolates the value of replay from its bias.
- (d) Diagnostic: own records of any age, no peer records. Separates age bias from peer bias.

**Stages.**
- Stage 0 (P4): run (b) to measure σ_δ, the standard deviation of TD errors at the end of training. Set H_MC as the smallest integer with γ^{H_MC} · w_max · d_q ≤ σ_δ, i.e. H_MC = ⌈ ln(σ_δ / (w_max d_q)) / ln γ ⌉ (RL §3 rule).
- Stage A (P4, no sharing): conditions (b), (c), (d).
- Stage B (P7, sharing and prioritised replay available): conditions (a)–(d).
- Maps: pilot set, all three map layouts; communication: limited range (peer records arrive irregularly, the realistic case).

**Measurements.**
- TD-error variance on on-policy transitions (RL-2), computed on held-out evaluation episodes so that replayed records do not enter the statistic.
- Prediction bias: mean of (G^MC − w_i^⊤ψ) on fresh records generated by the current policy in evaluation episodes. Non-zero mean = bias toward the value of another policy.
- ‖w_i‖ trajectory and the fraction of clipped components (instability signal).
- M-COLL learning curve and its AUC; episodes to reach the final plateau.
- For peer records: the distribution of ω_ε and the bias split by record source.

**Analysis.** Paired comparisons on shared seeds with Wilcoxon signed-rank tests, Holm-corrected within the P-2 family [Holm1979]; Cliff's δ with bootstrap CIs [Cliff1993; Efron1993]. H-P2b is a non-inferiority test: the margin is σ_δ from Stage 0, the noise level already used to set H_MC, so no new constant is introduced.

**Success / failure criteria.**
- Replay accepted: H-P2a significant for (a) vs (b), AND H-P2b non-inferior for (a) vs (c), AND H-P2c not significantly worse.
- Partial: (d) passes and (a) fails H-P2b ⇒ the bias is due to peer records.
- Rejected: (a) and (d) both fail H-P2b, or replay lowers AUC.

**Decision triggered.**

| Outcome | Decision |
|---|---|
| Accepted | Keep RL-5 as specified; freeze H_MC |
| Peer-record bias only | Replay own records only; peer records still feed SI-1 and transfer evaluation. Recorded as a new clarification, because RL-5 specifies peer replay |
| Age bias (c passes, d fails) | Restrict replay to the on-policy window of (c); new clarification |
| Rejected | Replay off; RL uses RL-2/RL-3 only; reported as a negative result |
| Norm growth or clipping in any condition | Reduce α_q per RL §9 and repeat Stage A before deciding |

**Dependencies.** P4 for Stage 0 and Stage A (RL and the replay hook exist); P7 for Stage B (episodic priorities MM-1 and peer records via sharing).

**Compute estimate.** Stage 0: 3 layouts · 10 seeds; Stage A: 3 conditions · 3 · 10; Stage B: 4 · 3 · 10 runs. The replay cost per macro-step (records replayed × d_q) is profiled in Stage A and added to v_sim.

---

## P-3. Reward-Weight Sensitivity (V2–V5) with κ_fp Check

**Objective.** Obtain the RW-5 scales, then test whether conclusions are robust to the choice of ordering-consistent weights (V2, V3), whether κ_fp acts as RW-7 predicts (V4, reported per region class), and how far term shares drift from λ^ROC (V5) ([HYBRID_REWARD_MODEL](../mathematical_model/HYBRID_REWARD_MODEL.md) §9.1).

| [ESTABLISHED] theory | [PROPOSED] assumption | [HYPOTHESIS] tested |
|---|---|---|
| λ^ROC is the centroid of the ordering simplex [Barron1992; Hatefi2023; Llamazares2024]; sorting a Dirichlet(1,…,1) draw gives a uniform draw on that simplex; rank-sum and rank-reciprocal rules [Stillwell1981]; ROC can underperform on real elicited weights [BurkNehring2023] | The priority ordering conf ≻ rej ≻ cov ≻ E ≻ t (supervisor may change it); π_ref gives representative magnitudes; MAV-7 holds approximately, so RW-7 sets the break-even false fraction; r̂_1 from π_ref is representative | V3: differences between ordering-consistent vectors are smaller than differences to equal or swapped weights. V4: κ_fp = 1 raises M-FPR and the confirmation count, more strongly in low-prior region classes. Robustness: the variant ranking is preserved under most ordering-consistent weightings |

**Stage 0: scales (RW-5).**
- Run π_ref (ALG-0) for E_p pilot episodes and compute each s_k as the median episode total.
- E_p is chosen by a derived precision rule. A relative error e in a scale s_k multiplies the effective weight by (1 ± e). The ordering of per-episode contributions between adjacent ranks survives if (1 + e)/(1 − e) < λ_r/λ_{r+1} for every adjacent pair. For n = 5 the largest adjacent ratio λ_{r+1}/λ_r is 0.1567/0.2567 = 0.610, which gives e < (1 − 0.610)/(1 + 0.610) ≈ 0.24 (computed from the RW-6 values).
- E_p is therefore increased until the 95 % bootstrap CI of every median has relative half-width below 0.24. Recompute this tolerance if the supervisor changes the ordering or introduces ties.

**Conditions and measurements.**
- V2 (no retraining): re-score frozen validation episodes of all variants under M weight vectors drawn uniformly on S_n. M = 2,500 gives a Monte-Carlo standard error ≤ 0.01 for any fraction (worst case 0.5·0.5/M). Report the fraction of draws that preserve the variant ranking and the Kendall τ distribution.
- V3 (retraining): ROC, rank-sum, rank-reciprocal, equal weights, ROC with the most contested adjacent pair swapped. The "most contested" pair is named by the supervisor with the ordering (it is a judgement, not a tuned value). 10 seeds each, pilot maps.
- V4: κ_fp ∈ {1, RW-7 value}, full system, 10 seeds each. M-FPR, confirmation count, recall, Unverified rate, all per region class (low-prior vs high-prior regions by the S1 prior λ_0). Also measured: the realised false fraction φ̂_fp vs φ̄_fp^req; the recall under the learned policy vs r̂_1 under π_ref (κ_fp depends on it); the error rate of the online N_fp proxy (peer contradiction) against ground truth, because RW-7 amplifies proxy errors κ_fp times.
- V5: each term's realised share of the episode reward vs λ_k, under π_ref and under the learned policy, per episode.

**Analysis.**
- V2: preserved-ranking fraction with a Clopper–Pearson 95 % interval [ClopperPearson1934].
- V3: for each pair of weight vectors, the seed-level difference in M-COLL (computed with one common evaluation weighting, ROC, so that differences reflect behaviour and not scoring). Compare within-consistent vs consistent-to-inconsistent differences by a one-sided permutation test over seeds.
- V4: paired Wilcoxon (κ_fp = 1 vs RW-7) per region class, one-sided in the predicted direction.
- V5: shares reported descriptively with bootstrap CIs; no test.

**Success / failure criteria.**
- Weight-robust: the lower CP bound of the V2 preserved-ranking fraction exceeds 1/2, i.e. a majority of ordering-consistent weightings agree with the ROC ranking.
- V3 supported: the permutation test rejects at 0.05.
- V4 supported: both region classes show the predicted increase, and the low-prior class shows the larger one.
- RW-7 operating: φ̂_fp ≤ φ̄_fp^req and the confirmation count does not collapse relative to π_ref.

**Decision triggered.**

| Outcome | Decision |
|---|---|
| Weight-robust and V3 supported | ROC weights frozen; H1 results reported as robust to ordering-consistent weights |
| Not weight-robust | Weights unchanged (D6 and the ordering stand); every main result is reported as conditional on the ordering, with the V2 fraction alongside |
| V4 not supported | The κ_fp mechanism is ineffective in practice; reported as a finding. κ_fp is not re-tuned, because RW-7 derives it |
| φ̂_fp > φ̄_fp^req (learners stop verifying) | A calibration problem, not a weight problem: fix calibration (c_LLR, ρ_c), diagnose with P-6, re-run P-4 |
| Proxy error rate high enough that κ_fp · proxy errors dominate the N_fp term | Report; the online proxy definition is reviewed as a new clarification |
| Large V5 drift | Reported, not re-normalised (HYBRID_REWARD_MODEL §9.1) |

**Dependencies.** Stage 0 and V2/V5 for coverage, energy and time terms from P4. Confirmation, rejection and N_fp terms, V3 and V4 need P8 (verification). RW-7 also needs α_err, β_err (T1-4) and the scenario base rates π_0, π_1.

**Compute estimate.** Stage 0: E_p episodes of π_ref. V2: re-scoring only (no simulation), M · (logged episodes) evaluations of RW-1. V3: 5 arms · 10 seeds; V4: 2 arms · 10 seeds, costed with the shared formula.

---

## P-4. FPR/FRR Validation Pilot (design point, ICC, joint power, n_dec)

**Objective.** Estimate the design point p_1 for the P8 error-rate test, the intra-episode correlation ICC and design effect D_eff, and set the pre-registered n_dec by simulating the joint power of the full PASS rule (Clopper–Pearson with design effect AND cluster bootstrap) for M-FPR and M-FRR ([MULTI_AGENT_VERIFICATION](../mathematical_model/MULTI_AGENT_VERIFICATION.md) §13.1).

| [ESTABLISHED] theory | [PROPOSED] assumption | [HYPOTHESIS] tested |
|---|---|---|
| Clopper–Pearson coverage is at least nominal [ClopperPearson1934; BrownCaiDasGupta2001]; percentile bootstrap over whole clusters [Efron1993]; an intersection–union test at level a needs no correction, and joint power over K required tests needs per-test power ≈ 0.8^{1/K} [Berger1982] | Decoys interact only within an episode (between-episode independence given the seed); a beta-binomial model with the pilot p_1 and ICC represents the P8 data; the pilot configuration (K_ver, T_ver at deployment values) equals the P8 configuration | The system's per-decoy false-confirmation probability is below α_W by a margin that a feasible n_dec can demonstrate (input to P-5); the analogous statement for real targets and β_W |

**Design.**
- Full system at the P8 configuration, pilot map set, all map layouts, decoy rate "high" (EXPERIMENTAL_DESIGN §2) so that decoys are frequent.
- m̄ decoys per episode, kept small so that D_eff stays near 1 (MAV-8). m̄ is the same value P8 will use.
- Pilot size. The pilot must at least be able to show feasibility: with zero false confirmations, the one-sided 80 % Clopper–Pearson bound 1 − 0.2^{1/n} must fall below α_W, i.e. n_pilot ≥ ln 0.2 / ln(1 − α_W). For the illustrative rows of MULTI_AGENT_VERIFICATION §13.1 this gives 155, 31, 30 and 15 decoys (α_err = 0.01, 0.05, 0.05, 0.10). For real targets against β_W it gives 16, 16, 8 and 15 targets. These are minima; a larger pilot gives a tighter p_1.

**Measurements.** Per decoy: FP_g (MAV-8). Per real target: ever team-Rejected. Per episode: counts, seed, map layout. Also recall, Unverified rates, time to decision, and the realised Λ at decision (for overshoot diagnostics in P-6).

**Analysis.**
1. Point estimates p̂_0 = X/n_pilot (decoys) and p̂_1^FRR (targets).
2. ICC by the one-way ANOVA estimator over episodes, truncated at 0, with a cluster-bootstrap CI. If X ≤ 1 the ICC is not estimable; planning then uses the worst case ICC = 1, i.e. D_eff = m̄, which is an upper bound because ICC ≤ 1.
3. Design point p_1 := U_CP(X/D̂_eff, n_pilot/D̂_eff; 0.2), the one-sided 80 % upper bound. Rationale: the true rate exceeds the design point with probability at most 0.2, matching the 0.2 miss tolerance of the power target. The same rule gives the FRR design point. [PROPOSED, SUPERVISOR]
4. Joint power by simulation. For candidate n on a grid up to the decoy budget: generate R_pow data sets from a beta-binomial with mean p_1, intra-class correlation ICC (planning value from step 2) and m̄ decoys per episode; apply the full PASS rule to each (D_eff re-estimated within the data set, ≥ 10⁴ bootstrap resamples); record PASS for FPR and for FRR. Joint power = fraction of data sets where both pass. R_pow = 1,601 gives a Monte-Carlo standard error ≤ 0.01 at power 0.8 (0.8 · 0.2 / R_pow ≤ 10⁻⁴).
5. Because P8 requires both tests to pass, per-test power must be about 0.8^{1/2} ≈ 0.894 [Berger1982]; with K acceptance conditions it is 0.8^{1/K}. The simulation of step 4 measures joint power directly, so this is a consistency check.
6. n_dec := the smallest n such that joint power ≥ 0.8 for every grid value ≥ n up to the budget. This handles the saw-tooth power curve without an arbitrary percentage margin. The same procedure gives the real-target count.

**Success / failure criteria.** The pilot succeeds as a *measurement* when p_1, ICC (or the worst-case substitute) and n_dec are produced. Its *outcome* is classified for P-5:
- Feasible: n_dec ≤ decoy budget and real-target count ≤ target budget.
- Infeasible by size: n_dec exceeds a budget.
- Infeasible by rate: the one-sided 95 % Clopper–Pearson *lower* bound of p̂_0 exceeds α_W (the system already violates the bound; no sample size can pass), or the same for FRR and β_W.

**Decision triggered.** Feasible ⇒ n_dec and the real-target count are written into the pre-registration. Otherwise ⇒ the P-5 decision table.

**Dependencies.** P8 (verification, team-status protocol, calibrated likelihoods). Supervisor values α_err, β_err (T1-4) or, before they exist, each candidate pair from the MAV-9 grid.

**Compute estimate.** Simulation part: n_pilot / m̄ episodes with the shared formula. Power part (no simulator): R_pow · (grid size) · 10⁴ bootstrap resamples, each O(number of episodes). The Clopper–Pearson check is evaluated first and the bootstrap only where it passes, which bounds the cost by the CP pass fraction.

---

## P-5. Sample-Size Feasibility vs Decoy Budget

**Objective.** Turn the P-4 outcome into one decision, with a pre-written message for the supervisor when the budget does not suffice.

| [ESTABLISHED] theory | [PROPOSED] assumption | [HYPOTHESIS] tested |
|---|---|---|
| With X = 0 the one-sided Clopper–Pearson bound is 1 − a^{1/n}, so no test can pass when n < ln a / ln(1 − α_W) [ClopperPearson1934] | The decoy budget is n_budget = E_budget · m̄, with E_budget the number of P8 episodes the compute budget allows (shared formula); MAV-9 with the budget constraint is the approved route for changing α_err, β_err (MULTI_AGENT_VERIFICATION §12.1 step 2) | None. P-5 is a decision procedure; its inputs come from P-4 |

**Inputs.** n_req (= n_dec from P-4) and the real-target requirement; n_budget and the target budget; p̂_0 and its bounds; m̄ and ICC.

**Decision table (evaluated top to bottom, first matching row applies).**

| # | Condition | Action | Message to the supervisor |
|---|---|---|---|
| 1 | Lower 95 % CP bound of p̂_0 > α_W (or of the FRR estimate > β_W) | Not a sample-size problem. Recalibrate (c_LLR, ρ_c); use the P-6 stress signatures to identify which assumption (i)–(iv) fails; repeat P-4 | "The current system exceeds the error bound that MAV-7 permits. We are fixing calibration; no change to α_err, β_err is requested yet." |
| 2 | n_req ≤ n_budget and target requirement ≤ target budget | Pre-register n_dec | Information only |
| 3 | Row 2 fails, but holds at a larger m̄ after recomputing D_eff with the planning ICC | Raise m̄ to the smallest value that makes it hold; repeat P-4 step 4 | Information only (a scenario-design change, no requirement change) |
| 4 | Row 3 fails, but the shortfall is covered by extra compute (more P8 episodes) | Request the additional compute; C_pilot formula gives the amount | "P8 needs E episodes instead of E_budget for the pre-registered power." |
| 5 | n_budget < ln a / ln(1 − α_W) (or the target analogue) | No result can pass at any true rate | Single question: "Do you approve re-solving MAV-9 with the budget as the constraint? This raises α_err to at least the value with α_W ≥ 1 − a^{1/n_budget}." |
| 6 | Otherwise (budget too small at the design point) | Re-solve MAV-9 on the grid restricted to pairs whose n_req fits the budget | Single question: "Do you approve the MAV-9 re-solution (α_err, β_err) = (…) under the budget constraint?" Only if this is refused is a relative margin proposed, as a new clarification (MULTI_AGENT_VERIFICATION §13.1) |

**Success / failure criteria.** Not applicable (no hypothesis). The procedure is complete when one row has fired and its action is recorded in DECISION_LOG.

**Dependencies.** P-4; T1-4 inputs (C_FP/C_FN, c_obs/C_FN) for rows 5 and 6.

**Compute estimate.** Negligible beyond P-4 (rows 3 and 6 re-use the P-4 power simulation).

---

## P-6. Robot-Level vs Team-Level Guarantee Check (synthetic)

**Objective.** On synthetic decoys with known likelihoods, verify that the per-robot ever-cross probability is at most e^{−A^SPRT} = α^rob/(1 − β^rob) and the team probability at most α_W (MAV-7), and show that the bound fails, in the predicted direction and magnitude, when assumptions (i)–(iv) are violated. This tells the P8 analyst which failure signature to look for if P-4 lands in row 1 of P-5.

| [ESTABLISHED] theory | [PROPOSED] assumption | [HYPOTHESIS] tested |
|---|---|---|
| Ville's inequality for a non-negative supermartingale; the evidence LLR under H0 is a test supermartingale, valid under optional stopping [FischerRamdas2026; Wald1945]. Consequence used below: if the weighted increments W are i.i.d. with E_0[e^{rW}] = 1 for some r > 0, then e^{r Λ} is a non-negative martingale and Ville gives P_0(ever Λ ≥ A) ≤ e^{−rA}; the MAV-7 bound is the case r ≥ 1, i.e. E_0[e^{W}] ≤ 1 | The synthetic model represents the relevant structure of MAV-1/MAV-7 (weights in [0,1], reception-order discount, union over N proposers); the stress cases are representative of how (i)–(iv) can fail in the real pipeline | H-P6a: the simulator of the test (the code that will compute Λ in P8) reproduces the bound under (i)–(iv). H-P6b: each violation produces a rate above e^{−A} and within its predicted bound e^{−r*A}. H-P6c: for temporal decay the rate grows with the horizon |

**Synthetic model.** Each evidence item has a Gaussian observation whose true log-likelihood ratio Z under H0 is N(−θ, 2θ) (equal-variance Gaussian shift, for which E_0[e^{Z}] = 1 exactly, so r = 1). θ is swept over a small grid; small θ makes overshoot small and the bound nearly tight, large θ shows the slack. Weights ω·ρ^ind ∈ [0,1] are drawn before the value is seen. K_max items per decoy, with K_max increased until the estimated rate changes by less than its Monte-Carlo standard error (truncation can only under-count crossings).

**Thresholds.** A^SPRT and B^SPRT from MAV-3 for each candidate (α_err, β_err). For the illustrative rows of MULTI_AGENT_VERIFICATION §13.1 with N = 3 (computed from MAV-3):

| α_err | β_err | A^SPRT | e^{−A} (per robot) | α_W (team) |
|---|---|---|---|---|
| 0.01 | 0.10 | 5.670 | 0.00345 | 0.01034 |
| 0.05 | 0.10 | 4.060 | 0.01724 | 0.05172 |
| 0.05 | 0.20 | 4.025 | 0.01786 | 0.05357 |
| 0.10 | 0.10 | 3.367 | 0.03448 | 0.10345 |

**Replicates.** R_MC decoys per case, set by the sample-size rule of [TESTING_STRATEGY](../implementation/TESTING_STRATEGY.md) §5.2 with the stable-n definition used by P-4.

- **Test.** One-sided exact binomial test at level a = 0.05 of the bound b: with x_crit(n) the smallest x such that P_b(X ≥ x) ≤ a, the bound is flagged iff X ≥ x_crit(n). This is the same event as "one-sided Clopper–Pearson lower bound > b".
- **Power.** power(n) = P_{2b}(X ≥ x_crit(n)), with 2b the smallest violation the check must catch (§5.2).
- **Stable n.** Power is saw-toothed in n, so R_MC is the smallest n such that power(n′) ≥ 0.8 for every n′ ∈ [n, n + 400]. The window 400 exceeds the saw-tooth period ≈ 1/b of every row below (largest 1/b ≈ 290). The first n with power ≥ 0.8 is shown for reference only.
- **Values** (exact search, python3 -I, N = 3):

| α_err | β_err | b = e^{−A} | first n | R_MC (stable) per robot | b = α_W | first n | R_MC (stable) team |
|---|---|---|---|---|---|---|---|
| 0.01 | 0.10 | 0.00345 | 2,627 | 2,947 | 0.01034 | 874 | 981 |
| 0.05 | 0.10 | 0.01724 | 492 | 588 | 0.05172 | 163 | 184 |
| 0.05 | 0.20 | 0.01786 | 475 | 568 | 0.05357 | 157 | 178 |
| 0.10 | 0.10 | 0.03448 | 245 | 277 | 0.10345 | 75 | 86 |

Synthetic draws are cheap, so a larger R_MC may be used for tighter reported intervals; the pass rule does not change.

**Cases.**

| Case | Violates | Construction | Predicted per-robot rate |
|---|---|---|---|
| N0 nominal, ever-cross | none | Λ accumulates without absorption at B (re-opening allowed) | ≤ e^{−A} |
| N1 nominal, SPRT stop | none | Absorbing at B^SPRT | ≤ N0 rate |
| N2 predictable random weights | none | ω·ρ drawn from [0,1] before each value | ≤ e^{−A} (weights ≤ 1 keep E_0[e^{wZ}] ≤ 1 by Jensen) |
| T-ind team, independent streams | none | N robots, independent evidence | ≤ α_W; close to 1 − (1 − e^{−A})^N |
| T-shared team, shared evidence | none | N robots with one shared evidence set (the CRDT case) | ≤ e^{−A}, i.e. the union bound is loose by ≈ N |
| T-noBonf | design check | per-robot threshold from α_err instead of α_err/N | team rate may exceed α_err; shows why MAV-3 divides by N |
| S1 miscalibration | (i) | LLR scaled by c_mis > 1 (over-confident model) | ≤ e^{−A/c_mis} (r* = 1/c_mis for the Gaussian model) |
| S2 duplicated views | (ii) | each view counted k_dup times with discount ρ_c (binning failure) | ≤ e^{−A/(1+(k_dup−1)ρ_c)}; ρ_c = 1 is the undiscounted case |
| S3 correlated noise | (ii) | AR(1) noise with coefficient a_AR across a robot's views | ≈ e^{−A(1−a_AR)/(1+a_AR)} (long-run-variance approximation, [PROPOSED]) |
| S4 value-dependent weights | (iii) | weight 1 if Z > 0, ω_low < 1 otherwise (down-weighting disagreement) | ≤ e^{−r*A}, r* < 1 solving E_0[e^{r W}] = 1 numerically; if E_0[W] ≥ 0, rate → 1 as K grows |
| S5 value-dependent removal | (iv) | retract items with Z below a cut-off | as S4 with ω_low = 0: E_0[W] > 0, rate → 1 |
| S6 temporal decay | (iv), moving targets | Λ_n = Σ_j e^{−(n−j)/τ} W_j | no time-uniform bound; rate increases with K_max (H-P6c) |

Illustrative predictions (computed for the α_err = 0.05, β_err = 0.10 row, A = 4.060): S1 with c = 1.5, 2, 3 gives bounds 0.067, 0.131, 0.258 against e^{−A} = 0.017. S4 at θ = 0.5 with ω_low = 0.8 and 0.5 gives r* ≈ 0.90 and 0.60 (numerical root of the Gaussian moment-generating condition), hence bounds ≈ 0.026 and 0.088. These are predictions from the formulas above, not simulation results.

**Measurements.** Per case and row: the per-robot and team ever-cross rates with Clopper–Pearson 95 % intervals [ClopperPearson1934]; the overshoot distribution Λ − A at crossing; for S6 the rate as a function of K_max.

**Success / failure criteria.**
- Direction rule (TESTING_STRATEGY §5.2, TEST_PLAN MAV-7 row): a rate *fails* a bound b only if its one-sided Clopper–Pearson *lower* bound at level a exceeds b. A correct implementation therefore fails with probability ≤ a, even when the bound is nearly tight (small θ).
- Nominal cases (N0–N2, T-ind, T-shared) pass unless they fail their stated bound under the direction rule. A failure means the test-statistic implementation is wrong, not that the theory is wrong.
- Negative control: S1 with an overconfident factor c (the deliberately broken variant of TESTING_STRATEGY §5.2) must be flagged, i.e. fail e^{−A} under the direction rule. If it is not flagged, the nominal pass carries no evidence and the check is not accepted.
- Stress cases S1–S5 "fail as predicted" iff they fail e^{−A} under the direction rule AND do not fail their predicted bound e^{−r*A} under the same rule. S3 uses an approximation, so it only needs the first condition and reports the ratio to the approximation.
- S6 passes iff the rate is monotone non-decreasing in K_max (one-sided trend test over the K_max grid).

**Decision triggered.**

| Outcome | Decision |
|---|---|
| All nominal cases pass, all stress cases fail as predicted | The Λ computation is accepted for P8; the stress signatures (rate vs c, k, φ, ω_low, K) are the diagnostic catalogue for P-5 row 1 |
| A nominal case fails (lower CP bound above its stated bound) | Block P-4 and P8 until the Λ computation is fixed (bug) |
| The negative control is not flagged | The check lacks power: increase R_MC or fix the harness; P-4 and P8 stay blocked until the control is flagged |
| A stress case fails its predicted bound e^{−r*A} (lower CP bound above it) | The prediction model is wrong; report it and do not use that signature for diagnosis |
| S6 rate grows materially within the mission horizon | The MAV-7 claim stays restricted to static properties (as stated); moving-target false confirmations are reported separately in P8 as a [HYPOTHESIS] result |
| T-noBonf exceeds α_err | Confirms the Bonferroni share of MAV-3; no change |

**Dependencies.** None on the simulator. Runnable as soon as executable work is approved (CLAUDE rule 3), and required before P-4. It doubles as a property test of M21 in Phase P8 ([TESTING_STRATEGY](../implementation/TESTING_STRATEGY.md)).

**Compute estimate.** Σ_cases R_MC · K_max scalar updates (times N for team cases), plus a one-dimensional root search per S4 setting. This is orders of magnitude below one simulator run.

---

## Open Issues

- P-3 V3 needs the supervisor to name the most contested adjacent pair together with the ordering (T1-3).
- The P-4 design-point rule (one-sided 80 % upper bound) and the worst-case D_eff = m̄ substitute are proposals that need supervisor approval with §13.1.
