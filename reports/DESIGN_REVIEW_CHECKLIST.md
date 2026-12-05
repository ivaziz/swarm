# Design Review Checklist (for the Supervisor)

Tick each item, or note required changes. Signing this checklist completes Phase 0 (MS0).

## A. Scientific Feasibility
- [ ] The problem is formalised as a POSG with communication actions (SYSTEM_FORMALIZATION). The reason for choosing a POSG over a Dec-POMDP is accepted.
- [ ] Every mechanism uses an established, lightweight method, or is explicitly marked [PROPOSED].
- [ ] The research gap (RESEARCH_GAP) is stated cautiously and is testable.
- [ ] Framing as a "decentralised multi-robot team with swarm-inspired principles" is accepted (T1-5).

## B. Mathematical Consistency
- [ ] Notation is unified (NOTATION). The integrated update order (INTEGRATED_MODEL §2) has no within-step cycles.
- [ ] Probabilities are normalised. Parameters are bounded. Units are consistent (INTEGRATED_MODEL §5).
- [ ] No numerical constants are invented. The calibration protocol is accepted (EXPERIMENTAL_DESIGN §5).
- [ ] Audit findings A1–A17 are resolved (CONSISTENCY_AUDIT §2, §7, §8). Remaining overloaded letters are documented in NOTATION §15 (Q-N1).

## C. Clarifications to Approve (DESIGN_DECISIONS §3)
- [ ] CL-1 Frozen safety vocabulary
- [ ] CL-2 Replicated (CRDT) shared repository
- [ ] CL-3 No convergence claims
- [ ] CL-4 Rule-based α_i
- [ ] CL-5 Quorum of 2 of 3
- [ ] CL-6 Heuristic priors for rare-event learners
- [ ] CL-7 Grouped ablations (8 groups)
- [ ] CL-8 Seed/experience-based symmetry breaking
- [ ] CL-9 Factored strategy bandit
- [ ] CL-10 Documentation tooling is not implementation code (`tools/`)
- [ ] CL-11 Equation-level corrections from the mathematical verification (CONSISTENCY_AUDIT §9)
- [ ] CL-12 Reward weight derivation (G-1): ROC on robust pilot scales, κ_fp rule, net confirmation counts, proposed ordering
- [ ] CL-13 Error-rate design (G-2): SPRT on Λ, P8 acceptance rule MAV-8, α/β procedure MAV-9

## D. Computational and Implementation Feasibility
- [ ] Per-robot costs are polynomial and small (INTEGRATED_MODEL §6).
- [ ] The minimal-viable-first strategy and the cut lines are accepted (MASTER_TIMELINE).
- [ ] The technology stack is acceptable (TECHNOLOGY_STACK).
- [ ] The SLAM sub-team interface (`IMapProvider`) is agreed.

## E. Experimental Testability
- [ ] Hypotheses H1–H7 are falsifiable, with primary metrics.
- [ ] Baselines B1–B6 are appropriate.
- [ ] Ablations AB1–AB8 plus the focused studies are appropriate.
- [ ] Statistical plan (≥30 seeds, power analysis, Holm, bootstrap CIs, Cliff's δ) is accepted.

## F. Team Decisions Required (Tier 1)
Background for T1-3 and T1-4, including the open conversion question G-1 and the FPR tolerance G-2: [T1_DECISION_BRIEF](T1_DECISION_BRIEF.md).

- [ ] T1-3 Reward priority ordering. Proposed: conf ≻ rej ≻ cov ≻ E ≻ t (CL-12, conversion fixed by RW-5 … RW-7). Accept / replace: __________________
- [ ] T1-4 Cost ratios for MAV-9: C_FP/C_FN = ____ , c_obs/C_FN = ____ ; P8 decoy budget = ____ (then α_err and β_err follow from CL-13)
- [ ] T1-6 Scope of emergent language accepted

**Supervisor:** ____________________  **Date:** __________  **Decision:** Approve / Approve with changes / Revise
