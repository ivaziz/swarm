# Technology Stack (Recommendation)

> This file recommends *kinds* of tools. The verified dependency inventory, versions, Python version choice, pinning, determinism and CI plan are in [ENVIRONMENT_PLAN](ENVIRONMENT_PLAN.md) (checked 2026-11-22). Versions must be re-confirmed at the start of each phase.

## 1. Phases 1–10: Python Research Simulator

| Need | Recommendation [PROPOSED] | Reason |
|---|---|---|
| Language | CPython 3.14 (patch pinned), with 3.12 as the tested floor of the robot-side package | ENVIRONMENT_PLAN §3: full dependency coverage, support to 2030-10, matches the system Python of both candidate ROS 2 LTS distributions |
| Numerics | NumPy, SciPy | Linear algebra (LinUCB, Cholesky solves), `log_ndtr` for FR-1, statistics |
| Simulator | **Custom deterministic 2-D grid simulator** | Full control of determinism, channel model and ground truth. Lightweight enough for ≥30 seeds × many variants. Predecessor `simulation/` gives structural ideas. |
| Ray casting | Vectorised NumPy; Numba only if profiling demands | Information-gain features dominate compute |
| Data model / schemas | Standard-library frozen dataclasses with explicit range checks | Typed messages (D17) without an extra dependency |
| Serialisation | msgpack | Realistic byte counts for M-COMM |
| Config | TOML read with stdlib `tomllib`; SHA-256 config hash | Reproducibility without an extra dependency |
| Testing | pytest; Hypothesis (property-based testing); threadpoolctl for the BLAS thread check | CRDT/protocol properties; determinism |
| Analysis | SciPy.stats (tests, bootstrap, Kaplan–Meier, log-rank, Clopper–Pearson via the Beta quantile), statsmodels (Holm, ANOVA), pandas | Statistical plan |
| Plots | matplotlib | Figures |
| Experiment orchestration | Simple seed × config job runner on stdlib `concurrent.futures` (one process per run) | Many independent runs; no threads inside a run (determinism) |
| Environment | `venv` + pip-tools hash-locked pins | ENVIRONMENT_PLAN §4 |
| Version control | git with tagged configs | Reproducibility |
| Container | Linux image from the official CPython image of the pinned version, referenced by digest, with the locked dependencies | Re-run check; reference platform for bit-identity |

**Explicitly not needed:** deep-learning frameworks (GC-6), since all learners are linear or tabular.

## 2. Phase 11: ROS 2 / Gazebo

| Need | Recommendation | Notes |
|---|---|---|
| Middleware | ROS 2, a current LTS distribution at Phase 11 start (Jazzy Jalisco or newer LTS) | Confirm LTS status and support window when Phase 11 starts. The distribution fixes the system Python and NumPy/SciPy builds: see ENVIRONMENT_PLAN §2.6. |
| Simulator | Gazebo (the release paired with the chosen ROS 2 distribution) | Use the officially paired release |
| Navigation | Nav2 | Planner and controller replace M23 |
| C-SLAM | Swarm-SLAM (the only ROS 2 candidate, [Lajoie2024]; a port to the selected distribution is required). Fallback: the Phase 3 C-SLAM emulator behind `IMapProvider`. Kimera-Multi and DOOR-SLAM are ROS 1 only, so they are not ROS 2 options. | Selection criteria in COLLABORATIVE_SLAM §8 and status in ROS2_GAZEBO_MIGRATION §2.2, verified with the SLAM sub-team |
| Inter-robot comms | ROS 2 domain per robot, with one content-blind channel emulator per receiving robot (simulation only) for range, loss, delay and partitions | No central relay and no process that holds team knowledge (ROS2_GAZEBO_MIGRATION §4) |
| Perception | Detection model + plate OCR (selection deferred) | Likelihood recalibration needed (MAV §3) |

## 3. Development Hardware (minimum assumption)

A laptop-class machine is sufficient for development. Parallel experiment runs benefit from a multi-core workstation or a university cluster (to be requested in Phase 9).
