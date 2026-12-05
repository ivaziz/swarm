# Experimental Design

> **No results exist.** This file specifies how results will be produced. All hypotheses are [HYPOTHESIS].

## 1. Hypotheses

| ID | Hypothesis (alternative) | Primary metric | Comparison |
|---|---|---|---|
| H1 | Full system improves collective performance over fixed-strategy decentralised baselines, and improves across episodes | M-COLL (episode team return), learning-curve slope | Full vs. B1, B2, B3; AB1 |
| H2 | Regulated diversity (ADR) yields higher M-COLL than both suppressed and unregulated diversity | M-COLL, M-DIV | AB5 variants |
| H3 | Trust-gated, receiver-evaluated sharing outperforms no sharing and unconditional sharing, especially with a faulty peer | M-KTE, M-COLL, M-FPR | AB2, AB3 × faulty-peer factor |
| H4 | HAMP is non-inferior to always-meet on allocation efficiency at lower communication cost | M-TAE (non-inferiority), M-COMM (superiority) | AB4 |
| H5 | Emergent vocabulary reduces communication bytes without increasing decode errors beyond a margin | M-COMM (superiority), M-SEM/M-CREL (non-inferiority) | AB6 |
| H6 | Multi-agent verification with SPRT stopping improves precision at acceptable time cost | Precision/FPR (superiority), M-TTD (non-inferiority) | AB8 |
| H7 | Performance degrades gracefully under comm loss and robot failure | M-FRT, M-COLL ratio vs. nominal | Fault-injection sweep |

Non-inferiority margins (H4–H6) are fixed **before** running the main experiments, from pilot variability and team judgement of practical relevance, and are recorded in the pre-registration file (REPRODUCIBILITY §4).

## 2. Independent Variables (factors)

| Factor | Levels |
|---|---|
| System variant | Full; baselines B1–B6; ablations AB1–AB8 |
| Map layout | Grid-like urban; irregular urban; dense occlusion (procedurally generated, §3). Called "map family" before 2026-12-05; "family" now means only the data partition of the map generator (train, validation, test, pilot), owner decision D11 ([DECISION_LOG](../DECISION_LOG.md) entry 27). Only one layout generator exists in Phase 1; the other two are a task before Phase 10. |
| Map size | Small, medium (relative to sensing range) |
| Target count / decoys | {few, many} true targets × {low, high} decoy (look-alike) rate |
| Communication | Reliable; limited range; range + loss p_loss; scheduled partitions |
| Faults | None; one comm dropout of length L_drop; one permanent failure; faulty peer (corrupted evidence at rate p_fault) |
| Seeds | ≥ 30 per cell (§6), see STATISTICAL_ANALYSIS |

Not every combination is run. The main design crosses variant × map layout × communication. Faults and the faulty peer are separate focused studies.

## 3. Scenario Generation

- Procedurally generated urban maps (block grid with random street widths, parking lots, alleys, occluders) from a seeded generator. Train, validation, test and **pilot** map sets are disjoint, generated from disjoint seed ranges. Pilot protocols: [PILOT_PROTOCOLS](PILOT_PROTOCOLS.md).
- Vehicles are placed according to region-class distributions, with decoys sharing attributes (similar colour or plate prefix) to stress verification.
- Channel model: distance-dependent delivery probability with occlusion attenuation, plus scheduled partition events.

## 4. Protocol per Run

1. Load config and seed. Generate the map.
2. **Learning phase:** E_train episodes on training maps, with learning on.
3. **Evaluation phase:** E_test episodes on held-out maps, with learning *on* (online learning is part of the system) but starting from the end-of-training state. Episodes are logged.
4. Learning curves are taken from the learning phase. Final performance is taken from the evaluation phase.

**Control C0 (symmetry check):** identical seeds and start poses, no communication. D_k should remain ≈ 0 (INDEPENDENT_INTELLIGENCE §6).

## 5. Parameter Calibration Protocol (no invented constants)

1. **Requirements** set by the team, not tuned: α_err, β_err (verification error targets), mission budgets, task-priority ordering for RW-1, safety reserves.
2. **Scale normalisation:** reward term weights from pilot median magnitudes and rank-order-centroid weights (RW-5 … RW-7, HYBRID_REWARD_MODEL §9.1). Feature normalisation constants from pilot min–max.
3. **Tuned parameters:** a small grid or random search on *validation* maps only, with a fixed tuning budget **equal for every variant and baseline**, to avoid giving the full system an unfair tuning advantage [Henderson2018].
4. **Calibrated models:** perception likelihoods and failure likelihood tables from dedicated calibration runs that are disjoint from evaluation runs.
5. **Sensitivity analysis:** key parameters varied ±50 % (or one grid step) around the chosen value. Results are reported.
6. All chosen values are frozen in a versioned config before test-set evaluation.

## 6. Sample Size

The number of seeds per cell is chosen by a power analysis on pilot effect sizes and variances (STATISTICAL_ANALYSIS §2), with a minimum of 30 independent seeds per cell. If the pilot variance implies more, the larger number is used.

## 7. Threats to Validity

| Threat | Mitigation |
|---|---|
| Simulator bias (sim-to-real) | Stated limitation. ROS 2/Gazebo replication of key results (Phase 11). |
| Tuning asymmetry | Equal tuning budgets (§5.3) |
| Seed sensitivity | ≥ 30 seeds, CIs, reporting of variance [Henderson2018] |
| Multiple comparisons | Holm correction [Holm1979] |
| Metric gaming by design | Metrics computed by M25 from ground truth, isolated from decision modules |
| Implementation bugs masquerading as effects | Unit, property and integration tests (TESTING_STRATEGY). Ablation sanity checks (removing a module should not *improve* everything). |
