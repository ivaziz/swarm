# P3 Independent Review: M03 Global Mapping (P3_BRIEFS row 3)

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-10. **Commit reviewed:** `20263f3` (M03, by ROLE3), reviewed at HEAD `fb33e6e`.

**Contracts checked against.** [P3_BRIEFS](../../implementation/P3_BRIEFS.md) §8; [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §1.1 (read rule, write path, value types of m, map version v, cell classes, observation counts, CS-2 evaluation, risk layer, planner endpoints), §1.2, §1.3 (`get_fused_map`, `get_submaps`, `get_frontiers`, `accessibility`), §1.4 and CL-18; [COLLABORATIVE_SLAM](../../mathematical_model/COLLABORATIVE_SLAM.md) CS-2; [DECISION_LOG](../../DECISION_LOG.md) 103 and 104; [D-8 change note](../handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) §11.

The reviewer did not write any of the reviewed code or text. Nothing found here was fixed by the reviewer. Every mutation was applied to a scratch copy of `code/` exported with `git archive fb33e6e code` into the session scratch directory, never to the working tree. After the mutants the copy's `cslam.py` was restored, and `git status` of the repository showed no tracked change.

**Overall verdict: PASS.** No Critical or Major finding. Findings: R5-92 Minor, R5-93 Minor, R5-94 Minor, R5-95 Minor, R5-96 Minor, R5-97 Low, R5-98 Low, R5-99 Low.

**Can row 3 close?** Its definition of done is met, so yes, subject to the orchestrator. Its acceptance criterion, M-MAPC (a) above a stated level, is fixed at row 7 (P3_BRIEFS §8) and cannot be judged here. **Smallest thing before row 7 starts:** settle the M03 record shape that M22 reads (R5-94), make the code follow the 104 (c) v rule (R5-95), and fuse once per decision rather than once per call (R5-96).

## 1. Verdicts

| Item | Verdict | Evidence (§4 gives the commands and output) |
|---|---|---|
| **Full suite** | PASS | `640 passed, 1 skipped` from `code/` (the known BLAS-pool skip) |
| **B1 content digest unchanged** | PASS | `498cdfe5e9890bcb…ff912bc` at HEAD, equal to the recorded 1.0 value |
| **1. CS-2 with ω ≡ 1** | **PASS**, with R5-92, R5-93 | |
| Per-submap clamp on entry; the stored copy unchanged | PASS | `_fuse` clips each `L_j^sub` to [L_min, L_max] before subtracting L_0, then clips the sum; `m["sub"]` is not written. ROLE3's A19 #13 test pins it |
| Own submap clamped in its update | PASS | `_integrate` ends with `np.clip(..., l_min, l_max)` |
| Nearest-cell resampling, lower index on a boundary | PASS, with R5-93 | `_fuse` reads the cell through `motion._index`, the exact rule of §1.1 Endpoints. Probe P2 (start on a cell corner) gives the lower-index answer. No test pins it: mutant N1 (floor, upper index) passes the suite |
| Direction of T^{jW} | PASS, with R5-92 | x_j = R(−θ)(c − t): `ct·dx + st·dy`, `−st·dx + ct·dy`. Probe P1 (peer rotated by π/2) puts its ray on exactly the world cells it crossed. No test pins it: mutant N2 (R(+θ)) passes the suite |
| Outside j's grid: L_0 and count 0 | PASS | `ok` mask; cells outside add nothing to `acc` or `cnt` |
| No double counting under replication and relay | PASS | Receiver keeps the highest version per origin and replaces it (`p.version > old["v"]`). Mutant N3 (any delivery replaces) is killed by the Hypothesis test. Probe P3: a second copy of the same version leaves v unchanged |
| Submap geometry: side and origin | PASS | side = 2·⌈√(rows² + cols²)⌉ + 1 (137 on 48 × 48), odd, lower-left corner at −side·ℓ/2, so the origin of F_i is the centre of cell (side − 1)/2. Every world cell centre is at most √(rows² + cols²)·ℓ from a start inside the world, which is less than (⌈√(rows² + cols²)⌉ + ½)·ℓ, so the grid covers the world for any start heading |
| **2. Cell classes, frontiers, risk layer** | **PASS** | |
| Four classes | PASS | unobserved n_W = 0; occupied L ≥ L_occ; free L ≤ L_free; uncertain otherwise. The factory rejects entries outside L_min ≤ L_free < L_0 < L_occ ≤ L_max |
| Frontier definition, 8-connected clusters, minimum size | PASS | Edge neighbours only (mutant N6, 8-neighbour test, killed); `ndimage.label` with a 3 × 3 structure; size filter tested |
| Frontier ids deterministic from content | PASS | SHA-256 of `argwhere` (row-major, so sorted by (row, column)) as `>u4`. ROLE3's test checks the spec digest; probe P7 gives equal ids for equal cells at different v |
| Centroids in F_W | PASS | mean of ((col + ½)ℓ, (row + ½)ℓ), the same cell-centre convention as `_fuse` and `motion._index` |
| Risk layer u, r ≡ 0, l; the link record | PASS, with R5-95 | u = ¬(occupied ∨ free); r = 0 (CL-18); l = (s > 0) ∧ (d < q_comm · s). The record counts the step in the cell of x (from `get_pose(W)`) and a step with a delivery from any sender ≠ i on any channel. Mutant N4 (own messages count) survives but is equivalent on the simulator, whose channel never delivers to the sender |
| **3. `accessibility` against `motion.plan` on the fused grid** | **PASS**, with R5-94 | `plan_path(occ, u, r, l, ℓ, λ_path, a, b)` on the same `_layers`; ROLE3's Hypothesis test compares with an independent rebuild of the layers. The record shape does not match what M22 reads (R5-94) |
| **4. E2 and the audits** | **PASS**, with R5-98 | `cslam.py` reads only `obs.scan_*`, `odometry`, `loop_closures`, `estimate.range_ok` and the map-channel payloads; no simulator map or tap. Mutant N7 (`_integrate` reads `obs.estimate.x`) is killed by the static R5-20 audit alone. Mutant N8 (`_fuse` reads `m["plan"][m["me"]]`) is killed by the static plan audit. The `plan_path` alias only removes the false positive on `motion.plan`; every deployment-plan form the audit saw before is still seen. The dynamic audit does not run the M03 paths (R5-98) |
| **5. `Submap` payload** | **PASS**, with R5-97, R5-99 | Schema: int origin and version (bool rejected), strictly increasing int cells, finite float log-odds, int counts ≥ 1, equal lengths; numpy ints and int log-odds are rejected (probe P5). Cell index ≥ side² ignored, side² − 1 accepted. A submap that arrives before its graph enters no fusion until the graph arrives (probe P6). v moves on a submap-only delivery (probe P3) but no test pins it (R5-97) |
| **6. Cost** | **PASS for the copies; Minor finding on the reads (R5-96)** | §3 |
| **7. Departures §11.3 under DECISION_LOG 104 (c)** | **PASS**, with R5-95 | §2 |

## 2. The departures of change note §11.3

1. **Configuration entries at row 7.** Accepted in 104 (c). No defect is hidden: the factory takes the entries all together or not at all and validates every order and range condition of §1.4. The brief's "L_free and L_occ read from the configuration" moves to row 7 with them.
2. **v and the link record.** Probe P4 confirms the gap: at k = 1 and k = 3 (no scan, no keyframe) the link record changes while v does not, so two `accessibility` calls at the same v can differ in the l component. That breaks the §1.3 promise that a result carries the version it was computed from, and with it the R5-19 "same version, same path" condition. 104 (c) changes the wording only. The code must follow, and the change has a side effect that the decision does not mention (R5-95).
3. **Origin at a cell centre.** Correct, and it does not change the boundary rule. It removes the systematic one-cell shift only when the start pose is on a cell centre with heading 0. Under a noisy start estimate the alignment is approximate anyway. Probe P2 shows that a start on a cell corner still follows the lower-index rule.
4. **Rigid submaps.** Accepted as the D15 minimal variant. One more consequence: each scan enters at the own-frame pose of the solve current at that step, so contributions taken before and after a CS-1 correction are placed with different estimates of the same chain. This is the M-MAPC (a) limit that 104 (c) says row 7 measures. No interface rule is broken.
5. **Quarter-cell sampling.** Same step as B1. The rule differs from B1 in two harmless ways: R5-21 counts per ray, so a cell crossed by several rays of one scan gets several ΔL_miss (B1 adds once per scan), and a ray shorter than one step touches no own cell. Both are consistent with §1.1. The sampling uses `floor` (upper index on a boundary) where the CS-2 read uses the lower index. §1.1 governs only the read, so this is a note, not a finding.

## 3. Cost (item 6)

Measured on the 48 × 48 engineering map, seed 3, `Scenario("train", 0)`, three robots running a scripted mover that broadcasts graphs and submaps, with the M03 entries of `test_m03.py` (test data, not model values), macOS arm64:

| Quantity | Value |
|---|---|
| Submaps held by robot 0 after 40 steps | 3, side 137, 900 912 bytes |
| `fresh(m)` (one copy of m) | 0.25 ms |
| Wall time per simulator step, 3 robots | 12.8 ms (M02 only) and 21.1 ms (M02 + M03) |
| `get_fused_map`, `get_frontiers`, `accessibility` | 58.7 ms, 58.5 ms, 84.1 ms per call |
| One M22 bid round (1 `get_frontiers` and 1 `accessibility` per frontier), 4 frontiers | 292 ms |
| `Submap` wire size per origin after 40 steps | 1 717 to 1 895 characters |

**The copies are acceptable.** About 11 copies of m per step cost about 2.8 ms per robot, and the whole M03 write path adds 8.3 ms per step for three robots. Over a 600-step episode (61 keyframes at s_kf = 10) that is about 5 s.

**The reads are not cheap.** Every read fuses L_W again, at about 58 ms, and M22 calls `accessibility` once per frontier. The bid round above cost 292 ms with 4 frontiers, and its cost grows linearly with the frontier count. If row 7 runs one bid round per robot per step, an episode costs 3 × 600 rounds. At 4 frontiers that is about 9 minutes, and more as frontiers multiply [HYPOTHESIS: the frontier count and the round schedule k_r at row 7 are not known; k_r is class R and waits for the owner]. That is a row 7 schedule risk, not a correctness defect (R5-96).

## 4. Findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-92 | 2026-12-10 | P3 M03 review | Minor | No test pins the direction of T^{jW} in CS-2 for a rotated peer. Mutant N2 replaces R(−θ) with R(+θ) in `_fuse` and passes the suite (`42 passed` on `test_m03.py`, the R5-20 audit and `test_cslam.py`). The rotated peers in the tests are checked only against `_fuse` itself or against their own copies | ROLE3: add a test with a peer at heading π/2 whose single ray must appear on named world cells (probe P1 of §5.3: column 6, rows 4 to 6 ΔL_miss, row 7 ΔL_hit, no other cell touched), and show N2 fails it | open |
| R5-93 | 2026-12-10 | P3 M03 review | Minor | No test pins the lower-index boundary rule of the CS-2 resampling (§1.1 R5-22 (c)). Mutant N1 (floor, so upper index) passes the suite, because every test robot starts on a cell centre, where after the §11.3 item 3 change no world centre falls on a submap boundary | ROLE3: add the probe P2 case (start (1.0, 2.5, 0), one ray of range 2.6 along +x; the hit shows in world column 4, not 3) and show N1 fails it | open |
| R5-94 | 2026-12-10 | P3 M03 review | Minor | The M03 output records do not have the shape that M22 (row 6, PASS) reads for the same §1.3 rows. `analytic_bids` reads `f.centroid`, `acc.reachable`, `acc.length` and `acc.risk`. M03's `Frontier` has `x` and `y`, and `Access` nests a `PlanResult` under `result`. With M03's functions bound to m and no renaming, `analytic_bids` raises `AttributeError: 'Frontier' object has no attribute 'centroid'`. §1.3 names the outputs but not the attribute names, so neither module breaks the frozen text, but the two cannot be connected as they stand | ROLE1: fix one record shape for the `get_frontiers` and `accessibility` outputs, either in M03 (a `centroid` pair and flat `reachable`, `length`, `risk`, components, `v`) or in the row 7 provider adapter, which is needed anyway because M03 exposes functions of m while M22 calls provider methods. Then add a test that runs `analytic_bids` on M03 outputs | open |
| R5-95 | 2026-12-10 | P3 M03 review | Minor | The DECISION_LOG 104 (c) v rule needs a matching code change and has a side effect that the decision does not state. Probe P4: steps k = 1 and k = 3 (no scan, no keyframe) change `link_s` while v stays 1 and 2, so `accessibility` can change at a fixed v. Once v must also move with the link record, it moves at every step with x inside the grid. It then counts steps rather than map changes, `graph_updates(since)` gaps grow to one per step, and the H_v calibration of §1.4 (the largest version gap between consecutive `graph_updates` calls) changes meaning | ROLE3: increment v in `update` when the link record changes, with a test from probe P4. ROLE1: in the same §1.1 edit, state the effect on v and on H_v, or keep the link record out of v and say that the l layer is versioned by the step index k instead | open |
| R5-96 | 2026-12-10 | P3 M03 review | Minor | Each read fuses L_W again, at 58.7 ms on 48 × 48, mostly in the exact `motion._index` per cell. `accessibility` takes 84.1 ms, and one M22 bid round with 4 frontiers takes 292 ms, linear in the frontier count. Copying m is not the bottleneck (0.25 ms per copy) | ROLE3: compute the fused layers once per m and reuse them for every read in a decision, keyed on content and not on v until R5-95 is settled, or vectorise the exact resampling. ROLE4: time one row 7 episode with the real round schedule before the engineering runs are booked | open |
| R5-97 | 2026-12-10 | P3 M03 review | Low | No test pins that a delivery that changes only a submap moves v. Mutant N9 (no `changed = True` on a stored copy) passes the suite, because every test that delivers a submap also delivers a graph or scans in the same step. Probe P3 shows that the code is correct | ROLE3: a test that delivers a submap alone and checks v + 1, then v unchanged on a repeated copy | open |
| R5-98 | 2026-12-10 | P3 M03 review | Low | The dynamic R5-20 read audit runs `CSlamMap` without the M03 entries and broadcasts graphs only, so scan integration, `Submap` deliveries and the link record are covered by the static audit alone. The static audit does catch a position read in `_integrate` (mutant N7) | ROLE3 or ROLE4: run the dynamic audit episode once more with the M03 entries and `submap_payloads` broadcast | open |
| R5-99 | 2026-12-10 | P3 M03 review | Low | `submap_payloads` resends every observed cell of every submap it holds at each send, own and relayed. There are no deltas. After 40 steps a payload is about 1.8 k characters per origin, and it grows with each submap's observed area. Map-channel load has not been checked against the communication budget | ROLE4 at row 7: log map-channel bytes per step in the engineering runs. ROLE3: a delta or a send period only if that log shows a problem | open |

## 5. Commands and output

### 5.1 Suite and digest (working tree at `fb33e6e`)

```
$ cd code && .venv/bin/python -m pytest -q -x
640 passed, 1 skipped in 116.84s (0:01:56)

$ .venv/bin/python -m pytest -q -rs -s tests/unit/test_isimulator_1_1.py -k "b1_seed1"
B1 seed 1 content digest 498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc (1.0: 498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc); full digest 1322d28b…2f38
2 passed, 11 deselected in 6.25s

$ .venv/bin/python -m pytest -q -rs tests/unit/test_m03.py tests/regression/test_r5_20_read_audit.py -s
M03 on the simulator, 30 steps, robot 0: observed 91 cells, occupied class 17 (3 free in truth), free class 74 (1 occupied in truth), frontiers 4
M02 cost: repr size of m after 60 steps = 16671 characters, 19 nodes
22 passed in 7.15s
```

The simulator figures of change note §11.4 (91, 17 with 3, 74 with 1, 4) are reproduced.

### 5.2 Mutants (scratch copy; none of them is one of ROLE3's M1 to M5)

Tests run per mutant: `tests/unit/test_m03.py tests/regression/test_r5_20_read_audit.py tests/unit/test_cslam.py`, with `-x`. Unmutated: `42 passed in 7.74s`.

```
N1 boundary to the upper index in _fuse (floor instead of motion._index): SURVIVED | 42 passed in 6.92s
N2 rotation of T^{jW} transposed in _fuse (sign of sin flipped): SURVIVED | 42 passed in 7.29s
N3 any newer delivery replaces, version ignored: KILLED | FAILED tests/unit/test_m03.py::test_no_double_count_under_replication_and_relay | 1 failed, 5 passed in 5.19s
N4 link record counts the robot's own messages as peer deliveries: SURVIVED | 42 passed in 7.25s
N5 hit cell also counted as a pass-through of the same ray (no setdiff): KILLED | FAILED tests/unit/test_m03.py::test_one_ray_adds_miss_to_passed_cells_and_hit_to_the_end_cell_once | 1 failed in 1.21s
N6 frontier neighbour test 8-connected instead of edge neighbours: KILLED | FAILED tests/unit/test_m03.py::test_frontiers_follow_the_written_definition | 1 failed, 6 passed in 1.51s
N7 E2: _integrate reads Observation.estimate position: KILLED | FAILED tests/unit/test_m03.py::test_one_ray_adds_miss_to_passed_cells_and_hit_to_the_end_cell_once | 1 failed in 1.18s
N8 plan audit: _fuse reads the own plan pose: KILLED | FAILED tests/regression/test_r5_20_read_audit.py::test_static_plan_audit_only_get_transform_reads_plan_j | 1 failed, 18 passed in 5.98s
N9 v does not move on a submap delivery: SURVIVED | 42 passed in 7.20s
```

N7 against the R5-20 audit file alone:

```
FAILED tests/regression/test_r5_20_read_audit.py::test_static_read_audit_only_allowed_places_touch_estimate
1 failed, 7 passed in 5.98s
```

N4 is equivalent on the simulator: `channel.py` skips `rid == msg.sender` for every message. The survivors N1, N2 and N9 are R5-93, R5-92 and R5-97.

### 5.3 Specification probes (written from §1.1 to §1.3; `test_m03.Bot` used only to drive `update`)

At HEAD:

```
P1 rotated peer, world column 6 rows 3..8: [0.0, -0.4, -0.4, -0.4, 0.9] counts [0, 1, 1, 1, 1] OK
P1 cells off the ray touched: 0
P2 boundary, world row 2 cols 0..5: [0.0, -0.4, -0.4, -0.4, 0.9, 0.0] OK (lower index)
P3 v after a submap-only delivery: 2 -> 3 OK
P3 v after the same copy again: 3 OK
P4 k=1 v=1 l(2,1)=True s=4; k=3 v=2; link_s changed every step, v rule does not move for it
P5 bool cell rejected: MessageError
P5 numpy int64 cell rejected: MessageError
P5 int log-odds rejected: MessageError
P5 version bool rejected: MessageError
P5 cell = side^2 ignored, side^2 - 1 kept: [0, 1]
P6 fused count before/after the graph: 0 4
P7 ids equal across v: True v 1 2
```

(The P1 label prints "rows 3..8"; the grid has 8 rows, so the values are rows 3 to 7.) With N1 and N2 applied together on the scratch copy, the same probes give:

```
P1 rotated peer, world column 6 rows 3..8: [-0.4, -0.4, 0.0, 0.0, 0.0] counts [1, 1, 0, 0, 0] WRONG
P1 cells off the ray touched: 3
P2 boundary, world row 2 cols 0..5: [-0.4, -0.4, -0.4, 0.9, 0.0, 0.0] WRONG
```

### 5.4 Cost and record-shape probes

```
wall per sim step, 3 robots, 40 steps: M02 only 12.8 ms, M02+M03 21.1 ms
submap side 137, submaps held [0, 1, 2], bytes 900912 (0.90 MB)
fresh(m): 0.25 ms
get_fused_map 58.7 ms; get_frontiers 58.5 ms; accessibility 84.1 ms
submap payload wire chars: [1895, 1717, 1718]
one bid round on robot 0 after 40 steps: 4 frontiers, 292 ms (1 get_frontiers + 4 accessibility, each fusing L_W again)
analytic_bids on M03 records: AttributeError: 'Frontier' object has no attribute 'centroid'
```

An earlier run of the same probe gave 12.9 ms and 21.5 ms per step and 57.9, 58.3 and 83.7 ms per read.

### 5.5 Scope of `20263f3`

`git show --stat 20263f3`: `code/src/swarmsim/cslam.py`, `code/tests/unit/test_m03.py` and `docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md`. All three are in the brief's file list. There is no signature change: the new public names (`Submap`, `submap_payloads`, `get_submaps`, `get_fused_map`, `get_frontiers`, `accessibility`) are additive, and the M02 operations are unchanged.

## 6. Re-check of the fix round

(The brief asked for this as §5. §5 already holds the commands of the first review, so the re-check is §6.)

**Scope.** ROLE3's fix round `750a302` (change note §12, DECISION_LOG 105 (a) and (b)), held at `c6ec784`. Only R5-92 to R5-96 are re-checked. R5-97 to R5-99 are deferred by DECISION_LOG 105 and stay open.

**Overall verdict: PASS.** No Critical or Major finding. The code of all five findings is fixed. One Minor finding is new, against the claim tag of the §1.1 sentence (R5-100). Two Low findings are new: the read-only memo and the completeness of its key are not pinned by a test (R5-101), and the R5-95 test passes only through a memo hit (R5-102).

### 6.1 Status of R5-92 to R5-96

| ID | Status | Evidence (§6.3) |
|---|---|---|
| R5-92 | **closed** | Mutant N2 (R(+θ) in `_fuse`) is killed by `test_cs2_rotated_peer_ray_lands_on_the_world_cells_it_crossed`. The test names the world cells (column 6, misses on rows 3 to 5, hit on row 6, nothing else touched). It does not use `_fuse` as its own oracle |
| R5-93 | **closed** | Mutant N1 (floor, upper index) is killed by `test_cs2_start_on_a_cell_corner_reads_the_lower_index` (start x = 1.0, hit at world column 4) |
| R5-94 | **closed** | `Frontier` has `centroid`. `Access` has the flat §1.3 fields (`reachable`, `length`, `risk`, three components, `v`), and they match §1.3 rows `get_frontiers` and `accessibility`. `test_analytic_bids_run_on_m03_records` runs M22's `analytic_bids` on real M03 records. No caller or text needs the planner path: in `code/src` and `code/tests`, nothing reads `.result` or `Frontier.x`/`.y`. M23 plans its own path with `motion.plan` (R5-19), and no Markdown file says that `accessibility` returns a path |
| R5-95 | **closed in code; the tag of the sentence is R5-100** | The snapshot `m["link_l"]` is taken under `if m["v"] != v0`, after the link record has counted this step. v moves only in `update`, so the snapshot follows every v change and only those. Mutant S1 (snapshot at every update) and S2 (snapshot only at the first update) are killed. With the memo off, the R5-95 test still passes at HEAD. The §1.1 sentence describes the code correctly, and the v rule text (§1.1, "Map version v") is unchanged, as 105 (b) requires. The [APPROVED] tag is not justified (R5-100) |
| R5-96 | **closed**, with R5-101 and R5-102 (Low) | Key complete: no stale hit at HEAD on five constructed pairs, and each mutant that drops one key input (K1 to K5) gives a stale hit on its own pair. Reads pure: m is byte-identical (pickle) after all four reads. M05 write audit and R5-20 read audit pass. The 16-entry bound holds with 3 robots: 60 decisions over 20 steps cost exactly 60 fusions. Costs of change note §12.3 are reproduced. The memo arrays are read-only only at the flag level (R5-101) |

### 6.2 Notes on the items

1. **Key completeness (R5-96).** `_fuse`, the classes and the risk layer read the following: the `cfg` entries (cell size, side, rows, cols, L_0, L_min, L_max, l_occ, l_free); for each j in sub ∩ est, `est[j]["mean"][0]`, `sub[j]["L"]` and `sub[j]["n"]`; and `m["link_l"]`. All of them are in the key. The stream has no ambiguity. The `repr` of `cfg` contains no bytes 0x00 or 0x01. `link_l` has rows · cols bytes, and each robot block has 8 + 24 + 16 side² bytes. All these lengths are fixed by `cfg`, which is itself in the key. A float/int difference in a `cfg` entry, or θ against θ + 2π, changes the key without changing the result. That costs a miss, never a stale hit. The robot id j in the key is redundant: mutant K6 (j dropped) is equivalent, because with ω ≡ 1 the fusion does not depend on which id carries a block. My attempts at HEAD found no stale hit. The only way I found to poison the memo goes through its arrays (R5-101).
2. **Purity.** A read is a function of m and of the memo. The memo holds f(key), and the key is computed from m at every call. So a read is still a pure function of m, as long as nobody writes into a memo array (R5-101). The memo is shared by every robot in the process. Robot i can receive arrays computed from j's m only when every input is byte-equal, and then the result is the same. No information passes between robots, and no master is involved.
3. **Audits.** The memo is outside ξ, so the M05 write audit does not see it, and it should not: the memo changes no output. The R5-20 static and plan audits pass unchanged (the R5-20 audit file is part of the 107-test run in §6.3).
4. **Bound.** One entry is 48 384 bytes on 48 × 48, so 16 entries take 0.77 MB. Eviction is FIFO, not LRU. With 3 robots, each decision adds at most one entry per robot, so an entry outlives its own decision by about five steps. The measured 60 fusions for 60 distinct m show that no entry is evicted inside a bid round. No module in `code/src` uses threads.
5. **Cost.** At `e1ae91c` I measure 56.8, 56.6 and 57.3 ms per read and 287 ms per 4-frontier round. After the fix, the first read costs 57.4 to 58.7 ms and a repeat 0.74 to 1.52 ms. One round costs 65.0 ms on first use and 7.5 ms on repeat, against change note §12.3: 57.4/57.7/58.5/290 before, and 58.3/57.9/58.7/63.3 first, 0.71/0.87/1.50/6.0 repeat. My round copies m five times, at about 0.25 ms per copy (§5.4). The 84.1 ms for `accessibility` in §5.4 does not recur at `e1ae91c`. The first read at a new v still costs one full fusion, so the row 7 timing item for ROLE4 under R5-96 stands.

### 6.3 Commands and output

```
$ cd code && .venv/bin/python -m pytest -q -x
645 passed, 1 skipped in 111.00s (0:01:51)

$ .venv/bin/python -m pytest -q -p no:cacheprovider <the R5-20 read audit, test_audit_defects, test_core_invariants,
    test_m03, test_allocation_cl17, the CL-17 counts integration test>
107 passed in 11.18s
```

Mutants on a scratch copy (`git archive HEAD code`). Each mutant runs against the M03 unit tests, the R5-20 read audit and the cslam unit tests, with `-x`. Unmutated: `47 passed in 7.38s`.

```
N1 floor (upper index) in _fuse: KILLED | FAILED tests/unit/test_m03.py::test_cs2_start_on_a_cell_corner_reads_the_lower_index | 1 failed, 15 passed in 1.91s
N2 R(+theta) in _fuse: KILLED | FAILED tests/unit/test_m03.py::test_cs2_rotated_peer_ray_lands_on_the_world_cells_it_crossed | 1 failed, 14 passed in 1.79s
K1 key drops link_l: SURVIVED | 47 passed in 7.06s
K2 key drops est mean: SURVIVED | 47 passed in 6.97s
K3 key drops submap n: SURVIVED | 47 passed in 7.04s
K4 key drops submap L: SURVIVED | 47 passed in 7.07s
K5 key drops cfg: SURVIVED | 47 passed in 7.01s
K6 key drops robot id j: SURVIVED | 47 passed in 7.04s
S1 snapshot at every update: KILLED | FAILED tests/unit/test_m03.py::test_link_record_enters_accessibility_only_at_a_v_change | 1 failed, 11 passed in 1.78s
S2 snapshot only at the first update: KILLED | FAILED tests/unit/test_m03.py::test_risk_layer_u_r_l - assert not np.True_ | 1 failed, 9 passed in 1.72s
S3 reads use the live link record: SURVIVED | 47 passed in 6.99s
W1 memo writable and get_fused_map without copy: KILLED | FAILED tests/unit/test_m03.py::test_reads_reuse_one_fusion_per_input_and_stay_pure | 1 failed, 13 passed in 1.74s
W2 memo arrays left writable: SURVIVED | 47 passed in 6.98s
```

Stale-hit probe. Robot 0's m after 40 steps (48 × 48, `Scenario("train", 0)`, three robots) is paired with a copy that differs in one input. The probe reads m, then reads the copy through the memo, and compares the result with an uncached rebuild of the copy. At HEAD:

```
pair differing in link_l: true outputs differ True; read of m2 after m through the memo stale: False
pair differing in est mean of robot 1: true outputs differ True; read of m2 after m through the memo stale: False
pair differing in submap n of robot 1: true outputs differ True; read of m2 after m through the memo stale: False
pair differing in submap L of robot 1: true outputs differ True; read of m2 after m through the memo stale: False
pair differing in cfg l_occ: true outputs differ True; read of m2 after m through the memo stale: False
m unchanged by the reads: True
write into memo array: assignment destination is read-only
after flags.writeable = True: write allowed; occupied cells now read by accessibility: 2304 of 2304 | reachable: False
after memo clear: occupied 17 | reachable: True
```

The same probe on each key mutant gives `stale: True` on exactly its own pair and `False` on the four others: K1 on link_l, K2 on est mean, K3 on submap n, K4 on submap L, K5 on cfg l_occ. K6 gives `False` on all five pairs (equivalent).

The R5-95 test is also run with the memo replaced by a dict that stores nothing:

```
== HEAD
memo on: test_link_record_enters_accessibility_only_at_a_v_change passed
memo off: test_link_record_enters_accessibility_only_at_a_v_change passed
== mutant S3
memo on: test_link_record_enters_accessibility_only_at_a_v_change passed
memo off: test_link_record_enters_accessibility_only_at_a_v_change FAILED (AssertionError)
```

Cost (`e1ae91c` and HEAD, same set-up; "first" clears the memo before each call, best of 5; "repeat" is the mean of 20):

```
== e1ae91c
grid (48, 48), v = 40, submaps [0, 1, 2]
get_fused_map: first 56.76 ms, repeat 56.70 ms
get_frontiers: first 56.62 ms, repeat 56.84 ms
accessibility: first 57.30 ms, repeat 57.50 ms
bid round, 4 frontiers: first 287.43 ms, repeat 288.34 ms
== HEAD
grid (48, 48), v = 40, submaps [0, 1, 2]
get_fused_map: first 57.39 ms, repeat 0.74 ms
get_frontiers: first 57.68 ms, repeat 0.87 ms
accessibility: first 58.74 ms, repeat 1.52 ms
bid round, 4 frontiers: first 64.99 ms, repeat 7.52 ms
3 robots, 20 further steps, one bid round each per step: fusions 60 (distinct m: 60), memo size 16
memo entry bytes: 48384
```

### 6.4 New findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-100 | 2026-12-10 | P3 M03 fix-round re-check | Minor | The sentence added to SOFTWARE_INTERFACES §1.1 l(c) by `750a302` carries [APPROVED]. README defines that tag as a project decision approved by the team in DESIGN_DECISIONS. The only other [APPROVED] in SOFTWARE_INTERFACES rests on D15. Orchestrator decisions in the same file are tagged [PROPOSED]: the plan-use rule (DECISION_LOG 92 (a)) and CL-18. DECISION_LOG 105 (b) is an orchestrator decision of the same kind, not a D-n decision and not a supervisor approval | ROLE1 (or ROLE3 under a brief): change the tag on that one sentence to [PROPOSED], and change "[APPROVED]" in change note §12.1 (R5-95 bullet) to match | open |
| R5-101 | 2026-12-10 | P3 M03 fix-round re-check | Low | The memo is read-only only at the flag level, and no test pins the completeness of its key. Each memo array owns its data, so any holder of `_layers(m)` or `_fused(m)` can set `flags.writeable = True` and write into it. The probe shows that this makes every cell occupied and `accessibility` unreachable, for every robot in the process whose inputs match the key, until the entry is evicted. Mutants K1 to K5 (one key input dropped) and W2 (flag never set) survive the suite, and each K mutant gives a real stale hit on the probe pair for its input | ROLE3: store each array once and hand out read-only views (numpy refuses `writeable = True` on a view of a read-only base), or document that `_fused`/`_layers` results must not be modified. Add one test that reads m, then a copy that differs in one input (link_l, est mean, submap L, submap n, a cfg entry), and compares with a memo-cleared rebuild. That test kills K1 to K5 | open |
| R5-102 | 2026-12-10 | P3 M03 fix-round re-check | Low | The R5-95 test passes through a memo hit. Mutant S3 computes l(c) inside `_fused` from the live link record. It survives because the second `accessibility` call at v = 1 hits the entry that was made before the record moved. With the memo off, the same test fails on S3. So the claim in change note §12.2, that a live-record mutant fails the R5-95 test, holds only for a mutant placed outside the memo. A live read combined with a memo eviction would make `accessibility` differ at a fixed v without any test noticing | ROLE3: in the R5-95 test, clear `cslam._MEMO` before the second and third `accessibility` calls, or assert on `cslam._layers(...)[4]` after a clear. That test kills S3 | open |
