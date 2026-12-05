# Adaptive Diversity Regulation (ADR)

**Decision:** D5 · **Status:** [PROPOSED]. Measurement inspired by [Balch2000; Bettini2025].

## 1. Purpose

Measure how differently the robots behave along the four dimensions, and keep that diversity *useful*: high enough that the team covers complementary strategies, low enough that behaviour does not become random.

## 2. Established Basis

- Social entropy measures team diversity [Balch2000].
- System Neural Diversity measures behavioural heterogeneity via policy distances and can be used to hold diversity at a target [Bettini2025].

## 3. Measurement

**Per-robot behavioural profile** (per dimension d, sliding window of the last W_D macro-steps, with Laplace smoothing ε_L):

p_{i,k}^d(ℓ) = ( n_{i,k}^d(ℓ) + ε_L ) / ( Σ_{ℓ′} n_{i,k}^d(ℓ′) + L_d ε_L ),  ℓ ∈ 𝒵^d           (BD-1)

**Team diversity** (mean pairwise Jensen–Shannon divergence, averaged over dimensions):

D_k = (1/4) Σ_{d} [ 2/(N(N−1)) Σ_{i<j} JS(p_{i,k}^d ‖ p_{j,k}^d) ]          (BD-2)

- JS is symmetric and bounded in [0, ln 2] (natural log), so D_k ∈ [0, ln 2]. It is finite even with zero counts, and smoothing ensures well-defined logs.
- Profiles are tiny (Σ_d L_d = 12 numbers) and are piggy-backed on heartbeats. Each robot computes its own estimate D̂_{i,k} from the latest profiles it holds, so no master is needed.

**Why the selection distribution and not policy parameters.** The selection distribution is *behaviour* (what the robot does), is comparable across robots regardless of internal parameters, and is directly interpretable along the four approved dimensions.

## 4. Regulation

**Target band.** D*_k ∈ [D^lo, D^hi] ⊂ [0, ln 2].

**Performance-coupled target (making diversity "useful").** A one-dimensional extremum-seeking (finite-difference) rule adjusts the target in the direction that improved team performance [PROPOSED]. It keeps a direction variable s*_k ∈ {−1, +1} with s*_0 = +1 and acts only at multiples of W_P:

P̄_k = moving average of the team reward rate (from 𝓚_i) over W_P macro-steps
s*_{W_P} = s*_0 = +1;  at k = n·W_P (n ≥ 2):  s*_k = s*_{k−W_P} · sign(P̄_k − P̄_{k−W_P}), keeping s*_k = s*_{k−W_P} if the sign is 0
at k = n·W_P (n ≥ 1):  D*_{k+1} = [ D*_k + κ_* · s*_k ]_{D^lo}^{D^hi};  otherwise D*_{k+1} = D*_k     (BD-3)

If the last change of target improved performance, continue in the same direction. Otherwise reverse. Justification: the earlier form multiplied by sign(D*_k − D*_{k−W_P}), which is 0 at start (D*_0 is constant) and at a clip bound, so the target never moved. A stored direction always moves, and the start value s*_0 = +1 is arbitrary because a wrong first direction is reversed after one window. The first direction update waits for n = 2 because P̄ needs two complete windows.

**Actuator.** Each robot adjusts its own bandit exploration coefficient. A larger η makes each robot's own selections more uniform, but that can raise or lower the *between-robot* divergence D (if all robots spread toward uniform, their profiles become more alike and D falls). The sign of ∂D̂/∂η is therefore estimated online rather than assumed [HYPOTHESIS, checked in pilots and AB5]:

ŝ_{η,i,k} = sign( (D̂_{i,k} − D̂_{i,k−W_P}) · (η_{i,k−1} − η_{i,k−1−W_P}) ) at k = n·W_P (end-of-window η values, so that the probe step is seen) if |η_{i,k−1} − η_{i,k−1−W_P}| ≥ Δη_probe/2 and the sign is non-zero; otherwise ŝ_{η,i,k} = ŝ_{η,i,k−1}
η_{i,k+1} = [ η_{i,k} + κ_D · ŝ_{η,i,k} · (D*_k − D̂_{i,k}) ]_{η_min}^{η_max}            (BD-4)

