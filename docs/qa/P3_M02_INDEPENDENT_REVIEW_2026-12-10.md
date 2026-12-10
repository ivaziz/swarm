# P3 Independent Review: M02 C-SLAM Estimator (IMapProvider 1.1) and ISimulator 1.2 (P3_BRIEFS rows 2 and 1a)

**Overall verdict: FAIL.** One Major finding (R5-61): `CSlamMap.update` changes the ξ_{i,t} snapshot it is given, in place. Findings: R5-61 Major; R5-62, R5-63 and R5-64 Minor; R5-65 to R5-68 Low. ISimulator 1.2 on its own: PASS.

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-10. **Commits reviewed:** `0e674e8` and `1acc387` (M02 by ROLE3: `code/src/swarmsim/cslam.py`, `tests/unit/test_cslam.py`, `tests/unit/test_cslam_anchoring.py`, `tests/regression/test_r5_20_read_audit.py`); `1ea3731` (ISimulator 1.2 by ROLE4: `deployment_plan()`, `tests/unit/test_isimulator_1_2.py`). The brief gave HEAD `68f7397`. While the review ran, HEAD moved to `aadfd7c` (ROLE2 `ea6c16f`, orchestrator `aadfd7c`). `git diff --stat 1acc387 aadfd7c` over the four M02 files and `git diff --stat 1ea3731 aadfd7c` over `simulator.py` and the 1.2 test are both empty. **Mode:** A (code). Reviewer probes and mutations were written from SOFTWARE_INTERFACES §1 and §9 and COLLABORATIVE_SLAM, not from the implementation.

