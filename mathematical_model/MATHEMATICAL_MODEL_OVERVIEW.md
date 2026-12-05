# Mathematical Model — Overview

> Symbols: [NOTATION.md](NOTATION.md). The fully coupled model is in [INTEGRATED_MODEL.md](INTEGRATED_MODEL.md). This file explains structure, reading order and the per-file template.

## 1. Modelling Philosophy

1. **One model, many mechanisms.** All mechanisms are components of one formal object: a POSG with communication actions whose agents carry an augmented internal state ξ_i ([SYSTEM_FORMALIZATION](SYSTEM_FORMALIZATION.md)). Each mechanism is defined as (a) a component of ξ_i, (b) an update operator on that component, and (c) a decision rule that reads from ξ_i.
2. **Lightweight first.** Every mechanism has a *minimal-viable* formulation using tabular or linear quantities with closed-form updates. Richer alternatives are documented as extensions.
3. **Bounded everything.** Every learned or adaptive quantity has an explicit domain. Weights and probabilities lie in [0,1] or on a simplex, coefficients have [min, max] bounds, and memories have capacities.
4. **No invented constants.** Parameters are symbols with a calibration procedure ([EXPERIMENTAL_DESIGN §5](../experiments/EXPERIMENTAL_DESIGN.md)).

## 2. Three Timescales

| Timescale | Index | What happens |
|---|---|---|
| Primitive step | t | Perception, map update, motion control, message send/receive, belief updates |
| Macro-step | k | Strategy selection (bandit), goal selection (RL), task allocation, diversity regulation |
| Episode | e | Strategy library consolidation, cross-episode learning of meeting triggers and vocabulary promotion priors, evaluation |

Event-triggered operations (target detection, failure suspicion, reconnection, meeting triggers) interrupt the macro-step and can start a new one.

## 3. Dependency Graph of Model Files

```mermaid
graph TD
  NOT[NOTATION] --> SF[SYSTEM_FORMALIZATION]
  SF --> II[INDEPENDENT_INTELLIGENCE]
  SF --> RW[HYBRID_REWARD_MODEL]
  RW --> CB[CONTEXTUAL_BANDITS]
  RW --> RL[REINFORCEMENT_LEARNING]
  CB --> HL[HYBRID_LEARNING_MODEL]
  RL --> HL
  HL --> BD[BEHAVIORAL_DIVERSITY]
  SF --> SLAM[COLLABORATIVE_SLAM]
  SF --> TR[ADAPTIVE_TRUST]
  TR --> AKS[ADAPTIVE_KNOWLEDGE_SHARING]
  AKS --> MOAC[MULTI_OBJECTIVE_COMMUNICATION]
  TR --> NC[NEGOTIATION_AND_CONSENSUS]
  NC --> HAMP[ADAPTIVE_MEETING_PROTOCOL]
  II --> MEM[MEMORY_MODEL]
  MEM --> PSK[PRIVATE_SHARED_KNOWLEDGE]
  PSK --> KR[KNOWLEDGE_RECONCILIATION]
  TR --> KR
  SF --> EC[EMERGENT_COMMUNICATION]
  EC --> LE[LANGUAGE_EVOLUTION]
  LE --> VM[VOCABULARY_MANAGEMENT]
  VM --> SC[SEMANTIC_CONSISTENCY]
  EC --> CR[COMMUNICATION_RELIABILITY]
  MEM --> SE[STRATEGY_EVOLUTION]
  HL --> SE
  SE --> KT[KNOWLEDGE_TRANSFER]
  TR --> KT
  KT --> ASI[ADAPTIVE_STRATEGY_INTEGRATION]
  TR --> MAV[MULTI_AGENT_VERIFICATION]
  SLAM --> MAV
  NC --> MAV
  SF --> FR[FAILURE_RECOVERY]
  NC --> FR
  KR --> INT[INTEGRATED_MODEL]
  ASI --> INT
  MAV --> INT
  FR --> INT
  BD --> INT
  HAMP --> INT
  SC --> INT
  CR --> INT
  MOAC --> INT
```

The graph is acyclic at the *definition* level. Runtime feedback loops exist, for example trust → sharing → verification → trust. They are analysed in [INTEGRATED_MODEL §4](INTEGRATED_MODEL.md) and are well-defined because each loop crosses a time step: values at t+1 depend on values at t.

## 4. File Index

