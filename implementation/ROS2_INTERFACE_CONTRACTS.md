# ROS 2 Interface Contracts (Phase 11)

> **Specification, not code.** This file defines the topic, service and action contracts that the Phase 11 ROS 2 packages must implement. The tables and IDL-like blocks below are interface specifications. They are not `.msg`, `.srv` or `.action` files. Those files are written only in Phase 11, after the supervisor approves the mathematical model (CLAUDE.md rule 3). All content in this file is **[PROPOSED]** unless tagged otherwise.

**Linked decisions:** D1, D15, D17, D21, D24–D26, CL-1, CL-5. **Companion files:** [ROS2_GAZEBO_MIGRATION](ROS2_GAZEBO_MIGRATION.md) (workspace, simulation, integration plan), [SOFTWARE_INTERFACES](SOFTWARE_INTERFACES.md) (language-neutral contracts), [COMMUNICATION_ARCHITECTURE](../architecture/COMMUNICATION_ARCHITECTURE.md) (message schema and channels).

## 1. Design Principles

1. **One radio, one envelope.** Every inter-robot message on the knowledge and control channels travels as one `RadioFrame` (§3). The payload is the D17 message, serialised with the same encoder as in the Python simulator (msgpack, the single serialisation format of the project environment; [TECHNOLOGY_STACK](TECHNOLOGY_STACK.md)). Justification: M-COMM counts serialised bytes, M17 produces variable-length symbolic payloads, and the channel emulator (§6) must apply one channel model to all traffic. Per-type ROS message definitions would give byte counts that differ from the Python simulator and would make the emulator type-aware. [PROPOSED]
2. **Reliability lives in the application, loss lives in the emulator.** ACK and retransmission are M19's job (CR-1). The emulated radio is the only place where frames are lost, delayed or partitioned. ROS 2 QoS on the hops to and from the emulator is therefore *reliable* and lossless inside one host (§5). Justification: if DDS retransmitted over the emulated radio, it would hide the loss that q̂_{ij} (CR-1) must observe and would add bytes that M-COMM does not count. [PROPOSED]
3. **No middleware side channel.** Each robot runs in its own ROS 2 domain (§6.1). A robot cannot discover a peer's nodes, topics or liveliness through the ROS graph. All knowledge about peers arrives through radio frames. Justification: shared-domain discovery would leak liveness to M24 outside the channel model and would let a robot detect a peer that the channel model says is out of range. [PROPOSED]
4. **No master.** No process in a robot's domain receives data from another robot except through the radio. Every process outside the robot domains is simulation-only and is never read by a decision module (§6.4). [APPROVED] principle (no master robot, CLAUDE.md rule 2). [PROPOSED] realisation.

## 2. Naming

| Item | Convention | Example |
|---|---|---|
| Robot namespace | `/r<i>`, i ∈ {1, 2, 3} | `/r2/radio/tx` |
| ROS domain of robot i | `ROS_DOMAIN_ID = D_base + i`, with D_base chosen so that all IDs lie in the safe range 0–101 stated by the ROS 2 documentation [C3] | D_base = 10 gives domains 11, 12, 13 |
| Simulation-only domain | `ROS_DOMAIN_ID = D_base` | domain 10 |
| Frames (tf) | `r<i>/odom`, `r<i>/base_link`, `r<i>/map` (F_i), `world` (F_W, simulation ground truth only) | `r1/base_link` |

The namespace is kept even though domains already separate robots, so that rosbag files from all domains merge without name collisions in M25 analysis.

## 3. RadioFrame Envelope (knowledge and control channels)

Specification (IDL-like, not a message file):

