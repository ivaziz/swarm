# P3 Independent Review: ISimulator 1.1 (P3_BRIEFS row 1a)

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-10. **Commits reviewed:** `4e6b67e` (odometry drift and loop closures), `bbcb1d5` (P1 field-set test, content digest) and `0ced686` (R5-27 keyframe gate, one draw per pair, `RelativePose.cov_xy_theta`), all by ROLE4, reviewed at HEAD `21ac6db`. **Mode:** A (code), with reviewer probes written from the specification, not from the implementation.

**Contracts checked against.** The row 1a brief in [P3_BRIEFS](../../implementation/P3_BRIEFS.md) §3; DECISION_LOG 72 and 74 to 79; CL-16 in [DESIGN_DECISIONS](../../DESIGN_DECISIONS.md); [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §1.1 (covariance blocks, pose nodes, closure rules 1 to 5), §1.4, §9 and §10; the [D-8 change note](../handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) §4; [COLLABORATIVE_SLAM](../../mathematical_model/COLLABORATIVE_SLAM.md) §9.

The reviewer did not write any of the reviewed code or text. Nothing found here was fixed by the reviewer. Every mutation was applied to a scratch copy exported with `git archive`, never to the working tree.

## 1. Verdicts on the row 1a definition of done and the review questions

| Item | Verdict | Evidence (§4 gives the commands and output) |
|---|---|---|
| `Observation` gains a robot-frame odometry increment (true increment plus drift) and a tuple of loop closures (peer, own step, peer step, SE(2) measurement, covariance blocks) | **PASS** | `simulator.py` `_odometry`, `_loop_closures`, `RelativePose`, `LoopClosure`. With zero drift, dead reckoning from the delivered increments reproduces the true pose to 4.4e-16 m (probe 2) |
| Ground truth stays on the simulator side and reaches only the M25 tap (E2) | **PASS**, with R5-39 | The generator reads `self.robots` inside `Simulator` and writes only `Observation` fields. Nothing is added to the tap (`git diff d5e0bb5 0ced686` adds no `tap.add`). The B1 seed-1 ground-truth stream has the same record count (2984) for 1.0 and for HEAD (probe 1). R5-39 covers the steps where σ = 0 |
| Each robot receives only its own measurements | **PASS** | `_odometry(i, …)` uses robot i's states and `rng_odom[i]`. `_loop_closures` appends to `out[i]` and `out[j]` only for the pair {i, j}. Probe 2 asserts `o.robot_id == i` and `lc.peer != i` for 3 robots × 400 steps × 20 seeds |
| Drift really accumulates | **PASS**, with R5-38 | Probe 2, 20 seeds, mean dead-reckoning position error 0.048, 0.188, 0.227, 0.491, 0.784 m at k = 10, 50, 100, 200, 400. Zero drift gives 4.4e-16 m. R5-38: the accumulated drift depends on dt |
| New named streams; no existing index changed | **PASS**, with R5-40 | `streams.py` diff: only `odometry_drift` (12) and `loop_closure` (13) added, `STREAM_TABLE_VERSION` 1.1 → 1.2, indices 0 to 11 untouched. `StreamFactory` keys each stream by `SeedSequence(spawn_key=(index, robot))`, so creating the new generators shifts nothing. Mutation M2 shows that one of the two stream tests cannot see sharing (R5-40) |
| `scenario.slam.*` and s_kf are class P, ENG-0, with a cited calibration method, none presented as measured | **PASS**, with R5-38 | `engineering_v0.toml` lines 341 to 376: all five have `source = "P"`, `procedure = "ENG-0"`, a comment "NOT measured or physical values" and a citation of §1.4 and the change note §4. The validator refuses P entries under `purpose = "evaluation"` (`config.py` line 213). The s_kf start value is justified by arithmetic on existing entries: v_max · s_kf · dt = 1.0 · 10 · 0.5 = 5 m < r_max = 8 m (lines 127, 37, 177). The comment "5 % per metre" is not a per-metre quantity under this model (R5-38) |
| Inverse and first-order covariance correct; Jacobian test meaningful | **PASS** | Derived independently: z' = −Rᵀ(θ)t, θ' = −θ gives x' = −c x − s y, y' = s x − c y, and ∂x'/∂θ = y', ∂y'/∂θ = −x', as in `invert`. z ⊕ z' = (0, 0, 0) to 1e-12 (probe 3). A Monte Carlo check with 200 000 samples at σ_xy = 0.05, σ_θ = 0.01 matches J Σ Jᵀ to the third significant figure (probe 3). The test uses a central-difference Jacobian of an independently written mean map on 50 random poses with full random covariances, and checks the double inverse. Mutation M3 (cross block dropped) fails it |
| `cov_xy_theta` justified and consistent with §1.1 | **PASS** | §1.1 returns every covariance over (x, y, θ) as Σ_pp (2×2, `METRES**2`), Σ_pθ (2×1, `METRES`) and Σ_θθ (`DIMENSIONLESS`). `cov_xy`, `cov_xy_theta`, `cov_theta` match shape and unit tag one for one. The inverse has a nonzero cross block (probe 3: (−3.58e-4, 4.22e-5) m for z = (3, −2, 1.1)), so without the field the propagated covariance would be truncated. `RelativePose` is new in 1.1, so a required field breaks no consumer (§10) |
| B1 content-digest test matches DECISION_LOG 74 (b) / 76 | **PASS**, with R5-41 | The reviewer's own implementation (the module's `canonical()` serialiser, top-level `run_id`, `config_hash`, `code_version` removed from the header and every record) gives `498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc` for code exported from `d5e0bb5` and for HEAD, with different full digests (`9e6ca9fd…` and `992ebbe6…`), so two different code trees were run (probe 1). §9 still states the narrower definition (R5-41) |
| The counterfactual stub test isolates the generator | **PASS** | It replaces exactly `_odometry` and `_loop_closures` with draw-free stubs. Mutation M2 (odometry drawn from `pose_noise`) fails it. Two 1.0-to-1.1 differences lie outside the stub: generator construction in `reset` (draw-free, see the stream row) and the single `channel.graph` call moved before deliveries (`Channel.graph` and `Channel.link` make no draw, `channel.py` lines 99 to 112). The pinned-value test covers both on Darwin arm64 only, as DECISION_LOG 74 (b) states |
| The P1 field-set test checks ground truth against real sources | **PASS** | `truth` is the union of every `GT_SCHEMAS` payload field and every `RobotState` field, both imported from the code, not a hand list. The check is by name. Values are covered by the statistical tests and the one-draw test, which fail if a delivered value equals the truth |
| Keyframe gate and one draw per pair (R5-27) | **PASS** | `test_closures_only_at_keyframe_steps` and `test_one_draw_per_pair_from_the_lower_id_stream` (stream state compared with a fresh stream advanced by the expected draw count; the highest id draws 0). Mutation M1 fails two tests |
| `ISIMULATOR_VERSION = "1.1"`, §9 and §10 say so, a test pins it | **PASS** | `test_version_constant_matches_section_10_table` passed. Only §9 and the §10 ISimulator row changed in `implementation/SOFTWARE_INTERFACES.md` (hunks at lines 132 to 153 and 166 to 177 of the old file) |
| Full suite green; doccheck 10 of 10 | **PASS** | `538 passed, 1 skipped` (the known BLAS skip); doccheck 10 PASS lines (§4) |

