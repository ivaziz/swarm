# Hybrid Negotiation and Distributed Consensus

**Decision:** D4 (with D18, CL-5) · **Status:** [ESTABLISHED] CBBA [Choi2009] and Contract Net [Smith1980]; [PROPOSED] protocol composition and quorum rule.

## 1. Purpose

Implement the approved lifecycle **Independent Planning → Proposal → Evidence Sharing → Counter-Proposals → Objection Handling → Negotiation → Distributed Consensus → Independent Execution** with no master robot.

## 2. Two Decision Classes

| Class | Examples | Mechanism |
|---|---|---|
| **Routine allocation** | Which robot takes which frontier / verification task | CBBA with RL-derived bids (fast, continuous) |
| **Collective decisions** | Mark area hazardous; dispute over target status; regroup; adopt a team protocol change or vocabulary promotion; assistance to a failed robot | Proposal protocol + quorum vote (§4) |

## 3. Routine Allocation: CBBA

Each robot i holds winning-bid list y_{i,τ} and winner list for each task τ. Robots (1) bid on tasks using bid_i(u) from RL-4 and add the best task to their bundle (bundle length L_b; default 1), then (2) exchange (y, winners, timestamps) with neighbours and apply CBBA's consensus rules (update / reset / leave) [Choi2009]. With L_b = 1 and connected communication, CBBA converges to a conflict-free assignment [Choi2009].

**Disconnection.** Each connected component runs CBBA independently. Conflicts after merging (two robots assigned the same task) are resolved by the standard CBBA rules on reconnection. Redundant work during the partition is an accepted cost, measured by M-TAE.

## 4. Collective-Decision Protocol

### 4.1 Message sequence

1. **PROPOSE**(π, key(π), b_π, Û_i(π), evidence E_π, deadline). key(π) is the *decision key* that π sets (e.g., status of target g, hazard flag of area a, failed/recovered flag of robot j). b_π = (n_π, id_proposer) is a ballot number, ordered lexicographically: a larger counter wins and the proposer id breaks ties. A proposer picks n_π larger than any counter it has seen for that key [PROPOSED].
2. Each reachable peer j updates its beliefs with E_π using trust weights (TR-6) and computes Û_j(π) and Û_j(best alternative π′_j).
3. j replies with one of:
   - ACCEPT if Û_j(π) ≥ Û_j(π′_j) − ε_neg;
   - COUNTER(π′_j, Û_j(π′_j), E_{π′}) if a better alternative exists by more than ε_neg;
   - OBJECT(reason, E_obj) if π violates a constraint (safety, battery, accessibility) or contradicts j's evidence.
4. **Objection handling:** objections carry evidence, so the proposer and the other peers update beliefs (TR-6) and re-evaluate. A safety objection is a **veto**: π cannot pass while the objection stands.
5. **Negotiation rounds:** repeat 2–4 with the best current candidate for at most R_max rounds. The candidate in each round is the one with the highest *mean* reported utility among proposals not vetoed.
6. **Consensus (vote):** the proposer requests votes on the final candidate π*. The decision passes iff

   |participants| ≥ ⌊N/2⌋+1  and  |{j : vote_j = YES}| > |participants|/2  and  no standing safety veto.     (NC-1)

   **Vote lock per decision key** [PROPOSED]. Each robot j holds, per decision key k, at most one lock lock_j(k) = b_π. It votes YES on π only if

   lock_j(key(π)) is empty or equals b_π,  and  b_π is the highest ballot for key(π) that j has seen among open proposals          (NC-2)

   and sets lock_j(key(π)) ← b_π when it votes YES. Each PROPOSE also carries the ballot of the last DECIDE its proposer has seen for key(π). j votes YES only if that equals j's own last decided ballot for the key (compare-and-set), so a proposal made before a DECIDE cannot pass after it [PROPOSED, A19 #10]. Otherwise it votes NO. The lock is released when j receives DECIDE for b_π, or when j's local timer T_lock expires, with T_lock ≥ deadline + δ_clk, where δ_clk bounds the clock offset between robots. A proposer never issues DECIDE after its own deadline. Justification: ε_neg lets a robot find both π and a contradicting π′ acceptable, so without the lock it could vote YES on both concurrently and two contradictory DECIDEs could pass with quorum intersection alone.

