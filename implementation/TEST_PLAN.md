# Test Plan

**Status:** [PROPOSED]. Specification. *Update 2026-12-05:* P1 test code exists in `code/tests/` (DECISION_LOG 23; 373 tests pass, [code/README](../code/README.md) §3). Architecture, tolerance rules (§5.1–§5.4) and CI gates are in [TESTING_STRATEGY](TESTING_STRATEGY.md). Symbols: [NOTATION](../mathematical_model/NOTATION.md). Equation catalogue: [MATHEMATICAL_MODEL_REPORT](../reports/MATHEMATICAL_MODEL_REPORT.md).

## 1. Oracle Types

| Code | Oracle | Tolerance rule (TESTING_STRATEGY) |
|---|---|---|
| CF | Closed-form value computed exactly | §5.1 (γ_k bound) |
| DI | Known distribution or Monte-Carlo rate against a bound | §5.2 |
| IN | Invariant that must hold for all inputs (property-based) | exact, or §5.1 for real-valued bounds |
| MR | Metamorphic relation between two runs | exact, or §5.1 |
| BG | Boundary or domain guard (edge input, undefined case) | exact |
| UT | Dimensional-tag check (§5.4) | exact |

## 2. Mathematical Verification: Every Label

All 83 labels of the catalogue. Gate = first phase whose CI gate runs the test (TESTING_STRATEGY §7).

### 2.1 Framework (SYSTEM_FORMALIZATION, INDEPENDENT_INTELLIGENCE)

| Label | Oracle | Test | Gate |
|---|---|---|---|
| SF-1 | MR | Same (ξ_{i,t}, a_{i,t}, o_{i,t+1}) and seed ⇒ bit-identical ξ_{i,t+1}; replaying a logged trajectory reproduces every logged state hash | P2 |
| SF-2 | IN | u is drawn only from goals of the strategy z in force for the macro-step; c is a function of ξ alone (replaying with the same ξ and a different RNG state for π^Q gives the same c) | P2 |
| SF-3 | IN | Instrumented step records operator call order map → verify → trust → recon → mem → learn → lex (right-to-left composition); a read-set audit shows each operator reads only (ξ, a, o) and outputs of earlier operators | P2 |
| SF-4 | CF | With γ_Γ = 1, Γ_e equals the sum of logged R^col(t); with γ_Γ < 1 on a scripted constant reward r over T steps, Γ_e = r(1 − γ_Γ^T)/(1 − γ_Γ) | P4 |
| II-1 | IN | Hash of ξ_{i,0} with the identity, start-pose and seed fields masked is equal for all i; T = 0.5 for every pair at t = 0 (r = s = 0) | P2 |

### 2.2 Reward and learning

