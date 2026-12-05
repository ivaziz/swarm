# Independent Intelligence

**Decision:** D1 · **Status:** [APPROVED] requirement, [PROPOSED] formalisation.

## 1. Purpose

Formalise "identical architecture + independent learning" so that it can be checked: identical *initial* conditions, independent *evolution*, and no hidden role assignment.

## 2. Formulation

### 2.1 Identical initialisation

ξ_{i,0} = ξ_0 for all i ∈ 𝒩, except for the identity label i, the start pose x_{i,0}, and the random seed ζ_i.  (II-1)

Concretely: identical bandit priors (A_{i,z} = λ_A I, b_{i,z} = 0), identical RL weights w_i = w_0, empty memories, identical trust priors (r = s = 0 ⇒ T = 0.5), identical core lexicon 𝒱^core, empty private vocabularies.

### 2.2 Independence invariants

For i ≠ j:

(I1) Θ_i is written only by 𝕌_i. A peer can affect Θ_i only through messages that pass robot i's own evaluation ([ADAPTIVE_STRATEGY_INTEGRATION](ADAPTIVE_STRATEGY_INTEGRATION.md)).
(I2) 𝓗_i (private memory) is never written by j.
(I3) 𝓚_i (shared-repository replica) is written by i's merge operator only. Merges of j's updates are *proposals* that i reconciles.
(I4) There is no fixed mapping from i to strategies or roles. Any asymmetry in z_{i,k} must be traceable to differences in (o_{i,0:t}, ζ_i, x_{i,0}).

### 2.3 Symmetry breaking (clarification CL-8)

If all robots had identical observations and seeds, they would have identical ξ forever and diversity could not emerge. Divergence comes from:
1. different start poses ⇒ different observations;
2. independent seeds ζ_i ⇒ different exploratory choices;
3. asynchronous message delivery ⇒ different received information.

This is legitimate emergence: the mechanism that generates differences is identical across robots, and only the experience differs.

## 3. Relationship to Other Equations

- Defines the initial condition of SF-1 ([SYSTEM_FORMALIZATION](SYSTEM_FORMALIZATION.md)).
- Invariants (I1)–(I3) constrain [KNOWLEDGE_TRANSFER](KNOWLEDGE_TRANSFER.md), [PRIVATE_SHARED_KNOWLEDGE](PRIVATE_SHARED_KNOWLEDGE.md) and [KNOWLEDGE_RECONCILIATION](KNOWLEDGE_RECONCILIATION.md).
- Diversity measured in [BEHAVIORAL_DIVERSITY](BEHAVIORAL_DIVERSITY.md) is the observable consequence.

## 4. Computational Cost

Memory per robot is replicated N times. That is negligible for N = 3 with linear learners.

## 5. Limitations

Independence means duplicated learning effort. Sharing (D2, D8) exists to reduce that duplication. The balance between the two is the subject of RQ3.

## 6. Validation

- **Static check (Phase 2):** hash ξ_{i,0} across robots, excluding the label, pose and seed. The hashes must match.
- **Dynamic check:** code-level write-access audit and runtime assertions for (I1)–(I3).
- **Experiment:** "identical seeds and identical start poses" control condition. Diversity should be ≈ 0 when communication is disabled. This confirms that diversity is experience-driven ([EXPERIMENTAL_DESIGN](../experiments/EXPERIMENTAL_DESIGN.md), control C0).
