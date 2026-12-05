# Communication Architecture

**Status:** [PROPOSED]. **Decisions:** D17, D21, D24–D26, CL-1.

## 1. Channels

| Channel | Content | Reliability | Owner |
|---|---|---|---|
| Map channel | C-SLAM keyframes, descriptors, submap deltas | Framework-defined | M02 |
| Knowledge channel | Evidence, knowledge records, transfers, lexicon, digests | ACK for critical types; anti-entropy for the rest | M19/M16 |
| Control channel | Heartbeats, CBBA, protocol, meetings, EMERGENCY/FAILURE | ACK (except heartbeats) | M19 |

## 2. Message Schema (structured communication, D17)

**Header (always core language):** type · sender · msg_id = (sender, seq) · vc (vector clock, knowledge channel only) · v^core · v_i (sender's lexicon version) · confidence ∈ [0,1] · provenance (evidence ids) · requires_ack · timestamp.

**Header semantics [PROPOSED, aligned with the corrected model]:**
- **Record ids and vector clocks.** Every replicated record carries its id (origin, seq). vc[j] is the highest *contiguous* seq from j that the sender has integrated (PRIVATE_SHARED_KNOWLEDGE §3). The receiver decides novelty by id membership, never by comparing seq with vc. Records above vc[j] + 1 are integrated and their seqs held in the gap buffer. The summary in HEARTBEAT and in reconnection carries vc plus the buffered gap seqs, so a peer can request exactly the missing range.
- **Reception time.** The receiver stamps t^rec when it integrates an item. Together with t^obs (below) this gives age^rec for TR-3. Q^ev and ω are then computed once and kept in the receiver's private reception table. They are never sent and never written into 𝓚.
- **Observation fields on every record.** Every replicated record and transfer (INFORM, TRANSFER, EVIDENCE) carries `t_obs` (time of the newest supporting observation) and `n_obs` (number of distinct supporting observations), so that TR-3 and therefore ω (TR-5) are computable for every item class [PROPOSED].
- **Message identity and retransmission.** A retransmission keeps the original `msg_id = (sender, msg_seq)`, so the receiver deduplicates it by id. The per-transmission counter `frame_seq` is a transport detail of M19 and is never used for novelty, vector clocks or ACK matching.
- **No forwarding of foreign frames.** A robot never re-sends another robot's frames. Relay information (who heard whom) travels only inside the reporting robot's own HEARTBEAT, in the field `heard`.
- **Confidence for target evidence.** For the target-evidence class the header confidence is carried for logging only. The receiver uses conf ≡ 1 and c^int ≡ 1 in TR-5 (MULTI_AGENT_VERIFICATION, assumption iii).

**Message types (core vocabulary, frozen subset marked ★):**

| Type | Purpose | Payload |
|---|---|---|
| HEARTBEAT | liveness, status, profiles, digests | pose, battery, health, `current_goal`, p_{i,k}^d, own latest seq vc_i[i], per-type fractions of the recent outbox (FR-4), current profile h, protocol version, `heard` = list of (peer id, last heartbeat seq heard, local receive time) (FR-2 relay evidence), optional lexicon digest |
| INFORM | share knowledge item | record(s) with `t_obs`, `n_obs`. Anti-entropy kinds: AE_SUMMARY (vc with contiguous semantics, buffered gap seqs), AE_REQUEST (origin, requested seqs, see IKnowledgeStore `missing`), AE_BATCH (records in priority order) |
| EVIDENCE | target evidence | observation record + LLR + anchor + `t_obs` + `n_obs` + viewpoint bin |
| QUERY | request info on topic | topic, uncertainty |
| PROPOSE / COUNTER | collective decisions | π, key(π), ballot b_π = (n_π, proposer id), last-decided ballot for key(π) seen by the proposer, Û, evidence E_π, deadline (NC-2) |
| ACCEPT | accept a proposal or counter-proposal in negotiation | key, b_π |
| OBJECT | objection | key, b_π, reason code, safety flag (a safety objection is a veto, ★), evidence E_obj |
| VOTE / DECIDE | consensus | VOTE: key, b_π, YES/NO; DECIDE: key, b_π, decision, vote list (current key value = DECIDE with the highest ballot) |
| CBBA | allocation consensus | winning bids, winners, timestamps |
| TRANSFER | experience / knowledge / strategy / component | granularity, payload, signature, `t_obs`, `n_obs`; strategies and components also carry `ctx_mean` = φ̄_j (mean context of the experiences behind x, KT-1); experience records carry ψ_ε and the sender's G_ε^MC (RL-5); knowledge items carry the sender's own-origin counts (r^own, s^own) only, never pooled counts |
| LEX_INTRO / ECHO | word introduction / semantic verification | (w, verbose z) / hash(ẑ, version) |
| MEETING_REQUEST | start meeting | trigger id, features |
| RETRACT | withdraw own evidence | evidence ids, reason ∈ {provenance, fault} (value-based retraction is not a valid reason, MULTI_AGENT_VERIFICATION assumption iv) |
| EMERGENCY ★ | safety-critical alert | code, pose |
| FAILURE ★ | robot failure notice | robot id, posterior, last pose |
| ACK | delivery + usefulness | phase ∈ {delivery, usefulness}. Delivery ACK (immediate, CR-1): msg_id. Usefulness ACK (deferred until W_KS steps after use, KS-6): msg_id, used, decision-changed, ΔR_j^obs (present only when decision-changed = 1), window-truncated flag if the episode ended first |

★ = **𝒱^core_safe**. These are never compressed, always ACKed, and bypass budget (CL-1).

## 3. Content Encoding Pipeline

Content → (M17) compressed symbols if θ_use is met and the hearer knows the word; else introduction (word + verbose) or verbose only → (M19) framing, ACK policy → radio.

## 4. Reliability Stack (HCRM)

1. ACK/retransmission (CR-1 bookkeeping).
2. Interpretation confidence c^int (CR-2), which multiplies sender confidence before trust.
3. Contextual interpretation (EC-2 prior).
4. Adaptive echo (CR-3).

## 5. Adaptation (MOAC + HCA)

M19 selects the profile h = (λ_c, B, κ_v, θ_use) per window W_c (MO-1). It also publishes protocol-update proposals when its local evidence supports them (MOAC §6). The team protocol version is carried in heartbeats.

## 6. Disconnection and Recovery (HACR)

```mermaid
sequenceDiagram
  participant i as Robot i
  participant j as Robot j
  Note over i,j: link lost — both continue autonomously, append local updates, queue offline outbox
  i-->>j: (heartbeats lost, φ_{ij} rises, M24 classifies CommLoss)
  Note over i,j: link restored
  i->>j: HEARTBEAT + vc_i + lexicon/protocol versions
  j->>i: HEARTBEAT + vc_j + versions
  i->>j: missing updates (priority: status, DECIDE, evidence, annotations, lexicon, experiences)
  j->>i: missing updates
  Note over i,j: CRDT merge → ADKR conflict detection/resolution
  i->>j: map-channel keyframes / descriptors (separate channel)
  Note over i,j: inter-robot loop closures → fused map refresh
  i->>j: lexicon digest, mismatches resolved (core: DECIDE fold, private: owner re-introduces)
  i->>j: CBBA exchange → conflict-free allocation
  Note over i,j: if separation > T_sep → fixed meeting trigger F5
```

## 7. Bandwidth Budgeting

Per robot and window: knowledge + control bytes ≤ B (from profile h). The map channel has its own budget set by the SLAM framework configuration. Safety messages are exempt.
