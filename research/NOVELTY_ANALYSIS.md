# Novelty Analysis (Cautious)

## 1. Principle

Combining many known components does **not** by itself make a contribution novel. A contribution is defensible only if (a) the combination needs non-trivial new *coupling* design, and (b) the combination is *evaluated* to show an effect that the components do not show alone.

## 2. Component-Level Novelty: None Claimed

| Component | Source | Our modification | Novelty claim |
|---|---|---|---|
| POSG formalism | [Hansen2004; Oliehoek2016] | Augmented internal state | None |
| LinUCB / discounted UCB | [Li2010; Garivier2011] | Discounted LinUCB over a factored strategy space | None (straightforward combination) |
| Options / linear Q | [Sutton1999] | — | None |
| Difference rewards | [Wolpert2001; Agogino2008] | Bounded adaptive α_i rule | Minor, [PROPOSED] |
| Beta reputation | [Josang2002] | Context classes + product with evidence quality | Minor, [PROPOSED] |
| CBBA | [Choi2009] | Trust-weighted bids | Minor, [PROPOSED] |
| CRDT, vector clocks | [Shapiro2011; Lamport1978] | Typed semantic conflict layer on top | Minor, [PROPOSED] |
| Naming game | [Steels1995] | Reward-coupled reinforcement + promotion via quorum + frozen safety core | Minor, [PROPOSED] |
| SPRT | [Wald1945] | Independence discount; Unverified terminal state | Minor, [PROPOSED] |
| φ-accrual | [Hayashibara2004] | Bayesian fusion with physical evidence | Minor, [PROPOSED] |

## 3. Candidate Contributions (to be confirmed by experiments)

| ID | Candidate contribution | Type | Condition for claiming it |
|---|---|---|---|
| C1 | A **coherent formal model** that couples 29 adaptive mechanisms through explicit, bounded interfaces in one POSG-based framework | Design / formalisation | Supervisor review confirms consistency. Audit passes. |
| C2 | **Diversity-preserving social learning:** regulating behavioural diversity while robots exchange strategies | Empirical | H2 and H3 supported with significant effect sizes vs. AB5 and AB2 |
| C3 | **Receiver-evaluated, trust-gated transfer** shown to be robust to unreliable peers | Empirical | H3 under the faulty-peer condition |
| C4 | **Safety-partitioned emergent vocabulary** that reduces communication cost without semantic misalignment | Empirical | H5 |
| C5 | An open, reproducible **experimental benchmark protocol** for learning multi-robot search under unreliable comms | Engineering | Phase 10 artefacts released |

## 4. Risks to Novelty

- A wider literature search (Tier-2 open question R-LIT-1) may find an integrated system that already covers part of C1–C4. The claim will then be narrowed.
- If ablations show that most mechanisms make no measurable difference, the contribution becomes a negative result about integration complexity. That is still publishable as an honest engineering study.
