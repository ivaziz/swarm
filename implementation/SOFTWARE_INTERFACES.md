# Software Interface Specifications

> Language-neutral interface contracts (operations, inputs, outputs, pre/post-conditions). **Not code.** They define what each module promises, so that sub-teams can work in parallel.

## 1. IMapProvider 1.0 (SLAM sub-team ⇄ intelligence)

**Version 1.0, draft under revision (DECISION_LOG 73).** ROLE3 froze 1.0 on 2026-12-10 under DECISION_LOG 69 (D-8). ROLE5's [independent review](../docs/qa/P3_D8_INDEPENDENT_REVIEW_2026-12-10.md) gave FAIL, and DECISION_LOG 73 reopened D-8. This text is the revision for findings R5-16 to R5-30. The version stays 1.0 because nothing implements it yet. It counts as frozen only after ROLE5 gives PASS on this revision. The [D-8 change note](../docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) lists, each with its reason, every difference from the earlier unversioned table, from the M05 `StubMap` and from ISimulator 1.0, and its §7 maps each R5 finding to its fix. The concept comes from the predecessor's `ISLAMProvider` ([PREDECESSOR_ACO_ASSESSMENT](../research/PREDECESSOR_ACO_ASSESSMENT.md)), extended for C-SLAM uncertainty and anchoring ([COLLABORATIVE_SLAM](../mathematical_model/COLLABORATIVE_SLAM.md), D15) [APPROVED].

### 1.1 Scope and common rules [PROPOSED]

- **One provider per robot, no shared instance.** Robot i's provider is a read-only view of its own map state m_{i,t} ∈ ξ_i (SF-1). Only the operator 𝕌^map writes m_{i,t} and x_{i,t}, and it runs first in SF-3 (field ownership `OWNER` and order `SF3_ORDER` in the M05 core). No master and no server holds the map (hard rule 2).
- **Estimator variant (R5-29).** The 1.0 emulator is the D15 minimal variant. Each robot solves CS-1 on its own, over its replicated copy of the pose graph of every robot known to it: its own nodes and odometry factors, the peers' nodes and odometry factors delivered on the map channel, the inter-robot loop closures, and the T^{Wj} priors as prior factors. This is a per-robot solve. It is not the distributed solver that D15 lists as the extension. No robot solves for another, and no robot holds a master copy (hard rule 2) [PROPOSED].
- **Read path.** The nine operations of §1.3 are pure functions of m_{i,t} and of their explicit inputs. A caller evaluates them on its ξ_i snapshot, or on the map operator's output inside the same SF-3 pass. The same m_{i,t} and the same inputs give the same outputs. No operation makes a random draw.
- **Read rule for `Observation.estimate` (R5-20, decided by the orchestrator in DECISION_LOG 73 (c), note to CL-16).** ISimulator keeps publishing `Observation.estimate` at every step, so B1 is unchanged. No robot-side module reads its position or heading (`estimate.x`, `estimate.y`, `estimate.theta`) after k = 0. 𝕌^map does not read them either: it takes the start pose from ξ_{i,0}'s x, which the Core sets from the `reset` step result. A robot-side module gets its own pose and world position only through this interface. The flags `battery`, `alive`, `mobile`, `range_ok` and `camera_ok` stay readable. A read audit enforces the rule in the same way as the M05 write audit, and it is part of the M02 definition of done [PROPOSED].
- **Write path (R5-24).** The write path is not part of the read interface. 1.0 still fixes it, so that implementations stay interchangeable. It uses the M05 operator form: `init() → {m}` and `update(ξ_{i,t}, a_{i,t}, o_{i,t+1}, deliveries, earlier) → {m, x}`. `init()` returns no x: the Core keeps the start pose it was given (`init.setdefault`), so an x from `init()` would be discarded. `MapGeometry` (shape, cell size), the `scenario.slam` entries and the range-sensor parameters enter through the operator factory that the Core calls (`Core(operators=...)`), not through `init()` or `update`. The factory builds the same operator for every robot, so II-1 holds. At run time `update` reads the robot's own ISimulator `Observation` (scan, `odometry`, `loop_closures` and the flags above) and the deliveries addressed to i. It reads the content of map-channel deliveries only. Deliveries on other channels enter only the link record of the risk layer, through their sender and step. It never reads the ground-truth tap (metric isolation, E2).
- **Frames.** F_i is robot i's odometry frame. F_W is the world frame anchored by the known deployment area (COLLABORATIVE_SLAM §3). T^{ij} maps F_j to F_i ([NOTATION](../mathematical_model/NOTATION.md)).
- **x stays in F_W (R5-24).** ξ_{i,0}'s x is the start-pose estimate in F_W. After every `update`, 𝕌^map writes to x the pose part of `get_pose(frame = W)`: x, y (`METRES`) and θ (`DIMENSIONLESS`), the same type as the M05 `pose_of`. x never changes frame.
- **Initialisation.** `init()` returns an empty map state with v = 0. It takes no arguments, so ξ_{i,0} cannot depend on the robot (II-1). The first `update` takes the prior mean of T^{Wi} from ξ_{i,0}'s x, with covariance Σ_{Wi}^0.
- **Value types of m (R5-25).** m is built only from the value types that the M05 functions `state.fresh` and `state._canon` accept: mappings, tuples, lists, sets, numpy arrays, `Quantity`, scalars, strings and dataclasses of these. A custom class raises `TypeError` in the II-1 hash. M05 copies m several times per primitive step (ROLE5 measured 11 copies in one steady-state step), so the size of m is a cost item of the M02 brief. A cheaper copy rule would be an M05 change, outside this interface.
- **Map version v.** v is a count. It is 0 after `init()`. It increases by exactly 1 at each `update` that changes a submap, the pose graph or a transform, and stays the same otherwise. Every output that depends on the map carries the v it was computed from.
- **Unit tags (F-20, `code/src/swarmsim/units.py`).**
  - Positions and lengths are `METRES`.
  - Headings and rotations are `DIMENSIONLESS`, in radians. `units.py` has no angle base, and the M05 `pose_of` tags heading the same way.
  - Log-odds are `NATS` (INTEGRATED_MODEL: "Log-odds and LLRs are dimensionless (nats)").
  - Versions, cell counts and observation counts are `COUNT`. Step indices are `STEP`.
  - Weights, fractions and path risk are `DIMENSIONLESS`.
  - Identifiers (robot ids, node ids, frontier ids) are labels, not quantities, and carry no tag.
