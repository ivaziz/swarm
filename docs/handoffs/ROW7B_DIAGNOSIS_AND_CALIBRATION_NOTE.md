# Row 7b: diagnosis of B2 and B3, then L_free and L_occ calibration (change note)

ROLE3 wrote this note for row 7b of Phase 3 ([P3_BRIEFS](../../implementation/P3_BRIEFS.md) §10). It answers R5-108 and R5-114 of the [row 7a review](../qa/P3_ROW7A_INDEPENDENT_REVIEW_2026-12-10.md) and [DECISION_LOG](../../DECISION_LOG.md) 108 (c). It records what was run and what was measured. The commands and their output are in the hand-back.

## 1. What changed

- `code/configs/engineering_v0.toml`: `scenario.mapping.l_free` = −0.35 and `scenario.mapping.l_occ` = 0.05, class P, procedure `CAL-LTHR-1@train` (§3). After R5-125 option A, `l_occ` = 0.85 (§7.4). Their comment no longer calls the row 7a start values "B1's rule" (R5-114, §4).
- `code/tests/validation/row7b_harness.py`: the harness for both parts. It is not collected by pytest. It wraps the shipped B2 and B3 controllers and reads ground truth offline only.
- `code/tests/validation/test_row7b_map_thresholds.py`: the §1.4 selection rule on synthetic cases, and a check that the configured values are the rule applied to the calibration record.
- `cslam.py` is unchanged. Part 1 found no cause of the low coverage in M02 or M03 (§2.3). One defect found on the way is reported in §5.

## 2. Part 1: separating the causes (R5-108)

### 2.1 Set-up

- Pinned seeds 1, 2 and 3 on `train`/0, the row 7a list. One factor is changed at a time, in harness variants only. No shipped default changes.
- All Part 1 runs use the row 7a thresholds L_free = −0.4 and L_occ = 0.85 (variant token `row7a`). The calibrated values of §3 are therefore not mixed into the diagnosis.
- Factors:
  - **drift**: q_xy = q_θ = 0 (`drift0`) against the ENG-0 rates 1.25e-3. A split adds q_θ = 0 alone (`th0`).
  - **rigid submaps**: `anchored` keeps every scan with its keyframe node and offset. It re-renders the own submap at the current CS-1 node estimates whenever a re-solve moves an own node.
  - **stall rule**: `stalloff` disables both the closure of the cell and the replan.
- Metrics:
  - M-COV and M-MAPC (a) as `run.py` computes them.
  - Pose error: the distance between the logged `get_pose(W)` position and the ground-truth position at the same step. The table gives the largest final error over the three robots and the mean over all robot-steps.

### 2.2 Factor table

Each cell lists seeds 1 / 2 / 3. Idle is the share of robot-steps without a path. Stalls is the number of stall-rule firings.

