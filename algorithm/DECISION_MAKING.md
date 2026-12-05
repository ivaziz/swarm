# Decision Making

## 1. Decision Hierarchy (per robot)

| Level | Question | Mechanism | Timescale | Authority |
|---|---|---|---|---|
| 1 Safety | Must I stop, return or alert? | Fixed rules (reserve_crit, EMERGENCY, safety objections) | every step | Local, overrides everything |
| 2 Strategy | How should I behave now? | Contextual bandit (4 sub-bandits) | macro-step | Local |
| 3 Goal | What next? | RL bids → CBBA award | goal completion | Local bid + neighbour consensus |
| 4 Communication | Share what, with whom, ask what? | AKS + AKT + MOAC | window W_c | Local |
| 5 Collective | Disputes, team status, protocol/vocabulary changes, failures | Negotiation → quorum consensus | event-driven | Collective (quorum) |
| 6 Meta | Hold a meeting? Adopt a peer strategy? Switch library entry? | HAMP; HAE/ASI; ASE | event-driven | Local decision (meetings need a quorum to run) |

**Precedence rule.** A higher level constrains a lower one, never the reverse. A safety objection vetoes a collective proposal. A collective decision constrains the goal set (e.g., an area marked hazardous is removed from 𝒰). The strategy selects feature weightings, but it cannot override a CBBA award.

## 2. Independent vs. Collective Decisions

| Decided independently | Decided collectively |
|---|---|
| Strategy z, bids, goal execution, motion | Team target status (Confirmed / Rejected / Unverified) |
| Whether to share or query | Declaring a robot failed |
| Trust values | Hazard flags affecting all robots |
| Adoption of peer strategies (never forced) | Core-vocabulary promotion/retirement |
| Private vocabulary | Team communication-protocol updates |
| Memory retention | Meeting outcomes (dispute resolution) |

This split makes "Negotiation and Autonomous Decision-Making" compatible. Collective decisions concern **shared facts and shared conventions**. Individual decisions concern **own behaviour and own learning**.

## 3. Decision Under Partition

- Levels 1–4 and 6 (except running meetings) continue unchanged.
- Level 5 is unavailable without quorum. The robot records *local* conclusions (e.g., "locally confirmed") and proposes them after reconnection.
- CBBA runs within each connected component.

## 4. Decision Quality Signals Used for Learning

| Decision | Learning signal |
|---|---|
| Strategy | G_{i,k} (CB-3) |
| Goal | semi-MDP return (RL-2) |
| Sharing | receiver ACK usefulness (KS-2) |
| Meeting | decision-change label + V̄_change (MP-1) |
| Adoption | trial result (SI-2) |
| Communication profile | objective vector f (MO-1) |
| Vocabulary | communication success (EC-3) |
