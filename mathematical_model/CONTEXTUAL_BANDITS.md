# Contextual Bandits — Strategy Selection

**Decision:** D7 (bandit part), D5 (strategy space) · **Status:** [ESTABLISHED] algorithm family; [PROPOSED] configuration.

## 1. Purpose

At each macro-step, choose *how to behave* (strategy z) given the current situation. The choice must be online, cheap, interpretable and robust to non-stationarity.

## 2. Established Basis

- LinUCB: expected reward linear in context, plus a confidence bonus [Li2010].
- Linear Thompson sampling has regret Õ(d^{3/2}√T) [Agrawal2013] (alternative).
- Discounting handles switching/non-stationary rewards [Garivier2011].

## 3. Strategy Space

𝒵 = 𝒵^exp × 𝒵^risk × 𝒵^plan × 𝒵^info (four behavioural dimensions, D5). Default levels (L_d = 3 each):

| Dimension | Level 1 | Level 2 | Level 3 | How it changes behaviour (via features ψ, see [REINFORCEMENT_LEARNING](REINFORCEMENT_LEARNING.md)) |
|---|---|---|---|---|
| Exploration strategy z^exp | nearest frontier | information-gain frontier | far / sweeping | Weight on travel cost vs. expected new area |
| Risk tolerance z^risk | conservative | moderate | bold | Penalty on path risk; minimum battery reserve; accessibility threshold |
| Planning strategy z^plan | reactive (one goal) | short look-ahead (two goals) | coordination-heavy (prefers CBBA-assigned tasks, more bids) | Candidate set and bidding behaviour |
| Information seeking z^info | self-reliant | balanced | social | Thresholds for querying peers, verification eagerness, sharing budget share |

**Factored bandit (clarification CL-9).** Instead of one bandit with ∏L_d = 81 arms, each robot runs **four sub-bandits**, one per dimension, with L_d arms each (12 arms total). All four observe the same context and the same macro-step reward.

## 4. Formulation (discounted LinUCB, per sub-bandit d)

**Context** φ_{i,k} ∈ [0,1]^{d_b}, min–max normalised features:

| Feature | Source |
|---|---|
| 1 (bias) | — |
| Mission progress (elapsed / budget) | clock |
| Local frontier density | map m_i |
| Fraction unexplored within sensing horizon × r_h | map m_i |
| Number of VerificationPending targets nearby | b_i^𝒢 |
| Battery level | own state |
| Mean link quality q̂_{ij} | reliability module |
| Redundancy ρ̂^red | reward module |
| Recent reward trend: sign of moving-average slope mapped {−1, 0, +1} → {0, ½, 1} so that it lies in [0,1] | learner |
| Peer proximity (min distance / comms range) | 𝓚_i |

d_b = 10 in this default set. The feature set is fixed in Phase 4 and versioned.

**Score and selection:**

UCB_{i,k}(z^d) = φ_{i,k}^⊤ θ̂_{i,z^d} + η_{i,k} · √( φ_{i,k}^⊤ A_{i,z^d}^{−1} φ_{i,k} )        (CB-1)

z_{i,k}^d = argmax_{z^d ∈ 𝒵^d} UCB_{i,k}(z^d) (ties broken by seed ζ_i)        (CB-2)

**Macro-step reward (reward rate):**

G_{i,k} = (1/τ_k) Σ_{t=t_k}^{t_k+τ_k−1} R_i(t),  τ_k = macro-step length.         (CB-3)

A rate is used because macro-steps vary in length. Using a sum would bias selection toward strategies that produce long macro-steps. Note: the constant time cost −c_t·Δt in RW-1 adds the same constant to every arm's expected rate, so it does not change which arm has the highest expected rate. Its only effect is through the shrinkage of θ̂ toward 0, which the centring below removes.

**Discounted update** (all arms decay, the chosen arm adds new evidence), on the centred reward G_{i,k} − Ḡ^b_{i,k}:

∀z^d: A_{i,z^d} ← γ_b A_{i,z^d} + (1−γ_b) λ_A I,  b_{i,z^d} ← γ_b b_{i,z^d}
for the chosen z^d: A ← A + φφ^⊤,  b ← b + (G_{i,k} − Ḡ^b_{i,k}) φ          (CB-4)
θ̂_{i,z^d} = A_{i,z^d}^{−1} b_{i,z^d};  then Ḡ^b_{i,k+1} = γ_b Ḡ^b_{i,k} + (1−γ_b) G_{i,k},  Ḡ^b_{i,0} = 0

