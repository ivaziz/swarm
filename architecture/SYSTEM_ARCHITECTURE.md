# System Architecture

**Status:** [PROPOSED]. Module details: [MODULE_SPECIFICATIONS](MODULE_SPECIFICATIONS.md) (including the full module dependency graph and the module → label → requirement traceability table). Information flows: [DATA_FLOW](DATA_FLOW.md). Error handling, configuration and logging: [ERROR_CONFIG_LOGGING](ERROR_CONFIG_LOGGING.md).

## 1. Architectural Principles

1. **Identical per-robot stack.** Every robot runs the same 25 modules (D1). No team-level server exists (GC-2).
2. **Layering.** Perception & Mapping → Individual Intelligence → Social Intelligence → Communication → Action, plus cross-cutting Operations (failure recovery, monitoring).
3. **Two separate shared stores.** The C-SLAM map store and the knowledge repository have separate channels and separate owners (D12/D15).
4. **Private by default.** Learning state, memory, trust and private lexicon never leave a robot except as *proposals* that a receiver evaluates.
5. **Measurement isolation.** The monitoring module (M25) is write-only from the decision modules' point of view.
6. **Reception-time freezing and private weights** [PROPOSED]. Acceptance weights ω (with Q^ev) are computed once when an item is received and stay in a private reception table. Shared records carry only origin-owned data (own evidence, own-origin counts, own status), never a receiver's weights.

## 2. Per-Robot Layered View

```mermaid
flowchart TB
  subgraph P[Perception & Mapping]
    M01[M01 Perception]
    M02[M02 Collaborative SLAM]
    M03[M03 Global Mapping]
    M04[M04 Local State Estimation]
  end
  subgraph I[Individual Intelligence]
    M05[M05 Intelligence Core]
    M06[M06 Adaptive Decision-Making / Reward]
    M07[M07 Diversity Regulator]
    M08[M08 Contextual Bandit]
    M09[M09 Reinforcement Learning]
    M15[M15 Memory]
  end
  subgraph S[Social Intelligence]
    M10[M10 Knowledge Sharing]
    M11[M11 Trust]
    M12[M12 Negotiation]
    M13[M13 Consensus]
    M14[M14 Meeting Protocol]
    M16[M16 Knowledge Reconciliation]
    M20[M20 Strategy Transfer]
    M21[M21 Target Verification]
  end
  subgraph C[Communication]
    M17[M17 Emergent Communication]
    M18[M18 Language Evolution]
    M19[M19 Communication Reliability]
  end
  subgraph A[Action]
    M22[M22 Task Allocation]
    M23[M23 Motion Planning]
  end
  subgraph O[Operations]
    M24[M24 Failure Recovery]
    M25[M25 Monitoring & Evaluation]
  end
  M01 --> M21
  M01 --> M02
  M04 --> M02
  M02 --> M03
  M03 --> M09
  M03 --> M23
  M21 --> M22
  M08 --> M09
  M09 --> M22
  M22 --> M23
  M06 --> M08
  M06 --> M09
  M07 --> M08
  M15 --> M09
  M11 --> M16
  M11 --> M21
  M11 --> M20
  M16 --> M21
  M10 --> M19
  M12 --> M13
  M14 --> M12
  M20 --> M08
  M20 --> M09
  M17 --> M19
  M18 --> M17
  M19 --> M16
  M19 --> M24
  M24 --> M22
  M24 --> M14
  M05 -.orchestrates.-> I
  M05 -.orchestrates.-> S
  M25 -.read-only taps.-> P
  M25 -.read-only taps.-> I
  M25 -.read-only taps.-> S
```

## 3. Team-Level View (three identical robots, no master)

```mermaid
flowchart LR
  subgraph R1[Robot NEX]
    K1[(𝓚 replica)]
    MAP1[(submap + pose graph)]
    PRIV1[(private: Θ, 𝓗, T, 𝒱_i^priv)]
  end
  subgraph R2[Robot KAI]
    K2[(𝓚 replica)]
    MAP2[(submap + pose graph)]
    PRIV2[(private)]
  end
  subgraph R3[Robot ORA]
    K3[(𝓚 replica)]
    MAP3[(submap + pose graph)]
    PRIV3[(private)]
  end
  K1 <-- knowledge channel / anti-entropy --> K2
  K2 <-- knowledge channel --> K3
  K1 <-- knowledge channel --> K3
  MAP1 <-- map channel --> MAP2
  MAP2 <-- map channel --> MAP3
  MAP1 <-- map channel --> MAP3
```

The labels NEX/KAI/ORA are identifiers only. Private stores have no inter-robot edges, and only *messages* (evaluated by receivers) cross robot boundaries.

## 4. Time Structure

| Loop | Rate | Modules |
|---|---|---|
| Control loop | every primitive step t | M01–M04, M23, M19 (receive/send), update order of M05 |
| Decision loop | every macro-step k or goal completion | M08, M09, M22, M07 |
| Event handlers | asynchronous | M21 (detection), M24 (suspicion), M14 (triggers), M16 (merge), M12/M13 (protocol) |
| Periodic | heartbeat period, comm window W_c | M19 heartbeat, M10 sharing window, MOAC profile choice |
| Episode | per mission | library consolidation, cross-episode learners (ω_m, language persistence), evaluation |

## 5. Scaling Beyond Three Robots

Nothing in the module definitions hard-codes N = 3 except the quorum ⌊N/2⌋+1 (REQ-N06). Known scaling costs:
- trust state O(N·|𝒦|) per robot;
- diversity O(N²) pairwise;
- CBBA iterations grow with network diameter;
- anti-entropy is pairwise.

For N ≫ 3, gossip-based anti-entropy and sampled pairwise diversity would be needed (OPEN Q-S1).