- **Covariances with mixed units.** A `Quantity` has exactly one unit, so every covariance over (x, y, θ) is returned as three tagged blocks: Σ_pp (2×2, `METRES**2`), Σ_pθ (2×1, `METRES`) and Σ_θθ (1×1, `DIMENSIONLESS`). Together the three blocks form a symmetric positive semi-definite 3×3 matrix. A position-only covariance is Σ_pp alone.
- **Common pre-condition P0.** At least one `update` of robot i's 𝕌^map has run. A call before that raises an error. It never returns a default. Before the first update, a caller has only the start-pose estimate in x.
- **Pose nodes and node ids (R5-27).** Robot i creates a pose-graph node at step 0 and at every step k that is a multiple of the keyframe spacing s_kf (in steps, §1.4). The node id is the step index k of its keyframe. It is a label, so (robot j, k) names the same node on every robot without coordination. s_kf is a `scenario.slam` entry that the simulator's closure generator and the estimator both read. The 1.0 emulator never compacts the graph, so a node id, once issued, stays valid for the whole episode. An implementation that compacts needs a new version under §10, and that version must state how anchors are re-anchored.
- **Inter-robot loop closures (R5-27, CL-16) [PROPOSED].** ISimulator 1.1 generates the closures and the estimator relies on these rules:
  1. *Pairs.* A closure for the pair {i, j} is generated only at a keyframe step k, between the poses of i and j at k (k_own = k_peer = k, a rendezvous closure). The gate is the one of §9: link i–j up in E_t, both robots alive with a working range sensor, and true distance ≤ r_max^rng.
  2. *Rate.* At most one closure per unordered pair per keyframe step. The rate follows from s_kf and the gate, and has no parameter of its own.
  3. *Delivery.* One measurement per pair and step, drawn once, from the `loop_closure` stream of the lower robot id. Both robots receive it, each in its own frame: j receives the inverse transform, with its covariance propagated to first order. The factor id (min(i, j), max(i, j), k) is the same on both robots, so a closure that reaches i directly and again through j's graph on the map channel enters CS-1 once.
  4. *Attachment.* The closure is a factor between node (i, k) and node (j, k). Both nodes exist, because both robots create a keyframe at k. If i has not yet received j's node k, i keeps the factor in m and adds it to the graph when the node arrives.
  5. *Past trajectories [OPEN].* COLLABORATIVE_SLAM §9 generates closures "when trajectories overlap within range", which includes a robot's current pose against a peer's past keyframe. Rule 1 does not generate these. Without them, T^{ij} is refined only when two robots meet within r_max^rng while linked. The node-id rule already allows k_own ≠ k_peer, so adding them is an additive ISimulator change and leaves this interface unchanged. Rule for that extension: at a keyframe step k of i, the candidate is the keyframe k′ < k of j whose true position is nearest to i's true position at k, within r_max^rng, with the link i–j up at k. At most one such closure per ordered pair per keyframe step, delivered and attached as in rules 3 and 4. The M02 build may proceed on rule 1. The extension is needed before any M-MAPC result of P3 row 2 is reported.
