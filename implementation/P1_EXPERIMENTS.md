# Phase 1 Engineering Experiments

Decisions taken from these experiments are recorded in [P1_ENGINEERING_DECISIONS](P1_ENGINEERING_DECISIONS.md) §Q-SIM3 and §Q-SIM4 and in DECISION_LOG 26.

The experiment code is `code/src/swarmsim/experiments.py`. The raw results are in `code/results/*.json`; they can be regenerated with the commands given in that module. These are **engineering** experiments on ENG-0 parameters. They are not evaluation results, and they used neither the test map family nor any tuning on evaluation data.

## Q3-E1: B1 detection as a function of stage-score separation

| Item | Content |
|---|---|
| Hypothesis | H₀: with the ENG-0 parameters, B1's single-detection rule (Λ ≥ A^SPRT) can confirm real targets. H₁: per-detection information v²S is too small for confirmation, both because S is small and because B1 sees targets at low view quality v. |
| Independent variable | Separation scale κ ∈ {1, 1.5, 1.75, 2, 2.5, 3}, applied as μ_real ← μ_decoy + κ·(μ_real − μ_decoy); S grows as κ²·2.64 |
| Controlled | Everything else in `engineering_v0.toml`. A^SPRT = ln 58 is fixed and never changed. p_stage and c_LLR are re-calibrated for each κ by CAL-PSTAGE-1 / CAL-CLLR-1 on the calibration stream. |
| Data | Validation map family, maps 1–25, run seeds 1–25 (run seed = map index). 25 runs per κ, 150 runs in total, T_end = 300 s. |
| Sample size | 100 real targets and 100 decoys per κ. A 95 % Clopper–Pearson interval at p ≈ 0.5 then has half-width ≤ 0.1. With 0 events among 100 decoys the upper bound is 0.036. |
| Metrics | Per detection: crossing rate of A, by class and by quartile of the true view quality v. Per target: detected, confirmed, median time to confirmation. Per decoy: false confirmation, mean number of detections. Analytic single-detection crossing probability Φ((v²S/2 − A)/(v√S)). |
| Statistics | Clopper–Pearson 95 % intervals (`experiments.clopper_pearson`, checked against SciPy's exact interval) |
| Failures or excluded runs | None. All 150 runs completed, and none was discarded. |

**Results (2026-11-28):**

| κ | S | c_LLR | analytic P(cross \| real, v = 1) | P(confirm) [95 % CI] | targets detected | false confirmations [95 % CI] |
|---|---|---|---|---|---|---|
| 1.0 | 2.64 | 0.977 | 0.046 | 0.00 [0.00, 0.04] | 92/100 | 0/100 [0, 0.036] |
| 1.5 | 5.94 | 0.975 | 0.327 | 0.03 [0.01, 0.09] | 92/100 | 0/100 [0, 0.036] |
| 1.75 | 8.09 | 0.970 | 0.497 | 0.08 [0.04, 0.15] | 92/100 | 0/100 [0, 0.036] |
| 2.0 | 10.56 | 0.964 | 0.646 | 0.14 [0.08, 0.22] | 92/100 | 0/100 [0, 0.036] |
| 2.5 | 16.50 | 0.948 | 0.849 | 0.37 [0.28, 0.47] | 92/100 | 0/100 [0, 0.036] |
| 3.0 | 23.76 | 0.929 | 0.946 | 0.57 [0.47, 0.67] | 92/100 | 0/100 [0, 0.036] |

**View quality of B1's detections of real targets (all κ):**

| v range | Detections |
|---|---|
| [0, 0.25) | 755 |
| [0.25, 0.5) | 730 |
| [0.5, 0.75) | 172 |
| [0.75, 1] | 16 |

So 89 % of detections have v < 0.5. In every quartile the empirical crossing rate lies below the analytic rate at the quartile's upper v. For κ = 2, for example, quartile [0.5, 0.75) gives 13/172 = 0.076 against an analytic 0.327 at v = 0.75.

On average a decoy is detected 17.5 times. The union bound n·e^{−A} = 0.30 per decoy is loose; the observed rate was 0/100.

**Conclusion:** H₁ is supported. Two causes act together:
1. **S = 2.64 < 2A ≈ 8.1.** Even at v = 1 a single detection crosses A with probability 0.046.
2. **B1's trajectories give low view quality.** Frontier exploration never approaches a target, so v²S stays small even when S grows.

Detection power rises monotonically with κ, while false confirmations stay at 0/100 for every κ.

**Limitations:**
- One emulator family (P3) is used, with ENG-0 values.
- 100 decoys can only bound the false-confirmation rate below 0.036. The MAV-8 acceptance test of P8 needs the pre-registered n_dec.
- B1's repeated single-detection tests carry no per-hypothesis error guarantee: Ville's bound concerns one accumulated statistic, not repeated fresh tests.

## Q4-E1: Is the uniform-viewpoint calibration valid for the viewpoints robots see?

| Item | Content |
|---|---|
| Hypothesis | H₀: p_stage calibrated on uniformly sampled viewpoints (CAL-PSTAGE-1) is calibrated on B1 trajectory detections. The alternative to compare against is a p_stage fitted on trajectory detections. |
| Data | Pilot map family, maps and seeds 1–40, T_end = 300 s. Seeds 1–20 form the fit half (2,612 detections), seeds 21–40 the evaluation half (2,574 detections). Labels come from ground truth (M25, offline). |
| Conditions | κ = 1 (ENG-0) and κ = 2 |
| Metrics | Mean log-loss and the reliability statistic (Hosmer–Lemeshow type, χ² with one degree of freedom per non-empty bin) on the evaluation half. Both models use the same prior, the class frequency of the fit half (0.494). |
| Failures | None |

**Results:**

| κ | Model | Bins | c_LLR | Log-loss | Reliability χ² (dof) | p |
|---|---|---|---|---|---|---|
| 1 | uniform (CAL-PSTAGE-1) | 14 | 0.977 | **0.6648** | 6.6 (10) | **0.77** |
| 1 | trajectory fit | 11 | 0.962 | 0.6731 | 24.9 (10) | **0.0055** |
| 2 | uniform | 14 | 0.964 | **0.5924** | 8.7 (10) | 0.56 |
| 2 | trajectory fit | 11 | 0.956 | 0.6014 | 9.8 (10) | 0.46 |

The trajectory fit leaves 95 evaluation detections in uncalibrated bins; the uniform calibration leaves 14.

**Conclusion:** H₀ is not rejected (p = 0.77 and 0.56). The uniform calibration has lower log-loss at both κ and covers more viewpoint bins. The trajectory fit concentrates its data in few bins and fails the reliability test at κ = 1.

**Limitation:** in the emulator, scores depend on the viewpoint only through v(r, b), which the bins resolve. A real perception pipeline may depend on factors the bins do not resolve, such as lighting or target orientation. The comparison must be repeated with real calibration data (P8).
