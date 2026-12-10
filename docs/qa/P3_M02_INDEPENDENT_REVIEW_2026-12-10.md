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

## 6. Re-review of the fix round (2026-12-10)

**Overall verdict: PASS.** Row 2 (M02) has no open Critical or Major finding. R5-61 is closed. Three new Low findings: R5-69, R5-70 and R5-71.

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-10. **Commits reviewed:** `f6b5fa8` (ROLE3 fix round, change note §9.8) and `3388282` (orchestrator, DECISION_LOG 93; logs and board only). **Mode:** A (code). Since `9459928`, the code changes are only `cslam.py` (5 lines), `tests/unit/test_cslam_oracles.py` (new) and `tests/regression/test_r5_20_read_audit.py` (+52 lines). All mutations ran on scratch copies of `git archive 3388282 code` in `/tmp/claude-501/r5z`, never on the working tree. The reviewer fixed nothing.

### 6.1 Verdicts

| Item | Verdict | Evidence |
|---|---|---|
| R5-61: deep copy complete | **PASS** | `update` starts with `m = fresh(xi["m"])`. `fresh` copies every mapping, sequence, array, `Quantity` and dataclass and raises on any other type, so no nested object of the snapshot is shared. After this line, `update` reads ξ only through `xi["x"]` (read only, first update). It writes only into the copy, and the leaf path (`e.update`, `m["cross0"]`) writes into `m["est"]` of the copy. New m content comes from fresh objects: `np.array(p.prior)`, `_unpack` (a new array), `self.plan` entries copied with `.copy()`. No path in `update` can still alias the caller's ξ |
| R5-61: snapshot test covers the paths | **PASS**, plan path by reviewer probe | `test_update_leaves_the_input_snapshot_unchanged` passes the live ξ (not a copy) and compares `xi_hash` before and after each call. Instrumented by the reviewer, it drives 24 `_estimate` calls: 15 re-solves and 9 leaf-only extensions. It does not use a deployment plan. The plan path writes only `m.update(plan=…)` into the copy on the first update. A reviewer probe ran the same live-snapshot check for 5 updates with a plan: unchanged, `True`. The reverted fix (M11r) and four partial copies, each sharing one of `est`, `graphs`, `last_lc` and `tf_v` with the snapshot, all fail this test |
| R5-62: oracles independent and effective | **PASS**, with R5-71 | The oracles compose SE(2) poses as homogeneous matrices and propagate by central differences. They do not use the estimator's `oplus`, `between` or Jacobians. Test data are anisotropic, and headings are away from multiples of π/2. The joint covariance comes from a separate full `cslam.solve_cs1` call. That is a re-solve, not an independent solver, so the oracles check the read path and the leaf path against the solver. The solver itself is checked by the CS-1 rows of `test_cslam.py` and by probe P1. Mutants M1, M2, M6, M7, M8 and M9 are now killed. M3 and M10 survive, as in §3: neither is a defect |
| Plan-use rule, §1.1 wording | **PASS**, with R5-70 | §1.1 says that robot-side code reads the plan only as `plan[j]`, j ≠ i, in the prior-only branch of `get_transform`. It never uses the plan as its own start pose. This matches the code and DECISION_LOG 92 (a). The correction (conservative, not optimistic) matches probe P5. The measurement carries an [ESTABLISHED] tag (R5-70) |
| Plan-use static audit and its stated limit | **PASS**, with R5-69 | `test_static_plan_audit_only_get_transform_reads_plan_j` passes on the tree. It kills M6 (`plan[i]` in `get_transform`) on its own, and so does the oracle. The stated limit is not accurate (R5-69). A `getattr(…, "plan")` string is in fact flagged, because the constant `"plan"` counts as a place. The limit does not name the forms that the reviewer's probe found unflagged: a local alias (`p = m['plan']; p[i]`), `m.get('plan')[i]`, `m['plan'].get(i)` and a bare name or parameter called `plan`. Iteration, which the limit does name, is also not flagged. Inside `get_transform` and `CSlamMap.update`, which are allowed places, `m['plan'].get(i)` is an M6-shaped read that the static audit does not flag. The oracle test catches it dynamically for `get_transform` only |
| R5-66 (a): Σ_rel rotated | **PASS** | §1.3 `derive_position` now says R(θ) Σ_rel R(θ)ᵀ with θ the node's world heading. The code uses `j2[:2, :2]` of `oplus(y, o)`, which is R(θ_y) at the node's world pose. Mutant M2 is killed |
| R5-66 (b): refined status counts kernel-active closures | **PASS**, with R5-71 | §1.3 `get_transform` says this, with the attached-but-truncated case. `_refined` walks `m["active"]` only, and mutant M7 is killed. The phrase "keeps the closure at i's current solution" is not exact when `solve_cs1` leaves its active-set loop through `new in seen` (R5-71) |
| R5-66 (d): P3_BRIEFS version text | **PASS** | P3_BRIEFS row 2 now reads `IMAPPROVIDER_VERSION = "1.1"` |
| Regressions | **PASS** | Repository at `3388282`: `602 passed, 1 skipped`, which is 594 + 8 new. Code-only export: `600 passed, 3 skipped`, which is 592 + 8; the three skips are the same as in §4. The five M02 and 1.2 files: `37 passed`. Only `cslam.py` changed in `src/`, and it changed only in the `fresh` import, the copy line and one comment. doccheck 10 of 10 PASS |

**Row 2 (M02):** PASS. Every item of the §5 definition of done now passes. R5-64 is still a row 7 entry condition (DECISION_LOG 92 (d)).

### 6.2 Status of the earlier findings

| ID | Status | Basis |
|---|---|---|
| R5-61 | closed | Deep copy is in place, and the live-snapshot test kills M11r and four partial copies (§6.1). The ROLE2 M05 hardening (the write audit cannot see in-place changes) remains with ROLE2, as DECISION_LOG 92 (e) queued it. It is not part of R5-61's closure on M02 |
| R5-62 | closed | M1, M2, M6, M7, M8 and M9 are killed by the new oracles. Limits on independence are in §6.1 |
| R5-66 (a) | closed | §1.3 wording matches the code |
| R5-66 (b) | closed | §1.3 wording matches the code; the residual case is R5-71 |
| R5-66 (d) | closed | P3_BRIEFS reads 1.1 |
| R5-66 (c), (e) | open | ROLE4, not in this round |
| R5-63 | open | Part (i) is now a rule in §1.1 plus a syntactic audit (R5-69 limits it). DECISION_LOG 92 (a) corrects the direction. The M-MAPC measurement with and without the plan is still due at row 7 |
| R5-64, R5-65, R5-67, R5-68 | open | Not in this round |

