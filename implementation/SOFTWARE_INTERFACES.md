# Software Interface Specifications

> Language-neutral interface contracts (operations, inputs, outputs, pre/post-conditions). **Not code.** They define what each module promises, so that sub-teams can work in parallel.

## 1. IMapProvider (SLAM sub-team ⇄ intelligence)

Concept inherited from the predecessor's `ISLAMProvider` ([PREDECESSOR_ACO_ASSESSMENT](../research/PREDECESSOR_ACO_ASSESSMENT.md)), extended for C-SLAM uncertainty and anchoring.

| Operation | Input | Output | Post-condition |
|---|---|---|---|
| `get_pose()` | — (own robot only) | own pose (x, y, heading) in F_i, covariance 3×3, pose-node id | node id valid until graph compaction. Peers' poses come from HEARTBEAT and `get_transform` |
| `get_transform(i, j)` | ids | T^{ij} ∈ SE(2), covariance, status ∈ {prior-only, refined} | — |
| `get_fused_map()` | — | occupancy log-odds grid in F_W, map version, per-cell observation count | version monotone |
| `get_submaps()` | — | per-robot log-odds submaps L_i^sub (each clamped to [L_min, L_max]) with versions | input to CS-2, which M03 evaluates with ω_{fi}^{map} from M11 [PROPOSED] |
| `get_frontiers()` | — | list of (cluster id, centroid, size, map version) | ids deterministic from content |
| `derive_position(anchor)` | (robot, node id, relative obs, cov) | p_W, covariance | consistent with the current graph (CS-3) |
| `accessibility(a, b)` | two points | reachable ∈ {0,1}, path length, path risk | — |
| `on_graph_update(callback)` | callback | — | called after loop closures with changed node ids |
| `is_healthy()` | — | bool + diagnostics | — |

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

`reset(seed, scenario) → full step result at k = 0 (time, step index, initial observations, empty deliveries, ground-truth tap)`; `step(commands, messages) → full step result (time, step index, observations, deliveries, ground-truth tap for M25 only)`; `inject(fault)`. The ground-truth tap is accessible only to M25 (metric isolation). Both `reset` and `step` return the same step-result type (`StepResult` in `code/src/swarmsim/simulator.py`, ISimulator 1.0).

## 10. Versioning of Interfaces

Each interface carries a semantic version. Breaking changes require a decision-log entry and agreement by both sub-teams.
