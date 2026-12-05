# Adaptive Strategy Integration (ASI) and Hybrid Adaptive Evaluation (HAE)

**Decisions:** D27, D29 · **Status:** [PROPOSED].

## 1. Purpose

A receiving robot independently evaluates a received strategy or policy component (g3/g4, [KNOWLEDGE_TRANSFER](KNOWLEDGE_TRANSFER.md)) and decides whether to **adopt, integrate a component, modify (blend), reject, or archive** it. Robots are never forced to converge to identical policies.

## 2. HAE: Six-Stage Gated Evaluation

The six approved criteria are applied as a pipeline, cheapest first. Each gate can stop the pipeline.

| Gate | Criterion | Test |
|---|---|---|
| H1 | Context compatibility | C_i^ctx(x) ≥ θ_ctx (TR-4, strategy class) |
| H2 | Source reliability | ω_{ij}(x) ≥ θ_acc (TR-5) |
| H3 | Risk assessment | The candidate does not lower safety margins below i's bounds: reserve(x) ≥ reserve_min, the path-risk weight of x stays within the bounds of i's allowed z^risk range, and no safety feature weight changes sign |
| H4 | Expected performance gain (offline) | Ĝ_gain^off(x) > 0, estimated on i's own replay data (§3) |
| H5 | Diversity check | BD-5: Ĝ_gain^div > λ_div · max(0, D^lo − D̂_after), with Ĝ_gain^div the pessimistic reward-rate gain times H_use ([BEHAVIORAL_DIVERSITY](BEHAVIORAL_DIVERSITY.md) §4). Ĝ_gain^off is not used here because it measures prediction error, not reward |
| H6 | Experimental validation (online trial) | Trial adoption with a sequential test (§4) |
| — | Long-term learning benefit | Independent of the H6 outcome: archive x in 𝓗^P if it is novel (§5) |

## 3. Offline Gain Estimate (H4)

Using i's own recent episodic records 𝓡 (no new actions needed):

- For a w-component: compare predictive error. err(w) = mean_{ε∈𝓡} (G_ε^target − w^⊤ψ_ε)², where G^target = G_ε^MC is the realised Monte-Carlo return of ε (RL-5).
  Ĝ_gain^off = err(w_i) − err(w_x) − c_se · SE(err difference)  (positive only if clearly better)       (SI-1)
- For bandit stats: compare the predicted rewards θ̂^⊤φ against the realised centred reward G − Ḡ^b on 𝓡 in the same way (each side centred on its own Ḡ^b, CB-4).

This is a policy-*evaluation* proxy (value-prediction accuracy). It does not measure control performance directly, which is why H6 exists.

## 4. Trial Adoption (H6)

For T_trial macro-steps, robot i splits time into consecutive blocks of B_blk macro-steps. In each block it uses the candidate-modified learner with probability p_trial and its own learner otherwise (an interleaved A/B design with block randomisation). It then compares block-mean reward rates in matched context clusters:

Δ̂ = Ḡ_trial − Ḡ_own (means of block means); accept iff the one-sided Welch test on the block means rejects H0: Δ ≤ 0 at level a_trial         (SI-2)

Justification: consecutive macro-step rewards are autocorrelated (shared map state, battery and peers), which makes a per-macro-step Welch test anti-conservative. Block means are closer to independent [PROPOSED]. B_blk is calibrated as the smallest block length for which the lag-1 autocorrelation of block means of G in pilots is not significantly different from 0, and T_trial must contain enough blocks for the test to have useful power.

Trial steps are counted. The trial is aborted early (Restore) if Page–Hinkley fires on trial steps (SE-2).

**Outcome → action:**

| Outcome | Action |
|---|---|
| Accept, x is a whole strategy | **Adopt** (Replace via library; old active learner snapshotted) |
| Accept, x is a component | **Integrate component** (partial Modify) |
| Inconclusive with positive Δ̂ | **Modify:** blend w ← (1−ρ_b) w_i + ρ_b w_x with ρ_b = ω·min(1, Δ̂/Δ_ref), then probation (STRATEGY_EVOLUTION §6) |
| Reject | Keep own learner. Trust update TR-2 for class strategy, with w_o = check strength. |

## 5. Archive for Long-Term Benefit

x is archived if its signature is novel, i.e., min_{ℓ∈𝓗^P} ‖φ̄_x − φ̄_ℓ‖ > θ_nov. It can later be selected by SE-1 when its context arises.

## 6. Why Convergence Is Not Forced

- Adoption happens only on the receiver's own evidence (H4, H6).
- The diversity gate (H5) explicitly penalises homogenisation.
- Blending is partial (ρ_b < 1).

## 7. Relationship to Other Equations

TR-4/TR-5, BD-5, SE-1/SE-2, MM replay data, TR-2 (trust feedback), CB/RL learners.

## 8. Computational Cost

H4: O(|𝓡| · d_q). H6: no extra computation, but T_trial macro-steps of exposure.

## 9. Limitations

- H6 costs performance if the candidate is bad. p_trial limits the exposure.
- Small trial samples ⇒ low statistical power ⇒ many "inconclusive" outcomes. This is expected and is handled by the Modify path.

## 10. Parameters

θ_ctx, θ_acc, reserve_min, c_se, T_trial, B_blk, p_trial, a_trial, Δ_ref, θ_nov, λ_div, H_use.

## 11. Validation

AB2 and AB3 together: accept-all integration vs. HAE. Faulty-peer condition: a peer shares a deliberately degraded strategy, and the rejection rate is measured. Metrics: M-KTE, M-DIV.