```text
RadioFrame                       -- one D17 message on the emulated radio
  channel        : enum {KNOWLEDGE, CONTROL}
  type           : enum D17 core vocabulary (Table 4)
  sender         : uint8          -- robot id i
  frame_seq      : uint64         -- per-sender hop counter, strictly increasing per transmission
  msg_seq        : uint64         -- per-sender message counter
  msg_id         : (sender, msg_seq)  -- the D17 msg_id, fixed across CR-1 retransmissions
  dest           : uint8 | BROADCAST
  vc             : uint64[N]      -- KNOWLEDGE only, contiguous vector clock vc_i
  v_core         : uint32         -- core vocabulary version
  v_lex          : uint32         -- sender's lexicon version v_i
  confidence     : float32 in [0,1]
  provenance     : list of (origin uint8, seq uint64)   -- evidence ids
  requires_ack   : bool
  stamp          : time           -- sender's clock (sim time, optional offset, §6.3)
  payload        : bytes          -- encoded D17 payload (Table 4), M17-compressed when allowed
```

| Field rule | Contract |
|---|---|
| `frame_seq` | Incremented for every transmission, including each CR-1 retransmission. Used by the emulator logs and by tests to detect middleware loss on the intra-host hops (§5). |
| `msg_id` | (sender, msg_seq) stays fixed across retransmissions. Receivers deduplicate and match ACKs on msg_id. Both counters are distinct from the CRDT record seq inside knowledge records. |
| Record header | Every replicated record and every TRANSFER item carries its id (origin, seq), `t_obs` (newest supporting observation) and `n_obs`. |
| No re-sending | A robot never re-sends another robot's frames. Relay information about a peer travels only inside the reporting robot's own HEARTBEAT (`heard`). This keeps the per-link emulator model valid: every frame crosses exactly one emulated link. |
| `vc` | vc_i[j] is the highest *contiguous* seq from origin j integrated by i ([PRIVATE_SHARED_KNOWLEDGE](../mathematical_model/PRIVATE_SHARED_KNOWLEDGE.md) §3). Updates above vc_i[j] + 1 sit in the gap buffer and are reported separately in anti-entropy summaries (Table 4, INFORM/AE_SUMMARY). |
| Safety types | EMERGENCY and FAILURE (𝒱^core_safe, CL-1) are never compressed, always have `requires_ack = true`, and bypass M19's budget. The emulator treats them like any other frame, because the physical channel does not know message types. |
| Wire size | The byte count used by M-COMM is the serialised size of the whole frame. It is computed identically in the Python simulator and in ROS 2 (same encoder), not taken from the DDS sample size. |

The **map channel** is not wrapped in `RadioFrame`. It uses the C-SLAM framework's own inter-robot topics, which the emulator forwards type-agnostically under the same channel model (§6.2) and with its own budget ([COMMUNICATION_ARCHITECTURE](../architecture/COMMUNICATION_ARCHITECTURE.md) §7).

## 4. Payload Contracts per Message Type

Field names follow [NOTATION](../mathematical_model/NOTATION.md). "ACK" gives the value of `requires_ack`. "Prio" is the anti-entropy and outbox priority class from [PRIVATE_SHARED_KNOWLEDGE](../mathematical_model/PRIVATE_SHARED_KNOWLEDGE.md) §5 (status → decisions → evidence → annotations → lexicon → experiences).

