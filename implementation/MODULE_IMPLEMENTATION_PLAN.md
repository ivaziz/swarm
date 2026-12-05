# Module Implementation Plan

Maps the 25 modules ([MODULE_SPECIFICATIONS](../architecture/MODULE_SPECIFICATIONS.md)) to phases, sub-teams, implementation order and the minimal-viable versus extended version.

| Module | Phase | Sub-team | Minimal-viable first | Extension later | Key tests |
|---|---|---|---|---|---|
| M01 Perception | 1 (emulated), 8 (calibration), 11 (real) | Swarm (+ perception) | Emulated stage scores from GT with noise | Real detector + OCR | Likelihood calibration |
| M02 C-SLAM | 3 (emulator), 11 (framework) | SLAM | Emulator | Swarm-SLAM integration | Transform-uncertainty tests |
| M03 Global Mapping | 3 | SLAM | CS-2 fusion, frontiers | — | Fusion without double counting |
| M04 State Estimation | 1 | SLAM | GT + noise | Real filters | — |
| M05 Core | 2 | Swarm | Orchestration + invariants | — | Invariant properties |
| M06 Reward | 4 | Swarm | Fixed α_i | RW-4 rule; Shapley analysis | Reward-term unit tests |
| M07 Diversity | 4 | Swarm | Fixed band + BD-4 | BD-3 adaptive target | Known-distribution JS tests |
| M08 Bandit | 4 | Swarm | Factored discounted LinUCB | Thompson sampling; product bandit | Synthetic regret sanity |
| M09 RL | 4 | Swarm | Linear SMDP-SARSA | Actor-critic; per-strategy weights | Synthetic MDP sanity |
| M10 AKS | 5 | Swarm | KS-1/KS-3 with fixed κ_type | Learned κ_type (KS-2) | Budget compliance |
| M11 Trust | 5 | Swarm | TR-1/TR-2/TR-5 | Geometric-mean variant | Faulty-peer test |
| M12 Negotiation | 5 | Swarm | PROPOSE/ACCEPT/OBJECT, R_max | COUNTER refinement | Termination tests |
| M13 Consensus | 5 | Swarm | NC-1 + DECIDE | — | Partition safety property |
| M14 Meetings | 5 | Swarm | ℱ^safe + fixed threshold | Learned trigger (MP-1) | Storm prevention |
| M15 Memory | 7 | Swarm | Episodic priorities + S1/S2 | S3 relations | Eviction/compression tests |
| M16 Reconciliation | 7 | Swarm | CRDT + evidence/spatial resolvers | All 6 classes + escalation | Convergence properties |
| M17 EC | 6 | Swarm | Place-reference meanings only | Full meaning catalogue | Safety-type exclusion |
| M18 Language | 6 | Swarm | Versions + promotion (VM-1) | VM-2, adaptive sync | Historical decoding |
| M19 Comm reliability | 5 | Swarm | ACK + q̂ + fixed profile | Echo; MOAC | Loss-model tests |
| M20 Transfer | 7 | Swarm | g2/g4 transfer + HAE gates H1–H4 | H6 trial; g1/g3 | Faulty-strategy rejection |
| M21 Verification | 5 (minimal: MAV-1, MAV-7 and the leave-one-out Λ^{−j} needed by TR-7 and KR), 8 (full) | Swarm | MAV-1/3/6/7 | Calibration refinements | Reliability diagrams |
| M22 Allocation | 3 | Swarm | CBBA L_b = 1, analytic bids | Learned bids (P4) | Conflict-freedom property |
| M23 Motion | 3 | SLAM / Swarm | Grid A* with risk cost | Nav2 in P11 | Path validity |
| M24 Failure | 8 | Swarm | φ-accrual + fixed tables | Calibrated FR-2 | Fault injection |
| M25 Monitoring | 1 onward | Both | Logging + core metrics | Full metric suite | Metric unit tests |

**Order principle:** build minimal-viable versions end-to-end first (a walking skeleton by the end of Phase 5), then add extensions only if time allows and pilots justify them.
