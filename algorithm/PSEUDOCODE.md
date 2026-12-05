# Mathematical Pseudocode

> Formal algorithm descriptions, **not executable code**. Notation: [NOTATION](../mathematical_model/NOTATION.md). Procedure IDs are referenced by the traceability matrix in [DESIGN_DECISIONS](../DESIGN_DECISIONS.md). Each procedure runs on every robot i, and no procedure assumes a designated robot.
>
> Execution classes: **[L]** local · **[C]** collective (needs quorum) · **[A]** asynchronous message handler · **[E]** event-triggered · **[P]** periodic.

---

## ALG-0 Initialisation [L]

```
Input: common initial state ξ_0, identity i, start pose x_{i,0}, seed ζ_i
1  ξ_{i,0} ← ξ_0 with (i, x_{i,0}, ζ_i)                         ▷ II-1
2  ∀d, ∀z^d: A_{i,z^d} ← λ_A I ; b_{i,z^d} ← 0                  ▷ CB prior
3  w_i ← w_0   (w_0[EIG] = κ_EIG, w_0[travel] = −λ_d·range_max, w_0[risk] = −λ_r·risk_max, so verify bids equal MAV-6)  ▷ RL-1
4  ∀j≠i, ∀κ: r_{ij}^κ ← 0 ; s_{ij}^κ ← 0                        ▷ T = 0.5
5  𝓗_i ← (∅, ∅, {ℓ_0 = snapshot(θ_i, w_i)}) ; 𝓚_i ← ∅ ; vc_i ← 0
6  Λ_i ← (𝒱^core[v_0], ∅, ∅, ς from core) ; η_{i,0} ← η_init ; D*_0 ← (D^lo + D^hi)/2
7  k ← 0 ; start macro-step: z_{i,0} ← PROC-SELECT-STRATEGY
```

## ALG-1 Main Control Loop [L], one iteration per primitive step t

```
1   o_{i,t} ← sense() ∪ deliver_messages()
2   for each delivered message μ: PROC-RECEIVE(μ)                         [A]
3   PROC-PERCEIVE(o_{i,t})                                               ▷ 𝕌^map, 𝕌^verify
4   PROC-TRUST-UPDATE()                                                  ▷ 𝕌^trust
5   PROC-RECONCILE-INCREMENTAL()                                         ▷ 𝕌^recon
6   R_i(t) ← α_i(t) R_i^ind(t) + (1 − α_i(t)) R^col(t)                     ▷ RW-1…RW-4
7   PROC-MEMORY(t)                                                       ▷ 𝕌^mem
8   if goal completed or aborted: PROC-LEARN(goal) ; u ← PROC-SELECT-GOAL  ▷ 𝕌^learn
9   if macro-step end condition: PROC-END-MACRO-STEP
10  PROC-FAILURE(t)                                                      [E]
11  PROC-MEETING-CHECK(t)                                                [E]
12  if t mod T_hb = 0: send HEARTBEAT(status, p_i^d, optional digest w.p. p^sync)   [P]
13  if t mod W_c = 0: h ← MO-1 ; PROC-COMM-DECIDE                         [P]
14  PROC-LEXICON-MAINTENANCE()                                           ▷ 𝕌^lex
15  execute motion command from M23 toward current goal
```

## PROC-PERCEIVE [L]

```
1  (x_i, T^{ij}, submap) ← IMapProvider.update(o^sense)                   ▷ CS-1
2  m_i ← fuse(submaps) ; re-derive anchored positions p_W(e)              ▷ CS-2, CS-3
3  for each detection o_e: LLR_e ← c_LLR Σ_stage ln(p(s|real)/p(s|¬real)) ▷ MAV-2a
4     associate o_e to hypothesis g (Mahalanobis gate) or create new g
5     append evidence record e (anchor, LLR_e, viewpoint bin) to 𝓚_i
6  PROC-VERIFY for each touched g
```

## PROC-VERIFY(g) [L/E]

