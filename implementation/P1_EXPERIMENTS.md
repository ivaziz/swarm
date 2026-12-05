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

## P-6: Robot-level vs team-level guarantee check (synthetic pilot, 2026-12-05)

**Protocol:** [PILOT_PROTOCOLS §P-6](../experiments/PILOT_PROTOCOLS.md#p-6-robot-level-vs-team-level-guarantee-check-synthetic). **Code:** `code/src/swarmsim/pilot_p6.py`; tests `code/tests/validation/test_pilot_p6.py`. **Raw results:** `code/results/P6.json`, regenerated byte for byte by `python -m swarmsim.pilot_p6 --seed 1 --out results/P6.json` (CPython 3.14.0, research lock; SHA-256 `5ad75bce…893830f67`). Run time: about 20 s.

| Item | Value |
|---|---|
| Hypotheses | H-P6a (the Λ computation reproduces the bound under assumptions (i)–(iv)), H-P6b (each violation exceeds e^{−A} and stays within its predicted bound), H-P6c (with temporal decay the rate grows with the horizon) |
| Model | Z ~ N(−θ, 2θ) under H0, so E_0[e^Z] = 1; θ ∈ {0.1, 0.5, 2}; N = 3; the four (α_err, β_err) rows of the protocol |
| Analytic checks | A^SPRT, e^{−A}, α_W and all 16 replicate counts R_MC (first and stable n) equal the protocol's tables; the S4 exponents r* = 0.900 and 0.598 at θ = 0.5 equal its 0.90 and 0.60 (tests; an independent tester recomputed them by quadrature) |
| Replicates | R = 4 · R_MC (the protocol allows a larger R; the pass rule is unchanged): 11,788 / 2,352 / 2,272 / 1,108 decoys per robot-level case and 3,924 / 736 / 712 / 344 per team case. An unflagged negative-control setting is re-run at 64 · R_MC, the protocol's remedy ("increase R_MC"); the re-run is stored in the results |
| K_max | Doubled from 100 until the rate changed by at most its Monte-Carlo standard error ("at most" rather than the protocol's "less than", so that a rate of 0 stops), capped at 12,800: 200–800 items, except S4 with ω_low = 0.5 at θ = 0.1 (E_0[W] ≥ 0, rate 1.0 at 6,400–12,800 items, as predicted; the cap binds only there) |
| Stress settings | c ∈ {1.5, 2, 3} (S1, the negative control); k_dup = 2 with ρ_c ∈ {0.5, 1} (S2; ρ_c = 1 gives the same weight as S1 with c = 2); a_AR ∈ {0.3, 0.6} (S3); ω_low ∈ {0.8, 0.5} (S4); cut-off 0 (S5); τ = 20 items (S6). Pilot sweep values chosen to make each violation visible, not model parameters |
| T-noBonf | Per-robot threshold from α_err instead of α_err/N; the β share β_err/N is kept, as the protocol changes only α |
| Measurements | Rates with Clopper–Pearson 95 % intervals; the overshoot Λ − A at crossing (mean and deciles, in the results file); S6 rate per K_max |
| Decision rule | One-sided exact binomial direction rule at a = 0.05: a rate fails bound b iff its one-sided Clopper–Pearson lower bound exceeds b |

**Nominal cases, team cases and the negative control** (rates; "exceeds" = fails the bound under the direction rule):

| α_err, β_err | θ | e^{−A} | N0 | N1 | N2 | T-ind (α_W) | T-shared | S1 c = 1.5 / 2 / 3 | T-noBonf vs α_err |
|---|---|---|---|---|---|---|---|---|---|
| 0.01, 0.1 | 0.1 | 0.0034 | 0.0030 | 0.0028 | 0.0000 | 0.0082 (0.0103) | 0.0023 | 0.0159 / 0.0459 / 0.1121 | 0.0222 vs 0.01 exceeds |
| 0.01, 0.1 | 0.5 | 0.0034 | 0.0011 | 0.0011 | 0.0002 | 0.0041 (0.0103) | 0.0018 | 0.0137 / 0.0334 / 0.0847 | 0.0158 vs 0.01 exceeds |
| 0.01, 0.1 | 2.0 | 0.0034 | 0.0006 | 0.0006 | 0.0001 | 0.0028 (0.0103) | 0.0008 | 0.0081 / 0.0219 / 0.0428 | 0.0092 vs 0.01 |
| 0.05, 0.1 | 0.1 | 0.0172 | 0.0157 | 0.0153 | 0.0009 | 0.0353 (0.0517) | 0.0177 | 0.0497 / 0.1042 / 0.2092 | 0.0883 vs 0.05 exceeds |
| 0.05, 0.1 | 0.5 | 0.0172 | 0.0106 | 0.0102 | 0.0004 | 0.0367 (0.0517) | 0.0068 | 0.0434 / 0.0693 / 0.1429 | 0.1005 vs 0.05 exceeds |
| 0.05, 0.1 | 2.0 | 0.0172 | 0.0064 | 0.0060 | 0.0013 | 0.0190 (0.0517) | 0.0068 | 0.0238 / 0.0446 / 0.0757 | 0.0394 vs 0.05 |
| 0.05, 0.2 | 0.1 | 0.0179 | 0.0114 | 0.0114 | 0.0022 | 0.0309 (0.0536) | 0.0225 | 0.0555 / 0.0982 / 0.1981 | 0.1292 vs 0.05 exceeds |
| 0.05, 0.2 | 0.5 | 0.0179 | 0.0079 | 0.0075 | 0.0026 | 0.0211 (0.0536) | 0.0112 | 0.0352 / 0.0682 / 0.1435 | 0.0787 vs 0.05 exceeds |
| 0.05, 0.2 | 2.0 | 0.0179 | 0.0031 | 0.0031 | 0.0009 | 0.0126 (0.0536) | 0.0042 | 0.0242 / 0.0365 / 0.0704 | 0.0660 vs 0.05 exceeds |
| 0.1, 0.1 | 0.1 | 0.0345 | 0.0325 | 0.0316 | 0.0054 | 0.0640 (0.1034) | 0.0203 | 0.0785 / 0.1606 / 0.2798 | 0.2238 vs 0.1 exceeds |
| 0.1, 0.1 | 0.5 | 0.0345 | 0.0253 | 0.0244 | 0.0018 | 0.0640 (0.1034) | 0.0233 | 0.0758 / 0.0948 / 0.1913 | 0.1977 vs 0.1 exceeds |
| 0.1, 0.1 | 2.0 | 0.0345 | 0.0117 | 0.0117 | 0.0027 | 0.0262 (0.1034) | 0.0145 | 0.0325 (not flagged) / 0.0605 / 0.0857 | 0.1017 vs 0.1 |

**Stress cases and temporal decay** (no stress case failed its predicted bound e^{−r*A} anywhere):

| α_err, β_err | θ | Stress cases exceeding e^{−A} (flagged) | Stress cases not flagged: rate vs predicted bound | S6 rate at K = 100 / 400 / 1600 / 6400 / 25600 (trend p) | S6 at the mission horizon (18 items) vs without decay |
|---|---|---|---|---|---|
| 0.01, 0.1 | 0.1 | 10 of 10 | none | 0.0000 / 0.0000 / 0.0000 / 0.0000 / 0.0008 (p = 1.1e-05) | 0.0000 vs 0.0000 |
| 0.01, 0.1 | 0.5 | 9 of 10 | S4 w_low=0.8: 0.0037 vs 0.0061 | 0.0003 / 0.0006 / 0.0011 / 0.0021 / 0.0055 (p = 1.62e-21) | 0.0002 vs 0.0016 |
| 0.01, 0.1 | 2.0 | 8 of 10 | S4 w_low=0.5: 0.0021 vs 0.0058; S4 w_low=0.8: 0.0017 vs 0.0039 | 0.0009 / 0.0012 / 0.0008 / 0.0014 / 0.0009 (p = 0.429) | 0.0008 vs 0.0012 |
| 0.05, 0.1 | 0.1 | 10 of 10 | none | 0.0000 / 0.0026 / 0.0098 / 0.0353 / 0.1241 (p = 4.24e-124) | 0.0009 vs 0.0013 |
| 0.05, 0.1 | 0.5 | 9 of 10 | S4 w_low=0.8: 0.0094 vs 0.0259 | 0.0043 / 0.0081 / 0.0111 / 0.0213 / 0.0629 (p = 1.33e-43) | 0.0034 vs 0.0098 |
| 0.05, 0.1 | 2.0 | 6 of 10 | S2 k=2 rho=0.5: 0.0166 vs 0.0667; S3 a=0.3: 0.0208 vs 0.1123; S4 w_low=0.5: 0.0072 vs 0.0249; S4 w_low=0.8: 0.0072 vs 0.0188 | 0.0072 / 0.0085 / 0.0047 / 0.0047 / 0.0021 (p = 0.998) | 0.0089 vs 0.0051 |
| 0.05, 0.2 | 0.1 | 10 of 10 | none | 0.0009 / 0.0018 / 0.0097 / 0.0423 / 0.1408 (p = 2.15e-137) | 0.0000 vs 0.0004 |
| 0.05, 0.2 | 0.5 | 9 of 10 | S4 w_low=0.8: 0.0185 vs 0.0267 | 0.0088 / 0.0092 / 0.0092 / 0.0180 / 0.0541 (p = 3.39e-27) | 0.0066 vs 0.0101 |
| 0.05, 0.2 | 2.0 | 8 of 10 | S4 w_low=0.5: 0.0114 vs 0.0257; S4 w_low=0.8: 0.0088 vs 0.0195 | 0.0026 / 0.0057 / 0.0035 / 0.0066 / 0.0062 (p = 0.0441) | 0.0044 vs 0.0079 |
| 0.1, 0.1 | 0.1 | 10 of 10 | none | 0.0054 / 0.0153 / 0.0505 / 0.1706 / 0.5948 (p = 5.7e-310) | 0.0009 vs 0.0063 |
| 0.1, 0.1 | 0.5 | 9 of 10 | S4 w_low=0.8: 0.0352 vs 0.0483 | 0.0171 / 0.0162 / 0.0280 / 0.0487 / 0.1372 (p = 2.86e-40) | 0.0090 vs 0.0171 |
| 0.1, 0.1 | 2.0 | 5 of 10 | S1 c=1.5: 0.0325 vs 0.1059; S2 k=2 rho=0.5: 0.0262 vs 0.1059; S3 a=0.3: 0.0316 vs 0.1631; S4 w_low=0.5: 0.0135 vs 0.0467; S4 w_low=0.8: 0.0117 vs 0.0371 | 0.0081 / 0.0081 / 0.0126 / 0.0162 / 0.0135 (p = 0.032) | 0.0090 vs 0.0171 |

**Findings.**

1. **Nominal cases pass in all 12 cells** (N0, N1, N2, T-ind, T-shared). N1 never exceeds N0 on the same paths. T-ind stays below α_W, and T-shared stays near e^{−A}, so the union bound over proposers is loose by about N when the evidence is shared, as predicted.
2. **The negative control is flagged in 35 of 36 settings.** The exception is c = 1.5 at θ = 2 in the row (0.10, 0.10): 0.0325 at 4 · R_MC. The stored re-run at 64 · R_MC (17,728 decoys) gives 0.0354 [0.0327, 0.0382] against e^{−A} = 0.0345, so the true rate is about equal to the bound. Large θ produces a large overshoot (the bound has slack), and that slack absorbs a 1.5-fold miscalibration. A larger R cannot change this. The bound check therefore has power where θ is small, or where the miscalibration is at least twofold.
3. **No predicted bound e^{−r*A} was exceeded** anywhere (H-P6b, upper part). 17 of the 120 stress settings were not flagged against e^{−A}: the same overshoot slack at θ = 2, and the small S4 violation at ω_low = 0.8 (predicted rate only about 1.5 times e^{−A}). None of the 17 is significantly above e^{−A}, but 4 have point rates slightly above it. For those settings the lower part of H-P6b (the violation is visible) is not confirmed.
4. **S6 (temporal decay):** the rate increases with the horizon in 10 of 12 cells (trend p < 0.05, H-P6c). The two flat cells are at θ = 2. **Within the mission horizon** (18 evidence items, about the mean looks per decoy in Q3-E1), the decay rate is not significantly above e^{−A} in any cell.
5. **T-noBonf:** with the per-robot threshold taken from α_err instead of α_err/N, the team rate exceeds α_err in 9 of 12 cells (every cell at θ ≤ 0.5, and θ = 2 in the row (0.05, 0.20)). This confirms the Bonferroni share of MAV-3.

**Decision.** Read literally, the protocol's decision table gives two outcomes at once:
- *No nominal case failed.* So no defect of the Λ computation was found, and the stress signatures hold as upper bounds.
- *"The negative control is not flagged"* in one setting, and its rule is: increase R_MC or fix the harness, and P-4 and P8 stay blocked until the control is flagged. R_MC was increased (finding 2) and the control is still not flagged, because the true rate there equals the bound. So that rule cannot be met by more replicates in that setting. Under the protocol as written, **P-4 and P8 stay blocked** until the supervisor accepts one of two remedies, recorded as open question Q-P6:
  - restrict the control to the settings where it has power (small θ, or c ≥ 2), or
  - add a direct calibration test.

This affects Phase 4 and Phase 8, not Phase 1.

S6 does not grow materially within the mission horizon, so the MAV-7 claim stays restricted to static properties, as stated [PROPOSED].

**Limitation.** The protocol's H-P6a concerns "the code that will compute Λ in P8", which is module M21. M21 does not exist yet, so this pilot computes Λ as the MAV-7 sum inside the harness. In P8, M21's own Λ function replaces that line and the pilot is re-run as M21's property test (TESTING_STRATEGY §3.1, property area). The results above therefore validate the harness and the theoretical predictions, not M21.
