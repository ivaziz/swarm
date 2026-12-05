# Baseline Comparisons

Baselines are chosen to answer: *is the learning and social machinery worth its complexity compared with simpler, established decentralised approaches?* All baselines use the same simulator, perception model, motion planner, channel and C-SLAM emulator.

| ID | Baseline | Source | What it isolates |
|---|---|---|---|
| B1 | **Independent greedy frontier exploration**: each robot goes to its nearest frontier, shares the map, and treats a single detection with Λ ≥ A^SPRT as Confirmed | Yamauchi-style frontiers [Yamauchi1997] | Value of any coordination or learning |
| B2 | **Coordinated frontier exploration**: utility − cost with utility discounting of assigned targets | [Burgard2005] | Classical coordination without learning |
| B3 | **CBBA with hand-designed bids** (MAV-6 + Burgard utility), no learning, no trust (accept all), no EC | [Choi2009] | Value of learning and trust on top of established allocation |
| B4 | **Independent learners, no sharing**: full individual stack (bandit + RL + memory), but no AKS/AEPS/transfer, no trust, CBBA kept | [Tan1993] independent setting | Value of social learning |
| B5 | **Predecessor ACO system** (conditional on porting effort) | team's earlier project | Improvement over the team's previous design |
| B6 | **Unconditional sharing learners**: B4 plus share-everything within budget and accept-all integration | [Tan1993] cooperative setting | Value of selective, trust-gated, evaluated sharing |

**B1 at the engineering values (owner decision D12, [DECISION_LOG](../DECISION_LOG.md) entry 27).** With the engineering stage-score values of `code/configs/engineering_v0.toml` (ENG-0), B1 is inert on confirmations: the separation of real targets from decoys is too small for its single-detection rule, and 89 % of its detections of real targets are made at low view quality (v^view < 0.5), so it confirmed 0 of 100 real targets. The rule itself matches the definition above. This holds until Phase 8 perception data exist. No value is tuned to make B1 confirm targets. Until then, B1's detection power is reported as the curve of experiment Q3-E1 ([P1_EXPERIMENTS](../implementation/P1_EXPERIMENTS.md)): P(confirm) = 0.00 [0.00, 0.04] at the ENG-0 separation (separation scale 1 in Q3-E1), rising monotonically to 0.57 [0.47, 0.67] at separation scale 3, with 0/100 false confirmations at every scale [HYPOTHESIS for the real perception model].

**Fairness rules**
- Equal tuning budget per baseline (EXPERIMENTAL_DESIGN §5.3).
- Same sensors, speed, energy model and communication budget.
- Baselines that do not learn are evaluated on the same test maps and episodes. Their "learning phase" is used only to tune their own parameters.

**Not used as baselines (and why)**
- QMIX/MADDPG [Rashid2018; Lowe2017]: they require centralised training and neural function approximators. They answer a different question (CTDE performance) and violate GC-2/GC-6. They may be mentioned as an upper-bound reference if time allows, with that caveat.