```
1  λ_{i,g} ← λ_0(g) + Σ_{e∈E_g\retracted} ω_{i,e} ρ_e^ind LLR_e                  ▷ MAV-1
1b Λ_{i,g} ← λ_{i,g} − λ_0(g)   (SPRT statistic)                              ▷ MAV-7
2  if Λ_{i,g} ≥ A^SPRT:  new ← Confirmed
3  elif Λ_{i,g} ≤ B^SPRT: new ← Rejected
4  elif team_state(g) ∈ {Confirmed, Rejected}: new ← VerificationPending   (re-opening, MAV §5)
5  elif budget(g) exhausted or ¬∃j access_j(g): new ← Unverified
6  else: new ← local_state ; if max_j V_j(g) > 0: create verification task τ_g for CBBA   ▷ MAV-4, MAV-6
7  if new ≠ local_state: local_state ← new ; if new ≠ team_state(g): PROC-NEGOTIATE(propose new status)  [C]
8  record pivot flags for RW-3 (per robot, leave-robot-out, MAV §8)
```

## PROC-SELECT-STRATEGY [L], at macro-step start

```
1  φ_{i,k} ← context features (normalised)                              ▷ CONTEXTUAL_BANDITS §4
2  for d ∈ {exp, risk, plan, info}:
3     z^d ← argmax_{z^d} φ^⊤ θ̂_{i,z^d} + η_{i,k} √(φ^⊤ A_{i,z^d}^{−1} φ)          ▷ CB-1, CB-2
4  optionally SE-1: if change alarm pending, consider library replacement
5  return z_{i,k} = (z^exp, z^risk, z^plan, z^info)
```

## PROC-SELECT-GOAL [L] → PROC-ALLOCATE [C-light]

```
1  𝒰_{i,t} ← frontier clusters ∪ verification tasks ∪ assistance tasks ∪ {return, hold}
2  ∀u ∈ 𝒰: bid_i(u) ← w_i^⊤ ψ_{i,t}(u; z_{i,k}) ; bid⁺_i(u) ← bid_i(u) + w_max d_q + ε_b   ▷ RL-1, RL-4
3  with prob. ε_i: perturb bids (exploration)
4  u ← PROC-ALLOCATE(bids)                                               ▷ CBBA
5  return u
```

## PROC-ALLOCATE (CBBA, bundle length L_b) [L + neighbour consensus]

```
0  freeze bid vector bid⁺_i for this allocation round                     ▷ TASK_ALLOCATION §3
1  Bundle phase: while |bundle_i| < L_b: add argmax_{τ not won by others at higher bid} bid⁺_i(τ)
2  Consensus phase: exchange (y_i, winners_i, timestamps) with neighbours in G_t;
       apply CBBA update/reset/leave rules [Choi2009]
3  repeat 1–2 until no change for D_G iterations (D_G ≥ network diameter) or deadline
4  return first task in bundle_i
```

## PROC-END-MACRO-STEP [L]

```
1  G_{i,k} ← (1/τ_k) Σ_{t∈k} R_i(t)                                     ▷ CB-3
2  ∀d: discounted LinUCB update with (φ_{i,k}, z^d, G_{i,k} − Ḡ^b_{i,k}) ; then update Ḡ^b   ▷ CB-4
3  update profile p_{i,k}^d ; D̂_{i,k} from latest peer profiles            ▷ BD-1, BD-2
4  D*_{k+1} ← BD-3 ; η_{i,k+1} ← BD-4
5  Page–Hinkley update on G ; if alarm: reset g and its running mean ; PROC-STRATEGY-EVOLVE   ▷ SE-2
6  semantic consolidation (S1, S2, S3)                                   ▷ MM §3.3
7  k ← k+1 ; z_{i,k} ← PROC-SELECT-STRATEGY
```

## PROC-LEARN(goal u completed) [L]