**Overall verdict: PASS.** No Critical or Major finding. One Minor (R5-38) and three Low (R5-39 to R5-41) findings, none of which blocks recording ISimulator 1.1. R5-38 must be settled before the drift parameters are calibrated, because it decides what unit the calibrated value has.

**Do R5-31 and R5-32 affect this review?** No. R5-31 concerns `get_pose` staleness between keyframe nodes in the estimator. ISimulator 1.1 delivers `odometry` at every step, so any R5-31 fix on the IMapProvider side has the input it needs. If ROLE3 instead moves closures off keyframe steps, closure rule 1 changes and ROLE4 follows (DECISION_LOG 77 (b)). R5-32 concerns CL-17 frontier matching in M22, which reads nothing from ISimulator.

**Can row 1a close?** Yes from the reviewer's side. The orchestrator records 1.1 when the remaining condition of DECISION_LOG 74 (c), the D-8 re-review PASS, holds. CI has not run on these commits.

**Scope note.** `bbcb1d5` edits `code/tests/integration/test_p1_acceptance.py`, which is outside the row 1a file list. DECISION_LOG 74 (a) authorises that edit, so it is not a finding.

## 2. Findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-38 | 2026-12-10 | P3 ISimulator 1.1 review | Minor | The odometry noise is σ_xy = `odom_drift_xy` · d_k per step, with d_k the distance of that step (§9, `_odometry`). Over a path of length D in n steps the position variance is about k² D² / n, so the drift falls with a smaller dt: same path and speed, dt 0.5 → 0.25 gives a mean final error of 0.491 → 0.352 m (ratio 0.717, 1/√2 = 0.707, probe 2). The parameter is therefore not "per metre travelled" as the change note §4 and the config comment ("5 % per metre") say, and a value taken from a platform specification or from Gazebo at another dt would be mis-scaled [HYPOTHESIS: the ratio follows the 1/√n argument; checked at two dt values only] | ROLE3 (model owner under CL-16) decides one of two forms and states it in §9 and the change note §4: (a) keep σ ∝ d_k and record that `odom_drift_*` is calibrated at the configured dt, with dt written into the calibration record; or (b) make the variance proportional to distance (σ = k √d_k), which is dt-invariant. ROLE4 implements (b) if chosen, which changes no stream and no B1 digest. A test that the accumulated drift variance does not depend on dt would pin (b) | Open |
| R5-39 | 2026-12-10 | P3 ISimulator 1.1 review | Low | Wherever a σ is zero, robot-side code receives an exact function of ground truth. σ_θ = `odom_drift_theta` · \|Δθ_true\|, so on every straight step Δθ is delivered exactly, and heading drift does not grow with distance travelled. A stationary step delivers an exact zero increment. The validator accepts `>=0` for all four σ, so a configuration with σ = 0 delivers exact relative poses. This conforms to §9 and the change note, so it is a model point, not a code defect | ROLE3 states in §9 (or §1.4) whether a distance-proportional heading term is part of the drift model, and chooses it with the M02 sensitivity sweep of the change note §4. ROLE4 (if ROLE3 so decides) tightens the validator to `>0` for runs, keeping 0 for tests through a test-only override | Open |
| R5-40 | 2026-12-10 | P3 ISimulator 1.1 review | Low | `test_new_streams_do_not_shift_existing_observations` cannot detect a shared stream: it varies only σ, and the draw count (three per robot per step) does not depend on σ. Mutation M2 (odometry drawn from `pose_noise`) passes it. Only the two B1 digest tests catch M2 | ROLE4 compares the observations with and without the generator (the stub of the B1 counterfactual test), or asserts that `rng_pose`, `rng_range` and `rng_perc` are each in the state of a fresh stream advanced by the 1.0 draw count, as the one-draw test does for `loop_closure` | Open |
| R5-41 | 2026-12-10 | P3 ISimulator 1.1 review | Low | SOFTWARE_INTERFACES §9 line 177 (at `21ac6db`) defines the B1 compatibility check as the log "with the provenance fields `run_id` and `config_hash` removed". DECISION_LOG 74 (b) and 76, and the test, also remove `code_version` from the header, and the header (with its environment block) is kept | ROLE4 aligns the §9 bullet with the definition of DECISION_LOG 76 and names the pinned platform (Darwin arm64, Python 3.14.0, NumPy 2.5.5) | Open |

