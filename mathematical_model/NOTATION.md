# Notation (Single Source of Symbols)

> **Status:** [PROPOSED] — Phase 0 design artefact. Every symbol used anywhere in this repository is defined here. Other files reference this file and do not redefine symbols. If a file needs a new symbol, it is added here first.

## 1. Conventions

| Convention | Meaning |
|---|---|
| Calligraphic (𝒮, 𝒜, …) | Sets / spaces |
| Subscript `i`, `j` | Robot (agent) indices; `i` is the deciding agent, `j` a peer |
| Subscript `−i` | All agents except `i` |
| `t` | Primitive control step (integer). Physical duration Δt is a simulator/platform parameter. |
| `k` | Macro-step (strategy decision epoch). One macro-step spans a variable number of primitive steps. |
| `e` | Episode (mission) index |
| Hat (x̂) | Estimate held by an agent |
| Superscript `κ` | Context class |
| `[x]_a^b` | Clip x to the interval [a, b] |
| `σ(·)` | Logistic function 1/(1+e^{−x}) |
| `H(·)` | Shannon entropy (nats) |
| `JS(·‖·)` | Jensen–Shannon divergence (nats, bounded by ln 2) |
| `𝟙[·]` | Indicator function |

All probabilities lie in [0,1] and all distributions are normalised. Weights that are described as "on the simplex" are non-negative and sum to 1.

## 2. System and Environment

| Symbol | Definition | Domain |
|---|---|---|
| 𝒩 = {1, 2, 3} | Set of robots; N = \|𝒩\| = 3 (architecture written for general N) | — |
| 𝒮 | Global environment state space (geometry, vehicles/targets, robot physical states, network state) | — |
| s_t | True global state at step t | 𝒮 |
| P(s_{t+1} \| s_t, a_t) | Transition kernel | probability |
| 𝒪_i, o_{i,t} | Observation space / observation of robot i | — |
| O_i(o_{i,t} \| s_t, a_t) | Observation function | probability |
| γ ∈ [0,1) | Discount factor for RL | dimensionless |
| 𝒢 | Set of candidate targets (vehicles / predefined targets) | — |
| g ∈ 𝒢 | A target hypothesis | — |

## 3. Actions and Communication

| Symbol | Definition | Domain |
|---|---|---|
| a_{i,t} = (u_{i,t}, c_{i,t}) | Joint action of robot i: physical + communication | 𝒜_i = 𝒰_i × 𝒞_i |
| u_{i,t} | Physical action (in practice: goal selection; low-level motion delegated to motion planner) | 𝒰_i |
| c_{i,t} | Communication action (a message or silence ∅) | 𝒞_i ∪ {∅} |
| μ | A message: (header, type, symbol sequence, payload, confidence, provenance) | — |
| G_t = (𝒩, E_t) | Communication graph at step t | — |
| ℓ_{ij,t} ∈ {0,1} | Link availability i↔j | — |
| q_{ij,t} ∈ [0,1] | True link quality (delivery probability), part of s^net | — |
| q̂_{ij,t} ∈ [0,1] | Robot i's estimate of q_{ij,t} (CR-1) | — |
| B_{i,t} | Communication budget of robot i over the current window (bytes or messages) | ≥ 0 |
| cost(μ) | Communication cost of message μ (same unit as B) | ≥ 0 |

## 4. Agent Internal (Information) State

ξ_{i,t} = (m_{i,t}, x_{i,t}, b_{i,t}^𝒢, 𝓗_i, 𝓚_i, T_i, Λ_i, Θ_i, z_{i,k})

| Symbol | Definition |
|---|---|
| m_{i,t} | Robot i's map estimate (occupancy grid in log-odds, from C-SLAM) |
| x_{i,t} | Robot i's pose estimate in its own frame F_i |
| F_i, F_W | Local frame of robot i; agreed common world frame |
| T^{ij} ∈ SE(2) | Estimated rigid transform from F_j to F_i |
| b_{i,t}^𝒢 | Belief over targets: {λ_{i,g}} log-odds per target |
| 𝓗_i = (𝓗_i^E, 𝓗_i^S, 𝓗_i^P) | Episodic, semantic, procedural memory |
| 𝓚_i | Robot i's replica of the Shared Team Knowledge Repository |
| T_i = {T_{ij}^κ} | Trust estimates of i about j in context class κ |
| Λ_i | Lexicon of robot i (core + private vocabulary, association scores, versions) |
| Θ_i = (θ_i, w_i) | Learning parameters: bandit parameters θ_i and RL weights w_i |
| z_{i,k} | Active strategy (option) at macro-step k |

