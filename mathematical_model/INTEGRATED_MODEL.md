# Integrated Mathematical Model

**Status:** [PROPOSED]. This file ties all mechanism equations into **one** update map and checks consistency. Equation labels refer to the mechanism files. Symbols are in [NOTATION](NOTATION.md).

## 1. The Single Object

The system is the POSG 𝔊 ([SYSTEM_FORMALIZATION](SYSTEM_FORMALIZATION.md)), with each robot i ∈ 𝒩 running:

- **Policy** (SF-2): bandit π^B (CB-1, CB-2) → strategy z; RL bids Q (RL-1) → CBBA → goal u; communication π^C = AKS (KS-3, KS-4) ∘ AKT (KT-2) ∘ MOAC (MO-1) ∘ protocol rules.
- **Update operator** (SF-3): 𝕌_i = 𝕌^lex ∘ 𝕌^learn ∘ 𝕌^mem ∘ 𝕌^recon ∘ 𝕌^trust ∘ 𝕌^verify ∘ 𝕌^map.

## 2. Coupled Update Map (one primitive step t → t+1, robot i)

| Order | Operator | Reads | Writes | Equations |
|---|---|---|---|---|
| 1 | 𝕌^map | o^sense, map-channel messages | m_i, x_i, T^{ij}, anchors | CS-1, CS-2, CS-3 |
| 2 | 𝕌^verify | new detections, evidence set in 𝓚_i, ω | λ_{i,g}, local target states, verification requests | MAV-1 … MAV-6 |
| 3 | 𝕌^trust | outcomes of earlier accepted items (verification results at this step, reconciliation verdicts, trial results) | r, s ⇒ T_ij^κ | TR-1, TR-2 |
| 4 | 𝕌^recon | merged 𝓚_i, T_ij^κ (just updated), SLAM uncertainty | resolution records, escalations, retractions | KR-1, §3 tests, HSCV |
| 5 | 𝕌^mem | episodic record ε (fields in MEMORY_MODEL), resolved knowledge | 𝓗^E, 𝓗^S, 𝓗^P | MM-1, consolidation |
| 6 | 𝕌^learn | R_i (RW-1…RW-4), memory replay, macro-step end flag, received components | w_i (RL-2, RL-3); θ_i (CB-4) at macro-step end; η (BD-4); library ops (SE-1, SE-2); integration (SI-1, SI-2) | — |
| 7 | 𝕌^lex | received symbols, echo results, DECIDE records | ς_i, 𝒱_i^priv, versions | EC-1 … EC-3, VM-1, VM-2, SC-1, SC-2 |

**Within-step acyclicity.** Each operator reads only operators earlier in the order, or quantities from step t. Trust (3) uses outcomes observed *now* about items accepted *earlier*. Reconciliation (4) uses trust just updated. Learning (6) uses the final reward of the step. There is no circular dependency inside a step.

## 3. Justification of the Order

1. The map must update first because verification and conflict tests use current poses and transforms.
2. Verification precedes trust because verification outcomes are trust evidence.
3. Trust precedes reconciliation because resolvers weight evidence by trust.
4. Memory precedes learning so that replay includes the current experience.
5. The lexicon updates last because it depends on communication outcomes only, and nothing in this step reads it after decoding. Decoding at receive time uses Λ_{i,t}.

## 4. Cross-Step Feedback Loops (and why they are well-defined)

| Loop | Path | Stabilising element |
|---|---|---|
| L1 Trust–sharing | T → ω → accepted evidence → verification outcome → T | Forgetting λ_T bounds counts. ω ∈ [0,1]. |
| L2 Diversity–learning | η → bandit selections → D → η | Clipping [η_min, η_max]. Small κ_D. Band [D^lo, D^hi]. |
| L3 Reward–redundancy | α(ρ^red) → R → behaviour → ρ^red | α ∈ [α_min, α_max]. ρ^red averaged over W_ρ. |
| L4 Transfer–diversity | received strategies → adoption → D → BD-5 gate | BD-5. Partial blending. |
| L5 Meetings–disagreement | disagreement → meeting → decisions → disagreement | Cooldown T_cool. Quorum. |
| L6 Language–reliability | symbols → decode errors → echo → ς | Bounded ς ∈ [0,1]. Safety core frozen. |

All loops pass through at least one bounded quantity and cross a time step, so the composed map is well-defined. **No stability or convergence of these loops is claimed.** Each is monitored by a diagnostic (variance or oscillation of the looped quantity) in experiments (CL-3).