With the ALG-0 initialisation A_{i,z^d} = λ_A I, induction gives A_{i,z^d} ⪰ λ_A I at all times: if A ⪰ λ_A I, then γ_b A + (1−γ_b) λ_A I ⪰ λ_A I, and adding φφ^⊤ ⪰ 0 keeps the bound. So A remains positive definite and invertible. This is regularisation toward the prior.

**Centring [PROPOSED].** Ḡ^b_{i,k} is robot i's discounted running mean of its own macro-step reward rate, using the same factor γ_b. Discounting shrinks the θ̂ of rarely chosen arms toward 0. When rewards are mostly negative (time and energy costs dominate), 0 is above the typical reward, so un-centred shrinkage would make neglected arms look optimistic for a reason unrelated to their merit. Centring makes 0 the robot's typical rate, so shrinkage is toward "average" instead. Apart from this shrinkage effect, subtracting the common offset Ḡ^b does not change the ranking of arms. Whether centring improves selection in practice is a [HYPOTHESIS] checked in the Phase 4 unit tests (§10).

**Justification.** CB-4 combines LinUCB [Li2010] with exponential discounting of past evidence in the spirit of discounted UCB [Garivier2011]. We do not claim a regret bound for this combination in our setting. Non-stationarity here comes from other learning agents, which violates the switching-bandit assumptions.

## 5. Constraints and Bounds

- φ ∈ [0,1]^{d_b} ⇒ ‖φ‖ ≤ √d_b.
- R_i bounded ⇒ G bounded ⇒ θ̂ bounded given λ_A > 0.
- η_{i,k} ∈ [η_min, η_max], regulated by ADR ([BEHAVIORAL_DIVERSITY](BEHAVIORAL_DIVERSITY.md)).
- γ_b ∈ (0,1]. γ_b = 1 recovers standard LinUCB.

## 6. Relationship to Other Equations

- **Input:** R_i from [HYBRID_REWARD_MODEL](HYBRID_REWARD_MODEL.md). η from ADR.
- **Output:** z_{i,k}, which sets the RL features ψ(u; z) and the communication budget share (MOAC).
- **Shared item:** (A_{i,z}, b_{i,z}) statistics can be transferred as "policy components" ([KNOWLEDGE_TRANSFER](KNOWLEDGE_TRANSFER.md)), together with the sender's Ḡ^b so that the receiver knows the centring offset.
- **Diversity signal:** the history of chosen z^d defines p_{i,k}^d.

## 7. Computational Cost

Per macro-step: discounting all arms adds (1−γ_b) λ_A I to γ_b A, which is not a rank-1 update, so A^{−1} cannot be maintained by Sherman–Morrison and is recomputed (or A is refactorised) for every arm: Σ_d L_d × O(d_b³) per macro-step. For d_b = 10 and 12 arms this is about 12 × 10³ ≈ 10⁴ flops, which is negligible. Selection (CB-1) costs Σ_d L_d × O(d_b²).

## 8. Limitations and Alternatives

- **Factorisation assumes the dimensions contribute approximately independently.** Interaction effects (e.g., "bold + far" being especially good) are missed. Alternative: the full product bandit with 81 arms, compared in an ablation if data allows.
- Linear reward model. If misspecified, the confidence bound can be over-optimistic.
- **Alternative:** linear Thompson sampling [Agrawal2013]. It is naturally stochastic, which helps symmetry breaking.

## 9. Parameters and Calibration

| Parameter | Calibration |
|---|---|
| λ_A | Ridge regulariser. Grid {0.1, 1, 10} on pilots. |
| γ_b | Grid {0.95, 0.98, 0.99, 1.0} on pilots. Measure adaptation lag after a scripted environment change. |
| η_min, η_max | Bounds for ADR. From pilot sweep of fixed η. |
| Feature set | Ablate features one at a time in Phase 4 (feature-importance report) |

## 10. Validation

- Unit (Phase 4): on synthetic linear contextual data, the learner's cumulative regret curve must flatten. This is a sanity check, not a claim about the mission domain.
- System: AB1-a (fixed strategy vs. bandit). Metrics M-COV, M-TTD, M-COLL.
