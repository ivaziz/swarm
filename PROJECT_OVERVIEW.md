# Project Overview

## 1. Vision [APPROVED]

Design and scientifically evaluate a **decentralised multi-agent intelligence architecture** in which three independently learning mobile robots develop adaptive cooperation and emergent collective intelligence while exploring an unknown urban environment and searching for vehicles and predefined targets.

The robots start with identical architectures, parameters and capabilities, but each keeps its own memory, experiences and learning state. Behavioural differences must *emerge* from experience. They are never assigned as roles or personalities. The optional labels NEX, KAI and ORA are identifiers only.

## 2. Mission Scenario

1. Three ground robots are deployed at a known start area in an unknown urban area (streets, open lots, building blocks, occlusions).
2. They explore, build one logically shared global map (collaborative SLAM), and search for vehicles that match a target description (e.g., plate string + appearance attributes) as well as other predefined targets.
3. Communication is unreliable: limited range, packet loss, and temporary partitions.
4. Robots may fail (battery, immobilisation, sensor failure).
5. A mission ends at a time/energy budget or when every target is resolved (Confirmed / Rejected / Unverified).
6. Many missions (episodes) run in sequence, and robots carry their learning state across episodes. *Collective improvement over time* is measured across episodes.

## 3. Research Objective and Questions

**Objective.** Develop and evaluate a decentralised architecture in which independently learning robots develop adaptive cooperation and emergent collective intelligence.

| ID | Research question | Primary evidence |
|---|---|---|
| RQ1 | Does online hybrid learning (bandit + RL) improve search/exploration performance over fixed-strategy decentralised baselines? | M-COV, M-TTD, M-COLL vs. B1–B3 |
| RQ2 | Do identical robots that learn independently develop measurable behavioural diversity, and does *regulated* diversity outperform both unregulated and suppressed diversity? | M-DIV, M-COLL; AB5 |
| RQ3 | Does trust-gated, value-aware knowledge and strategy sharing outperform (a) no sharing and (b) unconditional sharing, including under faulty or misleading peers? | M-KTE, M-FPR; AB2, AB3 |
| RQ4 | Does hybrid negotiation with adaptive meetings reach allocation quality comparable to always-meeting at lower communication cost? | M-TAE, M-COMM; AB4 |
| RQ5 | Can a naming-game-based emergent vocabulary layered on a fixed core language reduce communication cost without loss of semantic alignment? | M-COMM, M-SEM, M-CREL; AB6 |
| RQ6 | Does multi-agent verification with SPRT stopping improve detection precision at acceptable time cost? | M-PR, M-FPR, M-TTD; AB8 |
| RQ7 | Does the system degrade gracefully under communication loss and robot failure? | M-FRT, M-MAPC; fault-injection study |

Each RQ maps to hypotheses H1–H7 in [experiments/EXPERIMENTAL_DESIGN.md](experiments/EXPERIMENTAL_DESIGN.md).

## 4. Scope

**In scope (Phase 0):** literature review, mathematical model, architecture, algorithm, experimental design, implementation roadmap, supervisor report.

**In scope (later phases):** Python 2-D simulation, full system implementation, experiments, then a ROS 2/Gazebo migration.

**Out of scope:** physical hardware deployment (unless added later), deep neural emergent-communication models, adversarial/Byzantine robots (we model *unreliable* peers, not malicious ones; see [OPEN_RESEARCH_QUESTIONS](project_management/OPEN_RESEARCH_QUESTIONS.md)), human–robot interaction, and legal aspects of licence-plate recognition.

## 5. Key Design Position

The system is deliberately built from **established, lightweight, interpretable** components: POSG formalism, discounted LinUCB, linear Q-learning over options, Beta reputation, CBBA, CRDTs with vector clocks, the naming game, SPRT, and the φ-accrual detector. The contribution is their **integration** under one coherent model with explicit coupling equations, plus the empirical study of emergent diversity and adaptive cooperation. The project does not claim novelty for any individual component. See [research/NOVELTY_ANALYSIS.md](research/NOVELTY_ANALYSIS.md).

## 6. Team Context

The predecessor project split work between a *Swarm Coordination* sub-team and a *SLAM & Localization* sub-team, joined by an interface contract. This design keeps that split: collaborative SLAM sits behind a defined interface ([implementation/SOFTWARE_INTERFACES.md](implementation/SOFTWARE_INTERFACES.md)), so both sub-teams can work in parallel.

## 7. Process

Research First → Mathematical Model → System Architecture → Documentation → **Supervisor Approval** → Programming.