| Label | Oracle | Test | Gate |
|---|---|---|---|
| RW-1 | CF, IN | Scripted event log gives the hand-computed R^col; property: \|R^col(t)\| ≤ w_cov·ΔCov_max + w_conf·\|𝒢\| + w_rej·\|𝒢\| + w_fp·\|𝒢\| + c_E·ΔE_max + c_t (bounded per step) | P4 |
| RW-2 | MR | R_i^ind from RW-2 by brute-force recomputation of R^col without robot i's contributions equals RW-3 on every scripted log | P4 |
| RW-3 | CF | Scripted map: two robots reaching one cell at the same step give ΔCov_i^uniq = 0 for both; pivot computed per robot (several items jointly pivotal while each alone is not, per MAV §8) | P4 |
| RW-4 | BG, IN | ρ̂^red = 0 ⇒ α = α_max; ρ̂^red = 1 ⇒ α = α_min; no cell observed in W_ρ ⇒ ρ̂^red keeps its previous value (no division); α ∈ [α_min, α_max], β = 1 − α | P4 |
| RW-5 | CF, BG | Median of a fixture of pilot totals equals the hand value; a zero median is replaced by the structural bound (\|𝒢\|, reachable cells, N·E_max, T_max); s_conf also scales N_fp | P4 |
| RW-6 | CF | n = 5: λ^ROC = (137, 77, 47, 27, 12)/300 = (0.4567, 0.2567, 0.1567, 0.0900, 0.0400), Σ = 1; tie rule n = 3 with ranks 1–2 tied gives (5/12, 5/12, 1/6) = (0.417, 0.417, 0.167); property: λ^ROC is the mean of the vertices v^m and λ_1 ≥ … ≥ λ_n | P4 |
| RW-7 | CF, IN | κ_fp = 1 + π_1 r̂_1/(π_0 α_W) on fixture values; κ_fp > 1 whenever π_1 r̂_1 > 0; w_fp = κ_fp w_conf | P4 |
| CB-1 | CF | With A = λ_A I, b = 0: UCB = η√(φ^⊤φ/λ_A); with η = 0 and θ̂ = θ*, UCB equals the true mean | P4 |
| CB-2 | IN, MR | Argmax returns the best arm when η = 0 and θ̂ = θ*; exact ties are broken by ζ_i and the same seed gives the same choice | P4 |
| CB-3 | MR | Constant per-step reward r over τ_k steps gives G = r for every τ_k (a sum would grow with τ_k) | P4 |
| CB-4 | IN, CF | Property over random φ sequences and γ_b ∈ (0,1): λ_min(A) ≥ λ_A − d·u·‖A‖₂ (A ⪰ λ_A I); with γ_b = 1, θ̂ equals the ridge solution (λ_A I + Σφφ^⊤)⁻¹Σ(G − Ḡ^b)φ; Ḡ^b recursion matches its closed form | P4 |
| RL-1 | CF | Q equals w^⊤ψ on fixture vectors | P4 |
| RL-2 | CF | Known SMDP chain, τ_u > 1: δ equals the hand-computed discounted sum plus γ^{τ_u}Q′ − Q | P4 |
| RL-3 | DI, IN | Fixed policy on the small MDP: w approaches the TD fixed point obtained by a linear solve (sanity, not a convergence claim, CL-3); property: \|w_k\| ≤ w_max element-wise after every update | P4 |
| RL-4 | MR | bid⁺ − bid equals w_max d_q + ε_b for every robot and every task (common shift); CBBA winners are unchanged by the shift; bid⁺ ≥ ε_b (P3 with analytic bids; re-run in P4 with learned bids) | P3, P4 |
| RL-5 | MR, IN | Replay update is unchanged when the stored successor Q′ is perturbed (no bootstrap); ω_ε = 1 for own records and equals the frozen TR-5 weight for peer records; clip holds | P4 |
| HL-1 | MR | Correction is applied to b of z_old with φ_old (not the current arm); with γ_b = 1 and Ḡ^b held fixed, the corrected b equals a from-scratch CB-4 recomputation with the corrected reward; A is unchanged | P4 |
| HL-2 | MR | Correction is applied with ψ_old of the earning goal; equals the change of the RL-3 update under the corrected reward; clip holds | P4 |

### 2.3 Diversity

| Label | Oracle | Test | Gate |
|---|---|---|---|
| BD-1 | CF, BG | Zero counts ⇒ uniform 1/L_d; Σ_ℓ p = 1 for any counts; every p > 0 when ε_L > 0 | P4 |
| BD-2 | CF, IN | JS of identical distributions = 0; JS((1,0) ‖ (0,1)) = ln 2 for the unsmoothed function; property: D_k ∈ [0, ln 2], symmetric in robot order | P4 |
| BD-3 | CF | Scripted P̄ sequence gives the hand-computed D* trajectory; D* moves at every window boundary, including from a clip bound back into the interval; a zero sign keeps the stored direction | P4 |
| BD-4 | CF, DI | Schedule: η = η_init in window 1, η_init + Δη_probe in window 2, actuation from k = 2W_P; on a synthetic plant with known sign of ∂D/∂η (both signs), ŝ_η equals that sign after the probe [HYPOTHESIS for the real system, AB5]; η ∈ [η_min, η_max] | P4 |
| BD-5 | UT, BG | Both sides tagged reward; D̂_after ≥ D^lo ⇒ the threshold is 0 (P4: unit and boundary only); adoption gating end-to-end with M20 transfer (P7) | P4, P7 |

### 2.4 Trust, sharing, transfer

