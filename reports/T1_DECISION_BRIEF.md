# Decision Brief: T1-3 (Reward Priorities) and T1-4 (Verification Error Rates), Version 2

**For:** the supervisor · **Date:** 2026-11-22 · **Status:** [PROPOSED, SUPERVISOR].

Version 1 of this brief only stated the decisions. On the project owner's instruction to resolve them by documented engineering reasoning, version 2 **proposes** resolutions: G-1 and G-2 are closed in the model, as clarifications CL-12 and CL-13. Nothing here is approved until the supervisor signs [DESIGN_REVIEW_CHECKLIST](DESIGN_REVIEW_CHECKLIST.md). Every proposal passed two independent verification rounds ([CONSISTENCY_AUDIT §9](CONSISTENCY_AUDIT.md)).

## T1-3: Reward Priorities (G-1 closed by CL-12)

**What the model now does** ([HYBRID_REWARD_MODEL §9.1](../mathematical_model/HYBRID_REWARD_MODEL.md)):

1. **Scales (RW-5).** Each RW-1 term k gets a scale s_k: the median episode total of that term in pilot runs under a frozen reference policy. If the median is 0, a structural mission bound replaces it.
2. **Weights (RW-6).** Rank-order-centroid weights over the ranked terms, w_k = λ_{rank(k)}^ROC / s_k. ROC is the centroid of all weight vectors consistent with the ordering, proved in the file and supported by [Llamazares2024] and [Hatefi2023]. It has no free parameters. With 5 terms: 0.457, 0.257, 0.157, 0.090, 0.040.
3. **False-positive weight (RW-7).** w_fp = κ_fp·w_conf with κ_fp = 1 + π_1 r̂_1/(π_0 α_W). Confirming then pays only while the share of false confirmations stays within what the verification requirement allows.
4. **Counting rule.** Only the *first* confirmation or rejection of each physical object (association cluster) is counted. A false confirmation nets w_conf − w_fp once, charged to the robots pivotal for the confirmation, never to the robot that exposed it.

**Alternatives rejected:**
- AHP: needs 10 elicited pairwise constants.
- Lexicographic priority: not representable by the scalar learners.
- Lagrangian weights: they are learned, which conflicts with CL-4.
- Rank-sum, rank-reciprocal and equal weights: kept as sensitivity arms (V3).

**Supervisor input needed:**
- (1) Confirm or replace the proposed ordering **conf ≻ rej ≻ cov ≻ E ≻ t**. Its rationale is in §9.1. The method works for any ordering, including ties.

## T1-4: Verification Error Rates (G-2 closed by CL-13; the values still need inputs)

**What the model now does** ([MULTI_AGENT_VERIFICATION §4, §12.1, §13.1](../mathematical_model/MULTI_AGENT_VERIFICATION.md)):

1. **Test statistic (MAV-7).** The SPRT runs on the evidence log-likelihood ratio Λ = λ − λ_0, not on the posterior. This restores a frequentist guarantee.
2. **Per-robot share (MAV-3).** Each robot tests at α_err/N and β_err/N. By Ville's inequality and a union bound over proposers, P(a decoy is ever team-Confirmed) ≤ α_W = α_err/(1 − β_err/N) [FischerRamdas2026]. The cost is a threshold higher by about ln 3 ≈ 1.1. The bound holds under four assumptions, each enforced by design (§4 (i)–(iv)).
3. **P8 acceptance (MAV-8).** The trial unit is a placed decoy. PASS iff the one-sided Clopper–Pearson upper bound, corrected for the design effect, **and** the episode-cluster bootstrap upper bound are both ≤ α_W. The sample size is fixed and pre-registered. False rejections use the same rule against β_W.
   - The tolerance is **derived** (α_W), not chosen.
   - Clopper–Pearson is used because its coverage is never below nominal [ClopperPearson1934; BrownCaiDasGupta2001].
4. **Choosing the values (MAV-9).** α_err and β_err minimise a Bayes risk (false-confirmation cost, miss cost, observation cost, using Wald's average sample numbers), subject to the P8 decoy budget.

**Key consequence.** Proving that a system sitting *exactly* at α_err stays within α_W needs 10⁴–10⁵ decoys or more, because the margin is about α_err·β_err/N. With a pilot showing the true rate near α_err/2, a few hundred decoys suffice (table in §13.1).

**Supervisor input needed:**
- (2) The cost ratios C_FP/C_FN (false confirmation vs. missed vehicle) and c_obs/C_FN (one verification observation vs. a miss). MAV-9 then fixes α_err and β_err.
- (3) The P8 decoy budget in simulation runs.
- (4) Whether P8 should require the bound for moving targets too. At present it is claimed only for static target properties; for moving targets it is a hypothesis tested by MAV-8.

## Coupling

κ_fp (T1-3) depends on α_W (T1-4) and on the scenario base rates. Once inputs (2) and (3) are given, every reward and verification parameter is determined, with no free constants.
