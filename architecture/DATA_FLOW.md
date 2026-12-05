# Data Flow

**Status:** [PROPOSED].

## 1. Sensing to Action (single robot, one step)

```mermaid
flowchart LR
  S[Sensors] --> M01[Perception]
  S --> M04[State Estimation]
  M01 -- scans --> M02[C-SLAM]
  M04 -- odometry --> M02
  M02 -- poses, T^ij transforms, submaps --> M03[Global Mapping]
  M01 -- observations + LLR --> M21[Verification]
  M03 -- frontiers, risk, access --> M09[RL]
  M21 -- verification tasks --> M22[Allocation]
  M08[Bandit] -- z --> M09
  M09 -- bids Q --> M22
  M22 -- goal --> M23[Motion Planning]
  M23 -- cmd_vel --> ACT[Actuators]
  M23 -- reached/aborted --> M05[Core]
```

## 2. Learning Data Flow

```mermaid
flowchart LR
  M16[(𝓚_i)] -- team events --> M06[Reward]
  M21 -- first confirmations per cluster, pivots --> M06
  M06 -- delayed corrections HL-1 --> M08
  M06 -- delayed corrections HL-2 --> M09
  M06 -- R_i --> M09[RL]
  M06 -- G_ik, φ --> M08[Bandit]
  M09 -- (ε, δ) --> M15[(Memory)]
  M15 -- replay ψ, G^MC, ω_ε --> M09
  M15 -- S2 table --> M20[Strategy Transfer]
  M08 -- selections --> M07[Diversity]
  M07 -- η --> M08
  M20 -- adopt / restore --> M08
  M20 -- adopt / restore --> M09
```

## 3. Knowledge Data Flow (send and receive)

```mermaid
flowchart LR
  subgraph Sender i
    C1[Candidates: evidence, map digest, experiences, strategies, lexicon] --> AKS[M10 AKS: VoI − λ_c cost, knapsack]
    AKT[M20 AKT granularity] --> AKS
    MOAC[M19 MOAC profile λ_c, B] --> AKS
    AKS --> ENC[M17 encode]
    ENC --> TX[M19 send / ACK]
  end
  TX -. radio .-> RX
  subgraph Receiver j
    RX[M19 receive] --> DEC[M17 decode + c^int]
    DEC --> TRUST[M11 ω once at t^rec, Q^ev frozen]
    TRUST --> ROUTE{item type}
    ROUTE -- evidence / annotations --> KR[M16 merge + reconcile]
    ROUTE -- experience / knowledge --> MEM[M15]
    ROUTE -- strategy / component --> HAE[M20 HAE gates → trial]
    ROUTE -- proposal --> NEG[M12]
    KR --> VER[M21 belief recompute]
    VER -- outcomes --> TRUST
    HAE -- trial result --> TRUST
    VER -- Λ without j --> TRUST
  end
  RX -. usefulness ACK: used, decision-changed, ΔR obs .-> AKS
```

## 4. Data Stores

| Store | Owner | Replicated? | Written by | Read by |
|---|---|---|---|---|
| Submap and pose graph | M02 | Map channel (sparse) | M02 | M03 |
| Fused map | M03 | No (derived locally) | M03 | M09, M21, M23 |
| 𝓚_i | M16 | Yes (CRDT) | M16 (merge), local appends from M04, M13, M18, M21 | M06, M10, M12, M13, M14, M15, M18, M21, M24 |
| Vector clock vc_i and gap buffer | M16 | Summary only (heartbeat, reconnection) | M16 | M10 (peer models), M24 (FR-4) |
| Reception table (t^rec, Q^ev, ω per item id) | M11 | No (private, frozen at reception) | M11 | M03, M15, M16, M20, M21 |
| Pooled knowledge counts r^pool, s^pool | M16 | No (only own-origin counts are replicated) | M16 | M15, M21 |
| Correction queue (horizon H_corr) | M06 | No | M06 | M08, M09 |
| 𝓗_i | M15 | No | M15 | M09, M10, M20 |
| Θ_i | M08/M09 | No (shared only as evaluated proposals) | M08, M09, M20 | M20 |
| T_i | M11 | No | M11 | M11 consumers |
| Λ_i | M17/M18 | Core part via DECIDE records in 𝓚 | M17, M18 | M17 |
| Logs | M25 | No | M25 | offline analysis |

## 5. Message Volume Sources (expected ranking, to be measured)

1. Map channel (keyframes, descriptors, submap deltas).
2. Target evidence and anti-entropy bursts after reconnection.
3. CBBA iterations.
4. Heartbeats with status, profiles and digests.
5. Strategy transfers (rare).
6. Protocol and meeting messages (rare, bursty).
