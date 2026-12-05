# Robot Interaction Patterns

**Status:** [PROPOSED].

This file shows *who talks to whom, when and why* in the main interaction scenarios. Message types are defined in [COMMUNICATION_ARCHITECTURE](COMMUNICATION_ARCHITECTURE.md).

## 1. Routine Exploration with Allocation

```mermaid
sequenceDiagram
  participant N as NEX
  participant K as KAI
  participant O as ORA
  N->>N: bandit picks z, RL computes bids on frontiers
  K->>K: same, independently
  O->>O: same, independently
  N->>K: CBBA (bids, winners)
  N->>O: CBBA
  K->>O: CBBA
  Note over N,O: consensus → each robot wins a distinct frontier
  N->>N: execute, map updates via map channel
```

## 2. Detection and Multi-Agent Verification

```mermaid
sequenceDiagram
  participant K as KAI (detector)
  participant N as NEX
  participant O as ORA
  K->>K: detection → hypothesis g, Λ in (B^SPRT, A^SPRT) → Detected → VerificationPending
  K->>N: EVIDENCE(g, LLR, t^obs, n_obs) (AKS: high KL belief shift, KS-5)
  K->>O: EVIDENCE(g, LLR, t^obs, n_obs)
  N->>N: stamp t^rec, ω computed once with Q^ev frozen, bid Q(verify g) uses ρ^ind·EIG, distance, risk
  O->>O: same
  Note over K,O: CBBA: verification task awarded to ORA (independent viewpoint, closer)
  O->>O: observe g → LLR → Λ ≥ A^SPRT
  O->>K: PROPOSE(key = status of g, ballot b, last-decided ballot, Confirmed, evidence)
  O->>N: PROPOSE(same key and ballot)
  K->>K: NC-2 check: lock empty, b highest open, last-decided matches, lock set to b
  K-->>O: VOTE(key, b, yes)
  N-->>O: VOTE(key, b, yes)
  O->>K: DECIDE(key, b, Confirmed, votes)
  O->>N: DECIDE(key, b, Confirmed, votes)
  Note over K,O: locks on b released at DECIDE, M06 counts N_conf once for g's association cluster
  Note over K,O: trust updates by TR-7 (leave-one-source-out): r ← λ_T r + w_o if consistent with the status recomputed without that robot, pivotal sources not checked
```

## 3. Disagreement → Adaptive Meeting

```mermaid
sequenceDiagram
  participant N as NEX
  participant K as KAI
  participant O as ORA
  N->>N: belief divergence on g and 2 open conflicts → ΔÛ_meet > C_meet
  N->>K: MEETING_REQUEST(features)
  N->>O: MEETING_REQUEST
  Note over N,O: quorum reached → meeting
  N->>K: state summaries
  K->>O: state summaries
  O->>N: state summaries
  N->>K: PROPOSE(verify g again from north side)
  K->>N: COUNTER(mark g Unverified, area inaccessible)
  O->>N: OBJECT(safety: narrow passage, battery low) ★veto
  Note over N,O: re-evaluate → candidate: Unverified
  N->>K: PROPOSE(key = status of g, ballot b, last-decided ballot, Unverified)
  N->>O: PROPOSE(key = status of g, ballot b, last-decided ballot, Unverified)
  K-->>N: VOTE(key, b, yes)
  O-->>N: VOTE(key, b, yes)
  N->>K: DECIDE(key, b, Unverified, votes)
  N->>O: DECIDE(key, b, Unverified, votes)
  Note over N,O: CBBA restart, meeting outcome → label for ω_m learning
```

## 4. Strategy Transfer

```mermaid
sequenceDiagram
  participant N as NEX (sender)
  participant O as ORA (receiver)
  N->>N: AKT: ORA's S2 table shows weak perf in cluster c, NEX's z-stats strong in c
  N->>O: TRANSFER(g4: sub-bandit 'exploration' stats, ctx_mean, signature)
  O-->>N: ACK(delivery)
  O->>O: HAE gates H1 compat ✓  H2 ω ✓  H3 risk ✓  H4 offline gain ✓  H5 diversity ✓
  O->>O: H6 trial T_trial macro-steps (p_trial interleave)
  O->>O: Welch test → inconclusive, Δ̂ > 0 → blend (ρ_b) → probation
  Note over O: W_KS steps after use, O measures ΔR obs (KS-6)
  O-->>N: ACK(usefulness, used = 1, decision-changed = 1, ΔR obs)
  Note over N: κ_type update (KS-2) with y_obs from KS-6
```

## 5. Failure and Recovery

```mermaid
sequenceDiagram
  participant N as NEX
  participant K as KAI (fails)
  participant O as ORA
  Note over K: battery fault — stops
  N->>N: φ_{NK}(t) > Φ_susp → Suspected
  O-->>N: HEARTBEAT(heard = ORA's own list, no recent KAI seq)
  N->>N: P(H_fail | ev) ≥ P_fail → Failed
  N->>O: FAILURE(KAI) ★
  Note over N,O: fixed trigger F1 → meeting (quorum = 2 present)
  N->>O: PROPOSE(key = failed flag of KAI, ballot b, last-decided ballot, re-auction tasks)
  O-->>N: VOTE(key, b, yes)
  N->>O: DECIDE(key, b, failed, votes)
  Note over N,O: CBBA re-auction, assistance rule FR-3 → ORA visits KAI's last pose
  O->>O: short-range sync with KAI → download unsynchronised evidence
```

## 6. Emergent Vocabulary Introduction

```mermaid
sequenceDiagram
  participant K as KAI
  participant N as NEX
  K->>K: meaning z = "region R17 (parking lot)" sent often → EC-1 invents w = 'k7'
  K->>N: INFORM(... 'k7' + verbose R17 polygon)  (introduction)
  N->>N: learns ('k7', R17) with ς_0
  K->>N: INFORM(... 'k7')  (compressed)
  N-->>K: ECHO(hash(R17, v))  (c^int low → echo)
  K->>K: match → success → ς ↑ both sides
  Note over K,N: later: NEX also speaks 'k7' successfully → VM-1 candidate → PROMOTE via protocol
```