| Type | Channel | ACK | Payload fields | Producer → consumer | Source of contract |
|---|---|---|---|---|---|
| HEARTBEAT | CONTROL | no | pose (x, y, heading) in F_i with 3×3 covariance; battery; health flags; motion state; `current_goal`; `heard` = list of (peer id, last heartbeat seq heard, local receive time); diversity profile p_{i,k}^d; own latest seq vc_i[i]; per-type fractions of the recent outbox (FR-4); MOAC profile h; team protocol version; optional lexicon digest (sent w.p. p^sync); optional AE_SUMMARY (vc plus buffered gap seqs) | M19 (with M04, M07, M18) → M24, M07, M16, M18 | COMMUNICATION_ARCHITECTURE §2, FR-1 … FR-4 |
| EVIDENCE | KNOWLEDGE | per M10 | evidence record: id (origin, seq); target hypothesis key; stage scores; LLR_e (MAV-2a/b); anchor (robot id, pose-node id, relative observation, covariance) for CS-3; `t_obs` (t^obs, newest supporting observation); `n_obs`; viewpoint bin. Header confidence is logged only: the receiver uses conf ≡ 1 and c^int ≡ 1 for this class in TR-5. The receiver stamps t^rec locally and never sends Q^ev or ω | M21/M10 → M16, M21 | MULTI_AGENT_VERIFICATION, CS-3 |
| INFORM | KNOWLEDGE | per M10; AE_BATCH yes | `kind` ∈ {RECORD, AE_SUMMARY, AE_REQUEST, AE_BATCH}. RECORD: one or more CRDT records. AE_SUMMARY: vc (contiguous), per-origin gap set (buffered seqs above vc as ranges), lexicon version vector, map-store version. AE_REQUEST: per origin j, the seqs in the interval (vc_i[j], max(vc_j^last[j], max buffered seq)] minus the seqs already buffered, where vc_j^last[j] is j's own latest seq from its last heartbeat. AE_BATCH: records in priority order, chunk index, chunk count, with total size bounded by the fraction of B reserved for streaming | M16 ↔ M16 | PRIVATE_SHARED_KNOWLEDGE §3, §5 |
| QUERY | KNOWLEDGE | no | topic key; requester uncertainty U_i^unc(q) | M10 → M10 | ADAPTIVE_KNOWLEDGE_SHARING |
| PROPOSE | CONTROL | yes | π; key(π); ballot b_π = (n_π, id_proposer); **last-decided ballot** for key(π) as seen by the proposer (compare-and-set value, or "none"); Û_i(π); evidence ids E_π; deadline | M12 → M12, M13 | NC-1, NC-2, NEGOTIATION_AND_CONSENSUS §4.1 |
| ACCEPT | CONTROL | yes | key(π); b_π; Û_j(π) | M12 → M12 | NEGOTIATION_AND_CONSENSUS §4.1 step 3 |
| COUNTER | CONTROL | yes | b_π being countered, plus the PROPOSE fields for the alternative π′_j: key, its own ballot, last-decided ballot for the key, Û_j(π′_j), evidence ids E_{π′}, deadline | M12 → M12 | same |
| OBJECT | CONTROL | yes | key(π); b_π; reason code; `safety` flag (veto when true); evidence ids E_obj | M12 → M12 | same, step 4 |
| VOTE | CONTROL | yes | key(π*); b_{π*}; vote ∈ {YES, NO} | M13 → M13 | NC-1, NC-2 |
| DECIDE | CONTROL | yes | key; b_{π*}; decision π*; full vote list (voter, vote). The current value of a key is the DECIDE with the highest ballot | M13 → M16 (G-Set), M22 | NC-1, §4.2 |
| CBBA | CONTROL | no (periodic, superseded by the next round) | winning bids y_i; winner list; per-agent timestamps; bundle | M22 → M22 | [Choi2009], RL-4 |
| TRANSFER | KNOWLEDGE | yes | granularity (g1–g4); payload; signature (content hash and origin). Strategy transfers carry `ctx_mean` (mean context of the transferred component). Experience records carry ψ_ε and the sender's G_ε^MC (RL-5). Knowledge items carry only the sender's own-origin counts (r^own, s^own), never pooled counts | M20 → M20 | KNOWLEDGE_TRANSFER |
| LEX_INTRO | KNOWLEDGE | yes | word w; verbose meaning z; version | M17 → M17 | EC-1 … EC-3 |
| ECHO | KNOWLEDGE | no | msg_id being verified; hash(ẑ, version) | M19 → M19 | CR-3 |
| MEETING_REQUEST | CONTROL | yes | trigger id (fixed ℱ^safe trigger or learned); trigger features; proposed agenda (dispute keys, CBBA restart flag) | M14 → M14 | MP-1 … MP-3 |
| RETRACT | KNOWLEDGE | yes | evidence ids (all owned by the sender); reason ∈ {provenance, fault} (value-based retraction is not a valid reason) | M16 → M16, M21 | IKnowledgeStore `retract` |
| EMERGENCY ★ | CONTROL | yes | code; pose | M04/M19 → all | CL-1 |
| FAILURE ★ | CONTROL | yes | robot id; failure posterior; last known pose | M24 → M24, M22 | FR-1 … FR-3 |
| ACK | same as acked frame | no | `phase` ∈ {DELIVERY, USEFULNESS}. DELIVERY: acked msg_id. USEFULNESS: acked msg_id; used ∈ {0,1}; decision-changed ∈ {0,1}; ΔR_j^obs (present only when decision-changed = 1); window-truncated flag (episode ended before W_KS) | M19 → M19, M10 | CR-1, KS-6 |

