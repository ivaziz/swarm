# Software Interface Specifications

> Language-neutral interface contracts (operations, inputs, outputs, pre/post-conditions). **Not code.** They define what each module promises, so that sub-teams can work in parallel.

## 1. IMapProvider 1.0 (SLAM sub-team ⇄ intelligence)

**Version 1.0, frozen 2026-12-10 by ROLE3 under DECISION_LOG 69 (D-8).** The [D-8 change note](../docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) lists, each with its reason, every difference from the earlier unversioned table, from the M05 `StubMap` and from ISimulator 1.0. The concept comes from the predecessor's `ISLAMProvider` ([PREDECESSOR_ACO_ASSESSMENT](../research/PREDECESSOR_ACO_ASSESSMENT.md)), extended for C-SLAM uncertainty and anchoring ([COLLABORATIVE_SLAM](../mathematical_model/COLLABORATIVE_SLAM.md), D15) [APPROVED].

### 1.1 Scope and common rules [PROPOSED]

- **One provider per robot, no shared instance.** Robot i's provider is a read-only view of its own map state m_{i,t} ∈ ξ_i (SF-1). Only the operator 𝕌^map writes m_{i,t} and x_{i,t}, and it runs first in SF-3 (field ownership `OWNER` and order `SF3_ORDER` in the M05 core). No master and no server holds the map (hard rule 2).
- **Read path.** The nine operations of §1.3 are pure functions of m_{i,t}. A caller evaluates them on its ξ_i snapshot, or on the map operator's output inside the same SF-3 pass. The same m_{i,t} and the same inputs give the same outputs. No operation makes a random draw.
- **Write path.** The write path is not part of the read interface. 1.0 still fixes it, so that implementations stay interchangeable. It uses the M05 operator form: `init() → {m, x}` and `update(ξ_{i,t}, a_{i,t}, o_{i,t+1}, deliveries, earlier) → {m, x}`. Its inputs are the robot's own ISimulator `Observation`, the deliveries addressed to i on the map channel, and `MapGeometry` (shape, cell size). It never reads the ground-truth tap (metric isolation, E2).
- **Frames.** F_i is robot i's odometry frame. F_W is the world frame anchored by the known deployment area (COLLABORATIVE_SLAM §3). T^{ij} maps F_j to F_i ([NOTATION](../mathematical_model/NOTATION.md)).
- **Initialisation.** `init()` returns an empty map state with v = 0. It takes no arguments, so ξ_{i,0} cannot depend on the robot (II-1). The first `update` takes the prior mean of T^{Wi} from ξ_{i,0}'s x, the start-pose estimate of the ISimulator `reset` step result, with covariance Σ_{Wi}^0. From then on, 𝕌^map writes the `get_pose` result to x.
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
- **Pose nodes.** M02 creates pose-graph nodes under a keyframe rule. The keyframe spacing is an M02 parameter: calibrate it as the largest spacing that leaves M-MAPC unchanged on nominal pilot runs. The 1.0 emulator never compacts the graph, so a node id, once issued, stays valid for the whole episode. An implementation that compacts needs a new version under §10, and that version must state how anchors are re-anchored.

### 1.2 Fusion weights in 1.0 [PROPOSED]

CS-2 uses ω_{fi}^{map}(c), which M11 supplies through TR-5. M11 is built in P5. Until then, IMapProvider 1.0 fuses with ω_{fi}^{map} ≡ 1 for every robot and every cell ([P3_BRIEFS](P3_BRIEFS.md) row 3). In P5 the TR-5 weights arrive as a defaulted input of `get_fused_map`. The default keeps the 1.0 behaviour, so under §10 that change is minor (1.1).

### 1.3 Operations

