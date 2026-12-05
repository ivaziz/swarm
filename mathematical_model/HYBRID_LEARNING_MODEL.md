# Hybrid Learning Model — Coupling Bandit and RL

**Decision:** D7 · **Status:** [PROPOSED] coupling of [ESTABLISHED] components.

## 1. Purpose

Explain how the contextual bandit ([CONTEXTUAL_BANDITS](CONTEXTUAL_BANDITS.md)) and RL ([REINFORCEMENT_LEARNING](REINFORCEMENT_LEARNING.md)) form one learner without conflicting.

## 2. Two-Timescale Structure

```mermaid
sequenceDiagram
  participant B as Bandit (macro-step k)
  participant Q as RL value Q_i
  participant C as CBBA
  participant E as Environment
  B->>Q: strategy z_{i,k} (sets features ψ(·, z))
  loop until macro-step ends
    Q->>C: bids Q_i(ξ,u,z) for u in 𝒰_{i,t}
    C-->>Q: awarded goal u
    Q->>E: execute u (motion planner) for τ_u steps
    E-->>Q: rewards R_i(t..t+τ_u−1), next state
    Q->>Q: TD update of w_i (RL-2, RL-3)
  end
  E-->>B: macro-step reward rate G_{i,k} (CB-3)
  B->>B: discounted LinUCB update (CB-4)
```

**Macro-step termination** (whichever comes first): (a) n_goal goals completed, (b) T_k^max primitive steps elapsed, (c) an interrupting event (target detected, failure suspected, meeting triggered, reconnection).

## 3. Why Two Learners and Not One

| Question | Learner | Reason |
|---|---|---|
| "How should I behave in this situation?" | Bandit | Feedback is a single reward per macro-step and the context is informative. Little sequential credit assignment is needed. Sample-efficient. |
| "Which goal next, given the consequences?" | RL | Goals change future options (position, battery). Bootstrapped values capture this. |

This is the options decomposition [Sutton1999], with a contextual bandit as the high-level policy over options. The high-level policy is myopic: it ignores the effect of z on future macro-steps. That is a deliberate simplification, tested by comparing against an RL-over-options variant as an extension (OPEN Q-L2).

## 4. Interference and Its Control

| Risk | Mechanism | Control |
|---|---|---|
| Bandit evaluates z while w_i is still changing (moving target) | RL learning changes the value of each z | Discounting γ_b. Slower RL step size α_q than the bandit adaptation rate (timescale separation heuristic). |
| RL learns under changing z ⇒ off-strategy data | Shared w_i across z | z is part of the features, so data from all z inform w_i consistently |
| Sharing overwrites learning | Transfers alter Θ_i | Gated trial adoption ([ADAPTIVE_STRATEGY_INTEGRATION](ADAPTIVE_STRATEGY_INTEGRATION.md)) |

## 5. Online Learning Schedule

- RL TD update: at every goal completion (event-driven), plus B_replay replayed updates from prioritised episodic memory during idle/waiting periods.
- Bandit update: at every macro-step end.
- Delayed reward correction: when reconciliation revises R^col for past steps (e.g., a late false positive), the correction is credited to the macro-step and goal that earned the reward, not to whichever arm or goal is updated next, within a horizon of H_corr steps. Older corrections are dropped. Let ΔR(t) = R_i^corrected(t) − R_i^used(t) for a corrected step t, which lies in past macro-step k_old (length τ_old, context φ_old, chosen arms z^d_old) and in past goal u_old (features ψ_old, started at t_old, l = t − t_old). With Δk = k − k_old macro-steps elapsed [PROPOSED]:

  ∀d: b_{i,z^d_old} ← b_{i,z^d_old} + γ_b^{Δk} · (ΔR(t) / τ_old) · φ_old,  θ̂ recomputed (A unchanged)         (HL-1)

HL-1 is a first-order correction. It omits the effect the corrected G would have had on the centring mean Ḡ^b (CB-4), and through it on later updates. This effect is O((1−γ_b)·ΔR/τ_old) and is not compensated.

  w_i ← [ w_i + α_q · γ^l · ΔR(t) · ψ_old ]_{−w_max}^{w_max}                                      (HL-2)

  φ_old, z_old and ψ_old are read from the episodic record of that goal (MM, §2 fields). Justification: HL-1 is the change that CB-4 would have made to b had G_{i,k_old} been computed with the corrected reward, discounted as all older evidence is, and A is unchanged because the data point was already counted. HL-2 is the change in the RL-3 update caused by the change γ^l ΔR(t) in the TD error of u_old. Adding the correction to the next update of an unrelated arm or goal, as before, credited the wrong one.

## 6. Computational Cost

Sum of the bandit and RL costs plus replay: O(B_replay · d_q) per idle period.

## 7. Validation

AB1: (a) no bandit (fixed z), (b) no RL (γ = 0), (c) neither (fixed heuristic), (d) full hybrid.