**ACK in two phases.** [PROPOSED, aligned with COMMUNICATION_ARCHITECTURE §2 and SOFTWARE_INTERFACES §5] CR-1 needs the delivery ACK within T_ack, while ΔR_j^obs (KS-6) is only known W_KS steps after the receiver used the item. The DELIVERY ACK is sent immediately and is the only phase that enters CR-1. The USEFULNESS ACK is sent W_KS steps after use, through `report_usefulness`. A lost USEFULNESS ACK only removes one regression sample from KS-6 and is not retransmitted.

## 5. QoS Profiles

ROS 2 QoS policy meanings follow the official documentation [C2]: *reliable* retries delivery, *best effort* may drop samples, *transient local* keeps samples for late-joining subscribers, *keep last N* stores at most N samples.

| Profile | Reliability | Durability | History | Used by | Justification against the lossy-channel model |
|---|---|---|---|---|---|
| Q-RADIO-HOP | reliable | volatile | keep last, depth D_q | `/r<i>/radio/tx`, `/r<i>/radio/rx`, forwarded map-channel topics | The hops robot ⇄ emulator are inside one host. They must be lossless so that every loss is drawn from the configured channel model. D_q is set so that the queue never overflows at the peak frame rate (meeting bursts, anti-entropy streaming). Calibration: run the meeting-storm and post-partition scenarios, record the maximum queued frames, set D_q to at least twice that value. Acceptance test: zero `frame_seq` gaps on both hops over all P11.3 runs. Durability is volatile because a restarted robot must not receive stale frames (radio has no memory). |
| Q-RADIO-REAL | best effort | volatile | keep last, small depth | Reserved for a physical-robot deployment (not planned) | Over a real radio, M19's ACK/retransmission (CR-1) is the reliability mechanism. Middleware retransmission would duplicate it. |
| Q-SENSOR | best effort | volatile | keep last, small depth | camera, lidar, IMU, odometry from Gazebo | Standard sensor-data practice [C2]: fresh readings matter more than complete delivery. |
| Q-STATE | reliable | volatile | keep last 1 | `/r<i>/map/pose`, `/r<i>/state/status` | Only the latest value matters. Reliable avoids a stale value surviving a single dropped sample. |
| Q-LATCHED | reliable | transient local | keep last 1 | `/r<i>/map/fused`, `/r<i>/map/transforms`, `/r<i>/map/frontiers` | Snapshot topics with a version number. A late-joining or restarted intelligence node gets the latest snapshot immediately ("latching" [C2]). |
| Q-EVENT | reliable | volatile | keep last, depth D_e | `/r<i>/perception/observations`, `/r<i>/map/graph_updates` | Every observation is evidence. A lost one would bias λ. D_e is calibrated like D_q. Graph updates also carry a version, so a gap is detected and triggers a full re-derivation under CS-3. |
| Services, actions | ROS 2 defaults (reliable, volatile) | — | — | §7 | Services are reliable and should be volatile so that a restarted server does not receive outdated requests [C2]. |