| Baseline | Variant | M-COV | M-MAPC (a) | Final pose error, max over robots (m) | Mean pose error (m) | Idle | Stalls |
|---|---|---|---|---|---|---|---|
| B2 | row 7a as shipped | 0.566 / 0.371 / 0.169 | 0.789 / 0.737 / 0.820 | 4.67 / 5.02 / 2.41 | 1.17 / 1.22 / 0.83 | 0.23 / 0.43 / 0.67 | 15 / 9 / 14 |
| B2 | drift 0 | 1.000 / 1.000 / 0.987 | 1.000 / 1.000 / 1.000 | 0.12 / 0.04 / 0.17 | 0.18 / 0.05 / 0.11 | 0.17 / 0.16 / 0.03 | 0 / 1 / 0 |
| B2 | heading drift 0 only | 0.631 / 0.674 / 0.559 | 0.905 / 0.951 / 0.897 | 0.57 / 0.69 / 0.63 | 0.37 / 0.31 / 0.32 | 0.42 / 0.20 / 0.24 | 9 / 12 / 5 |
| B2 | position drift 0 only (`xy0`, R5-129) | 0.393 / 0.532 / 0.303 | 0.803 / 0.847 / 0.769 | 2.84 / 1.40 / 2.68 | 1.48 / 0.67 / 1.11 | 0.38 / 0.32 / 0.51 | 18 / 8 / 9 |
| B2 | anchored submaps | 0.368 / 0.521 / 0.401 | 0.779 / 0.867 / 0.789 | 7.12 / 3.92 / 1.11 | 1.06 / 1.29 / 1.12 | 0.44 / 0.54 / 0.51 | 18 / 14 / 17 |
| B2 | stall rule off | 0.257 / 0.266 / 0.319 | 0.876 / 0.874 / 0.860 | 0.84 / 1.52 / 1.01 | 0.63 / 0.78 / 0.54 | 0.01 / 0.39 / 0.64 | 0 / 0 / 0 |
| B2 | drift 0, stall rule off | 1.000 / 1.000 / 0.987 | 1.000 / 1.000 / 1.000 | 0.12 / 0.07 / 0.17 | 0.18 / 0.05 / 0.11 | 0.17 / 0.07 / 0.03 | 0 / 0 / 0 |
| B2 | anchored, stall rule off | 0.202 / 0.431 / 0.301 | 0.900 / 0.821 / 0.931 | 0.71 / 8.65 / 1.27 | 0.45 / 2.12 / 0.44 | 0.23 / 0.28 / 0.44 | 0 / 0 / 0 |
| B3 | row 7a as shipped | 0.207 / 0.303 / 0.328 | 0.696 / 0.844 / 0.845 | 2.22 / 1.98 / 1.57 | 1.25 / 0.43 / 0.84 | 0.65 / 0.67 / 0.61 | 11 / 6 / 8 |
| B3 | drift 0 | 0.999 / 1.000 / 0.996 | 1.000 / 1.000 / 1.000 | 0.22 / 0.19 / 0.19 | 0.16 / 0.12 / 0.12 | 0.21 / 0.22 / 0.21 | 0 / 0 / 5 |
| B3 | heading drift 0 only | 0.284 / 0.320 / 0.579 | 0.884 / 0.892 / 0.973 | 0.61 / 0.72 / 0.35 | 0.27 / 0.37 / 0.23 | 0.66 / 0.66 / 0.61 | 7 / 8 / 0 |
| B3 | position drift 0 only (`xy0`, R5-129) | 0.238 / 0.349 / 0.191 | 0.756 / 0.737 / 0.867 | 1.07 / 4.74 / 0.99 | 0.64 / 1.23 / 0.55 | 0.65 / 0.50 / 0.78 | 15 / 19 / 2 |
| B3 | anchored submaps | 0.135 / 0.209 / 0.269 | 0.690 / 0.762 / 0.844 | 1.76 / 0.83 / 1.53 | 1.00 / 0.59 / 0.99 | 0.79 / 0.74 / 0.63 | 7 / 8 / 10 |
| B3 | stall rule off | 0.169 / 0.130 / 0.286 | 0.715 / 0.773 / 0.862 | 1.46 / 4.48 / 0.52 | 1.02 / 0.47 / 0.37 | 0.56 / 0.52 / 0.36 | 0 / 0 / 0 |
| B3 | drift 0, stall rule off | 0.999 / 1.000 / 0.996 | 1.000 / 1.000 / 1.000 | 0.22 / 0.19 / 0.27 | 0.16 / 0.12 / 0.10 | 0.21 / 0.22 / 0.22 | 0 / 0 / 0 |
| B3 | anchored, stall rule off | 0.160 / 0.108 / 0.236 | 0.657 / 0.835 / 0.843 | 3.93 / 0.47 / 1.51 | 1.37 / 0.31 / 0.63 | 0.75 / 0.61 / 0.21 | 0 / 0 / 0 |

The "row 7a as shipped" rows reproduce the row 7a change note §5 and R5-108: B2 seed 1 has M-COV 0.566, M-MAPC (a) 0.789 and a final error of 4.67 m.

