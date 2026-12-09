# D-8 Change Note: IMapProvider 1.0

**From:** ROLE3 SLAM / navigation owner. **To:** ROLE1 Orchestrator. **Date:** 2026-12-10. **Basis:** DECISION_LOG 69, [P3_BRIEFS](../../implementation/P3_BRIEFS.md) §2. **Frozen text:** [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §1 (IMapProvider 1.0) and §10 (versions and the change rule).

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
| A8 | Log-odds tag | not stated | `NATS` | INTEGRATED_MODEL states that log-odds are "dimensionless (nats)". `NATS` is a distinct base in `units.py`, so a log-odds cannot be compared with a probability or a plain number by mistake. **Consequence:** a threshold such as "occupied if L > 0" must be written with `Quantity(0, NATS)` |
| A9 | Common pre-condition | none | P0: at least one `update` has run, otherwise an error | Initialisation cannot depend on the robot (II-1), and the reset observation reaches the Core only as the start pose x. An error is safer than a silent default map |
| A10 | `get_pose` | pose in F_i, 3×3 covariance, node id valid "until graph compaction" | adds v and step index k. The pose is the CS-1 graph estimate. The node id is valid for the whole episode, because the 1.0 emulator never compacts | k ties the pose to the simulator step. Compaction is not needed in P3–P10, and an unspecified compaction would break `derive_position`. A compacting implementation needs a new version that states how to re-anchor |
| A11 | `get_transform(i, j)` | "ids", post-condition "—" | i must be the calling robot. Status refined if and only if a loop-closure path links the two graphs. j = i gives the identity. Adds v | ROS2_INTERFACE_CONTRACTS §7.1 already serves the transforms per robot (`/r<i>/map/transforms`). Restricting i keeps the provider decentralised. The status rule makes "refined" testable |
| A12 | `get_fused_map` | grid, version, counts; "version monotone" | ω^{map} ≡ 1 in 1.0. Cells are in [L_min, L_max]. An unobserved cell is L_0 with count 0 | ω ≡ 1 until P5 is P3_BRIEFS row 3. The TR-5 weights come in P5 as a defaulted input, which makes that change minor (1.1) under §10. The cell bounds follow from the CS-2 clip |
| A13 | `get_submaps` | submaps with versions, clamped | adds the frame F_j, the cell size, the grid origin and the owner j | CS-2 evaluates L_i^sub(T^{iW} c), so the submap's frame must be explicit. Without its origin a grid cannot be transformed |
| A14 | `get_frontiers` | ids "deterministic from content" | frontier cell, 8-connectivity, id = hash of the sorted cell indices, minimum size calibrated, list sorted by id | Makes "deterministic from content" checkable, and gives the same id on every robot, which CBBA task ids need (M22) |
| A15 | `derive_position(anchor)` | one anchor in, (p_W, covariance) out | a batch of anchors in, one result per anchor out, with status ok or node-unknown, plus v | The batch form matches ROS2_INTERFACE_CONTRACTS §7.1 ("Batched to keep the call count O(updated nodes)"). node-unknown covers a peer node that has not yet arrived during a disconnection (COLLABORATIVE_SLAM §7) |
| A16 | `accessibility(a, b)` | reachable, length, risk; post-condition "—" | points in F_W. Adds v and the risk components. Equal to the M23 planner's path. reachable = 0 outside the grid or at an occupied endpoint. The z^risk threshold is applied by the caller | P3_BRIEFS row 5 ("`accessibility` matches the planner"). RL §3 defines risk as a sum of three named terms, so they are returned separately as well |
| A17 | `on_graph_update(callback)` | callback "called after loop closures with changed node ids" | **replaced by** `graph_updates(since)` → (v, changed node ids, complete) | **Breaking with respect to the earlier table.** A callback would run another module's code inside 𝕌^map, in the middle of SF-3. It would also need state outside ξ, which M05 forbids. The pull form gives the same information: later SF-3 operators read it from the map operator's output in the same pass. It matches the ROS 2 topic `/r<i>/map/graph_updates`, (map version, changed node ids), where "a version gap means … re-derive all anchors", which is complete = false here. No code calls `on_graph_update` (checked with grep over `code/`) |
| A18 | `is_healthy` | "bool + diagnostics" | the diagnostic fields are named, and healthy is defined | M24 needs a defined flag. Each condition is checkable in a test |
| A19 | Parameters | not listed | §1.4 table: each parameter with its owner and calibration method | Hard rule: an unknown parameter gets a method, never a value |

The earlier table had no version, and no code implements it. A17 is therefore a change made before the first version, not a change to a frozen version. It is still listed as breaking, so that ROS2_INTERFACE_CONTRACTS §7.1 is updated (§5).

## 2. Differences from the M05 `StubMap`

| # | Item | `StubMap` | IMapProvider 1.0 (through 𝕌^map) | Reason |
|---|---|---|---|---|
| S1 | Field m | `Quantity(count of scan hits, COUNT)` | the map state: own pose graph and submap, the latest copies of peers' submaps and graphs, version v, a bounded change history | CS-1, CS-2 and CS-3 need these. The stub held only a counter to exercise the write path |
| S2 | Field x | `pose_of(obs.estimate)`: (x, y `METRES`, θ `DIMENSIONLESS`) in the simulator's world coordinates, with no covariance and no node id | the `get_pose` result: pose in F_i from the graph, covariance blocks, node id, v, k | D15 and COLLABORATIVE_SLAM §3 put the robot's pose in its own frame F_i. The world position comes from `derive_position`. **Consumers that read x as a world position must switch to `derive_position`.** At P3 start nothing reads x except the hash exclusion II-1 |
| S3 | Initial x | the start-pose estimate, set by the Core | unchanged at k = 0, then used once as the prior mean of T^{Wi} | II-1: `init()` takes no arguments, so the robot-specific prior can only enter through x, which II-1 already excludes from the hash |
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
- **Measurement generator (simulator side).** It produces per-step odometry increments with drift noise, and inter-robot loop-closure measurements. A closure is generated when two robots' true positions at steps k_i and k_j lie within the loop-closure range, and the link i–j is up at the current step (`Channel.graph`). The generator delivers each robot only its own measurements, as new fields of `Observation` (ISimulator 1.1, additive).
- **Estimator (robot side, behind IMapProvider).** It holds the pose graph and the CS-1 solve, the submaps with CS-2, and CS-3.

**Why it is needed.** D15 [APPROVED] specifies "ground-truth-noised odometry" for the simulation. E2 forbids robot-side code to read ground truth. The two can only be reconciled if the noising happens where ground truth is visible.

**Why it reopens nothing.** D15 and the CS-1/CS-2/CS-3 equations are unchanged. Only the placement of the measurement generator is fixed.

**Rejected alternative.** Deriving odometry on the robot side from `Observation.estimate` gives no drift (I1) and cannot generate closures, which need a peer's true trajectory.

**Owners.** ISimulator 1.1 is a change to `simulator.py` and belongs to ROLE4. The generator's model belongs to ROLE3. **P3_BRIEFS row 2 (M02) depends on ISimulator 1.1.**

**Parameters (no value fixed):**
- Odometry drift noise, per metre travelled and per radian turned. In P3, take it from the target platform's wheel-odometry specification if one is stated. Otherwise run a sensitivity sweep and report it in the M02 test log. Re-estimate it in P11 from Gazebo differential-drive odometry against Gazebo ground truth.
- Loop-closure range. Use r_max^rng from the scenario configuration, because two scans overlap only within sensor range.
- Loop-closure measurement noise. Calibrate it so that emulated closure errors match the residuals of scan matching on simulated range scans at the same overlap.
- Loop-closure outlier rate (the cases the robust kernel ϱ of CS-1 handles). [OPEN]: set per scenario in the M02 brief, and re-estimated from the selected framework in P11.
- Map-channel bandwidth spent on closures. The 1.1 gate uses the link state only. The keyframe-exchange cost against the map-channel budget is [OPEN] (COMMUNICATION_ARCHITECTURE §7, ROS2_INTERFACE_CONTRACTS §10).

## 5. Follow-ups outside ROLE3's file scope (for the orchestrator)

1. Record IMapProvider 1.0 and ISimulator 1.0 in DECISION_LOG. The DECISION_LOG has no entry for ISimulator 1.0 yet; it exists only as the code constant.
2. Record CL-16 and assign ISimulator 1.1 to ROLE4 before the M02 brief (P3_BRIEFS row 2).
3. ROS2_INTERFACE_CONTRACTS §7.1: rename the `on_graph_update(callback)` row to `graph_updates(since)`, and note the unit tags and covariance blocks of §1.1 (A6–A8).
4. NOTATION: add the map version v, the covariance blocks Σ_pp, Σ_pθ, Σ_θθ, and the odometry increment (Δx, Δy, Δθ). The rule is one source of symbols, and these are used in SOFTWARE_INTERFACES §1 but not yet defined there.
5. Path-risk components (A16). The low-communication fraction needs a robot-side estimate of link quality at a cell, which no module provides yet [OPEN]. The M23 brief should state its estimation method; the candidate is the robot's own delivery record per visited cell.
6. Board, PHASE-STATUS D-8 row, RESEARCH_PROGRESS_LOG, CONSISTENCY_AUDIT and OPEN_RESEARCH_QUESTIONS (items 4 and 5 and the [OPEN] items of §4). ROLE3's brief does not allow writing them.

## 6. What a caller can rely on from 1.0

A caller can rely on the following. It can query robot i's map only through the nine read operations, on its own ξ_i. Every quantity carries an F-20 unit tag. Every map-dependent result names the version v it came from. Anchored positions re-derived at a newer v follow loop closures, and `graph_updates` tells the caller which anchors to re-derive.