| Label | Oracle | Test | Gate |
|---|---|---|---|
| TR-1 | CF, IN | r = s = 0 ⇒ T = 0.5; T ∈ (0,1) for all r, s ≥ 0 | P5 |
| TR-2 | CF, IN | Constant w_o = 1 consistent checks: r_k = (1 − λ_T^k)/(1 − λ_T); property: r + s ≤ max w_o/(1 − λ_T); unchecked items leave r, s unchanged | P5 |
| TR-3 | CF, MR, BG | n_obs = 0 ⇒ Q^ev = 0; value ∈ [0,1); Q^ev stored at reception does not change as simulated time advances (frozen) | P5 |
| TR-4 | CF, BG | d_ctx = 0 ⇒ C = 1; d_ctx = σ_ctx ⇒ C = e^{−1/2}; d_ctx for a pure-translation transform equals √tr(Σ_T); σ_ctx looked up per class | P5 |
| TR-5 | IN | ω ∈ [0,1]; conf ≡ 1 and c^int not applied for target evidence | P5 |
| TR-6 | MR | Belief after messages arriving in any order, with duplicates, equals λ_0 + Σ over unique ids (recomputation, not increment) | P5 |
| TR-7 | CF | Fixture where j's evidence alone moves Λ across A^SPRT: Λ^{−j} < A^SPRT ⇒ no check of j's evidence (no self-confirmation); fixture with Λ^{−j} ≥ A^SPRT applies TR-2 with the sign verdict | P5 |
| KS-1 | IN, UT | VoI ≥ 0 for confirming and contradicting evidence; tagged reward | P5 |
| KS-2 | IN, DI | κ ∈ [0, κ_max] after every update; on synthetic y = κ* x + noise with κ* inside the box, κ approaches the least-squares slope (sanity) | P5 |
| KS-3 | IN, MR | Σ cost ≤ B for every random instance; only positive-net pairs selected; on small instances, greedy value is reported against an exact solution (no approximation bound is claimed) | P5 |
| KS-4 | BG, UT | Truth table at the threshold θ_query(z^info); uncertainty converted per topic type to reward | P5 |
| KS-5 | CF, IN | KL ≥ 0; = 0 iff ρ^ind·LLR = 0; positive for LLR of either sign; matches the Bernoulli KL formula on fixture values | P5 |
| KS-6 | BG, IN | y_obs ∈ [−y_max, y_max] (symmetric clip per the mechanism file, see §5); used = 0 or decision-changed = 0 ⇒ y_obs = 0; an item whose W_KS post-use window is truncated by episode end is excluded from the κ_type fit (fixture: use at T_end − W_KS + 1 leaves κ_type unchanged) | P5 |
| KT-1 | CF, UT | Equal contexts ⇒ app = 1; app ∈ [0,1]; Û tagged reward (×H_use for g3/g4) | P7 |
| KT-2 | CF | Argmax on a fixture of candidates with costs | P7 |
| SI-1 | DI, MR | w_x = true weights on a synthetic linear model ⇒ Ĝ_gain^off > 0 for i's noisy w_i at fixed seed; swapping w_i and w_x flips the sign of the error difference | P7 |
| SI-2 | DI | Under equal block means, the rejection rate over M replicates is ≤ a_trial (§5.2 direction rule); the t statistic matches a reference Welch computation on fixture data | P7 |
| SE-1 | CF, BG | Switch only if the margin λ_sw is exceeded; candidates with n < n_sw excluded; nearest-cluster fallback | P7 |
| SE-2 | CF, DI | Hand series gives the hand-computed g_k and alarm step; stationary synthetic stream: false-alarm frequency reported; step change: alarm after the change | P7 |
| SE-3 | MR | λ_ewc = 0 or F = 0 reduces to RL-3 exactly | P7 |

### 2.5 Coordination

