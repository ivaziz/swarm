# T1-3 Reward Ordering: Options for the Owner's Decision

**For:** the project owner · **Date:** 2026-12-10 · **Written by:** the orchestrator ([DECISION_LOG](../DECISION_LOG.md) entry 69) · **Status:** [OPEN], awaiting the owner's choice; the supervisor confirms it as part of T1-3 [SUPERVISOR].

This paper prepares the T1-3 decision before Phase 4, so that Phase 4 does not stop for it. It adds nothing to the model. The method is fixed by [HYBRID_REWARD_MODEL §9.1](../mathematical_model/HYBRID_REWARD_MODEL.md) (CL-12; RW-5 … RW-7). The full argument for the method is in [T1_DECISION_BRIEF](T1_DECISION_BRIEF.md).

## 1. What is being decided

Two answers are needed. Both are inputs, not results.

1. **The priority ordering** of the five ranked reward terms of RW-1:
   - conf: first confirmation of a real vehicle;
   - rej: first correct rejection of a decoy;
   - cov: unique coverage;
   - E: energy cost;
   - t: time cost.

   The false-positive penalty w_fp is **not** ranked, because RW-7 ties it to w_conf.
2. **The most contested adjacent pair** in that ordering. Validation arm V3 swaps this pair and retrains (§9.1; Q-P4 in [OPEN_RESEARCH_QUESTIONS](../project_management/OPEN_RESEARCH_QUESTIONS.md)). It should be the pair you are least sure about.

## 2. What the ordering does, and what it does not

- **It sets each term's share of a typical episode's reward.** RW-6 turns the ordering into rank-order-centroid shares λ_k. Each term is divided by its own scale s_k (RW-5), so under the reference policy term k contributes about λ_k of the reward.
- **The shares are computed, not chosen.** For a strict ordering of five terms they are 0.4567, 0.2567, 0.1567, 0.0900 and 0.0400. A tie block replaces the tied ranks by one shared value. This is the tie rule of §9.1.
- **The values below were recomputed for this paper.** The orchestrator computed them from the RW-6 formula and the tie rule. The strict values match §9.1, and the n = 3 tie example of §9.1, (0.417, 0.417, 0.167), is reproduced.
- **It does not set κ_fp.** κ_fp depends on α_W and the scenario base rates, which belong to T1-4.
- **It does not set the scales s_k.** Until P8, the scales follow the P4 schedule of §9.1: structural bounds for the target terms, P4 π_ref pilot scales for coverage, energy and time, and r̂_1 = 1.
- **It can be revised before the weights freeze.** All weights are re-derived after P8 calibration and frozen before P10.

## 3. The options

| Option | Ordering | Shares λ (in the order written) | What it says about the mission |
|---|---|---|---|
| **A (recommended; already proposed as CL-12)** | conf ≻ rej ≻ cov ≻ E ≻ t | 0.4567, 0.2567, 0.1567, 0.0900, 0.0400 | Verifying a real vehicle comes first. Rejecting a decoy is the other half of verification and frees verification budget. Coverage only creates the chances to detect. |
| **B** | conf = rej ≻ cov ≻ E ≻ t | 0.3208, 0.3208, 0.1958, 0.1125, 0.0500 | Confirming and rejecting are one job, deciding what an object is. A decoy settled counts as much as a vehicle found. |
| **C** | conf ≻ cov ≻ rej ≻ E ≻ t | 0.4567, 0.2567, 0.1567, 0.0900, 0.0400 | Exploration comes before settling decoys. The robots spread out faster, but they leave decoys unresolved for longer. |
| **D** | conf ≻ rej ≻ E ≻ cov ≻ t | 0.4567, 0.2567, 0.1567, 0.0900, 0.0400 | Energy is protected above coverage. The robots are more conservative, which may matter in long missions or under the energy-fault scenarios. |

The positions of t and E at the bottom follow the §9.1 rationale in every option. The time cost cancels in RW-3 and shifts all bandit arms equally, so it acts only through the RL option durations.

## 4. Expected consequences [HYPOTHESIS]

The effects below are expectations, not results. Each is tested by the V2–V5 arms of §9.1 in P4 and after P8.

- **A.** This is the baseline the model was built and reviewed against ([CONSISTENCY_AUDIT §9](CONSISTENCY_AUDIT.md)). Choosing it changes no file.
- **B.** The robots are pushed harder toward decoy objects, because a rejection pays as much as a confirmation. The confirmation count may fall if decoys are common.
- **C.** Coverage rises early in the episode. More decoys may stay open when the episode ends, so more of the verification budget is held by unresolved objects.
- **D.** Coverage and confirmations may fall in short episodes, and robot dropouts from energy may fall in long ones.

**Risk common to all options** (§9.1, failure cases). ROC is top-heavy: the first term takes about 46 % and the last 4 %. The ordering therefore matters more at the top than at the bottom.

## 5. The second answer: the contested pair for V3

| If you choose | Suggested contested pair | Why |
|---|---|---|
| A | rej / cov | Option C is exactly this swap. V3 then tests whether it matters. |
| B | (conf = rej) / cov | The tie is the claim most worth testing. |
| C | cov / rej | This tests the reverse of A. |
| D | E / cov | Option A is exactly this swap. |

You may name another pair. Any adjacent pair works with V3.

## 6. Recommendation

**Option A with the pair rej / cov.** It is the ordering the model, the reviews and the CL-12 record already assume, so choosing it costs no rework. The pair it names for V3 is the one where options A and C disagree, so the main alternative is still tested in P4.

Choose B, C or D if your view of the mission differs from the A rationale above. The method handles any of them without new constants.

## 7. What happens after you answer

- The orchestrator records your answer as a DECISION_LOG entry, so T1-3 is no longer a P4 blocker.
- T1-3 stays [SUPERVISOR] until the supervisor confirms it.
- If you choose A, no model file changes.
- If you choose B, C or D:
  - the ordering line of §9.1 changes, together with the T1-3 row of OPEN_RESEARCH_QUESTIONS;
  - this is recorded as a new clarification, and CL-12 is not silently replaced (CLAUDE.md, hard rule 5).