The `xy0` rows (q_xy = 0, q_θ at ENG-0) were run after the R5-128 fix (§5). They need it: before the fix, CS-1 aborted 5 of these 6 runs. On the fixed code, the seed 1 rows "row 7a as shipped", "drift 0" and "heading drift 0 only" of both baselines reproduce the table above to the printed digit.

### 2.3 Reading

- **Odometry drift at the ENG-0 rates is the cause. [HYPOTHESIS, supported on 3 seeds × 2 baselines]**
  - With zero drift and nothing else changed:
    - M-COV reaches 0.987 to 1.000, the level of B1 (0.984 on seed 1).
    - M-MAPC (a) is 1.000 on all six runs.
    - The final pose error is 0.04 to 0.22 m.
  - B3's idle share falls from 0.61–0.67 to 0.21–0.22. The B3 idle time of the row 7a change note §4 is therefore mostly a drift effect. The remaining 0.21 is the rule 5 wait.
  - B1 does not see this factor. It reads the 0.05 m `Observation.estimate` and has no accumulating drift, so the B1–B2/B3 gap measures the pose source, not the coordination.
- **Within drift, heading drift gives the metre-scale errors.**
  - With q_θ = 0 alone, the final errors fall to at most 0.72 m and M-MAPC (a) to 0.884–0.973.
  - M-COV, however, stays at 0.28 to 0.67. Sub-metre position drift on 2- to 4-cell streets and 1-cell alleys still costs most of the coverage gap.
  - At the ENG-0 rates the final heading σ reported by M04 reaches 0.40 rad (B2 seed 1, robot 2).
- **Heading drift alone (`xy0`, R5-129) [HYPOTHESIS, 3 seeds × 2 baselines, chaotic regime].**
  - With q_xy = 0 alone, the final errors are metre-scale again: 0.99 to 4.74 m, against at most 0.72 m with q_θ = 0 alone. This tests the statement above directly, and it holds on 6 of 6 runs.
  - M-COV is 0.19 to 0.53, within the range of the shipped runs (0.17 to 0.57). M-MAPC (a) is 0.74 to 0.87.
  - So each kind of drift alone leaves M-COV far below the zero-drift level of 0.987 to 1.000, and heading drift alone costs about as much coverage as both together. The two effects do not add: either one is enough to cost most of the gap. Three seeds in a chaotic regime cannot rank the two.
- **Rigid submaps are not a cause at these rates.**
  - Re-rendering the own submap at the re-solved node poses moves M-COV both ways: B2 from 0.566 / 0.371 / 0.169 to 0.368 / 0.521 / 0.401, and B3 down on all three seeds. M-MAPC (a) moves within ±0.13.
  - The estimator is consistent with its inputs. The final estimate error is of the order of the dead-reckoning error of the same odometry (for example B2 seed 1: estimate 1.69 / 0.44 / 4.67 m, dead reckoning 12.46 / 1.39 / 0.68 m). Of the 18 final errors, 11 lie within the reported √tr Σ_pp and 17 within twice it, which is what a consistent 2-D estimate gives (E e² = tr Σ_pp). The exception is 2.41 m against 1.10 m (B2 seed 3, robot 2).
  - Emulator 1.0 has no intra-robot closures (SOFTWARE_INTERFACES §1.1, rule 6), so only inter-robot closures can correct a node. Re-anchoring therefore has little to correct.
- **The stall rule is a response to drift, not a cause.**
  - With zero drift it fires 0 to 5 times, and turning it off leaves M-COV and M-MAPC (a) unchanged on all six runs.
  - Under ENG-0 drift, turning it off moves M-COV both ways (B2 seed 1: 0.566 to 0.257; seed 3: 0.169 to 0.319), as R5-107 found. The stall rule is the B2/B3 response to robots that drive into walls their drifted pose does not show.
- **The ENG-0 drift runs are chaotic.** A change that should be neutral to first order moves single-seed M-COV by up to 0.57 (anchored, stall rule, and the threshold change in §3.4). Three seeds cannot rank B2 against B3 under ENG-0 drift.

