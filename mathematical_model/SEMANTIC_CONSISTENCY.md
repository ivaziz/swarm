# Hybrid Semantic Consistency (HSC)

**Decision:** D23 · **Status:** [PROPOSED].

## 1. Purpose

Prevent semantic drift, where the same word comes to mean different things to different robots. The approved tools are version control, continuous alignment, adaptive synchronisation and historical meaning preservation.

## 2. Drift Measure

For the set 𝒲^sh of words known to ≥2 robots, with decoded meaning ẑ_i(w) = argmax_z ς_i(w, z):

Δ^sem_t = (1/|𝒲^sh|) Σ_{w∈𝒲^sh} 𝟙[ ∃ i, j : ẑ_i(w) ≠ ẑ_j(w) ] ∈ [0,1]             (SC-1)

Δ^sem_t = 0 when |𝒲^sh| = 0 (no shared words, hence no drift) [PROPOSED]; this removes the 0/0 at the start of an episode.

Robots do not see peers' lexicons directly. They exchange **lexicon digests**: a hash h(w, ẑ_i(w), version) per word, which takes a few bytes per word. Robot i's estimate Δ̂^sem_{i,t} comes from the latest digests it holds.

In simulation, Δ^sem is also computed exactly from all lexicons. This is ground truth for metric M-SEM.

## 3. Version Control

Every message header carries (v^core, v_sender). Decoding of core words uses the core entry valid at v^core. Decoding of private words uses the owner's entry valid at v_sender (L3 in LANGUAGE_EVOLUTION).

## 4. Continuous Alignment

Each echo verification ([COMMUNICATION_RELIABILITY](COMMUNICATION_RELIABILITY.md)) is an alignment event: a mismatch triggers EC-3 failure updates on both sides, plus re-introduction.

## 5. Adaptive Synchronisation

Digest exchange frequency adapts to estimated drift and decoding failures:

p_{i,t}^sync = [ p_min^sync + κ_s · (Δ̂^sem_{i,t} + ê_{i,t}^dec) ]_{p_min^sync}^{1}           (SC-2)

ê^dec is the recent decode-failure rate (echo mismatches / echoes). p^sync is the per-heartbeat probability of attaching a lexicon digest. Digests are also always exchanged at reconnection (HACR step 6).

**Resolution of mismatches:**
- core word: the deterministic fold of DECIDE records is authoritative. A lagging robot fetches missing records.
- private/foreign word: the owner's current entry is authoritative. The owner re-introduces it.

## 6. Historical Meaning Preservation

Entries are versioned with validity intervals (VOCABULARY_MANAGEMENT §2). Old messages in episodic memory are decoded with their recorded versions. Re-interpreting history with new meanings is forbidden.

## 7. Relationship to Other Equations

Reads EC-2 decodings. Writes EC-3 updates. Its cost enters MOAC. Reconnection is handled with HACR.

## 8. Computational Cost

Digest: O(|𝒲_i|) hashes. The comparison is O(|𝒲^sh|).

## 9. Parameters

p_min^sync, κ_s: calibrated so that Δ^sem stays below a target band at minimal digest bytes.

## 10. Validation

M-SEM over time, especially after partitions. A partition-length sweep shows drift during separation and recovery after reconnection.
