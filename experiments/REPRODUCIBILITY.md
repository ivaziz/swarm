# Reproducibility

## 1. Determinism

- Every stochastic element (map generation, target placement, sensor noise, channel loss, failure injection, robot seeds ζ_i, learner exploration) draws from a named, seeded random stream derived from one master seed per run.
- Event ordering in the simulator is deterministic given the seed, with a fixed tie-break rule.
- A run is identified by (code commit, config hash, master seed, dependency lock-file hash, container image digest). The last two make the numerical environment part of the identity, because bit-identical logs are claimed only on the reference container ([ENVIRONMENT_PLAN](../implementation/ENVIRONMENT_PLAN.md)) [PROPOSED].

## 2. Configuration

- One versioned configuration file per experiment, containing every parameter in NOTATION §14 plus the scenario factors.
- Configs are frozen before test evaluation (EXPERIMENTAL_DESIGN §5.6). Changes after freezing need a new config version and a decision-log entry.

## 3. Artefacts Released per Experiment

| Artefact | Content |
|---|---|
| Config + seeds | Exact parameter values; the list of master seeds |
| Raw logs | M25 logs (compressed) |
| Metric tables | Per-run metric values (CSV) |
| Analysis notebooks/scripts | Produce every figure and table from metric tables (written in Phase 10) |
| Environment spec | OS, Python version, locked dependency versions, container image |
| Calibration data | Perception likelihood tables, failure likelihood tables |

## 4. Pre-registration (internal)

Before the main experiments, the team commits a `PREREGISTRATION` document to the repository (Phase 10 deliverable). It contains the hypotheses, primary metrics, non-inferiority margins, sample sizes from the power analysis, and the analysis plan. Deviations are reported.

## 5. Independent Re-run Check

A team member not involved in implementation re-runs a 10 % random subset of runs from the released artefacts and confirms identical metric values. For the deterministic simulator on the reference container (same build and platform), identical means bit-identical.