Middleware liveliness and deadline QoS are **not** used for peer failure detection. M24 detects failures only from radio heartbeats (FR-1), because middleware liveliness would bypass the channel model.

## 6. Channel Emulation without a Master

### 6.1 Domain layout

```mermaid
flowchart LR
  subgraph SIM["Simulation-only domain (never read by decision modules)"]
    GZ["Gazebo server: world physics, sensors, ground-truth poses"]
    GT["M25 ground-truth recorder"]
    FI["Partition scheduler"]
  end
  subgraph D1["Domain of robot 1"]
    R1["r1 nodes: perception, SLAM, map adapter, intelligence, Nav2"]
  end
  subgraph D2["Domain of robot 2"]
    R2["r2 nodes"]
  end
  subgraph D3["Domain of robot 3"]
    R3["r3 nodes"]
  end
  E1["Radio emulator of r1 (receiver side)"]
  E2["Radio emulator of r2"]
  E3["Radio emulator of r3"]
  GZ -- "sensors, clock via ros_gz bridge" --> R1
  GZ -- "sensors, clock" --> R2
  GZ -- "sensors, clock" --> R3
  R2 -- "radio/tx" --> E1
  R3 -- "radio/tx" --> E1
  E1 -- "radio/rx" --> R1
  R1 -- "radio/tx" --> E2
  R3 -- "radio/tx" --> E2
  E2 -- "radio/rx" --> R2
  R1 -- "radio/tx" --> E3
  R2 -- "radio/tx" --> E3
  E3 -- "radio/rx" --> R3
  GZ -- "ground-truth poses" --> E1
  GZ -- "ground-truth poses" --> E2
  GZ -- "ground-truth poses" --> E3
  FI -- "partition schedule" --> E1
  FI -- "partition schedule" --> E2
  FI -- "partition schedule" --> E3
```

A process can hold ROS 2 contexts in several domains. The existing `domain_bridge` package uses this technique to bridge topics between domain IDs [C5]. `domain_bridge` itself is not used, because it forwards without range, loss, delay or partition shaping.

### 6.2 Radio emulator contract (simulation-only)

There is **one emulator instance per receiving robot j** (three processes), not one central relay. Instance j subscribes to `radio/tx` of every i ≠ j and to the forwarded map-channel topics of every i ≠ j, and publishes to robot j's `radio/rx` and map-channel inputs.

| Step | Contract |
|---|---|
| Input | A frame from i whose `dest` is j or BROADCAST. Frames for other destinations are ignored. A BROADCAST frame is evaluated independently by each receiver's emulator, which gives the independent per-receiver Bernoulli delivery of [SYSTEM_FORMALIZATION](../mathematical_model/SYSTEM_FORMALIZATION.md) §3. |
| Link state | ℓ_{ij}(t) = 0 if a scheduled partition separates i and j at sim time t, else 1. |
| Delivery probability | The Phase 1 channel model, with the same functional form and parameters: distance-dependent delivery probability with occlusion attenuation ([EXPERIMENTAL_DESIGN](../experiments/EXPERIMENTAL_DESIGN.md) §3), evaluated on ground-truth positions and on line of sight against the static building geometry exported by the world generator. In the condition "range + loss", the additional loss p_loss applies. |
| Delay | Drawn from the Phase 1 delay distribution. The frame is held in a queue keyed by sim-time delivery instant and published when /clock reaches that instant. |
| Randomness | One RNG stream per directed link (i, j), seeded from (run seed, i, j). The same run seed gives the same delivery decisions for the same frame sequence. |
| Content blindness | The emulator reads only `dest`, `sender`, `frame_seq`, `channel` and the serialised size. It never decodes the payload, never stores frames after delivery or drop, and never originates frames. It therefore cannot aggregate knowledge or coordinate robots. |
| Logging | Per frame: (sender, frame_seq, msg_id, receiver, size, delivered ∈ {0,1}, delay). Written to M25 logs only. Decision modules never read them. |
| Failure | If instance j crashes, only robot j's reception stops, which the robots observe as a link loss. No other robot is affected. |