```
1  δ ← Σ_{l<τ_u} γ^l R_i(t+l) + γ^{τ_u} Q_i(ξ′, u′; z′) − Q_i(ξ, u; z)       ▷ RL-2
2  w_i ← clip(w_i + α_q δ ψ(u; z), ±w_max)                              ▷ RL-3
3  store ε = (φ, z, u, ψ, R-summary, outcome, δ) in 𝓗^E                  ▷ MM-1
4  while idle budget: sample eligible ε ~ prio^{a_p}; Monte-Carlo update on ε with G_ε^MC (step α_q·ω_ε)   ▷ RL-5
5  apply pending delayed corrections within H_corr to the records that earned them   ▷ HL-1, HL-2
```

## PROC-COMM-DECIDE [P]

```
1  collect candidates 𝒳_{i,t}; for strategies/experiences compute granularity g* ▷ KT-1, KT-2
2  ∀(x, j): VoI_ij(x) ← κ_type rel_j(x) Δ_j(x)                            ▷ KS-1
3  S_i ← greedy knapsack on (VoI − λ_c cost) under budget B               ▷ KS-3
4  ∀ topics q with KS-4 satisfied: add QUERY(q)
5  for each (x, j) ∈ S_i: content ← M17.encode(x, j) ; send via M19
6  safety messages: sent immediately, outside S_i                        ▷ CL-1
```

## PROC-RECEIVE(μ from j) [A]

```
1  if requires_ack(μ): send ACK(μ.id, used, decision-changed) after processing
2  (ẑ, c^int) ← decode(μ) using version (v^core, v_j) and context prior     ▷ EC-2, CR-2
3  if echo condition (CR-3): send ECHO(hash(ẑ, v))
4  ω ← T_ij^κ · Q^ev · C^ctx · conf·c^int                                 ▷ TR-5
5  switch type(μ):
6     EVIDENCE / INFORM: merge into 𝓚_i (CRDT) ; mark touched keys          ▷ HPSM
7     TRANSFER g1/g2: integrate with weight ω (𝓗^E / pooled counts)
8     TRANSFER g3/g4: if ω ≥ θ_acc: PROC-TRANSFER-EVAL(x)
9     PROPOSE/COUNTER/OBJECT/VOTE/DECIDE: PROC-NEGOTIATE handler
10    CBBA: PROC-ALLOCATE consensus input
11    LEX_INTRO / ECHO: EC-3 updates
12    HEARTBEAT: update φ-accrual stats, status, peer profile, digests
13    RETRACT: mark evidence ids retracted ; recompute dependent beliefs  ▷ KR §6
14    EMERGENCY/FAILURE: immediate handling ; fixed meeting trigger
15 if link to j was down: PROC-RECONNECT(j)
```

## PROC-TRUST-UPDATE [L]

```
1  for each checked item (from verification decisions, resolutions, trials) with source j, class κ:
2     consistent ⇒ r_{ij}^κ ← λ_T r + w_o ; s ← λ_T s ; contradicted ⇒ s ← λ_T s + w_o ; r ← λ_T r    ▷ TR-2
```

## PROC-RECONCILE-INCREMENTAL [L]

```
1  for each touched key κ_k: run class tests (spatial, semantic, temporal, evidence, knowledge, policy)  ▷ KR §3
2     if conflict: classify → resolver ; write resolution record
3     if impact > θ_esc ∧ conf < θ_conf: escalate (verification task or PROPOSE)                       ▷ KR-1
```

## PROC-NEGOTIATE [C]

```
Proposer:
1  send PROPOSE(π, Û_i(π), E_π, deadline) to reachable peers
2  for r = 1..R_max:
3     collect responses; integrate evidence (TR-6); drop vetoed candidates
4     π* ← argmax mean reported Û among non-vetoed candidates
5     if all responders ACCEPT π*: break
6  request votes on π*; if NC-1 holds: broadcast DECIDE(π*, votes) else keep π_0
Responder:
7  integrate E_π with ω; compute Û_j(π), Û_j(π′_j)
8  reply ACCEPT | COUNTER(π′_j) | OBJECT(reason, evidence)
9  on DECIDE: adopt π*; record in 𝓚 ; execute own part independently
```

## PROC-MEETING-CHECK [E]

