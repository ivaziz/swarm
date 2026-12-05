# Hybrid Reward Model

**Decision:** D6 · **Status:** form [APPROVED]; components and weight rule [PROPOSED]; weight rule needs [SUPERVISOR] approval (CL-4).

## 1. Purpose

Define R_i(t) = α_i(t) R_i^ind(t) + β_i(t) R^col(t) with α_i + β_i = 1 so that (a) individual effort is credited, (b) team success dominates, and (c) robots cannot raise their reward by competing harmfully or by manipulating the weights.

## 2. Established Basis

Difference rewards (the team objective minus the team objective with agent i's contribution removed, Γ − Γ_{−i}) are aligned with the team objective and more sensitive to agent i's actions than the global reward [Wolpert2001; Agogino2008].

## 3. Collective Reward R^col

The team reward is a sum of event-based terms, all computable from the merged team record at the end of each step. In simulation it is computed from ground truth for evaluation, and online from each robot's own replica 𝓚_i for learning.

R^col(t) = w_cov·ΔCov(t) + w_conf·N_conf(t) + w_rej·N_rej(t) − w_fp·N_fp(t) − c_E·ΔE(t) − c_t·Δt      (RW-1)

| Term | Meaning | Unit before weighting |
|---|---|---|
| ΔCov(t) | Newly mapped free/occupied area (cells) by the team at t | cells |
| N_conf(t) | *First* confirmations at t, counted per association cluster (all hypotheses that KR links to one physical object). Re-confirming a re-opened target or a duplicate hypothesis earns nothing [PROPOSED; closes re-confirmation and split-hypothesis loopholes, audit A18 #16, A19 #8]. | count |
| N_rej(t) | First correct rejections at t, per association cluster (same rule) | count |
| N_fp(t) | Clusters whose first confirmation (counted in N_conf) is later found false. A cluster counts once. It is charged to the macro-step of the confirmation (§9.1), so a false confirmation nets w_conf − w_fp exactly once; there is no separate netting of the reversal. In RW-3 it is attributed to the robots that were pivotal for the *confirmation*, never to the robot whose contradiction revealed it, so honest contradiction is not punished. | count |
| ΔE(t) | Team energy consumed at t | J |
| Δt | Step duration | s |

**Weights.** w_cov, w_conf, w_rej, w_fp, c_E, c_t are **task-priority weights**, not learned parameters. They are fixed per experiment from a stated priority ordering (e.g., confirming a true target ≫ covering one cell). They are calibrated by normalising each term to its expected per-episode range in pilot runs, so that each term has a comparable scale ([EXPERIMENTAL_DESIGN §5](../experiments/EXPERIMENTAL_DESIGN.md)). Sensitivity to these weights is reported.

**Dimensional consistency.** Each weight has unit "reward per unit of its term", so R^col is dimensionless reward.

**Boundedness.** ΔCov ≤ N·(sensor footprint area / cell area), and the counts are ≤ |𝒢|, so R^col is bounded per step.

## 4. Individual Reward R_i^ind (difference reward)

R_i^ind(t) = R^col(t) − R^col_{−i}(t),                          (RW-2)

where R^col_{−i}(t) is the team reward recomputed *as if robot i's contributions at t were absent*. Because RW-1 is a sum of attributable events, RW-2 has a closed form:

R_i^ind(t) = w_cov·ΔCov_i^uniq(t) + w_conf·N_conf,i^pivot(t) + w_rej·N_rej,i^pivot(t) − w_fp·N_fp,i^pivot(t) − c_E·ΔE_i(t),     (RW-3)

- ΔCov_i^uniq: cells first observed at t by robot i and by no other robot at t. This ignores coverage that a teammate would have obtained anyway at the same step.
- N_·,i^pivot: transitions for which i's evidence was *pivotal*, meaning that without i's evidence the log-odds would not have crossed the SPRT threshold at t ([MULTI_AGENT_VERIFICATION](MULTI_AGENT_VERIFICATION.md)).
- The time-cost term cancels, because time passes regardless of i.

**Approximation note.** RW-3 is the *one-step* counterfactual. It ignores that, without i, others might have acted differently later. This is the standard practical approximation for difference rewards [Agogino2008].

**Why this blocks harmful competition.** Robot i gains ΔCov_i^uniq only for cells *nobody else* covered. Racing a teammate to the same frontier therefore gives zero unique coverage, while the team still pays the energy cost. Duplicated effort is penalised, not rewarded.

## 5. Weight Rule α_i(t) (clarification CL-4)

**Problem.** If α_i were learned by the same policy that maximises R_i, the policy could raise α_i whenever R_i^ind > R^col, which is reward manipulation.

**Proposed rule.** α_i is a bounded, deterministic function of *measured team redundancy*. It is not a function of i's own reward:

α_i(t) = α_max − (α_max − α_min)·ρ̂_{i,t}^red,  β_i(t) = 1 − α_i(t)     (RW-4)

ρ̂_{i,t}^red = (cells observed by ≥2 robots within window W_ρ) / (cells observed within W_ρ), as estimated by robot i from its replica. If no cell was observed within W_ρ (robot stationary or holding), ρ̂_{i,t}^red keeps its previous value, with ρ̂_{i,0}^red = 0.

- High redundancy ⇒ robots are getting in each other's way ⇒ more weight on R^col (team view).
- Low redundancy ⇒ robots are well spread ⇒ more weight on individual credit, which speeds learning because R_i^ind has lower variance with respect to i's own actions [Agogino2008].
- Constraints: 0 < α_min ≤ α_max < 1, so both terms always contribute. ρ̂ ∈ [0,1] ⇒ α ∈ [α_min, α_max].
- **Manipulation analysis.** A robot could lower α_i by *creating* redundancy, but redundancy reduces ΔCov_i^uniq and costs energy, so it lowers R_i. No incentive exists, assuming w_cov > 0. This is an argument, not a proof. It is tested in the "reward-hacking probe" experiment ([ABLATION_STUDIES](../experiments/ABLATION_STUDIES.md) AB1-c).

**Minimal-viable alternative.** A fixed α (constant over time), selected by grid search over pilot runs. This is the default for Phase 4 and is compared with RW-4.

**Extension.** Exact Shapley credit. With N = 3 there are only 2³ = 8 coalitions, so in *simulation* exact Shapley values of the episode-level team utility are computable by counterfactual re-simulation. They are used offline only, as an *analysis tool* to check that RW-3 credits robots consistently.

## 6. Relationship to Other Equations

- R_i feeds both learners: bandit reward for a macro-step = the undiscounted reward rate G_{i,k} of CB-3 ([CONTEXTUAL_BANDITS](CONTEXTUAL_BANDITS.md)), and the TD target in [REINFORCEMENT_LEARNING](REINFORCEMENT_LEARNING.md).
- N_·^pivot depends on verification ([MULTI_AGENT_VERIFICATION](MULTI_AGENT_VERIFICATION.md)).
- ρ̂^red also feeds diversity regulation ([BEHAVIORAL_DIVERSITY](BEHAVIORAL_DIVERSITY.md)) as a performance signal.

## 7. Computational Cost

RW-3 needs per-cell "first observer" bookkeeping, which costs O(cells updated per step), plus pivot checks O(|targets updated|). That is negligible.

## 8. Limitations

- Online, each robot computes R^col from its own possibly incomplete replica. Rewards are therefore *noisy estimates* during disconnection, and they are corrected after reconciliation by delayed reward adjustment (the bandit and RL use the corrected value when the record arrives, within a bounded delay window).
- N_fp is only known with delay, or only in simulation. Online, a proxy is used: Confirmed targets later contradicted by peers.

## 9. Parameters and Calibration

| Parameter | Calibration |
|---|---|
| w_cov, w_conf, w_rej, w_fp, c_E, c_t | Derived by §9.1 (RW-5 … RW-7) from the priority ordering. No free numerical constant. |
| α_min, α_max | Grid over {0.1,…,0.9} in pilot runs, selected on validation maps, reported on held-out test maps |
| W_ρ | Set to the median macro-step length observed in pilots |

### 9.1 Weight Derivation from the Priority Ordering (resolves G-1) [PROPOSED; requires supervisor approval as part of T1-3]

**Problem.** RW-1 needs numbers, but the team states only an ordering. The learners (CB-3, RL-2/3, RW-3) need a *scalar, linear* reward, so the conversion must give one fixed weight per term.

**Ranked set.** 𝓡 = {conf, rej, cov, E, t}, so n = |𝓡| = 5. Each element is a term of RW-1, and rank(k) ∈ {1,…,n} gives its priority, with 1 the most important. The rank sets importance only; the sign comes from RW-1. N_fp is **not ranked**: its weight is tied to w_conf by RW-7, because ranking cannot make a false confirmation unprofitable (see below).

**Proposed ordering [PROPOSED, SUPERVISOR].** conf ≻ rej ≻ cov ≻ E ≻ t. Rationale:
- The mission objective is to find and *verify* vehicles (PROJECT_OVERVIEW). Correct rejection of decoys is the other half of verification, and it frees verification budget.
- Coverage is instrumental: it creates the opportunities to detect targets.
- Energy is a hard resource, and running out of it ends a robot's contribution.
- The time cost matters least: it cancels in RW-3 and shifts all bandit arms equally in CB-3, so it acts only through the RL option durations.

The supervisor may replace this ordering. RW-5 … RW-7 apply to any ordering, including ties.

**Scale per term (robust magnitude, not range).** Let X_k^{(e)} be the episode total of term k in pilot episode e = 1…E_p, run under a frozen reference policy π_ref (the minimal-viable variant with learners at their initial state, ALG-0). Then:

s_cov = median_e Σ_t ΔCov(t),  s_conf = median_e Σ_t N_conf(t),  s_rej = median_e Σ_t N_rej(t),  s_E = median_e Σ_t ΔE(t),  s_t = median_e T^{(e)}      (RW-5)

- N_fp is scaled by s_conf, the scale of the confirmations it penalises, so that the ratio w_fp/w_conf stays in raw count units, which RW-7 needs.
- If a median is 0, the structural mission bound replaces it: |𝒢| for targets, the reachable-cell count for coverage, N·E_max for energy, T_max for time. These are mission parameters, not tuned constants.
- A range would be the wrong scale here. It measures spread across episodes, not typical magnitude, and it is unstable for rare terms.
- The scales are frozen in the versioned config (EXPERIMENTAL_DESIGN §5 step 6).
- **Schedule.** Target terms need verification (P8) before their pilot scales exist. Until then, P4–P7 use the structural-bound scales and κ_fp with r̂_1 = 1 (most deterrent). All scales and κ_fp are re-derived after P8 calibration and frozen before P10 [PROPOSED, CL-12].

**Rank-order-centroid weights** [Barron1992; BarronBarrett1996; Hatefi2023]:

λ_r^ROC = (1/n) Σ_{l=r}^{n} 1/l,  w_k = λ_{rank(k)}^ROC / s_k  for k ∈ 𝓡 (w_cov, w_conf, w_rej, c_E, c_t)      (RW-6)

- For n = 5: λ^ROC = (0.4567, 0.2567, 0.1567, 0.0900, 0.0400). These are computed from the formula, not chosen.
- **Why ROC.** The set of weight vectors consistent with the ordering is the simplex S_n = {λ : λ_1 ≥ … ≥ λ_n ≥ 0, Σλ = 1}. Its vertices are v^m = (1/m)(1,…,1,0,…,0), for m = 1…n: any λ ∈ S_n equals Σ_m m(λ_m − λ_{m+1}) v^m, with non-negative coefficients summing to 1. λ^ROC is the mean of these vertices, i.e. the **centroid** of S_n [Llamazares2024; Hatefi2023]. It therefore minimises the expected squared error when nothing beyond the ordering is known. It has no free parameter, and it is already the rule used for communication objectives (MULTI_OBJECTIVE_COMMUNICATION §4).
- **Ties** [PROPOSED]. A tie block at ranks r…r+m−1 removes the vertices v^r … v^{r+m−2}. The weight vector is the mean of the remaining vertices. Example, n = 3 with the first two tied: (0.417, 0.417, 0.167).
- **Meaning.** Under π_ref, each ranked term k contributes about λ_k of a typical episode's reward, because each has its own scale s_k. Σλ = 1 fixes only the overall reward scale, which interacts with α_q. It changes neither the bandit's argmax nor the greedy RL policy.

**False-positive weight from the error requirement.** A false confirmation nets w_conf − w_fp (table above). Let φ̄_fp be the fraction of first confirmations that are false. Confirming is profitable in expectation iff φ̄_fp < w_conf/w_fp, so w_fp ≤ w_conf would make confirming everything profitable.

We set the break-even point at the false fraction that the verification requirement allows. By MAV-7, each placed decoy is Confirmed with probability at most α_W. With π_0, π_1 the decoy and real-target base rates (MAV-9) and r̂_1 the pilot recall (fraction of real targets Confirmed under π_ref), the allowed false fraction is

φ̄_fp^req = π_0 α_W / (π_0 α_W + π_1 r̂_1),  w_fp = κ_fp · w_conf,  κ_fp = 1/φ̄_fp^req = 1 + π_1 r̂_1/(π_0 α_W)      (RW-7)

The V2–V5 sensitivity checks are specified as pilot P-3 ([PILOT_PROTOCOLS](../experiments/PILOT_PROTOCOLS.md)).

Consequences:
- A system that meets the requirement (realised false fraction ≤ φ̄_fp^req) earns a non-negative expected reward from confirming.
- A system that confirms on over-confident evidence (correlated views, miscalibrated likelihoods) earns a negative one.
- This argument is frequentist. It survives the trust weights and does not assume an even prior; a posterior-based argument would need both [PROPOSED, corrects A19 #1].
- φ̄_fp is a scenario average. In low-prior regions the false fraction among confirmations is higher, so learners there are deterred more strongly. That is the intended direction, and it is reported per region class (V4).
- RW-7 is our own derivation from RW-1 and MAV-7. It links T1-3 to T1-4: κ_fp is fixed once α_err, β_err and the scenario base rates are fixed.

**Timing requirement.**
- The N_fp penalty is charged to the macro-step in which the confirmation happened, through the delayed-correction mechanism (HL-1, HL-2), not at episode end. Charged later, it would be discounted (γ in RL-2) or credited to another arm (CB-3), and RW-7 would no longer hold.
- A false positive discovered after the correction horizon H_corr is charged when it is discovered, and its frequency is reported.

**Assumptions.**
- Rewards are linear and additive.
- π_ref gives representative magnitudes.
- The verification error bound of MAV-7 holds approximately (tested by MAV-8).
- The pilot recall r̂_1 is representative of the evaluated system.
- The ordering expresses importance per typical episode.

**Cost.** O(E_p·T) once, offline. No online cost.

**Failure cases.**
- ROC is top-heavy: the first term gets 46 %, the last 4 %. On real elicited weights ROC can do worse than rank-sum [BurkNehring2023]. This is covered by V2 and V3.
- Each term's share drifts as the policy learns. The drift is reported (V5), not re-normalised online, because that would make the reward non-stationary.
- κ_fp is large when α_W is small relative to π_1 r̂_1/π_0. Online, N_fp is a peer-contradiction proxy, so proxy errors are amplified κ_fp times. The proxy error rate is measured in calibration runs.
- If the realised false fraction exceeds φ̄_fp^req, confirming becomes unprofitable and the learners stop verifying. The diagnostic is to monitor M-FPR against α_W (MAV-8).

**Sensitivity and validation (replaces the earlier one-at-a-time ±50 % rule, which could violate the ordering).**
- **V2:** re-score the frozen validation episodes under M weight vectors drawn uniformly from S_n. Sorting a Dirichlet(1,…,1) sample gives a uniform draw on S_n. Report the fraction of draws that preserve the ranking of the variants and the Kendall τ distribution.
- **V3:** retrain under ROC, rank-sum and rank-reciprocal weights [Stillwell1981], equal weights, and ROC with the most contested adjacent pair swapped. [HYPOTHESIS] Differences between ordering-consistent vectors are smaller than differences to equal or swapped weights.
- **V4:** κ_fp ∈ {1, RW-7 value}, reported per region class. Prediction: κ_fp = 1 raises M-FPR and the confirmation count.
- **V5:** each term's realised share of the reward compared with λ_k, under π_ref and under the learned policy.

**Alternatives considered and rejected:**

| Method | Reason |
|---|---|
| AHP [Saaty1977] | Needs n(n−1)/2 = 10 elicited pairwise judgements, i.e. elicited constants |
| Direct point allocation | Every number would itself be a requirement needing justification; kept as the supervisor's override |
| Lexicographic priority | Not representable by the scalar learners [Hayes2022] |
| Constrained / Lagrangian weights | Learned multipliers contradict the "weights are not learned" principle behind CL-4 |
| Rank-sum, rank-reciprocal, equal weights | Kept as sensitivity arms in V3 |

## 10. Validation

AB1 variants: (a) α = 0 (team only), (b) α = 1 (individual only), (c) fixed α, (d) RW-4. Metrics: M-COLL, M-COV, overlap ratio, M-DIV.