| Label | Oracle | Test | Gate |
|---|---|---|---|
| NC-1 | CF | Exhaustive truth table for N = 3 (quorum 2): participants × YES count × veto | P5 |
| NC-2 | IN | Model-checked random schedules (partitions, loss, reordering, delays, clock offsets ≤ δ_clk): never two DECIDEs with contradictory content on one key; a PROPOSE made before a DECIDE cannot pass after it (compare-and-set); locks released on DECIDE or T_lock. A separate, non-gating run with offset > δ_clk documents the assumption | P5 |
| MP-1 | UT, CF | ΔÛ_meet tagged reward (total); hand value on fixture | P5 |
| MP-2 | UT, BG | C_meet tagged reward; r̄_R < r̄_R^pause ⇒ opportunity term = 0 (never negative) | P5 |
| MP-3 | CF | A safety trigger starts a meeting regardless of cooldown; otherwise both the value condition and the cooldown are required | P5 |

### 2.6 Memory and knowledge

| Label | Oracle | Test | Gate |
|---|---|---|---|
| MM-1 | IN, MR | prio ∈ [0,1] for ν in the simplex; multiplying all raw \|δ\| by a positive constant leaves every prio unchanged (rank-based) | P7 |
| KR-1 | CF, MR | Truth table at θ_esc, θ_conf; for the evidence class, changing λ_0 leaves the escalation decision unchanged (threshold on Λ) | P7 |
| (HPSM) | IN | CRDT joins are commutative, associative, idempotent; random partitions with reordering and duplication ⇒ equal replicas after anti-entropy; vector clock: seq 5 delivered before seq 4 keeps seq 4 and advances vc only when the gap fills; compaction summary is unweighted (no ω inside) | P7 |

The (HPSM) row is not one of the 83 labels; it covers the CRDT rules of [PRIVATE_SHARED_KNOWLEDGE](../mathematical_model/PRIVATE_SHARED_KNOWLEDGE.md).

### 2.7 Language and communication

| Label | Oracle | Test | Gate |
|---|---|---|---|
| EC-1 | BG, IN | Truth table at θ_inv; no invention when a usable word exists; property over random invention schedules: no two robots create the same word (partitioned code space) | P6 |
| EC-2 | CF, BG | Posterior sums to 1 when Z_j(w) > 0; Z_j(w) = 0 (unknown word, or all priors 0) ⇒ ẑ = ∅, c^int = 0 and a verbose resend request, never an arbitrary argmax | P6 |
| EC-3 | IN | ς ∈ [0,1] after every update; hearer failure update never lowers a score above ς_0; δ_+^eff ≥ 0 | P6 |
| VM-1 | CF, IN | Truth table; safety-critical scopes are never promoted (property) | P6 |
| VM-2 | CF | n_succ = n_use = n ⇒ LB = q^{1/(n+1)} (quantile of Beta(n+1, 1)); n_use = 0 ⇒ LB = q; LB increases with n_succ at fixed n_use | P6 |
| SC-1 | BG, CF | \|𝒲^sh\| = 0 ⇒ Δ^sem = 0; scripted decodings give the hand value; range [0,1] | P6 |
| SC-2 | IN | p^sync ∈ [p_min^sync, 1] | P6 |
| CR-1 | CF | All ACKs from q̂_0: q̂_t = 1 − (1 − β_q)^t (1 − q̂_0); no ACKs: q̂_t = (1 − β_q)^t q̂_0 | P5 |
| CR-2 | IN, BG | c^int ∈ [0,1]; unknown version ⇒ 0; decode failure ⇒ 0 | P5 |
| CR-3 | CF, BG | Critical type ⇒ p^ver = 1; non-critical with q̂ < q_min ⇒ 0; range [0,1] | P5 |
| MO-1 | BG | n_h = 0 ⇒ profile chosen before any compared profile (+∞ bonus), each untried profile played once; n_c is the sum over profiles of the same cluster; no division by zero | P5 |

### 2.8 Verification, failure, mapping