- **Cell classes (R5-16) [PROPOSED].** A cell c of L_W with fused observation count n_W(c) is *unobserved* if n_W(c) = 0. Otherwise it is *occupied* if L_W(c) ≥ L_occ, *free* if L_W(c) ≤ L_free, and *uncertain* in between. The thresholds are compared as `NATS` and must satisfy L_min ≤ L_free < L_0 < L_occ ≤ L_max, so that only evidence beyond the prior moves an observed cell out of the uncertain class. `get_frontiers`, `accessibility` and the risk layer use these classes and no other rule.
- **Observation counts (R5-21).** n_j(c′) is the number of range rays whose inverse-sensor update touched cell c′ of submap j, as a hit or as a pass-through, counted in j's own update. The fused count is n_W(c) = Σ_j n_j(T^{jW} c) over every robot j known to i, with the resampling rule below. Submaps hold raw contributions only, so no ray is counted twice.
- **CS-2 evaluation (R5-22).** (a) L_min ≤ L_0 ≤ L_max is a condition on the §1.4 calibration. (b) If T^{jW} c falls outside j's grid, j contributes L_j^sub = L_0 (a zero term in CS-2) and n_j = 0. (c) Resampling is nearest-cell: the centre of c is mapped by the mean of T^{jW}, and the cell of j's grid that contains it is used. A centre on a cell boundary goes to the lower index. There is no interpolation. Transform uncertainty enters CS-2 through ω^{map} (TR-4) from P5 on, not through the resampling. (d) Every operation that reads L_W uses the same fusion weights (§1.2).
- **Risk layer and path risk (R5-23) [PROPOSED].** M03 owns the per-cell risk layer and M23 owns the planner and the integration along a path, as in the M03 and M23 rows of [MODULE_SPECIFICATIONS](../architecture/MODULE_SPECIFICATIONS.md). The layer has three indicators per cell, each in {0, 1}:
  - unknown space u(c) = 1 if c is unobserved or uncertain;
  - narrow passage r(c) = 1 if c is not occupied and the distance between its centre and the centre of the nearest occupied cell is below the clearance d_nar;
  - low communication l(c) = 1 if i has spent s_i(c) > 0 steps in c and, of those, the number of steps with at least one delivery from a peer on any channel is below q_comm · s_i(c). A cell i has not visited has l(c) = 0. The link record (s_i, and the steps with a delivery) is kept in m. The cell is that of i's world position x at the step.

  The per-cell cost is ρ(c) = u(c) + r(c) + l(c). For a path P whose segment of length ℓ_m lies in cell c_m, the path risk is risk(P) = Σ_m ℓ_m ρ(c_m) / Σ_m ℓ_m. This is the sum of three length fractions, each in [0, 1], so risk(P) ∈ [0, 3]. It is the "Σ risk along planned path" of REINFORCEMENT_LEARNING §3, normalised by path length. risk_max stays the RL §3 pilot maximum. A path with a = b has length 0 and risk 0.
- **Planner (R5-19) [PROPOSED].** The M23 planner is A* over cell centres of L_W with 4-connected moves, which matches the reachable set of the simulator's mover (DECISION_LOG 48). Every cell that is not occupied is traversable. Unobserved and uncertain cells cost their risk. A move into cell c′ costs ℓ · (1 + λ_path ρ(c′)), with ℓ the cell size and λ_path ≥ 0 the risk weight (`DIMENSIONLESS`). Ties between equal-cost nodes break toward the lower (row, column) index, so the path is a function of L_W, ω^{map} and λ_path. M23 sets λ_path from the active z^risk level by the rule of §1.4, and `accessibility` is called with the same λ_path.

### 1.2 Fusion weights in 1.0 [PROPOSED]

CS-2 uses ω_{fi}^{map}(c), which M11 supplies through TR-5. M11 is built in P5. Until then, IMapProvider 1.0 fuses with ω_{fi}^{map} ≡ 1 for every robot and every cell ([P3_BRIEFS](P3_BRIEFS.md) row 3). In P5 the TR-5 weights arrive as a defaulted input of every operation that reads L_W: `get_fused_map`, `get_frontiers` and `accessibility` take the same ω input, so the three never fuse with different weights (R5-22 (d)). The caller reads ω from its ξ_i snapshot. The default keeps the 1.0 behaviour, so under §10 that change is minor (1.1). MODULE_SPECIFICATIONS M03 lists ω^{map} as M03 internal state. Under this interface ω is held in ξ_i by M11 and passed in, and the M03 row needs the same wording (follow-up in the change note §7).