### 6.3 New findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-69 | 2026-12-10 | P3 M02 re-review | Low | The plan audit states its limit as "getattr, vars or `__dict__` strings, or iteration over the whole plan". But a `getattr` string is flagged (the constant `"plan"` counts as a place), and the following are not flagged although the limit does not name them: a local alias (`p = m['plan']; p[i]`), `m.get('plan')[i]`, `m['plan'].get(i)`, and a bare name or parameter `plan`. Inside the allowed places `get_transform` and `CSlamMap.update`, these forms read `plan[i]` without the audit seeing it | ROLE3: either restate the limit in the test comment and in change note §9.8 to name these forms, or widen the scan so that it flags them. For example, flag `.get` on a plan and every `Name` bound from a plan, and treat `Name` nodes called `plan` or `deployment_plan` as plan nodes | open |
| R5-70 | 2026-12-10 | P3 M02 re-review | Low | §1.1 tags the NEES result (1.46 against 3, probe P5) [ESTABLISHED]. CLAUDE.md reserves [ESTABLISHED] for a claim with a citation to established work. P5 is one internal reviewer probe on `engineering_v0`, `Scenario("train", 0)`, 300 seeds. The structural part of the claim holds: the plan is exact while the simulator puts robots exactly on the depot centres, so T^{Wj} carries no error against Σ_{Wj}^0. The number is scoped to that probe | ROLE3: retag as [HYPOTHESIS] or [PROPOSED] with the probe's scope, or state the structural argument and keep the number as an example. Wording only | open |
| R5-71 | 2026-12-10 | P3 M02 re-review | Low | `solve_cs1` stops its active-set loop with `if new == active or new in seen` and returns `active`, the set it solved with. On the cycle exit, `new` ≠ `active`, so the returned set is not "the closures the kernel keeps at i's current solution", which is the §1.3 definition that R5-66 (b) added. Both refined status and CS-1 then depend on which state of the cycle was last. No test drives the cycle | ROLE3 with R5-68: record the cycle exit with the non-converged flag, and state in §1.3 which set counts on that exit | open |

### 6.4 Mutations, re-run on `git archive 3388282 code`

Each mutant changed one line of `cslam.py`. Each was run against the five M02 and 1.2 test files (37 tests in the repository; 36 plus 1 skip in the export).

| Mutant | Result | Killed by |
|---|---|---|
| M1 get_pose own: drop the cross terms | killed | `test_get_pose_covariances_match_numeric_propagation` |
| M2 derive_position: Σ_rel not rotated | killed | `test_derive_position_rotates_sigma_rel_into_world` |
| M3 add 1e-12 to every factor diagonal | survived | not a defect (§3) |
| M6 plan branch: T^{iW} from `plan[i]` | killed | `test_plan_branch_takes_t_iw_from_the_solve_not_from_the_plan`, static plan audit |
| M7 refined status from all attached closures | killed | `test_refined_status_counts_only_kernel_active_closures` |
| M8 `cross0` not propagated on leaves | killed | `test_leaf_extension_equals_full_resolve_including_cross0`, get_pose oracle |
| M9 Σ_δ added without rotation | killed | get_pose oracle |
| M10 first copy of a closure wins | survived | rounding-level effect (§3) |
| M11r shallow copy restored | killed | `test_update_leaves_the_input_snapshot_unchanged` |
| P-est, P-graphs, P-lastlc, P-tfv: deep copy except one nested object shared | killed (each) | `test_update_leaves_the_input_snapshot_unchanged` |

### 6.5 Commands and output

```
$ cd code && PYTHONPATH=src .venv/bin/python -m pytest -q -p no:cacheprovider          # repository, 3388282
602 passed, 1 skipped in 121.87s (0:02:01)

$ rm -rf /tmp/claude-501/r5z && mkdir -p /tmp/claude-501/r5z/export && git archive 3388282 code | tar -x -C /tmp/claude-501/r5z/export
$ cd /tmp/claude-501/r5z/export/code && PYTHONPATH=/tmp/claude-501/r5z/export/code/src .venv-python -m pytest -q -p no:cacheprovider -rs
SKIPPED [1] tests/unit/test_blas_pools.py:187: no live BLAS/OpenMP pool above one thread on this platform: []
SKIPPED [1] tests/unit/test_cslam.py:96: design documents are not in this tree (reference container copies code/ only)
SKIPPED [1] tests/unit/test_isimulator_1_1.py:81: design documents are not in this tree (reference container copies code/ only)
600 passed, 3 skipped in 122.21s (0:02:02)

$ cd code && PYTHONPATH=src .venv/bin/python -m pytest tests/unit/test_cslam.py tests/unit/test_cslam_anchoring.py \
    tests/unit/test_cslam_oracles.py tests/regression/test_r5_20_read_audit.py tests/unit/test_isimulator_1_2.py -q -p no:cacheprovider
37 passed in 5.41s

$ .venv-python /tmp/claude-501/r5z/scripts/mut.py
M1: 1 failed, 35 passed, 1 skipped in 7.14s
M2: 1 failed, 35 passed, 1 skipped in 8.07s
M3: 36 passed, 1 skipped in 6.13s
M6: 2 failed, 34 passed, 1 skipped in 4.60s
M7: 1 failed, 35 passed, 1 skipped in 5.25s
M8: 2 failed, 34 passed, 1 skipped in 4.32s
M9: 1 failed, 35 passed, 1 skipped in 4.16s
M10: 36 passed, 1 skipped in 4.04s
M11r: 1 failed, 35 passed, 1 skipped in 4.80s
P-est: 1 failed, 35 passed, 1 skipped in 4.08s
P-graphs: 1 failed, 35 passed, 1 skipped in 4.23s
P-lastlc: 1 failed, 35 passed, 1 skipped in 4.00s
P-tfv: 1 failed, 35 passed, 1 skipped in 4.35s

$ cd /tmp/claude-501/r5z/export/code && PYTHONPATH=src:. .venv-python /tmp/claude-501/r5z/scripts/probe.py
snapshot test: _estimate calls 24 re-solves 15 leaf-only calls 9
plan path, live snapshot unchanged over 5 updates: True | plan in m: True
static plan audit, getattr string: places=['cslam.py:P.act'] reads=[] -> flagged
static plan audit, local alias: places=['cslam.py:get_transform'] reads=[] -> NOT flagged
static plan audit, .get method: places=['cslam.py:get_transform'] reads=[] -> NOT flagged
static plan audit, bare parameter: places=[] reads=[] -> NOT flagged
static plan audit, attr .get: places=['cslam.py:get_transform'] reads=[] -> NOT flagged
static plan audit, iteration: places=['cslam.py:get_transform'] reads=[] -> NOT flagged
```

`.venv-python` stands for `/Users/aziz/Desktop/swarm/code/.venv/bin/python`, as in §4. The mutation and probe scripts are kept in `/tmp/claude-501/r5z/scripts` and are not committed.

### 6.6 Can row 2 close?

Yes, from the reviewer's side. R5-61 is closed and no Critical or Major finding is open. R5-69 to R5-71 are Low and do not block row 2. R5-64 remains a row 7 entry condition.

## 7. Review of the R5-64 round (2026-12-10)