### 2.4 Findings for other seats (not fixed here)

- **ROLE4 (`b2.py`).** The R5-107 fix stays open with ROLE4. A closure that expires would remove the permanent part, but §2.3 shows the stall rule is downstream of drift, so this fix does not close the coverage gap.
- **ROLE1 (the comparison).** B2 and B3 are comparators against B1 only under a common pose source. Two routes exist, and choosing between them is the orchestrator's call:
  1. Give B1 the same M02 pose.
  2. Run B2 and B3 at drift rates calibrated by the method in the toml comment of `odom_var_rate_xy` (platform specification, then Gazebo in P11).

  The ENG-0 rates are placeholders.
- **ROLE4 / ROLE1 (row 7a change note §4).** "About 0.8 m by step 180" understates the error. The full-episode final error on the pinned seeds is up to 5.02 m for B2 and 2.22 m for B3 (table above).

## 3. Part 2: L_free and L_occ (CAL-LTHR-1)

### 3.1 Method and data

- **Method.** SOFTWARE_INTERFACES §1.4, applied as written:
  - The data are the observed cells (n_W > 0) of each robot's final fused map, with ground-truth occupancy at the same index, read offline.
  - L_free is the largest attained value in [L_min, L_0) whose false-free rate is ≤ ε_free = 0.01.
  - L_occ is the smallest attained value in (L_0, L_max] whose false-occupied rate is ≤ ε_occ = 0.05.
  - ε_free and ε_occ come from DECISION_LOG 107 (a).
- **Runs.** B2 and B3 on `train`/1 to `train`/10, with seed equal to the index. That is 20 runs and 60 robot maps.
  - The runs used the row 7a thresholds. The other map entries are ENG-0.
  - The stall rule is on, as shipped.
- **Pose regime: zero drift.** Part 1 shows that this is the regime in which the error of the cell classes comes from the evidence, which is what the thresholds control:
  - Under ENG-0 drift, no threshold controls the error. Even cells saturated at L_min are occupied in ground truth at a rate of 0.105.
  - The error there is pose error. 108 (c) asks that pose error not be folded into the thresholds.
- **Bounds.** The bounds are the one-sided 95 % Clopper–Pearson upper bounds, `swarmsim.experiments.clopper_pearson(k, n, level=0.10)`.

### 3.2 Result

This table and §3.3 give the result of rule (i) alone. Under the recorded rule, (i) and (ii), L_occ is 0.85 and L_free stays −0.35 (§7.4). The L_occ value 0.05 below is superseded.

| Quantity | Zero drift (calibration) | ENG-0 drift (same seeds) |
|---|---|---|
| Robot maps, observed cells, attained values | 60, 116 439, 41 | 60, 46 508, 141 |
| L_free | **−0.35**: k = 0 occupied of n = 90 551 cells with L_W ≤ −0.35; rate 0; upper bound 3.3e-5 | no attained value meets ε_free; the lowest false-free rate is 0.105, at −3.5 |
| L_occ | **0.05**: k = 10 free of n = 25 888 cells with L_W ≥ 0.05; rate 3.9e-4; upper bound 6.6e-4 | no attained value meets ε_occ; the lowest false-occupied rate is 0.379, at 3.5 |
| Uncertain share of observed cells | 0 | not defined |
| At the row 7a values −0.4 / 0.85 | false-free 0 of 90 549; false-occupied 5 of 25 883 | false-free 0.139; false-occupied 0.424 |
| M-COV, M-MAPC (a) of the calibration runs, min / mean / max | B2: 0.997 / 1.000 / 1.000 and 1.000 on all; B3: 0.908 / 0.987 / 1.000 and 1.000 on all | B2: 0.257 / 0.430 / 0.578 and 0.692 / 0.787 / 0.861; B3: 0.228 / 0.344 / 0.523 and 0.716 / 0.824 / 0.917 |