| Label | Oracle | Test | Gate |
|---|---|---|---|
| MAV-1 | MR | Recomputation over unique non-retracted ids; relay loop A → B → C → A leaves λ unchanged | P8 |
| MAV-2a | CF, DI | Equal-variance Gaussian stage scores: LLR equals the closed-form ln ratio; calibration on correctly specified synthetic data returns c_LLR whose interval covers 1 | P1 (emulator), P8 |
| MAV-2b | MR | ρ^ind ordered by reception: a late-arriving earlier observation does not change the weights of already counted items | P8 |
| MAV-3 | CF, BG | N = 3, α_err = 0.05, β_err = 0.10: α^rob = 1/60, β^rob = 1/30, A^SPRT = ln 58 ≈ 4.0604, B^SPRT = ln(2/59) ≈ −3.3844; inputs with α^rob + β^rob ≥ 1 are rejected; B < 0 < A otherwise | P8 |
| MAV-4 | CF | State machine fixture: verification is requested only inside (B, A) and with max V_j > 0; otherwise VerificationPending until budget, then Unverified | P8 |
| MAV-5 | CF, BG | P_D = P_FA ⇒ EIG = 0; P_D = 1, P_FA = 0 ⇒ EIG = H_b(p); EIG ∈ [0, H_b(p)]; P(pos) = 0 or P(neg) = 0 contributes 0 | P8 |
| MAV-6 | UT, MR | V_j tagged reward; access = 0 or battery infeasible ⇒ excluded; at initialisation, Q_j(verify g) with w_0 equals V_j on the normalised features | P8 |
| MAV-7 | MR, DI | Changing λ_0 changes no SPRT decision; **Ville Monte-Carlo**: synthetic decoys (H0 scores from the known density, c_LLR = 1, ω = 1, distinct viewpoints) run to a long horizon; the fraction that ever reaches A^SPRT must not significantly exceed e^{−A} = α^rob/(1 − β^rob) (§5.2 direction rule); the team union over N proposers against α_W; negative control with an overconfident c_LLR must be flagged | P8 |
| MAV-8 | CF, MR | **Equivalence:** for every n ≤ n_grid and x ∈ {0…n}: U_CP(x, n; a) ≤ α_W ⇔ Σ_{k≤x} C(n,k) α_W^k (1 − α_W)^{n−k} ≤ a (exact binomial test of H0: p ≥ α_W); x = n ⇒ U = 1 (fail); x = 0 passes iff n ≥ ln a / ln(1 − α_W), which reproduces the "smallest n that can pass" column of §13.1 (289, 57, 55, 28); D_eff = 1 reduces to the plain bound and D_eff > 1 never lowers it; the cluster bootstrap on a fixture with known ICC | P8 |
| MAV-9 | CF | Hand value on fixture inputs; increasing α_err (β_err fixed) does not lower the π_0 C_FP α_W term | P8 |
| FR-1 | BG, CF | Δt with u up to 10³: φ finite, monotone in Δt, no underflow; for large u, ln erfc(u) agrees with −u² − ln(u√π) with relative gap shrinking as u grows; σ_h = 0 ⇒ σ_min used | P8 |
| FR-2 | CF, BG | Laplace smoothing equals (n + 1)/(n_H + B_m) on count fixtures; posterior ∈ (0,1) strictly even with a bin unseen in calibration | P8 |
| FR-3 | UT, BG | U_assist tagged reward; battery infeasible or safety objection ⇒ no assist | P8 |
| FR-4 | UT, CF | V_rec tagged reward (κ·Δ̄ converts counts); n̂^miss equals the vector-clock gap on fixture | P8 |
| CS-1 | CF, MR | Consistent synthetic pose graph (zero residual) ⇒ ground truth recovered within the solver's stated convergence criterion; one injected outlier inter-robot closure ⇒ solution stays within the same criterion of the outlier-free solution (framework conformance) | P3 |
| CS-2 | BG, MR | All ω = 0 ⇒ L_W = L_0; each L_i^sub clamped before fusion; duplicated replication of one submap does not change L_W; result ∈ [L_min, L_max] | P3 |
| CS-3 | MR | After a loop closure changes T^{Wi}, every derived p_W(e) moves by the same transform; a global rigid transform applied to the frame moves all positions identically | P3 |

**Coverage: 83 / 83 labels**, plus the (HPSM) CRDT row.

## 3. Defect Regression Tests

One test per defect of [CONSISTENCY_AUDIT](../reports/CONSISTENCY_AUDIT.md) §9, named by its audit identifier. Each test is written to fail on the pre-fix formula.

### 3.1 Round 1 (A18)

