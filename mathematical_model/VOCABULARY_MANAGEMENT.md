# Hybrid Adaptive Vocabulary (HAV)

**Decision:** D22 · **Status:** [PROPOSED].

## 1. Purpose

Specify the lifecycle operations: promotion, modification, retirement, and semantic history.

## 2. Vocabulary Entry

entry = (w, z, scope ∈ {core, private_i}, version, status ∈ {active, candidate, retired}, valid_from, valid_to, stats = (n_use, n_succ, users ⊆ 𝒩))

## 3. Promotion (private → core)

**Candidate condition** (checked by the owner):

|users(w)| ≥ 2  and  n_use(w) ≥ n_min  and  n_succ(w)/n_use(w) ≥ θ_prom  and  scope(z) not safety-critical       (VM-1)

"users" are robots that have *spoken* w successfully, not merely decoded it.

**Promotion proposal:** the owner issues PROPOSE(PROMOTE w ↦ z, stats) through the collective protocol. Peers evaluate with their own stats for w:
- OBJECT if their local success rate for w is below θ_prom, or if w conflicts with an existing core word for z (duplicate meaning).
- ACCEPT otherwise.
DECIDE by quorum creates core entry w at v^core + 1.

**Uncertainty-aware threshold (proposed refinement).** With small n, the success rate is uncertain. Use the lower bound of the Beta posterior instead of the point estimate:

LB(w) = quantile_{q}( Beta(n_succ + 1, n_use − n_succ + 1) ) ≥ θ_prom           (VM-2)

This replaces the n_min heuristic with a principled confidence statement. The quantile level q is a parameter.

## 4. Modification

Triggered when the grounding of z changes:
- a place reference whose polygon changes after map fusion/loop closure;
- an attribute bundle refined by verification.

Modification creates a new version (w, z′, version+1). The old version is closed with valid_to. Core-word modifications require a quorum DECIDE. Private-word modifications are made by the owner and announced with a verbose re-introduction.

## 5. Retirement

Private: owner retires w if it is unused for W_ret, or if LB-success falls below θ_ret.
Core: collective decision. Never for 𝒱^core_safe (L1).
Retired words stay **decodable** for messages whose version header predates retirement.

## 6. Semantic History

The repository G-Set of promotion, modification and retirement records is the semantic history. The meaning of w at version v is a deterministic fold over the records. This supports decoding of old messages, audit, and analysis of language evolution.

## 7. Computational Cost

O(1) bookkeeping per use. Promotions are rare collective decisions.

## 8. Parameters

n_min, θ_prom, q, θ_ret, W_ret: calibrated so that the false-promotion rate (promoted words later retired for low success) stays below a stated target in pilots.

## 9. Validation

Counts of promotions, modifications and retirements. False-promotion rate. M-SEM after promotions.
