# Adaptive Strategy Evolution (ASE) and Continual Learning

**Decision:** D9 · **Status:** [PROPOSED]; continual-learning background [Parisi2019; Kirkpatrick2017]; behaviour repertoire idea [Cully2015].

## 1. Purpose

Let each robot **modify part of** its strategy, **replace** it, **preserve** previous experience, and **restore** earlier strategies, without catastrophic forgetting.

## 2. What a "Strategy" Is (formally)

A strategy-library entry stores a snapshot of the learner:

ℓ = ( id, θ-stats = {A_{z^d}, b_{z^d}} for the 4 sub-bandits with their centring offset Ḡ^b (CB-4), w (RL weights), φ̄_ℓ (mean context during use), perf_ℓ(c) = (mean, var, n) of G per context cluster c, origin ∈ {own, peer j}, parent id, created, status )

The procedural memory 𝓗^P holds up to K_P entries ([MEMORY_MODEL](MEMORY_MODEL.md)).

## 3. Operations

| Operation | Trigger | Effect |
|---|---|---|
| **Snapshot** | Episode end; or a new best moving-average G in a context cluster | Store the current learner as a new entry, with parent = previous active entry |
| **Modify (partial)** | Integration of a peer component (ASI) or a local perturbation | Replace or blend one *component*: a sub-bandit's stats, or a feature-group block of w |
| **Replace** | Change alarm (§4) and a library entry predicted to be better in the current context | Active learner ← ℓ* |
| **Restore** | Performance drop after Modify/Replace, detected during a probation window | Active learner ← pre-change snapshot |

**Replacement choice:**

ℓ* = argmax_{ℓ∈𝓗^P} [ perf_ℓ(c_now).mean − λ_sw · 𝟙[ℓ ≠ active] ] subject to perf_ℓ(c_now).n ≥ n_sw     (SE-1)

λ_sw is a switching margin, in reward-rate units, that prevents thrashing. When n is too small for cluster c_now, the nearest cluster by context distance is used.

## 4. Change Detection (Page–Hinkley test on reward rate)

Detects a sustained *decrease* in G_{i,k}. Let Ḡ_{k′} be the running mean of G up to macro-step k′, and define the cumulative deviation

g_k = Σ_{k′≤k} ( Ḡ_{k′} − G_{i,k′} − δ_PH ).

The alarm fires when

g_k − min_{k′≤k} g_{k′} > λ_PH.          (SE-2)

g_k rises when rewards fall below their running mean by more than δ_PH. The alarm fires once that rise since its lowest point exceeds λ_PH.

**Reset [PROPOSED].** After an alarm, and after any Replace or Restore of the active learner, the test restarts: g_k ← 0, the minimum is taken only over macro-steps after the reset, and the running mean Ḡ restarts from the next macro-step. Justification: without a reset, the pre-change mean and the accumulated deviation keep the statistic above threshold, so the alarm would fire again on every macro-step and the new learner would be judged against the old learner's reward level.

δ_PH is the tolerated drift magnitude and λ_PH the alarm threshold. The Page–Hinkley test is a classical sequential change detector built on Page's cumulative-sum scheme [Page1954] and Hinkley's change-point analysis of cumulative-sum tests [Hinkley1971] [ESTABLISHED]. Its use here, on the macro-step reward rate G_{i,k}, is [PROPOSED]. The test can be replaced by any CUSUM-type detector.

## 5. Preventing Catastrophic Forgetting

For a linear learner, forgetting means that w is overwritten by data from a new context. Mitigations:

1. **Library snapshots:** old competence is never lost, because it can be restored (SE-1). This is analogous to a behaviour repertoire [Cully2015].
2. **Rehearsal:** prioritised replay with the context-rarity term ν_4 in MM-1 keeps old contexts in the update stream [Parisi2019].
3. **Extension (EWC-style penalty)** [Kirkpatrick2017], adapted to linear TD:
   w ← w + α_q [ δ ψ − λ_ewc · F ⊙ (w − w*) ]                                  (SE-3)
   F_k ≈ mean of ψ_k² over the old context's data (a diagonal approximation of feature importance), and w* is the snapshot. This is an *adaptation*: EWC was derived for neural networks with the Fisher information, and its validity here is a [HYPOTHESIS].

## 6. Probation

After Modify or Replace, a probation window of T_prob macro-steps compares G against the pre-change snapshot's perf in the same contexts. A one-sided test at level a_prob decides between keep and Restore.

## 7. Relationship to Other Equations

Uses CB-3 (G), MM-1 (replay), ASI (incoming components) and BD-5 (diversity check before adopting).

## 8. Computational Cost

Snapshot: O(4·L_d·d_b² + d_q) memory. SE-1: O(K_P). SE-2: O(1).

## 9. Limitations

- Context clusters are a fixed quantisation, so new kinds of situations fall into existing clusters.
- Snapshots of bandit statistics (A, b) are large relative to w, though still small (12 × 10×10 matrices).

## 10. Parameters

K_P, λ_sw, n_sw, δ_PH, λ_PH, T_prob, a_prob, λ_ewc.

## 11. Validation

Forgetting test: train on map layout A, then B, then re-test on A. Compare (a) no library/no rehearsal, (b) rehearsal only, (c) library + rehearsal, (d) + SE-3. Metric: performance retention on A (part of AB7).