| Defect | Regression test (fails on the old form) |
|---|---|
| A18 #1 BD-3 target never moved | Scripted P̄ sequence: D* changes at the first window boundary and after touching a clip bound |
| A18 #2 BD-4 sign | Synthetic plants with both signs of ∂D/∂η: η moves toward D* in both (sign estimate), never drifts to a bound while D falls |
| A18 #3 RL-4 per-robot shift | Shift identical across robots; CBBA winners unchanged by the shift |
| A18 #4 MP-1/MP-3 rate vs. total | Unit tags of ΔÛ_meet and C_meet are both reward; a rate-tagged operand raises |
| A18 #5 KT-1 units | Û tagged reward |
| A18 #6 SI-1 vs. BD-5 units | BD-5 compares reward with reward; an SI-1 squared-error operand in BD-5 raises |
| A18 #7 KS-1 sign | VoI ≥ 0 for contradicting evidence (KS-5 KL) |
| A18 #8 KS-2 units | y_obs tagged reward (KS-6 window amount), not a 0/1 flag |
| A18 #9 MO-1 domain | n_h = 0 handled by the +∞ bonus; no division by zero |
| A18 #10 FR-1 domain | σ_h = 0 uses σ_min; long silence gives finite φ |
| A18 #11 FR-2 domain | Unseen bin gives a posterior strictly in (0,1) |
| A18 #12 FR-3 units | U_assist tagged reward |
| A18 #13 SPRT on posterior | Changing λ_0 changes no decision (MAV-7) |
| A18 #14 KR threshold | KR-1 and the evidence resolver compare Λ, not λ |
| A18 #15 pivot definition | Pivot by per-robot removal with ρ^ind re-applied; jointly pivotal items detected; simple subtraction differs on the fixture |
| A18 #16 re-confirmation loophole | Re-opened then re-confirmed target earns no second N_conf |
| A18 #17 double time decay | With τ_temp^prop = ∞, a stored item's ω does not change as t_now advances (Q^ev frozen at reception) |
| A18 #18 trust self-confirmation | TR-7 leave-one-out fixture: evidence that alone crossed the threshold earns no consistent credit |
| A18 #19 CS-2 without ω | Setting ω_{fi}^{map} = 0 removes submap i's contribution |
| A18 #20 rumour amplification | Relay loop leaves beliefs unchanged (MAV-1) |
| A18 #21 private ω in compaction | Sealed summary contains no ω; two receivers with different trust derive different weighted beliefs from the same summary |
| A18 #22 vector-clock loss | Seq 5 before seq 4: both integrated, vc advances after 4 arrives |
| A18 #23 unsafe concurrent votes | NC-2 property: no robot holds YES on two open ballots of one key; no contradictory DECIDEs |
| A18 #24 off-policy replay | RL-5 update independent of the stored successor Q′ |
| A18 #25 delayed correction arm | HL-1 updates z_old's b, HL-2 uses ψ_old; current arm untouched |
| A18 #26 MAV-6 vs. RL features | At initialisation Q_j(verify g) with w_0 equals V_j on normalised features |
| A18 #27 RW-4 division by zero | No observed cell in W_ρ keeps the previous ρ̂^red |
| A18 #28 EC-2 0/0 | Z_j(w) = 0 gives ẑ = ∅ and a resend request |
| A18 #29 SC-1 empty vocabulary | \|𝒲^sh\| = 0 gives Δ^sem = 0, no 0/0 |
| A18 #30 CB-4 bound and cost | Property λ_min(A) ≥ λ_A − d·u·‖A‖₂ after discounted updates; per-macro-step update cost measured to scale as d_b³, not d_b² (the discounted update is not rank-1) |
| A18 #31 RW-1 time cost in CB-3 | Adding the same constant to every per-step reward (the c_t·Δt term) leaves the CB-2 choice sequence unchanged at fixed seed (centring) |
| A18 #32 CB-4 negative-reward optimism | η = 0, identical arms with a constant negative reward: after centring all θ̂^⊤φ equal, so no unchosen arm is preferred because of shrinkage alone |
| A18 #33 MAV-5 0/0 | P(pos) ∈ {0, 1} gives a finite EIG through the 0·H_b = 0 convention |
| A18 #34 battery and slope features | Negative battery margin clipped into [0,1]; slope-sign feature takes only {0, ½, 1} |
| A18 #35 MO ROC symbol and ties | ROC weights in MULTI_OBJECTIVE_COMMUNICATION use λ_r^ROC, distinct from the risk price λ_r in the logged schema; tied objectives receive equal (mean) weight |
| A18 #36 MO f_cost range | f_cost ∈ [0,1] for online values outside the pilot range, including negative raw cost |
| A18 #37 SE-2 reset | After an alarm or a Replace, g and the running mean are reset; a step change after the reset raises a new alarm, a stationary stream does not re-alarm immediately |
| A18 #38 alignment claim | Per-step fixture: with others' contributions fixed, R_i^ind and R^col change by the same amount (RW-2); no test asserts alignment for the episode-level Γ_e |
| A18 #39 TR-4 distance | d_ctx = √tr(J Σ_T J^⊤) in metres on a pure-translation fixture equals √tr(Σ_T) |
| A18 #40 KS-1 entropy | Uncertainty uses H_b(σ(λ)); λ = 0 gives ln 2, and large \|λ\| gives values near 0 (not an entropy of the raw log-odds) |
| A18 #41 KS-4 mixed units | κ_query held per topic type; a target-entropy value multiplied by the map-type κ raises a unit-tag error |
| A18 #42 bid freezing | Bids are frozen within a CBBA round: a Q update during the round does not change the bids already sent (RL-4) |
| A18 #43 SI-2 autocorrelation | Synthetic AR(1) rewards with equal means: rejection rate of the block-means test is not significantly above a_trial (§5.2 direction rule); a per-step Welch control is expected to be flagged |
| A18 #44 EC-3 negative step | δ_+^eff < 0 input is clipped to 0; the hearer update ς ← max(ς, ς_0) never lowers a score |