7. **DECIDE**(π*, votes) is broadcast and ACKed. Any robot receiving DECIDE adopts π*.
8. **Independent execution:** each robot executes its own part of π* with its own planner.

### 4.2 Design choice: trust enters before the tally, not in it

If each robot weighted votes by its *own* trust estimates, robots could compute different tallies and reach different conclusions, which would break agreement. So trust enters when each robot **evaluates the evidence** (step 2). The tally (NC-1) is an unweighted majority computed identically by all robots from the vote list carried in DECIDE.

### 4.3 Termination and safety properties [PROPOSED; argued, not proven]

- **Termination:** at most R_max rounds plus the vote. A deadline timeout aborts the proposal, and the status quo π_0 (a safe default) remains.
- **Agreement (non-faulty, eventually delivered messages):** all robots that receive DECIDE adopt the same π*. If the proposer fails before DECIDE, peers time out and keep π_0. No robot can adopt a different decision, because DECIDE carries the vote list.
- **Safety: no two contradictory concurrent decisions on the same key.** Claim: two proposals π ≠ π′ with key(π) = key(π′) that are open at overlapping times cannot both pass NC-1. Argument: (i) for N = 3, NC-1 implies |YES| ≥ 2 = ⌊N/2⌋+1 (two participants need two YES, three participants need two YES), so the YES sets of π and π′ intersect in at least one robot j; (ii) by NC-2, j holds a YES lock on one of the two ballots and votes NO on the other until DECIDE or T_lock expiry; (iii) because T_lock ≥ deadline + δ_clk and no DECIDE is issued after the deadline, j's lock cannot expire while the first proposal can still pass. Hence at most one of π and π′ collects a YES majority. Sequential decisions on the same key (for example "recovered" after "failed") are allowed; the current value of a key is the DECIDE record with the highest ballot, a deterministic fold over the DECIDE G-Set. Assumptions: non-Byzantine robots (AS-1), each robot keeps its locks across the proposal lifetime (a robot that reboots stays silent for T_lock before voting again), bounded clock offset δ_clk, and N = 3. For N > 3, NC-1 must additionally require |YES| ≥ ⌊N/2⌋+1 for step (i) to hold.
- **Partition safety:** a special case of the above. Two disjoint components cannot both hold ⌊N/2⌋+1 robots, so they cannot both pass NC-1.
- **Liveness under partition:** an isolated robot cannot make collective decisions (CL-5). It continues with autonomous, safety-bounded decisions and re-proposes after reconnection.

These properties rely on non-Byzantine robots (AS-1) and on messages that are eventually delivered within the deadline. Without the latter, abort is the outcome.

## 5. Relationship to Other Equations

- Bids from RL-4. Evidence weighting from TR-6. Meeting triggers in [ADAPTIVE_MEETING_PROTOCOL](ADAPTIVE_MEETING_PROTOCOL.md) start a *meeting*, which is a protocol run in which all reachable robots participate and CBBA is restarted from scratch.
- Verification disputes ([MULTI_AGENT_VERIFICATION](MULTI_AGENT_VERIFICATION.md)) and vocabulary promotions ([VOCABULARY_MANAGEMENT](VOCABULARY_MANAGEMENT.md)) use this protocol.
- Outcomes are recorded in episodic memory and in 𝓚 (decision provenance).

## 6. Computational and Communication Cost

CBBA: O(L_b · |tasks|) per iteration per robot. The number of iterations is bounded by the network diameter times the task count [Choi2009]; for N = 3 the diameter is ≤ 2. Protocol: O(R_max · N) messages per decision.

## 7. Limitations and Alternatives

- Unweighted majority ignores expertise in the tally. Expertise enters only through evidence. This is deliberate (§4.2).
- With exactly 2 participants, a 1–1 split yields no decision, so the status quo holds.
- **Alternative:** argumentation-based negotiation (richer reasons). Deferred.

## 8. Parameters

ε_neg (indifference margin, in reward units), R_max, deadline, L_b, T_lock and δ_clk (δ_clk measured as the maximum clock offset in the simulation or the time-synchronisation tolerance on hardware). Calibrate R_max from the distribution of rounds needed in pilots (e.g., the 95th percentile). Report the abort rate.

## 9. Validation

M-TAE (allocation efficiency, conflict rate), decision latency, abort rate. AB4: CBBA-only (no collective protocol) vs. full.
