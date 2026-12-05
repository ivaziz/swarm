# Main Algorithm (System-Level) and Algorithm Workflow

Detailed procedures: [PSEUDOCODE](PSEUDOCODE.md). This file gives the system-level view, classifies every operation, and contains the workflow diagram. It absorbs the planned `architecture/ALGORITHM_WORKFLOW.md`, which was merged here to avoid duplication.

## 1. Mission Lifecycle

```mermaid
flowchart TD
  A[ALG-0 Initialisation: identical ξ_0, own seed and pose] --> B[Start macro-step: bandit selects strategy z]
  B --> C[Primitive step loop ALG-1]
  C --> D{Goal done / aborted?}
  D -- yes --> E[RL TD update → new bids → CBBA → new goal]
  D -- no --> F{Macro-step end?}
  E --> F
  F -- yes --> G[Bandit update, diversity regulation, change detection, consolidation]
  G --> B
  F -- no --> H{Events?}
  H -- detection --> V[Verification: belief, SPRT, verifier selection]
  H -- suspicion --> FR[Failure classification and recovery]
  H -- trigger --> M[Meeting: negotiation + consensus + CBBA restart]
  H -- reconnection --> RC[Anti-entropy, reconciliation, map sync, lexicon alignment]
  H -- none --> C
  V --> C
  FR --> C
  M --> C
  RC --> C
  C --> Z{Mission end?}
  Z -- yes --> END[Episode end: snapshot, consolidation, persist learning]
```

## 2. Operation Classification

| Operation | Local | Collective | Async | Event | Periodic | Procedure |
|---|:-:|:-:|:-:|:-:|:-:|---|
| Initialisation | ● | | | | | ALG-0 |
| Independent exploration (goal execution) | ● | | | | | ALG-1 l.15 |
| Perception and evidence creation | ● | | | | | PROC-PERCEIVE |
| Collaborative mapping | ● (local SLAM) | ◐ (loop closures need peers) | ● | | | PROC-PERCEIVE, PROC-RECONNECT |
| Local planning / motion | ● | | | | | M23 |
| Strategy selection | ● | | | | ● (macro-step) | PROC-SELECT-STRATEGY |
| Task allocation | ● (bids) | ● (consensus, no quorum needed) | ● | | | PROC-ALLOCATE |
| Communication decisions | ● | | | | ● (W_c) | PROC-COMM-DECIDE |
| Knowledge exchange | | | ● | | | PROC-RECEIVE |
| Trust evaluation | ● | | | ● | | PROC-TRUST-UPDATE |
| Negotiation | | ● (quorum) | ● | ● | | PROC-NEGOTIATE |
| Collective meetings | | ● (quorum) | | ● | | PROC-MEETING-CHECK |
| Vehicle detection | ● | | | ● | | PROC-PERCEIVE |
| Target verification | ● (belief) | ● (team status) | | ● | | PROC-VERIFY |
| Experience collection | ● | | | | | PROC-LEARN l.3 |
| Online learning | ● | | | ● (goal end) | ● (macro-step) | PROC-LEARN, PROC-END-MACRO-STEP |
| Memory updates | ● | | | | ● | PROC-MEMORY |
| Strategy evolution | ● | | | ● (alarm) | | PROC-STRATEGY-EVOLVE |
| Knowledge transfer | ● (decide) | | ● | | ● | PROC-COMM-DECIDE, PROC-TRANSFER-EVAL |
| Failure recovery | ● (detect) | ● (declare, re-auction) | | ● | | PROC-FAILURE |
| Reconnection and sync | | | ● | ● | | PROC-RECONNECT |
| Language maintenance | ● | ● (promotion) | | | ● | PROC-LEXICON-MAINTENANCE |
| Collective performance improvement | across episodes via learners, library, protocol updates | | | | ● (episode) | Episode End |

## 3. Correctness-Relevant Properties of the Algorithm [PROPOSED; argued, not proven]

| Property | Argument | Where |
|---|---|---|
| No master | All procedures run identically on every robot. Collective outcomes need any quorum. | PSEUDOCODE header |
| Conflict-free allocation at convergence (connected) | CBBA with L_b = 1 [Choi2009] | TASK_ALLOCATION |
| No contradictory collective decisions | Quorum intersection | NEGOTIATION_AND_CONSENSUS §4.3 |
| Replica convergence | CRDT joins [Shapiro2011] | PRIVATE_SHARED_KNOWLEDGE §3 |
| No evidence double counting | Belief recomputed over unique evidence ids | KNOWLEDGE_RECONCILIATION §6.4 |
| Termination of negotiations | R_max and deadline | PROC-NEGOTIATE |
| Bounded resources | Capacities K_E, K_S, K_P, K_out, budgets B | MEMORY_MODEL, MOAC |
| **Not claimed:** convergence or optimality of learning | Non-stationarity (CL-3) | INTEGRATED_MODEL §4 |

## 4. Collective Performance Improvement over Time

The design improves team performance *across episodes* through four persistent channels:
1. individual learners (Θ_i);
2. strategy libraries (𝓗^P);
3. semantic memory (priors, performance tables);
4. team-level conventions (core vocabulary, communication protocol), which change only by quorum decision.

Whether this actually improves performance is hypothesis H1. Learning curves over episodes are the evidence.
