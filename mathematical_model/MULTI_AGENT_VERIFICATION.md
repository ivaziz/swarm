# Adaptive Multi-Agent Verification (AMAV)

**Decision:** D14 · **Status:** [ESTABLISHED] SPRT [Wald1945] and active-perception framing [Bajcsy2018]; [PROPOSED] independence discount, verifier score and state machine.

## 1. Purpose

After any robot detects a possible vehicle/target, decide **whether** more verification is needed, **who** verifies it, **at what cost and risk**, and **when** the evidence is sufficient. Failing to verify must never by itself mean "false".

## 2. Target Belief

For each hypothesis g, robot i's private belief is derived from the evidence set E_g in its replica 𝓚_i:

λ_{i,g} = λ_0(g) + Σ_{e∈E_g \ retracted} ω_{i,e} · ρ_e^ind · LLR_e                 (MAV-1)

- λ_0(g) = logit of the region-class prior from semantic memory S1 (MM §3.3).
- ω_{i,e}: i's acceptance weight for the evidence (TR-5). It is computed once, with the freshness factor Q^ev frozen at reception (ADAPTIVE_TRUST §3.3), and is not recomputed at every step. For its own evidence, ω = T_ii^{target}, with the same frozen-freshness treatment.
- Time decay of evidence about time-varying properties enters only through the KR Temporal rule, exp(−(t_now − t_e)/τ_temp^prop), with τ_temp^prop = ∞ for static properties. It is applied to own and peer evidence alike, so that no item decays twice.
- LLR_e = ln[ P(o_e | g real) / P(o_e | g not real) ] from the calibrated perception model (§3).
- Recomputing from the evidence set (rather than updating incrementally) prevents double counting (KR §6.4).

## 3. Observation Model (from the perception pipeline)

Each observation carries stage outputs: detector score s_det, plate-string similarity s_plate (normalised edit similarity), appearance match s_app, and temporal-track consistency s_trk. These ideas come from the predecessor pipeline ([PREDECESSOR_ACO_ASSESSMENT](../research/PREDECESSOR_ACO_ASSESSMENT.md)).

LLR_e = Σ_{stage} ln[ p_stage(s | real) / p_stage(s | not real) ]                         (MAV-2a)

The class-conditional densities p_stage are **calibrated in simulation**: histograms or a fitted parametric model of each score for true vs. false targets, binned by range and viewing angle. Summing stage LLRs assumes conditional independence of stages given the class. Stages are in fact correlated (e.g., a poor view degrades all of them), so a single calibration scale factor c_LLR ∈ (0,1] is fitted on held-out data so that predicted probabilities match observed frequencies (reliability-diagram calibration). This gives LLR_e ← c_LLR · LLR_e.

**Independence discount:**

ρ_e^ind = 1 if e is the first evidence from its (robot, viewpoint-bin) cluster; otherwise ρ_e^ind = ρ_c ∈ (0,1)       (MAV-2b)

Viewpoint bins quantise the relative pose (range, bearing) to the target. Evidence from a *different* robot or a clearly different viewpoint counts fully. This is why a second robot is preferred for verification.

## 4. Sufficiency: Wald SPRT Thresholds

A^SPRT = ln((1 − β^rob)/α^rob),  B^SPRT = ln(β^rob/(1 − α^rob)),  α^rob = α_err/N,  β^rob = β_err/N      (MAV-3)