| Operation | Inputs | Outputs (unit tags) | Pre-conditions | Post-conditions |
|---|---|---|---|---|
| `get_pose()` | none (own robot only) | own pose in F_i: x, y (`METRES`) and θ (`DIMENSIONLESS`, wrapped to (−π, π]); covariance blocks Σ_pp, Σ_pθ, Σ_θθ; pose-node id (label); v (`COUNT`); step index k (`STEP`) | P0 | The pose is the pose-graph (CS-1) estimate of the newest own node, not the raw M04 `Observation.estimate`. The node id stays valid for the whole episode (§1.1). Peers' poses come from HEARTBEAT and `get_transform`. The robot's own world position is `derive_position` on the returned node with o_rel = 0 |
| `get_transform(i, j)` | i = own robot id; j ∈ 𝒩 | T^{ij} ∈ SE(2): translation (`METRES`) and rotation (`DIMENSIONLESS`); covariance blocks over (t_x, t_y, φ); status ∈ {prior-only, refined}; v (`COUNT`) | P0; i is the calling robot; j ∈ 𝒩 | The status is refined if and only if at least one inter-robot loop closure links i's graph and j's graph, directly or through a third robot. Otherwise it is prior-only, and T^{ij} = T^{iW}·T^{Wj} from the Σ_{Wi}^0 priors. For j = i the result is the identity, with zero covariance and status refined. The covariance is the Σ_{T^{ij}} that TR-4 and the KR §3 spatial test consume |
| `get_fused_map()` | none | log-odds grid L_W in F_W (`NATS`; shape and cell size from `MapGeometry`); per-cell observation count (`COUNT`); v (`COUNT`) | P0 | L_W is CS-2 over the submaps of every robot known to i, with ω^{map} ≡ 1 (§1.2). It is computed from submaps only, never from a peer's fused view. Every cell lies in [L_min, L_max]. A cell that was never observed equals L_0 and has count 0. v never decreases between calls |
| `get_submaps()` | none | for each robot j known to i: L_j^sub as a grid in F_j (`NATS`, with its cell size and its origin in F_j in `METRES`); the submap version (`COUNT`); j (label) | P0 | Each L_j^sub is clamped to [L_min, L_max] in its own update (CS-2). A peer's submap is the latest copy delivered to i, and i never modifies it. These submaps are the inputs of CS-2 as M03 evaluates it |
| `get_frontiers()` | none | list of (frontier id (label), centroid in F_W (`METRES`), size (`COUNT`, cells), v (`COUNT`)) | P0 | A frontier cell is a free cell of L_W next to an unobserved cell. A cluster is an 8-connected component of frontier cells. The id is a hash of the cluster's sorted cell indices, so the same cluster gets the same id on every robot and in every run. Clusters below the M03 minimum size are dropped. Calibrate that size as the largest value that does not lower M-COV on nominal pilot runs. The list is sorted by id |
| `derive_position(anchors)` | a sequence of anchors, each (robot j (label), node id (label), o_rel = (dx, dy) in the node's frame (`METRES`), Σ_rel (2×2, `METRES**2`)) | one result per anchor, in input order: p_W (`METRES`), position covariance Σ_pp (`METRES**2`), status ∈ {ok, node-unknown}; v (`COUNT`) | P0; each node id was issued by robot j | Status ok: p_W = T^{Wj}(x_node) ⊕ o_rel, which is CS-3 evaluated on i's current graph at version v. The covariance is first-order propagation of the node, transform and o_rel covariances. Status node-unknown: i has not yet received j's node (for example during a disconnection), and no position is returned. After a loop closure, a call at the new v returns the moved position, with no reconciliation step |
| `accessibility(a, b)` | a, b: points in F_W (`METRES`) | reachable ∈ {0, 1}; path length (`METRES`); path risk (`DIMENSIONLESS`, ≥ 0) with its components; v (`COUNT`) | P0 | The M23 planner (grid A* with risk cost) computes the result on L_W at version v, and the path is the one that planner would execute. reachable = 0 if a or b lies outside the grid or in an occupied cell, or if no path exists; length and risk are then absent. Path risk is the RL §3 sum along the path of three fractions, each in [0, 1]: unknown space, narrow passages and low communication. M23 defines and calibrates them. The caller applies the z^risk accessibility threshold; this operation does not |
| `graph_updates(since)` | since: a map version (`COUNT`) | v (`COUNT`); the ids of nodes whose estimates changed in versions after `since` (labels); complete ∈ {true, false} | P0; since ≤ v | complete = true: the list covers every change after `since`, so re-deriving the anchors on those nodes is enough. complete = false: the change history after `since` is no longer kept, and the caller must re-derive every anchor. since = v gives an empty list with complete = true. This operation replaces the callback form `on_graph_update(callback)` (see the change note) |
| `is_healthy()` | none | healthy (bool); diagnostics: step index of the last update (`STEP`), range-sensor state, result of the covariance check, steps since the last inter-robot loop closure for each peer (`STEP`), v (`COUNT`) | none: valid before P0, and returns healthy = false there | healthy = true if and only if P0 holds, the last update ingested the current step, the range sensor is usable, and every exposed covariance is finite and positive semi-definite. healthy = false raises the M24 health flag |

### 1.4 Parameters behind the interface (no value fixed here)

| Parameter | Owner | Calibration or estimation method |
|---|---|---|
| L_min, L_max | M03 | COLLABORATIVE_SLAM §5: the tightest bounds that keep the occupancy error of static cells at the unclamped level, on simulated runs with moved obstacles |
| L_0 | M03 | The log-odds of the occupied-cell fraction of maps generated from training seeds of the scenario family. Never estimated from the evaluation map |
| Σ_{Wi}^0 | M02 | The spread of the initial M04 estimate: σ_xy^M04 and σ_θ^M04 of the scenario configuration |
| Odometry drift; loop-closure range and noise | M02, on the simulator side (proposed CL-16 in the change note) | Given in the change note |
| Keyframe spacing; minimum frontier size; risk-component thresholds | M02, M03, M23 | §1.1, §1.3 and the M23 brief |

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
| `odometry` | `RelativePose` (Δx, Δy, Δθ, cov_xy, cov_θ): the increment from step k − 1 to k in the robot frame at k − 1, equal to the true increment plus drift noise. All zero at k = 0 | Δx, Δy `METRES`; Δθ `DIMENSIONLESS` (radians); cov_xy `METRES`² (2×2 block); cov_θ `DIMENSIONLESS` | N(0, σ²) per component, σ_xy = `odom_drift_xy` · distance travelled, σ_θ = `odom_drift_theta` · \|Δθ_true\|. Stream `odometry_drift` (index 12, per robot), three draws per robot per step | every step, for every robot |
| `loop_closures` | tuple of `LoopClosure` (peer j, k_own, k_peer, `RelativePose` of j in i's frame) | as `odometry` | N(0, σ²) with σ_xy = `lc_sigma_xy`, σ_θ = `lc_sigma_theta`. Stream `loop_closure` (index 13, per robot), three draws per closure | link i–j up in E_t, both robots alive with a working range sensor, and true distance ≤ r_max^rng (`scenario.range_sensor.r_max`) |

- The four σ parameters are `scenario.slam.*` configuration entries, engineering values (source class P, `ENG-0`) until set by the calibration method of §1.4 and the D-8 change note §4. They are not physical values.
- In 1.1, k_own = k_peer = k: closures are generated between current poses only. Overlap of a robot's current pose with a peer's past trajectory is not generated [OPEN, for the M02 brief].
- The loop-closure outlier rate and the map-channel cost of closures are not modelled in 1.1 (Q-SL1, Q-SL2) [OPEN].
- **B1 compatibility.** B1 ignores both fields. The B1 seed-1 log content, with the provenance fields `run_id` and `config_hash` removed, is identical to that of ISimulator 1.0 (test `code/tests/unit/test_isimulator_1_1.py`). The full log digest changes, because the run header carries the configuration hash and the source hash, and every record carries `run_id` and `config_hash`.

## 10. Versioning of Interfaces

Each interface carries a semantic version. Breaking changes require a decision-log entry and agreement by both sub-teams.

| Interface | Version | Where it is stated | Code constant | Recorded |
|---|---|---|---|---|
| IMapProvider | 1.0 | §1 and the [D-8 change note](../docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) | `IMAPPROVIDER_VERSION = "1.0"`, which the M02 implementation exposes | The orchestrator records it in DECISION_LOG once it accepts the D-8 hand-back (DECISION_LOG 69) |
| ISimulator | 1.1 | §9 | `ISIMULATOR_VERSION = "1.1"` in `code/src/swarmsim/simulator.py` | 1.0 in code since P1, recorded in DECISION_LOG 71. 1.1 (additive, CL-16, DECISION_LOG 72) is in code from P3 row 1a. The orchestrator records 1.1 in DECISION_LOG once it accepts the row 1a hand-back |

**Rule for a change [PROPOSED].** A version is MAJOR.MINOR.

- **Breaking change (new MAJOR):** removing or renaming an operation; changing the type, frame or unit tag of an input or output; strengthening a pre-condition; or weakening a post-condition. It needs a DECISION_LOG entry, the agreement of the owning role and of every consuming role (the "both sub-teams" above), and a change note that lists each difference with its reason.
- **Additive change (new MINOR):** a new operation, a new output field, or a new input with a default that keeps the previous behaviour. It needs a DECISION_LOG entry and a change note.
- **Not a version change:** a parameter value set by its stated calibration method (§1.4). It goes in the experiment or calibration record.
- **Code constant:** each implementation exposes its version as a code constant, and a test checks that the constant equals the version in this table.
