# Research Gap

## 1. Gap Statement [PROPOSED]

> Existing work provides mature, separate solutions for decentralised task allocation, collaborative mapping, multi-agent learning, peer advising, trust estimation, replicated data consistency and self-organised vocabularies. Within the literature reviewed, we found **no decentralised multi-robot system that couples independently learning agents with *selective, trust-gated, receiver-evaluated* knowledge and strategy transfer and with *evolving* communication conventions, and that evaluates whether this coupling yields useful emergent behavioural diversity and improved team performance in an exploration-and-verification mission under unreliable communication.**

## 2. Gap Decomposition

| Sub-gap | Evidence from review | Our response |
|---|---|---|
| G1 — Sharing is usually unconditional or advisor-driven | Tan 1993 shares unconditionally. Advising works (Torrey & Taylor 2013; da Silva et al. 2017) focus on *advice actions*, not persistent knowledge or strategies with provenance. | VoI-gated sharing (AKS) + receiver-side gated evaluation (HAE) + trust (D3) |
| G2 — Diversity is studied apart from social learning | SND (Bettini et al.) measures and controls diversity, but sharing tends to *homogenise* policies. That interaction is not studied in our reviewed works. | ADR explicitly regulates diversity while AEPS/ASI share strategies. The interaction is hypothesis H2/H3. |
| G3 — Language evolution is not tied to mission safety | Naming games converge on vocabularies, but safety-critical semantics are not separated | Core/private language with a frozen safety subset (CL-1) |
| G4 — C-SLAM systems reconcile maps but not other knowledge | C-SLAM handles map consistency. Non-map knowledge (target status, strategies) needs its own reconciliation. | Separate CRDT knowledge repository with typed conflict resolution (ADKR) |
| G5 — "Failed to verify" is often conflated with "false" | Typical detection pipelines threshold confidence | SPRT-based state machine with explicit Unverified (D14) |

## 3. What the Gap Is *Not*

- It is **not** a new bandit, RL, trust, SLAM or consensus algorithm.
- It is **not** a claim that emergent communication with three robots yields a rich language. The expected outcome is a small set of useful shortcuts.
- It is **not** a claim of optimality or convergence.

## 4. Testability

The gap is meaningful only if the integrated mechanisms produce measurable effects. Each sub-gap maps to a falsifiable hypothesis (H1–H7, [EXPERIMENTAL_DESIGN](../experiments/EXPERIMENTAL_DESIGN.md)) and an ablation group ([ABLATION_STUDIES](../experiments/ABLATION_STUDIES.md)). If the ablations show no effect, that is a valid, reportable scientific result.
