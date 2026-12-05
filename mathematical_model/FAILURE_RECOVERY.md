# Hybrid Failure Recovery

**Decision:** D16 (with D26) · **Status:** [ESTABLISHED] φ-accrual detector [Hayashibara2004]; [PROPOSED] Bayesian failure-vs-comm-loss classification and recovery policy; fault-tolerant cooperation inspired by [Parker1998].

## 1. Purpose

Detect that a robot is silent, decide whether it is a **communication loss** or an **actual failure**, notify the team, reallocate tasks, decide whether assistance is safe and useful, and update team state and mapping. The system must stay operational throughout.

## 2. Suspicion: φ-Accrual

Robot i models the inter-arrival times of j's heartbeats (received directly; the third robot k never re-sends j's frames, but reports in its own HEARTBEAT `heard` table the last heartbeat of j that k received and when) with mean μ_h and standard deviation σ_h over a sliding window, using a normal approximation:

φ_{ij}(t) = −log₁₀ SF_{ij}(t − t_{ij}^last),  SF = 1 − F, F = CDF of N(μ_h, σ̃_h²),  σ̃_h = max(σ_h, σ_min)               (FR-1)

**Numerical form** [PROPOSED]. With u = (Δt − μ_h)/(σ̃_h √2) and Δt = t − t_{ij}^last, the survival function is SF = ½ erfc(u), and φ is evaluated in the log domain as φ = −(ln ½ + ln erfc(u)) / ln 10, using a log-erfc routine that is stable for large u (asymptotically ln erfc(u) ≈ −u² − ln(u√π)). Justification: computing 1 − F directly underflows to 0 for long silences and gives φ = ∞, while the log form stays finite and monotone. The floor σ_min keeps F defined when heartbeats are perfectly periodic in simulation (σ_h = 0). σ_min is calibrated as the larger of the clock resolution and the standard deviation of inter-arrival jitter measured in simulated runs without loss.

j is **Suspected** when φ_{ij} > Φ_susp [Hayashibara2004]. The threshold expresses a tolerated false-suspicion probability of about 10^{−Φ_susp}, under the distributional assumption.

## 3. Classification: Failure vs. Communication Loss

Hypotheses for a suspected j: H_comm (alive, out of contact) and H_fail (failed: immobile, dead battery, critical fault).

Evidence vector ev = (ev_1 … ev_5):

| ev | Meaning | Source |
|---|---|---|
| ev_1 | φ level bin | FR-1 |
| ev_2 | Last reported battery / health flags (stall, sensor fault) | last status in 𝓚_i |
| ev_3 | P(out of range): j's predicted position (last pose + `current_goal` from j's HEARTBEAT) vs. comm range from i and from the third robot | planner + 𝓚 |
| ev_4 | Relay evidence: does the third robot k still hear j? | k's HEARTBEAT `heard` table |
| ev_5 | Map evidence: j's last area is a known comms dead zone (semantic relation S3) | 𝓗^S |

Naive-Bayes posterior:

P(H_fail | ev) = P(H_fail) Π_m P(ev_m | H_fail) / Σ_{H∈{fail, comm}} P(H) Π_m P(ev_m | H)       (FR-2)

The likelihood tables P(ev_m | H) are **calibrated by fault injection in simulation**, with Laplace (add-one) smoothing of each table cell, P(ev_m = b | H) = (n_{m,b,H} + 1) / (n_H + B_m), where n_{m,b,H} counts injected episodes of hypothesis H with ev_m in bin b, n_H counts episodes of H and B_m is the number of bins of ev_m [PROPOSED]. Smoothing prevents a single unseen bin from forcing the posterior to 0 or to 0/0.

The prior is a probability, not a rate [PROPOSED]: P(H_fail) = P̂(fail | suspected), the empirical fraction of Suspected episodes in fault-injection runs of the experimental scenario that were true failures, Laplace-smoothed as (n_fail^susp + 1)/(n^susp + 2), and P(H_comm) = 1 − P(H_fail). Justification: the empirical conditional is chosen over 1 − exp(−h_fail · Δt_susp) because the hypotheses are conditioned on the Suspected event, and the conditional frequency already includes how often comm loss triggers suspicion, which a pure failure-rate model ignores. Naive Bayes assumes conditional independence of the evidence. ev_3 and ev_5 are correlated, so they can be merged into one variable if calibration shows dependence.