### 6.3 Clock

Gazebo publishes sim time. One clock bridge per domain gives every robot the same sim time (`use_sim_time`). Real robots have offset clocks bounded by δ_clk (NC-2 lock rule). **Extended variant:** each robot's M19 adds a fixed per-robot offset, drawn within ±δ_clk, to `stamp` and to its own protocol timers. This lets the T_lock ≥ deadline + δ_clk condition be tested in Gazebo. The minimal variant uses no offset, as the Python simulator does.

### 6.4 Non-master audit

| Process outside robot domains | Role | Why it is not a master |
|---|---|---|
| Gazebo server | Environment physics and sensors | Represents the world, not a robot. Holds no team knowledge. |
| Radio emulators (3) | Physical radio medium | Content-blind, stateless after delivery, one per receiver (§6.2). |
| Partition scheduler | Scenario script for L_drop dropouts and partitions, applied only inside the emulators | Executes the pre-registered schedule. Reads no robot state and never calls into robot nodes. Permanent failure and faulty-peer faults are not injected from here: they are launch-time schedules inside the affected robot's own lifecycle manager and M01 configuration ([ROS2_GAZEBO_MIGRATION](ROS2_GAZEBO_MIGRATION.md) §3.4). |
| M25 ground-truth recorder, rosbag recorders | Measurement | Read-only taps. M25 output is never read by decision modules ([MODULE_SPECIFICATIONS](../architecture/MODULE_SPECIFICATIONS.md) M25). |

**Graph audit (acceptance test in P11.3).** For each robot domain, the node list contains only that robot's nodes, the emulator endpoints, the robot's ros_gz bridge (sensor and actuation topics of that robot only) and its clock bridge (`/clock` only), and no robot node subscribes to any simulation-domain topic. Swarm-SLAM's optional visualisation tool, which its README describes as running on a base station [C4], is either not launched or runs only in the simulation domain as a viewer.

## 7. Intra-Robot Interfaces

### 7.1 IMapProvider on ROS 2 (map adapter node ⇄ intelligence node)

Realises [SOFTWARE_INTERFACES](SOFTWARE_INTERFACES.md) §1, IMapProvider 1.0 (frozen, DECISION_LOG 83). The map adapter node wraps the C-SLAM framework (M02) and runs M03. Every field carries the unit tag of SOFTWARE_INTERFACES §1.1: positions and lengths in metres, headings in radians (dimensionless), log-odds in nats, versions and counts as counts, step indices as steps. Every covariance over (x, y, θ) travels as the three blocks Σ_pp (2×2, m²), Σ_pθ (2×1, m) and Σ_θθ (rad²), not as one 3×3 matrix. Every map-dependent message carries the map version v (E66 (a)).

