# Mathematical Model Report — Equation Catalogue

A one-page-per-mechanism reference sheet listing **every labelled equation**, its purpose, its domain or bound, and its file. Symbols: [NOTATION](../mathematical_model/NOTATION.md). Coupling: [INTEGRATED_MODEL](../mathematical_model/INTEGRATED_MODEL.md).

## 1. Framework

| Label | Equation | Purpose | File |
|---|---|---|---|
| SF-1 | ξ_{i,t+1} = 𝕌_i(ξ_{i,t}, a_{i,t}, o_{i,t+1}) | Internal-state update | SYSTEM_FORMALIZATION |
| SF-2 | z ~ π^B(·\|φ), u ~ π^Q(·\|ξ, z), c = π^C(ξ) | Hierarchical policy | SYSTEM_FORMALIZATION |
| SF-3 | 𝕌_i = 𝕌^lex ∘ 𝕌^learn ∘ 𝕌^mem ∘ 𝕌^recon ∘ 𝕌^trust ∘ 𝕌^verify ∘ 𝕌^map | Fixed update order (acyclic) | SYSTEM_FORMALIZATION |
| SF-4 | Γ_e = Σ_t γ_Γ^t R^col(t) | Team objective | SYSTEM_FORMALIZATION |
| II-1 | ξ_{i,0} = ξ_0 except (i, x_{i,0}, ζ_i) | Identical initialisation | INDEPENDENT_INTELLIGENCE |

## 2. Reward and Learning

| Label | Equation | Bound / note | File |
|---|---|---|---|
| RW-1 | R^col = w_cov ΔCov + w_conf N_conf + w_rej N_rej − w_fp N_fp − c_E ΔE − c_t Δt | bounded per step | HYBRID_REWARD_MODEL |
| RW-2/3 | R_i^ind = R^col − R^col_{−i} (closed form via unique/pivotal events) | difference reward | HYBRID_REWARD_MODEL |
| RW-4 | α_i = α_max − (α_max − α_min) ρ̂^red, β_i = 1 − α_i | α ∈ [α_min, α_max] ⊂ (0,1) | HYBRID_REWARD_MODEL |
| RW-5 | s_k = median over pilot episodes of the episode total of term k (s_conf also scales N_fp; structural bound if 0) | > 0 | HYBRID_REWARD_MODEL |
| RW-6 | λ_r^ROC = (1/n) Σ_{l≥r} 1/l, w_k = λ_{rank(k)}^ROC / s_k | centroid of the ordered simplex | HYBRID_REWARD_MODEL |
| RW-7 | w_fp = κ_fp w_conf, κ_fp = 1 + π_1 r̂_1/(π_0 α_W) | κ_fp > 1 | HYBRID_REWARD_MODEL |
| CB-1/2 | z^d = argmax φ^⊤θ̂_{z^d} + η√(φ^⊤A^{−1}φ) | LinUCB | CONTEXTUAL_BANDITS |
| CB-3 | G_{i,k} = (1/τ_k) Σ_{t∈k} R_i(t) | reward rate | CONTEXTUAL_BANDITS |
| CB-4 | A ← γ_b A + (1−γ_b)λ_A I (+ φφ^⊤), b ← γ_b b (+ (G − Ḡ^b)φ) | A ⪰ λ_A I | CONTEXTUAL_BANDITS |
| RL-1 | Q_i(ξ, u; z) = w_i^⊤ ψ(u; z) | linear | REINFORCEMENT_LEARNING |
| RL-2/3 | δ = Σ γ^l R + γ^{τ_u} Q′ − Q; w ← clip(w + α_q δ ψ) | SMDP-SARSA, clipped | REINFORCEMENT_LEARNING |
| RL-4 | bid_i(u) = Q_i(ξ, u; z); bid⁺ = Q + w_max d_q + ε_b (common shift) | CBBA bid (frozen per round), ≥ ε_b | REINFORCEMENT_LEARNING |
| RL-5 | replay: w ← clip(w + α_q ω_ε (G_ε^MC − w^⊤ψ_ε) ψ_ε) | Monte-Carlo target, no bootstrap | REINFORCEMENT_LEARNING |
| HL-1 | delayed correction b_{z_old} += γ_b^{Δk}(ΔR/τ_old)φ_old | credited to the earning arm | HYBRID_LEARNING_MODEL |
| HL-2 | delayed correction w += α_q γ^l ΔR ψ_old (clipped) | credited to the earning goal | HYBRID_LEARNING_MODEL |

## 3. Diversity

| Label | Equation | Bound | File |
|---|---|---|---|
| BD-1 | p^d_{i,k}(ℓ) = (n + ε_L)/(Σn + L_d ε_L) | simplex | BEHAVIORAL_DIVERSITY |
| BD-2 | D_k = ¼ Σ_d mean_{i<j} JS(p_i^d ‖ p_j^d) | [0, ln 2] | BEHAVIORAL_DIVERSITY |
| BD-3 | every W_P: s* ← s*·sign(ΔP̄) (kept if 0), D* ← clip(D* + κ_* s*) | [D^lo, D^hi] | BEHAVIORAL_DIVERSITY |
| BD-4 | η_{i,k+1} = clip(η + κ_D ŝ_η (D* − D̂)), ŝ_η online sign estimate | [η_min, η_max] | BEHAVIORAL_DIVERSITY |
| BD-5 | adopt iff Ĝ_gain^div > λ_div max(0, D^lo − D̂_after) | reward units | BEHAVIORAL_DIVERSITY |

