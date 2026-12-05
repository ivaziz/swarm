# Adaptive Hierarchical Memory (AHM)

**Decision:** D11 · **Status:** [PROPOSED] engineering abstraction. TD-error prioritisation is [ESTABLISHED] [Schaul2016]. The three-level split is cognitively inspired, and biological fidelity is not claimed.

## 1. Purpose

Give each robot bounded memory that decides adaptively what to **retain, update, retrieve, share and compress** across three levels.

## 2. Levels

| Level | Content | Structure | Capacity |
|---|---|---|---|
| Episodic 𝓗^E | Experiences: ε = (t, φ, z, u, ψ(u;z), R-summary, outcome, δ, origin ∈ {own, peer j}) | Ring buffer with priority eviction | K_E records |
| Semantic 𝓗^S | Extracted knowledge: (S1) region-class target priors as Beta counts; (S2) strategy–context performance table (mean, variance, count per z^d level and context cluster); (S3) relation triples (entity, relation, entity, confidence), e.g., "region r — hazardous"; (S4) peer competence summaries | Count tables + small graph | K_S entries |
| Procedural 𝓗^P | Strategy library: entries ℓ = (id, Θ-snapshot, context signature φ̄_ℓ, performance stats, origin, parent, status) | Indexed set | K_P entries |

## 3. Formulation

### 3.1 Retention priority (episodic)

prio(ε) = ν_1 · rk_δ(ε) + ν_2 · rk_rec(ε) + ν_3 · rk_use(ε) + ν_4 · rk_rare(ε),  ν ∈ simplex      (MM-1)

- rk_x(ε) ∈ [0,1] is the normalised rank of ε in the buffer by: TD-error magnitude |δ| (surprise), recency, retrieval count, and context rarity (inverse k-NN density of φ_ε within the buffer).
- Ranks instead of raw values make MM-1 dimensionless and scale-free. This avoids invented scale constants.
- **Rarity protects against forgetting:** experiences from rarely seen contexts are kept even when they are old.

**Eviction:** when |𝓗^E| = K_E, remove argmin prio. The record is first *compressed* into semantic memory (§3.3).

### 3.2 Retrieval

- *Replay sampling* for RL: P(ε) ∝ prio(ε)^{a_p}, with a_p ≥ 0 (a_p = 0 is uniform), in the spirit of [Schaul2016]. Importance correction is omitted for the linear learner; this is a stated approximation.
- *Context retrieval:* the k nearest records to the current φ, used for strategy evaluation and for answering peer QUERYs.

### 3.3 Consolidation and compression (episodic → semantic)

At each macro-step end, and on eviction:
- S1: for the region class c of the observed area, r_c += 𝟙[target found], s_c += 𝟙[searched, none found]. Prior P(target | c) = (r_c+1)/(r_c+s_c+2).
- S2: running mean/variance (Welford update) of G_{i,k} for (z^d level, context cluster). Context clusters come from a fixed quantisation of φ, so the table is interpretable.
- S3: relation triples are created when evidence repeatedly supports a relation. For example, link quality < q_low observed n_rel times in region r creates the triple "region r — poor comms".

Compression is lossy but preserves aggregate statistics. No knowledge is fully erased.

### 3.4 Procedural memory

Defined in [STRATEGY_EVOLUTION](STRATEGY_EVOLUTION.md). AHM provides storage and capacity management: an entry with lowest (performance-recency) score is archived to semantic summary S2 when K_P is exceeded, except protected entries (the initial policy and the current best per context cluster).

### 3.5 Sharing interface

AKS reads prio(ε) and 𝓗^S summaries as candidate items. Received experiences enter 𝓗^E with origin = peer j and weight ω (they are replayed with step size scaled by ω).

## 4. Relationship to Other Equations

TD-errors from RL-2. G from CB-3. Feeds RL replay, bandit warm-start (S2), RL features (target prior from S1), HAMP (memory of meetings), and AKS/AKT (shareable items).

## 5. Computational Cost

Eviction: O(K_E log K_E) re-ranking, or amortised through periodic re-ranking. Rarity: k-NN in d_b dimensions, O(K_E · d_b) per insertion, bounded by K_E. Semantic updates: O(1).

## 6. Limitations

- Rank-based priority needs re-ranking. It is amortised by updating every n_rank insertions.
- The relation-extraction thresholds (n_rel, q_low) are heuristic and are reported with sensitivity analysis.

## 7. Parameters and Calibration

K_E, K_S, K_P: set from platform memory budgets in Phase 1, then swept (×½, ×2) for sensitivity. ν: start uniform (¼ each), compared against TD-only (ν_1 = 1). a_p ∈ {0, 0.5, 1}.

## 8. Validation

AB7-a: FIFO buffer without semantic/procedural levels vs. full AHM. Metrics: learning speed (episodes to reach a fixed M-COLL level), recovery after a scripted context switch (forgetting test), M-KTE.