### 3.2 Round 2 (A19)

Items #7–#17 follow the order of the list in CONSISTENCY_AUDIT §9.2 (cross-checked: #10 is the NC compare-and-set, #13 the CS-2 per-submap clamp, as cited in the mechanism files).

| Defect | Regression test (fails on the old form) |
|---|---|
| A19 #1 RW-7 posterior bound | κ_fp equals the frequentist form for fixture (π_0, π_1, r̂_1, α_W), independent of λ_0 and trust weights |
| A19 #2 netting reversals | N_fp charged once per association cluster to the confirmation's pivots; an honest contradicting robot is not charged |
| A19 #3 SPRT assumptions | conf ≡ 1 for target evidence; a value-based RETRACT of target evidence is refused; ρ^ind ordered by reception |
| A19 #4 union over proposers | A^SPRT uses α_err/N (MAV-3 fixture); Ville Monte-Carlo checks the team union against α_W |
| A19 #5 FR-4 units | V_rec tagged reward |
| A19 #6 MP-2 sign | r̄_R < 0 gives a non-negative opportunity cost |
| A19 #7 shared scale | N_fp scaled by s_conf (RW-5), so w_fp/w_conf = κ_fp in count units |
| A19 #8 split-hypothesis loophole | Two hypotheses of one association cluster earn one N_conf |
| A19 #9 BD index edge cases | BD-3 first update at k = W_P, BD-4 actuation from k = 2W_P; repeated probe if the first sign is 0 |
| A19 #10 NC lock release | A PROPOSE carrying a stale DECIDE ballot is voted NO; lock released on DECIDE or T_lock |
| A19 #11 HL-1 approximation | HL-1 residual against a full recomputation stays within the stated O((1 − γ_b)ΔR/τ_old) order on fixtures (reported, documented as first-order) |
| A19 #12 KS-6 censoring | y_obs clipped symmetrically; a noise-only fixture gives a mean y_obs near 0, not biased upward |
| A19 #13 CS-2 per-submap clamp | A saturated submap cannot push L_W beyond what its clamped value allows |
| A19 #14 σ_ctx per class | TR-4 looks up σ_ctx by evidence class |
| A19 #15 compaction timing | Compaction only at episode end for quorum-decided targets; no in-episode compaction |
| A19 #16 pseudocode reversal branch | Scripted Confirmed → re-opened → Rejected sequence follows the pseudocode branch and the RW netting rule |
| A19 #17 symbol collisions | Logged field names for Λ_i vs. Λ_{i,g}, D_eff and n_dec are distinct (schema test) |