**States:** Connected → Suspected (φ > Φ_susp) → {CommLoss if P(H_fail | ev) < P_fail; Failed if P(H_fail | ev) ≥ P_fail}. A heartbeat from j returns it to Connected.

## 4. Recovery Policy

| State | Actions |
|---|---|
| **Suspected** | Keep j's tasks reserved. Increase heartbeat attention. No reallocation yet. |
| **CommLoss** | j is assumed to continue autonomously (D26). Its *unstarted* tasks are re-auctioned after T_hold. Started tasks stay with j to avoid duplicate effort. Optional **relay assistance**: move toward a point that restores connectivity if the VoI of reconnecting exceeds the travel cost. |
| **Failed** | (1) Notify: FAILURE message (core safety vocabulary). (2) Fixed meeting trigger F1. (3) Re-auction all of j's tasks via CBBA. (4) Record a quorum DECIDE "j failed" in 𝓚. A separate key is used because j's own status register is single-writer, owned by j. (5) Continue j's map region (frontiers near j's last area gain value through normal frontier generation). (6) Assistance decision (below). |

**Assistance rule (safe and useful):**

assist iff U_assist = P_rec · V_rec − λ_d · d_i(j) − λ_r · risk_i(j) > 0  and  battery feasible  and  no safety objection      (FR-3)

P_rec is the probability that a visit recovers value (e.g., downloading j's unsynchronised map or evidence over short range, or confirming the failure state). It is estimated from fault-injection statistics. V_rec is the VoI of j's unsynchronised data, in reward units [PROPOSED]:

V_rec = Σ_{type} κ_type · rel̄_type · Δ̄_type · n̂_type^miss                (FR-4)

Δ̄_type is the running mean KS-1 information proxy per item of that type, so κ_type·Δ̄_type converts an item count into reward units [A19 #5]. The split of the vector-clock gap by type uses the outbox type fractions that j last reported in its HEARTBEAT (COMMUNICATION_ARCHITECTURE).

n̂_type^miss is the estimated number of items of that type (map deltas, target evidence, experience records) that j produced but i has not received. It is the vector-clock gap vc_j^{last}[j] − vc_i[j] (PRIVATE_SHARED_KNOWLEDGE §3, vector clocks) split by type using the type fractions in j's recent outbox. κ_type is the learned KS-2 scale, and rel̄_type ∈ [0,1] is the mean KS-1 relevance of recent items of that type to the team (1 if not yet estimated). Justification: a vector-clock gap is a record count, and κ_type converts each type's count into the same reward units as the travel and risk costs of FR-3. The helper k is chosen through CBBA like any task.

**Recovery of j.** If j reappears, φ resets and HACR reconnection runs (PRIVATE_SHARED_KNOWLEDGE §5). CBBA naturally redistributes tasks. The "failed" DECIDE is superseded by a "recovered" DECIDE.

**Self-failure.** A robot that detects its own critical condition (battery < reserve_crit, motor stall) sends EMERGENCY and executes a safe stop or return.

## 5. Relationship to Other Equations

CR-1 (heartbeats, q̂), CBBA, HAMP F1, FR-3 shares its terms with MAV-6 and the RL features, and the collective protocol records the decisions. Trust is unaffected by failure (a failure is not unreliability).

## 6. Computational Cost

O(N) per heartbeat period.

## 7. Limitations

- With N = 3 and one robot silent, the remaining pair is exactly the quorum. If one more link fails, collective decisions stop (CL-5), which is by design.
- The normal heartbeat model may fit badly under bursty loss. Mitigation: an empirical CDF.

## 8. Parameters

Φ_susp, P_fail, T_hold, the window for μ_h and σ_h, σ_min, the likelihood tables and the prior P̂(fail | suspected) (fault injection, Laplace-smoothed), and reserve_crit.

## 9. Validation

Fault-injection study: (i) comm dropout of length L, (ii) permanent failure, (iii) intermittent failure. Metrics: classification accuracy (failure vs. comm-loss), M-FRT (time from failure to reallocation), task completion degradation, and duplicate work.
