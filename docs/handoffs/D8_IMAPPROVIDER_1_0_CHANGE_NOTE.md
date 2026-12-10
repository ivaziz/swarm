# D-8 Change Note: IMapProvider 1.0

**From:** ROLE3 SLAM / navigation owner. **To:** ROLE1 Orchestrator. **Date:** 2026-12-10. **Basis:** DECISION_LOG 69, [P3_BRIEFS](../../implementation/P3_BRIEFS.md) §2. **Frozen text:** [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §1 (IMapProvider 1.0) and §10 (versions and the change rule).

**Revision, 2026-12-10 (DECISION_LOG 73).** ROLE5's [independent review](../qa/P3_D8_INDEPENDENT_REVIEW_2026-12-10.md) gave FAIL, and D-8 was reopened. §1 is revised in place and stays at version 1.0 in draft, because nothing implements it yet. §7 maps each finding R5-16 to R5-30 to its fix or to a follow-up with its owner. Rows A8, A14, S2 and S3 and §4 and §5 below are corrected for the revision.

**Second revision, 2026-12-10 (DECISION_LOG 79).** ROLE5's re-review of `9a27de4` gave FAIL with R5-31 to R5-37. §1 stays a draft at version 1.0. §8 maps each of those findings, and the open remainders of R5-17, R5-23, R5-26 and R5-28, to its fix. Rows A10, A16, A17 and A18 are brought up to the revised signatures. CL-17 as amended in §8.2 replaces the text of §7.2.

This note lists every difference between IMapProvider 1.0 and three baselines: the earlier unversioned §1 table, the M05 `StubMap` (`code/src/swarmsim/core/stubs.py`), and ISimulator 1.0 (`code/src/swarmsim/simulator.py`, SOFTWARE_INTERFACES §9). Each difference comes with its reason. No numeric value is fixed anywhere in 1.0. Every parameter has a calibration or estimation method instead (SOFTWARE_INTERFACES §1.4 and §4 below). None of D1–D29 is reopened. One clarification is proposed (CL-16, §4), and the orchestrator records it.

## 1. Differences from the earlier §1 table

| # | Item | Earlier table | IMapProvider 1.0 | Reason |
|---|---|---|---|---|
| A1 | Version | none | 1.0, with a §10 row and the code constant `IMAPPROVIDER_VERSION` | Required by D-8 ("Interface versions in DECISION_LOG"). A version that also exists as a code constant can be checked by a test |
| A2 | Columns | input, output, post-condition | inputs, outputs with unit tags, pre-conditions, post-conditions | The P3_BRIEFS §2 definition of done asks for all four. F-20 requires tags on every quantity that enters a comparison or a sum |
| A3 | Where the provider lives | not stated | a read-only view of m_{i,t} ∈ ξ_i, written only by 𝕌^map, one provider per robot (§1.1) | M05 makes 𝕌^map the only writer of m and x, and copies ξ in and out. A provider object holding state outside ξ_i would bypass (I1)–(I3) and the II-1 hash. One provider per robot keeps hard rule 2 |
| A4 | Write path | not stated | the M05 operator form: `init()` and `update(ξ, a, o, deliveries, earlier)` | Lets the P3 modules replace `StubMap` without touching M05. The inputs are limited to what E2 gives robot-side code |
| A5 | Map version | only on the fused map and on frontiers ("monotone") | one version v (`COUNT`) for the whole map state, +1 per changing update, carried by every map-dependent output | A single counter lets a caller tell whether two outputs come from the same state, for example the frontiers and the accessibility result used in one bid. "Monotone" alone did not say when the version moves |
| A6 | Covariance form | "covariance 3×3" | three tagged blocks Σ_pp (`METRES**2`), Σ_pθ (`METRES`), Σ_θθ (`DIMENSIONLESS`) | A `Quantity` has one unit. A single 3×3 array would need one tag for mixed units, which F-20 forbids |
| A7 | Heading tag | not stated | `DIMENSIONLESS` (radians) | `units.py` has no angle base, and M05 `pose_of` already tags heading this way. An angle base would be a change to `units.py`, which is outside this interface |
| A8 | Log-odds tag | not stated | `NATS` | INTEGRATED_MODEL states that log-odds are "dimensionless (nats)". `NATS` is a distinct base in `units.py`, so a log-odds cannot be compared with a probability or a plain number by mistake. **Consequence:** a log-odds threshold, such as L_occ or L_free of the §1.1 cell classes, must be a `Quantity` in `NATS`. Neither threshold has a value here; both are calibrated (§1.4, R5-16) |
| A9 | Common pre-condition | none | P0: at least one `update` has run, otherwise an error | Initialisation cannot depend on the robot (II-1), and the reset observation reaches the Core only as the start pose x. An error is safer than a silent default map |
| A10 | `get_pose` | pose in F_i, 3×3 covariance, node id valid "until graph compaction" | **Revised (R5-26, R5-31, R5-37 (a)):** `get_pose(frame)` with frame ∈ {own, W}. Returns the current pose at step k (newest keyframe node n composed with the odometry offset δ_k), its covariance blocks, the node id n, the offset δ_k with its covariance, v and k. The node id is valid for the whole episode, because the 1.0 emulator never compacts | k ties the pose to the simulator step. With nodes only at keyframes, the node estimate alone is up to s_kf − 1 steps old; the offset lets a caller anchor evidence at any step. Compaction is not needed in P3–P10, and an unspecified compaction would break `derive_position`. A compacting implementation needs a new version that states how to re-anchor |
| A11 | `get_transform(i, j)` | "ids", post-condition "—" | i must be the calling robot. Status refined if and only if a loop-closure path links the two graphs. j = i gives the identity. Adds v | ROS2_INTERFACE_CONTRACTS §7.1 already serves the transforms per robot (`/r<i>/map/transforms`). Restricting i keeps the provider decentralised. The status rule makes "refined" testable |
| A12 | `get_fused_map` | grid, version, counts; "version monotone" | ω^{map} ≡ 1 in 1.0. Cells are in [L_min, L_max]. An unobserved cell is L_0 with count 0 | ω ≡ 1 until P5 is P3_BRIEFS row 3. The TR-5 weights come in P5 as a defaulted input, which makes that change minor (1.1) under §10. The cell bounds follow from the CS-2 clip |
| A13 | `get_submaps` | submaps with versions, clamped | adds the frame F_j, the cell size, the grid origin and the owner j | CS-2 evaluates L_i^sub(T^{iW} c), so the submap's frame must be explicit. Without its origin a grid cannot be transformed |
| A14 | `get_frontiers` | ids "deterministic from content" | frontier cell (a free cell with an unobserved or uncertain edge neighbour, §1.1 classes, R5-34), 8-connected clusters, centroid in F_W (the earlier table gave no frame), id = SHA-256 of the canonical encoding of the sorted cell indices, minimum size calibrated, list sorted by id | Makes "deterministic from content" checkable: equal cell sets give equal ids in every implementation. **Revised (R5-17):** the first freeze claimed the same id on every robot, which is false when fused views differ. Cross-robot identity is now by the centroid conflict relation under the gate d_f in M22 (proposed CL-17 as amended, §8.2 rule 3) |
| A15 | `derive_position(anchor)` | one anchor in, (p_W, covariance) out | a batch of anchors in, one result per anchor out, with status ok or node-unknown, plus v | The batch form matches ROS2_INTERFACE_CONTRACTS §7.1 ("Batched to keep the call count O(updated nodes)"). node-unknown covers a peer node that has not yet arrived during a disconnection (COLLABORATIVE_SLAM §7) |
| A16 | `accessibility(a, b)` | reachable, length, risk; post-condition "—" | **Revised (R5-19, R5-35, R5-37 (a)):** `accessibility(a, b, λ_path)`, points in F_W, λ_path required. Adds v and the risk components. Path risk is the RL §3 / MAV-6 sum along the path (`METRES`). Equal to the M23 planner's canonical path. reachable = 0 outside the grid or at an occupied endpoint. The z^risk threshold is applied by the caller | P3_BRIEFS row 5 ("`accessibility` matches the planner"). RL §3 defines risk as a sum of three named terms, so they are returned separately as well |
| A17 | `on_graph_update(callback)` | callback "called after loop closures with changed node ids" | **replaced by** `graph_updates(since)` → (v, moved nodes as sorted (robot j, node id) pairs, moved transforms as robots j, complete) (revised for R5-18, R5-37 (a)) | **Breaking with respect to the earlier table.** A callback would run another module's code inside 𝕌^map, in the middle of SF-3. It would also need state outside ξ, which M05 forbids. The pull form gives the same information: later SF-3 operators read it from the map operator's output in the same pass. It matches the ROS 2 topic `/r<i>/map/graph_updates`, (map version, changed node ids), where "a version gap means … re-derive all anchors", which is complete = false here. No code calls `on_graph_update` (checked with grep over `code/`) |
| A18 | `is_healthy` | "bool + diagnostics" | **Revised (R5-30, R5-37 (a)):** `is_healthy(k)` takes the current step k. The diagnostic fields are named, the range-sensor state is the `range_ok` flag of the last ingested `Observation`, and healthy is defined | M24 needs a defined flag. Each condition is checkable in a test |
| A19 | Parameters | not listed | §1.4 table: each parameter with its owner and calibration method | Hard rule: an unknown parameter gets a method, never a value |

The earlier table had no version, and no code implements it. A17 is therefore a change made before the first version, not a change to a frozen version. It is still listed as breaking, so that ROS2_INTERFACE_CONTRACTS §7.1 is updated (§5).

## 2. Differences from the M05 `StubMap`

| # | Item | `StubMap` | IMapProvider 1.0 (through 𝕌^map) | Reason |
|---|---|---|---|---|
| S1 | Field m | `Quantity(count of scan hits, COUNT)` | the map state: own pose graph and submap, the latest copies of peers' submaps and graphs, version v, a bounded change history | CS-1, CS-2 and CS-3 need these. The stub held only a counter to exercise the write path |
| S2 | Field x | `pose_of(obs.estimate)`: (x, y `METRES`, θ `DIMENSIONLESS`) in the simulator's world coordinates, with no covariance and no node id | **Revised (R5-24 (c)):** the pose part of `get_pose(frame = W)`: (x, y `METRES`, θ `DIMENSIONLESS`) in F_W from the CS-1 graph, the same type as `pose_of` | The first freeze wrote the F_i pose to x, so x changed frame at k = 1. x now stays in F_W at every step. The graph replaces `Observation.estimate` as its source (read rule, R5-20). The full pose with covariance, node id, v and k stays available from `get_pose` |
| S3 | Initial x | the start-pose estimate, set by the Core | unchanged at k = 0, then used once as the prior mean of T^{Wi}. **Revised (R5-24 (b)):** `init()` returns only m. An x returned by `init()` would be discarded, because the Core keeps the start pose through `init.setdefault` | II-1: `init()` takes no arguments, so the robot-specific prior can only enter through x, which II-1 already excludes from the hash |
| S4 | Inputs read | `obs.scan_hits`, `obs.estimate` | scan angles, ranges and hits; odometry and loop-closure measurements (needs ISimulator 1.1, §3); map-channel deliveries | Occupancy update and C-SLAM need full scans, odometry and peer submaps. The stub ignored deliveries |
| S5 | Action input | ignored | still ignored | The executed motion differs from the command under collisions and immobile faults. Odometry measures the executed motion |
| S6 | Read operations | none | the nine operations of §1.3 | This is the interface itself |
| S7 | Random draws | none | none on the robot side | Measurement noise is drawn on the simulator side (§3). Robot-side determinism and the ζ_i rule of M05 are unchanged |
| S8 | Unit tags | `COUNT` (m); `METRES` and `DIMENSIONLESS` (x) | the §1.1 list. `NATS` for log-odds and `STEP` for k are added | F-20 |

## 3. Differences from ISimulator 1.0

IMapProvider 1.0 consumes the following from ISimulator 1.0 unchanged:
- `Observation.scan_angles`, `scan_ranges`, `scan_hits` (range scan);
- `Observation.estimate` (start pose at k = 0, battery and health flags);
- `Observation.k` (step index);
- `StepResult.deliveries[i]` (map channel);
- `MapGeometry` (shape, cell size).

It reads nothing from the ground-truth tap.

| # | Item | ISimulator 1.0 | Needed by IMapProvider 1.0 | Reason |
|---|---|---|---|---|
| I1 | Odometry | absent. `Observation.estimate` is ground truth plus independent noise at each step (`robot.estimate`, M04 minimal) | a per-step odometry increment (Δx, Δy in `METRES`, Δθ `DIMENSIONLESS`) in the robot frame: ground-truth increment plus drift noise | CS-1 needs odometry factors, and COLLABORATIVE_SLAM §9 specifies drift as a random walk. Differencing the independent-noise estimates gives no drift: summing the differences telescopes back to the last estimate. Only the simulator sees ground-truth increments (E2). Proposed CL-16 |
| I2 | Inter-robot loop closures | absent | per robot: a tuple of (peer j, own step k_i, peer step k_j, relative SE(2) measurement, covariance blocks) | COLLABORATIVE_SLAM §9: closures are generated "when trajectories overlap within range and communication is available". This needs the ground truth of two robots and the link state, which only the simulator holds. Proposed CL-16 |
| I3 | Version | 1.0 | 1.1, additive: two new `Observation` fields that B1 ignores | Under §10 a new output field is a minor change. **Hypothesis to test:** existing B1 digests do not change, because the new noise comes from new named streams of the `StreamFactory`. The ROLE4 digest test must confirm this before 1.1 is recorded |
| I4 | Map-channel payload | `MapDelta` (FREE/OCCUPIED cells) is the only registered schema | log-odds submap deltas and pose-graph data on the map channel | The payload is not part of either interface. It is a new schema in `messages.SCHEMAS` (D17 registry), added by M02. ROS2_INTERFACE_CONTRACTS §10 already leaves the map-channel wire format to the C-SLAM framework [OPEN] |
| I5 | Ground truth for metrics | the tap carries poses for M25 | unchanged | M-MAPC is computed by M25 from the tap. The provider never reads it |

## 4. Proposed clarification CL-16 [PROPOSED] (for the orchestrator to record)

**CL-16: the C-SLAM emulator's measurement generator runs on the simulator side.** The M02 emulator of COLLABORATIVE_SLAM §9 is split in two:
- **Measurement generator (simulator side).** It produces per-step odometry increments with drift noise, and inter-robot loop-closure measurements. A closure is generated when two robots' true positions at steps k_i and k_j lie within the loop-closure range, and the link i–j is up at the current step (`Channel.graph`). The revision fixes which pairs, at what rate, how a closure attaches to keyframe nodes and who receives it: SOFTWARE_INTERFACES §1.1, closure rules 1 to 5 (R5-27, §7). The generator delivers each robot only its own measurements, as new fields of `Observation` (ISimulator 1.1, additive).
- **Estimator (robot side, behind IMapProvider).** It holds the pose graph and the CS-1 solve, the submaps with CS-2, and CS-3.
- **No intra-robot closures in 1.1 (R5-36).** The generator produces inter-robot closures only, as COLLABORATIVE_SLAM §9 lists. The intra-LC sum of CS-1 is therefore empty in the 1.0 emulator, and a robot's own drift is corrected only through peers (SOFTWARE_INTERFACES §1.1, closure rule 6).

**Why it is needed.** D15 [APPROVED] specifies "ground-truth-noised odometry" for the simulation. E2 forbids robot-side code to read ground truth. The two can only be reconciled if the noising happens where ground truth is visible.

**Why it reopens nothing.** D15 and the CS-1/CS-2/CS-3 equations are unchanged. Only the placement of the measurement generator is fixed.

**Rejected alternative.** Deriving odometry on the robot side from `Observation.estimate` gives no drift (I1) and cannot generate closures, which need a peer's true trajectory.

**Owners.** ISimulator 1.1 is a change to `simulator.py` and belongs to ROLE4. The generator's model belongs to ROLE3. **P3_BRIEFS row 2 (M02) depends on ISimulator 1.1.**

**Parameters (no value fixed):**
- Odometry drift noise, per metre travelled and per radian turned (form chosen for R5-38 in §9.1: variance proportional to the distance travelled and the angle turned). In P3, take it from the target platform's wheel-odometry specification if one is stated. Otherwise run a sensitivity sweep and report it in the M02 test log. Re-estimate it in P11 from Gazebo differential-drive odometry against Gazebo ground truth.
- Loop-closure range. Use r_max^rng from the scenario configuration, because two scans overlap only within sensor range.
- Loop-closure measurement noise. Calibrate it so that emulated closure errors match the residuals of scan matching on simulated range scans at the same overlap.
- Loop-closure outlier rate (the cases the robust kernel ϱ of CS-1 handles). [OPEN]: set per scenario in the M02 brief, and re-estimated from the selected framework in P11.
- Map-channel bandwidth spent on closures. The 1.1 gate uses the link state only. The keyframe-exchange cost against the map-channel budget is [OPEN] (COMMUNICATION_ARCHITECTURE §7, ROS2_INTERFACE_CONTRACTS §10).

## 5. Follow-ups outside ROLE3's file scope (for the orchestrator)

1. Record IMapProvider 1.0 and ISimulator 1.0 in DECISION_LOG. The DECISION_LOG has no entry for ISimulator 1.0 yet; it exists only as the code constant.
2. Record CL-16 and assign ISimulator 1.1 to ROLE4 before the M02 brief (P3_BRIEFS row 2).
3. ROS2_INTERFACE_CONTRACTS §7.1: rename the `on_graph_update(callback)` row to `graph_updates(since)`, and note the unit tags and covariance blocks of §1.1 (A6–A8).
4. NOTATION: add the map version v, the covariance blocks Σ_pp, Σ_pθ, Σ_θθ, and the odometry increment (Δx, Δy, Δθ). The rule is one source of symbols, and these are used in SOFTWARE_INTERFACES §1 but not yet defined there.
5. Path-risk components (A16). Resolved in the revision: the low-communication indicator uses the robot's own delivery record per visited cell, kept in m (SOFTWARE_INTERFACES §1.1, risk layer; R5-23).
6. Board, PHASE-STATUS D-8 row, RESEARCH_PROGRESS_LOG, CONSISTENCY_AUDIT and OPEN_RESEARCH_QUESTIONS (items 4 and 5 and the [OPEN] items of §4). ROLE3's brief does not allow writing them.

## 6. What a caller can rely on from 1.0

A caller can rely on the following. It can query robot i's map only through the nine read operations, on its own ξ_i. Every quantity carries an F-20 unit tag. Every map-dependent result names the version v it came from. Anchored positions re-derived at a newer v follow loop closures, and `graph_updates` tells the caller which anchors to re-derive.

## 7. Revision for the ROLE5 review (R5-16 to R5-30)

Every fix is in SOFTWARE_INTERFACES §1 or §10, or in this note. None fixes a parameter value. Each new parameter has an owner and a calibration method in §1.4. None of D1–D29 is reopened. One contradiction with a proposed design statement is raised as proposed CL-17 (§7.2).

### 7.1 Finding to fix

| Finding | Severity | Fix | Where |
|---|---|---|---|
| R5-16 | Major | Four cell classes: unobserved (n_W = 0), occupied (L_W ≥ L_occ), free (L_W ≤ L_free), uncertain. Order condition L_min ≤ L_free < L_0 < L_occ ≤ L_max. L_free and L_occ owned by M03, calibrated against ground-truth occupancy on training-seed pilot runs, offline. A8 no longer suggests a value | §1.1 cell classes; §1.4; A8 |
| R5-17 | Major | Post-condition weakened to "equal cell sets give equal ids". Hash fixed: SHA-256, lowercase hex, over the sorted (row, column) indices as 32-bit unsigned big-endian. Cross-robot identity by centroid association in M22, proposed CL-17 (§7.2). Breaking under §10 for a frozen version; done before any implementation | §1.3 `get_frontiers`; A14; §7.2 |
| R5-18 | Major | `graph_updates` returns (robot j, node id) pairs and the robots whose T^{Wj} changed. "Changed" means the node's world pose T^{Wj}(x_node), mean or covariance, differs, so a transform-only refinement lists every node of j. Output type changed before any implementation | §1.3 `graph_updates` |
| R5-19 | Major | `accessibility` takes the risk weight λ_path as a required input. The planner rule is stated (A*, 4-connected, cost ℓ(1 + λ_path ρ), tie rule), and M23 plans with the same λ_path. λ_path per z^risk level owned by M23 with a calibration method. The operation stays a pure function of m and its inputs | §1.1 planner; §1.3; §1.4 |
| R5-20 | Major | Decided by the orchestrator (DECISION_LOG 73 (c)). The read rule is now in §1.1: no robot-side module reads `estimate.x`, `estimate.y` or `estimate.theta` after k = 0; the flags stay readable; a read audit is part of the M02 definition of done | §1.1 read rule |
| R5-21 | Minor | Added to §1.4: ΔL_hit and ΔL_miss of the own submap, the change-history depth H_v. The per-cell count n_j and the fused count n_W are defined | §1.1 observation counts; §1.4 |
| R5-22 | Minor | (a) L_min ≤ L_0 ≤ L_max as a calibration condition; (b) outside j's grid: L_0 and count 0; (c) nearest-cell resampling with the mean transform, boundary to the lower index; (d) one ω input for every operation that reads L_W. The ω location conflict with MODULE_SPECIFICATIONS M03 is a follow-up (§7.3) | §1.1 CS-2 evaluation; §1.2; §1.4 |
| R5-23 | Minor | One formula: per-cell cost ρ = u + r + l (three indicators), path risk = length-weighted mean of ρ, the sum of three length fractions, range [0, 3]. M03 owns the layer, M23 the planner and the integration. The ROS 2 wording is a follow-up (§7.3) | §1.1 risk layer; §1.3 `accessibility` |
| R5-24 | Minor | (a) Geometry and parameters enter through the operator factory; (b) `init() → {m}`; (c) x stays in F_W at every step | §1.1 write path, x stays in F_W; S2; S3 |
| R5-25 | Minor | m is built from the M05 value types only. The copy count is a cost item of the M02 brief | §1.1 value types of m |
| R5-26 | Minor | `get_pose(frame)` with frame = W returns the world pose, heading included, with its covariance from the joint solve | §1.3 `get_pose` |
| R5-27 | Minor | Closure rules 1 to 5: keyframe nodes at multiples of s_kf with node id = step index; closures only at keyframe steps (rendezvous, k_own = k_peer); at most one per pair per keyframe step, no rate parameter of its own; one draw per pair, delivered to both robots, deduplicated by factor id; attachment to nodes (i, k) and (j, k), held in m until the peer node arrives. Past-trajectory closures: [OPEN], needed before M-MAPC results are reported (§7.4) | §1.1 pose nodes, closure rules; §1.4; §4 |
| R5-28 | Low | (a) §10 "Recorded" column now states DECISION_LOG 71 and the reopening in 73. (c) A14 states the F_W centroid; S3 states that an x from `init()` is discarded. (b) is a follow-up for ROLE1 (§7.3) | §10; A14; S3 |
| R5-29 | Low | The 1.0 emulator is the D15 minimal variant: a per-robot CS-1 solve over replicated graphs, not the distributed solver of the D15 extension | §1.1 estimator variant |
| R5-30 | Low | `is_healthy(k)` takes the current step. The range-sensor state is a bool, the `range_ok` flag of the last ingested `Observation`. `derive_position` includes the node–transform cross-covariance from the joint solve; o_rel has none | §1.3 `is_healthy`, `derive_position` |

### 7.2 Proposed clarification CL-17 [PROPOSED] (for the orchestrator to record; number to be confirmed)

*Superseded by the amended CL-17 in §8.2 (R5-32). Kept unchanged below as the text ROLE5 reviewed.*

**CL-17: frontier tasks are matched across robots by centroid, not by id equality.** TASK_ALLOCATION §1 states that task ids derived from content (for example "the frontier centroid cell plus map version") let different robots refer to the same task without coordination. For frontiers that is not true: fused views differ between robots (CS-2), so one physical frontier can have different cells, centroid cell and map version on two robots. D4 (CBBA with learned bids) is unchanged; only the task-matching statement changes.

Rule proposed for M22 (owner ROLE2): a CBBA message carries each frontier task's centroid in F_W with its id. The receiver matches the sender's frontier tasks to its own frontier tasks one-to-one, greedily in order of increasing centroid distance, with ties broken by id, and accepts only matches within the gate d_f. A peer task without a match is kept as a foreign entry that the receiver does not bid on. Duplicates that remain after a partition merge are resolved by the CBBA rules (TASK_ALLOCATION §5).

Gate d_f (owner M22): on training-seed pilot runs, pair frontier clusters between robots' fused views offline through ground truth, on the M25 side. Set d_f to the largest centroid distance among truly matched pairs. Then check that it is below the smallest centroid distance between truly distinct frontiers in one robot's view. If it is not, no gate separates them, and the item goes to the orchestrator as [OPEN].

[HYPOTHESIS] Under connected communication, after a CBBA round converges, no two robots hold winning awards on frontier tasks whose centroids lie within d_f of each other. The M22 frontier-task test checks this.

### 7.3 Follow-ups outside ROLE3's file scope

| Item | Owner | Action |
|---|---|---|
| R5-28 (b) | ROLE1 | `.claude/roles/slam-navigation-owner.md` still lists `on_graph_update`; replace with `graph_updates(since)` |
| R5-17, CL-17 | ROLE1 records; ROLE2 applies | Record CL-17 in DESIGN_DECISIONS and DECISION_LOG. TASK_ALLOCATION §1: amend the content-id sentence for frontier tasks. M22: centroid association and d_f |
| R5-20 | ROLE3 in the M02 build | The read audit for `estimate` position and heading, in the M02 definition of done |
| R5-22 (d) | ROLE1 | MODULE_SPECIFICATIONS M03: ω^{map} is held in ξ_i by M11 and passed to the provider, not M03 internal state |
| R5-23 | ROLE1 (P11 document) | ROS2_INTERFACE_CONTRACTS §7.1 and §7.2: path risk is the sum of the risk-layer cost along the path (`METRES`, revised in §8 for R5-35), with its three components; `accessibility` takes λ_path; `graph_updates` returns (robot, node) pairs and moved transforms (with E66) |
| R5-25 | ROLE1 | The copy count of m as a cost item in the M02 brief |
| R5-27 | ROLE4 | The ISimulator 1.1 changes of §7.4 |
| NOTATION | ROLE1 | Add L_free, L_occ, n_j, n_W, ΔL_hit, ΔL_miss, s_kf, H_v, d_nar, q_comm, s_i(c), u, r, l, ρ (risk layer), λ_path and d_f, as well as §5 item 4 |
| Logs and board | ROLE1 | RESEARCH_PROGRESS_LOG, CONSISTENCY_AUDIT (E67 fixes), OPEN_RESEARCH_QUESTIONS (past-trajectory closures; CL-17 hypothesis), PHASE-STATUS D-8 row, STATE.md. ROLE3's brief for this revision allows only §1, §10 and this note |

### 7.4 What ISimulator 1.1 needs because of R5-27 (ROLE4)

1. **Keyframe gate.** Generate closures only at steps k that are multiples of s_kf, a new `scenario.slam` entry (engineering value, source class P, `ENG-0`, until calibrated by §1.4). Today 1.1 generates them at every step.
2. **One draw per pair.** Generate one measurement per unordered pair {i, j} per keyframe step, from the `loop_closure` stream of min(i, j), instead of one independent draw per robot. Deliver it to both robots: min(i, j) receives j's pose in its frame, max(i, j) receives the inverse with its covariance propagated to first order. Two independent draws of one rendezvous would give CS-1 two factors for one scan-matching event and halve the closure variance against the calibrated σ.
3. **Unchanged.** k_own = k_peer = k stays, as the marked shortcut, and the gate of §9 stays. `LoopClosure` needs no new field, because node ids are step indices.
4. **Past-trajectory closures [OPEN].** COLLABORATIVE_SLAM §9 ("when trajectories overlap") calls for them; CS-1 does not, and the M02 build does not. They are an additive ISimulator change under the rule of §1.1, closure rule 5, needed before any reported result that depends on map alignment or on T^{ij} uncertainty, in P3 row 3 (revised for R5-36, §8).
5. B1 ignores `loop_closures`, so the B1 content digest is unaffected. The ISimulator 1.1 tests of closure counts and draws change.

## 8. Second revision, for the ROLE5 re-review (R5-31 to R5-37)

Every fix is in SOFTWARE_INTERFACES §1 or §10, or in this note. No parameter value is fixed. Two new parameters, ε_free and ε_occ, are requirements (class R) for the orchestrator to set; λ_path changes from a calibrated to a derived parameter. None of D1–D29 is reopened. No new clarification is raised: R5-35 follows the approved RL §3 / MAV-6 sum, and CL-17 is amended in place (§8.2).

### 8.1 Finding to fix

| Finding | Severity | Fix | Where |
|---|---|---|---|
| R5-31 | Major | `get_pose` returns the current pose at step k: the newest keyframe node n composed with the offset δ_k, plus the node id n and δ_k with its covariance. δ_k is composed from the per-step odometry with first-order covariance growth. At the next keyframe δ_k with its covariance becomes the single odometry factor between the two keyframe nodes, then restarts at the identity. x holds the current world pose. A caller anchors evidence at any step with o_rel = δ_k ⊕ p_obs on node n. A singular factor covariance (no motion) is applied as an equality constraint. The cross term between o_rel and x_node that appears once δ_k enters CS-1 is neglected and stated | §1.1 current pose and odometry factors, x stays in F_W; §1.3 `get_pose`, `derive_position` |
| R5-32 | Major | CL-17 amended for all six points: guarantee not claimed for frontier tasks, freezing, relayed awards, split and merge, ties, "truly matched" and d_f. The test that P3_BRIEFS row 6 requires is stated | §8.2 |
| R5-33 | Minor | λ_path: derived as λ_r / λ_d from MAV-6, the same at every z^risk level, with a calibration order (λ_d, λ_r, then λ_path, then risk_max, then w_0) that removes the circularity. No undefined metric and no undefined z-scale factor is used. d_nar: P3 selection rule d_nar = 0 (r ≡ 0), because the simulated robot has no footprint. s_kf: reference spacing s_kf = 1, acceptance within one seed-to-seed standard deviation of M-MAPC (a) and (b), closure-rate change included | §1.1 planner; §1.4 |
| R5-34 | Minor | L_free and L_occ: bounded false-free and false-occupied rates (ε_free, ε_occ, requirements), then the fewest uncertain cells; each threshold taken from the finite set of attained values, so it is unique. A frontier cell is a free cell with an unobserved or uncertain edge neighbour | §1.4; §1.3 `get_frontiers` |
| R5-35 | Minor | Path risk is the RL §3 / MAV-6 sum risk(P) = Σ_m ℓ_m ρ(c_m) in `METRES`, with three components each in [0, d(P)]; the "unknown-space proportion" is the first component over d(P). risk_max carries the same unit, so the RL feature stays dimensionless. RL §3 and MAV-6 need no change | §1.1 risk layer; §1.3 `accessibility`; A16 |
| R5-36 | Minor | Gate restated: past-trajectory closures are needed before any reported result that depends on map alignment or T^{ij} uncertainty (P3 row 3), and §9, not CS-1, calls for them. Closure rule 6 and CL-16 state that the intra-LC sum of CS-1 is empty in 1.0 | §1.1 closure rules 5 and 6; §4; §7.4 item 4 |
| R5-37 | Low | (a) A10, A16, A17 and A18 show the revised signatures. (b) A* heuristic ℓ × Manhattan distance; endpoints map to the containing cell, boundary to the lower index; the returned path is the lexicographically smallest minimum-cost path, so it is a function of L_W, ω, λ_path and the endpoints. (c) Closure rule 3 names min(i, j) and max(i, j). (d) Stays with the project owner (DECISION_LOG 77 (c)) | §1, A10, A16–A18 |
| R5-17 remainder | Major | The cross-robot part is CL-17 as amended (§8.2) | §8.2 |
| R5-23 remainder | Minor | Closed by R5-35: one formula, the RL §3 sum | §1.1 risk layer |
| R5-26 remainder | Minor | Closed by R5-31: `get_pose(frame = W)` gives the current world pose and heading | §1.3 `get_pose` |
| R5-44 (third review) | Minor | `get_pose` covariance written explicitly as J_a Σ_a J_aᵀ + J_δ Σ_δ,k J_δᵀ, with J_δ = blockdiag(R(θ_a), 1) and J_a stated, so Σ_δ,k is rotated out of node n's frame; the a–δ_k cross term is zero in 1.0 (R5-48). Wording correction before the record, not a version change. A14 brought in line with §1.3 (R5-50 (a)) | §1.3 `get_pose`; A14 |
| R5-28 remainder | Low | (b) is in `.claude/roles/slam-navigation-owner.md`, the owner's file, which this brief does not allow ROLE3 to edit (§8.3). Stale rows A10, A16, A17 and A18 are fixed under R5-37 (a) | A10, A16–A18 |

### 8.2 Amended clarification CL-17 [PROPOSED] (for ROLE2 to check against M22, then ROLE5; the orchestrator records it)

**CL-17: frontier tasks are related across robots by centroid under a gate, not by id equality.** TASK_ALLOCATION §1 states that task ids derived from content let different robots refer to the same task without coordination. That holds for verify, assist and relay tasks. It does not hold for frontier tasks: fused views differ between robots (CS-2), so one physical frontier can have different cells, centroid and id on two robots, and can be one cluster on one robot and two on another. D4 [APPROVED] is unchanged: CBBA with L_b = 1, learned bids and bid freezing. Only the frontier-task statement changes, and every rule runs on each robot (hard rule 2).

Rules for M22 (owner ROLE2):

1. **Common index.** A frontier task is named (o, f): o is the robot that extracted it, f its `get_frontiers` id on o. Every CBBA entry for a frontier task carries (o, f, the round number r_o of o that issued it, the centroid c_{o,f} in F_W as o computed it, winner, winning bid, timestamp). Relays forward entries unchanged, carried centroid included. The index (o, f) is the same on every robot, so the CBBA tables of winning bids y and winners z have one index set, and update, reset and leave apply per index as in [Choi2009].
2. **Bids.** A robot bids only on its own frontier tasks, because its candidate set 𝒰 is built from its own map (REINFORCEMENT_LEARNING §3). A peer's frontier task enters its tables and rule 3, never its bundle.
3. **Conflict relation (split and merge).** Own task f of robot i and a peer task (o, f′) conflict if ‖c_{i,f} − c_{o,f′}‖ ≤ d_f. The relation is many-to-many; there is no one-to-one matching. In the bundle phase, i counts as outbid on f if some conflicting peer task has a winner other than i whose winning bid exceeds i's frozen bid on f, or equals it with a lower winner robot id. A frontier split into two clusters on i, both within d_f of one cluster on j, is therefore contested as a whole, and so is the converse merge.
4. **Relayed awards.** Each receiver evaluates rule 3 on the originator's carried centroid, at every hop. No robot composes another robot's matching, so an award relayed 3 → 2 → 1 is related to robot 1's tasks exactly as if it came from 3 directly.
5. **Freezing.** At the start of its allocation round, i freezes its frontier set (the `get_frontiers` list at that step's v), with its own ids and centroids, together with its bid vector (TASK_ALLOCATION §3). Map updates during the round change neither. Peer entries carry their originator's frozen centroids, so rule 3 gives the same answer for an entry for as long as it is held. An entry from a newer round r_o of o replaces every older entry of o in i's tables, as a CBBA reset of removed tasks. i's new frontier set takes effect in i's next round.
6. **Ties.** Equal winning bids go to the lower robot id. Robot ids are common to all robots, so both sides of a conflict reach the same result. No frontier id and no matching order enters a tie.
7. **Guarantee.** The [Choi2009] conflict-freedom result under connected communication, cited in TASK_ALLOCATION §3, is for single-assignment CBBA on one common task index with fixed bids. Rule 3 couples distinct indices, which that result does not cover. The [ESTABLISHED] guarantee is therefore claimed for verify, assist and relay tasks only, and is **not** claimed for frontier tasks.

[HYPOTHESIS] (H-CL17) Under connected communication, with bids and frontier sets frozen per round: (i) each round converges before its deadline; (ii) after convergence no two robots hold awards on conflicting frontier tasks; (iii) no two robots hold awards on truly matched frontier clusters. Part (ii) follows from (i) and rules 3 and 6: in converged tables a robot holding an award is not outbid by any conflicting award. Parts (i) and (iii) are empirical.

**"Truly matched", and the gate d_f (owner M22).** Offline, on the M25 side. For robot i at the step k at which a round starts, let E_i = (true pose of i at k) ∘ (mean of i's `get_pose(frame = W)` at k)⁻¹, the map from i's believed F_W to the true world. Each cell centre of a cluster of i is mapped through E_i to the ground-truth cell that contains it. Clusters A of i and B of j are truly matched if their mapped cell sets share at least one ground-truth cell. Using i's current pose error for its whole fused view is a first-order definition. It is the reference that d_f is calibrated against, not a claim about the map error. On training-seed pilot runs, collect every cross-robot pair of clusters from the frozen frontier sets at round starts, each labelled truly matched or not. d_f is the attained centroid distance that minimises the number of misclassified pairs: truly matched pairs farther apart than d_f, plus pairs that are not truly matched but lie within d_f. Each misclassification counts once, because a weighting would be a cost ratio that nobody has set. On ties the smallest minimiser is taken. The minimiser is an empirical-risk threshold, which settles as runs are added, unlike the sample maximum, which only grows. The calibration record reports both error counts.

**No-duplicate-award test (for P3_BRIEFS row 6).**
- *Integration.* On connected simulated runs whose fused maps differ between robots, log at the end of each converged round every robot's award (o, f, c_{o,f}). Count (1) rounds that did not converge before their deadline, (2) robot pairs whose awards conflict under rule 3, and (3) robot pairs whose awards are truly matched, computed on the M25 side. Pass: count (2) and count (3) are 0 in every converged round. Count (1) is reported as the evidence for H-CL17 (i).
- *Unit tests with forced cases.* (u1) Split: robot i has two clusters within d_f of one cluster of j; at most one of the three is awarded. (u2) Merge: the converse. (u3) Relay: line graph 1–2–3 with 1 and 3 not linked; 3's award reaches 1 through 2 and blocks 1's conflicting task. (u4) Tie: equal bids; the lower robot id wins on both sides. (u5) Freezing: a frontier-set change mid-round leaves the round's tables and awards unchanged. (u6) A newer round of an originator replaces its older entries.
- *Experimental counterpart.* M-TAE (a), the duplicate-pursuit rate ([EVALUATION_METRICS](../../experiments/EVALUATION_METRICS.md)).

### 8.3 Follow-ups outside ROLE3's file scope

| Item | Owner | Action |
|---|---|---|
| CL-17 (R5-32) | ROLE2 checks, ROLE5 reviews, ROLE1 records | Check §8.2 against M22 (`a767baa`). Record CL-17. TASK_ALLOCATION §1: the content-id sentence holds for verify, assist and relay tasks; §3: the [Choi2009] guarantee is scoped to those tasks. M22: rules 1 to 6 and a CBBA entry schema that carries (o, f, r_o, c_{o,f}) |
| P3_BRIEFS row 6 | ROLE1 | Replace "matching frontiers under CL-17" with the integration test and unit tests u1–u6 of §8.2 |
| ε_free, ε_occ (R5-34) | ROLE1 | Set both as requirements (class R) in a DECISION_LOG entry before the M03 calibration |
| ERROR_CONFIG_LOGGING §3.3 | ROLE1 | λ_path class D (= λ_r / λ_d, validator rejects λ_d ≤ 0); ε_free, ε_occ class R; d_nar fixed at 0 for P3–P10 by the §1.4 rule |
| NOTATION | ROLE1 | Add δ_k and Σ_δ,k (keyframe offset), d(P), R(P), ε_free, ε_occ, E_i (CL-17 reference map), r_o (CBBA round number), and note that risk_i(u), risk_max are in `METRES` |
| COLLABORATIVE_SLAM §9 (R5-36) | ROLE1 | State that the 1.0 emulator generates inter-robot closures only, so the CS-1 intra-LC sum is empty |
| R5-28 (b), R5-37 (d) | Project owner | `.claude/roles/slam-navigation-owner.md` still lists `on_graph_update`; replace with `graph_updates(since)` (DECISION_LOG 77 (c)) |
| Logs and board | ROLE1 | DECISION_LOG, RESEARCH_PROGRESS_LOG, CONSISTENCY_AUDIT, OPEN_RESEARCH_QUESTIONS (H-CL17), PHASE-STATUS D-8 row, STATE.md. ROLE3's brief for this revision allows only §1, §10 and this note |

### 8.4 What ISimulator 1.1 needs because of this revision (ROLE4)

Nothing. R5-31 is solved on the estimator side from the per-step `odometry` field that 1.1 already delivers, and R5-32 concerns M22 only. Two points for ROLE5's 1.1 review, neither a change:
1. When a robot neither moves nor turns in a step, 1.1 draws zero odometry noise, so `cov_xy` or `cov_θ` is exactly zero. §1.1 now states that the estimator applies such a direction as an equality constraint. A 1.1 test that a stationary step gives zero covariance would pin this behaviour.
2. §9's delivery rule (min(i, j) receives the draw, max(i, j) the inverse) and the absence of intra-robot closures match §1.1 closure rules 3 and 6.

## 9. M02 build, estimator side (P3 row 2, P3_BRIEFS §5)

**From:** ROLE3. **Date:** 2026-12-10. **Basis:** IMapProvider 1.0 frozen at `7f5dbe5`, ISimulator 1.1 (DECISION_LOG 83). The interface text of SOFTWARE_INTERFACES §1 is not changed. Code: `code/src/swarmsim/cslam.py`. Tests: `code/tests/unit/test_cslam.py`, `code/tests/unit/test_cslam_anchoring.py`, `code/tests/regression/test_r5_20_read_audit.py`.

### 9.1 R5-38: form of the odometry drift [PROPOSED]

Choice: **(b), variance proportional to distance.** Per step, σ_xy² = q_xy · d_k and σ_θ² = q_θ · |Δθ_k|, with q_xy in `METRES` (variance per metre travelled) and q_θ `DIMENSIONLESS` (variance per radian turned). Reasons:
- COLLABORATIVE_SLAM §9 specifies drift as a random walk, and this change note (§4) and the configuration comment speak of drift per metre travelled. Only (b) gives that: the accumulated variance over a path of length D is q_xy · D for every dt, while under the present form σ ∝ d_k it is about k² D² / n and falls with a smaller dt (R5-38, probe 2).
- The calibration sources of §4, a platform specification and Gazebo odometry in P11, are measured at their own rates. Under (b) the value carries over without a dt in the record.
- The parameter is a variance rate, so its unit is an integer power of metres and the F-20 unit module can tag it. A standard-deviation rate would need m^{1/2}.

ROLE4 implements (b) in `simulator._odometry` and in the `scenario.slam.odom_drift_*` entries (renamed or re-documented as variance rates), with a test that the accumulated drift variance does not depend on dt. No stream and no draw count changes, so the B1 digest stays as it is. SOFTWARE_INTERFACES §9 states the new form (ROLE4, R5-38). The estimator needs no change, because it reads the covariance that comes with each `Observation.odometry`. Under (b) the variance is still exactly zero on a step without motion (position block) or without a turn (heading block), so the exact-zero test of §9.3 applies as often as before. Whether drift also needs a heading term that grows with distance is R5-39, not decided here.

### 9.2 What is built

- **Map operator 𝕌^map** (`CSlamMap`) in the M05 operator form. `init()` returns only m, with v = 0. `update` reads the robot's own `Observation` (odometry, loop closures, the `range_ok` flag) and map-channel deliveries of type `PoseGraph`, and writes m and x. It ignores the action (S5). It reads no ground truth and no `estimate` position or heading: the start pose comes from ξ_{i,0}'s x. The operator is built from four parameters (s_kf, σ_xy^M04, σ_θ^M04 and c_ϱ), the same for every robot (II-1). m holds only M05 value types (dicts, tuples, numpy arrays, ints, floats).
- **Pose graph.** A keyframe node at step 0 and at every multiple of s_kf, with node id = step. δ_k is composed from `Observation.odometry` with first-order covariance growth. At a keyframe it becomes the single odometry factor and restarts at the identity (§1.1). Closures follow rules 1 to 6. Each is stored once under its factor id (min, max, k) in min's orientation. The receiver of the inverse inverts it back, and the copy from min's own graph is preferred, because it is the original draw. A closure stays in m until both of its nodes are known (rule 4).
- **Replication.** Robot j's graph (prior mean of T^{Wj}, node ids, odometry factors, the closures j received) travels as the map-channel payload `PoseGraph`. Any robot may relay it. A graph is append-only, so a receiver keeps the copy with the most nodes. `graph_payloads(m)` builds the payloads, and π^C decides when to send them. There is no master copy.
- **CS-1 solve (D15 minimal variant)** [PROPOSED]. The variables are the world poses y(j, k) = T^{Wj} ⊕ x_node(j, k), so T^{Wj} = y(j, 0). The factors are a prior on each y(j, 0) with Σ_{Wj}^0, the odometry factors, and the attached closures. The solver is Gauss–Newton with equality constraints (KKT). It stops when the largest step component is at most √ε_mach · max(1, max |y|), a float64 setting, not a model value. The covariance is the top-left block of the KKT inverse. CS-1 is re-solved when a robot or an attached closure is new. Otherwise new nodes are leaves of their chain, and their mean and first-order covariance are composed exactly, which leaves every other node bit-for-bit unchanged.
- **Robust kernel ϱ** [PROPOSED]. Truncated quadratic on the normalised inter-robot closure residual: a closure with r̃² > c_ϱ² gets zero weight. The active set is iterated to a fixed point, or to the first repeated set. Calibration method for c_ϱ: the smallest value that leaves every closure active at the CS-1 solution on outlier-free nominal pilot runs, so that there the robust solve equals the least-squares solve. It is re-estimated against the selected framework in P11. ISimulator 1.1 generates no outliers (Q-SL1), so the engineering runs may use c_ϱ = ∞.
- **Read operations** as pure functions of m: `get_pose`, `get_transform`, `graph_updates`, `is_healthy`, and `derive_position`, which the anchored-position test needs (CS-3; the M04 row keeps its own CS-3 rows). `get_fused_map`, `get_submaps`, `get_frontiers` and `accessibility` are rows 3 to 5 and do not exist yet. `IMAPPROVIDER_VERSION = "1.0"`, pinned to §10 by a test.
- **`graph_updates`.** Each node keeps the version of its last change of mean or covariance, and each robot the version of the last change of T^{Wj}. The history is therefore never truncated: complete is always true, and H_v (§1.4) needs no value.
- **R5-20 read audit.** It has a dynamic part and a static part. The dynamic part records every attribute read of `Observation.estimate` by each SF-3 operator over a 60-step, three-robot episode on the simulator. The static part scans the source tree, default deny. It exempts the simulator, B1 (kept unchanged by DECISION_LOG 73 (c)) and the P2 `StubMap`, which this operator replaces. A direct read of a flag (`….estimate.range_ok`) is allowed.

### 9.3 R5-48: exact-zero test

A factor component is an equality constraint if and only if its diagonal variance is exactly 0.0, with no tolerance. A positive semi-definite matrix with a zero diagonal entry has a zero row and column, so the remaining components carry the inverse of their own block. Under ISimulator 1.1 that is the position block of a step without motion and the heading block of a step without a turn, and so of every keyframe interval without one (§9.1).

### 9.4 Departures and wording points (for ROLE1 and ROLE5)

1. **Blocker: `get_transform(i, j)` for a peer j that i has not yet heard from.** The pre-condition is j ∈ 𝒩, and the prior-only post-condition needs the prior mean of T^{Wj}. That mean reaches i only in j's graph on the map channel: the write path (§1.1) gives the operator its own start pose and no deployment plan. Until j's first graph arrives, no value exists. The build raises `LookupError` there. Options: (a) state the pre-condition "j known to i", as `derive_position` does with node-unknown; this is breaking under §10. (b) A status `unknown` with no transform; this is also breaking, because it adds a value to an output enum. (c) Give the operator factory the deployment plan, meaning every robot's approximate start pose, which COLLABORATIVE_SLAM §3 ("approximate initial relative poses") assumes is known. This is a write-path change, and the same plan for every robot keeps II-1. Recommended: (c), because it matches §3 and gives TR-4 a defined Σ_{T^{ij}} from k = 0.
2. **`derive_position` covariance wording.** "…plus Σ_rel" is implemented as plus R(θ) Σ_rel R(θ)ᵀ, the first-order propagation of o_rel from the node frame into F_W. This is the same reading that R5-44 made explicit for `get_pose`. The literal sum differs from it whenever the node heading is not 0.
3. **`graph_updates`, the "only if" direction.** A node whose world pose changes and later returns to exactly the same floats is still listed. Bitwise equality after a re-solve does not occur in practice. Over-listing only costs a re-derivation.
4. **Closures at k = 0** reach a robot only in the `reset` observation, which the Core does not pass to `update`. Rendezvous closures at the start are therefore not used. They are redundant with the priors only if the priors are exact.

### 9.5 Cost

m after 60 steps (3 robots, s_kf = 10, 19 nodes held): about 17,000 characters in `repr`, measured in the integration test. That is dominated by the graphs and the per-node covariances, and it grows linearly with the nodes held. The CS-1 re-solve is a dense KKT solve, O((3N)³) per Gauss–Newton iteration, which is cheap at the ENG-0 s_kf = 10. It is marked as a shortcut in the code: it needs a sparse factorisation before runs at the §1.4 reference spacing s_kf = 1.

### 9.6 Follow-ups outside ROLE3's file scope

| Item | Owner | Action |
|---|---|---|
| R5-38 (b) | ROLE4 | Implement §9.1 in `simulator._odometry` and its entries; state it in SOFTWARE_INTERFACES §9; add the dt-invariance test |
| `scenario.slam.lc_kernel` | ROLE4 | ENG-0 entry (class P) in the engineering configuration with the calibration method of §9.2. Merge `cslam.REQUIRED_ENTRIES` into the run registry when M02 is wired into `run_episode` (row 7) |
| `PoseGraph` schema | ROLE4 | Move the registration from `cslam.py` into `messages.SCHEMAS` at the next edit of the messages module (marked as a shortcut in the code) |
| NOTATION x_{i,t} | ROLE1 | §3 defines x_{i,t} "in its own frame F_i". Under §1.1 (R5-24 (c)) x is in F_W. This brief allows new symbols only |
| CL-17 symbols | ROLE1 | d_f, r_o, E_i and the other CL-17 symbols, as listed in CL17_M22_CHECK, at the CL-17 record |
| §9.4 item 1 | ROLE1, owners of the consumers | Decide among (a), (b) and (c) |
| Logs and board | ROLE1 | DECISION_LOG, RESEARCH_PROGRESS_LOG, CONSISTENCY_AUDIT (E66 closed by the ROS2 §7.1 and NOTATION edits), OPEN_RESEARCH_QUESTIONS, PHASE-STATUS row 2, STATE.md. The M02 brief does not list them |

### 9.7 IMapProvider 1.1: the deployment plan (DECISION_LOG 86 (a))

**From:** ROLE3. **Date:** 2026-12-10. This resolves the blocker of §9.4 item 1 with option (c). It is a MINOR change under SOFTWARE_INTERFACES §10: a new factory input whose default keeps the 1.0 behaviour.

- **Input.** `CSlamMap(params)` accepts `params["deployment_plan"]`, and `CSlamMap.from_config(config, deployment_plan=None)` passes it through. It maps each robot id j to j's approximate start pose in F_W, as (x, y) in `METRES` and θ in `DIMENSIONLESS`. Unit tags and finiteness are checked when the operator is built. The covariance is Σ_{Wj}^0 from `scenario.robot.pose_sigma_xy` and `scenario.robot.pose_sigma_theta` (§1.4), the same entries as in 1.0. No new configuration entry is needed [PROPOSED].
- **Effect.** The first `update` stores the plan and Σ_{Wj}^0 in m. `get_transform(i, j)` for a j whose graph has not reached i returns T^{ij} = T^{iW}·T^{Wj} with status prior-only. T^{iW} and its covariance come from i's solve. T^{Wj} is the plan pose with Σ_{Wj}^0, and the cross-covariance is zero, because j is not in i's solve. When j's graph arrives, j's own prior mean (its ξ_{j,0} x) replaces the plan pose, as in 1.0. For a j outside the plan, the call still raises `LookupError` until j's graph arrives. Without the input, m holds no plan entry and every output equals 1.0 (test `test_without_deployment_plan_m_is_unchanged_from_1_0`). The plan is not a factor of CS-1, so the solve is unchanged [PROPOSED].
- **Limitation [HYPOTHESIS: the effect on M-MAPC is small].** The simulator starts every robot exactly at the centre of its depot cell, with heading 0. A plan built from the depot cells is therefore exact where COLLABORATIVE_SLAM §3 calls it approximate, so the prior-only T^{ij} is more accurate than its stated Σ_{Wj}^0 says: its covariance is conservative, not optimistic (corrected in §9.8 from ROLE5's measurement, R5-63). The robot's own prior is not exact: ξ_{i,0}'s x carries the M04 start-pose noise. ROLE5 checks the effect against E2. Adding start-pose noise to the plan would change the B1 digest and is not done now (DECISION_LOG 86 (a)).
- **Where the plan comes from: no robot-side source exists yet.** The depot cells are not a configuration entry. `maps.generate_map` computes them from the generated map: the first reachable street cells of the top street row. So the plan depends on the map of each (family, index), and no fixed entry of `engineering_v0.toml` can hold it. The depot is not in the ground-truth tap, but no ISimulator output gives it to the robot side either. Robot-side code may not derive it from the map, because that would read the map ground truth (E2). Proposal, for ROLE1 and ROLE4: an additive ISimulator change (MINOR) that publishes the plan next to `Simulator.geometry()`, for example `Simulator.deployment_plan()`. It would return, in robot-id order, the centre of each depot cell with heading 0, which are the values `reset` uses to place the robots. `run_episode` passes it to `CSlamMap.from_config` when M02 is wired in (row 7). Until then the plan enters only in tests. The 1.1 code and its tests do not depend on this choice.
- **Tests.** `test_deployment_plan_gives_prior_only_transform_before_the_peer_graph_arrives` checks the mean and all three covariance blocks against J_a Σ_{Wi}^0 J_aᵀ + J_b Σ_{Wj}^0 J_bᵀ for two peers before any graph arrives. It also checks the error for a robot outside the plan, and that the peer's own prior takes over once its graph arrives. `test_deployment_plan_input_is_checked` covers missing or wrong unit tags, a negative id and a non-finite pose.
- **Code-only tree (M02-1, DECISION_LOG 87).** `test_version_constant_matches_section_10_table` now skips when SOFTWARE_INTERFACES.md is not in the tree, with the same guard as the ISimulator test.

### 9.8 Fix round after the M02 review FAIL (DECISION_LOG 92)

**From:** ROLE3. **Date:** 2026-12-10. **Basis:** [M02 review](../qa/P3_M02_INDEPENDENT_REVIEW_2026-12-10.md), R5-61, R5-62, R5-66 (a), (b), (d) and the plan-use rule of DECISION_LOG 92 (a). R5-64 (dense KKT) is not part of this round. No operation, input or output changes, so IMapProvider stays at 1.1 under SOFTWARE_INTERFACES §10.

- **R5-61 (Major), fixed.** `CSlamMap.update` now starts from `fresh(xi["m"])`, the M05 deep copy (`swarmsim.core.state.fresh`), instead of the shallow `dict(xi["m"])`. The later in-place writes into `graphs`, `lc`, `last_lc`, `tf_v` and `est` therefore touch only the copy, and the ξ_{i,t} snapshot that later SF-3 operators read is unchanged. Test: `test_update_leaves_the_input_snapshot_unchanged` (`code/tests/unit/test_cslam_oracles.py`) drives three robots for eight steps, with closures at every keyframe and every graph delivered to every peer, so both the re-solve path and the leaf path run. It passes the live snapshot (not a copy) to `update` and compares the M05 canonical hash `xi_hash` of the snapshot before and after each call. With the shallow copy restored, the test fails.
- **R5-62 (Minor), fixed.** New oracle tests in `code/tests/unit/test_cslam_oracles.py`. They compose SE(2) poses as homogeneous matrices, not with the estimator's helpers, take the joint covariance from an independent full CS-1 re-solve, and propagate it by central differences. Every covariance is anisotropic test data, and the node headings are far from multiples of π/2, so a missing rotation shows. They cover: the leaf extension against the full re-solve, `cross0` included (M8); `get_pose` own and W covariances (M1, M9); the `derive_position` covariance with R(θ) Σ_rel R(θ)ᵀ (M2); the plan branch with a robot whose start differs from its plan pose (M6); and a kernel-rejected closure that attaches but leaves the status prior-only (M7). Each of the six mutants is killed on a scratch copy (commands in the hand-back).
- **R5-66 (a), (b), (d), fixed as wording.** SOFTWARE_INTERFACES §1.3 now states that Σ_rel is rotated into F_W, and that the refined status counts only kernel-active closures. P3_BRIEFS §5 now reads `IMAPPROVIDER_VERSION = "1.1"`.
- **Plan-use rule (DECISION_LOG 92 (a)).** SOFTWARE_INTERFACES §1.1 (write path) now states that robot-side code reads the plan only as `plan[j]`, j ≠ i, inside the prior-only branch of `get_transform`, and never as a robot's own start pose. It also states that the prior-only covariance is conservative (mean NEES 1.46 against 3, ROLE5 probe P5). A static check fits the R5-20 audit style, so it was added: `test_static_plan_audit_only_get_transform_reads_plan_j` in `code/tests/regression/test_r5_20_read_audit.py` scans the source tree, default deny, for every access to `plan` or `deployment_plan` and for every indexed read of a plan. Accesses are allowed only in the simulator and in `CSlamMap.__init__`, `from_config`, `update` and `get_transform`, and the only indexed read allowed is `plan[j]` in `get_transform`. `test_static_plan_audit_detects_own_start_pose_reads` shows that it flags `plan[i]` and a read from another module. Limit, as for R5-65: it is syntactic, so access through `getattr`, `vars` or `__dict__` strings, or iteration over the whole plan, is not seen. A harness that passes the plan to the factory (row 7) must be added to its allow list by name.
- **Correction to §9.7.** The limitation bullet said the exact plan makes the prior-only T^{ij} optimistic against Σ_{Wj}^0. ROLE5's measurement shows the reverse for the covariance: it is conservative. The plan is more accurate than its stated covariance, until the peer's graph arrives (R5-63 (ii)). The DECISION_LOG 86 (a) wording is ROLE1's to correct.