## 4. Trust, Sharing, Transfer

| Label | Equation | Bound | File |
|---|---|---|---|
| TR-1 | T = (r+1)/(r+s+2) | (0,1) | ADAPTIVE_TRUST |
| TR-2 | r, s ← λ_T r, λ_T s (+ w_o) | r + s ≤ max w_o/(1−λ_T) | ADAPTIVE_TRUST |
| TR-3 | Q^ev = (1 − e^{−n/n_0}) e^{−age^rec/τ_age}, frozen at reception | [0,1) | ADAPTIVE_TRUST |
| TR-4 | C^ctx = exp(−d_ctx²/2σ_ctx²), d_ctx = √tr(J Σ_T J^⊤) for map/target | (0,1] | ADAPTIVE_TRUST |
| TR-5 | ω = T · Q^ev · C^ctx · conf | [0,1] | ADAPTIVE_TRUST |
| TR-6 | Δλ(e) = ω ρ^ind LLR_e (inside recomputation) | — | ADAPTIVE_TRUST |
| TR-7 | leave-one-source-out: check j's evidence against Λ^{−j} vs A^SPRT/B^SPRT | — | ADAPTIVE_TRUST |
| KS-1 | VoI = κ_type rel Δ | reward units | ADAPTIVE_KNOWLEDGE_SHARING |
| KS-2 | κ_type ← clip(κ + α_κ(y − κ rel Δ) rel Δ) | [0, κ_max] | ADAPTIVE_KNOWLEDGE_SHARING |
| KS-3 | max Σ(VoI − λ_c cost) s.t. Σ cost ≤ B | knapsack | ADAPTIVE_KNOWLEDGE_SHARING |
| KS-4 | query iff U^unc κ_query^{type(q)} − λ_c cost > θ_query(z^info) | — | ADAPTIVE_KNOWLEDGE_SHARING |
| KS-5 | Δ_j^KL = KL(Bern(σ(λ̂_j + ρ^ind LLR)) ‖ Bern(σ(λ̂_j))) | ≥ 0 | ADAPTIVE_KNOWLEDGE_SHARING |
| KS-6 | y_obs = [used · dec-changed · W_KS(r̄^post − r̄^pre)]_{−y_max}^{y_max} (symmetric clip, A19 #12) | reward units | ADAPTIVE_KNOWLEDGE_SHARING |
| KT-1 | Û_j = Ĝ_j · app_j (g3/g4: Ĝ_j includes × H_use) | ≥ 0, reward units | KNOWLEDGE_TRANSFER |
| KT-2 | g* = argmax_g Û − λ_c cost | — | KNOWLEDGE_TRANSFER |
| SI-1 | Ĝ_gain^off = err(w_i) − err(w_x) − c_se SE | — | ADAPTIVE_STRATEGY_INTEGRATION |
| SI-2 | Welch one-sided test on block means of Ḡ_trial − Ḡ_own | level a_trial | ADAPTIVE_STRATEGY_INTEGRATION |
| SE-1 | ℓ* = argmax perf_ℓ(c) − λ_sw 𝟙[ℓ ≠ active] | — | STRATEGY_EVOLUTION |
| SE-2 | Page–Hinkley alarm g_k − min g > λ_PH | — | STRATEGY_EVOLUTION |
| SE-3 | w ← w + α_q[δψ − λ_ewc F⊙(w − w*)] (extension) | — | STRATEGY_EVOLUTION |

## 5. Coordination

| Label | Equation | File |
|---|---|---|
| NC-1 | pass iff \|participants\| ≥ ⌊N/2⌋+1 ∧ YES > half ∧ no safety veto | NEGOTIATION_AND_CONSENSUS |
| NC-2 | YES on π only if lock_j(key(π)) ∈ {∅, b_π} and b_π is the highest open ballot | NEGOTIATION_AND_CONSENSUS |
| MP-1 | ΔÛ_meet = σ(ω_m^⊤ f) V̄_change W_post N_reach (total, reward units) | ADAPTIVE_MEETING_PROTOCOL |
| MP-2 | C_meet = N_reach T̂_meet max(0, r̄_R − r̄_R^pause) + λ_c bytes_meet | ADAPTIVE_MEETING_PROTOCOL |
| MP-3 | meet iff ℱ^safe ∨ (ΔÛ − C > 0 ∧ cooldown) | ADAPTIVE_MEETING_PROTOCOL |

## 6. Memory and Knowledge

| Label | Equation | File |
|---|---|---|
| MM-1 | prio = Σ ν_m rk_m, ν ∈ simplex | MEMORY_MODEL |
| KR-1 | escalate iff impact > θ_esc ∧ conf < θ_conf | KNOWLEDGE_RECONCILIATION |
| (HPSM) | CRDT joins per key type; single-writer registers only for own status | PRIVATE_SHARED_KNOWLEDGE |

## 7. Language and Communication

| Label | Equation | Bound | File |
|---|---|---|---|
| EC-1 | invent iff f(z)(L(z) − L_w) ≥ θ_inv ∧ no usable word | — | EMERGENT_COMMUNICATION |
| EC-2 | P(z\|w, ctx) ∝ ς(w, z) P(z\|ctx) | normalised | EMERGENT_COMMUNICATION |
| EC-3 | ς ← ς + δ_+^eff(1−ς) (δ_+^eff ≥ 0); competitors ← (1−δ_−)ς; failure: ς ← max(ς, ς_0) | [0,1] | EMERGENT_COMMUNICATION |
| VM-1/2 | promote iff users ≥ 2 ∧ LB_q(Beta) ≥ θ_prom ∧ non-safety | — | VOCABULARY_MANAGEMENT |
| SC-1 | Δ^sem = mean_w 𝟙[decodings differ] | [0,1] | SEMANTIC_CONSISTENCY |
| SC-2 | p^sync = clip(p_min + κ_s(Δ̂ + ê)) | [p_min, 1] | SEMANTIC_CONSISTENCY |
| CR-1 | q̂ ← (1−β_q) q̂ + β_q 𝟙[ACK] | [0,1] | COMMUNICATION_RELIABILITY |
| CR-2 | c^int = P(ẑ\|w, ctx) 𝟙[version] plaus | [0,1] | COMMUNICATION_RELIABILITY |
| CR-3 | p^ver = 1 (critical) or clip(κ_v(1 − c^int)) 𝟙[q̂ ≥ q_min] | [0,1] | COMMUNICATION_RELIABILITY |
| MO-1 | h = argmax 𝛌^⊤ f̄_h + η_c √(ln n_c(ctx) / n_h(ctx)), +∞ bonus if n_h = 0 | — | MULTI_OBJECTIVE_COMMUNICATION |

## 8. Verification, Failure, Mapping

| Label | Equation | File |
|---|---|---|
| MAV-1 | λ_{i,g} = λ_0 + Σ_{e unique} ω ρ^ind LLR_e | MULTI_AGENT_VERIFICATION |
| MAV-2a/b | LLR_e = c_LLR Σ_stage ln(p(s\|real)/p(s\|¬real)); ρ^ind ∈ {1, ρ_c} | MULTI_AGENT_VERIFICATION |
| MAV-3 | A = ln((1−β^rob)/α^rob), B = ln(β^rob/(1−α^rob)), α^rob = α_err/N, β^rob = β_err/N | MULTI_AGENT_VERIFICATION |
| MAV-4 | verify iff B^SPRT < Λ < A^SPRT ∧ max_j V_j > 0 | MULTI_AGENT_VERIFICATION |
| MAV-5 | EIG_j = H_b(p) − E_o[H_b(p\|o)] | MULTI_AGENT_VERIFICATION |
| MAV-6 | V_j = κ_EIG ρ^ind EIG − λ_d d − λ_r risk (s.t. access, battery) | MULTI_AGENT_VERIFICATION |
| MAV-7 | Λ_{i,g} = λ_{i,g} − λ_0(g) = Σ ω ρ^ind LLR_e (SPRT statistic) | MULTI_AGENT_VERIFICATION |
| MAV-8 | FP_g = 𝟙[decoy g ever team-Confirmed], X = Σ FP_g; PASS iff U_CP(X/D_eff, n_dec/D_eff) ≤ α_W ∧ U_boot ≤ α_W | MULTI_AGENT_VERIFICATION |
| MAV-9 | R(α,β) = π_0 C_FP α_W + π_1 C_FN β_W + c_obs(π_0 E_0N + π_1 E_1N) | MULTI_AGENT_VERIFICATION |
| FR-1 | φ = −log₁₀ SF(Δt), σ̃_h = max(σ_h, σ_min), log-erfc evaluation | FAILURE_RECOVERY |
| FR-2 | P(H_fail\|ev) naive Bayes, prior P̂(fail\|suspected), Laplace-smoothed tables | FAILURE_RECOVERY |
| FR-3 | assist iff P_rec V_rec − λ_d d − λ_r risk > 0 | FAILURE_RECOVERY |
| FR-4 | V_rec = Σ_type κ_type rel̄_type Δ̄_type n̂_type^miss | FAILURE_RECOVERY |
| CS-1 | robust pose-graph least squares | COLLABORATIVE_SLAM |
| CS-2 | L_W = clip(L_0 + Σ_i ω_{fi}^{map}(L_i^sub − L_0), L_min, L_max) | COLLABORATIVE_SLAM |
| CS-3 | p_W(e) = T^{Wi}(x_node) ⊕ o_rel | COLLABORATIVE_SLAM |
