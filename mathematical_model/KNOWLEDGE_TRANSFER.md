# Adaptive Experience + Policy Sharing (AEPS) and Adaptive Knowledge Transfer (AKT)

**Decisions:** D8, D28 · **Status:** [PROPOSED]; forms of sharing follow [Tan1993]; advising-timing insight [Torrey2013; DaSilva2017].

## 1. Purpose

Define *what kinds* of learned content can be transferred (AEPS), and how the sender chooses the granularity that is most useful to a particular receiver (AKT).

## 2. Transferable Item Types (granularity levels)

| Level g | Item | Size (relative) | Receiver integration path |
|---|---|---|---|
| g1 Raw experience | Episodic records ε | Large | Into 𝓗^E with origin = j, replayed with step size α_q·ω |
| g2 Extracted knowledge | Semantic summaries: S1 priors, S2 performance table, S3 relations | Small | Trust-weighted count pooling (KNOWLEDGE_RECONCILIATION, Knowledge class) |
| g3 Learned strategy | Library entry ℓ (bandit stats + w + signature + perf) | Medium | HAE/ASI gated evaluation |
| g4 Policy component | One sub-bandit's stats, or one feature-group block of w | Small | HAE/ASI gated evaluation, then partial Modify |

These correspond to [Tan1993]'s sharing of episodes (g1) and learned policies (g3/g4), extended with extracted knowledge (g2) and partial components (g4).

## 3. Receiver Usefulness Estimate (sender side)

For a candidate x at granularity g for receiver j:

Û_j(x_g) = Ĝ_j(x_g) · app_j(x_g)                                         (KT-1)

- **Applicability** app_j ∈ [0,1]: app_j = exp(−‖φ̄_x − φ̄_j‖² / (2(σ_ctx^{strategy})²)) (strategy-class scale of TR-4, in context-feature units). φ̄_x is the mean context of the experiences behind x, and φ̄_j is j's recent mean context, from j's digest. This is the sender-side analogue of C^ctx (TR-4).
- **Expected gain** Ĝ_j:
  - g3/g4: Ĝ_j = H_use · max(0, perf_x(c_j).mean − perf_j(c_j).mean), using j's shared S2 performance table for cluster c_j. Pessimistic adjustment: subtract one standard error of each mean. The perf means are reward rates per primitive step (CB-3), so the expected-use horizon H_use (in primitive steps) converts the rate difference into a total amount of reward, comparable with λ_c · cost in KT-2 [PROPOSED]. H_use is calibrated from pilots as the median number of macro-steps for which an adopted strategy or component stays active, times the mean macro-step length, capped at the remaining mission time.
  - g1: Ĝ_j = κ_exp · Σ_{ε∈x} prio(ε) · 𝟙[c_ε is under-represented in j's digest].
  - g2: Ĝ_j = κ_sem · (count mass in x for clusters where j has few counts).

κ_exp and κ_sem are learned like κ_type (KS-2), so the g1 and g2 gains are already in reward units and need no horizon factor.

## 4. Granularity Choice (AKT)

g* = argmax_g [ Û_j(x_g) − λ_c · cost(x_g) ]                                   (KT-2)

The chosen (x_{g*}, j) enters the AKS knapsack (KS-3) as one candidate. Raw experiences are chosen only when the receiver lacks experience in that context *and* bandwidth is cheap. Extracted knowledge or components are preferred otherwise.

## 5. Receiving Side

Every received item passes through trust (TR-5). g1/g2 are integrated with weight ω. g3/g4 go to the gated evaluation in [ADAPTIVE_STRATEGY_INTEGRATION](ADAPTIVE_STRATEGY_INTEGRATION.md), where the receiver independently adopts, integrates, modifies or rejects.

## 6. Timing ("when to learn from others")

From the receiver's side, KS-4 (QUERY rule). From the sender's side, transfers are most valuable early in a receiver's learning in a context cluster, where perf_j(c).n is small. This is reflected in the pessimistic Ĝ (large standard error means low gain) and in the under-representation term for g1. The observation that advice timing matters comes from [Torrey2013]. Our specific formula is [PROPOSED].

## 7. Relationship to Other Equations

KS-1/KS-3 (budget), TR-4/TR-5 (trust), MM-1 (priorities), ASI (evaluation), SE (library).

## 8. Computational Cost

O(|candidates| × |granularities|) per window.

## 9. Limitations

Receivers' digests can be stale. Linear policies from different robots may use features with different scaling if feature normalisation drifts, so normalisation constants are versioned and fixed per experiment.

## 10. Validation

AB2: no transfer / experience-only / strategy-only / full AKT. Metric M-KTE: receiver performance gain after adoption vs. a matched non-adopting control (EVALUATION_METRICS).