The attained-value table of the zero-drift record is pinned in `test_row7b_map_thresholds.py` (`RECORD`). The test recomputes the rule on it and checks the configured values against the result.

### 3.3 What the values mean, and their limits

- **Both bounds hold at every attained value of the zero-drift record.** The second criterion of §1.4, the fewest uncertain cells, therefore decides. It picks the innermost attained values, and the uncertain class is empty. Only 7 observed cells lie between −0.4 and 0.85, so the move from 0.85 to 0.05 rests on 7 cells [PROPOSED]. R5-125 found this defect, and the margin condition (ii) returns L_occ to 0.85 (§7.4).
- **The values are lattice points of the ENG-0 ΔL_hit = 0.85 and ΔL_miss = −0.4.** Every sum is a multiple of 0.05. They are valid only for those increments. When ΔL_hit, ΔL_miss, L_0, L_min or L_max are calibrated (§1.4), CAL-LTHR-1 is re-run.
- **n counts cells, not independent trials.** The cells of one map, and the maps of the three robots of one run, share scans. The bounds are therefore optimistic in their n. They are reported as §1.4 and 107 (a) define them [OPEN: an effective n per run is not defined in §1.4].
- **The calibration runs used the row 7a thresholds.** The classes steer exploration, so the observed cells depend on them. The method is applied once and not iterated.
- **Raised to the orchestrator, as §1.4 requires.** Under the ENG-0 drift rates, no attained value meets either bound. The ε bounds of 107 (a) cannot be met by any threshold while pose error at these rates persists.

### 3.4 The calibrated values on the pinned seeds

Seeds 1 / 2 / 3, `train`/0, shipped configuration with the values of rule (i) alone, L_free = −0.35 and L_occ = 0.05 (variant `eng0`, and `drift0` for zero drift). The recorded L_occ is 0.85 (§7.4), which re-runs the zero-drift rows:

| Baseline | Regime | M-COV | M-MAPC (a) | Final pose error, max (m) |
|---|---|---|---|---|
| B2 | zero drift | 1.000 / 1.000 / 0.987 | 1.000 / 1.000 / 1.000 | 0.33 / 0.06 / 0.17 |
| B3 | zero drift | 0.999 / 0.988 / 0.996 | 1.000 / 1.000 / 1.000 | 0.22 / 0.08 / 0.19 |
| B2 | ENG-0 drift | 0.176 / 0.362 / 0.741 | 0.614 / 0.728 / 0.811 | 2.48 / 1.14 / 11.85 |
| B3 | ENG-0 drift | 0.359 / 0.411 / 0.324 | 0.840 / 0.810 / 0.697 | 2.57 / 3.79 / 12.05 |

- **Zero drift.** M-MAPC (a) stays at 1.000, and M-COV stays within 0.012 of the row 7a values (B3 seed 2: 0.988 against 1.000).
- **ENG-0 drift.** The runs stay in the chaotic regime of §2.3.

## 4. Correction of "B1's rule" (R5-114)

- The row 7a toml comment and change note §2 said that L_free = −0.4 and L_occ = 0.85 are B1's rule. They are not.
- **B1** (`b1.GridMap`):
  - It classes every seen cell occupied if L > 0, and free otherwise.
  - Across robots, it combines classes: a cell is occupied if any peer reports it occupied.
- **M03:**
  - It leaves L_free < L_W < L_occ uncertain. For example, one hit and one miss give 0.45.
  - CS-2 sums log-odds across robots.
- **What the start values did mean:** one pass-through classes a cell free, and one hit classes it occupied.
- **Where it is corrected.** The toml comment now says this. Row 7a change note §2 and ERROR_CONFIG_LOGGING §3.3 are outside the row 7b files, so §6 lists them.

## 5. Defect found in `cslam.py` (R5-128, fixed in a follow-up commit)