| IMapProvider operation | ROS 2 realisation | QoS | Contract |
|---|---|---|---|
| `get_pose(frame)` | topic `/r<i>/map/pose`: current pose at step k in F_i and in F_W, each with its covariance blocks; newest keyframe node id n; offset δ_k from node n with its covariance blocks; v; k | Q-STATE | The pose is the newest keyframe node composed with δ_k (SOFTWARE_INTERFACES §1.1). Node ids are step indices and stay valid for the whole episode, because 1.0 never compacts the graph. Serves the own robot only. Peer poses come from heartbeats. |
| `get_transform(i, j)` | topic `/r<i>/map/transforms`: list of (j, T^{ij} ∈ SE(2), covariance blocks over (t_x, t_y, φ), status ∈ {prior-only, refined}, v) | Q-LATCHED | i is the publishing robot. Covariance feeds TR-4 and the KR spatial test. |
| `get_fused_map()` | topic `/r<i>/map/fused`: log-odds grid in F_W (nats), per-cell observation count, v | Q-LATCHED | v strictly increasing. Fused by CS-2 from replicated submaps, never from peers' fused views, with ω^{map} ≡ 1 until P5 (§1.2). Nav2 receives a separate occupancy-probability grid derived from it, because the standard occupancy-grid message stores probabilities, not log-odds. |
| `get_submaps()` | topic `/r<i>/map/submaps`: per robot j known to i, L_j^sub in F_j (nats) with cell size and origin (m), submap version | Q-LATCHED | The inputs of CS-2; a peer's submap is the latest delivered copy, never modified by i. |
| `get_frontiers()` | topic `/r<i>/map/frontiers`: (cluster id, centroid in F_W, size in cells, v) | Q-LATCHED | The id is the SHA-256 of the cluster's sorted cell indices (§1.3), so equal cell sets give equal ids. Ids are not shared across robots; M22 relates frontier tasks across robots by centroid (CL-17). |
| `derive_position(anchors)` | service `/r<i>/map/derive_position`: batch of anchors (robot j, node id, o_rel in m, Σ_rel in m²) → batch of (p_W, Σ_pp, status ∈ {ok, node-unknown}) and v | service default | CS-3 on the current graph at v. Batched to keep the call count O(updated nodes) per update. |
| `accessibility(a, b, λ_path)` | service `/r<i>/map/accessibility` → (reachable, path length d(P) in m, path risk risk(P) in m with its three components, v) | service default | λ_path is required (§1.4). The path is the canonical path of SOFTWARE_INTERFACES §1.1, the one M23 executes; path risk is the sum Σ_m ℓ_m ρ(c_m) of the risk layer along it. Whether a Nav2 planner (`ComputePathToPose`, §7.2) can return exactly that path, or the adapter plans it and passes it to Nav2, is [OPEN] for P11. |
| `graph_updates(since)` | topic `/r<i>/map/graph_updates`: (v, moved nodes as sorted (robot j, node id) pairs, moved transforms as robots j, complete) | Q-EVENT | Replaces the callback form `on_graph_update`. complete = false, or a version gap between received messages, means missed updates: the intelligence node re-derives all anchors. |
| `is_healthy(k)` | standard diagnostics topic of the adapter: healthy, step of the last update, range sensor usable, covariance check, steps since the last closure per peer, v | Q-STATE | Unhealthy ⇒ health flag to M24. |

### 7.2 Nav2 action use (M23)

The action names below exist in the `nav2_msgs` package on the Nav2 `lyrical` branch [C1].

| Use | Interface | Contract |
|---|---|---|
| Execute the awarded goal (M22 → M23) | action `NavigateToPose` in `/r<i>` | One active goal. A new award or a macro-step interrupt cancels the active goal first. Result success ⇒ goal-reached event. Abort or cancel ⇒ goal-aborted event ⇒ macro-step interrupt ([MODULE_SPECIFICATIONS](../architecture/MODULE_SPECIFICATIONS.md) M23). Feedback (distance remaining) is logged for M25. |
| Path length and risk for M09 features and `accessibility` | action `ComputePathToPose` | Planning only, no motion. Path risk = Σ_m ℓ_m ρ(c_m), the sum of the risk-layer cost along the path in metres, returned with its three components (SOFTWARE_INTERFACES §1.1, R5-35). |
| Risk-aware cost | Nav2 costmap layer fed by the M03 risk layer, with the single weight λ_path = λ_r/λ_d (SOFTWARE_INTERFACES §1.4) at every z^risk level | The weight does not change when M08 selects a new z^risk: z^risk acts through the path-risk feature, the battery reserve and the caller's accessibility threshold, not through the path (R5-47 (b)). λ_path changes only when λ_d or λ_r are recalibrated. |
| Safe stop (M04 critical condition) | cancel the active goal, then zero velocity command | Precedes the EMERGENCY frame. |