**Overall verdict: PASS.** No Critical or Major finding. R5-64, R5-68, R5-69, R5-70 and R5-71 are closed. Five new Low findings: R5-72 to R5-76.

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-10. **Commits reviewed:** `cd36402` (ROLE3 round, change note §9.9), `191213d` (orchestrator, DECISION_LOG 95; logs and board only), `f97b133` (ROLE3, IMapProvider 1.2 bump, change note §9.10) and `bcb670c` (orchestrator; board and P3_BRIEFS version text). The 1.2 bump landed while the review ran, so it is included. **Mode:** A (code). The code changes since `3388282` are: `cslam.py` (sparse `_kkt`, `_gauss_newton` and the converged flag; in `f97b133` only the version constant), the new `tests/unit/test_cslam_solver.py`, the widened plan audit in `tests/regression/test_r5_20_read_audit.py`, and the five-value unpacking in two test files. Every mutation ran on scratch copies of `git archive 191213d code` in `/tmp/claude-501/r5w`, never on the working tree. The reviewer fixed nothing.

### 7.1 Verdicts

| Item | Verdict | Evidence |
|---|---|---|
| R5-64: sparse solve equals the dense solve | **PASS** | `_kkt` scatters each factor's 3 × 3 blocks as COO triplets (duplicates are summed by `tocsc`), and `_gauss_newton` factorises with `splu`. The dense reference in the test (`dense_kkt`, `dense_gauss_newton`) is the `b4ef5ed` code, line for line. Re-run on the export: 33 Gauss–Newton solves from the CS-1 tests and the six oracles, max \|y_s − y_d\| = 8.9e-16 and max relative \|Σ_s − Σ_d\| = 2.2e-16, against a criterion of about 1e-7. Mutants that put a sparse block in the wrong place are killed: the ja block on jb's columns (S2, 16 failed and 3 errors), the Aᵀ mirror in the wrong column (S3, 5 failed), the A row in the wrong row (S5, 2 failed with `Factor is exactly singular`), the gradient scattered reversed (S4, 11 failed). S1 (the H block transposed) survives and is equivalent, because Jᵀ Ω J is symmetric |
| R5-64: R5-48 exact-zero equality treatment preserved | **PASS**, with R5-74 | `zero = np.diag(s) == 0.0` is unchanged. Zero-variance components become rows of A with their Aᵀ mirror, free components enter H through Ω on the free block, and Σ is still the top-left block of the KKT inverse. Mutant Z1 (no equality rows) is killed by `test_zero_variance_components_are_equality_constraints` and four more tests. Mutant Z2 (`<= 1e-6` instead of `== 0.0`) survives every test, so the "exact" part of the rule is not pinned (R5-74). That gap predates this round: the dense code had the same test data |
| R5-64: timing claim | **PASS** | The change note's "32.2 s dense, under 1 s sparse" holds on the sparse side. Reviewer runs of `test_cs1_solve_at_3_x_200_poses_is_sparse` on the export: 0.44, 0.46, 0.34 and 0.36 s, some with the full suite running in parallel. Dense was 21.9 s in the reviewer's first review (§2, R5-64) and 32.2 s in ROLE3's run, both far above the budget. Scaling probe (one solve of `truth_graphs`, every node pair closed): 3 × 61 nodes 0.13 s; 3 × 200 0.53 s; 3 × 400 1.79 s; 3 × 600 3.63 s, with Σ 233 MB and peak RSS 766 MB |
| R5-64: O(N²) Σ recovery shortcut, for row 7 | **Acceptable** | One ENG-0 episode has at most 61 keyframes per robot (`engineering_v0.toml`, `lc_kernel` comment), so a row 7 solve has at most 3 × 61 nodes: 0.13 s and Σ about 2 MB. From 3 × 200 upward the time grows about as N², which is the dense right-hand side of the Σ recovery. The shortcut comment states the limit (O(N²) memory) and an upgrade trigger (a pilot-run profile). For s_kf = 1 runs (the §1.4 reference spacing, 600 nodes per robot at ENG-0 length) the 3 × 600 figures above apply |
| R5-64: 10 s budget on the CI runners | **PASS**, not measured on the runners | The budget is about 20 times the reviewer's arm64 time and under half of the fastest dense time measured (21.9 s), so it still separates the two. CI runs the test on `ubuntu-latest` (inside the linux/amd64 reference container, native, BLAS pinned to one thread) and on `macos-15-intel`. There is no arm64 CI job (an owner decision on the board), so arm64 is covered by the development Mac only. SuperLU and a single-threaded triangular solve do not depend on a multi-threaded BLAS. A runner 5 times slower than the development Mac would still be under 3 s. The `ros-floor` job (numpy 1.26.4, scipy 1.11.4) could not be reproduced: `pip` fails TLS in the sandbox (§7.5). `coo_matrix`, `tocsc` and `splu` exist with the same signatures in scipy 1.11 |
| R5-68: Gauss–Newton stall sets the flag | **PASS** | `converged` is true only on the `step <= convergence_tol(y)` exit and false on the `step >= prev` exit. Mutants G1 (flag starts true) and G2 (the stall exit sets true) are killed by `test_gauss_newton_stall_is_reported_by_is_healthy` |
| R5-71: active-set cycle exit | **PASS**, with R5-76 | On `new in seen` the loop returns `active`, the set y was solved with, and `gn_ok and new == active`, which is false there. Mutants C1 (flag from Gauss–Newton only) and C2 (return `new`) are killed by the cycle test |
| R5-68: flag kept on the leaf path | **PASS** in code, untested (R5-72) | The leaf branch of `_estimate` does not write `m["converged"]`, and `fresh` copies it, so a leaf extension keeps the flag of the solve it extends. Reviewer probe: first solve stalled, then 6 steps with no new robot or closure (0 re-solves, key unchanged): `converged=False healthy=False`. With mutant L1 (the leaf path sets the flag true) the same probe gives `converged=True healthy=True`, and L1 survives every test (R5-72) |
| R5-68: `is_healthy` uses the flag | **PASS** | healthy requires `conv`, and `Health.converged` reports it. Mutant H1 (healthy ignores the flag) is killed by both new tests. `m["converged"]` is always present after P0, because the first update has `solved=None` and therefore always re-solves |
| R5-71: the scripted `_norm2` cycle test | **Meaningful, within a stated scope** | The test replaces the kernel residual with a script on the solve count, so it drives the exact control flow {c} → {} → {c}. It checks the returned set, the flag, healthy and the refined status, and it kills C1, C2 and H1. It is a unit test of the exit logic. It does not show that a cycle can occur in a real SE(2) graph, or how often. ROLE3's conclusion that the linear case cannot cycle is right, but the reason given in §9.9 is incomplete (R5-76) |
| R5-69: plan audit, the earlier evasion probes | **PASS** | The six §6.5 probes, re-run on the export, are all flagged now: `getattr` string, local alias, `.get` on m, bare parameter, `.get` on the plan, iteration. The audit still passes on the tree (`reads == {PLAN_INDEX} ∪ PLAN_COPIES`) |
| R5-69: the restated limit is honest | **PASS**, with R5-73 | The limit now starts "it is syntactic", which is true, and the forms it lists are indeed unseen. Four more forms inside the allowed `get_transform` are not flagged and not listed: tuple unpacking (`p, _ = m['plan'], 0; p[i]`), the plan passed to a helper whose parameter has another name, rebinding `j` (`j = i; m['plan'][j]`), and `m['plan'].__getitem__(i)` (R5-73). §1.1 also says "local aliases" are seen, without the tuple-unpacking exception |
| R5-70: §1.1 tag and scope | **PASS** | §1.1 now gives the structural argument (robots placed exactly on the depot centres, so the plan pose carries no error against Σ_{Wj}^0), keeps NEES 1.46 as a measured example with its scope (one scenario, 300 seeds, probe P5), and tags the generalisation [HYPOTHESIS]. [ESTABLISHED] is gone from the sentence |
| Regressions | **PASS** | Export of `191213d`: `605 passed, 3 skipped`, the three skips as in §6.5. Repository at `bcb670c`: `607 passed, 1 skipped`. Export of `bcb670c`: `605 passed, 3 skipped`. The six M02 and 1.2 files on the export: `41 passed, 1 skipped`. A singular KKT now raises scipy's `RuntimeError` instead of `numpy.linalg.LinAlgError`. No code in `code/src` or `code/tests` catches either, so nothing depends on the type. doccheck 10 of 10 PASS |
| DECISION_LOG 95: IMapProvider 1.2 as MINOR | **Acceptable**, with R5-75 | Under the §10 rule as written, making healthy = true "if and only if" one more condition weakens the post-condition in the "if" direction, which the rule lists as breaking (MAJOR). DECISION_LOG 95 says so and records MINOR on two conditions, and both hold: the tightening corrects reviewed defect R5-68, and no code consumes `is_healthy` (in `code/src` it appears only in `cslam.py`; elsewhere only in tests). A MAJOR bump would have needed the agreement of the consuming roles, and there are none yet. The precedent is stated narrowly in DECISION_LOG 95, the §10 row, §1 and change note §9.10. Two texts were not brought along: the §10 rule bullets do not carry the exception, and the `is_healthy` row of ROS2_INTERFACE_CONTRACTS still lists the 1.1 diagnostics without `converged` (R5-75). `f97b133` is consistent in itself: the constant, the §1 heading, the §10 row and the version test all read 1.2, and the version test passes in the repository |