```
1  if any F ∈ ℱ^safe holds ∨ (σ(ω_m^⊤ f) V̄_change W_post N_reach − C_meet > 0 ∧ t − t_last_meet > T_cool) ∨ explore(ε_m):   ▷ MP-3
2     send MEETING_REQUEST ; if quorum joins: run meeting:
3        exchange summaries ; PROC-NEGOTIATE on each open dispute ; restart PROC-ALLOCATE
4     after W_post: label y ; ω_m ← ω_m + α_m (y − p^meet) f ; update V̄_change, T̂_meet, byteŝ
```

## PROC-TRANSFER-EVAL(x) [L]

```
1  if C^ctx(x) < θ_ctx: reject                                           ▷ H1
2  if ω < θ_acc: reject                                                  ▷ H2
3  if risk check fails: reject                                           ▷ H3
4  Ĝ_gain^off ← SI-1 on own replay set 𝓡 ; if Ĝ_gain^off ≤ 0: reject (archive if novel)   ▷ H4
5  Ĝ_gain^div ← H_use (pessimistic perf_x(c_i) − perf_i(c_i)) ; if Ĝ_gain^div ≤ λ_div max(0, D^lo − D̂_after): reject (archive if novel)   ▷ H5 / BD-5
6  run trial for T_trial macro-steps, one learner per block of B_blk macro-steps (candidate w.p. p_trial) ; Welch test on block means (SI-2)   ▷ H6
7  accept ⇒ adopt or integrate ; inconclusive ∧ Δ̂>0 ⇒ blend + probation ; else reject
8  TR-2 update for class strategy ; archive x if novel (θ_nov)
```

## PROC-STRATEGY-EVOLVE [L/E]

```
1  snapshot active learner as ℓ_new (parent = active)
2  ℓ* ← SE-1 ; if ℓ* ≠ active: replace ; reset Page–Hinkley state (SE-2) ; start probation T_prob
3  on probation failure: restore pre-change snapshot
```

## PROC-MEMORY(t) [L]

```
1  insert pending records ; if |𝓗^E| > K_E: evict argmin prio after compression into 𝓗^S   ▷ MM-1
2  every n_rank insertions: recompute ranks
```

## PROC-FAILURE(t) [E]

```
1  ∀j: φ_ij ← FR-1
2  if φ_ij > Φ_susp: compute P(H_fail | ev) (FR-2)
3     ≥ P_fail ⇒ Failed: send FAILURE ; trigger F1 ; PROPOSE(j failed, re-auction) ; evaluate FR-3 assistance task
4     else ⇒ CommLoss: after T_hold re-auction j's unstarted tasks ; optional relay task
5  if own battery < reserve_crit: send EMERGENCY ; safe return/stop
```

## PROC-RECONNECT(j) [A]

```
1  exchange vc, lexicon versions, protocol version, map versions
2  send updates with seq > vc_j[·] (contiguous clock) in priority order, receiver deduplicates by G-Set id ; receive symmetric
3  CRDT merge ; PROC-RECONCILE-INCREMENTAL on all touched keys
4  map channel: keyframe exchange → loop closures → fused map refresh
5  lexicon digest compare → resolve mismatches                          ▷ SC §5
6  PROC-ALLOCATE (CBBA merge) ; if separation > T_sep: meeting F5
7  delayed reward corrections to learners
```

## PROC-LEXICON-MAINTENANCE [P] (𝕌^lex)

```
1  update f_i(z) ; for z with EC-1 satisfied: invent w_new ∈ own code space
2  for w ∈ 𝒱_i^priv with VM-1/VM-2 satisfied: PROC-NEGOTIATE(PROMOTE w)
3  retire private words meeting retirement rule ; record history
4  p^sync ← SC-2
```

## PROC-DIVERSITY

Contained in PROC-END-MACRO-STEP lines 3–4 (BD-1 … BD-4) and in PROC-TRANSFER-EVAL line 5 (BD-5).

## Episode End [L]

```
1  snapshot learner into library ; consolidate semantic memory
2  persist cross-episode state: Θ_i, 𝓗_i, T_i (optional reset per experiment protocol), Λ_i, ω_m
3  ε_i, ε_m decay ; log metrics (M25)
```
