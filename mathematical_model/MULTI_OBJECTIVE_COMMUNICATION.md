# Multi-Objective Adaptive Communication (MOAC) and Hybrid Communication Adaptation (HCA)

**Decisions:** D24, D25 · **Status:** [PROPOSED]; multi-objective framing per [Hayes2022].

## 1. Purpose

Communication behaviour must balance five approved objectives: efficiency, accuracy, cooperative performance, cost and decision improvement. Their relative importance varies with conditions. Each robot adapts its own communication behaviour (HCA), and successful adaptations can be adopted team-wide.

## 2. Objective Vector (per window W_c)

| Objective | Definition (window W_c) | Normalised range |
|---|---|---|
| f_eff (efficiency) | Delivered VoI (KS-1, for delivered items) per byte sent | [0,1] via pilot min–max |
| f_acc (accuracy) | 1 − decode-error rate (echo mismatches / echoes; plus retractions of sent evidence) | [0,1] |
| f_coop (cooperative performance) | Team reward rate from 𝓚_i | [0,1] via pilot min–max |
| f_cost (cost) | clip_{[0,1]}(1 − bytes_sent / B_ref) (higher is cheaper) | [0,1] |
| f_dec (decision improvement) | Fraction of sent items reported as decision-changing (ACK feedback) | [0,1] |

Values normalised by pilot min–max (f_eff, f_coop) are clipped to [0,1], because online values can fall outside the pilot range, and bytes_sent can exceed B_ref [PROPOSED]. This keeps the scalarised utility in [0,1].

## 3. Control Variables: Communication Profiles

A **profile** h = (λ_c, B, κ_v, θ_use) bundles the parameters that the communication modules use: the price in KS-3, the budget, the echo scale in CR-3, and the symbol-use threshold in EC. The profile set ℋ is a small grid (e.g., 3 levels per parameter, pruned to M_h profiles). Each profile's objective vector f̄_h is learned online per context cluster.

## 4. Importance Weights (context-dependent)

𝛌^MO(ctx) ∈ simplex over the 5 objectives.

- **Minimal (default):** a transparent rule table that the team defines as priority orderings per condition. Examples: emergency active ⇒ accuracy first; mean q̂ low ⇒ cost first; verification pending ⇒ decision improvement and accuracy first; otherwise uniform. The table is documented and versioned, and no numeric weights are invented: each ordering is converted into weights by the rank-order-centroid formula λ_r^ROC = (1/5) Σ_{l=r}^{5} 1/l for the objective ranked r. (The superscript distinguishes it from the risk price λ_r of MAV-6.) Ties and partial orderings [PROPOSED]: objectives that the rule does not order relative to each other form a tie group, and each member of a tie group occupying ranks r..r+m−1 receives the mean of λ_r^ROC … λ_{r+m−1}^ROC, so the weights still sum to 1 and no tied objective is privileged. That formula is the rank-order-centroid (ROC) conversion from rankings to weights [Barron1992; BarronBarrett1996] [ESTABLISHED]. It is deterministic and has no free parameters. An open-access statement of the formula is in [Hatefi2023].
- **Extension:** choose 𝛌 from a finite set by a bandit whose reward is the team reward rate.

## 5. Profile Selection (per window)

h_i = argmax_{h∈ℋ} [ 𝛌^MO(ctx)^⊤ f̄_{i,h}(ctx) + η_c · √( ln n_c(ctx) / n_{i,h}(ctx) ) ],  n_c(ctx) = Σ_{h∈ℋ} n_{i,h}(ctx)          (MO-1)

n_{i,h}(ctx) is the number of windows in which i used h in context cluster ctx. When n_{i,h}(ctx) = 0 the bonus is +∞, so every untried profile is played once before any comparison (ties broken by seed ζ_i), as in UCB1. Justification: this removes the division by zero and makes the count in the logarithm the total over the same profiles and cluster.

This is UCB1-style selection over profiles with scalarised objectives. Linear scalarisation cannot reach non-convex parts of the Pareto front [Hayes2022]. That limitation is accepted for interpretability.

## 6. Hybrid Communication Adaptation (HCA, D25)

- **Individual level:** each robot runs MO-1 with its own statistics, and its lexicon evolves (EC). This is independent improvement.
- **Team level:** the **team protocol** P^team = (default profile set ℋ, default rule table, message-type schema version) is stored in 𝓚.
- **Promotion of improvements:** if robot i finds a profile h* whose scalarised utility exceeds the team default h_0 with statistical confidence (one-sided test on window means, i's own data), it proposes PROTOCOL_UPDATE(h*, evidence) through the collective protocol. Peers may run trial windows with h* (the same trial-adoption machinery as ASI, [ADAPTIVE_STRATEGY_INTEGRATION](ADAPTIVE_STRATEGY_INTEGRATION.md)) and vote with their own trial results. A quorum DECIDE increments the protocol version.
- Robots are **not forced** to use the team default. It is the starting point and fallback, which keeps individual autonomy.

## 7. Relationship to Other Equations

Sets λ_c and B (KS-3), κ_v (CR-3) and θ_use (EC). Reads q̂ (CR-1), ACK feedback, and the team reward rate.

## 8. Computational Cost

O(|ℋ| · 5) per window.

## 9. Parameters

W_c, B_ref, the grid levels, η_c, and the significance level of the promotion test.

## 10. Validation

Profile trajectories over conditions (descriptive). AB2-c: fixed profile vs. MOAC. Metrics: M-COMM, M-CREL, M-COLL.