## 3. Mutations

All three were applied to a scratch copy of `code/` exported from HEAD, with `PYTHONPATH` set to the copy (`swarmsim.simulator.__file__` printed to confirm), and the copy was restored and compared with `diff -q` afterwards. The version test skips in the copy, because the design documents are not exported.

| ID | Mutation | Result |
|---|---|---|
| M1 | Deliver the lower id's measurement to both robots without inverting it: `out[j].append(LoopClosure(i, self.k, self.k, z))` | `2 failed, 10 passed, 1 skipped`: `test_loop_closure_gating_and_ownership` (`assert 2.0 == -2.0 ± 1.0e-12`) and `test_one_draw_per_pair_from_the_lower_id_stream` |
| M2 | Draw odometry noise from `rng_pose[i]` instead of `rng_odom[i]` | `2 failed, 10 passed, 1 skipped`: both B1 digest tests. `test_new_streams_do_not_shift_existing_observations` passes (R5-40) |
| M3 | Return a zero cross block from `invert` | `1 failed, 11 passed, 1 skipped`: `test_inverse_covariance_matches_numerical_jacobian` |

## 4. Commands and output

All from `code/` unless stated, on Darwin arm64, Python 3.14.0, NumPy 2.5.5, with the four BLAS thread variables set to 1 for the probes.