- **Symptom.** With q_xy = 0 and q_θ > 0 (variant `xy0`, which the validator accepts because both domains are ≥ 0), CS-1 raises `numpy.linalg.LinAlgError: Singular matrix` in `_kkt`. In the diagnosis batch, five of the six pinned `xy0` runs crashed, so `xy0` is missing from the factor table.
- **Cause.**
  - The composed keyframe covariance Σ_δ is then rank-deficient with a non-zero diagonal. The position block is driven by the heading only.
  - The exact-zero-diagonal test of R5-48 finds no zero component, and `np.linalg.inv` fails on the singular free block.
  - SOFTWARE_INTERFACES §1.1 says that a factor singular "in some direction" is applied as an equality constraint in that direction. The implementation covers only axis-aligned directions.
- **Why it is not fixed here.** A fix needs a rank test on a non-diagonal block, which brings back the tolerance question that R5-48 settled by exact zeros. It is not a cause of the row 7b gap: ENG-0 has both rates > 0, and no ENG-0 run crashed.
- **Owner.** ROLE3. Severity is for ROLE6 to rate.
- **Reproduction.** `.venv/bin/python -m tests.validation.row7b_harness run b2 1 row7a+xy0`.
- **Fix (R5-128) [PROPOSED].**
  - `_kkt` keeps the exact-zero test of R5-48 for constraint rows.
  - The remaining free block S_f enters in information form only when it is diagonal. Otherwise it enters in covariance form: one multiplier per free component, with rows J_f δy − S_f μ = −r_f.
  - S_f is never inverted, so every null direction of S_f becomes an equality constraint, whatever its orientation. No rank test and no tolerance enter, so the reason given above for not fixing the defect no longer applies.
  - The rule is written into SOFTWARE_INTERFACES §1.1, next to the sentence it implements.
- **Regression tests.** `code/tests/unit/test_cslam_r5_128.py` has two tests, and both raise `LinAlgError` on the code before the fix:
  1. a tree with a rank-1 heading-only factor, checked against its exact covariance;
  2. two robots with heading-only odometry and closures, on the operator path.
- **Result.** All 6 pinned `xy0` runs now complete (§2.2).
- **Same pattern, not fixed (closure gate).** `_norm2` still inverts the free block of a closure covariance. An inverted closure J Σ Jᵀ is singular in a non-axis direction when `lc_sigma_xy` = 0 and `lc_sigma_theta` > 0, a pair the validator also accepts. The gate needs a finite Mahalanobis value, and the covariance form does not give one without a range test, so this is raised as a new finding.

## 6. Departures and items for other seats

1. **Logs not updated.** RESEARCH_PROGRESS_LOG, CONSISTENCY_AUDIT, OPEN_RESEARCH_QUESTIONS, STATE and the findings register lie outside the files row 7b may write. The orchestrator updates them.
2. **ERROR_CONFIG_LOGGING §3.3**, row `l_free, l_occ`, still reads "P | ENG-0". It should read `CAL-LTHR-1@train`, with a pointer to this note. Row 7a change note §2 still carries the "B1's rule" sentence (§4). Both are outside the row 7b files.
3. **Calibration regime.** The calibration uses the zero-drift regime, not the ENG-0 rates the shipped configuration runs at (§3.1). Under ENG-0 drift, §1.4 finds no value, and that is raised here.
4. **Harness location.** The harness is a non-test module under `code/tests/validation/`, so that the evidence can be reproduced from the repository. It is not part of `code/src`.
5. **Training seeds.** The calibration seeds are `train`/1 to `train`/10, not the pinned `train`/0 list. No list was given. `train`/0 stays the diagnosis list, so calibration and diagnosis do not share a map.

## 7. A margin condition for §1.4 (R5-125), recorded as option A [PROPOSED]

This section was a draft for ROLE5 review and the orchestrator's record. Option A is now recorded in SOFTWARE_INTERFACES §1.4, the toml, the harness and its test (§7.4). §7.1 to §7.3 keep the draft as reviewed.

### 7.1 The defect