## 5. Consistency Checks

| Check | Result |
|---|---|
| **Probability normalisation** | p_{i,k}^d (BD-1) is normalised with smoothing. P_j(z \| w, ctx) (EC-2) is normalised by construction. FR-2 is normalised over two hypotheses. σ(λ) ∈ (0,1). Categorical attribute posteriors (KR §3) are normalised. |
| **Bounded parameters** | α_i ∈ [α_min, α_max] ⊂ (0,1). ω, T, Q^ev, C^ctx, conf, c^int ∈ [0,1]. ς ∈ [0,1]. η ∈ [η_min, η_max]. w clipped to [−w_max, w_max]. D ∈ [0, ln 2]. 𝛌^MO is on the simplex. Every memory is capacity-bounded. |
| **Dimensional consistency** | Reward terms carry unit weights (RW-1). VoI, λ_c·cost, ΔÛ_meet, C_meet, U_assist and V_j are all in reward units, as *amounts* of reward, not rates: rates (G, perf means, V̄_change, r̄_R) are converted to amounts by an explicit horizon before any comparison (W_post·N_reach in MP-1, T̂_meet·N_reach in MP-2, H_use in KT-1 and BD-5). Bandit rewards (CB-3) and the trial test (SI-2) compare rates with rates. SI-1 is a squared-error difference and is used only as the H4 sign test, never against a price. Log-odds and LLRs are dimensionless (nats). Distances enter only through priced terms (λ_d) or normalised features. |
| **Single writer** | Θ_i, 𝓗_i, T_i and Λ_i^priv are written only by robot i (INDEPENDENT_INTELLIGENCE (I1)–(I3)). Shared keys are CRDT or single-writer. |
| **No master** | No equation requires a value computed by a designated robot. Collective outcomes require a quorum of any members. |
| **No pheromone-like field** | No spatially indexed, deposited-and-decaying attraction/repulsion variable exists (PREDECESSOR_ACO_ASSESSMENT §2). |
| **No universal LWW** | LWW appears only for single-writer status registers. All multi-writer data uses G-Sets plus evidence-based resolution. |

## 6. Computational Budget (per robot)

| Component | Per-call cost | Frequency |
|---|---|---|
| Bandit (4 sub-bandits) | O(Σ_d L_d · d_b³) update (discounting is not rank-1), O(Σ_d L_d · d_b²) selection | per macro-step |
| RL bids | O(U_max · (ray-cast + d_q)) | per goal decision |
| CBBA | O(L_b · tasks) per iteration; ≤ diameter × tasks iterations | per allocation |
| Trust / acceptance | O(1) per message | per message |
| AKS knapsack | O(n log n), n = candidates × N | per comm window |
| Verification | O(\|E_g\|) + O(N) | per evidence / decision |
| Reconciliation | O(touched keys × gate candidates) | per merge |
| Memory | O(K_E log K_E) amortised | per insertion batch |
| Lexicon | O(1) per symbol | per message |
| Failure detection | O(N) | per heartbeat |

All of these are polynomial and small for N = 3 with the bounded sets defined above. The dominant costs are expected to be ray-casting for information gain and the SLAM framework itself (owned by SLAM). Profiling in Phase 9 confirms or refutes this.

## 7. Simplification Register (where the model was deliberately simplified)

| Mechanism | Full version | Simplified default | Reason |
|---|---|---|---|
| Strategy bandit | 81-arm product | 4 factored sub-bandits | Sample efficiency (CL-9) |
| RL | Per-strategy weights | Shared w with strategy-dependent features | Data efficiency |
| Reward weight | Learned α | Rule RW-4 or constant | Anti-manipulation (CL-4) |
| Credit | Shapley | One-step difference reward | Online feasibility |
| Emergent comms | Neural, open-ended | Naming game over a fixed meaning space | Interpretability, GC-6 |
| MOAC weights | Learned 𝛌 | Rank-order rule table | Transparency |
| Verification planning | Non-myopic | Myopic EIG | Feasibility |
| Failure classifier | Learned model | Naive Bayes with calibrated tables | Interpretability |

## 8. Global Hypotheses Implied by the Model

H1–H7 in [EXPERIMENTAL_DESIGN](../experiments/EXPERIMENTAL_DESIGN.md). None is assumed true.
