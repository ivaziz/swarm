# Adaptive Trust

**Decision:** D3 (also D10, D29) · **Status:** [ESTABLISHED] Beta reputation [Josang2002]; [PROPOSED] context conditioning and acceptance weight.

## 1. Purpose

Each robot independently decides how much weight to give each received item. The weight is based on the four approved factors: source reliability, evidence quality, context compatibility and information confidence. Nothing is accepted automatically.

## 2. Established Basis

- Beta reputation: positive and negative evidence counts (r, s) define Beta(r+1, s+1). The expected value (r+1)/(r+s+2) is the reputation [Josang2002].
- MAS trust survey: individual-level trust is learned from interaction outcomes [Ramchurn2004].

## 3. Formulation

### 3.1 Context classes

𝒦 = {map, target-evidence, strategy/policy, lexicon, status} (|𝒦| = 5). A robot may be reliable about map data but not about strategies, so trust is held per (j, κ).

### 3.2 Source reliability (per peer, per class)

T_{ij}^κ = (r_{ij}^κ + 1) / (r_{ij}^κ + s_{ij}^κ + 2) ∈ (0,1)                (TR-1)

**Evidence update.** When an item from j in class κ is later checked by i (own observation, SPRT outcome, reconciliation verdict) with check strength w_o ∈ [0,1]:

consistent:  r_{ij}^κ ← λ_T r_{ij}^κ + w_o;  s_{ij}^κ ← λ_T s_{ij}^κ
contradicted: s_{ij}^κ ← λ_T s_{ij}^κ + w_o;  r_{ij}^κ ← λ_T r_{ij}^κ          (TR-2)

The forgetting factor λ_T ∈ (0,1] lets trust recover after a temporary sensor fault, and it bounds the counts: r + s ≤ max(w_o)/(1−λ_T) for λ_T < 1. Items that are never checked do not change trust. Absence of evidence is not evidence.

**Leave-one-source-out check for target evidence** [PROPOSED]. When the check is a team status decided from evidence that includes j's own evidence (MAV §9), j's evidence is compared with the status recomputed *without* j's evidence:

