# Adaptive Knowledge Sharing (AKS)

**Decision:** D2 · **Status:** [PROPOSED]; VoI concept [ESTABLISHED] [Howard1966]; when/whom distinction inspired by [Laland2004; Torrey2013].

## 1. Purpose

Decide **when** to share, **what**, **with whom**, **how much**, and, on the receiving side, **when to ask** others and when to rely on one's own learning.

## 2. Formulation

### 2.1 Candidate items

At step t, robot i's outbox candidates 𝒳_{i,t} include: map deltas, target evidence, status/heartbeat, experience records, strategy summaries / policy components, and lexicon proposals. Each item x has a type, a cost cost(x), and a provenance.

### 2.2 Value of Information to receiver j

VoI_{ij}(x) = κ_{type(x)} · rel_j(x) · Δ_j(x)                                (KS-1)

| Factor | Definition |
|---|---|
| Δ_j(x) | Type-specific *information proxy*: new cells unknown to j (map); belief shift Δ_j^KL(e) of KS-5 (target evidence); sender-estimated performance gain Ĝ_j(x) (strategy); retention priority (experience) |
| rel_j(x) ∈ [0,1] | Relevance to j: proximity of x's location to j's current plan, or context similarity for strategies |
| κ_type ≥ 0 | Learned scale converting the proxy into reward units |

The sender estimates Δ_j from its **model of j's knowledge**. This model consists of j's last received vector-clock summary and coverage digest, held in 𝓚_i. It requires no access to j's private state.

**Target-evidence proxy** [PROPOSED]. For evidence e about target g, the proxy is the information the item would add to j's belief, measured as a Kullback–Leibler divergence between Bernoulli beliefs after and before the update:

Δ_j^KL(e) = KL( Bern(σ(λ̂_{j,g} + ρ_e^ind · LLR_e)) ‖ Bern(σ(λ̂_{j,g})) ) ≥ 0                (KS-5)

λ̂_{j,g} is the sender's estimate of j's log-odds for g, recomputed with MAV-1 over the evidence ids that j's last digest and vector-clock summary show j already holds (sender-side ω set to 1 because j's ω is private). KL(Bern(p)‖Bern(q)) = p ln(p/q) + (1−p) ln((1−p)/(1−q)). Justification: KL is non-negative and is positive for confirming and for contradicting evidence alike, so contradicting evidence (which moves a belief toward 0.5 and has negative entropy reduction) is still valued, and no expectation over unseen outcomes is needed because e is already observed. Wherever an entropy of a log-odds belief is meant in this file, it is H_b(σ(λ)), the binary entropy of the probability σ(λ).

**Learning κ_type (the adaptive part).** The receiver reports usefulness in the ACK: used ∈ {0,1}, decision-changed ∈ {0,1}, and, when decision-changed = 1, a realised value ΔR_j^obs defined below. The sender fits κ_type by online least squares on the observed improvement:

κ_type ← [ κ_type + α_κ · (y_obs − κ_type · rel·Δ) · rel·Δ ]_0^{κ_max}       (KS-2)

The upper clip κ_max is needed because a small proxy rel·Δ combined with a large y_obs would otherwise let κ_type grow without bound.

where y_obs is the receiver-reported realised gain, in reward units [PROPOSED]:

y_obs = [ used · decision-changed · ΔR_j^obs ]_{−y_max}^{y_max} (regression target, clipped symmetrically so that noise does not bias κ_type upward; κ_type itself stays clipped at ≥ 0),  ΔR_j^obs = W_KS · ( r̄_j^{post} − r̄_j^{pre} )                (KS-6)