### 7.3 Other intra-robot topics

| Topic | Producer → consumer | QoS | Content |
|---|---|---|---|
| `/r<i>/perception/observations` | M01 → intelligence (M21) | Q-EVENT | Observation records o_e (stage scores, LLR_e, relative position, covariance, timestamp, viewpoint bin) |
| `/r<i>/state/status` | M04 node → intelligence | Q-STATE | Pose (via M02), battery, health, motion state |
| `/r<i>/radio/tx`, `/r<i>/radio/rx` | intelligence (M19) ⇄ emulator | Q-RADIO-HOP | `RadioFrame` |
| Gazebo sensor topics (camera, lidar, IMU, odometry) | ros_gz bridge → M01, M02, M04 | Q-SENSOR | Standard sensor messages |

## 8. Versioning

Every contract in this file carries the semantic version of the corresponding [SOFTWARE_INTERFACES](SOFTWARE_INTERFACES.md) interface. The `RadioFrame` envelope version is part of the team protocol version that heartbeats carry ([COMMUNICATION_ARCHITECTURE](../architecture/COMMUNICATION_ARCHITECTURE.md) §5). A breaking change requires a DECISION_LOG entry and agreement of both sub-teams (SOFTWARE_INTERFACES §10).

## 9. Validation of the Contracts

| Test | Pass condition |
|---|---|
| Byte parity | For a recorded set of D17 messages, the serialised `RadioFrame` bytes are identical in the Python simulator and in the ROS 2 adapter. |
| Hop losslessness | Zero `frame_seq` gaps on Q-RADIO-HOP topics over all P11.3 runs. |
| Channel statistics | Delivery ratio and delay per distance bin match the configured channel model within sampling error (the Phase 1 acceptance test, repeated on the emulator). |
| Graph isolation | §6.4 audit passes in every run configuration. |
| Protocol properties | The Phase 7 property tests (CRDT convergence after random partitions, NC-2 lock behaviour) pass when replayed through the ROS 2 adapters. |

## 10. Limitations and Open Issues

- The emulator applies the Phase 1 statistical channel model. It does not model radio propagation physics (multipath, interference between concurrent senders). This matches the Python simulator by design, so the sim-to-sim comparison isolates the effect of the robotics stack, not of the channel. [PROPOSED]
- The map channel's topics, message types and rates are defined by the selected C-SLAM framework and are identified by graph introspection in P11.4. Their byte budget is framework-defined ([COMMUNICATION_ARCHITECTURE](../architecture/COMMUNICATION_ARCHITECTURE.md) §7). [OPEN]

## Sources (accessed 2026-11-22)

| Id | Source | What it supports |
|---|---|---|
| C1 | Nav2 repository, `nav2_msgs/action` on branch `lyrical`: https://github.com/ros-navigation/navigation2/tree/lyrical/nav2_msgs/action | `NavigateToPose`, `ComputePathToPose` exist for Lyrical |
| C2 | ROS 2 documentation, "About Quality of Service settings" (source: https://github.com/ros2/ros2_documentation/blob/rolling/source/ROS-Framework/interfaces/topics/About-Quality-of-Service-Settings.rst) | QoS policy meanings, defaults, sensor-data and service guidance |
| C3 | ROS 2 documentation, "The ROS_DOMAIN_ID" (source: https://github.com/ros2/ros2_documentation/blob/rolling/source/ROS-Framework/nodes/About-Domain-ID.rst) | Safe domain IDs 0–101 |
| C4 | Swarm-SLAM README: https://github.com/MISTLab/Swarm-SLAM | Package structure, optional base-station visualisation |
| C5 | `domain_bridge` README: https://github.com/ros2/domain_bridge | Bridging between ROS domain IDs |

Version and release sources (S1–S10) are listed in [ROS2_GAZEBO_MIGRATION](ROS2_GAZEBO_MIGRATION.md).
