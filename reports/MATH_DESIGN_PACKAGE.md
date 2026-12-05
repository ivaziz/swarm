# Mathematical Design Package: Supervisor Approval Gate (MS0)

**Date:** 2026-11-22 · **Status:** complete and independently verified. Submitted for supervisor approval. **Not approved.** MS0 is not registered and no system code exists (CLAUDE.md rule 3). **Superseded (note added 2026-12-05) by [DECISION_LOG](../DECISION_LOG.md) entry 23:** MS0 was recorded on 2026-11-28 and Phase 1 code now exists in `code/`. The status above is kept as the snapshot of 2026-11-22.

This index maps each required package element to where it lives. Content is not duplicated here.

| # | Package element | Location |
|---|---|---|
| 1 | Mathematical models (one file per mechanism) | [mathematical_model/](../mathematical_model/MATHEMATICAL_MODEL_OVERVIEW.md); coupling in [INTEGRATED_MODEL](../mathematical_model/INTEGRATED_MODEL.md) |
| 2 | Complete equations: 83 labels, each defined once | [MATHEMATICAL_MODEL_REPORT](MATHEMATICAL_MODEL_REPORT.md) |
| 3 | Parameter definitions and calibration methods | [NOTATION](../mathematical_model/NOTATION.md) §14; each file's "Parameters" section; [EXPERIMENTAL_DESIGN §5](../experiments/EXPERIMENTAL_DESIGN.md) |
| 4 | **G-1 resolution:** reward weights RW-5–RW-7 (CL-12) | [HYBRID_REWARD_MODEL §9.1](../mathematical_model/HYBRID_REWARD_MODEL.md) |
| 5 | **G-2 resolution:** SPRT statistic MAV-7, P8 rule MAV-8, α/β procedure MAV-9 (CL-13) | [MULTI_AGENT_VERIFICATION §4, §12.1, §13.1](../mathematical_model/MULTI_AGENT_VERIFICATION.md) |
| 6 | Assumptions | SYSTEM_FORMALIZATION AS-1…AS-6; MAV §4 (i)–(iv); each file's "Constraints and Assumptions" section |
| 7 | Alternatives compared | HYBRID_REWARD_MODEL §9.1 (weighting methods); MAV §13.1 (interval methods; fixed vs. sequential testing); [RELATED_WORK_COMPARISON](../research/RELATED_WORK_COMPARISON.md) |
| 8 | Mathematical verification report | [CONSISTENCY_AUDIT](CONSISTENCY_AUDIT.md) §2, §7, §8 (notation) and **§9 (mathematics, two rounds)** |
| 9 | References: 67 keys, each with a verification status | [REFERENCES](../research/REFERENCES.md) §K–§M (new) |
| 10 | Known limitations | Each file's "Limitations" section; CONSISTENCY_AUDIT §9.2 residuals; [OPEN_RESEARCH_QUESTIONS](../project_management/OPEN_RESEARCH_QUESTIONS.md) |

## Model-Selection Decisions (with rationale)

| Decision | Selected | Main reason | Rejected |
|---|---|---|---|
| Ordering → weights | ROC on robust pilot magnitudes | Centroid of the ordering-consistent simplex; no free constants | AHP, direct points, lexicographic, Lagrangian |
| False-positive weight | κ_fp from the verification requirement | Confirming pays only while within the requirement | Ranking N_fp, which cannot prevent the confirm-everything incentive |
| SPRT statistic | Evidence LLR Λ, with Bonferroni share per robot | A valid team-level frequentist bound | Posterior log-odds (no frequentist bound) |
| P8 acceptance | One-sided Clopper–Pearson with design effect, plus cluster bootstrap, fixed n | Never below nominal coverage; handles clustering; no optional stopping | Wilson-only; sequential monitoring; an arbitrary tolerance |
| Replay target | Truncated Monte-Carlo return | Avoids off-policy bootstrapping; CBBA makes behaviour probabilities undefined | Importance sampling |
| Diversity actuator | Online sign estimate | The sign of ∂D/∂η is unknown a priori | A fixed assumed sign, which was likely wrong |

## What the Supervisor Must Provide or Decide

1. The checklist sections A–F, including CL-1 … CL-13.
2. T1-3: confirm or replace the ordering conf ≻ rej ≻ cov ≻ E ≻ t.
3. T1-4: the cost ratios C_FP/C_FN and c_obs/C_FN, and the P8 decoy budget.
4. T1-2, T1-5, T1-6, T1-7, as listed in the checklist.

After the user confirms approval, MS0 is recorded and P1 (simulation foundation) starts under the gating protocol of [PROJECT_ROADMAP](../PROJECT_ROADMAP.md) §3.