These are Wald's approximate boundaries [Wald1945] for the team-level error requirements α_err (false confirmation) and β_err (false rejection). Any of the N robots can propose a status, so each robot's test uses the Bonferroni share α^rob, β^rob, which makes the *team* bound below equal the requirement [PROPOSED, corrects A19 #4]. The cost is a threshold higher by about ln N (≈ 1.1 for N = 3), i.e. slightly more evidence per decision. They require 0 < α_err, β_err and α^rob + β^rob < 1, so that B^SPRT < 0 < A^SPRT.

**Test statistic [PROPOSED, corrects audit A18 #13].** The thresholds are applied to the *evidence* log-likelihood ratio, not to the posterior log-odds:

Λ_{i,g} = λ_{i,g} − λ_0(g) = Σ_{e∈E_g \ retracted} ω_{i,e} · ρ_e^ind · LLR_e      (MAV-7)

Every threshold comparison in §5, §6 and §8, and in KR, is a comparison of Λ_{i,g}. The prior λ_0 still enters the posterior p = σ(λ) used for EIG (MAV-5). The reason is that Wald's error bounds concern the likelihood ratio. With the prior inside the test, a decoy in a high-prior region would need less evidence, and no frequentist bound would hold.

**What is guaranteed, and under which assumptions.** Under H0 (g is a decoy), each robot's Λ_{i,g} is the log of a non-negative test supermartingale. Ville's inequality bounds the probability that it *ever* reaches A^SPRT by e^{−A^SPRT} = α^rob/(1 − β^rob). A union over the N robots that could propose gives the team bound:

P_0(decoy is ever team-Confirmed) ≤ N·α^rob/(1 − β^rob) = α_err/(1 − β_err/N) =: α_W,  and symmetrically  P_1(real target is ever team-Rejected) ≤ β_err/(1 − α_err/N) =: β_W.

The bound holds under optional stopping and re-opening, because it bounds the *ever-crossed* event [FischerRamdas2026; Wald1945] [ESTABLISHED, given (i)–(iv)]. It needs four assumptions, and the design enforces each one by construction:
- (i) **Correct likelihoods.** Enforced by the calibration c_LLR (§3).
- (ii) **Conditional independence of evidence items given the class.** Enforced by ρ^ind (MAV-2b), with "first in its cluster" decided by order of *reception at i*. A late-arriving earlier observation therefore never changes the weight of items already counted.
- (iii) **Predictable weights.** Each ω_{i,e}·ρ_e^ind ∈ [0,1] must be fixed before the item's value is seen, possibly depending on earlier data. Then E_0[LR^w | past] ≤ 1 by Jensen's inequality and the process stays a supermartingale. For the target-evidence class, the TR-5 factors conf(μ) and c^int are therefore set to 1: they describe the same observation, and that information is already in LLR_e. Freshness Q^ev is frozen at reception (ADAPTIVE_TRUST).
- (iv) **No value-dependent removal.** Target evidence may be retracted only for provenance or fault reasons (a failed sensor, a robot declared faulty), never because its value disagrees with others (KR §6.3). The temporal decay exp(−(t_now − t_e)/τ_temp^prop) would re-weight items after their values are seen, so the bound is claimed only for static target properties (τ_temp^prop = ∞). For moving targets it is a [HYPOTHESIS] tested by MAV-8.

Overshoot only makes the true rates smaller. Whether (i)–(iv) hold in the realised system is exactly what MAV-8 tests.

## 5. Target State Machine

```mermaid
stateDiagram-v2
  [*] --> Detected: first evidence with Λ > λ_det
  Detected --> VerificationPending: B^SPRT < Λ < A^SPRT and verification task created
  Detected --> Confirmed: Λ ≥ A^SPRT (strong single evidence)
  VerificationPending --> Confirmed: Λ ≥ A^SPRT
  VerificationPending --> Rejected: Λ ≤ B^SPRT
  VerificationPending --> Unverified: budget exhausted (K_ver attempts or T_ver) or inaccessible
  Unverified --> VerificationPending: new evidence arrives
  Confirmed --> VerificationPending: retraction/contradiction drops Λ below A^SPRT
  Rejected --> VerificationPending: new strong evidence raises Λ above B^SPRT
```

- **Private vs. team status.** Each robot has its own belief λ_{i,g}. The *team* status (Confirmed/Rejected/Unverified) is a collective decision (DECIDE with quorum). The proposer must hold Λ beyond the threshold, and peers vote using their own beliefs. An isolated robot marks "locally confirmed" and proposes after reconnection.
- **Unverified ≠ Rejected** (REQ-F43). Unverified means the evidence is insufficient either way. It is reported separately and is re-openable.

## 6. Whether Additional Verification Is Needed

Verification is requested iff B^SPRT < Λ_{i,g} < A^SPRT and

max_j V_j(g) > 0,                                                         (MAV-4)

where V_j(g) is the verifier value (§7). If no robot has positive value (e.g., all are far away, at high risk, or out of battery), the hypothesis stays VerificationPending until the budget expires and then becomes Unverified.

## 7. Verifier Selection

**Expected information gain** for robot j observing g from its best accessible viewpoint, with a binary observation o ∈ {pos, neg}, p = σ(λ), and j's sensor detection/false-alarm probabilities P_D,j and P_FA,j at that range and angle (sensor suitability):

P(pos) = p·P_D,j + (1−p)·P_FA,j
EIG_j(g) = H_b(p) − [ P(pos)·H_b(p_pos) + P(neg)·H_b(p_neg) ]                         (MAV-5)

where H_b is the binary entropy, p_pos = p·P_D,j / P(pos), and p_neg = p·(1−P_D,j) / P(neg). Convention: a term with P(pos) = 0 or P(neg) = 0 contributes 0 (0·H_b(·) = 0).

**Verifier value:**

V_j(g) = κ_EIG · ρ_j^ind(g) · EIG_j(g) − λ_d · d_j(g) − λ_r · risk_j(g),  subject to access_j(g) = 1 and battery feasibility     (MAV-6)

| Factor (approved) | Term |
|---|---|
| Distance | d_j(g): planned path length |
| Accessibility | access_j(g) ∈ {0,1} from the planner |
| Risk | risk_j(g): path risk (as in RL features) |
| Sensor suitability | P_D,j, P_FA,j at the achievable viewpoint |
| Evidence independence | ρ_j^ind(g): 1 if j has no evidence on g from that viewpoint bin, else ρ_c |
| Expected information gain | EIG_j(g) |

**Consistency with RL and CBBA (no duplicate responsibility).** Verification is a CBBA task. Robot j's bid is its RL value Q_j(ξ, verify g; z), whose features include ρ^ind·EIG, d, risk and battery margin. The RL features are normalised (path length / range_max, risk / risk_max, the normalisers of REINFORCEMENT_LEARNING §3). MAV-6 therefore defines the **initial weights** as w_0 = (κ_EIG, −λ_d·range_max, −λ_r·risk_max) on the features (ρ^ind·EIG, d/range_max, risk/risk_max), with every strategy scale factor equal to 1 at level 2. RL then refines them from experience. Before any learning, bids order verifiers exactly as MAV-6 does, up to the common positive shift of RL-4.

## 8. Pivotal Evidence (for the difference reward)

Robot i is **pivotal** for a transition of g at t if Λ crossed the threshold at t, and Λ recomputed by MAV-7 on E_g \ {e : origin(e) = i}, with MAV-2b re-applied to the remaining items, would not have crossed it. The computation uses the proposer's belief at DECIDE time, because the team status is a quorum decision. The test is per robot, not per item: several of i's items can be jointly pivotal while each alone is not. Removing items also changes the ρ^ind of later items, so simple subtraction is wrong [PROPOSED, corrects audit A18 #15]. Used in RW-3.

## 9. Relationship to Other Equations

Uses TR-5, MM S1 priors, RL bids, CBBA, the collective protocol (team status), and KR (evidence conflicts). Updates trust (TR-2) when team status is decided. To avoid self-confirmation, j's evidence is compared with the status *recomputed without j's evidence* (leave-one-source-out, TR-7): agreement counts as positive, contradiction as negative.

## 10. Computational Cost

MAV-1: O(|E_g|), bounded by compaction. MAV-5/6: O(N) per hypothesis per decision.

## 11. Limitations

- Correct calibration of the likelihoods is critical, and the sim-to-real gap is substantial (ROS2_GAZEBO_MIGRATION).
- The myopic EIG ignores multi-step verification plans (extension: non-myopic planning).
- Moving targets: evidence is time-decayed only through τ_temp^prop (temporal class, KR §3).

## 12. Parameters

λ_det, α_err, β_err, K_ver, T_ver, ρ_c, c_LLR, viewpoint bins, κ_EIG, λ_d, λ_r. α_err and β_err are **requirements**. The others are calibrated.

### 12.1 Choosing α_err and β_err (procedure for T1-4) [PROPOSED, SUPERVISOR]

The values follow from the application's costs, so they are not set here. The procedure that turns the costs into values is fixed. The per-hypothesis Bayes risk is:

R(α_err, β_err) = π_0 C_FP α_W + π_1 C_FN β_W + c_obs [π_0 E_0[N] + π_1 E_1[N]]      (MAV-9)

| Symbol | Meaning |
|---|---|
| π_0, π_1 | Base rates of decoys and real targets in the scenario design |
| C_FP/C_FN | Cost of a false confirmation relative to a miss |
| c_obs | Cost per verification observation, in the same units (energy and time per observation, from calibration) |
| E_0[N] ≈ [(1−α_err)B^SPRT + α_err A^SPRT]/E_0[Z], E_1[N] ≈ [β_err B^SPRT + (1−β_err)A^SPRT]/E_1[Z] | Wald's average numbers of evidence items, with Z the weighted LLR increment per item (E_1[Z] > 0 > E_0[Z], estimated in calibration) |

**Procedure.**
1. The supervisor supplies only the ratios C_FP/C_FN and c_obs/C_FN.
2. Grid-search (α_err, β_err) to minimise MAV-9, subject to the P8 feasibility constraint: the decoy and target budgets must cover the sample sizes n_req of §13 for both tests.
3. For i.i.d. evidence, the SPRT minimises the expected sample size at given error rates [WaldWolfowitz1948]. That justifies fixing the error rates first and letting MAV-3 set the thresholds.

**Coupling.** κ_fp in RW-7 follows from the chosen values.

## 13. Validation

**AB8:**
- Variants: (a) a single detection counts as confirmed; (b) a fixed verifier (the nearest robot); (c) full AMAV.
- Metrics: precision, recall, FPR, time to confirmation, verification energy. H6.

### 13.1 P8 Acceptance Criterion for the Error Rates (resolves G-2) [PROPOSED, SUPERVISOR]

**Trial unit.** The trial unit is a *placed decoy object* g ∈ 𝒟^dec, n_dec = |𝒟^dec| of them in total, spread over many episodes.

FP_g = 𝟙[some hypothesis linked to g ever reaches team status Confirmed],  X = Σ_{g∈𝒟^dec} FP_g      (MAV-8)

- Undetected decoys count as FP_g = 0, and so do decoys that end Unverified. This matches the "ever Confirmed" event bounded under MAV-7.
- Conditioning on "hypothesis created" would divide by P(created) and break the bound.

**Pass rule (one-sided, level a = 0.05, pre-registered).** H0: p ≥ α_W against H1: p < α_W, where p is the true per-decoy false-confirmation probability.

PASS iff U_CP(X/D_eff, n_dec/D_eff; a) ≤ α_W AND U_boot ≤ α_W.

| Symbol | Meaning |
|---|---|
| U_CP(x, m; a) | Beta⁻¹(1 − a; x + 1, m − x), the one-sided Clopper–Pearson upper bound [ClopperPearson1934]; 1 when x = m |
| D_eff | Design effect max(1, 1 + (m̄ − 1)·ICC), from the one-way ANOVA intra-episode correlation, with m̄ the mean number of decoys per episode |
| U_boot | The (1 − a) percentile upper bound from ≥ 10⁴ bootstrap resamples of whole episodes, stratified by seed [Efron1993] |

**Why this rule.**
- **Reference value.** α_W is the largest team-level false-confirmation rate that MAV-7's assumptions allow, including the union over proposers. Exceeding it is evidence that calibration or independence has failed. Being below α_err is never a failure, hence the one-sided test.
- **Clopper–Pearson rather than Wilson.** Clopper–Pearson coverage is at least nominal for every p. Wilson [Wilson1927] can be slightly anti-conservative near p → 0 [BrownCaiDasGupta2001], which is exactly where false passes occur. Wilson is reported as a secondary interval.
- **Clustering.** Decoys in one episode share calibration and policy state, hence the design effect D_eff and the cluster bootstrap. Both bounds must pass, so the analyst has no freedom to pick the more favourable one. The design keeps m̄ small so that D_eff ≈ 1.
- **Fixed sample, not sequential.** n is pre-registered (REPRODUCIBILITY §4). Checking repeatedly and stopping at the first pass would inflate the false-pass rate.
- **Guard against trivial passes.** P8 runs with deployment values of K_ver and T_ver, and FPR is always reported together with recall and the Unverified rates. A system that never confirms passes the FPR test trivially.

**False rejections.** M-FRR = (real targets ever team-Rejected)/(real targets placed). It uses the same rule, with β_W in place of α_W. Unverified real targets count as recall misses, not as false rejections.

**Several conditions.**
- If acceptance requires *every* condition to pass, this is an intersection–union test. Each condition is tested at level a without correction [Berger1982], and per-condition power must be about 0.8^{1/K} to keep joint power at 0.8.
- Holm [Holm1979] applies only when individual conditions are reported as passing.

**Sample size** (exact binomial, a = 0.05, power ≥ 0.8, D_eff = 1). The table gives the smallest n with power ≥ 0.8 at the design point p_1. Power is saw-toothed in n, so the pre-registered n is taken from the stable value, a few percent higher.

| α_err | β_err | α_W (N = 3) | n at p_1 = α_err | n at p_1 = α_err/2 | smallest n that can pass at all |
|---|---|---|---|---|---|
| 0.01 | 0.10 | 0.01034 | > 4·10⁵ | 1,757 | 289 |
| 0.05 | 0.10 | 0.05172 | 100,607 | 325 | 57 |
| 0.05 | 0.20 | 0.05357 | 23,903 | 290 | 55 |
| 0.10 | 0.10 | 0.10345 | 47,614 | 161 | 28 |

These are candidate values for illustration only, not choices. The numbers come from an exact binomial search (smallest n with power ≥ 0.8), recomputed by the orchestrator after the Bonferroni correction. Requiring the bootstrap bound as well lowers the real power slightly. The pre-registered n_dec is therefore set by pilot P-4 ([PILOT_PROTOCOLS](../experiments/PILOT_PROTOCOLS.md)): it is the smallest n after which the simulated joint power of the full rule stays ≥ 0.8 up to the budget. No percentage margin is added.

**Consequences for the requirement.**
- The margin α_W − α_err ≈ α_err·β_err/N is small. If the system sits exactly at α_err, proving that it stays within the margin needs 10⁴–10⁵ decoys or more.
- The design point p_1 is therefore estimated in a pilot whose data is excluded from the test.
- If the decoy budget still does not suffice, the supervisor must either change α_err or β_err (MAV-9 feasibility constraint) or approve a relative margin as a new clarification.
