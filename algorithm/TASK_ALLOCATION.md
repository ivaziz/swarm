# Task Allocation

**Decision:** D4 (routine allocation part) · **Method:** CBBA [Choi2009] with learned bids (RL-4) · **Status:** [ESTABLISHED] algorithm, [PROPOSED] bid source.

## 1. Task Types

| Task τ | Created by | Removed when |
|---|---|---|
| Explore frontier cluster f | M03 (frontier extraction) | Frontier disappears (explored) |
| Verify hypothesis g | M21 (MAV-4) | g reaches a terminal team status |
| Assist robot j | M24 (FR-3) | Assistance complete or j recovered |
| Relay / regroup | M24 (CommLoss, VoI of reconnection) | Link restored |

Tasks are identified by deterministic ids derived from their content (e.g., the frontier centroid cell plus map version, or the hypothesis id), so different robots refer to the same task without coordination.

## 2. Bids

bid_i(τ) = Q_i(ξ, u_τ; z_{i,k}) = w_i^⊤ ψ_{i,t}(u_τ; z_{i,k})   (RL-1/RL-4), shifted to be positive by the common offset bid⁺_i(τ) = bid_i(τ) + w_max d_q + ε_b ([REINFORCEMENT_LEARNING](../mathematical_model/REINFORCEMENT_LEARNING.md) §4). The offset is the same for every robot, so bids stay comparable across robots, and it is positive because |Q_i| ≤ w_max d_q.

- Before learning, w_0 gives analytic bids (up to the common offset), using MAV-6 for verification and a Burgard-style utility-minus-cost for frontiers [Burgard2005].
- Collective constraints remove tasks (e.g., hazard flags).

## 3. CBBA Summary (L_b = 1 default)

1. **Bundle phase:** select the task with the highest bid that the robot is not currently out-bid on.
2. **Consensus phase:** exchange winning bids y, winners, and timestamps with neighbours. Apply the CBBA conflict-resolution rules (update / reset / leave) [Choi2009].
3. Repeat until stable.

**Bid freezing.** CBBA's convergence argument treats bids as fixed during an allocation round. Our bids come from a learning value function and a changing state, so each robot **freezes its bid vector at the start of an allocation round** and keeps it until the round converges or its deadline expires. Learning updates made during the round take effect in the next round. Without this rule, the cited convergence result would not apply.

**Why L_b = 1.** Under connected communication, the single-assignment variant converges to a conflict-free assignment [Choi2009]. Larger bundles require bids with a diminishing-marginal-gain property to keep CBBA's guarantees. Our learned Q-values do not guarantee that property, so L_b > 1 is an extension requiring a bid correction (OPEN Q-A2).

## 4. Interaction with Learning

- The RL target uses the reward of the *awarded and executed* goal, so learning is on-policy with respect to the coordinated behaviour.
- A robot that bids high on a task a peer wins does not execute it, and it receives no direct learning signal for that bid. That is acceptable, because its executed task produces learning signal.

## 5. Allocation Under Partition and Failure

- Each component allocates independently. Duplicate assignments after merge are resolved by CBBA rules. The loser re-bids.
- A failed robot's tasks become unassigned once its failure is DECIDEd (or after T_hold for CommLoss) and are re-auctioned.

## 6. Metrics

M-TAE: conflict rate (simultaneous duplicate pursuit), idle time, allocation latency, and redundancy ρ^red.
