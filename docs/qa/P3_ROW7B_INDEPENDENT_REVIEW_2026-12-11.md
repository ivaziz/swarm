# P3 Independent Review: Row 7b, B2/B3 diagnosis and the L_free, L_occ calibration

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-11. **Commit reviewed:** `e12ba59` (row 7b, by ROLE3), reviewed from a clean `git archive e12ba59` export in the session scratch directory, so that concurrent commits on `main` do not enter.

**Contracts checked against.** [P3_BRIEFS](../../implementation/P3_BRIEFS.md) §10; [DECISION_LOG](../../DECISION_LOG.md) 107 (a) and 108 (c); [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §1.1 (CS-1 factor rule) and §1.4 (L_free, L_occ method); the [row 7a review](P3_ROW7A_INDEPENDENT_REVIEW_2026-12-10.md) findings R5-107, R5-108 and R5-114; the [row 7b change note](../handoffs/ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md).

The reviewer did not write any of the reviewed code or text. Nothing found here was fixed by the reviewer. Every figure below comes from runs the reviewer made on the export with the committed harness (`code/tests/validation/row7b_harness.py`) and the committed interpreter (`code/.venv/bin/python`). Dumps found in the shared scratch directory from earlier sessions were not used; the reviewer wrote its own under new names (`z_*` zero drift, `d_*` ENG-0 drift).

**Overall verdict: PASS.** No Critical or Major finding. Findings: R5-125 Minor, R5-126 Minor, R5-127 Low, R5-128 Minor, R5-129 Low, R5-130 Low.

**Can row 7b close?** Its definition of done in P3_BRIEFS §10 is met, so yes, subject to the orchestrator and a green CI run of `e12ba59` (DECISION_LOG 107 (d)). **Before B2 or B3 figures enter a comparison:** ROLE1 picks the common pose source (change note §2.4), because under ENG-0 drift the calibrated thresholds do not meet ε_free or ε_occ (R5-126). **Before L_free and L_occ are treated as binding calibrations:** the owner of §1.4 decides whether the rule needs a per-level condition (R5-125).

## 1. Verdicts

| Item | Verdict | Evidence (§6 gives the commands and output) |
|---|---|---|
| **Full suite on the `e12ba59` export** | PASS | `659 passed, 1 skipped`. The skip is the known BLAS-pool test (`no live BLAS/OpenMP pool above one thread on this platform`) |
| **doccheck on the export** | PASS | 10 of 10 PASS lines, exit 0 |
| **B1 digest unchanged** | PASS | B1 seed 1 content digest `498cdfe5…ff912bc` at both `e12ba59^` and `e12ba59`, equal to the pinned value in `test_isimulator_1_1.py` line 36 |
| **1. Part 1 factor table reproduced** | PASS | All 12 seed 1 cells for B2 and B3, and `drift 0` on seeds 2 and 3, match to the printed digit (§6.2) |
| 1. One-factor-at-a-time design, "drift is the cause" | PASS | §2. Supported as [HYPOTHESIS] on 3 seeds × 2 baselines for the three factors of the brief |
| 1. B1 against B2/B3 compares pose sources | PASS | `robot.estimate` is ground truth plus per-step noise; B1 reads it (§2) |
| 1. Heading against position split | PASS with R5-129 | The `th0` arm supports both statements; the `xy0` arm is missing (R5-128) |
| **2. Calibration follows §1.4** | PASS, with R5-125, R5-126, R5-127 | Offline ground truth, attained values, correct largest/smallest choice; the record regenerates identically (§3) |
| 2. Zero-drift regime under 108 (c) | PASS (defensible), with R5-126 | §3 |
| 2. "Uncertain share 0" | Correct output of the written rule; the rule does not bind on this record (R5-125) | §3 |
| 2. Correlated-cells caveat | Optimistic but not material (R5-127) | §3 |
| **3. CS-1 singular KKT** | Reproduced; rated Minor (R5-128) | §4 |
| **4. Scope of the commit** | PASS | `git show --stat e12ba59`: the toml, two new files under `code/tests/validation/` and the change note, all inside the brief's file list. `cslam.py` is unchanged. The toml diff changes only the l_free and l_occ values, procedure and comment |
| **5. Stale text outside the row 7b files** | Confirmed, all three; one more found (R5-130) | §5 |
| **Hard rules** | PASS | No allocation-term or leader change; no new reference; no shipped default other than l_free and l_occ changed; ground truth stays on the evaluation side |

## 2. Item 1: the diagnosis (Part 1)

**Reproduction.** All six seed 1 variants of the factor table were re-run for B2 and B3, plus `drift 0` on seeds 2 and 3 (§6.2). Every M-COV, M-MAPC (a), maximum final pose error, mean pose error, idle share and stall count matches change note §2.2 exactly, to the printed digit (16 runs). The three §3.4 seed 1 rows the reviewer re-ran (B2 `eng0`, B3 `eng0`, B2 `drift0`) also match. The harness reproduces the row 7a figures (B2 seed 1: M-COV 0.566, M-MAPC (a) 0.789, final error 4.67 m), so it does wrap the shipped controllers.

**Is the one-factor-at-a-time design sound?** Yes, for the claim made. [ESTABLISHED by the reviewer's runs]
- The design answers two questions, and both answers are clean on 6 of 6 runs:
  1. *Is removing drift sufficient?* `drift 0` alone gives M-COV 0.987 to 1.000 and M-MAPC (a) 1.000.
  2. *Is either other factor sufficient?* Under ENG-0 drift, `anchored` and `stall rule off` move M-COV both ways and never close the gap.
- With drift removed, the other two factors are inert: `drift 0, stall rule off` equals `drift 0` on all six runs, to the digit. So no interaction is hidden that would make drift a cause only together with the stall rule.
- The harness wrappers do not change behaviour. `stalled()` returns `None` in `b2.py` (line 204) and `b3.py` (line 84), so the counting lambda, which returns a tuple, is harmless. The `Anchored` subclass re-integrates through the shipped `_integrate` at a truncated node estimate; it was inspected, not mutation-tested.
- Limits, which the note states: three seeds, and a chaotic regime under ENG-0 drift. The conclusion rests on the size and consistency of the `drift 0` effect (6 of 6, every metric), not on single-seed differences. "Drift is the cause" is therefore supported in the form the note tags it: [HYPOTHESIS, supported on 3 seeds × 2 baselines], for the three factors the brief named.
- R5-108 also listed "empty assignments" and "the ENG-0 thresholds". Both are covered indirectly: B2 idle falls to 0.03 to 0.17 under `drift 0`, and the threshold change of §3.4 leaves zero-drift M-COV within 0.012.

**B1 against B2/B3 compares pose sources.** Supported. `robot.estimate` (`robot.py` line 128) returns ground truth plus independent N(0, pose_sigma²) noise at every step, and `b1.py` line 215 reads `obs.estimate`. B1 therefore has no accumulating error. B2 and B3 read the M02 pose built from drifting odometry.

**Heading against position.** Partly supported (R5-129).
- `th0` (q_θ = 0, position drift kept) cuts the final error to at most 0.72 m and raises M-MAPC (a) to 0.88 to 0.97, but M-COV stays at 0.28 to 0.67. Reviewer's seed 1: B2 0.631 / 0.905 / 0.57 m, B3 0.284 / 0.884 / 0.61 m. Both claims that rest on `th0` hold: heading drift gives the metre-scale errors, and position drift alone still costs most of the coverage.
- The complementary arm, heading drift alone (`xy0`), is missing because CS-1 crashes on it (§4). So the effect of heading drift alone on coverage is not measured, and with only one arm and a chaotic regime the split is not shown to be additive.
- The M04 heading σ of 0.40 rad is reproduced: B2 seed 1, robot 2, `sigma_th_final` 0.398.

**Estimator consistency.** Spot-checked on seed 1. B2: final errors 1.69, 0.44 and 4.67 m against √tr Σ_pp of 3.77, 1.90 and 11.41 m, all within one. B3: 2.22, 1.30 and 1.66 m against 1.29, 1.24 and 4.45 m, one within one and all three within two. The note's count (11 of 18 within √tr Σ_pp, 17 within twice) is what a consistent 2-D Gaussian gives (P(χ²₂ ≤ 2) = 0.63, P(χ²₂ ≤ 8) = 0.98). The reviewer did not re-count all 18.

## 3. Item 2: the calibration (Part 2)

**Reproduction.** The reviewer ran the 20 zero-drift calibration runs (B2 and B3, `train`/1 to `train`/10, seed = index, variant `row7a+drift0`) and `calibrate` on its own dumps (§6.3). Output: 60 maps, 116 439 observed cells, 41 attained values; L_free −0.35 with k = 0 of n = 90 551 (upper 3.3e-5); L_occ 0.05 with k = 10 of n = 25 888 (upper 6.55e-4); uncertain fraction 0. The 41-level table is identical, element by element, to `RECORD` in `test_row7b_map_thresholds.py`. The configured values are therefore the rule applied to a record that regenerates from the committed harness.

**Does it follow SOFTWARE_INTERFACES §1.4?**

| §1.4 requirement | Verdict | Evidence |
|---|---|---|
| Observed cells, ground-truth occupancy, offline only | PASS | `run()` dumps the final fused L_W and n_W of each controller after `run_episode` returns, and takes occupancy from a fresh `Simulator.reset` of the same seed and scenario. The controllers are the shipped classes; nothing reaches them at run time |
| Rates as defined (cumulative: L_W ≤ t occupied; L_W ≥ t free) | PASS | `select()` computes exactly these two tail rates |
| Thresholds from attained values, L_min ≤ L_free < L_0 < L_occ ≤ L_max | PASS | Levels are the unique values of L_W rounded to 9 digits; every ΔL sum is a multiple of 0.05, so the rounding merges only float noise (`test_levels_merge_float_noise`). L_0 = 0.0, so −0.35 < 0 < 0.05 |
| Largest qualifying L_free, smallest qualifying L_occ, "fewest uncertain cells" | PASS | The loop keeps the last (largest) qualifying free level and the first (smallest) qualifying occupied level. The synthetic tests pin both directions and the inclusive bound |
| No value meets a bound: record and raise | PASS | Raised in change note §3.3 for the ENG-0 regime |
| Record reports both rates and the uncertain fraction | PASS | Change note §3.2 |

**Is the zero-drift regime defensible under 108 (c)?** Yes. 108 (c) gives the reason for diagnosing first: "Calibrating against a map that is distorted by pose error would fold pose error into the thresholds." Part 1 shows that at the ENG-0 rates the map error is pose error, and under drift even cells saturated at L_min are 10 % occupied, which no threshold can repair. The brief asks for the regime "that Part 1 shows is representative, and state it". Zero drift is representative of the evidence model, not of the shipped configuration, and the note states the regime in the toml comment and as departure 3. The consequence is R5-126: the shipped configuration runs at ENG-0 drift, where these values do not meet either bound.

**Is "uncertain share 0" a correct outcome or a degenerate rule?** It is the correct output of §1.4 as written, and it shows that the rule does not bind on this record (R5-125).
- Both bounds hold at **every** attained level of the zero-drift record: no cell at a negative level is occupied in ground truth, so the false-free rate is 0 at every negative level, and the false-occupied rate is at most 3.9e-4 (10 of 25 888, at 0.05) at every positive level (computed from `RECORD`). With the bounds slack everywhere, the second criterion alone decides, and it picks the innermost attained lattice points.
- With ΔL_hit = 0.85 and ΔL_miss = −0.4, no attained level lies strictly between −0.35 and 0.05 on this record. The three-class M03 rule on observed cells then acts as the sign rule, which is B1's per-robot rule that R5-114 just said M03 is not.
- The tail rates are dominated by saturated cells (89 479 at −3.5, 25 283 at 3.5). They do not see the marginal levels. The move of L_occ from 0.85 to 0.05 reclassifies exactly 5 observed cells (levels 0.05 and 0.45) as occupied, and all 5 are free in ground truth: local rate 5 of 5, one-sided 95 % Clopper–Pearson lower bound 0.549. The move of L_free from −0.4 to −0.35 adds 2 cells, both correctly free.
- The practical effect today is small: zero-drift M-COV changes by at most 0.012 on the pinned seeds (§3.4 of the note, B3 seed 2). The note itself flags that the L_occ move rests on 7 cells [PROPOSED].

**Is the correlated-cells caveat material?** The bounds are optimistic, but not by enough to change the decision (R5-127).

| Unit | L_free bound (k, n, upper) | L_occ bound (k, n, upper) |
|---|---|---|
| All 60 robot maps, as reported | 0, 90 551, 3.3e-5 | 10, 25 888, 6.6e-4 |
| Robot 0 only (removes the 3× replication of the fused maps) | 0, 29 948, 1.0e-4 | 4, 8 540, 1.07e-3 |
| Run as cluster (20 runs, bootstrap 95th percentile of the pooled rate) | 0 in every run | 7.2e-4; 5 of 20 runs carry any false-occupied cell; worst run 3.05e-3 |

Even the most conservative row leaves a margin of about 100× to ε_free = 0.01 and 47× to ε_occ = 0.05. The caveat matters for the §1.4 definition, not for these values.

**ENG-0 regime.** Reproduced from the reviewer's 20 ENG-0 dumps (`d_*`, variant `row7a`, same seeds): 60 maps, 46 508 observed cells, 141 attained values; neither bound is met; lowest false-free rate 0.1047 at −3.5, lowest false-occupied rate 0.3794 at 3.5. At the row 7a values the rates are 0.139 and 0.424, as the note says. At the **configured** values −0.35 and 0.05, which the note does not report, they are 0.140 (of 34 810 cells) and 0.436 (of 10 714), with an uncertain share of 0.021 (R5-126). The calibration-run coverage of note §3.2 is reproduced for both regimes (§6.3).

## 4. Item 3: the CS-1 singular KKT

**Reproduced.** `run b2 1 row7a+xy0` raises `numpy.linalg.LinAlgError: Singular matrix` at `cslam.py` line 271, `om = np.linalg.inv(s[np.ix_(free, free)])` in `_kkt` (§6.4). Over the six pinned `xy0` runs, five crash and one (B2 seed 2) completes, as the note says. One of the five crashes is a different exception from a different site: `RuntimeError: Factor is exactly singular`, raised by the sparse LU (`splu`, line 301 or 320). The note reports only the `_kkt` one.

**Cause.** Confirmed by reading `_kkt`: the exact-zero test (R5-48) looks only at the diagonal of a factor covariance. With q_xy = 0 and q_θ > 0, the composed Σ_δ has a position block driven by heading only, so it has rank below 3 with no zero on its diagonal, and the free block is inverted as if it were regular. SOFTWARE_INTERFACES §1.1 requires a factor singular "in some direction" to be applied as an equality constraint in that direction; the implementation covers axis-aligned directions only. When the inverse does not raise, a near-singular free block can still leave the KKT matrix singular, which is the `splu` crash.

**Rating: Minor (R5-128).**
- Not Major: ENG-0 has both rates > 0, and no ENG-0 or zero-drift run in this review crashed (60 runs). With q_xy > 0 and any translation, the position block gets a full-rank q_xy · d · I term. With q_xy = q_θ = 0 every entry is exactly zero and the constraint path handles it (all `drift0` runs complete).
- Not Low: the validator accepts q_xy = 0 with q_θ > 0 (`simulator.py` line 49, `>=0` for each rate separately), so a configuration the system declares valid aborts an episode, against a written interface rule. A P11 calibration from a platform specification could produce exactly such a pair, and the crash also blocks the missing `xy0` arm of Part 1 (R5-129).

## 5. Item 5: stale text outside the row 7b files

All items that change note §6 lists are confirmed stale at `e12ba59` (§6.5). One more was found. They are recorded together as R5-130.

| Place | Text at `e12ba59` | Stale because |
|---|---|---|
| [ERROR_CONFIG_LOGGING](../../architecture/ERROR_CONFIG_LOGGING.md) §3.3, line 126 | `scenario.mapping.l_free`, `scenario.mapping.l_occ` · P · **ENG-0** · "§1.4 ... row 7b (ROLE3)" | The toml now records `procedure = "CAL-LTHR-1@train"`, values −0.35 and 0.05, zero-drift regime. Confirmed |
| [Row 7a change note](../handoffs/ROW7A_B2_B3_CHANGE_NOTE.md) §2, line 26 | "... which is B1's rule under the strict order that M03 requires" | R5-114; corrected in the toml comment and change note §4 only. Confirmed |
| Row 7a change note §4, line 49 | "the M04/M02 pose error of B2 reaches about 0.8 m by step 180" | The full-episode final error is up to 4.67 m (B2 seed 1, reproduced) and 5.02 m (B2 seed 2, change note table). Confirmed |
| Row 7a change note §3, departure 5, line 40 (not in ROLE3's list) | "M02 pose errors of about 0.5 to 0.8 m near walls" | Same understatement, in the stall-rule rationale |

All four are outside the row 7b file list (P3_BRIEFS §10), so ROLE3 was right not to edit them.

## 6. Commands and real output

Paths: `S` is the session scratch directory; `E = S/e12` holds `git archive e12ba59`, `S/par` holds `git archive e12ba59^ code`. Python is `/Users/aziz/Desktop/swarm/code/.venv/bin/python` with `PYTHONPATH=src`, run from `E/code`. The harness prints one JSON line per run; the lines below are cut to the fields that the note's tables use.

### 6.1 Suite and doccheck

```
$ cd E/code && python -m pytest -q -p no:cacheprovider
659 passed, 1 skipped in 469.90s (0:07:49)

$ cd E/code && python -m pytest -q -s -p no:cacheprovider tests/validation/test_row7b_map_thresholds.py
L_free (-0.35, 0, 90551) CP95 upper 0.000033; L_occ (0.05, 10, 25888) CP95 upper 0.000655
4 passed in 0.85s

$ cd E && python3 tools/doccheck.py
files=123 reference_keys=67 labels_defined=83 catalogue_labels=83
PASS  broken_link: 0
PASS  broken_anchor: 0
PASS  placeholder: 0
PASS  <forbidden-term check, name elided because the check matches its own name>: 0
PASS  unknown_citation: 0
PASS  mermaid_semicolon: 0
PASS  label_defined_twice: 0
PASS  label_missing_from_report: 0
PASS  catalogue_label_undefined: 0
PASS  undefined_label_reference: 0
doccheck exit 0
```

B1 seed 1, `train`/0, from a scratch script that calls `run_episode` and the suite's `content_digest`:

```
parent e12ba59^: B1 seed 1 content 498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc full 4be09f2cf69d649e0d9ed438256e09e624649e6039350a236e31d9c1da66629e
e12ba59:         B1 seed 1 content 498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc full bd655c75c230554b2efe98da7fae13d302c9a8b05b100b15ad052309a5b99257
test_isimulator_1_1.py:36:  "498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc",
```

The content digest is unchanged and equals the pinned 1.0 value. The full digest changes only because `config_hash` covers the new l_free and l_occ values, which B1 does not read.

### 6.2 Part 1 runs (`run BASELINE SEED VARIANT`, `train`/0), 7 in parallel

Fields: baseline, seed, variant, M-COV, M-MAPC (a), final error max, mean error, idle, stalls.

```
b2 1 row7a                 0.566 0.789 4.67 1.17 0.23 15
b2 1 row7a+drift0          1.0   1.0   0.12 0.18 0.17 0
b2 1 row7a+th0             0.631 0.905 0.57 0.37 0.42 9
b2 1 row7a+anchored        0.368 0.779 7.12 1.06 0.44 18
b2 1 row7a+stalloff        0.257 0.876 0.84 0.63 0.01 0
b2 1 row7a+drift0+stalloff 1.0   1.0   0.12 0.18 0.17 0
b2 2 row7a+drift0          1.0   1.0   0.04 0.05 0.16 1
b2 3 row7a+drift0          0.987 1.0   0.17 0.11 0.03 0
b3 1 row7a                 0.207 0.696 2.22 1.25 0.65 11
b3 1 row7a+drift0          0.999 1.0   0.22 0.16 0.21 0
b3 1 row7a+th0             0.284 0.884 0.61 0.27 0.66 7
b3 1 row7a+anchored        0.135 0.69  1.76 1.0  0.79 7
b3 1 row7a+stalloff        0.169 0.715 1.46 1.02 0.56 0
b3 1 row7a+drift0+stalloff 0.999 1.0   0.22 0.16 0.21 0
b3 2 row7a+drift0          1.0   1.0   0.19 0.12 0.22 0
b3 3 row7a+drift0          0.996 1.0   0.19 0.12 0.21 5
b2 1 eng0                  0.176 0.614 2.48 1.82 0.57 20
b3 1 eng0                  0.359 0.84  2.57 0.77 0.6  21
b2 1 drift0                1.0   1.0   0.33 0.19 0.03 1
```

B2 seed 1 `row7a`, full line: `"final_err": {"0": 1.69, "1": 0.44, "2": 4.67}, "dr_final_err": {"0": 12.46, "1": 1.39, "2": 0.68}, "sigma_xy_final": {"0": 3.77, "1": 1.9, "2": 11.41}, "sigma_th_final": {"0": 0.337, "1": 0.179, "2": 0.398}`. B3 seed 1 `row7a`: `"final_err": {"0": 2.22, "1": 1.3, "2": 1.66}, "sigma_xy_final": {"0": 1.29, "1": 1.24, "2": 4.45}`.

### 6.3 Part 2 runs and calibration

20 runs `run b2|b3 i row7a+drift0 train i S/dumps/z_b?_i.npz` and 20 runs `run b2|b3 i row7a train i S/dumps/d_b?_i.npz`, i = 1..10.

```
$ python -m tests.validation.row7b_harness calibrate S/dumps/z_*.npz   (levels line omitted)
maps 60 observed cells 116439 attained values 41 eps_free 0.01 eps_occ 0.05
L_free -0.35 k 0 n 90551 rate 0.000000 one-sided 95% CP upper 0.000033
L_occ 0.05 k 10 n 25888 rate 0.000386 one-sided 95% CP upper 0.000655
uncertain fraction of observed cells 0.000000
lowest false-free rate 0.0000 at -3.5; lowest false-occupied rate 0.0000 at 2.55
levels identical to RECORD: True 41

$ python -m tests.validation.row7b_harness calibrate S/dumps/d_*.npz
maps 60 observed cells 46508 attained values 141 eps_free 0.01 eps_occ 0.05
L_free: no attained value meets its bound
L_occ: no attained value meets its bound
lowest false-free rate 0.1047 at -3.5; lowest false-occupied rate 0.3794 at 3.5

$ python S/rates.py S/dumps/d_      (ENG-0 drift)
at L_free -0.35: false-free 0.140 of 34810; at L_occ 0.05: false-occupied 0.436 of 10714; uncertain share 0.0212
at L_free -0.4: false-free 0.139 of 34700; at L_occ 0.85: false-occupied 0.424 of 9868; uncertain share 0.0417
$ python S/rates.py S/dumps/z_      (zero drift)
at L_free -0.35: false-free 0.000 of 90551; at L_occ 0.05: false-occupied 0.000 of 25888; uncertain share 0.0000
at L_free -0.4: false-free 0.000 of 90549; at L_occ 0.85: false-occupied 0.000 of 25883; uncertain share 0.0001

$ python S/clus.py S/dumps/z_       (correlation probe, R5-127)
maps 60 free n,k 90551 0 occ n,k 25888 10
cells in (-0.35,0.85): 5  cells in [0.05,0.85): n 5 free 5
robot0 only: free n,k 29948 0 CP95up 1.00e-04 | occ n,k 8540 4 CP95up 1.07e-03
runs 20 per-run false-occ rate max 3.05e-03 runs with any false-occ 5 | runs with any false-free 0
cluster bootstrap 95th pct of pooled false-occ rate 7.19e-04
7 cells, 5 of them free at [0.05,0.85): local rate 5/5; CP95 lower 0.549

Calibration-run coverage, min / mean / max (from the run lines):
zero drift  b2 10 cov 0.997 1.000 1.000 mapc 1.000 1.000 1.000
zero drift  b3 10 cov 0.908 0.987 1.000 mapc 1.000 1.000 1.000
ENG-0 drift b2 10 cov 0.257 0.430 0.578 mapc 0.692 0.787 0.861
ENG-0 drift b3 10 cov 0.228 0.344 0.523 mapc 0.716 0.824 0.917
```

### 6.4 CS-1 singular KKT

```
$ python -m tests.validation.row7b_harness run b2 1 row7a+xy0
  File ".../e12/code/src/swarmsim/cslam.py", line 271, in _kkt
    om = np.linalg.inv(s[np.ix_(free, free)])
numpy.linalg.LinAlgError: Singular matrix

Other five pinned xy0 runs (b3 1, b2 2, b3 2, b2 3, b3 3), last line of each:
numpy.linalg.LinAlgError: Singular matrix
numpy.linalg.LinAlgError: Singular matrix
RuntimeError: Factor is exactly singular
numpy.linalg.LinAlgError: Singular matrix
{"b": "b2", "seed": 2, "variant": "row7a+xy0", "family": "train", "index": 0, "cov": 0.532, "mapc_a": 0.847, ...}
```

### 6.5 Stale text

```
$ grep -n "l_free\|L_free" architecture/ERROR_CONFIG_LOGGING.md
126:| `scenario.mapping.l_free`, `scenario.mapping.l_occ` | L_free, L_occ | P | ENG-0 | §1.4, bounded error rates against ε_free and ε_occ; row 7b (ROLE3) |
$ grep -n "B1's rule\|0\.8 m\|step 180" docs/handoffs/ROW7A_B2_B3_CHANGE_NOTE.md
26:  - L_free = L_0 + ΔL_miss and L_occ = L_0 + ΔL_hit. With these, one pass-through classes a cell free and one hit classes it occupied, which is B1's rule under the strict order that M03 requires.
40:5. **Stall rule [PROPOSED]** ... Without this rule, M02 pose errors of about 0.5 to 0.8 m near walls left robots pushing into a wall for the rest of the episode.
49:- **ROLE3 (M02 at ENG-0 drift).** On seed 1 the M04/M02 pose error of B2 reaches about 0.8 m by step 180, ...
```

## 7. Findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-125 | 2026-12-11 | P3 row 7b review | Minor | On the zero-drift record, both §1.4 bounds hold at every attained level (false-free 0 at every negative level, false-occupied ≤ 3.9e-4 at every positive level), so ε_free and ε_occ do not bind and "fewest uncertain cells" alone picks the innermost lattice points −0.35 and 0.05. The uncertain class is empty and M03's three-class rule on observed cells acts as the sign rule. The cumulative tail rates are dominated by saturated cells (89 479 at −3.5, 25 283 at 3.5), so they do not see the marginal levels: L_occ = 0.05 classes as occupied the 5 cells at levels 0.05 and 0.45, all 5 free in ground truth (local CP95 lower bound 0.549) | The owner of SOFTWARE_INTERFACES §1.4 (ROLE3, M03) proposes a clarification, for ROLE5 review and the orchestrator's record: either add a per-level condition (for example the rate of the cells that a move of the threshold adds, with a minimum n) or state that the sign-rule outcome is accepted. Until then, the config comment says the L_occ value rests on 7 cells | open (ROLE3, ROLE1) |
| R5-126 | 2026-12-11 | P3 row 7b review | Minor | The shipped configuration runs at the ENG-0 drift rates, where the configured L_free = −0.35 and L_occ = 0.05 give false-free 0.140 (of 34 810 cells) and false-occupied 0.436 (of 10 714) on the calibration seeds, against ε_free = 0.01 and ε_occ = 0.05. The note reports these rates only at the row 7a values. The procedure token `CAL-LTHR-1@train` does not carry the zero-drift condition; only the toml comment does | ROLE1 decides the common pose source (change note §2.4) before any B2/B3 run is used. Until then, every row 8 result at ENG-0 drift states that the M03 classes do not meet 107 (a). The calibration record (or ERROR_CONFIG_LOGGING §3.3) names the regime next to the procedure | open (ROLE1) |
| R5-127 | 2026-12-11 | P3 row 7b review | Low | The Clopper–Pearson bounds count cells of three fused maps per run that share scans. With one robot map per run they become 1.0e-4 (free, 0 of 29 948) and 1.07e-3 (occupied, 4 of 8 540); a run-level bootstrap gives 7.2e-4 for the occupied rate. The margins to ε stay at about 100× and 47×, so the values do not change | §1.4 defines the counting unit (one map per run, or run-level clustering) before a calibration whose bounds are close to ε | open (ROLE3) |
| R5-128 | 2026-12-11 | P3 row 7b review | Minor | CS-1 aborts the episode when q_xy = 0 and q_θ > 0, a configuration the validator accepts: 5 of 6 pinned `xy0` runs crash, 4 with `LinAlgError: Singular matrix` at `_kkt` (`np.linalg.inv` of a rank-deficient free block with a non-zero diagonal) and 1 with `RuntimeError: Factor is exactly singular` from `splu`. SOFTWARE_INTERFACES §1.1 requires a factor singular in some direction to be applied as an equality constraint in that direction; the R5-48 exact-zero test covers axis-aligned directions only | ROLE3 either handles rank deficiency of the free block (for example an eigendecomposition, with the rank rule recorded, since R5-48 chose exact zeros to avoid a tolerance), or records that q_xy = 0 with q_θ > 0 is invalid and makes the validator refuse it. Add a regression test with `xy0` | open (ROLE3) |
| R5-129 | 2026-12-11 | P3 row 7b review | Low | The heading-versus-position split rests on one arm: `th0` shows that heading drift gives the metre-scale errors and that position drift alone keeps M-COV at 0.28 to 0.67. The heading-only arm `xy0` is missing because of R5-128, so the coverage effect of heading drift alone, and whether the two add, are not measured | Re-run `xy0` on the pinned seeds after R5-128 is fixed and add the row to the factor table | open (ROLE3) |
| R5-130 | 2026-12-11 | P3 row 7b review | Low | Stale text outside the row 7b files: ERROR_CONFIG_LOGGING §3.3 line 126 still gives class P, procedure ENG-0 for `l_free`, `l_occ`; row 7a change note §2 line 26 still says "B1's rule" (R5-114); §4 line 49 says "about 0.8 m by step 180" and §3 departure 5, line 40, "about 0.5 to 0.8 m", where full-episode final errors reach 4.67 m (reproduced) and 5.02 m | ROLE1 or ROLE4 updates the four places, pointing to the row 7b change note | open (ROLE1, ROLE4) |

## 8. Board note

The brief for this review restricts the commit to this file, so STATE.md is not updated here. The orchestrator moves the ROLE5 seat to done (row 7b review, PASS) and records R5-125 to R5-130 in the register.