## 5. Strategies and Behavioural Diversity

| Symbol | Definition | Domain |
|---|---|---|
| 𝒵 = 𝒵^exp × 𝒵^risk × 𝒵^plan × 𝒵^info | Strategy space (four behavioural dimensions, each a finite ordered set of levels) | finite |
| L_d | Number of levels in dimension d ∈ {exp, risk, plan, info} | integer ≥ 2 |
| z = (z^exp, z^risk, z^plan, z^info) | A strategy | 𝒵 |
| p_{i,k}(z) | Empirical strategy-selection distribution of robot i over sliding window W_D | simplex over 𝒵 (or per dimension) |
| D_k | Team behavioural diversity at macro-step k | [0, ln 2] |
| [D^lo, D^hi] | Target diversity band (constant over the mission) | ⊂ [0, ln 2] |
| η_{i,k} | Bandit exploration coefficient of robot i | [η_min, η_max] |
| κ_D | Diversity-regulation gain | > 0 |

## 6. Reward

| Symbol | Definition | Domain |
|---|---|---|
| R^col(t) | Collective (team) reward | ℝ, bounded |
| R_i^ind(t) | Individual reward (difference-reward form) | ℝ, bounded |
| R_i(t) = α_i(t) R_i^ind(t) + β_i(t) R^col(t) | Combined reward [APPROVED form] | ℝ |
| α_i(t), β_i(t) = 1 − α_i(t) | Reward weights | α ∈ [α_min, α_max] ⊂ (0,1) |
| Γ(·) | Team objective (world utility) over an episode segment | ℝ |
| ρ_t^red | Measured redundancy (fraction of duplicated effort) | [0,1] |
| c_E, c_t | Energy and time cost coefficients (calibrated, units: reward per J / per s) | ≥ 0 |

## 7. Learning

| Symbol | Definition |
|---|---|
| φ_{i,k} ∈ ℝ^{d_b} | Bandit context vector |
| A_{i,z}, b_{i,z} | LinUCB statistics for arm z (d_b×d_b matrix, d_b vector) |
| θ̂_{i,z} = A_{i,z}^{−1} b_{i,z} | Estimated arm parameter |
| γ_b ∈ (0,1] | Bandit discount factor for non-stationarity |
| ψ_{i,t}(u; z) ∈ [0,1]^{d_q} | RL feature vector of candidate goal u under strategy z |
| w_i ∈ ℝ^{d_q} | Linear value weights, shared across strategies (per-strategy w_{i,z} is an extension) |
| Q_i(ξ, u; z) = w_i^⊤ ψ_{i,t}(u; z) | Strategy-conditioned goal value |
| δ_{i,t} | TD error |
| α_q | RL step size (distinct from reward weight α_i) |
| ε_i | Exploration probability (ε-greedy within option) |

## 8. Trust and Knowledge Sharing

| Symbol | Definition | Domain |
|---|---|---|
| κ ∈ 𝒦 | Context class (information type × environmental context) | finite |
| r_{ij}^κ, s_{ij}^κ | Beta-reputation positive / negative evidence counts | ≥ 0 |
| T_{ij}^κ = (r+1)/(r+s+2) | Source-reliability (expected Beta value) | (0,1) |
| λ_T ∈ (0,1] | Trust forgetting factor | — |
| Q^ev(μ) | Evidence quality of message | [0,1] |
| C^ctx_i(μ) | Context compatibility for receiver i | [0,1] |
| conf(μ) | Sender's stated confidence | [0,1] |
| ω_{ij}(μ) | Acceptance weight (product of four factors) | [0,1] |
| θ_acc | Acceptance threshold | (0,1) |
| VoI_{ij}(x) | Estimated value of information of item x to receiver j | ℝ |
| λ_c | Price of communication (reward units per cost unit) | ≥ 0 |

## 9. Negotiation, Consensus and Meetings

| Symbol | Definition |
|---|---|
| π = (task, Û, evidence, deadline) | Proposal |
| Û_i(π) | Utility estimate of proposal by robot i |
| 𝒬 | Quorum; for N = 3, \|𝒬\| ≥ 2 |
| R_max | Maximum negotiation rounds |
| y_{i,τ} | CBBA winning-bid list of robot i for task τ |
| C_meet | Estimated cost of a collective meeting (time + communication + idle) |
| ΔÛ_meet | Estimated team-utility improvement from a meeting |
| ℱ^safe | Set of fixed (non-learned) meeting trigger events |

## 10. Memory and Knowledge