| File | Decision(s) | Core object |
|---|---|---|
| [SYSTEM_FORMALIZATION](SYSTEM_FORMALIZATION.md) | all | POSG tuple, internal state ξ_i, communication graph |
| [INDEPENDENT_INTELLIGENCE](INDEPENDENT_INTELLIGENCE.md) | D1 | Identical initialisation, independence invariants |
| [HYBRID_REWARD_MODEL](HYBRID_REWARD_MODEL.md) | D6 | R^col, difference reward R_i^ind, α_i rule |
| [CONTEXTUAL_BANDITS](CONTEXTUAL_BANDITS.md) | D7 | Discounted LinUCB over 𝒵 |
| [REINFORCEMENT_LEARNING](REINFORCEMENT_LEARNING.md) | D7 | Option-conditioned linear Q-learning |
| [HYBRID_LEARNING_MODEL](HYBRID_LEARNING_MODEL.md) | D7 | Coupling of bandit and RL |
| [BEHAVIORAL_DIVERSITY](BEHAVIORAL_DIVERSITY.md) | D5 | D_k, target band, η regulation |
| [ADAPTIVE_TRUST](ADAPTIVE_TRUST.md) | D3 | T_ij^κ, ω_ij |
| [ADAPTIVE_KNOWLEDGE_SHARING](ADAPTIVE_KNOWLEDGE_SHARING.md) | D2 | VoI gate, budgeted selection |
| [NEGOTIATION_AND_CONSENSUS](NEGOTIATION_AND_CONSENSUS.md) | D4 | Proposal protocol, CBBA, quorum vote |
| [ADAPTIVE_MEETING_PROTOCOL](ADAPTIVE_MEETING_PROTOCOL.md) | D18 | ℱ^safe, ΔÛ_meet > C_meet |
| [MEMORY_MODEL](MEMORY_MODEL.md) | D11 | 𝓗^E, 𝓗^S, 𝓗^P, retention priority |
| [PRIVATE_SHARED_KNOWLEDGE](PRIVATE_SHARED_KNOWLEDGE.md) | D12, D26 | 𝓚_i CRDT replica, anti-entropy |
| [KNOWLEDGE_RECONCILIATION](KNOWLEDGE_RECONCILIATION.md) | D13, D10 | Conflict classes, resolvers |
| [EMERGENT_COMMUNICATION](EMERGENT_COMMUNICATION.md) | D19 | Naming game ς_i(w,z) |
| [LANGUAGE_EVOLUTION](LANGUAGE_EVOLUTION.md) | D20 | Core + private language dynamics |
| [VOCABULARY_MANAGEMENT](VOCABULARY_MANAGEMENT.md) | D22 | Promotion / modification / retirement |
| [SEMANTIC_CONSISTENCY](SEMANTIC_CONSISTENCY.md) | D23 | Δ^sem, versions, alignment |
| [COMMUNICATION_RELIABILITY](COMMUNICATION_RELIABILITY.md) | D21 | ACK, confidence, echo verification |
| [MULTI_OBJECTIVE_COMMUNICATION](MULTI_OBJECTIVE_COMMUNICATION.md) | D24, D25 | 𝛌^MO, scalarised utility |
| [STRATEGY_EVOLUTION](STRATEGY_EVOLUTION.md) | D9 | Library ops, change detection |
| [KNOWLEDGE_TRANSFER](KNOWLEDGE_TRANSFER.md) | D8, D28 | Transferable item types, usefulness |
| [ADAPTIVE_STRATEGY_INTEGRATION](ADAPTIVE_STRATEGY_INTEGRATION.md) | D27, D29 | Gated evaluation, trial adoption |
| [MULTI_AGENT_VERIFICATION](MULTI_AGENT_VERIFICATION.md) | D14 | Log-odds, SPRT, verifier choice |
| [FAILURE_RECOVERY](FAILURE_RECOVERY.md) | D16 | φ-accrual, failure posterior |
| [COLLABORATIVE_SLAM](COLLABORATIVE_SLAM.md) | D15 | Frames, fusion, interface |
| [INTEGRATED_MODEL](INTEGRATED_MODEL.md) | all | Coupled update map, consistency checks |

## 5. Template Used in Every Mechanism File

1. Purpose and linked decisions
2. Established basis (with citations)
3. Formulation: variables, equations, constraints, assumptions, derivation/justification
4. Relationship to other equations
5. Computational cost
6. Limitations and simpler alternative
7. Parameters and calibration
8. Experimental validation
9. Open issues (→ OPEN_RESEARCH_QUESTIONS IDs)
