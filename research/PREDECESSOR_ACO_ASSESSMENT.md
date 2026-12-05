# Predecessor (ACO) Project Assessment

> **Purpose.** Record what exists in the team's previous project `~/Desktop/swarm_car_search/`, what is **excluded** because it depends on Ant Colony Optimisation (GC-1), and which **ideas or interface patterns** may be reused. No code is carried over. Reuse is conceptual and is re-specified in this repository.

## 1. Inventory (as inspected on 2026-11-18)

| Area | Paths | Size (approx. lines) |
|---|---|---|
| Swarm coordination | `swarm/core/{robot_agent, swarm_coordinator, swarm_state}.py` | ≈1,030 |
| ACO engine | `swarm/aco/{aco_engine, task_scorer, aco_config}.py` | — |
| Pheromone fields | `swarm/pheromone/{pheromone_map, pheromone_updater, evaporation_model, target_probability_map}.py` | — |
| Failure handling | `swarm/failure_handling/{failure_detector, recovery_manager}.py` | ≈385 |
| Perception | `perception/{vehicle_detector, plate_recognizer, appearance_verifier, temporal_tracker, matching_engine}.py` | ≈915 |
| Interfaces | `interfaces/{slam_interface, perception_interface, server_interface}.py` | ≈245 |
| SLAM providers | `slam_providers/{base_slam_provider, mock_slam_provider}.py` | ≈230 |
| Simulation | `simulation/{environment, sim_robot, sim_comm, scenarios, obstacle_generator}.py` | ≈780 |
| Evaluation | `evaluation/{metrics_collector, baselines, ai_benchmarks}.py` | ≈680 |
| Docs | `docs/*.md` (≈20 files), incl. `aco_algorithm.md`, `thesis_chapter_swarm.md` | — |
| Config | `configs/{default_config, aco_params, simulation_config}.yaml` | — |

## 2. Excluded (ACO-dependent) — must not enter the new design

| Component | Why excluded |
|---|---|
| `swarm/aco/*`, `configs/aco_params.yaml`, `docs/aco_algorithm.md` | Core ACO |
| `swarm/pheromone/*` (tri-layer exploration/recruitment/avoidance fields with evaporation ρ) | Pheromone coordination. The new design must not reintroduce "decaying spatial fields that attract or repel robots" under another name. |
| Multi-objective task scorer Score = τ^α η^β P^γ G^δ / (C^ε Ω^ζ K^θ) | Built around pheromone terms τ, K. Its exponent weights were set by hand. |
| Boltzmann softmax allocator in `swarm_coordinator.py` | Coupled to the ACO score. Allocation is now CBBA ([TASK_ALLOCATION](../algorithm/TASK_ALLOCATION.md)). |
| Avoidance-pheromone deposit in `recovery_manager.py` | Pheromone-based failure response |
| ACO parts of `docs/thesis_chapter_swarm.md`, `ALGORITHMS_AND_PARAMETERS.md` | Describe the ACO design |
| `evaluation/{baselines, metrics_collector, ai_benchmarks}.py` metric code | Mixes ACO-specific statistics. Only metric *definitions* are reconsidered (§3). |

**Hidden-dependence check.** The new design contains no state variable that (i) is spatially indexed, (ii) is deposited by robots as a side effect of movement or detection, and (iii) decays and biases other robots' goal choice. That combination is the signature of stigmergic pheromone coordination. Spatial information shared in the new design is *evidence-bearing knowledge* (map log-odds, target evidence) with provenance and confidence, integrated through trust and Bayesian fusion. It is never an artificial attraction/repulsion field. The audit in [CONSISTENCY_AUDIT](../reports/CONSISTENCY_AUDIT.md) repeats this check.

## 3. Reusable Ideas and Interface Patterns (conceptual reuse only)

| Idea | Origin | Reuse in new design |
|---|---|---|
| SLAM abstraction (`ISLAMProvider`, `SLAMState`, `Pose2D`, `OccupancyGrid2D`, `FrontierCluster`) | `interfaces/slam_interface.py` | Inspires the `IMapProvider` interface ([SOFTWARE_INTERFACES](../implementation/SOFTWARE_INTERFACES.md)), so the swarm and SLAM sub-teams can stay decoupled |
| Multi-stage perception (detector → plate recogniser → appearance verifier → temporal tracker) | `perception/` | Defines the per-observation likelihood model used by AMAV ([MULTI_AGENT_VERIFICATION](../mathematical_model/MULTI_AGENT_VERIFICATION.md) §3). The stages become sources of LLR. |
| Fuzzy plate matching (normalised Levenshtein similarity) | `perception/plate_recognizer.py` | One candidate observation feature. Its likelihood must be *calibrated*, not thresholded ad hoc. |
| Heartbeat / stall / low-battery detection | `swarm/failure_handling/failure_detector.py` | Corroborating evidence features for the Bayesian failure classifier ([FAILURE_RECOVERY](../mathematical_model/FAILURE_RECOVERY.md)) |
| Simulated communication with range/loss | `simulation/sim_comm.py` | Requirements for the Phase-1 channel model |
| Coverage and time-to-detection metrics | `evaluation/metrics_collector.py` | Re-defined formally in [EVALUATION_METRICS](../experiments/EVALUATION_METRICS.md) |
| Sub-team interface contract (Swarm vs. SLAM) | `README.md` | Kept as an organisational principle |

## 4. Role of ACO in the New Project

ACO is used only as (a) related work and (b) the **predecessor baseline B5** in experiments, to show whether the new architecture improves on the team's earlier system ([BASELINE_COMPARISONS](../experiments/BASELINE_COMPARISONS.md)). Running B5 requires the predecessor code to be ported to the new simulator interface. That is optional, and the experiment plan treats B5 as *conditional* on that effort.
