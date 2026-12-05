# Hybrid Private + Shared Memory (HPSM) and Communication Recovery (HACR)

**Decisions:** D12, D26 (with CL-2) · **Status:** [ESTABLISHED] CRDTs [Shapiro2011] and vector clocks [Lamport1978]; [PROPOSED] repository schema.

## 1. Purpose

Each robot keeps private memory and also takes part in a **Shared Team Knowledge Repository**. That repository is logically one store, physically replicated on every robot (CL-2), and it keeps working during disconnection. **It is separate from the shared SLAM map** ([COLLABORATIVE_SLAM](COLLABORATIVE_SLAM.md)).

## 2. Partition of Knowledge

| Private (never replicated) | Shared repository 𝓚 (replicated) | Shared map (C-SLAM store) |
|---|---|---|
| 𝓗_i (episodic/semantic/procedural), Θ_i, T_i, private lexicon, raw sensor data, derived *beliefs* λ_{i,g} | Evidence records, target records, region annotations, collective decisions (DECIDE), robot status, completed-task ledger, core-lexicon versions and promotion records, coverage digest | Pose graph / occupancy fusion, inter-robot loop closures |

**Key design principle: share evidence, derive beliefs privately.** The repository stores *immutable evidence records* with provenance. Each robot derives its *own* belief from that evidence using its own trust weights (TR-6). This yields:
- no CRDT-level conflict on beliefs, because beliefs are not replicated;
- independent evaluation is preserved (D1, D3);
- disagreement becomes visible as divergence of private beliefs, which is input to HAMP and ADKR.

## 3. Repository Data Model (per-key CRDTs)

| Key type | CRDT | Merge | Why conflict-free |
|---|---|---|---|
| Evidence record e (id = (origin, seq)) | Grow-only set (G-Set) | Union | Records are immutable and uniquely identified |
| Target record (hypothesis id) | Map of G-Sets (evidence ids, attribute observations) | Per-field union | As above |
| Collective decision DECIDE | G-Set | Union | Quorum rule prevents contradictory decisions (NEGOTIATION_AND_CONSENSUS §4.3) |
| Robot status of robot j | Single-writer register, ordered by j's sequence number | Keep highest seq | Only j writes its own status, so there are no concurrent writers. This is **not** a universal last-write-wins rule; it applies only to single-writer keys. |
| Lexicon promotions / retirements | G-Set of versioned records | Union; current vocabulary = deterministic fold over records | History preserved (D22, D23) |
| Completed-task ledger | G-Set | Union | — |
| Coverage digest | Per-robot single-writer register (compressed bitmap / counts) | Keep highest seq per robot | Single writer |
| Own-origin knowledge counts (r_j^own, s_j^own) per extracted fact | Per-origin single-writer register | Keep highest seq per origin | Only j writes its own-origin counts. Pooled counts are private derived beliefs and are never replicated (KNOWLEDGE_RECONCILIATION §3, Knowledge row) [PROPOSED] |

**Vector clocks** [PROPOSED refinement]. Each replica holds vc_i ∈ ℕ^N. vc_i[j] = highest sequence number s such that *all* of j's updates 1…s have been integrated by i (highest contiguous seq). Update e from j is new to i iff its id (origin, seq) is not already in the G-Set; novelty is decided by id membership, not by comparing seq with vc_i[j]. An update with e.seq > vc_i[j] + 1 is integrated (G-Set union is order-independent) and its seq is held in a gap buffer; vc_i[j] advances only when the gap below it is filled. Anti-entropy (§5) requests the missing seqs vc_i[j]+1 … max buffered seq. Justification: with relaying, seq 5 can arrive before seq 4, and the rule "new iff seq > vc" would then discard seq 4 forever. Causality between updates follows [Lamport1978]. Concurrency (incomparable vector clocks) is where *semantic* conflicts may arise, which ADKR handles.

**Convergence property [ESTABLISHED, conditional].** State-based CRDT replicas whose merge is a join (commutative, associative, idempotent) converge once they have received the same updates [Shapiro2011]. Our data model uses only such merges. The *derived* views (current vocabulary, target states) are deterministic functions of the merged state, so they also converge. This is a design argument resting on [Shapiro2011]. It is verified by property-based tests in Phase 7.

## 4. Operation During Disconnection

- Robot i appends its own updates locally (seq increases) and continues to act on 𝓚_i.
- Outgoing messages for unreachable peers are kept in a bounded **offline outbox** ordered by VoI. Low-value items are dropped first when the outbox reaches capacity K_out. Status/heartbeat items are not queued; only the latest is kept.
- Collective decisions are not possible below quorum (CL-5).

## 5. Reconnection (HACR, D26)

On detecting link restoration (ℓ_{ij}: 0 → 1):

1. **Exchange summaries:** vc_i and vc_j, lexicon version vectors, map-store versions.
2. **Anti-entropy:** each side sends the updates that the other's vector clock shows as missing (delta), highest priority first: status → decisions → target evidence → annotations → lexicon records → experiences. After a long partition the delta can exceed the window budget B. It is then streamed over consecutive windows in priority order, using at most a fraction of B per window so that normal traffic continues. The fraction is a profile parameter. Safety traffic is never delayed.
3. **Merge** (CRDT join) into 𝓚_i and 𝓚_j.
4. **Semantic conflict detection and resolution** ([KNOWLEDGE_RECONCILIATION](KNOWLEDGE_RECONCILIATION.md)).
5. **Map synchronisation** on the separate C-SLAM channel ([COLLABORATIVE_SLAM](COLLABORATIVE_SLAM.md)).
6. **Semantic alignment:** lexicon comparison and alignment ([SEMANTIC_CONSISTENCY](SEMANTIC_CONSISTENCY.md)).
7. **Re-allocation:** CBBA merge. If the separation exceeded T_sep, fixed meeting trigger F5 fires.
8. **Delayed reward correction:** learners receive corrections for affected steps (HYBRID_LEARNING_MODEL §5).

## 6. Bounded Growth

G-Sets grow without bound. **Compaction rule:** at episode end (Confirmed, Rejected and Unverified are all re-openable within an episode, so no in-episode state is terminal [A19 #15]), for a target whose last status was set by a quorum DECIDE, its evidence set may be replaced by a *sealed summary record* (sufficient statistic, per (origin, viewpoint cluster): the unweighted sum Σ_e ρ_e^ind LLR_e, the record count and the time range [PROPOSED]), referenced by the DECIDE. The summary is unweighted because ω is each receiver's private weight (TR-5): every robot applies its own ω to each cluster sum (with cluster-level Q^ev and C^ctx, an approximation accepted only because the target is already terminal), so compaction does not bake one robot's trust into shared data. Raw evidence stays in private episodic memory subject to AHM retention. Compaction is itself a decision record, so it is replicated and deterministic. *Open issue:* compaction concurrent with late-arriving evidence (Q-K2 in OPEN_RESEARCH_QUESTIONS).

## 7. Computational and Communication Cost

Anti-entropy cost is O(size of delta) plus O(N) for clocks. Merge per record is O(1) using hash sets.

## 8. Limitations

- Eventual consistency only: robots may act on stale knowledge during partitions. That is accepted by design (D26).
- Assumes non-Byzantine robots (AS-1); forged evidence records are not defended against.

## 9. Validation

- Property tests (Phase 7): random partition schedules, then check that all replicas are equal after full anti-entropy.
- Experiments: fault-injection study (partition length sweep). Metrics: M-FRT, time-to-consistency, M-MAPC, duplicated-effort rate.