**Contracts checked against.** [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §1 (IMapProvider 1.1), §9 (ISimulator 1.1, 1.2) and §10; [P3_BRIEFS](../../implementation/P3_BRIEFS.md) §5 and row 2; DECISION_LOG 83 and 86 to 90; [D-8 change note](../handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) §9; [COLLABORATIVE_SLAM](../../mathematical_model/COLLABORATIVE_SLAM.md) CS-1, CS-3, §3 and §9; [CONSISTENCY_AUDIT](../../reports/CONSISTENCY_AUDIT.md) E2.

The reviewer wrote none of the reviewed code or text, and fixed nothing it found. Every mutation was applied to a scratch copy exported with `git archive 68f7397 code`, never to the working tree. `git status --short` after the review shows only the two untracked `.claude/` directories that were there before.

## 1. Verdicts

| Item | Verdict | Evidence (§4 gives the commands and output) |
|---|---|---|
| `get_pose` follows the R5-44 formula | **PASS**, with R5-62 | Probe P2: frame = W and frame = own both match a central-difference propagation of the joint covariance of (y(i,0), y(i,n), δ_k) to 1.8e-11, at a scale of 1e-1. Frame = own includes the y(i,0)–y(i,n) cross term (`cross0`). The tests do not cover the frame = own covariance or the rotation of Σ_δ,k: mutants M1, M8 and M9 survive (R5-62) |
| One odometry factor per keyframe interval, composed correctly | **PASS** | δ_k = δ_{k−1} ⊕ o_k with Σ_δ,k = J_1 Σ J_1ᵀ + J_2 Σ_o J_2ᵀ. It becomes the factor at k = n + s_kf and then restarts. `test_keyframe_nodes_and_one_composed_odometry_factor_per_interval` writes the composition out by hand. Probe P2a: a leaf composed without a re-solve equals a full re-solve in mean, covariance and cross-covariance |
| Closure rules 1–6 | **PASS**, with R5-67 | Rule 1: `update` refuses a closure with k_own ≠ k_peer or off a keyframe. Rule 2: one entry per factor id. Rule 3: stored once under (min, max, k), min's copy preferred, and `test_closure_waits_for_the_peer_node_then_enters_once` sends duplicates. Rule 4: `attached()` holds a closure until both nodes are known (tested). Rule 5: not generated. Rule 6: no intra-robot factor. The rule 5 extension needs a factor id with two steps (R5-67). Preferring min's copy is untested (mutant M10 survives); the effect is at rounding level |
| CS-1 solve correct | **PASS**, with R5-64 | Probe P1 uses a noisy three-robot graph, 9 closures and its own SE(2) and finite-difference Jacobians. The gradient Jᵀr at the returned solution is at most 2.1e-7. The returned covariance matches (JᵀJ)⁻¹ to 1.7e-11. The CF and MR rows pass. The truncated-quadratic kernel removes the outlier. The dense KKT shortcut is acceptable for row 2, but its stated upgrade condition is too narrow (R5-64) |
| `derive_position` and anchoring follow CS-3 | **PASS**, with R5-62, R5-66 | p_W = y(j, node) ⊕ o_rel. Probe P3a: the covariance matches the numeric first-order propagation to 5.1e-12. It rotates Σ_rel into F_W, which §1.3 does not say (change note §9.4 item 2; R5-66). In the probe the literal "plus Σ_rel" differs by 2.5e-3 m². No test checks the covariance: mutant M2 survives (R5-62) |
| The anchoring test is meaningful | **PASS** | `test_scn11_…` checks four properties: (a) a derived position moves if and only if `graph_updates` lists its node; (b) CS-3 on the new graph; (c) rigid motion per node, as the distance between two anchors on one node; (d) movement towards ground truth that only the test knows. The simulator-driven test adds the "listed when changed" check over 60 steps and asserts that an anchor moved. It covers means only (R5-62) |
| `get_transform` prior-only behaviour, with and without the plan, matches 1.1 | **PASS**, with R5-62 | With a plan: T^{iW} comes from i's solve, T^{Wj} is the plan pose with Σ_{Wj}^0, and the cross term is zero. Status is prior-only. Without a plan, or for a j outside it, the call raises `LookupError`. Once j's graph arrives, j's own prior takes over. Without a plan, `xi_hash` of m equals 1.0. The refined covariance matches the numeric value to 1.5e-12 (P3b). The tests cannot tell whether T^{iW} comes from the solve or from the plan, because in every test the robot's start equals its plan pose: mutant M6 survives (R5-62) |
| R5-20 read audit catches robot-side reads of `estimate` after k = 0 | **PASS**, with R5-65 | Mutant M4 (`obs.estimate.x` in `update`) fails the dynamic test and the static test. Mutant M5 (`getattr(obs, 'estimate').x`) fails the dynamic test only. The static scan is syntactic, so a module that is not wired into the dynamic episode can avoid it (R5-65). The current static scan finds only `b1.py`, `StubMap.update` and `Simulator._observe`, all of them exempt |
| M05 operator form (DoD: "init and update in the M05 operator form") | **FAIL** | R5-61. `update` takes `m = dict(xi["m"])`, a shallow copy, and then changes nested objects of the snapshot it was given (`graphs`, `lc`, `last_lc`, `tf_v`, `est`). The Core passes one ξ_{i,t} snapshot to every SF-3 operator in turn, and `map` runs first. Probe P4: after one `update` with a keyframe and a closure, the input snapshot shows nodes (0, 2) and the closure, but still has v = 1. `get_pose` on it returns x = 1.5 m. ξ_{i,t} holds 0.5 m and the new state 1.0 m |
| E2, and `deployment_plan()` as robot-side information | **PASS**, with R5-63 | The plan holds the depot cell centres at heading 0, fixed at `reset` (tested). It is the known deployment area of COLLABORATIVE_SLAM §3: it is neither the tap nor map content beyond the three depot cells. The exact plan matters in two ways (R5-63). (i) It hands each robot its own exact start pose, which is better than its M04-noisy ξ_{i,0} x, and no rule or audit stops a robot-side module from using `plan[i]`. (ii) Over 300 seeds, the prior-only T^{01} from the plan has mean NEES 1.46, against 3.10 once robot 1's graph has arrived, with 3 consistent. So the stated covariance is about twice the actual error variance: the prior is conservative, not optimistic, while the accuracy is better than the model assumes. The effect lasts only until the first map-channel delivery of a peer's graph |
| R5-48 exact-zero equality treatment | **PASS** | A component is an equality constraint if and only if its diagonal variance is exactly 0.0. PSD then implies a zero row and column, and products with exact zeros stay exact in float64, so composed keyframe covariances keep the zero. The covariance is the top-left block of the KKT inverse (P1 confirms the unconstrained case). Mutant M3, which adds 1e-12 regularisation, survives, because the test tolerance is √ε·max\|y\| ≈ 1.5e-8; that difference is below the solver's own tolerance and is not a defect |
| Shortcut: dense KKT | **Acceptable for P3 row 2**, R5-64 | One solve of 3 × 200 poses takes 21.9 s, and 3 × 100 takes 2.7 s. `_kkt` adds an n × n product for every factor. A re-solve runs at every keyframe that carries a new closure, on every robot. The shortcut note names s_kf = 1 as the trigger, but long episodes at s_kf = 10 reach this size too |
| Shortcut: `PoseGraph` schema registered in `cslam.py` | **Acceptable for P3**, R5-66 | Registration happens when `cslam` is imported (`messages.SCHEMAS.setdefault`). It is marked as a shortcut, and ROLE4 owns the move (change note §9.6). Until the move, a process that sends `POSEGRAPH` without importing `cslam` gets a `MessageError` |
| F-20 tags | **PASS** | Every output is tagged: pose and offsets in `METRES` and `DIMENSIONLESS`, covariance blocks in `METRES**2`, `METRES` and `DIMENSIONLESS`, v `COUNT`, k and `since_closure` `STEP`, `derive_position` covariance `METRES**2`. Node and robot ids are labels. `graph_updates(since)` and `is_healthy(k)` check their input tags, and the plan input is checked. The four factory parameters arrive as bare configuration floats, as elsewhere in the code base |
| No invented numbers | **PASS** | The only numbers in `cslam.py` are float64 settings (√ε_mach and the PSD tie tolerance) and the 0.5 of symmetrisation. c_ϱ = 6.5, s_kf = 10 and the σ values are `ENG-0`, class P, with a calibration method. Test values are labelled test data |
| ISimulator 1.2 `deployment_plan()` (row 1a addition) | **PASS**, with R5-66 | `reset` and the plan read `_depot_poses()`. The test asserts equality with the reset poses, the unit tags, robot-id order, that the plan does not follow the robots, and that `CSlamMap.from_config` accepts it with prior-only transforms at k = 0. `test_isimulator_1_1.py` (B1 digest) and the dt-invariance test pass. §9 writes `geometry()`, but `geometry` is a property (R5-66) |
| Full suite | **PASS** | Code-only export of `68f7397`: `591 passed, 3 skipped`. Code-only export of HEAD at the time (`ea6c16f`, ROLE2's u9c test added): `592 passed, 3 skipped`. Repository at `aadfd7c`: `594 passed, 1 skipped`. The three skips in the export are the two guarded version tests and the BLAS pool probe |

**Row 2 (M02):** FAIL on R5-61 only. Every other item of the §5 definition of done passes. **Row 1a, ISimulator 1.2 part:** PASS.

## 2. Findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-61 | 2026-12-10 | P3 M02 review | Major | `CSlamMap.update` changes the ξ_{i,t} snapshot it receives: `m = dict(xi["m"])` is shallow, and the nested `graphs`, `lc`, `last_lc`, `tf_v` and `est` objects are changed in place. Every SF-3 operator after `map` in the same pass therefore reads a mixed m: in probe P4, `get_pose` returns x = 1.5 m, where ξ_{i,t} holds 0.5 m and the new state 1.0 m. This breaks §1.1 ("a caller evaluates them on its ξ_i snapshot") and the Core's "every operator reads ξ_{i,t}" | ROLE3: deep-copy m on entry (`fresh(xi["m"])`; mutant M11 shows the current tests stay green), and add a test that the input snapshot is unchanged by `update`, for example by `xi_hash` before and after. ROLE2, as a separate M05 hardening: the write audit does not detect in-place changes to the shared snapshot | open |
| R5-62 | 2026-12-10 | P3 M02 review | Minor | The covariances of the read operations are correct (P2, P3) but largely untested: mutants M1 (own-frame cross term dropped), M2 (Σ_rel not rotated), M6 (T^{iW} taken from the plan), M7 (refined status from all attached closures, not the kernel-active ones), M8 (`cross0` not propagated on leaves) and M9 (Σ_δ added without rotation) all survive the 29 tests. M9 survives because the test data use an isotropic position block. These mutants would undo the R5-44 fix without any test failing | ROLE3: add oracle tests from §1.3, by numeric propagation as in P2 and P3: get_pose own and W with a non-isotropic Σ_δ after leaf extensions, `derive_position` covariance, a plan test where the robot's start differs from its plan pose, and a refined-status case with a kernel-rejected closure |
| R5-63 | 2026-12-10 | P3 M02 review | Minor | The exact deployment plan (DECISION_LOG 86 (a)). (i) `plan[i]` gives robot i its own exact start pose, better than its M04-noisy ξ_{i,0} x, and no rule or audit stops a robot-side module from reading it. (ii) The effect is the reverse of what the log states: over 300 seeds the prior-only T^{01} has mean NEES 1.46, against 3.10 after the peer graph arrives, so the stated Σ is about twice the actual error variance. The prior is conservative in covariance and optimistic in accuracy, and it applies only until the first delivery of the peer's graph [HYPOTHESIS: the effect on M-MAPC is small when the map channel is up at the start; it is larger in fault cases that start disconnected] | ROLE1: correct the wording of DECISION_LOG 86 (a) and §9 through a new entry. ROLE3 with ROLE1: state in §1.1 that only 𝕌^map reads the plan, and only for j ≠ i, and enforce this with a static check in the style of R5-20; or add start-pose noise to the plan when a B1 digest change is accepted. Measure M-MAPC with and without the plan once row 7 wires M02 in | open |
| R5-64 | 2026-12-10 | P3 M02 review | Minor | Dense KKT: one CS-1 solve takes 0.36 s at 3 × 50 poses, 2.7 s at 3 × 100 and 21.9 s at 3 × 200. `_kkt` accumulates a full n × n product per factor. A re-solve runs at every keyframe that brings a new closure, on every robot. The shortcut's stated trigger (s_kf = 1) is too narrow: an episode of 2,000 steps at s_kf = 10 reaches 3 × 200 | ROLE3: scatter 3 × 3 blocks and use a sparse factorisation before row 7 or any pilot run. Restate the shortcut's condition in terms of node count | open |
| R5-65 | 2026-12-10 | P3 M02 review | Low | The static part of the R5-20 audit matches the `.estimate` attribute syntax only. `getattr(obs, "estimate").x` passes it (mutant M5). The dynamic part catches it only for modules wired into the test episode | ROLE3: also flag the string `"estimate"` in `getattr` and `vars`/`__dict__` access, or state the limit in the audit docstring | open |
| R5-66 | 2026-12-10 | P3 M02 review | Low | Wording and small gaps. (a) §1.3 `derive_position` says "plus Σ_rel", but the code (correctly) adds R Σ_rel Rᵀ (change note §9.4 item 2, not yet carried into §1.3). (b) §1.3 does not say that the refined status counts only kernel-active closures. (c) §9 1.2 writes `geometry()`, but `geometry` is a property. (d) P3_BRIEFS §5 still says `IMAPPROVIDER_VERSION = "1.0"`. (e) The `PoseGraph` registration depends on import order until ROLE4 moves it | ROLE3 for (a) and (b) under §10 (wording only); ROLE4 for (c) and (e); ROLE1 for (d) | open |
| R5-67 | 2026-12-10 | P3 M02 review | Low | Closure rule 5 says the past-trajectory extension "leaves this interface unchanged", but rule 3 fixes the factor id as (min, max, k) with a single step, and `update` refuses k_own ≠ k_peer. The extension therefore needs a two-step factor id, both in §1.1 and in M02 | ROLE3: amend rule 3 and rule 5 together when the extension is taken up (needed before row 3, M-MAPC (a)) | open |
| R5-68 | 2026-12-10 | P3 M02 review | Low | When Gauss–Newton stops because the step no longer decreases (`step >= prev`), it returns the iterate without any signal. A non-converged solve is then indistinguishable from a converged one in m and in `is_healthy` | ROLE3: record a converged flag in m and let `is_healthy` report it | open |

## 3. Mutations (scratch copy of `git archive 68f7397 code`)

Each mutant changed one line of `cslam.py`. Each was run against the four M02 and 1.2 test files.

| Mutant | Result | Killed by |
|---|---|---|
| M1 get_pose own: drop the y(i,0)–y(i,n) cross terms | survived | none (R5-62) |
| M2 derive_position: Σ_rel added without rotation | survived | none (R5-62) |
| M3 exact-zero: add 1e-12 to every factor diagonal | survived | none; below the solver tolerance, not a defect |
| M4 `update` reads `obs.estimate.x` | killed | dynamic audit (2 tests), static audit |
| M5 `update` reads `getattr(obs, 'estimate').x` | killed | dynamic audit (2 tests); static audit misses it (R5-65) |
| M6 plan branch takes T^{iW} from `plan[i]` | survived | none (R5-62, R5-63) |
| M7 refined status from all attached closures | survived | none (R5-62) |
| M8 `cross0` not propagated on leaf extension | survived | none (R5-62) |
| M9 get_pose: Σ_δ added without rotation | survived | none (R5-62) |
| M10 first copy of a closure wins, not min's | survived | none; rounding-level effect |
| M11 `m = fresh(xi["m"])` (the R5-61 fix) | survived | intended: the fix keeps every test green |

Two of eleven were killed. Both killed mutants are in the read audit, which works as designed for wired modules.

## 4. Commands and output

All commands ran on macOS with the project venv (`code/.venv/bin/python`). The system `python3` lacks `hypothesis`, so it cannot collect the M22 tests.

```
$ cd code && .venv/bin/python -m pytest tests/unit/test_cslam.py tests/unit/test_cslam_anchoring.py \
    tests/regression/test_r5_20_read_audit.py tests/unit/test_isimulator_1_2.py -q -p no:cacheprovider
29 passed in 3.67s

$ rm -rf /tmp/claude-501/r5y && mkdir -p /tmp/claude-501/r5y && git archive 68f7397 code | tar -x -C /tmp/claude-501/r5y
$ cd /tmp/claude-501/r5y/code && PYTHONPATH=/tmp/claude-501/r5y/code/src .venv-python -m pytest -q -p no:cacheprovider
591 passed, 3 skipped in 74.40s (0:01:14)

$ (same, git archive HEAD at the time = ea6c16f, into /tmp/claude-501/r5x)
592 passed, 3 skipped in 76.84s (0:01:16)
SKIPPED [1] tests/unit/test_blas_pools.py:187: no live BLAS/OpenMP pool above one thread on this platform: []
SKIPPED [1] tests/unit/test_cslam.py:96: design documents are not in this tree (reference container copies code/ only)
SKIPPED [1] tests/unit/test_isimulator_1_1.py:81: design documents are not in this tree (reference container copies code/ only)

$ cd code && PYTHONPATH=src .venv/bin/python -m pytest -q -p no:cacheprovider        # repository, aadfd7c
594 passed, 1 skipped in 84.19s (0:01:24)

$ PYTHONPATH=src .venv/bin/python -m pytest tests/unit/test_isimulator_1_1.py tests/unit/test_odometry_dt_invariance.py -q
15 passed in 6.94s

Probe P1-P3 (independent SE(2) maths, central-difference Jacobians):
1 CS-1 noisy: |grad|_max = 2.11e-07; max|Sigma_code - (J^T J)^-1| = 1.69e-11 (max |Sigma| 8.80e-02)
2a leaf-composed mean of last own node equals full re-solve: True ; cov: True ; cross0: True
2b get_pose(own): mean ok True; max|cov - numeric| = 1.75e-11 (scale 9.93e-02)
2b get_pose(W): mean ok True; max|cov - numeric| = 1.77e-11 (scale 1.03e-01)
3a derive_position: max|cov - numeric| = 5.12e-12; literal 'plus Sigma_rel' differs by 2.52e-03
3b get_transform refined: status refined; max|cov pp - numeric| = 1.50e-12; theta 9.63e-13

Probe P4 (R5-61; Bot from test_cslam, k = 1 -> 2 with a keyframe and a closure):
input m unchanged by update: False
nodes in snapshot before/after: (0,) (0, 2)
lc in snapshot after: [(0, 1, 2)]  v in snapshot: 1
get_pose on xi_t after map update: 1.5 before: 0.5  correct new: 1.0

Probe P5 (R5-63; engineering_v0, Scenario("train", 0), seeds 1..300, own prior from the k = 0 estimate):
300 seeds, 3 dof: mean NEES of prior-only T^01 from the exact plan = 1.46; after robot 1's graph arrives = 3.10 (consistent = 3)

Probe P6 (R5-64; truth_graphs of test_cslam, one solve_cs1):
3 robots x 20 nodes (60 poses, 57 closures): one CS-1 solve 0.03 s
3 robots x 50 nodes (150 poses, 147 closures): one CS-1 solve 0.36 s
3 robots x 100 nodes (300 poses, 297 closures): one CS-1 solve 2.71 s
3 robots x 200 nodes (600 poses, 597 closures): one CS-1 solve 21.86 s

Static R5-20 scan of the current tree:
['baselines/b1.py:B1Controller.act', 'core/stubs.py:StubMap.update', 'simulator.py:Simulator._observe']
```

`.venv-python` above stands for `/Users/aziz/Desktop/swarm/code/.venv/bin/python`. The probe and mutation scripts were kept in the reviewer's scratch directory and are not committed.

## 5. Can row 2 close?

No. The smallest unblocking change is R5-61: deep-copy m at the start of `update`, plus a test that `update` leaves its input snapshot unchanged. R5-62 to R5-68 do not block row 2. R5-64 must be fixed before row 7 or any pilot run, and R5-63 (ii) needs the DECISION_LOG wording corrected. ISimulator 1.2 can be recorded.