Λ_{i,g}^{−j} = Σ_{e∈E_g \ (retracted ∪ E_g^j)} ω_{i,e} · ρ_e^ind · LLR_e (MAV-7 without j's evidence);  check e ∈ E_g^j against Confirmed if Λ_{i,g}^{−j} ≥ A^SPRT, against Rejected if Λ_{i,g}^{−j} ≤ B^SPRT, no check otherwise          (TR-7)

E_g^j is the set of evidence on g originating from j. Evidence e is *consistent* if sign(LLR_e) agrees with the leave-one-out status (positive for Confirmed, negative for Rejected) and *contradicted* otherwise, and TR-2 is applied with that verdict. Justification: without leave-one-out, evidence that itself moved λ over a threshold would be rewarded for agreeing with a status it helped create (self-confirmation). If the status cannot be reached without j, the check is skipped, consistent with "absence of evidence is not evidence". For own evidence (self-trust T_ii), the same rule is applied with j = i.

Self-trust T_{ii}^κ is tracked the same way, from i's own items later contradicted by stronger evidence. This feeds HSCV self-correction ([KNOWLEDGE_RECONCILIATION](KNOWLEDGE_RECONCILIATION.md) §6).

### 3.3 Evidence quality

Q^ev(μ) = (1 − e^{−n_obs(μ)/n_0}) · e^{−age(μ)/τ_age} ∈ [0,1)                 (TR-3)

n_obs = number of distinct supporting observations in μ's provenance, n_0 = saturation scale, τ_age = staleness scale. age = age^rec(μ) = t^rec(μ) − t^obs(μ), the age of μ *at reception*: the delivery delay plus the age of the newest supporting observation when μ was sent [PROPOSED]. Q^ev is **frozen** at reception: it is computed once, when μ is integrated into i's evidence set, and stored with the evidence id. It is not recomputed when beliefs are recomputed (MAV-1). Own evidence receives the same treatment, with t^rec the time i integrates its own observation (age^rec ≈ processing delay). Justification: recomputing age at every step made peer evidence decay continuously, so a static confirmed target drifted back to λ_0, the decay was counted twice together with KR τ_temp^prop, and own evidence was treated differently from peer evidence. Time decay of evidence therefore acts **only** through the per-property factor exp(−(t_now − t_e)/τ_temp^prop) of KNOWLEDGE_RECONCILIATION §3 (Temporal row), applied equally to own and peer evidence. Q^ev penalises evidence that was already stale when it arrived.

### 3.4 Context compatibility

C_i^ctx(μ) = exp( −d_ctx(μ, ξ_i)² / (2σ_ctx²) ) ∈ (0,1]                       (TR-4)

d_ctx is a class-specific distance:
- map / target evidence: d_ctx(μ, ξ_i) = √tr( J_μ Σ_{T^{ij}} J_μ^⊤ ), the positional standard deviation (metres) that the uncertainty of the frame transform T^{ij} induces at μ's location p_μ, where Σ_{T^{ij}} is the transform covariance exposed by C-SLAM and J_μ is the Jacobian of T^{ij} ⊕ p_μ with respect to the transform parameters [PROPOSED]. σ_ctx (metres) normalises it inside TR-4 and is calibrated as the positional error at which spatial association in KR §3 starts to fail in pilots (high transform uncertainty ⇒ low compatibility);
- strategy/policy: ‖φ̄_j − φ̄_i‖, the distance between the average bandit contexts in which the strategy was learned and those i currently faces;
- lexicon: version distance |v_j − v_i|;
- status: 0 (always compatible).

### 3.5 Acceptance weight

ω_{ij}(μ) = T_{ij}^{κ(μ)} · Q^ev(μ) · C_i^ctx(μ) · conf(μ) ∈ [0,1]            (TR-5)

For the **target-evidence** class, conf(μ) ≡ 1. The sender's confidence describes the same observation whose information is already in LLR_e, and a weight that depends on the item's own value would break the error bound of MAV §4 (assumption iii) [PROPOSED, A19 #3].

**Why a product.** Each factor can veto, so a highly confident message from an unreliable source in an incompatible context is discounted. The product is bounded in [0,1] because every factor is. It is conservative: four factors of 0.8 give 0.41. The geometric mean ω^{1/4} is a [PROPOSED] alternative, tested in AB3-c.

### 3.6 Use of ω

- **Probabilistic data** (map log-odds, target LLRs): each evidence item contributes a tempered term with weight ω. For the map, each robot's submap contribution [L_j^sub − L_0] is multiplied by ω_{ij}^{map} and the fused value is clamped (CS-2 in [COLLABORATIVE_SLAM](COLLABORATIVE_SLAM.md)). For target g, the contribution of evidence e from source j is
  Δλ_{i,g}(e) = ω_{ij}(e) · ρ_e^ind · LLR_e                              (TR-6)
  ω = 0 ignores the item. ω = 1 is a full Bayesian contribution under independence. TR-6 is **not** applied incrementally message by message. Beliefs are *recomputed* as λ_0 + Σ_e Δλ(e) over the set of unique evidence ids (MAV-1), which prevents double counting when the same evidence arrives through several paths.
- **Discrete items** (strategies, lexicon proposals, status claims): eligible only if ω ≥ θ_acc, then they go to the item-specific evaluation ([ADAPTIVE_STRATEGY_INTEGRATION](ADAPTIVE_STRATEGY_INTEGRATION.md), [VOCABULARY_MANAGEMENT](VOCABULARY_MANAGEMENT.md)).

## 4. Relationship to Other Equations

- Inputs: verification outcomes ([MULTI_AGENT_VERIFICATION](MULTI_AGENT_VERIFICATION.md)), reconciliation verdicts ([KNOWLEDGE_RECONCILIATION](KNOWLEDGE_RECONCILIATION.md)), trial-adoption results ([ADAPTIVE_STRATEGY_INTEGRATION](ADAPTIVE_STRATEGY_INTEGRATION.md)).
- Outputs: ω used in sharing, reconciliation, negotiation (evidence weighting), verification and transfer.
- **Feedback loop:** trust → acceptance → later verification → trust. It is well-defined because TR-2 uses outcomes observed *after* the acceptance step ([INTEGRATED_MODEL §4](INTEGRATED_MODEL.md)).

## 5. Computational Cost

O(N·|𝒦|) state. O(1) per message.

## 6. Limitations

- Not robust to strategic (Byzantine) deception (AS-1).
- Sparse checks ⇒ trust stays near the prior 0.5 for rarely checkable classes such as strategies. In that case Q^ev and C^ctx dominate the weight, which is acceptable but means slow trust learning.
- Correlated errors between robots (same sensor bias) are not distinguishable by mutual consistency checks.

## 7. Parameters and Calibration

λ_T, n_0, τ_age, σ_ctx (per class), θ_acc. τ_age only penalises staleness at reception, so it is calibrated on the distribution of delivery delays under partitions, not on target dynamics (which belong to τ_temp^prop). Calibrate by injecting a robot with a known fault rate (faulty-peer condition) and choosing values that minimise false-acceptance while keeping useful acceptance. The parameters are reported with sensitivity analysis.

## 8. Validation

AB3: (a) accept all (ω ≡ 1), (b) source-reliability only, (c) geometric mean, (d) full TR-5. Faulty-peer scenario: one robot reports corrupted target evidence at rate p_fault. Metrics: M-FPR, M-KTE, trust trajectory of the faulty robot (it should decrease).