## 4. Scenario Catalogue (integration and system)

Each scenario is a fixture of map, placements and fault schedule. Expected outcomes are observables in the M25 logs. Where an outcome is a rate, it is tested by the §5.2 rules of TESTING_STRATEGY; levels for comparative claims stay with [STATISTICAL_ANALYSIS](../experiments/STATISTICAL_ANALYSIS.md).

| ID | Scenario | Setup | Expected observable outcomes |
|---|---|---|---|
| SCN-01 | Nominal | 3 robots, connected, nominal loss, few decoys | No invariant violation; every target ends Confirmed, Rejected or Unverified; M-MAPC (a) above its P3 level; replicas equal at mission end |
| SCN-02 | Partition mid-negotiation | Split {1} vs. {2, 3} after PROPOSE, heal later | At most one DECIDE per key; the minority side records only local conclusions; no contradictory DECIDE after healing |
| SCN-03 | Partition mid-anti-entropy | Cut during delta streaming, reorder relayed updates | Vector clocks stay contiguous; after healing, equal replicas; no evidence id counted twice |
| SCN-04 | Long partition | Each side explores alone, then reconnects | Delta streamed in priority order within the per-window fraction of B; safety traffic never delayed; lexicon digests exchanged; M-SEM (Δ^sem) returns to its band |
| SCN-05 | Faulty peer: corrupted evidence | One robot reports inverted stage scores | Its target-evidence trust falls (TR-7 checks); no decoy Confirmed by its evidence alone; honest robots not penalised |
| SCN-06 | Faulty peer: degraded strategy | One robot shares a poor strategy or experience records | Transfer gates reject it (SI-2); receivers' M-KTE not negative beyond its CI |
| SCN-07 | Robot failure during a meeting | Battery death of one robot mid-meeting | Failure detector raises φ above Φ_susp; FR-2 classifies failure, not comm loss; CBBA reallocates its tasks; meeting completes with quorum or aborts cleanly |
| SCN-08 | Comm loss vs. failure | Robot alive but out of range for a long silence | FR-1 finite; classified as comm loss; FR-3 assist only if positive value; vector-clock gap recovered on reconnection |
| SCN-09 | Decoy-heavy | Many decoys per episode, small m̄ for the P8 design | M-FPR within the MAV-8 rule on held-out seeds; recall and Unverified rates reported alongside (no trivial pass) |
| SCN-10 | Bandwidth-limited | Budget B reduced, loss raised | KS-3 budget never exceeded; safety types never compressed; CR-3 echoes suppressed at low q̂; M-COMM reported |
| SCN-11 | Loop-closure jump | Scripted inter-robot closure that shifts a submap | Derived target and place positions move consistently (CS-3); place words trigger vocabulary modification; no false reconciliation conflict |
| SCN-12 | Clock offset | Offsets inside δ_clk (gating) and beyond (documentation only) | Inside: NC-2 safety holds; beyond: the run records whether safety is lost, documenting the assumption |
| SCN-13 | Soak | Long multi-episode run on a training map family | Zero invariant violations; memory within capacities; no unbounded growth of G-Sets after compaction |

## 5. Gaps and Notes

1. **Source of truth.** Where a catalogue row and a mechanism file differ, tests follow the mechanism file ([ADAPTIVE_KNOWLEDGE_SHARING](../mathematical_model/ADAPTIVE_KNOWLEDGE_SHARING.md) is an example: KS-6 uses the symmetric clip [·]_{−y_max}^{y_max} after A19 #12).
2. **Hypotheses, not guarantees.** BD-4 sign estimation, RL-5 behaviour-policy bias, the SPRT bound for moving targets and coupled-learner stability (CL-3) are tested as hypotheses: the tests report behaviour on synthetic instances and do not gate on a convergence claim.
3. **CS-1** is tested as conformance of the selected C-SLAM framework; its tolerance is the framework's own convergence criterion, quoted in the test.