1. Full suite: `.venv/bin/python -m pytest -q`

```
538 passed, 1 skipped in 62.24s (0:01:02)
```

2. The 1.1 tests and the P1 field-set test: `.venv/bin/python -m pytest -v -s tests/unit/test_isimulator_1_1.py tests/integration/test_p1_acceptance.py::test_robot_side_never_receives_ground_truth`

```
test_version_constant_matches_section_10_table PASSED
test_new_entries_are_required_and_known PASSED
test_odometry_is_true_increment_without_drift_and_zero_at_reset PASSED
test_odometry_noise_is_gaussian_with_configured_sigma PASSED
test_loop_closure_gating_and_ownership PASSED
test_closures_only_at_keyframe_steps PASSED
test_partition_fault_suppresses_loop_closures PASSED
test_loop_closure_noise_is_gaussian_with_configured_sigma PASSED
test_one_draw_per_pair_from_the_lower_id_stream PASSED
test_inverse_covariance_matches_numerical_jacobian PASSED
test_new_streams_do_not_shift_existing_observations PASSED
test_b1_seed1_log_content_unchanged_when_generator_is_removed PASSED
test_b1_seed1_log_content_equals_recorded_1_0_value B1 seed 1 content digest 498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc (1.0: 498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc); full digest 992ebbe66a570518e8723595a59ef6d4c8c10b9d69b3c53224ef47f9592130b4
PASSED
test_robot_side_never_receives_ground_truth PASSED
14 passed in 4.84s
```

3. Probe 1, content digest by the reviewer's own implementation, for `git archive d5e0bb5 code` and for HEAD:

```
v10   full 9e6ca9fdd4e0b553 content(own impl) 498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc n_main 2026 n_gt 2984
swarm full 992ebbe66a570518 content(own impl) 498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc n_main 2026 n_gt 2984
```

4. Probe 2 (drift, ownership, dt) and probe 3 (inverse):

```
drift: mean |p_dr - p_true| at k= {10: 0.048, 50: 0.1884, 100: 0.2273, 200: 0.4912, 400: 0.7843}
no-drift dead-reckoning max error 4.440892098500626e-16
dt=0.5: steps=200, mean final error 0.4912
dt=0.25: steps=400, mean final error 0.352
z (+) inv(z) = [0.0, 0.0, 0.0]
MC cov:
 [[ 3.776e-03 -1.480e-04 -3.590e-04]
 [-1.480e-04  2.519e-03  4.400e-05]
 [-3.590e-04  4.400e-05  1.000e-04]]
first-order:
 [[ 3.782e-03 -1.510e-04 -3.580e-04]
 [-1.510e-04  2.518e-03  4.200e-05]
 [-3.580e-04  4.200e-05  1.000e-04]]
cross block nonzero: [-3.58081432e-04  4.21626356e-05]
```

5. doccheck, from the repository root: `python3 tools/doccheck.py` gives 10 PASS lines out of 10, exit 0.

The probe scripts are reviewer scratch files and are not committed. Each probe is described above precisely enough to be rewritten: probe 1 strips the three provenance keys from the header and from each JSON record and hashes them with `monitoring.canonical`; probe 2 integrates `Observation.odometry` in SE(2) from the true start pose under a turn-and-drive command pattern and compares it with `sim.robots`; probe 3 inverts z = (3, −2, 1.1) with σ_xy = 0.05, σ_θ = 0.01 and compares with 200 000 Monte Carlo samples of the exact inverse map.
