# Hybrid Collaborative SLAM Integration

**Decision:** D15 · **Status:** [ESTABLISHED] C-SLAM methods [Lajoie2022; Lajoie2020; Tian2022; Lajoie2024]; [PROPOSED] integration design.

## 1. Purpose

The three robots logically build one shared global map. Each robot contributes, receives updates, keeps local updates during disconnection, uses the latest available map, and synchronises after reconnection. This file defines how C-SLAM *integrates* with the intelligence architecture. Inventing a new SLAM algorithm is out of scope.

## 2. Separation of Concerns

| Shared map (this file) | Shared Team Knowledge Repository ([PRIVATE_SHARED_KNOWLEDGE](PRIVATE_SHARED_KNOWLEDGE.md)) |
|---|---|
| Pose graph, keyframes/scans, per-robot submaps, fused occupancy | Evidence, targets, decisions, status, lexicon |
| Synchronised over the map channel | Synchronised over the knowledge channel |
| Owned by the SLAM subsystem (SLAM sub-team) | Owned by the intelligence subsystem |
| Interface: `IMapProvider` ([SOFTWARE_INTERFACES](../implementation/SOFTWARE_INTERFACES.md)) | Interface: `IKnowledgeStore` |

## 3. Coordinate Frames

- Each robot estimates its pose x_{i,t} in its own odometry frame F_i.
- A common world frame F_W is anchored by the **known deployment area**. The approximate initial relative poses give a prior on T^{Wi} with covariance Σ_{Wi}^0.
- Inter-robot loop closures (place recognition plus geometric verification) refine T^{ij}. T^{ij} uncertainty is exposed to the intelligence layer because it drives context compatibility (TR-4) and spatial conflict tests (KR §3).

## 4. Estimation

The pose-graph objective, in standard least-squares form with a robust kernel ϱ for outlier resilience:

min_{x} Σ_{odom} ‖r_odom‖²_{Σ} + Σ_{intra-LC} ϱ(‖r_LC‖_{Σ}) + Σ_{inter-LC} ϱ(‖r_ILC‖_{Σ})        (CS-1)

The solver and the outlier-rejection strategy belong to the selected C-SLAM framework. Our design depends only on what the framework exposes: poses, their covariances, and inter-robot transforms.

## 5. Map Fusion without Double Counting

Occupancy log-odds from *independent* measurements add. To avoid counting the same scan twice when maps are relayed, the fused map is computed from **per-robot submaps of raw contributions**, never from other robots' fused maps:

L_W(c) = clip( L_0 + Σ_{i∈𝒩} ω_{fi}^{map}(c) · [ L_i^{sub}(T^{iW} c) − L_0 ],  L_min,  L_max )                                   (CS-2)

This is the same principle as unique evidence ids in AMAV/ADKR. Each L_i^sub is also clamped to [L_min, L_max] in its own update, so that a saturated submap cannot dominate the fused sum [A19 #13]. [PROPOSED] f is the fusing robot, which computes its own fused view from the replicated submaps. ω_{fi}^{map}(c) ∈ [0,1] is f's TR-5 acceptance weight for robot i's submap in the map context class, with C^ctx evaluated from the transform uncertainty at cell c (TR-4); for f's own submap the transform term is the identity, so ω_{ff}^{map} = T_ff^{map} · Q^ev · conf. The clamp [L_min, L_max] is the usual occupancy-grid clamping that keeps cells revisable after a change; L_min and L_max are calibrated on simulated runs with moved obstacles, choosing the tightest bounds that keep the occupancy error of static cells at the unclamped level. Justification: TR-6 states that map log-odds are ω-weighted, so CS-2 must contain ω, and unclamped sums of three submaps saturate and stop responding to new measurements. Because each robot uses its own ω, fused views may differ slightly between robots. Only submaps are replicated, never fused views, so this does not create double counting.

## 6. Anchoring Knowledge to the Map (consistency under loop closure)

Spatial knowledge items (target evidence, region annotations, place-reference words) store their position as an **anchor**: (robot id, pose-node id, relative observation, covariance). The world position is *derived* through the current pose graph:

p_W(e) = T^{Wi}(x_node) ⊕ o_rel(e)                                               (CS-3)

When a loop closure moves pose nodes, every derived position moves consistently. No reconciliation is needed for map-induced shifts. Place-reference words whose polygons change trigger vocabulary *modification* (VOCABULARY_MANAGEMENT §4).

## 7. Communication Failures

- **Disconnected:** each robot continues SLAM in its own frame, with its last known T^{ij}. Its submap grows locally.
- **Reconnected:** keyframe/descriptor exchange, then inter-robot loop-closure search, then pose-graph update, then fused-map refresh. Sparse exchange (as in Swarm-SLAM [Lajoie2024]) limits bandwidth.
- The intelligence layer always reads the *latest available* fused map through `IMapProvider`, along with its version and uncertainty.

## 8. Framework Selection Criteria (ROS 2 phase)

| Criterion | Swarm-SLAM [Lajoie2024] | Kimera-Multi [Tian2022] | DOOR-SLAM [Lajoie2020] |
|---|---|---|---|
| Fully decentralised | Yes (stated) | Yes (stated, distributed) | Yes (stated, peer-to-peer) |
| Intermittent comms | Designed for it (stated) | — to check | Online, distributed (stated) |
| Demonstrated with 3 robots | Yes (stated, ad-hoc network) | — to check | — to check |
| Open source | Yes (stated) | — to check | Yes (stated) |
| ROS 2 support, sensor match, compute load, licence, maintenance | **To be verified with the SLAM sub-team in Phase 3** | same | same |

**Status checked 2026-11-22** ([ROS2_GAZEBO_MIGRATION](../implementation/ROS2_GAZEBO_MIGRATION.md)):
- Swarm-SLAM (MIT licence, last repository update 2025-04-10) documents only ROS 2 Foxy, which is end-of-life. A port to the chosen distribution is required, with a gate at P11.4; the C-SLAM emulator is the fallback.
- Kimera-Multi and DOOR-SLAM are ROS 1 only.

Preliminary preference: **Swarm-SLAM**, conditional on the port and on the remaining rows. This is a [SUPERVISOR] / team decision item.

## 9. Simulation Phase: C-SLAM Emulator

To decouple learning research from SLAM engineering, Phases 1–10 use an emulator behind the same interface:
- poses = ground truth + odometry drift (random walk with calibrated noise);
- inter-robot loop closures generated when trajectories overlap within range and communication is available, with noisy transforms;
- per-robot submaps from simulated range sensors, fused by CS-2.

The 1.0 emulator generates inter-robot closures only, so the intra-LC sum of CS-1 is empty and a robot's own drift is corrected only through its peers ([SOFTWARE_INTERFACES](../implementation/SOFTWARE_INTERFACES.md) §1.1, closure rule 6; R5-36) [PROPOSED].

Every intelligence-layer quantity that depends on SLAM uncertainty (TR-4, KR spatial test) receives realistic, nonzero uncertainty.

## 10. Computational Cost

Owned by the SLAM framework. Intelligence-layer overhead: O(updated nodes) re-derivations under CS-3.

## 11. Limitations

Emulator results do not establish real C-SLAM performance. The migration plan addresses this ([ROS2_GAZEBO_MIGRATION](../implementation/ROS2_GAZEBO_MIGRATION.md)).

## 12. Validation

M-MAPC (map consistency vs. ground truth, and inter-robot disagreement), M-COV, and the reconnection time-to-consistent-map in the fault-injection study.