- On the zero-drift record (`RECORD`), both cumulative bounds hold at every attained level. The second criterion of §1.4 therefore decides alone, and it picks the innermost lattice points −0.35 and 0.05. The uncertain class is empty, and on observed cells M03 acts as the sign rule.
- The cumulative rates cannot see the margin. They are dominated by saturated cells: 89 479 cells at −3.5 and 25 283 at 3.5.
- L_occ = 0.05 adds the cells at 0.05 (3) and 0.45 (2) to the occupied class, and all 5 are free in ground truth. Their local rate is 5 of 5, and the one-sided 95 % Clopper–Pearson lower bound is 0.549 (R5-125).
- A level of 0.05 is one hit and two pass-throughs (0.85 − 2 · 0.4). With L_occ = 0.05, M03 classes such a cell occupied.

### 7.2 Proposed text for §1.4 (option A, recommended)

Add a second condition to each threshold. The current condition becomes (i).

- *(i) Cumulative condition, unchanged.* The false-free rate at t is ≤ ε_free (respectively, the false-occupied rate at t is ≤ ε_occ).
- *(ii) Margin condition.*
  - **Window.** The margin window W(t) holds the cells at the attained levels from t outward: t, then the next level towards L_min for L_free (towards L_max for L_occ), and so on. Levels are added in that order until the window holds at least n_ε cells. If all the levels together hold fewer than n_ε cells, the window is all of them.
  - **Condition.** The one-sided 95 % Clopper–Pearson upper bound of the window's error rate is ≤ ε. The error rate is the occupied share for L_free and the free share for L_occ.
- **Minimum n.** n_ε = ⌈ln 0.05 / ln(1 − ε)⌉. This is the smallest number of cells for which zero errors give a one-sided 95 % upper bound ≤ ε. Below n_ε, no count of errors can show the bound, so a smaller window can never pass.
  - No new constant enters. The confidence level and the n_ε argument are those of DECISION_LOG 107 (a), which sets ε_free = 0.01 because "with zero observed errors, the one-sided 95 % Clopper–Pearson bound reaches 0.01 at n = 299 labelled cells".
  - For ε_free = 0.01, n_ε = 299. For ε_occ = 0.05, n_ε = 59.
- **Selection, unchanged.** L_free is the largest attained value that meets (i) and (ii), and L_occ is the smallest. "Fewest uncertain cells" still picks among the qualifying values. Each choice is unique because it is taken from a finite set.
- **Scope.** (ii) is a condition at the threshold only, not at every level beyond it. A check at every level would make one sparse level veto every threshold inside it. On this record, the 3 free cells at 2.15 would push L_occ to 2.55, so 322 cells at 0.85 and 1.7, 320 of them occupied in ground truth, would become uncertain in order to remove 3 errors. Outer levels stay under (i).

**On the zero-drift record.** Computed from `RECORD` with `swarmsim.experiments.clopper_pearson(k, n, level=0.10)`:

| Candidate | Window (levels, n, errors) | Upper bound | ε | (ii) |
|---|---|---|---|---|
| L_free = −0.35 | −0.35 to −1.6, 303, 0 | 0.00984 | 0.01 | holds |
| L_occ = 0.05 | 0.05 to 0.85, 179, 7 | 0.0722 | 0.05 | fails |
| L_occ = 0.45 | 0.45 to 0.85, 176, 4 | 0.0513 | 0.05 | fails |
| L_occ = 0.85 | 0.85, 174, 2 | 0.0357 | 0.05 | holds |

- Result: L_free = −0.35, unchanged, and L_occ = 0.85, the row 7a start value.
- The uncertain class becomes the 5 cells at 0.05 and 0.45: 4.3e-5 of 116 439 observed cells. They are free in ground truth and are no longer classed occupied.
- M03 is then not the sign rule on this record. A cell is classed occupied only at L_W ≥ 0.85, for example after one hit and no pass-through, or two hits and at most two pass-throughs (ignoring the clamp).
- Under ENG-0 drift nothing changes: (i) already fails at every level (§3.3).

