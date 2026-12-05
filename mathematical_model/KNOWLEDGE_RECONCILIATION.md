# Adaptive Distributed Knowledge Reconciliation (ADKR) and HSCV

**Decisions:** D13, D10 · **Status:** [PROPOSED]; builds on CRDT convergence [Shapiro2011] and Bayesian evidence fusion.

## 1. Purpose

CRDTs guarantee that replicas hold the same *data*. They do not decide what is *true* when evidence disagrees. ADKR detects, classifies and resolves **semantic** conflicts, keeps their history, and never applies a universal "latest update wins" rule.

## 2. Conflict Detection

After each merge (incremental or anti-entropy), robot i examines the keys touched by new records. A conflict exists for a key when the derived content from different origins is incompatible according to a class-specific test (§3). The tests are deterministic, so all robots that see the same merged data detect the same conflicts.

## 3. Conflict Classes, Tests and Resolvers

| Class | Detection test | Resolver |
|---|---|---|
| **Spatial** | Two records of the same entity (data-association gate) have positions p_a, p_b with Mahalanobis distance d² = (p_a − p_b)^⊤(Σ_a + Σ_b)^{−1}(p_a − p_b) > χ²_{2, 1−a_s} | (i) If the inter-frame transform uncertainty dominates Σ, defer to C-SLAM refinement and re-test later. (ii) Otherwise split into two entities (association rejected). (iii) If within the gate, fuse by information-weighted mean with trust weights ω. |
| **Semantic** | Same entity, incompatible categorical attributes (plate string, colour, type), or a symbol interpreted differently | Attributes: categorical posterior with trust-weighted counts, n(v) = Σ_e ω_e 𝟙[attr_e = v], P(v) ∝ n(v) + 1. Symbol meanings go to [SEMANTIC_CONSISTENCY](SEMANTIC_CONSISTENCY.md). |
| **Temporal** | Contradicting observations whose time windows do not overlap, about a property that may change (vehicle presence, path blocked) | Time-decayed evidence weighting: each evidence weight is multiplied by exp(−(t_now − t_e)/τ_temp^prop). Newer evidence dominates by evidence weight, not by timestamp alone, and old evidence is kept in history. This factor is the **only** time decay applied in belief recomputation, to own and peer evidence alike, because Q^ev is frozen at reception (ADAPTIVE_TRUST §3.3) [PROPOSED]. Properties that cannot change (a static, confirmed vehicle within one episode) use τ_temp^prop = ∞, so their beliefs do not drift back to λ_0. |
| **Evidence** | Contradicting evidence about the same proposition in overlapping time windows (A saw a vehicle, B saw an empty spot) | Bayesian fusion of LLRs with trust and independence discounts (TR-6, MAV-2a/b). If the fused evidence statistic satisfies B^SPRT < Λ < A^SPRT (MAV-7, thresholds of MAV-3, as in MAV §5), trigger verification ([MULTI_AGENT_VERIFICATION](MULTI_AGENT_VERIFICATION.md)) instead of forcing a decision. |
| **Knowledge** | Conflicting extracted facts shared from semantic memory (e.g., region-class priors, relation triples) | Trust-weighted pooling of **own-origin** Beta counts [PROPOSED]: each robot j publishes only the counts (r_j^own, s_j^own) from its own observations, as a single-writer per-origin register in 𝓚 (PRIVATE_SHARED_KNOWLEDGE §3). Robot i pools privately, r_i^pool = r_i^own + Σ_{j≠i} ω_ij r_j^own and s_i^pool = s_i^own + Σ_{j≠i} ω_ij s_j^own, and never re-shares r_i^pool or s_i^pool. Pooled counts therefore cannot be re-pooled, which prevents rumour amplification (§6.4). Relation triples are kept with combined confidence. |
| **Policy** | Different strategies or claims about the best strategy | **No merge.** Policies stay individual (D27: no forced convergence). The conflict is recorded and may inform transfer evaluation. |

**Classification** is a deterministic decision table over (item type, test that fired). Determinism makes it interpretable and identical across robots.

## 4. Adaptive Resolution

The approved *adaptive* element: the resolver escalates according to the stakes:

impact(κ_k) = VoI of the conflicting item for current decisions (KS-1 evaluated for self)
if impact > θ_esc  and  resolved confidence < θ_conf  ⇒  escalate: collective verification (AMAV) or a collective decision (protocol)      (KR-1)

Otherwise the local resolver's output is used. θ_esc and θ_conf can be tuned per class from pilots. Learning them online is an extension.

## 5. History Preservation

- Evidence is never deleted (G-Set). Compaction keeps sufficient statistics (PRIVATE_SHARED_KNOWLEDGE §6).
- Each resolution creates a **resolution record** = (conflict id, class, evidence ids considered, resolver, parameters, version, outcome), replicated in 𝓚. Resolutions are auditable and reversible: if new evidence arrives, the resolver is re-run over the full evidence set.

## 6. Hybrid Self-Correction + Collective Verification (HSCV, D10)

### 6.1 Error detection (self)
- Map: scan-to-map residual tests. Repeated large residuals reduce self-trust T_ii^{map}.
- Target evidence: one's own later observations contradict one's earlier evidence, which triggers TR-2 on self-trust.
- Learning: Page–Hinkley drift on one's own reward ([STRATEGY_EVOLUTION](STRATEGY_EVOLUTION.md)).

### 6.2 Evidence validation and provenance
Every derived item lists its supporting evidence ids. The dependency graph is a DAG, because evidence is immutable and derivations reference existing ids only.

### 6.3 Confidence revision and retraction
When robot i detects that its evidence e was wrong, it publishes RETRACT(e, reason, new evidence). For target evidence, a RETRACT is allowed only for provenance or fault reasons (a failed sensor or calibration, a robot declared faulty), never because the item's value disagrees with other evidence. That case is handled by fusion, and value-based removal would break MAV §4 assumption (iv) [PROPOSED, A19 #3]. RETRACT is a record in a G-Set. Every robot recomputes beliefs over its evidence set excluding retracted ids, or down-weighting them by the reported reliability.

### 6.4 Error-propagation prevention
- **No double counting:** beliefs are recomputed from the set of *unique evidence ids*, not accumulated message by message. A rumour relayed A → B → C → A therefore cannot amplify itself, because the same evidence id counts once.
- **Independence discount** ρ^ind for evidence from the same origin and viewpoint (MAV-2b).
- **Dependency invalidation:** items derived from retracted evidence are marked stale and re-derived.

### 6.5 Collective verification
Escalation via KR-1 starts AMAV, which collects independent evidence by sending a different robot.

## 7. Relationship to Other Equations

Uses ω (TR-5), LLR fusion (TR-6, MAV-2a/b), verification (AMAV), the negotiation protocol, and SLAM transform uncertainty. Updates trust (TR-2) through resolution verdicts.

## 8. Computational Cost

Detection: O(touched keys × candidates within the association gate). Resolution: O(evidence per key). Bounded via compaction.

## 9. Limitations

- Data-association errors (merging two vehicles or splitting one) are the main failure mode. The gate a_s trades these errors against each other.
- Choosing τ_temp per property requires domain assumptions (how fast vehicles move or leave).

## 10. Parameters

a_s, τ_temp^prop, θ_esc, θ_conf: from pilot runs with injected conflicts of known ground truth. The error rate of the resolver is reported per class.

## 11. Validation

AB7-b: last-writer-wins on all keys vs. ADKR. Conflict-injection scenarios with ground truth. Metrics: resolution accuracy per class, M-FPR, M-MAPC, and propagation depth of injected false evidence.