| Symbol | Definition |
|---|---|
| ε = (t, φ, z, u, ψ(u;z), R-summary, outcome, δ, origin) | An episodic memory record (fields defined in MEMORY_MODEL §2) |
| K_E, K_S, K_P | Capacities of episodic, semantic, procedural memory |
| prio(ε) | Retention priority of a record |
| κ_k = (key, value, conf, prov, vc, class) | A knowledge item in 𝓚 |
| vc ∈ ℕ^N | Vector clock |
| prov | Provenance chain (origin robot, evidence IDs, transformations) |
| 𝒳^conf = {spatial, semantic, temporal, evidence, knowledge, policy} | Conflict classes (distinct from the candidate set 𝒳_{i,t} of ADAPTIVE_KNOWLEDGE_SHARING) |

## 11. Communication Language

| Symbol | Definition |
|---|---|
| 𝒱^core | Frozen/shared core vocabulary (versioned) |
| 𝒱_i^priv | Private vocabulary of robot i |
| 𝒲 | Symbol (word) space |
| 𝒵^sem | Meaning space (discrete meaning categories) |
| ς_i(w, z) | Association score of symbol w with meaning z for robot i, ∈ [0,1] |
| δ_+, δ_− | Naming-game reinforcement / inhibition step sizes |
| v^core, v_i | Core vocabulary version; robot lexicon version |
| Δ^sem_t | Semantic drift measure ∈ [0,1] |
| p^ver(μ) | Probability of semantic verification (echo) of a message |
| 𝛌^MO ∈ simplex | Multi-objective communication weight vector |

## 12. Verification

