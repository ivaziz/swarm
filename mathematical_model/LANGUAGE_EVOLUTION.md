# Hybrid Language Evolution (HLE)

**Decision:** D20 (with CL-1) · **Status:** [PROPOSED].

## 1. Purpose

Describe the language as a whole: a **shared core** that evolves only collectively, plus **private extensions** that each robot develops independently and that others learn to interpret.

## 2. Language State

Robot i's language state is Λ_i = (𝒱^core[v^core], 𝒱_i^priv, 𝒱_i^foreign, ς_i, v_i):

| Component | Content | Who changes it |
|---|---|---|
| 𝒱^core[v] | Core vocabulary at version v. Includes the frozen safety subset 𝒱^core_safe. | Only collective DECIDE (quorum) |
| 𝒱_i^priv | Words invented by i | i |
| 𝒱_i^foreign | Peers' private words that i has learned to decode (with owner tag) | i, from interactions |
| ς_i | Association scores for all known words | i (EC-3) |
| v_i | Version counter of i's private lexicon | i |

## 3. Dynamics

```mermaid
stateDiagram-v2
  [*] --> Private: invention (EC-1) by owner
  Private --> Learned: peer decodes via introduction
  Learned --> Candidate: used successfully by ≥2 robots, rate ≥ θ_prom over ≥ n_min uses
  Candidate --> Core: PROMOTE accepted by quorum DECIDE
  Candidate --> Private: rejected / failed trial
  Core --> Modified: map revision or meaning refinement (new version)
  Modified --> Core
  Private --> Retired: unused for W_ret or success < θ_ret
  Core --> Retired: collective RETIRE decision (never for 𝒱^core_safe)
  Retired --> [*]: meaning preserved in history for decoding old messages
```

## 4. Invariants

- (L1) 𝒱^core_safe is never modified, retired or shadowed. No private word may map to a meaning of a safety-critical type.
- (L2) Every word has exactly one owner namespace (private) or is core, so there are no name collisions.
- (L3) Every message carries v^core and the sender's v_i, so receivers decode with the right version (history preservation, [SEMANTIC_CONSISTENCY](SEMANTIC_CONSISTENCY.md)).
- (L4) The core changes only through quorum decisions, so all robots that have integrated the same DECIDE records hold the same core (CRDT fold, [PRIVATE_SHARED_KNOWLEDGE](PRIVATE_SHARED_KNOWLEDGE.md)).

## 5. Language-Level Measures

| Measure | Definition | Use |
|---|---|---|
| Core size \|𝒱^core\| | count | growth over episodes |
| Private-share ratio | words used in messages that are private / total words used | evolution trace |
| Compression ratio | bytes(compressed) / bytes(verbose) for the same content | EC usefulness |
| Convention convergence | fraction of meanings for which all robots use the same word | emergence evidence |

## 6. Relationship to Other Equations

EC-1 to EC-3 drive the transitions. Promotion and retirement rules are in [VOCABULARY_MANAGEMENT](VOCABULARY_MANAGEMENT.md). Collective decisions go through [NEGOTIATION_AND_CONSENSUS](NEGOTIATION_AND_CONSENSUS.md).

## 7. Limitations

Language evolution is slow relative to a single mission, so the language state persists across episodes (like learning state).

## 8. Validation

Trace of §5 measures across episodes (descriptive). AB6 for the performance effect.
