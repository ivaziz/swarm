# Emergent Communication (EC)

**Decision:** D19 (with CL-1) · **Status:** [ESTABLISHED] naming-game dynamics [Steels1995; Steels2003]; [PROPOSED] grounding through a core-language fallback and usefulness-driven invention.

## 1. Purpose

Let robots progressively develop their own communication conventions (symbols, shortcuts, message patterns) through interaction, in a way that is interpretable, safe and useful. *Useful* here means fewer bytes for the same information, without loss of accuracy.

## 2. Why the Naming Game (and not Neural EC)

| Criterion | Naming game | Neural EC [Foerster2016] |
|---|---|---|
| Interpretability | Tabular word–meaning scores | Opaque vectors |
| Sample efficiency (3 robots, few interactions) | High | Low |
| Safety auditing | Possible | Hard |
| Decentralised online learning | Yes | DIAL needs centralised learning [Foerster2016] |
| Fits GC-6 | Yes | No |

## 3. Message Structure and Meaning Space

Every message has a **core header** (type, sender, version, confidence, provenance), which is always in the core language, and a **content** that is either *verbose* (a full core-language field encoding) or *compressed* (a sequence of symbols w ∈ 𝒲).

**Meaning space** 𝒵^sem: discrete, grounded meanings that recur in content:
- **place references:** regions of the shared map (polygon ids anchored in F_W). This is the classic spatial-vocabulary case [Steels1995].
- **situation codes:** recurring compound situations, e.g., "dead zone for comms here", "street blocked", "candidate vehicle partially occluded".
- **attribute bundles:** recurring target descriptions, e.g., "dark sedan, partial plate matches prefix".
- **message patterns:** frequently co-occurring field combinations, i.e., templates.

The meaning catalogue is generated from the core message schema, so every meaning has a verbose encoding L(z) bytes long. **Safety-critical message types (EMERGENCY, FAILURE, SAFETY_OBJECTION) are excluded from compression** (CL-1).

## 4. Invention (when a new symbol is created)

Robot i tracks the frequency f_i(z) with which it sends meaning z over window W_f. It invents a private symbol for z when the expected saving exceeds a threshold:

f_i(z) · (L(z) − L_w) ≥ θ_inv   and  no word w with ς_i(w, z) ≥ θ_use exists          (EC-1)

L_w is the symbol length in bytes. A new word w_new is drawn from an unused code space that is partitioned per robot (so names never collide across robots). It is added to 𝒱_i^priv with ς_i(w_new, z) = ς_0.

## 5. Use and Grounded Introduction

When speaker i wants to convey z to hearer j:
1. If i believes j knows w for z (j has used or acknowledged w before), send w only.
2. Otherwise send **w together with the verbose encoding** of z (an "introduction"). The verbose part grounds the new word unambiguously.

Grounding through the core-language fallback is a deliberate simplification of the classic naming game, where hearers must infer meaning from shared context. It makes learning fast and safe with only three robots.

## 6. Association Update (lateral-inhibition naming game)

Let ẑ_j be j's decoding of w:

ẑ_j = argmax_z P_j(z | w, ctx),  P_j(z | w, ctx) ∝ ς_j(w, z) · P_j(z | ctx)          (EC-2)

**Decode failure** [PROPOSED]. The normaliser of EC-2 is Z_j(w) = Σ_z ς_j(w, z) · P_j(z | ctx). If Z_j(w) = 0 (w unknown to j, or all its meanings have zero prior), the posterior is undefined (0/0). Decoding then fails: ẑ_j = ∅, c^int = 0 (CR-2), and the hearer requests a verbose resend of the content instead of acting on a guess (COMMUNICATION_RELIABILITY §5). Justification: an argmax over an all-zero vector would return an arbitrary meaning.

P_j(z | ctx) is a contextual prior (e.g., place references near j's position are more plausible). It feeds contextual interpretation ([COMMUNICATION_RELIABILITY](COMMUNICATION_RELIABILITY.md)).

Outcome s ∈ {success, failure} is determined by the verbose part, an echo verification, or later task feedback.

success:  ς(w, z) ← ς(w, z) + δ_+ (1 − ς(w, z)) for speaker and hearer;
          ς(w′, z) ← (1 − δ_−) ς(w′, z) for competing words w′ ≠ w (lateral inhibition)
failure:  speaker: ς(w, z) ← (1 − δ_−) ς(w, z);
          hearer: ς_j(w, z_true) ← max(ς_j(w, z_true), ς_0) if z_true is known from the verbose part      (EC-3)

With δ_+, δ_− ∈ (0,1), the scores stay in [0,1]. The max with ς_0 adds the association at ς_0 if it is new or weaker and never lowers an existing stronger score [PROPOSED]. This is the standard score-based naming-game update family [Steels1995]. The specific step sizes are calibration parameters.

**Usefulness coupling [PROPOSED].** δ_+ is scaled by the realised saving, δ_+^eff = δ_+ · max(0, min(1, (L(z) − L_w)/L_ref)), so conventions for long, frequent meanings are reinforced faster. The lower clip at 0 keeps δ_+^eff ∈ [0, δ_+] when a symbol is not shorter than the verbose encoding (L_w ≥ L(z)); a negative step would otherwise turn a success into a penalty [PROPOSED].

## 7. Relationship to Other Equations

- Vocabulary lifecycle: [VOCABULARY_MANAGEMENT](VOCABULARY_MANAGEMENT.md). Language-level dynamics: [LANGUAGE_EVOLUTION](LANGUAGE_EVOLUTION.md). Drift: [SEMANTIC_CONSISTENCY](SEMANTIC_CONSISTENCY.md).
- Byte savings enter MOAC efficiency and cost objectives ([MULTI_OBJECTIVE_COMMUNICATION](MULTI_OBJECTIVE_COMMUNICATION.md)).
- Place-reference meanings depend on the map. Map revisions trigger meaning *modification* (VOCABULARY_MANAGEMENT §4).

## 8. Computational Cost

Lexicon size |𝒲_i| × |𝒵^sem| sparse entries, with O(1) updates per message. Decoding is O(number of candidate meanings for w), which is small.

## 9. Limitations

- **What emerges is a compression code over a fixed meaning space**, not open-ended language. This is stated honestly in the supervisor report.
- The usefulness of EC depends on communication being a bottleneck. With abundant bandwidth, EC gives little benefit.

## 10. Parameters

θ_inv, θ_use, ς_0, δ_+, δ_−, L_ref, W_f: calibrated on pilots against M-COMM and M-SEM.

## 11. Validation

AB6: core language only (verbose) vs. full EC. H5: EC reduces bytes per delivered information unit with no significant increase in decode-error rate (non-inferiority on M-SEM / M-CREL).
