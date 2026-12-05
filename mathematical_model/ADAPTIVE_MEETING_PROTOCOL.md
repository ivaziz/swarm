# Hybrid Adaptive Meeting Protocol (HAMP)

**Decision:** D18 (with CL-5, CL-6) · **Status:** [PROPOSED]; value-of-information framing [Howard1966].

## 1. Purpose

Hold collective meetings only when they are mandatory for safety, or when they are expected to be worth their cost.

**Meeting definition.** A meeting is a synchronous episode in which all reachable robots (≥ quorum) (i) pause new goal commitments, (ii) exchange full state summaries (vector clocks, target beliefs, open conflicts, diversity profiles), (iii) run the collective-decision protocol on every open dispute, and (iv) restart CBBA from scratch.

## 2. Triggers

### 2.1 Fixed safety triggers ℱ^safe (non-learned, always active)

| Trigger | Condition |
|---|---|
| F1 Robot failure | P(H_fail \| ev) about j ≥ P_fail (FR-2, [FAILURE_RECOVERY](FAILURE_RECOVERY.md)) |
| F2 Emergency message | An EMERGENCY message is received (core vocabulary only, CL-1) |
| F3 Safety conflict | Predicted path conflict, or an area flagged hazardous by ≥1 robot with ω ≥ θ_acc |
| F4 Critical battery | Any robot's battery < reserve_crit |
| F5 Long separation healed | Reconnection after a partition longer than T_sep |

### 2.2 Adaptive (learned) trigger

Meeting features f_{i,t} ∈ [0,1]^{d_m}: number of open knowledge conflicts, target-belief divergence between robots (mean |λ_{i,g} − λ_{j,g}| over shared targets, normalised), CBBA conflict count, time since last meeting, |D*_k − D̂_{i,k}|, redundancy ρ̂^red, number of pending collective proposals.

**Estimated benefit:**

p_{i}^meet = σ(ω_m^⊤ f_{i,t})   (probability that a meeting changes ≥1 decision)
ΔÛ_meet = p_i^meet · V̄_change · W_post · N_reach                                (MP-1)

V̄_change is the running mean of the realised reward-rate improvement *per robot per primitive step* after meetings that changed decisions. It is measured as the mean per-robot reward rate over W_post steps after the meeting minus the rate over W_pre steps before it, which is a noisy proxy. Multiplying by W_post and N_reach turns the rate into a total amount of reward over the post-meeting horizon, so MP-1 and MP-2 have the same units [PROPOSED]. Justification: the earlier form compared a rate (MP-1) with a total (MP-2).

**Estimated cost:**

C_meet = N_reach · T̂_meet · max(0, r̄_R − r̄_R^pause) + λ_c · byteŝ_meet                          (MP-2)

N_reach = robots in the component. T̂_meet = running mean meeting duration. r̄_R = mean per-robot reward rate per primitive step, and r̄_R^pause = the per-robot reward rate while holding (time and energy costs only). Their difference, clipped at 0, is the opportunity cost of pausing. Without the clip a negative r̄_R (cost-dominated phases) would make meetings look beneficial in themselves [PROPOSED, A19 #6]. Hence N_reach · T̂_meet · r̄_R is a total amount of reward. byteŝ_meet = running mean bytes per meeting.

**Rule:** robot i sends MEETING_REQUEST if

(any trigger in ℱ^safe holds)  OR  (ΔÛ_meet − C_meet > 0  AND  t − t_last_meet > T_cool)          (MP-3)

The meeting starts if the request reaches a quorum. Peers do not re-evaluate the request, since the meeting itself is the place to disagree. The cooldown T_cool prevents meeting storms.

### 2.3 Learning ω_m (CL-6)

- Label y = 1 if the meeting changed ≥1 decision (allocation, target status, collective flag), y = 0 otherwise. Online logistic-regression SGD: ω_m ← ω_m + α_m (y − p^meet) f.
- **Selection bias:** labels exist only for meetings that occurred. Mitigation: exploration meetings with probability ε_m when the rule is not met (and cooldown allows). ε_m decays across episodes.
- **Prior:** ω_m is initialised to a transparent heuristic in which disagreement and conflict counts have positive weight and the others zero. Its values persist across episodes.

## 3. Relationship to Other Equations

- Uses the negotiation protocol ([NEGOTIATION_AND_CONSENSUS](NEGOTIATION_AND_CONSENSUS.md)), the failure posterior, target beliefs ([MULTI_AGENT_VERIFICATION](MULTI_AGENT_VERIFICATION.md)), and the diversity estimate ([BEHAVIORAL_DIVERSITY](BEHAVIORAL_DIVERSITY.md)).
- λ_c from MOAC. Meeting outcomes are stored in episodic memory and used for learning.

## 4. Computational Cost

O(d_m) per check. A meeting costs O(N · state-summary size) bytes plus protocol rounds.

## 5. Limitations

- V̄_change is a confounded proxy, because performance can change for reasons unrelated to the meeting.
- Few meetings per episode ⇒ slow learning, hence cross-episode persistence.

## 6. Parameters

P_fail, reserve_crit, T_sep, T_cool, α_m, ε_m schedule, W_pre, W_post. Calibrate T_cool and ε_m from pilots, targeting a meeting rate that does not exceed the always-meet baseline.

## 7. Validation

AB4: never meet (except ℱ^safe), always meet (periodic every T_per), fixed-threshold heuristic, full HAMP. Metrics: M-COMM, M-TAE, M-COLL, meeting count. H4: HAMP reaches M-TAE not worse than always-meet (non-inferiority margin specified in EXPERIMENTAL_DESIGN) at lower M-COMM.
