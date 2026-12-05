# System Formalisation

**Decisions:** all · **Status:** [PROPOSED] formal framework built on [ESTABLISHED] models.

## 1. Purpose

Give one formal object that contains every mechanism, so that all equations in the repository refer to the same states, actions, observations and rewards.

## 2. Choice of Formalism

| Candidate | Fits? | Reason |
|---|---|---|
| Dec-POMDP [Bernstein2002; Oliehoek2016] | Partially | Requires one **shared** reward. Under D6, R_i = α_i R_i^ind + β_i R^col differs across agents whenever α_i > 0. |
| POSG [Hansen2004] | **Yes** | Per-agent rewards, partial observability, decentralised policies |
| Dec-POMDP-Com | Partially | Adds communication, but still has a shared reward |
| **Chosen: POSG with explicit communication actions and augmented agent state** | Yes | Keeps per-agent rewards (D6), explicit messages (D17), and per-agent learning state (D1) |

**Remark.** Because R_i^ind is a *difference reward*, which is aligned with R^col [Wolpert2001], the game is "nearly cooperative". Aligned here is meant per step and only for the one-step counterfactual of RW-3: holding the others' actions at step t fixed, an action that raises R_i^ind(t) also raises R^col(t) by the same amount, because the counterfactual term does not depend on i's action. It is **not** claimed for the episode-level objective Γ (SF-4), since i's action also changes what the others can do later, which RW-3 ignores ([HYBRID_REWARD_MODEL](HYBRID_REWARD_MODEL.md) §4). This per-step alignment is the formal reason we do not expect harmful competition. It is a design property, not a theorem about learning dynamics (see §7).

## 3. The Tuple

𝔊 = ⟨ 𝒩, 𝒮, {𝒜_i}, P, {R_i}, {𝒪_i}, {O_i}, 𝒢𝓇, γ ⟩

| Element | Definition |
|---|---|
| 𝒩 = {1,2,3} | Robots |
| 𝒮 | s = (s^env, s^rob, s^net): environment (occupancy, vehicles/targets with attributes), robot physical states (pose, battery, health), network state (link availabilities ℓ_ij, qualities q_ij) |
| 𝒜_i = 𝒰_i × (𝒞_i ∪ {∅}) | u ∈ 𝒰_i: goal/verification action (a waypoint from the candidate set, "verify g", "assist j", "return"). c ∈ 𝒞_i: typed message or silence. |
| P(s′ \| s, a) | Physics + target dynamics + network dynamics (range, loss, partitions) + failure processes |
| R_i | [HYBRID_REWARD_MODEL](HYBRID_REWARD_MODEL.md) |
| 𝒪_i, O_i | Local sensing (LiDAR/odometry/camera detections) **plus received messages**: o_{i,t} = (o_{i,t}^sense, {μ_{j→i}} delivered at t) |
| 𝒢𝓇 | The communication graph process G_t = (𝒩, E_t), E_t = {(i,j): ℓ_{ij,t} = 1} |
| γ | RL discount |

**Message delivery.** A message c_{j,t} addressed to i is delivered at t + d_{ji} with probability q_{ji,t}·ℓ_{ji,t}, where d_{ji} ≥ 1 is a delay. Delivery is part of P, so communication is *in* the model, not outside it.

## 4. Augmented Internal State and Policies

Each robot acts on its internal (information) state

ξ_{i,t} = (m_{i,t}, x_{i,t}, b_{i,t}^𝒢, 𝓗_i, 𝓚_i, T_i, Λ_i, Θ_i, z_{i,k}),

updated by a robot-specific *update operator*

ξ_{i,t+1} = 𝕌_i(ξ_{i,t}, a_{i,t}, o_{i,t+1}),           (SF-1)

and acts through a hierarchical policy

z_{i,k} ~ π_i^B(· | φ(ξ_{i,t_k}); θ_i)             (bandit, macro-step)
u_{i,t} ~ π_i^Q(· | ξ_{i,t}, z_{i,k}; w_i)           (RL, within macro-step)
c_{i,t} = π_i^C(ξ_{i,t})                            (communication: AKS + MOAC + protocol rules)   (SF-2)

𝕌_i is the composition of the mechanism update operators, in this fixed order within a step:

𝕌_i = 𝕌^lex ∘ 𝕌^learn ∘ 𝕌^mem ∘ 𝕌^recon ∘ 𝕌^trust ∘ 𝕌^verify ∘ 𝕌^map.          (SF-3)

The order is justified in [INTEGRATED_MODEL §3](INTEGRATED_MODEL.md). Each operator reads only (ξ_{i,t}, a_{i,t}, o_{i,t+1}) and the outputs of operators earlier in the composition. This removes circular dependencies within a step.

## 5. Communication Graph

- E_t is undirected for availability (ℓ_{ij} = ℓ_{ji}). Quality may be asymmetric.
- **Connectivity components** 𝒞𝒞_t partition 𝒩. Collective decisions are only possible inside a component of size ≥ ⌊N/2⌋+1 (quorum rule, CL-5).
- Robots estimate q̂_{ij,t} from ACK statistics with an exponentially weighted average ([COMMUNICATION_RELIABILITY](COMMUNICATION_RELIABILITY.md)).

## 6. Objective

Team objective over an episode:

Γ_e = Σ_t γ_Γ^t R^col(t),                          (SF-4)

where γ_Γ ∈ (0,1] is an *evaluation* discount (γ_Γ = 1 for finite missions). Each robot i maximises E[Σ_t γ^t R_i(t)] with its own learner. We do **not** compute a Nash equilibrium or a joint optimum: [Bernstein2002] establishes NEXP-completeness for finite-horizon Dec-POMDPs, and the POSG generalises them.

## 7. Assumptions

| ID | Assumption | Consequence if violated |
|---|---|---|
| AS-1 | Robots are cooperative, not malicious (unreliable but not Byzantine) | Trust model may be gamed (out of scope; Tier-3 question) |
| AS-2 | Clocks are loosely synchronised (bounded drift); causal order relies on vector clocks, not timestamps | Temporal conflict resolution degrades |
| AS-3 | Each robot can estimate its pose in its own frame | Without this, map and verification fail |
| AS-4 | Sensor models (detection likelihoods) can be calibrated offline in simulation | Verification LLRs would be miscalibrated |
| AS-5 | Message size is bounded and typed | Communication cost model invalid otherwise |
| AS-6 | The environment within one episode is static except for target vehicles, which may move slowly | Temporal conflicts become frequent |

## 8. Computational Cost

The POSG is a *specification*. Per-robot online cost is the sum of the mechanism costs listed in each file and summarised in [INTEGRATED_MODEL §6](INTEGRATED_MODEL.md).

## 9. Limitations

- No optimality claim. The policies are heuristic learners operating in a POSG.
- Message delivery is modelled as independent Bernoulli with delay. Correlated burst loss is handled only through the link-quality estimate.

## 10. Validation

The formalisation itself is validated by review (supervisor) and by implementing the simulator so that each tuple element corresponds to a module (Phase 1 acceptance criterion).