### 1.3 Operations

| Operation | Inputs | Outputs (unit tags) | Pre-conditions | Post-conditions |
|---|---|---|---|---|
| `get_pose(frame)` | frame ∈ {own, W}, default own (own robot only) | own pose in the requested frame (F_i or F_W): x, y (`METRES`) and θ (`DIMENSIONLESS`, wrapped to (−π, π]); covariance blocks Σ_pp, Σ_pθ, Σ_θθ; pose-node id (label); v (`COUNT`); step index k (`STEP`) | P0 | The pose is the pose-graph (CS-1) estimate of the newest own node, not `Observation.estimate` (read rule, §1.1). For frame = W it is T^{Wi} applied to that node, and its covariance is first-order propagation of the joint covariance of (x_node, T^{Wi}) from i's CS-1 solve, cross-covariance included. This is the world heading and its covariance that M23 needs (R5-26), and the value 𝕌^map writes to x (§1.1). The node id stays valid for the whole episode (§1.1). Peers' poses come from HEARTBEAT and `get_transform` |
| `get_transform(i, j)` | i = own robot id; j ∈ 𝒩 | T^{ij} ∈ SE(2): translation (`METRES`) and rotation (`DIMENSIONLESS`); covariance blocks over (t_x, t_y, φ); status ∈ {prior-only, refined}; v (`COUNT`) | P0; i is the calling robot; j ∈ 𝒩 | The status is refined if and only if at least one inter-robot loop closure links i's graph and j's graph, directly or through a third robot. Otherwise it is prior-only, and T^{ij} = T^{iW}·T^{Wj} from the Σ_{Wi}^0 priors. For j = i the result is the identity, with zero covariance and status refined. The covariance is the Σ_{T^{ij}} that TR-4 and the KR §3 spatial test consume |
| `get_fused_map()` | none | log-odds grid L_W in F_W (`NATS`; shape and cell size from `MapGeometry`); per-cell observation count (`COUNT`); v (`COUNT`) | P0 | L_W is CS-2 over the submaps of every robot known to i, with ω^{map} ≡ 1 (§1.2), evaluated by the CS-2 evaluation rules (a)–(c) of §1.1. It is computed from submaps only, never from a peer's fused view. Every cell lies in [L_min, L_max]. The count is n_W(c) of §1.1. A cell with count 0 equals L_0. v never decreases between calls |
| `get_submaps()` | none | for each robot j known to i: L_j^sub as a grid in F_j (`NATS`, with its cell size and its origin in F_j in `METRES`); the submap version (`COUNT`); j (label) | P0 | Each L_j^sub is clamped to [L_min, L_max] in its own update (CS-2). A peer's submap is the latest copy delivered to i, and i never modifies it. These submaps are the inputs of CS-2 as M03 evaluates it |
| `get_frontiers()` | none | list of (frontier id (label), centroid in F_W (`METRES`), size (`COUNT`, cells), v (`COUNT`)) | P0 | A frontier cell is a free cell of L_W (§1.1 classes) with at least one unobserved edge neighbour. A cluster is an 8-connected component of frontier cells. The centroid is the mean of the cluster's cell centres in F_W. The id is the lowercase hexadecimal SHA-256 digest of the cluster's cells sorted by (row, column), each written as row then column in 32-bit unsigned big-endian form. Equal cell sets therefore give equal ids, on every robot, in every run and in every implementation (R5-17). The converse does not hold: fused views differ slightly between robots (CS-2), so one physical frontier can have different cell sets, and then different ids, on two robots. Frontier identity across robots is therefore not by id. M22 matches frontier tasks across robots by their centroids (proposed CL-17 in the change note). Clusters below the M03 minimum size are dropped. The list is sorted by id |
| `derive_position(anchors)` | a sequence of anchors, each (robot j (label), node id (label), o_rel = (dx, dy) in the node's frame (`METRES`), Σ_rel (2×2, `METRES**2`)) | one result per anchor, in input order: p_W (`METRES`), position covariance Σ_pp (`METRES**2`), status ∈ {ok, node-unknown}; v (`COUNT`) | P0; each node id was issued by robot j | Status ok: p_W = T^{Wj}(x_node) ⊕ o_rel, which is CS-3 evaluated on i's current graph at version v. The covariance is first-order propagation of the joint covariance of (x_node, T^{Wj}) from i's CS-1 solve, including their cross-covariance, plus Σ_rel. o_rel is independent of both, so it has no cross term (R5-30). Status node-unknown: i has not yet received j's node (for example during a disconnection), and no position is returned. After a loop closure, a call at the new v returns the moved position, with no reconciliation step |
| `accessibility(a, b, λ_path)` | a, b: points in F_W (`METRES`); λ_path: risk weight (`DIMENSIONLESS`, ≥ 0), required, no default | reachable ∈ {0, 1}; path length (`METRES`); path risk (`DIMENSIONLESS`, in [0, 3]) with its three components (`DIMENSIONLESS`, each in [0, 1]); v (`COUNT`) | P0; λ_path ≥ 0 | The planner of §1.1 computes the result on L_W at version v with weight λ_path. The path is the one M23 executes when it plans on the same L_W version, the same ω^{map} and the same λ_path (R5-19). Path length is Σ_m ℓ_m, without the risk factor. Path risk and its components are those of §1.1 (unknown space, narrow passage, low communication). reachable = 0 if a or b lies outside the grid or in an occupied cell, or if no path exists; length and risk are then absent. The caller applies the z^risk accessibility threshold; this operation does not |
| `graph_updates(since)` | since: a map version (`COUNT`) | v (`COUNT`); moved nodes: (robot j (label), node id (label)) pairs, sorted; moved transforms: the robots j whose T^{Wj} changed (labels); complete ∈ {true, false} | P0; since ≤ v | A node (j, k) is listed if and only if it is new after `since`, or its world pose T^{Wj}(x_node), mean or covariance, at v differs from that at `since`. A change of T^{Wj} alone, for example a closure that refines only the transform, therefore lists every node of j known to i, and j is also listed under moved transforms (R5-18). complete = true: the list covers every change after `since`, so every anchor whose `derive_position` result changed lies on a listed node, and re-deriving those anchors is enough. complete = false: the change history after `since` (depth H_v, §1.4) is no longer kept, and the caller must re-derive every anchor. since = v gives empty lists with complete = true. This operation replaces the callback form `on_graph_update(callback)` (see the change note) |
| `is_healthy(k)` | k: the current step index (`STEP`) | healthy (bool); diagnostics: step index of the last update (`STEP`); range sensor usable (bool, the `range_ok` flag of the last ingested `Observation`); covariance check passed (bool); steps since the last inter-robot loop closure for each peer (`STEP`); v (`COUNT`) | none: valid before P0, and returns healthy = false there | healthy = true if and only if P0 holds, the last update ingested step k, the range sensor is usable, and every exposed covariance is finite and positive semi-definite. healthy = false raises the M24 health flag (R5-30) |

### 1.4 Parameters behind the interface (no value fixed here)

| Parameter | Owner | Calibration or estimation method |
|---|---|---|
| L_min, L_max | M03 | COLLABORATIVE_SLAM §5: the tightest bounds that keep the occupancy error of static cells at the unclamped level, on simulated runs with moved obstacles |
| L_0 | M03 | The log-odds of the occupied-cell fraction of maps generated from training seeds of the scenario family. Never estimated from the evaluation map. Condition: L_min ≤ L_0 ≤ L_max; if the calibrated values violate it, the calibration record says so and ROLE3 raises it to the orchestrator (R5-22 (a)) |
| L_free, L_occ (cell classes, §1.1) | M03 | On training-seed pilot runs, the pair that satisfies L_min ≤ L_free < L_0 < L_occ ≤ L_max and minimises the number of observed cells whose class disagrees with the ground-truth occupancy, an uncertain cell counting as a disagreement. The ground truth comes from the tap, offline and on the M25 side, never at run time. The calibration record reports free-as-occupied and occupied-as-free counts separately (R5-16) |
| Inverse-sensor-model increments ΔL_hit, ΔL_miss of the own submap | M02 | The log-likelihood ratios of a hit and of a pass-through, given an occupied versus a free cell, measured on simulated scans of training-seed maps against ground-truth occupancy (offline). Distinct from B1's l_hit and l_miss (NOTATION) and from the CS-2 values (R5-21) |
| Σ_{Wi}^0 | M02 | The spread of the initial M04 estimate: σ_xy^M04 and σ_θ^M04 of the scenario configuration |
| Odometry drift; loop-closure range and noise | M02, on the simulator side (CL-16) | Given in the change note §4 |
| Keyframe spacing s_kf (`scenario.slam`, read by the simulator and the estimator) | M02 | The largest spacing that leaves M-MAPC unchanged, within its seed-to-seed spread, on nominal pilot runs |
| Loop-closure rate | none of its own | Follows from s_kf and the gate (§1.1, closure rule 2) |
| Change-history depth H_v (`graph_updates`) | M02 | The largest version gap between consecutive `graph_updates` calls of any consumer, logged on nominal pilot runs (R5-21) |
| Minimum frontier size | M03 | The largest value that does not lower M-COV on nominal pilot runs |
| Clearance d_nar (narrow passage) | M03 | P3: a sensitivity sweep reported in the M03 test log, because the simulator's robot has no footprint. P11: the target platform's footprint radius plus the Nav2 inflation margin |
| Delivery fraction q_comm (low communication) | M03 | On training-seed pilot runs, the value that minimises the disagreement between l(c) and the ground-truth link state (every link from i to a peer down while i was in c), offline from the tap |
| Risk weight λ_path for each z^risk level | M23 | Level 2: pilot grid search on training seeds for the value that maximises M-COV per unit energy under the analytic policy w_0. Levels 1 and 3: the level-2 value times the z-scale factor of the path-risk feature at that level (REINFORCEMENT_LEARNING §3), so the planner and the bid weigh path risk in the same ratio |

## 2. IKnowledgeStore (M16)

| Operation | Input | Output | Pre / Post |
|---|---|---|---|
| `append(record)` | evidence / decision / status / lexicon / own-origin-count record | record id (origin, seq) | Post: vc_i[i] incremented (own seqs are always contiguous) |
| `merge(records)` | remote records | touched keys | Post: CRDT join; idempotent. A record is new iff its id is not in the G-Set. vc_i[j] advances only over contiguous seqs; higher seqs go to the gap buffer [PROPOSED] |
| `summary()` | — | vector clock (contiguous semantics), gap-buffer seqs per origin, digests | — |
| `missing(j)` | origin j | AE_REQUEST seqs: all s with vc_i[j] < s ≤ max(vc_j^{last}[j], max buffered seq), minus seqs already in the gap buffer; plus gap count vc_j^{last}[j] − vc_i[j] (FR-4) | vc_j^{last}[j] is j's own latest seq from its HEARTBEAT |
| `delta_since(summary)` | peer summary (vc and gap seqs) | records missing at peer | Post: does not resend ids listed in the peer's gap buffer |
| `own_counts(fact, origin)` / `set_own_counts(fact, r, s)` | fact key, origin / counts | (r^own, s^own) per origin | Pre for set: origin = self (single-writer per origin). Pooled counts are private and are not exposed here |
| `decided(key)` | decision key | DECIDE record with the highest ballot, or none | Deterministic fold over the DECIDE G-Set (NC-2) |
| `query(key)` | key | evidence set / register / decision list | — |
| `retract(ids, reason)` | own evidence ids, reason ∈ {provenance, fault} | RETRACT record | Pre: ids owned by self; a value-based reason is rejected |
| `resolutions(key)` | key | resolution history | — |

## 3. ILearner (M08/M09)

| Operation | Input | Output |
|---|---|---|
| `select_strategy(φ)` | context | z |
| `bid(u, ψ)` | candidate, features | value |
| `update_goal(transition)` | (ψ, R-sequence, next ψ′) | δ |
| `update_macro(φ, z, G)` | — | — |
| `replay_update(ψ_ε, G_ε^MC, ω_ε)` | replay record (M15) | none; RL-5 update with Monte-Carlo target, no bootstrap; ω_ε = 1 own, reception ω for peer records [PROPOSED] |
| `apply_correction(record_old, ΔR)` | (k_old, τ_old, φ_old, z^d_old, ψ_old, l, Δk) from M06, reward correction | none; HL-1 on the bandit of z^d_old, HL-2 on w (clipped); dropped beyond H_corr [PROPOSED] |
| `snapshot()` / `restore(ℓ)` | — / entry | entry / — |
| `export_component(kind)` / `apply_component(component, mode ∈ {replace, blend ρ_b})` | — | — |

## 4. ITrust (M11)

`weight(msg) → ω ∈ [0,1]`; `record_outcome(source, class, consistent ∈ {0,1}, strength w_o)`; `trust(source, class) → (T, r, s)`.

[PROPOSED, aligned with TR-3, TR-5, TR-7]:
- `weight(msg, t^rec)` is called **once**, when the item is integrated. It computes Q^ev from age^rec = t^rec − t^obs and stores (t^rec, Q^ev, ω) in the private reception table under the item id. Later calls return the stored value (`reception(id) → (t^rec, Q^ev, ω)`). For the target-evidence class, conf and c^int are set to 1.
- `check_target(j, g, Λ^{−j})` applies TR-7: compare j's evidence on g with Confirmed if Λ_{i,g}^{−j} ≥ A^SPRT, with Rejected if Λ_{i,g}^{−j} ≤ B^SPRT, and record no outcome otherwise.

## 5. IComm (M19)

| Operation | Contract |
|---|---|
| `send(msg, dest ∈ peer \| broadcast)` | Returns a send id. Safety types bypass the budget. |
| `on_receive(type, handler)` | Handlers are called with decoded messages and c^int |
| `link_quality(j)` | q̂_{ij} |
| `profile()` | current h = (λ_c, B, κ_v, θ_use) |
| `ack(msg_id)` | Delivery ACK (CR-1), immediate |
| `report_usefulness(msg_id, used, decision_changed, ΔR_j^obs, truncated)` | Deferred usefulness ACK, sent W_KS steps after use (KS-6). ΔR_j^obs is present only when decision_changed = 1 [PROPOSED] |
| `on_usefulness(handler)` | Delivers usefulness reports to M10 (KS-2, KS-4 learning) |

## 6. ILexicon (M17/M18)

`encode(content, hearer) → (symbols, verbose?)`; `decode(symbols, versions, ctx) → (ẑ, c^int)`; `update(outcome)`; `digest() → hashes`; `active_vocabulary(version)`.

## 7. IVerification (M21)

`ingest(observation)`; `belief(g) → λ`; `state(g) → {Detected, VerificationPending, Confirmed, Rejected, Unverified}` (private) and `team_state(g)` (from DECIDE); `verification_tasks() → list`; `pivot(g, t) → evidence ids`.

[PROPOSED, aligned with MAV-3, MAV-7, TR-7 and RW-1]:
- `statistic(g) → Λ_{i,g}` (MAV-7). All comparisons with A^SPRT, B^SPRT use Λ, never λ.
- `statistic_without(g, j) → Λ_{i,g}^{−j}` (TR-7), consumed by ITrust.
- `thresholds() → (A^SPRT, B^SPRT)`, computed from α^rob = α_err/N and β^rob = β_err/N (MAV-3) read from configuration.
- `cluster(g) → association-cluster id`; `first_resolution(cluster) → (first Confirmed or Rejected time, pivots)`, used by M06 to count N_conf, N_rej once per cluster and to charge N_fp to the pivots of the first confirmation.
- Reception order per cluster decides ρ^ind (first in its cluster by order of reception at i).

## 7a. INegotiation and IConsensus (M12, M13) [PROPOSED]

| Operation | Input | Output | Pre / Post |
|---|---|---|---|
| `propose(π, deadline)` | candidate decision | proposal with key(π), b_π = (n_π, own id), last-decided ballot for key(π) | n_π exceeds every counter seen for key(π) |
| `vote(proposal)` | received PROPOSE | YES or NO | YES only if lock(key) ∈ {∅, b_π}, b_π is the highest open ballot seen for the key, and the proposal's last-decided ballot equals the local one (NC-2). Post on YES: lock(key) ← b_π |
| `on_decide(record)` | DECIDE | — | Releases lock(key) if it equals the decided ballot |
| `lock(key)` | key | (b_π, expiry) or none | Expiry T_lock ≥ deadline + δ_clk. Locks persist across reboot, or the robot stays silent for T_lock |
| `decide(proposal, votes)` | own proposal, tally | DECIDE or abort | Pre: NC-1 holds and the deadline has not passed |

## 8. IAllocator (M22)

`set_tasks(list)`; `set_bids(bids)`; `on_cbba_message(msg)`; `current_award() → task`; `conflicts() → count`.

## 9. ISimulator (Phase 1)

`reset(seed, scenario) → full step result at k = 0 (time, step index, initial observations, empty deliveries, ground-truth tap)`; `step(commands, messages) → full step result (time, step index, observations, deliveries, ground-truth tap for M25 only)`; `inject(fault)`. The ground-truth tap is accessible only to M25 (metric isolation). Both `reset` and `step` return the same step-result type (`StepResult` in `code/src/swarmsim/simulator.py`).

**ISimulator 1.1 [PROPOSED, CL-16, DECISION_LOG 72].** An additive change (§10): `Observation` gains two fields that carry the measurement generator of the C-SLAM emulator (COLLABORATIVE_SLAM §9). Robot i receives only its own measurements. The ground-truth tap is unchanged and stays M25-only.

| Field | Content | Units (F-20 tags) | Noise and stream | Generated when |
|---|---|---|---|---|
| `odometry` | `RelativePose` (Δx, Δy, Δθ, cov_xy, cov_θ, cov_xyθ): the increment from step k − 1 to k in the robot frame at k − 1, equal to the true increment plus drift noise. All zero at k = 0 | Δx, Δy `METRES`; Δθ `DIMENSIONLESS` (radians); cov_xy `METRES`² (2×2 block); cov_θ `DIMENSIONLESS` | N(0, σ²) per component, σ_xy = `odom_drift_xy` · distance travelled, σ_θ = `odom_drift_theta` · \|Δθ_true\|. Stream `odometry_drift` (index 12, per robot), three draws per robot per step | every step, for every robot |
| `loop_closures` | tuple of `LoopClosure` (peer j, k_own, k_peer, `RelativePose` of j in i's frame), ordered by peer id | as `odometry` | One measurement per unordered pair {i, j}: N(0, σ²) with σ_xy = `lc_sigma_xy`, σ_θ = `lc_sigma_theta`, three draws from the stream `loop_closure` (index 13) of min(i, j). min(i, j) receives it; max(i, j) receives the inverse, with Σ' = J Σ Jᵀ (first order, `simulator.invert`) | only at keyframe steps, k a multiple of s_kf (`scenario.slam.s_kf`), and only if the link i–j is up in E_t, both robots are alive with a working range sensor, and the true distance is ≤ r_max^rng (`scenario.range_sensor.r_max`) (§1.1, closure rules 1 to 3) |

- The four σ parameters are `scenario.slam.*` configuration entries, engineering values (source class P, `ENG-0`) until set by the calibration method of §1.4 and the D-8 change note §4. They are not physical values.
- `RelativePose` carries its covariance in the three blocks of §1.1: cov_xy (2×2, `METRES`²), cov_θ and cov_xyθ (2×1, `METRES`). A drawn measurement has a diagonal covariance and a zero cross block. The inverse delivered to max(i, j) has the full propagated covariance, cross block included.
- s_kf is a `scenario.slam` entry (integer ≥ 1, in steps), an engineering value (source class P, `ENG-0`) until calibrated by §1.4.
- In 1.1, k_own = k_peer = k: closures are generated between current poses only. Overlap of a robot's current pose with a peer's past trajectory is not generated [OPEN, for the M02 brief].
- The loop-closure outlier rate and the map-channel cost of closures are not modelled in 1.1 (Q-SL1, Q-SL2) [OPEN].
- **B1 compatibility.** B1 ignores both fields. The B1 seed-1 log content, with the provenance fields `run_id` and `config_hash` removed, is identical to that of ISimulator 1.0 (test `code/tests/unit/test_isimulator_1_1.py`). The full log digest changes, because the run header carries the configuration hash and the source hash, and every record carries `run_id` and `config_hash`.

## 10. Versioning of Interfaces

Each interface carries a semantic version. Breaking changes require a decision-log entry and agreement by both sub-teams.

| Interface | Version | Where it is stated | Code constant | Recorded |
|---|---|---|---|---|
| IMapProvider | 1.0 | §1 and the [D-8 change note](../docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) | `IMAPPROVIDER_VERSION = "1.0"`, which the M02 implementation exposes | Recorded in DECISION_LOG 71, reopened in DECISION_LOG 73 after the ROLE5 FAIL. Draft 1.0, revised for R5-16 to R5-30. It counts as frozen again only after ROLE5 gives PASS on the revision and the orchestrator records it |
| ISimulator | 1.1 | §9 | `ISIMULATOR_VERSION = "1.1"` in `code/src/swarmsim/simulator.py` | 1.0 in code since P1, recorded in DECISION_LOG 71. 1.1 (additive, CL-16, DECISION_LOG 72) is in code from P3 row 1a. The orchestrator records 1.1 in DECISION_LOG once it accepts the row 1a hand-back |

**Rule for a change [PROPOSED].** A version is MAJOR.MINOR.

- **Breaking change (new MAJOR):** removing or renaming an operation; changing the type, frame or unit tag of an input or output; strengthening a pre-condition; or weakening a post-condition. It needs a DECISION_LOG entry, the agreement of the owning role and of every consuming role (the "both sub-teams" above), and a change note that lists each difference with its reason.
- **Additive change (new MINOR):** a new operation, a new output field, or a new input with a default that keeps the previous behaviour. It needs a DECISION_LOG entry and a change note.
- **Not a version change:** a parameter value set by its stated calibration method (§1.4). It goes in the experiment or calibration record.
- **Code constant:** each implementation exposes its version as a code constant, and a test checks that the constant equals the version in this table.