**Consequences if recorded.**
- `l_occ` returns to 0.85, with procedure `CAL-LTHR-1@train`, re-run under the amended rule.
- `select()` in the harness and `test_row7b_map_thresholds.py` gain the window, with synthetic cases for both directions and for a window shorter than n_ε.
- On the pinned seeds, the zero-drift M-COV of §3.4 is to be re-run. The row 7a values gave M-COV within 0.012 of the calibrated ones (§3.4).
- R5-127 (the counting unit) is still open. The window counts cells, as (i) does.

### 7.3 Option B: accept the sign-rule outcome

§1.4 would state that when (i) holds at every attained level, the innermost lattice points are taken and the uncertain class may be empty. The consequences to accept:

- On observed cells, M03 classes by the sign of L_W, as B1 does per robot (R5-114 then no longer separates them on this regime).
- A cell with one hit and two pass-throughs is classed occupied. On this record, 5 of 5 such marginal cells are free.
- The R5-34 frontier rule for uncertain neighbours never fires on this regime.

**Recommendation.** Option A. It keeps the two ε bounds as the only requirements, uses the 107 (a) confidence argument for its minimum n, and removes the defect that R5-125 found without a new constant.

### 7.4 Recorded (option A)

- **Decision.** The orchestrator chose option A. ROLE5 gave it PASS ([review of 6888d63](../qa/P3_6888D63_REVIEW_2026-12-11.md) §4).
- **Recorded in:**
  - SOFTWARE_INTERFACES §1.4: the L_free, L_occ row now names (i) and (ii), and the margin condition follows the table [PROPOSED]. The text adds R5-139: the level is the one-sided 95 % of DECISION_LOG 107 (a), `level=0.10`, and it says why (i) stays a raw rate. ε_free and ε_occ are team-proposed and provisional (DECISION_LOG 110).
  - `code/configs/engineering_v0.toml`: `l_occ` = 0.85, procedure `CAL-LTHR-1@train`. `l_free` stays −0.35.
  - `row7b_harness.select()`: the window, through `n_eps` and `margin_ok`, with `MARGIN_LEVEL = 0.10`.
  - `test_row7b_map_thresholds.py`: synthetic cases for both directions, for a level shorter than n_ε (the window extends outward) and for a total shorter than n_ε (it never passes), a test that pins the level, and a test that (i) still binds outer levels. Recomputed on `RECORD`, the rule gives (−0.35, 0 of 90 551) and (0.85, 5 of 25 883).
- **Zero-drift M-COV on the pinned seeds at the recorded values.** Seeds 1 / 2 / 3, `train`/0, variant `drift0` (L_free = −0.35, L_occ = 0.85):

| Baseline | M-COV | M-MAPC (a) | Final pose error, max (m) | Idle | Stalls |
|---|---|---|---|---|---|
| B2 | 1.000 / 1.000 / 0.987 | 1.000 / 1.000 / 1.000 | 0.12 / 0.06 / 0.17 | 0.16 / 0.22 / 0.03 | 0 / 0 / 0 |
| B3 | 0.999 / 0.988 / 0.996 | 1.000 / 1.000 / 1.000 | 0.22 / 0.08 / 0.19 | 0.21 / 0.33 / 0.21 | 0 / 0 / 5 |

- **Reading.**
  - M-COV and M-MAPC (a) are the same to the printed digit as at L_occ = 0.05 (§3.4).
  - The one difference from the row 7a values (−0.4 / 0.85, §2.2) is B3 seed 2, 0.988 against 1.000, so the L_free change from −0.4 to −0.35 moves that seed and the L_occ change does not.
  - Only the B2 seed 1 final error differs from §3.4 (0.12 against 0.33 m).
- **ENG-0 drift.** Not re-run. (i) fails at every level there (§3.3), so the rule is unchanged in that regime.
- **Still open.** R5-127 (the counting unit) and R5-137 (the closure gate) are not touched here.