**R5-64 entry condition for row 7:** met. The sparse solve agrees with the dense reference to rounding, the R5-48 constraint path is unchanged, and the 3 × 200 regression runs in about 0.4 s against a 10 s budget.

### 7.2 Status of the earlier findings

| ID | Status | Basis |
|---|---|---|
| R5-64 | closed | §7.1: agreement, timing, mutants S2 to S5 killed. The remaining Σ-recovery shortcut is stated in the code and is acceptable for row 7 |
| R5-68 | closed | Stall flag, the `is_healthy` condition and the diagnostic are in place. G1, G2 and H1 are killed. The leaf-path test gap is R5-72 |
| R5-69 | closed | All six earlier probes are flagged. The residual forms are R5-73 |
| R5-70 | closed | Retagged and scoped as asked |
| R5-71 | closed | The cycle exit returns the solved set and sets converged = false. §1.3 `get_transform` states which set counts. C1 and C2 are killed. The reasoning gap is R5-76 |
| R5-63 | open | Unchanged by this round: the M-MAPC measurement is still due at row 7 |
| R5-65, R5-67 | open | Not in this round |
| R5-66 (c), (e) | open | ROLE4, not in this round |

### 7.3 New findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-72 | 2026-12-10 | P3 M02 R5-64 round | Low | No test checks that a leaf extension keeps the `converged` flag of the solve it extends. Mutant L1, which sets `m["converged"] = True` at the start of the leaf branch of `_estimate`, passes all 41 M02 tests, although a reviewer probe shows that it turns a stalled solve into healthy = true after six leaf-only steps | ROLE3: add a test that stalls the first solve (as `test_gauss_newton_stall_is_reported_by_is_healthy` does), then runs steps that add only leaf nodes, and asserts 0 re-solves, `m["converged"] is False` and healthy = false | open |
| R5-73 | 2026-12-10 | P3 M02 R5-64 round | Low | The widened plan audit does not flag four forms inside the allowed `get_transform`, and the stated limit (test comment, change note §9.9, §1.1) does not name them: a tuple-unpacking alias (`p, _ = m['plan'], 0; p[i]`), the plan passed to a helper whose parameter has another name, rebinding the index (`j = i; m['plan'][j]`, accepted because the index check is by name), and `m['plan'].__getitem__(i)`. §1.1 says local aliases are seen, without the tuple-unpacking exception | ROLE3: either add these four forms to the stated limit, or widen the scan (tuple targets, `__getitem__`, and an assignment to `j` inside `get_transform` counted as a read). Wording or a small scan change | open |
| R5-74 | 2026-12-10 | P3 M02 R5-64 round | Low | The R5-48 rule is "exact zero", but no test pins the exactness. Mutant Z2 (`np.diag(s) <= 1e-6` instead of `== 0.0`) passes all 41 M02 tests, and the sparse-against-dense check cannot catch it, because no test factor has a variance between 0 and 1e-6. The gap predates this round | ROLE3: add a factor with a tiny positive variance (for example 1e-12) to the equality-constraint test, and assert that it is treated as a soft factor, not as a constraint | open |
| R5-75 | 2026-12-10 | P3 M02 R5-64 round | Low | Two texts were not updated with IMapProvider 1.2. (a) The §10 "Rule for a change" bullets still classify a stricter "if and only if" condition on an output as breaking, and the MINOR exception of DECISION_LOG 95 appears only in the §10 table row, §1 and the change note. (b) The `is_healthy` row of `implementation/ROS2_INTERFACE_CONTRACTS.md` lists the 1.1 diagnostics and omits `converged` | ROLE1: add the narrow exception, or a pointer to DECISION_LOG 95, to the §10 rule bullets. Owner of ROS2_INTERFACE_CONTRACTS: add `converged` to the diagnostics of the `is_healthy` row | open |
| R5-76 | 2026-12-10 | P3 M02 R5-64 round | Low | Change note §9.9 justifies "in the linear case the loop cannot cycle" with "adding a closure to a linear least-squares problem never increases its own Mahalanobis residual". That covers a one-closure cycle only. The conclusion holds for any number of closures by a different argument. The loop is block-coordinate descent on J(y, w) = (the other factors' squared residuals) + Σ_c [w_c r_c² + (1 − w_c) c_ϱ²]. The y step minimises J exactly in the linear case, the set step minimises it for fixed y, and a strict set change strictly lowers J. So a set can repeat only through an exact tie r_c² = c_ϱ². In SE(2) the Gauss–Newton solve need not reach the global minimum of J for its set, which is why a cycle needs the nonlinearity | ROLE3: replace the reason in §9.9 with the descent argument, or tag the statement [HYPOTHESIS]. Wording only | open |

### 7.4 Mutations, on `git archive 191213d code`

Each mutant changed one place in `cslam.py`. Each was run against the six M02 and 1.2 test files (41 tests plus 1 skip on the export).

| Mutant | Result | Killed by |
|---|---|---|
| G1 Gauss–Newton flag starts true (stall reported converged) | killed | `test_gauss_newton_stall_is_reported_by_is_healthy` |
| G2 stall exit sets the flag true | killed | the same test |
| L1 leaf path sets `m["converged"] = True` | **survived** | none (R5-72) |
| C1 cycle exit flag from Gauss–Newton only | killed | `test_active_set_cycle_exit_is_not_converged_and_returns_the_solved_set` |
| C2 cycle exit returns `new` | killed | the same test |
| H1 healthy ignores the flag | killed | both new tests |
| S1 H block transposed | survived | equivalent: the block is symmetric |
| S2 ja block placed on jb's columns | killed | 16 failed, 3 errors |
| S3 Aᵀ mirror in the first constraint column | killed | 5 failed, incl. the zero-variance and sparse-against-dense tests |
| S4 gradient scattered reversed | killed | 11 failed |
| S5 A row in the first constraint row | killed | the zero-variance and sparse-against-dense tests (`Factor is exactly singular`); the pytest process then exits with status 255 inside `test_dynamic_read_audit_no_module_reads_estimate_position_or_heading`, so the run prints no summary line |
| Z1 no equality rows | killed | 5 failed, incl. `test_zero_variance_components_are_equality_constraints` |
| Z2 near-zero (≤ 1e-6) treated as exact zero | **survived** | none (R5-74) |

### 7.5 Commands and output

```
$ cd code && PYTHONPATH=src .venv/bin/python -m pytest -q -p no:cacheprovider          # repository, clean tree at bcb670c
607 passed, 1 skipped in 78.82s (0:01:18)

$ git archive 191213d code | tar -x -C /tmp/claude-501/r5w/export                       # code-only export
$ cd /tmp/claude-501/r5w/export/code && PYTHONPATH=src .venv-python -m pytest -q -p no:cacheprovider -rs
SKIPPED [1] tests/unit/test_blas_pools.py:187: no live BLAS/OpenMP pool above one thread on this platform: []
SKIPPED [1] tests/unit/test_cslam.py:96: design documents are not in this tree (reference container copies code/ only)
SKIPPED [1] tests/unit/test_isimulator_1_1.py:81: design documents are not in this tree (reference container copies code/ only)
605 passed, 3 skipped in 85.62s (0:01:25)

$ git archive bcb670c code | tar -x -C /tmp/claude-501/r5w/export2                      # code-only export, with the 1.2 bump
$ cd /tmp/claude-501/r5w/export2/code && PYTHONPATH=src .venv-python -m pytest -q -p no:cacheprovider -rs
(same three skips)
605 passed, 3 skipped in 78.57s (0:01:18)

$ cd /tmp/claude-501/r5w/export/code && PYTHONPATH=src .venv-python -m pytest -q -s -p no:cacheprovider tests/unit/test_cslam_solver.py
sparse vs dense: 33 Gauss-Newton solves, max |y_s - y_d| = 8.882e-16, max relative |Σ_s - Σ_d| = 2.220e-16
CS-1 3 x 200 poses (600 nodes, 597 closures): one sparse solve 0.44 s
4 passed in 2.09s
(three more runs of the 3 x 200 test: 0.46 s, 0.34 s, 0.36 s)

$ PYTHONPATH=src .venv-python -m pytest -q -p no:cacheprovider <the six M02 and 1.2 files>
41 passed, 1 skipped in 5.53s

$ PYTHONPATH=src:. .venv-python /tmp/claude-501/r5w/scripts/timing.py 61 200 400 600
3 x 61: nodes 183 closures 180 KKT 549 nnz 8127 solve 0.13 s converged True sigma 2 MB maxRSS 118 MB
3 x 200: nodes 600 closures 597 KKT 1800 nnz 26892 solve 0.53 s converged True sigma 26 MB maxRSS 193 MB
3 x 400: nodes 1200 closures 1197 KKT 3600 nnz 53892 solve 1.79 s converged True sigma 104 MB maxRSS 482 MB
3 x 600: nodes 1800 closures 1797 KKT 5400 nnz 80892 solve 3.63 s converged True sigma 233 MB maxRSS 766 MB

$ PYTHONPATH=src:. .venv-python /tmp/claude-501/r5w/scripts/probe_audit.py
getattr string: places=['cslam.py:P.act'] reads=[] -> flagged
local alias: places=['cslam.py:get_transform'] reads=[('cslam.py:get_transform', 'i')] -> flagged
.get method: places=['cslam.py:get_transform'] reads=[('cslam.py:get_transform', 'i')] -> flagged
bare parameter: places=['cslam.py:act'] reads=[('cslam.py:act', 'i')] -> flagged
attr .get: places=['cslam.py:get_transform'] reads=[('cslam.py:get_transform', 'i')] -> flagged
iteration: places=['cslam.py:get_transform'] reads=[('cslam.py:get_transform', '*')] -> flagged
tuple-unpack alias: places=['cslam.py:get_transform'] reads=[] -> NOT flagged
helper parameter: places=['cslam.py:get_transform'] reads=[] -> NOT flagged
rebound j: places=['cslam.py:get_transform'] reads=[('cslam.py:get_transform', 'j')] -> NOT flagged
__getitem__: places=['cslam.py:get_transform'] reads=[] -> NOT flagged
dict() copy: places=['cslam.py:get_transform'] reads=[] -> NOT flagged
attribute alias: places=['cslam.py:P.__init__'] reads=[] -> flagged

$ PYTHONPATH=src:. .venv-python /tmp/claude-501/r5w/scripts/probe_leaf.py            # export, then mutant L1
s_kf=2 nodes=(0, 2, 4, 6) re-solves after the stall: 0 key unchanged: True converged=False healthy=False
s_kf=2 nodes=(0, 2, 4, 6) re-solves after the stall: 0 key unchanged: True converged=True healthy=True

$ .venv-python /tmp/claude-501/r5w/scripts/mut.py
G1-stall-true: 1 failed, 40 passed, 1 skipped in 4.76s
G2-stall-break-true: 1 failed, 40 passed, 1 skipped in 4.71s
L1-leaf-resets-true: 41 passed, 1 skipped in 5.46s
C1-cycle-flag-gn-only: 1 failed, 40 passed, 1 skipped in 4.74s
C2-cycle-returns-new: 1 failed, 40 passed, 1 skipped in 4.64s
H1-healthy-ignores-flag: 2 failed, 39 passed, 1 skipped in 4.60s
S1-H-block-transposed: 41 passed, 1 skipped in 4.56s
S2-ja-block-at-jb-cols: 16 failed, 22 passed, 1 skipped, 3 errors in 2.18s
S3-At-mirror-wrong-col: 5 failed, 36 passed, 1 skipped in 3.46s
S4-gradient-reversed: 11 failed, 30 passed, 1 skipped in 2.39s
S5-A-row-wrong-row: s..F........................F...      (process exit 255, no summary line)
Z1-no-equality: 5 failed, 36 passed, 1 skipped in 3.40s
Z2-near-zero-equality: 41 passed, 1 skipped in 4.74s

$ /opt/homebrew/bin/python3.11 -m venv floor && floor/bin/pip install numpy==1.26.4 scipy==1.11.4 msgpack pytest
WARNING: Retrying (...) after connection broken by 'SSLCertVerificationError('OSStatus -26276')': /simple/numpy/
ERROR: No matching distribution found for numpy==1.26.4

$ python3 tools/doccheck.py
10 of 10 PASS
```

`.venv-python` stands for `/Users/aziz/Desktop/swarm/code/.venv/bin/python`, as in §4. The `dict() copy` probe is not flagged, but it is covered by the stated limit (a function's return value). The scripts are kept in `/tmp/claude-501/r5w/scripts` and are not committed.

### 7.6 Can the row 7 entry condition be recorded?

Yes, from the reviewer's side. R5-64 is closed and no Critical or Major finding is open. R5-72 to R5-76 are Low and block neither row 2 nor the row 7 entry. R5-63 (the M-MAPC measurement with and without the plan) is still due at row 7.

## 8. Review of the M02-2 round (2026-12-10)

**Overall verdict: PASS.** No Critical or Major finding. M02-2, R5-72, R5-73, R5-74, R5-75 (a) and R5-76 are closed. Three new Low findings: R5-77 to R5-79.

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-10. **Commits reviewed:** `01e389f` (ROLE3: `cslam.py`, `test_cslam_solver.py`, the plan audit comment, SOFTWARE_INTERFACES §1.1, §1.3 and §10, change note §9.9 and §9.11) and `b2793c3` (orchestrator, DECISION_LOG 97; logs and board only). **Mode:** A (code). Every mutation and probe ran on scratch copies of `git archive 01e389f code` in `/tmp/claude-501/r5v`, never on the working tree. The reviewer fixed nothing.

### 8.1 Verdicts

| Item | Verdict | Evidence |
|---|---|---|
| 1. Every CS-1 loop terminates | **PASS**, with R5-77 | cslam.py has three `while` loops. (i) `_gauss_newton`: each pass either exits or increments n. After the first step, n_max is finite whenever τ_1 > 0, and `convergence_tol` returns √ε_mach · max(1, max \|y\|) ≥ 1.49e-8 for every y: for a NaN entry, Python's `max(1.0, nan)` returns 1.0, and for an inf entry τ = inf, so the step test exits. A NaN or inf step exits before it is applied. A singular KKT raises scipy's `RuntimeError`; it does not loop. So the loop runs at most n_max ≤ 1051 passes. (ii) The `solve_cs1` active-set loop: every pass that does not return adds the set it solved with to `seen`, and that set was not in `seen`, so `len(seen)` grows by one per pass and the cap `len(seen) >= len(loops)` returns by pass L + 1 (L = 0 returns at pass 1, because the empty set is its own fixed point). (iii) `_refined` is a graph search in which each robot is pushed at most once. Mutant NaN (the finiteness exit removed) no longer hangs: on the scripted NaN the cap code raises (`math.ceil(nan)`) or stops at n_max, and both NaN cases fail. Gap: a finite step can still overflow y to inf. Then τ = inf, the step test passes, and the solve returns converged = true with a non-finite y (probe E1, R5-77) |
| 2. Gauss–Newton cap n_max = 1 + ⌈log2(s_1/τ_1)⌉ | **PASS**, with R5-78 | Soundness: with τ fixed at τ_1, a step that at least halves each pass reaches τ_1 within n_max passes, and the worst case 1 + ⌈1024 + 26⌉ = 1051 is right (√ε_mach = 2⁻²⁶). The cap is per solve and uses float64 quantities only, so no model constant and no ENG-0 key enters. Does it fire on healthy solves? No, in every case probed. CS-1, oracle and anchoring tests: 63 Gauss–Newton calls, all converged, at most 13 iterations against an n_max of 27. 3 × 61 and 3 × 200 `truth_graphs` (seeds 1 to 3, init noise 0.3): 5 or 6 iterations against n_max 24 or 25. From the odometry initialisation they take 1 iteration. 30 ENG-0 episodes (`engineering_v0`, `Scenario("train", 0)`, seeds 1 to 30, B1 controllers, each robot fed every peer graph every step, the largest solves the channel can produce): 3006 Gauss–Newton calls, all converged, at most 13 iterations, smallest margin n_max − n = 11 over calls with n ≥ 2, largest n/n_max = 13/25. Honesty of the argument: it is tagged [PROPOSED] and says the cap is not a model constant, which is true. But the observed solves converge linearly, not quadratically: per-step ratios are about 0.05 to 0.1 in typical episode solves and up to 0.40 in the 13-iteration solve, and the first ratio on the noisy-init graphs is up to 0.93. "Outside the fast local regime of Gauss–Newton" reads as a quadratic-rate claim. The 1/2 average rate is a chosen threshold, with a measured margin of about a factor 2 in iteration count (R5-78). The scripted cap test pins n_max = 27 exactly and kills the off-by-one mutant |
| 3. The `tol > 0` guard | **Acceptable** | In production `convergence_tol` is always > 0 (item 1), so the guard never disables the cap there. It exists because `test_gauss_newton_stall_is_reported_by_is_healthy` and the R5-72 test patch τ to −1 to force the stall exit, and `log2` of a negative number raises. Mutant TOLG (guard removed) fails exactly those two tests. With a patched τ ≤ 0 the cap is off and only the stall exit remains, which ends those scripted runs. The comment states the reason. A test seam in production code is a mild smell, not a defect |
| 4. Active-set cap at L + 1 passes | **PASS**, with R5-79 | The count is right: the cap returns on pass L + 1, and on that pass it still reports converged = true if the set is a fixed point. A sequence that only shrinks from the full set needs at most L + 1 passes, including the confirming pass. The returned set is the one y was solved with, as on the cycle exit. In the CS-1, oracle and anchoring tests at least one solve used exactly L + 1 passes and still returned converged = true (fixed point on the cap pass; 60 solves, none not converged). In the 30 episodes every solve took one pass (L up to 75, no closure truncated at c_ϱ = 6.5), so the cap never came near firing. The reasoning "a longer run re-admits a dropped closure, i.e. oscillates, which is the regime the cycle exit already reports" is not right as stated. A re-admission is not a repeated set. Probe E2 scripts {a, b} → {a} → {} → {b} → {b}: no set repeats, and a fixed point is reached at pass 4. The cap stops at pass 3 with {} and converged = false. The descent argument of R5-76 rules out repeats in the linear case. It does not bound the number of distinct sets by L + 1. The error is conservative (a false not-converged, never a false converged), so it is Low (R5-79) |
| 5a. R5-72 test kills L1 | **PASS** | `test_leaf_extension_keeps_the_converged_flag_of_the_solve_it_extends` stalls the first solve, runs 6 leaf-only steps, and asserts no re-solve, an unchanged key, the flag false and healthy false. Mutant L1 fails exactly this test |
| 5b. R5-74 test kills Z2 | **PASS** | `test_tiny_positive_variance_is_a_soft_factor_not_an_equality_constraint` checks a 6 × 6 KKT for a variance of 1e-12 and a 7 × 7 KKT for an exact zero. Mutant Z2 (`<= 1e-6`) fails exactly this test |
| 5c. R5-73 limit statement | **PASS** | The audit comment and §1.1 now name the four forms: tuple-unpacking alias, helper parameter with another name, `__getitem__`, and an index renamed (`j = i`). §1.1 says "local aliases bound by a plain assignment". Re-run of the §7.5 probes on this export: the same six forms are flagged and the same four are not, and the `dict()` copy is covered by "a function's return value". The statement now matches the scan |
| 5d. R5-76 block-coordinate-descent argument | **PASS** | §9.9 now gives the argument. It is correct. Write J*(w) = min_y J(y, w), which in the linear case the y step attains (a unique minimiser, because the priors make the system full rank). Then J*(w_{p+1}) ≤ J(y_p, w_{p+1}) < J(y_p, w_p) = J*(w_p) whenever the set step changes some w_c with r_c² ≠ c_ϱ². So J* strictly decreases along distinct sets, and a set can repeat only through an exact tie. The kernel keeps a closure at equality (`<= c2`), which the tie clause covers. It bounds repeats, not the pass count (see R5-79) |
| R5-75 (a) | **PASS** | The §10 rule bullets now carry the DECISION_LOG 95 exception with both conditions and the precedent. (b) is still queued for P11 |
| 6. DECISION_LOG 97: fold into 1.2 | **Acceptable** | Before this round a NaN step hung the episode, so no 1.2 output that was ever produced changes. The only observable tightening is that a solve needing more than n_max iterations, or more than L + 1 passes, now reports converged = false. That is the same kind of tightening that DECISION_LOG 95 accepted as MINOR, and both of its conditions still hold: it corrects a reviewed defect (M02-2), and `is_healthy` has no consumer in `code/src` outside `cslam.py`. 1.2 has not been pushed. §1.3 now names the non-finite and cap exits next to the stall. The version constant and the §10 row still read 1.2, and the version test passes. In the probes neither cap fired on a healthy solve. Whether it fires on the pinned seeds is measured at row 7, as DECISION_LOG 97 states |
| Regressions | **PASS** | Repository (HEAD `b2793c3`, code as at `01e389f`): `613 passed, 1 skipped`. Code-only export of `01e389f`: `611 passed, 3 skipped`, the three skips as in §7.5. This matches DECISION_LOG 97. The six M02 and 1.2 files on the export: `47 passed, 1 skipped`. The 3 × 200 solve took 0.34 s. doccheck 10 of 10 PASS |

### 8.2 Status of the findings in scope

| ID | Status | Basis |
|---|---|---|
| M02-2 | closed | §8.1 items 1, 2 and 4. Both loops are bounded. NaN, NaN2, CAPGN and CAPAS (with their off-by-one and flag variants) are killed. The overflow gap is R5-77 |
| R5-72 | closed | L1 killed |
| R5-73 | closed | The limit names the four forms, and the probes confirm it |
| R5-74 | closed | Z2 killed |
| R5-75 | (a) closed; (b) open | (b), the ROS2_INTERFACE_CONTRACTS `is_healthy` row, is queued for P11 |
| R5-76 | closed | The argument is correct. Its scope (repeats, not pass count) bears on R5-79 |
| R5-63 | open | Unchanged: the M-MAPC measurement is due at row 7 |

### 8.3 New findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-77 | 2026-12-10 | P3 M02 M02-2 round | Low | `_gauss_newton` checks that the step is finite but not that the new iterate is. Finite steps can overflow y to inf, and then `convergence_tol(y)` = inf, so `step <= tol` reports converged = true with a non-finite y. Probe E1 scripts two steps of 1e308 and gets `converged=True y finite=False`. The docstring and §9.11 say y keeps the last finite iterate. Reaching it needs steps near the float64 maximum, so it is contrived. `is_healthy` would still fail the covariance check if Σ is non-finite | ROLE3: also exit not converged when the updated y (or τ) is not finite, keeping the previous y, and add the scripted overflow case to the NaN test | open |
| R5-78 | 2026-12-10 | P3 M02 M02-2 round | Low | The [PROPOSED] argument for n_max says that a solve contracting at an average rate above 1/2 is "outside the fast local regime of Gauss–Newton". The probed CS-1 solves converge linearly, not quadratically: per-step ratios are up to 0.40 in the slowest episode solve (13 iterations against n_max 25) and up to 0.93 on the first step from a noisy initialisation. The 1/2 rate is a chosen threshold with a measured margin of about a factor 2 in iteration count, not a property of Gauss–Newton. The argument also takes τ as fixed, although τ moves with max \|y\| | ROLE3: restate the argument as a chosen average-rate threshold, give the measured margin and its scope (30 ENG-0 seeds, `train` 0, full graph sharing), and note that τ_n can differ from τ_1. Wording only. Row 7 counts the cap exits on the pinned seeds | open |
| R5-79 | 2026-12-10 | P3 M02 M02-2 round | Low | The [PROPOSED] argument for the L + 1 active-set cap (cslam.py docstring, change note §9.11) says that a run longer than L + 1 passes "re-admits a dropped closure, i.e. oscillates, which is the regime the cycle exit already reports". A re-admission is not a repeated set. Probe E2 scripts the non-repeating sequence {a, b} → {a} → {} → {b} → {b}, which reaches a fixed point at pass 4. The cap stops it at pass 3 and reports converged = false. The R5-76 descent argument excludes repeats only, not runs longer than L + 1. The error is conservative | ROLE3: state L + 1 as a chosen pass budget that can cut a non-repeating sequence and report it as not converged, and drop "i.e. oscillates". Row 7 counts the cap exits | open |

### 8.4 Mutations, on `git archive 01e389f code`

Each mutant changed one place in `cslam.py`. Each was run against the six M02 and 1.2 test files (47 tests plus 1 skip on the export), with a 300 s timeout to catch a hang.

| Mutant | Result | Killed by |
|---|---|---|
| NaN: finiteness exit removed (`if False:`) | killed | both cases of `test_gauss_newton_non_finite_step_exits_not_converged_with_the_last_finite_iterate` |
| NaN2: finiteness check moved after the step is applied | killed | the same two cases (y not finite) |
| CAPGN: Gauss–Newton cap removed | killed | `test_gauss_newton_iteration_cap_stops_a_slowly_contracting_loop` |
| CAPGN+1: `n > n_max` | killed | the same test |
| CAPGN-flag: the cap exit reports converged = true | killed | the same test |
| TOLG: `tol > 0` guard removed | killed | `test_gauss_newton_stall_is_reported_by_is_healthy`, the R5-72 test |
| CAPAS: active-set cap removed | killed | `test_active_set_loop_is_capped_at_l_plus_one_passes` |
| CAPAS+1: `len(seen) > len(loops)` | killed | the same test |
| L1: the leaf path sets `m["converged"] = True` | killed | `test_leaf_extension_keeps_the_converged_flag_of_the_solve_it_extends` |
| Z2: near-zero (≤ 1e-6) treated as exact zero | killed | `test_tiny_positive_variance_is_a_soft_factor_not_an_equality_constraint` |

A tenth candidate, which returned `new` on the cap, was malformed by the reviewer's replacement (one `return` lost its fifth value). It was discarded and is not counted.

### 8.5 Commands and output

```
$ cd code && PYTHONPATH=src .venv/bin/python -m pytest -q -p no:cacheprovider               # repository, HEAD b2793c3
613 passed, 1 skipped in 78.29s (0:01:18)

$ git archive 01e389f code | tar -x -C /tmp/claude-501/r5v/export                            # code-only export
$ cd /tmp/claude-501/r5v/export/code && PYTHONPATH=src .venv-python -m pytest -q -p no:cacheprovider -rs
SKIPPED [1] tests/unit/test_blas_pools.py:187: no live BLAS/OpenMP pool above one thread on this platform: []
SKIPPED [1] tests/unit/test_cslam.py:96: design documents are not in this tree (reference container copies code/ only)
SKIPPED [1] tests/unit/test_isimulator_1_1.py:81: design documents are not in this tree (reference container copies code/ only)
611 passed, 3 skipped in 75.92s (0:01:15)

$ PYTHONPATH=src .venv-python -m pytest -q -p no:cacheprovider <the six M02 and 1.2 files>
47 passed, 1 skipped in 5.25s

$ PYTHONPATH=src .venv-python -m pytest -q -s -p no:cacheprovider tests/unit/test_cslam_solver.py
sparse vs dense: 33 Gauss-Newton solves, max |y_s - y_d| = 8.882e-16, max relative |Σ_s - Σ_d| = 2.220e-16
CS-1 3 x 200 poses (600 nodes, 597 closures): one sparse solve 0.34 s
10 passed in 1.50s

$ PYTHONPATH=src:. .venv-python /tmp/claude-501/r5v/scripts/gn_trace.py tests
CS-1 / oracle / anchoring tests: GN calls 63, iterations min/median/max 1/1/13, n_max min/median/max 1/1/27, min slack n_max - n over n >= 2 13, exits {'converged': 63}
   tightest: n=13 n_max=27 s1=1.98 tau1=5.11e-08 rates=[0.334, 0.241, 0.161, 0.276, 0.177, 0.281, 0.202, 0.258, 0.212, 0.253, 0.214, 0.255]
   solve_cs1 calls 60, passes max 3, L max 9, min slack (L+1) - passes 0, not converged 0

$ PYTHONPATH=src:. .venv-python /tmp/claude-501/r5v/scripts/gn_trace.py timing             # one line per graph
truth_graphs 3 x 61 seed 2, init noise 0.3: iterations 5, n_max 25, rates=[0.675, 0.083, 0.003, 0.0]
truth_graphs 3 x 61 seed 3, init noise 0.3: iterations 5, n_max 24, rates=[0.849, 0.069, 0.008, 0.0]
truth_graphs 3 x 200 seed 1, init noise 0.3: iterations 5, n_max 25, rates=[0.849, 0.11, 0.01, 0.0]
truth_graphs 3 x 200 seed 2, init noise 0.3: iterations 5, n_max 25, rates=[0.721, 0.079, 0.008, 0.0]
truth_graphs 3 x 200 seed 3, init noise 0.3: iterations 6, n_max 25, rates=[0.931, 0.356, 0.05, 0.001, 0.0]
every odometry-initialised solve: 1 iteration, converged; every solve: 1 active-set pass

$ PYTHONPATH=src:. .venv-python /tmp/claude-501/r5v/scripts/gn_trace.py episodes 30       # engineering_v0, train 0
seed 1 calls 92 it 1/5/7 nmax 1/19/24 slack 12 {'converged': 92}
seed 2 calls 96 it 1/5/13 nmax 1/20/25 slack 12 {'converged': 96}
(seeds 3 to 30: every call converged; iterations at most 9; smallest slack 11, seed 30)
total 3006 Gauss-Newton calls, all converged; every solve_cs1 call 1 pass (L up to 75), none not converged
slowest: n=13 n_max=25 s1=5.91 tau1=7.01e-07 rates=[0.401, 0.133, 0.205, 0.268, 0.211, 0.239, 0.28, 0.206, 0.368, 0.224, 0.367, 0.262]

$ PYTHONPATH=src:. .venv-python /tmp/claude-501/r5v/scripts/edge.py
E1 overflow: GN calls 3 converged=True y finite=False y[0]=[inf  0. -0.]
E2 capped: passes 3 active [] converged=False

$ PYTHONPATH=src:. .venv-python /tmp/claude-501/r5w/scripts/probe_audit.py                 # on the 01e389f export
(the six forms of §6.5 flagged; tuple-unpack alias, helper parameter, rebound j, __getitem__, dict() copy NOT flagged; attribute alias flagged)

$ .venv-python /tmp/claude-501/r5v/scripts/mut.py
NaN-finiteness-exit-removed: 2 failed, 45 passed, 1 skipped in 5.18s
NaN2-check-after-apply: 2 failed, 45 passed, 1 skipped in 4.86s
CAPGN-removed: 1 failed, 46 passed, 1 skipped in 5.05s
CAPGN-off-by-one: 1 failed, 46 passed, 1 skipped in 5.01s
CAPGN-exit-reports-converged: 1 failed, 46 passed, 1 skipped in 4.68s
TOLG-guard-removed: 2 failed, 45 passed, 1 skipped in 4.57s
CAPAS-removed: 1 failed, 46 passed, 1 skipped in 4.69s
CAPAS-off-by-one: 1 failed, 46 passed, 1 skipped in 4.92s
L1-leaf-resets-true: 1 failed, 46 passed, 1 skipped in 5.25s
Z2-near-zero-equality: 1 failed, 46 passed, 1 skipped in 5.67s

$ python3 tools/doccheck.py; echo "exit $?"
files=135 reference_keys=67 labels_defined=83 catalogue_labels=83
(ten lines, each "PASS  <check>: 0", from broken_link to undefined_label_reference)
exit 0
```

`.venv-python` stands for `/Users/aziz/Desktop/swarm/code/.venv/bin/python`, as in §4. The probe outputs for `timing` and `episodes` are condensed from one report line per graph or seed. The episode probe gives every robot every peer graph at every step. That is an upper bound on the solve size, not the channel of a real run. The scripts are kept in `/tmp/claude-501/r5v/scripts` and are not committed.

### 8.6 Can the row 7 entry condition be recorded?

Yes, from the reviewer's side. M02-2 is closed: no CS-1 loop can hang, and neither cap fired on any healthy solve probed. R5-77 to R5-79 are Low and do not block the row 7 entry. R5-63 (the M-MAPC measurement) and the count of cap exits on the pinned seeds are due at row 7.