Pilot protocol for the sign estimate and its fallback: [PILOT_PROTOCOLS P-1](../experiments/PILOT_PROTOCOLS.md#p-1-bd-4-sign-estimate).

No sign is assumed at start: during the first window η_{i,k} = η_init, during the second η_{i,k} = η_init + Δη_probe (a probing step), and BD-4 actuates only from k = 2W_P, once the first ŝ_η exists (if that first sign is 0, the probe is repeated). Justification: with the wrong sign, the earlier rule "low D ⇒ more exploration" could push η to η_max while D kept falling. Δη_probe is calibrated as the smallest step whose effect on D̂ exceeds the window-to-window noise of D̂ in fixed-η pilots. If the estimated sign flips often in pilots, the sign is not identifiable at that noise level, and η is then held at the best fixed value from the ADR-off pilots (condition (b) in §10).

**Diversity-aware integration (coupling with D27).** If adopting a received strategy would reduce D̂ below D^lo, the receiving robot runs trial adoption ([ADAPTIVE_STRATEGY_INTEGRATION](ADAPTIVE_STRATEGY_INTEGRATION.md)) only if its expected gain exceeds a diversity cost:

adopt only if  Ĝ_gain^div > λ_div · max(0, D^lo − D̂_after)                     (BD-5)

Ĝ_gain^div = H_use · [ perf_x(c_i).mean − perf_i(c_i).mean − SE(perf_x(c_i)) − SE(perf_i(c_i)) ] is the pessimistic reward-rate gain in i's current context cluster c_i, from the strategy's perf table (STRATEGY_EVOLUTION §2) and i's own S2 table, converted to reward units by the expected-use horizon H_use ([KNOWLEDGE_TRANSFER](KNOWLEDGE_TRANSFER.md) §3) [PROPOSED]. λ_div is a price in reward units per nat of diversity. Justification: the H4 statistic Ĝ_gain^off (SI-1) is a reduction of squared prediction error, not a gain in reward, so it cannot be compared with a reward-priced diversity cost. SI-1 remains the H4 pass/fail test only.

This prevents social learning from collapsing the team into identical policies, and it is the formal interaction between ADR and ASI.

## 5. Constraints and Assumptions

- κ_D, κ_* > 0 and small. Discrete-time stability of BD-4 requires a sufficiently small gain relative to how strongly D responds to η. That response is unknown a priori, so κ_D is calibrated empirically and its stability is checked by observing oscillation (§8).
- Assumption: increasing η increases the *within-robot* dispersion of selections (a larger UCB bonus selects less-sampled arms more often). This says nothing about the sign of the effect on the *between-robot* divergence D, which is why BD-4 estimates that sign online (ŝ_η) [HYPOTHESIS]. Both the sign and the magnitude depend on the data, and the estimate is confounded by peers changing their own η at the same time.

## 6. Relationship to Other Equations

- Reads the bandit selection history ([CONTEXTUAL_BANDITS](CONTEXTUAL_BANDITS.md)) and the team reward rate ([HYBRID_REWARD_MODEL](HYBRID_REWARD_MODEL.md)).
- Writes η_{i,k} (CB-1).
- Constrains integration (BD-5).

## 7. Computational Cost

O(N² Σ_d L_d) per macro-step, which is trivial.

## 8. Limitations and Alternatives

- Diversity in *strategy selection* may not capture diversity in *trajectories*. Secondary metric: spatial dispersion of trajectories (M-DIV-2 in EVALUATION_METRICS).
- Extremum seeking is noisy, which motivates the averaging window W_P and the small κ_*.
- **Simpler alternative:** a fixed band with BD-4 only (no BD-3). Ablation AB5-b.
- **Extension:** a novelty bonus in the bandit reward (reward shaping toward being different). Not adopted, because it changes the reward that D6 approved.

## 9. Parameters and Calibration

W_D, ε_L, D^lo, D^hi, κ_*, κ_D, η_min, η_max, W_P, Δη_probe, λ_div, H_use. Calibrate D^lo and D^hi from the distribution of D_k observed with fixed η across pilots (e.g., the 10th and 90th percentiles). Calibrate κ_D by step-response tests.

## 10. Validation

H2: compare (a) ADR on, (b) ADR off (fixed η), (c) diversity suppressed (η = η_min, sharing forced), (d) maximal exploration. Metrics: M-DIV, M-COLL. A useful-diversity claim needs (a) > (b), (c), (d) on M-COLL.