| Symbol | Definition |
|---|---|
| λ_{i,g} | Log-odds that target hypothesis g is real (robot i's belief) |
| e ∈ E_g | An evidence record about g (index of LLR_e, ρ_e^ind, ω_{i,e}); not the episode index of §1 |
| LLR(o) | Log-likelihood ratio of observation o |
| ρ^ind ∈ (0,1] | Evidence-independence discount |
| A^SPRT, B^SPRT | Upper / lower SPRT thresholds |
| α_err, β_err | Target false-confirmation / false-rejection rates |
| EIG_j(g) | Expected information gain if robot j observes g |
| λ_d, λ_r | Prices on distance and risk in verifier selection |

## 13. Failure Detection

| Symbol | Definition |
|---|---|
| φ_{ij}(t) | φ-accrual suspicion of i about j |
| Φ_susp, Φ_fail | Suspicion thresholds |
| h_{ij} | Heartbeat inter-arrival statistics |
| P(H_fail \| ev) | Posterior, held by i about peer j, that j has actually failed rather than lost communication (FR-2) |

## 14. Mechanism Parameters and Auxiliary Symbols (by file)

Every parameter below is calibrated, not invented. The calibration procedure is given in the file named, and the general protocol in [EXPERIMENTAL_DESIGN §5](../experiments/EXPERIMENTAL_DESIGN.md).

| File | Symbols |
|---|---|
| SYSTEM_FORMALIZATION | 𝔊 (game tuple); 𝕌_i (update operator) and its components 𝕌^map, 𝕌^verify, 𝕌^trust, 𝕌^recon, 𝕌^mem, 𝕌^learn, 𝕌^lex; π_i^B, π_i^Q, π_i^C (bandit / RL / communication policies); d_{ji} (message delay, steps); 𝒞𝒞_t (connected components); Γ_e (episode team objective); γ_Γ (evaluation discount); s = (s^env, s^rob, s^net) (environment, robot and network state components); o_{i,t}^sense (local sensing part of the observation); μ_{j→i} (message from j delivered to i); 𝒢𝓇 (communication-graph process); G_t = (𝒩, E_t) (communication graph at t); E_t (its edge set) |
| INDEPENDENT_INTELLIGENCE | ζ_i (random seed); ξ_0 (common initial state) |
| HYBRID_REWARD_MODEL | w_cov, w_conf, w_rej, w_fp (task-priority weights); ΔCov, N_conf, N_rej, N_fp, ΔE (event terms); ΔCov_i^uniq, N_·,i^pivot (individual attributable events); R^col_{−i}; α_min, α_max; ρ̂_{i,t}^red; W_ρ (redundancy window); 𝓡 (ranked term set), n = \|𝓡\|, rank(k) (priority rank, 1 = most important); X_k^{(e)} (episode total of term k in pilot episode e); E_p (pilot episodes); π_ref (frozen reference policy); s_k (term scale, RW-5; s_conf also scales N_fp); λ_r^ROC (rank-order-centroid weight, RW-6); S_n (ordered weight simplex), v^m (its vertices); φ̄_fp (fraction of first confirmations that are false), φ̄_fp^req (its allowed value, RW-7); r̂_1 (pilot recall); κ_fp (false-positive multiplier, RW-7) |
| CONTEXTUAL_BANDITS | λ_A (ridge regulariser); G_{i,k} (macro-step reward rate); τ_k (macro-step length); r_h (sensing-horizon multiplier); d_b (context dimension); UCB_{i,k}(z^d) (CB-1 score); t_k (first primitive step of macro-step k); Ḡ^b_{i,k} (discounted running mean of G used to centre CB-4) |
| REINFORCEMENT_LEARNING | 𝒰_{i,t} (candidate goals); U_max (max candidates); τ_u (goal duration); ψ_{i,t}(u; z) (features); w_i (shared RL weights; w_{i,z} = per-strategy extension); w_max (clip bound); ε_min (exploration floor); bid_i(u), bid⁺ = Q + w_max d_q + ε_b (CBBA bid and its common positive shift); ε_b (bid offset); G_ε^MC (truncated Monte-Carlo return of record ε), H_MC (truncation horizon); R_{src(ε)} (reward stream of the robot that generated ε); range_max, risk_max (feature normalisers) |
| HYBRID_LEARNING_MODEL | n_goal, T_k^max (macro-step termination); B_replay (replay updates per idle period); H_corr (delayed-correction horizon); ΔR(t) = R_i^corrected(t) − R_i^used(t); k_old, τ_old, φ_old, z^d_old, ψ_old (macro-step and goal record that earned the reward); Δk, l (elapsed macro-steps, in-goal offset) |
| BEHAVIORAL_DIVERSITY | p_{i,k}^d(ℓ) (per-dimension selection profile, BD-1); W_D (profile window); ε_L (Laplace smoothing); n_{i,k}^d(ℓ) (selection counts); D̂_{i,k} (robot i's estimate); D*_k (target); κ_* (target-adaptation step); P̄_k (team reward-rate average); W_P (performance window); λ_div (diversity price); Ĝ_gain (generic expected gain of adoption; realised as Ĝ_gain^div in BD-5); D̂_after (predicted diversity after adoption); s*_k ∈ {−1,+1} (BD-3 target direction); ŝ_{η,i,k} (online sign estimate of ∂D̂/∂η); Δη_probe (initial probing step); Ĝ_gain^div (pessimistic reward-rate gain × H_use, BD-5); λ_div is a price in reward units per nat |
| ADAPTIVE_TRUST | w_o (check strength); n_obs, n_0 (evidence count, saturation); age, τ_age (staleness); d_ctx, σ_ctx (context distance, scale); T_ii^κ (self-trust); age^rec, t^rec, t^obs (reception age, reception time, newest-observation time); Λ_{i,g}^{−j} (leave-one-source-out statistic, TR-7); E_g^j (j-origin evidence on g); J_μ, Σ_{T^{ij}}, p_μ (transform Jacobian, covariance, location of μ) |
| PSEUDOCODE / ALGORITHM | T_hb (heartbeat period, steps); D_G (CBBA stability iterations); w_0 (initial RL weights encoding MAV-6: κ_EIG, −λ_d·range_max, −λ_r·risk_max); η_init (initial exploration coefficient); λ_det (detection threshold, see MAV); ℓ_0 (initial strategy-library snapshot); v_0 (initial core-vocabulary version v^core); ω_ε (replay step weight of record ε in RL-5: 1 for own records, the reception acceptance weight ω_ij for peer records; not an importance-sampling ratio) |
| TASK_ALLOCATION (CL-17, DECISION_LOG 85; text in [CL17_M22_CHECK](../docs/handoffs/CL17_M22_CHECK.md) §2) | d_f (frontier gate, `METRES`: own task f and peer task (o, f′) conflict if their centroids in F_W lie within d_f; calibrated offline against the M25 truly-matched labels, no value set); r_o (round in which originator o issued a frontier entry; a label, equal to the common round r under rule 5); s_o (o's sequence number within round r_o, incremented each time o changes one of its own frontier entries; a label, distinct from the term scale s_k of RW-5 and the count s_c); k_r (step at which round r starts, a common schedule in the run configuration, class R; distinct from the step index k of §1); D_round (round deadline in synchronous exchanges, one exchange per step, class R, with k_{r+1} − k_r ≥ D_round; distinct from D_G); live set of round r (robots alive in ground truth and in round r, M25 side); convergence exchange of round r (the first exchange x ≤ D_round after whose merges all live replicas are identical, judged by M25; CL-17 rule 8 as amended, DECISION_LOG 109); writer-connected (delivery-graph condition of the same amendment, §E); flagged round (a round with a failure, a "failed" or "recovered" DECIDE, or a filter-lifting heartbeat, §E) |
| ADAPTIVE_KNOWLEDGE_SHARING | κ_max (upper clip of κ_type); 𝒳_{i,t} (candidate items); Δ_j(x) (information proxy); rel_j(x) (relevance); κ_type (VoI scale per item type); α_κ (its learning rate); y_obs, y_max (reported gain, bound); S_i (selected send set); U_i^unc(q) (own uncertainty); κ_query^{type} (query value scale per topic type); θ_query (query threshold per z^info); Δ_j^KL(e) (KL belief-shift value, KS-5); λ̂_{j,g} (sender's estimate of j's log-odds from j's digest); KL(·‖·); Bern(p); ΔR_j^obs (receiver-reported reward change), W_KS (its window); r̄_j^pre, r̄_j^post (j's reward rate before and after using x) |
| NEGOTIATION_AND_CONSENSUS | ε_neg (indifference margin); π_0 (status-quo decision); π′_j (counter-proposal); π* (final candidate); L_b (CBBA bundle length); E_π (evidence attached to proposal π); E_obj (evidence attached to an objection); key(π) (decision key); b_π = (n_π, id_proposer) (ballot, lexicographic order); lock_j(k) (vote lock per key); T_lock (lock timeout); δ_clk (clock-offset bound) |
| ADAPTIVE_MEETING_PROTOCOL | F1–F5 (fixed triggers); P_fail; reserve_crit; T_sep; f_{i,t} ∈ [0,1]^{d_m} (meeting features); ω_m (logistic weights); p_i^meet; V̄_change; N_reach; T̂_meet; r̄_R; byteŝ_meet; T_cool; t_last_meet (time of i's last meeting); α_m; ε_m; W_pre, W_post; T_per; V̄_change is per robot per primitive step; r̄_R is the per-robot reward rate per step; r̄_R^pause (per-robot reward rate while holding) |
| MEMORY_MODEL | ν ∈ simplex (priority mixture); rk_δ, rk_rec, rk_use, rk_rare (normalised ranks); a_p (replay exponent); r_c, s_c (region-class Beta counts); n_rel, q_low (relation-extraction thresholds); n_rank |
| PRIVATE_SHARED_KNOWLEDGE | K_out (offline outbox capacity); vc_i[j] = highest *contiguous* seq from j integrated; gap buffer (received seqs above vc_i[j]+1) |
| KNOWLEDGE_RECONCILIATION | a_s (spatial gate level); χ²_{2,1−a_s}; τ_temp^prop (temporal decay per property); θ_esc, θ_conf (escalation thresholds); impact(·); r_j^own, s_j^own (own-origin Beta counts, single-writer per origin); r_i^pool, s_i^pool (private pooled counts) |
| EMERGENT_COMMUNICATION | f_i(z) (meaning frequency); W_f; L(z) (verbose length, bytes); L_w (symbol length); θ_inv (invention threshold); θ_use (use threshold); ς_0 (initial score); ẑ_j (decoded meaning); P_j(z \| ctx) (contextual prior); δ_+^eff; L_ref; Z_j(w) (EC-2 normaliser); ẑ_j = ∅ (decode failure) |
| LANGUAGE_EVOLUTION | 𝒱^core_safe (frozen safety subset); 𝒱_i^foreign (learned peer words) |
| VOCABULARY_MANAGEMENT | n_use, n_succ, users(w); n_min; θ_prom; q (Beta-quantile level); LB(w); θ_ret; W_ret |
| SEMANTIC_CONSISTENCY | 𝒲^sh (words known to ≥2 robots); Δ̂^sem_{i,t}; ê^dec_{i,t}; p^sync, p_min^sync, κ_s |
| COMMUNICATION_RELIABILITY | n_retx, T_ack (retransmission); β_q (link-quality EWMA rate); c^int (interpretation confidence); plaus_j (plausibility); κ_v; q_min |
| MULTI_OBJECTIVE_COMMUNICATION | f = (f_eff, f_acc, f_coop, f_cost, f_dec); W_c; B_ref; h = (λ_c, B, κ_v, θ_use) (profile); ℋ (profile set); M_h; f̄_{i,h}(ctx); η_c; n_c (number of communication windows so far), n_{i,h} (windows in which profile h was used); P^team (team protocol); h_0 (team default profile); λ_r^ROC (ROC weight of rank r, as in RW-6); n_c(ctx) = Σ_h n_{i,h}(ctx) |
| STRATEGY_EVOLUTION | ℓ (library entry); φ̄_ℓ (context signature); perf_ℓ(c); c (context cluster); λ_sw, n_sw (switching margin, minimum count); g_k, δ_PH, λ_PH (Page–Hinkley); Ḡ_{k′} (running mean of G_{i,·} up to macro-step k′); λ_ewc, F, w* (EWC-style extension); T_prob, a_prob (probation) |
| KNOWLEDGE_TRANSFER | g1–g4 (granularity levels; g* the chosen level, x_g item x at level g); Û_j(x_g); app_j; Ĝ_j; κ_exp, κ_sem; φ̄_x (mean context of the experiences behind x); φ̄_j (j's recent mean context, from its digest); H_use (expected-use horizon in primitive steps) |
| ADAPTIVE_STRATEGY_INTEGRATION | H1–H6 (gates); θ_ctx; reserve_min; 𝓡 (own replay set); err(·); G_ε^target (realised semi-MDP return of record ε); ψ_ε (RL features stored in ε); c_se; Ĝ_gain^off (offline estimate of Ĝ_gain, SI-1); Ḡ_trial, Ḡ_own (mean reward rates under the candidate and own learner during the trial); T_trial, p_trial, a_trial; Δ̂; ρ_b, Δ_ref (blend); θ_nov (novelty threshold); B_blk (trial block length, macro-steps) |
| MULTI_AGENT_VERIFICATION | λ_0(g) (prior log-odds); E_g (evidence set); s_det, s_plate, s_app, s_trk (stage scores); p_stage; c_LLR (calibration factor); ρ_c (discount for correlated evidence); λ_det; K_ver, T_ver (budget); H_b (binary entropy); P_D,j, P_FA,j (sensor model); p_pos, p_neg; V_j(g) (verifier value); κ_EIG; d_j(g), risk_j(g), access_j(g); o_e (perception observation record behind evidence e, M01 output); Λ_{i,g} (evidence log-likelihood ratio, the SPRT statistic, MAV-7); α^rob = α_err/N, β^rob = β_err/N (per-robot Bonferroni shares, MAV-3); α_W = α_err/(1−β_err/N), β_W = β_err/(1−α_err/N) (team-level Wald–Ville bounds); 𝒟^dec (placed decoy objects), n_dec = \|𝒟^dec\|, FP_g, X (MAV-8); a (test level); U_CP (one-sided Clopper–Pearson upper bound); D_eff, ICC, m̄ (design effect, intra-episode correlation, decoys per episode); U_boot (cluster-bootstrap upper bound); π_0, π_1, C_FP, C_FN, c_obs, Z, E_0[N], E_1[N] (MAV-9) |
| FAILURE_RECOVERY | μ_h, σ_h (heartbeat statistics); t_{ij}^last; H_comm, H_fail; ev_1–ev_5; T_hold; U_assist, P_rec, V_rec; σ_min (floor on σ_h), σ̃_h = max(σ_h, σ_min); SF (survival function); u (standardised erfc argument); P̂(fail \| suspected), n_fail^susp, n^susp (empirical prior); n_{m,b,H}, n_H, B_m (Laplace-smoothing counts); n̂_type^miss, rel̄_type, Δ̄_type (mean KS-1 proxy per item) (FR-4) |
| COLLABORATIVE_SLAM | Σ_{Wi}^0 (initial transform covariance); r_odom, r_LC, r_ILC (residuals); ϱ (robust kernel); L_i^{sub}, L_W, L_0 (log-odds submap, fused, prior); p_W(e), o_rel(e) (derived position, relative observation; e an evidence record); T^{Wi} (transform from robot i's frame to the world frame F_W), T^{iW} = (T^{Wi})^{−1}; x_node (pose-graph node to which evidence is anchored); c in CS-2 (a map cell); f (fusing robot); ω_{fi}^{map}(c) (map-context weight of i's submap at cell c); L_min, L_max (occupancy clamp) |
| IMapProvider 1.0 and the M02 emulator ([SOFTWARE_INTERFACES](../implementation/SOFTWARE_INTERFACES.md) §1, §9) | v (map version, a count; distinct from v_max and v^view); Σ_pp, Σ_pθ, Σ_θθ (the three unit-tagged blocks of a covariance over (x, y, θ)); o_k = (Δx, Δy, Δθ) (odometry increment from step k − 1 to k in the robot frame at k − 1) and Σ_o,k (its covariance); s_kf (keyframe spacing, steps); n = s_kf·⌊k/s_kf⌋ (newest own keyframe node at step k; node ids are step indices); δ_k, Σ_δ,k (offset from node n to the pose at k, in node n's frame, and its covariance); J_1, J_2 (Jacobians of a ⊕ b with respect to a and b); y(j, k) = T^{Wj} ⊕ x_node(j, k) (world pose of node (j, k), the variable of the M02 CS-1 solve, so T^{Wj} = y(j, 0)); c_ϱ (threshold of the truncated-quadratic kernel ϱ on the normalised inter-robot closure residual); H_v (change-history depth of `graph_updates`); L_free, L_occ (cell-class thresholds, nats); ε_free, ε_occ (false-free and false-occupied error bounds); n_j(c′), n_W(c) (observation count of submap j, fused count); ΔL_hit, ΔL_miss (inverse-sensor increments of the own submap; distinct from B1's l_hit, l_miss); u(c), r(c), l(c) (unknown-space, narrow-passage and low-communication indicators of the risk layer; here u is not an RL goal and r is not a residual); ρ(c) = u(c) + r(c) + l(c) (per-cell risk cost; distinct from ρ_c and ρ̂^red); d_nar (narrow-passage clearance); r_fp (footprint radius of the target platform, metres, read from its configuration; used only in the CL-18 P11 rule for d_nar); d_clr (clearance margin of the CL-18 P11 rule, metres, d_clr ≥ 0, an upper quantile of the pose error perpendicular to the nearest obstacle on P11 pilot runs; distinct from the meeting-feature dimension d_m); q_comm (delivery fraction), s_i(c) (steps robot i spent in cell c); ℓ_m (length of path move m; the cell size in a 4-connected move); λ_path = λ_r/λ_d (planner risk weight); d(P), N(P), R(P) (path length, number of moves, integer sum of ρ along path P); risk(P) = Σ_m ℓ_m ρ(c_m) (path risk in metres; risk_i(u) and risk_max carry metres too); q_xy, q_θ (odometry drift variance per metre travelled and per radian turned, R5-38 option (b)) |
| EXPERIMENTAL_DESIGN | E_train, E_test (numbers of training and evaluation episodes); p_loss (message-loss probability in the lossy channel condition); p_fault (rate of corrupted evidence from a faulty peer, also in ADAPTIVE_TRUST §8); L_drop (duration of a scheduled communication dropout) |
| EVALUATION_METRICS | T_end (mission horizon, the last step of an episode) |
| SIMULATOR (Phase 1 code, [P1_ENGINEERING_DECISIONS](../implementation/P1_ENGINEERING_DECISIONS.md)) | Environment and baseline parameters, not model symbols; configuration keys in parentheses. v_max, ω_max (motion limits); E^cap (battery capacity); e_mv, e_turn, e_idle (energy coefficients of ΔE^sim = e_mv·Δs + e_turn·∫|ω|dt + e_idle·dt); σ_xy^M04, σ_θ^M04 (M04 pose-estimate noise); r_max^rng, σ_r (range sensor); r^cam, φ^cam (camera range and field of view); p_det (detection probability); σ_pos, σ_brg (relative-position noise of a detection); v^view(r, b) ∈ [0,1] (view quality) and β_off (its off-axis degradation); s̄_k^real, s̄_k^decoy, σ_k (stage-score means and standard deviation, keys mu_real_k, mu_decoy_k, sigma_k; s̄ is used because μ denotes messages); R_comm (communication range), b_d (distance exponent of q_ji), a_occ (attenuation per occluding cell), n_occ (occluding cells on the segment), p_extra (loss added by a fault); d_min, d̄ (channel delay in seconds; a message is delivered at the first step not earlier than its arrival, so d_ji ≥ 1 step holds); l_hit, l_miss, l_clamp (log-odds of B1's map adapter, distinct from the CS-2 values L_0, L_min, L_max) |
| TESTING_STRATEGY (local to the range-noise test, §5.2) | Local test symbols, not model symbols; added for QA finding F-1 (DECISION_LOG 39). e_i = m_i − r_i (range residual of hit beam i: unclamped measurement minus true range; distinct from the episode and evidence index e of §15); u_i (value of beam i after its own truncated-normal distribution function, uniform on (0, 1) under the null; distinct from the unit roundoff u of TESTING_STRATEGY §5.1 and from u in FAILURE_RECOVERY); p_low,i = Φ(−r_i/σ_r) and p_high,i = 1 − Φ((r_max^rng − r_i)/σ_r) (null probabilities that beam i is clamped to 0 or to r_max^rng) |
| PILOT_PROTOCOLS (experiments) | σ_ΔD (noise of the D̂ difference); b̂ (estimated slope ∂D̂/∂η); G_η (fixed-η sweep grid); σ_δ (TD-noise level); n_pilot (minimum pilot decoys); R_pow, R_MC (simulation replications); K_max; r* (root of E_0[e^{rW}] = 1, giving the bound e^{−r*A}); c_mis (miscalibration factor); k_dup (duplication count); a_AR (AR(1) coefficient); ω_low; n_budget, E_budget (decoy and episode budgets); v_sim (simulator speed); C_pilot (compute estimate); p̂_0 (pilot FPR estimate) |

## 15. Reserved Letters (to avoid clashes)

- `α_i` = reward weight; `α_q` = RL step size; `α_err` = SPRT error rate. These three are always subscripted to avoid ambiguity.
- `λ_{i,g}` = target log-odds; `λ_T`, `λ_c`, `λ_d`, `λ_r` = forgetting factor / prices; `𝛌^MO` (bold) = weight vector.
- `m` = map; messages use `μ`; communication actions use `c`.
- `κ` (context class) vs. `κ_D` (gain) vs. `κ_k` (knowledge item) — always subscripted / typed distinctly.
- `z` = strategy (§5). In EMERGENT_COMMUNICATION, VOCABULARY_MANAGEMENT and SEMANTIC_CONSISTENCY, the argument z of ς_i(w, z), f_i(z), L(z), ẑ_j and P_j(z \| ctx) is a *meaning* from the meaning catalogue, never a strategy.
- `g` = target hypothesis. In KNOWLEDGE_TRANSFER only, g1–g4, g* and x_g denote transfer granularity levels.
- `e` = episode index (§1). As the index of E_g, LLR_e, ρ_e^ind, ω_{i,e} and p_W(e) it is an evidence record (§12).
- `c` = communication action (§3). It also denotes a context cluster (STRATEGY_EVOLUTION, KNOWLEDGE_TRANSFER) and a map cell (CS-2 only).
- `q_{ij,t}` = link quality. In VOCABULARY_MANAGEMENT, q is a Beta-quantile level; in U_i^unc(q), q is a query topic.
- `φ_{i,k}` = bandit context (one robot index) vs. `φ_{ij}(t)` = φ-accrual suspicion (two robot indices).
- `ε` with a subscript (ε_min, ε_m, ε_L, ε_neg, ε_b) is a probability or margin; unsubscripted `ε` is an episodic record.
- `ℓ_{ij}` = link availability; `ℓ` as the argument of n_{i,k}^d(ℓ) = strategy level; `ℓ` alone in STRATEGY_EVOLUTION = library entry.
- `T_{ij}^κ` (subscripted) = trust; `T^{ij}`, `T^{Wi}` (superscripted) = coordinate transforms; `T_hb`, `T_cool`, … = durations.
- `H1`–`H7` = experimental hypotheses (EXPERIMENTAL_DESIGN); `H1`–`H6` in ADAPTIVE_STRATEGY_INTEGRATION and ROBOT_INTERACTION = HAE adoption gates. Outside those two files, the gates are always written "HAE gates H1–H6". `H_fail`, `H_comm` (FR-2) are failure hypotheses.
- `L1`–`L6` = feedback loops (INTEGRATED_MODEL); `(L1)`–`(L4)` in LANGUAGE_EVOLUTION (cited in VOCABULARY_MANAGEMENT) are language invariants (LANGUAGE_EVOLUTION §4), always written in parentheses like the independence invariants (I1)–(I3). `L_d`, `L(z)`, `L_w`, `L_b`, `L_drop` are counts or lengths.
- Threshold comparisons against A^SPRT, B^SPRT use the evidence statistic Λ_{i,g} (MAV-7), never the posterior λ_{i,g}. `Λ_i` (one index) is robot i's lexicon; `Λ_{i,g}` (two indices) and unindexed `Λ` in MAV §5, KR, TR-7 and ROBOT_INTERACTION are the SPRT statistic. `D_eff` (design effect) is distinct from diversity D. `σ_ctx^κ` is the TR-4 scale per trust class (KT-1 uses the strategy class).
- `A^SPRT`, `B^SPRT` always carry the superscript, to distinguish them from A_{i,z} (bandit matrix) and B (communication budget).
- These overloads are kept for continuity with the approved files. A full renaming is deferred to the notation freeze (Q-N1).