r̄_j^{pre} and r̄_j^{post} are j's mean reward rate over the W_KS steps before and after it used x (the same construction as V̄_change in MP-1), so ΔR_j^obs is a reward amount over the window and has the units of VoI. Justification: the 0/1 ACK flags carry no units, so the regression target must be an amount of reward for κ_type to convert the proxy into reward units. A negative change is **kept** in the regression target (symmetric clip, A19 #12): clipping it to 0 would bias κ_type upward under pure noise. Non-negativity of VoI is enforced instead by clipping κ_type ≥ 0. Items without a decision change give y_obs = 0. If the episode ends before W_KS steps after use, the item is excluded from the κ_type fit, because a truncated window is not comparable. y_max is calibrated on pilot runs as a high quantile of the unclipped |ΔR_j^obs|, fixed in the calibration protocol, so that rare confounded spikes cannot dominate the fit. ΔR_j^obs is confounded in the same way as V̄_change and is a noisy proxy. This lets a robot learn which kinds of sharing actually help.

### 2.3 Sharing decision (what, with whom, how much)

Per communication window, choose the set S_i ⊆ 𝒳_{i,t} × 𝒩 to

maximise Σ_{(x,j)∈S_i} [ VoI_{ij}(x) − λ_c · cost(x) ]  s.t.  Σ cost(x) ≤ B_{i,t}          (KS-3)

This is a 0/1 knapsack, solved greedily by the ratio VoI/cost. The greedy solution is approximate, and the approximation is acceptable because item counts are small. Only pairs with positive net value are eligible. Broadcast is used when the same x has positive net value for ≥2 receivers, since its cost is paid once.

- **When:** whenever a candidate has positive net value. Event-triggered on new items, plus periodic at heartbeat.
- **What and how much:** granularity selection (raw vs. extracted vs. strategy) is delegated to [KNOWLEDGE_TRANSFER](KNOWLEDGE_TRANSFER.md). AKS chooses among the granularities that AKT offers.
- **Safety items** (emergency, failure) bypass KS-3 and are always sent (CL-1).

### 2.4 Receiver side: when to learn from others

Robot i sends a QUERY about topic q when

U_i^unc(q) · κ_query^{type(q)} − λ_c · cost(QUERY) > θ_query(z_i^info)                   (KS-4)

U_i^unc(q) is i's own uncertainty: target-belief entropy H_b(σ(λ_{i,g})), local map unknown fraction, or the bandit confidence width for strategies. These quantities have different units, so κ_query^{type(q)} is held per topic type (target, map, strategy) and converts that type's uncertainty into reward units [PROPOSED]. It is learned like κ_type with KS-2, using as y_obs the KS-6 value of the answers to queries of that type. θ_query depends on the information-seeking level z^info. A self-reliant level means a high threshold. **Independent learning is preferred** when uncertainty is low or links are poor, i.e., when q̂ makes the expected cost high.

## 3. Constraints

VoI ≥ 0, cost > 0, and λ_c ≥ 0. B_{i,t} and λ_c are set by MOAC ([MULTI_OBJECTIVE_COMMUNICATION](MULTI_OBJECTIVE_COMMUNICATION.md)). Units: VoI and λ_c·cost are both in reward units.

## 4. Relationship to Other Equations

- Trust acts on the receiver side only (ω, [ADAPTIVE_TRUST](ADAPTIVE_TRUST.md)). The sender does not filter by its trust in the receiver, because receivers are cooperative (AS-1).
- λ_c and B_{i,t} come from MOAC. Granularity comes from AKT. Usefulness feedback travels in ACKs ([COMMUNICATION_RELIABILITY](COMMUNICATION_RELIABILITY.md)).

## 5. Computational Cost

O(|𝒳_{i,t}| · N · cost of Δ). Entropy proxies are O(1) per target, map digests O(cells in delta). Greedy knapsack is O(n log n).

## 6. Limitations and Alternatives

- The sender's model of j can be stale during disconnection. VoI is then overestimated, which wastes some budget but is safe.
- y_obs is a proxy reported by the receiver and is not ground truth.
- **Simpler alternative (ablation):** periodic full broadcast within budget (AB2-b), and no sharing (AB2-a).

## 7. Parameters and Calibration

α_κ, y_max, W_KS, κ_query^{type} (initialised equal across types), θ_query per z^info level, window length. Calibrated on pilots. κ_type initialised to the same value for all types, so no type is privileged a priori.

## 8. Validation

AB2: no sharing / broadcast-all / AKS. Metrics: M-COMM (bytes per covered cell), M-KTE, M-COLL.
