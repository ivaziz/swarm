# Literature Review

> Scope: the 19 research areas named in the project directive. For each area: (1) what the established literature provides, (2) what this project takes from it, (3) the limitation that matters for our design. Citations use keys from [REFERENCES.md](REFERENCES.md). Statements about a paper are restricted to what its abstract or main contribution states. Where we interpret a result for our setting, the text says so explicitly.

---

## 1. Swarm Robotics

**Established.** Brambilla et al. [Brambilla2013] review swarm robotics from an engineering perspective. They propose taxonomies of design/analysis methods and of the collective behaviours studied, such as aggregation, exploration, task allocation and collective decision making. Classical swarm robotics stresses many simple robots, local interaction and robustness through redundancy.

**Relevance.** Our system has only three robots, each with comparatively rich cognition. Strictly speaking it is a *small decentralised multi-robot team with swarm-inspired principles*: no leader, local decisions, robustness to member loss. We use the term "swarm" in that sense. The supervisor report states this framing explicitly to avoid over-claiming.

**Limitation.** Many swarm results rely on large numbers and statistical averaging, so they do not transfer directly to N = 3.

## 2. Decentralised Multi-Agent Systems and Formal Models

**Established.** The Dec-POMDP is the standard model for cooperative decentralised decision making under partial observability. Finite-horizon Dec-POMDPs are NEXP-complete [Bernstein2002]. POSGs generalise Dec-POMDPs to per-agent rewards, and exact dynamic programming for POSGs exists but scales poorly [Hansen2004]. Oliehoek and Amato [Oliehoek2016] give a consolidated introduction, including communication.

**Relevance.** These results justify modelling the system *formally* as a POSG with communication actions, while *solving* it with decentralised online learning and heuristics rather than exact planning ([SYSTEM_FORMALIZATION](../mathematical_model/SYSTEM_FORMALIZATION.md)).

**Limitation.** Because of intractability, we cannot claim optimality. We claim only well-defined objectives and empirical performance.

## 3. Multi-Agent Reinforcement Learning (MARL)

**Established.** Tan [Tan1993] compared independent Q-learners with cooperative agents that share sensations, episodes, or learned policies. Cooperation could outperform independence but might learn more slowly at first. This is the closest classical precedent for our experience/policy sharing (D8). Hernandez-Leal et al. [HernandezLeal2019] survey multi-agent deep RL and discuss non-stationarity: other learning agents make the environment non-stationary from each agent's point of view. Centralised-training methods such as QMIX [Rashid2018] and MADDPG [Lowe2017] use centralised information during training and decentralised execution.

**Relevance.** (i) Independent learners are our base (D1). (ii) Tan's three forms of sharing map onto AEPS. (iii) Centralised-training methods are **comparison points only**. They assume a training-time centralised critic or mixer, which conflicts with our requirement of fully online, decentralised learning without a master (GC-2), and with GC-6 (no large networks without justification).

**Limitation.** No general convergence guarantee exists for concurrently learning independent agents (clarification CL-3).

## 4. Contextual Bandits

**Established.** LinUCB [Li2010] models expected reward as linear in a context vector and adds an upper confidence bonus. Linear Thompson sampling has a high-probability regret bound of Õ(d^{3/2}√T) [Agrawal2013]. For non-stationary (switching) rewards, discounted and sliding-window UCB match the lower bound up to logarithmic factors [Garivier2011].

**Relevance.** Strategy selection under current conditions (D7) is a natural contextual bandit. Non-stationarity arises from other learners and from mission phase, which motivates a discounted variant ([CONTEXTUAL_BANDITS](../mathematical_model/CONTEXTUAL_BANDITS.md)).

**Limitation.** Regret bounds assume stochastic rewards from a fixed (or piecewise-fixed) model. Our rewards are affected by other adapting agents, so the bounds are motivation, not guarantees.

## 5. Hierarchical / Temporally Extended RL

**Established.** The options framework [Sutton1999] extends actions to closed-loop policies that run over extended periods and connects them to semi-MDPs.

**Relevance.** It is the formal glue for our two-timescale design. The bandit selects an option-level strategy z. Within it, RL selects sequential goals.

## 6. Emergent Communication and Communication Games

**Established.** Steels [Steels1995; Steels2003] showed that populations of agents, including robots, can self-organise shared vocabularies through repeated language games (the naming game). Foerster et al. [Foerster2016] learned communication protocols with deep MARL (RIAL, DIAL). DIAL relies on centralised learning. Lazaridou and Baroni [Lazaridou2020] survey deep emergent communication (a preprint) and note open issues of interpretability and human-likeness.

**Relevance.** Our language requirements (D19–D23) ask for interpretable, versioned symbols that interoperate with a fixed core language. The naming-game family satisfies this with tabular association scores. Neural emergent communication does not fit GC-6 and is hard to audit for safety.

**Limitation.** Classic naming games study convergence in populations. With N = 3, convergence is fast, but the *usefulness* of the emerging symbols must be tied to task reward. This is a [PROPOSED] extension ([EMERGENT_COMMUNICATION](../mathematical_model/EMERGENT_COMMUNICATION.md)).

## 7. Adaptive Social Learning

**Established.** In behavioural ecology, Laland [Laland2004] distinguishes *when* strategies (when to copy) from *who* strategies (whom to copy). In machine learning, teacher–student advising under a budget [Torrey2013] shows that *when* advice is given matters. Da Silva et al. [DaSilva2017] extend advising to agents that are all still learning.

**Relevance.** D2/D8/D27–D29 ask exactly "when to learn from others / whom / what". We map Laland's when/who distinction onto (a) VoI-gated sharing and (b) trust-weighted source selection.

## 8. Behavioural Diversity

**Established.** Balch [Balch2000] introduced hierarchic social entropy, an information-theoretic measure of robot-team diversity. Bettini et al. [Bettini2025] introduced System Neural Diversity (SND), a metric for behavioural heterogeneity of learning agents, and report that it can be used to control diversity toward a target.

**Relevance.** ADR (D5) needs both a measurement and a regulation mechanism. We adopt an SND-like *policy-distance* idea applied to our discrete strategy-selection distributions ([BEHAVIORAL_DIVERSITY](../mathematical_model/BEHAVIORAL_DIVERSITY.md)).

## 9. Distributed Consensus

**Established.** Olfati-Saber et al. [OlfatiSaber2007] give the theory of consensus in networked multi-agent systems, including convergence on connected graphs. Lamport [Lamport1978] defines the happened-before relation and logical clocks.

**Relevance.** Consensus is used (i) inside CBBA for winning bids, (ii) for quorum votes on collective decisions, and (iii) causally (vector clocks) in knowledge reconciliation.

## 10. Negotiation and Task Allocation

**Established.** The Contract Net Protocol [Smith1980] defines announce–bid–award negotiation. Gerkey and Matarić [Gerkey2004] give a taxonomy of multi-robot task allocation (MRTA). CBBA [Choi2009] combines auction-based task selection with consensus on winning bids and provides conflict-free allocations under stated conditions.

**Relevance.** Proposals, counter-proposals and objections (D4) follow Contract-Net semantics. Routine allocation uses CBBA, so no auctioneer or master is needed.

## 11. Trust-Aware Information Sharing

**Established.** The Beta Reputation System [Josang2002] treats positive and negative ratings as Beta-distribution evidence. Ramchurn et al. [Ramchurn2004] survey trust in MAS, distinguishing individual-level and system-level trust.

**Relevance.** D3 requires per-source, per-context reliability that updates from evidence. Beta reputation provides a principled, bounded estimator.

## 12. Continual Learning

**Established.** Catastrophic forgetting is the loss of earlier skills when learning new ones. EWC [Kirkpatrick2017] counters it by penalising changes to important parameters. Parisi et al. [Parisi2019] review approaches: regularisation, dynamic architectures and rehearsal. Cully et al. [Cully2015] show robots adapting quickly by searching a *pre-computed repertoire* of behaviours.

**Relevance.** ASE (D9) requires restoring previous strategies. A behaviour *library* (repertoire) with snapshots avoids forgetting by construction for linear learners, and rehearsal from episodic memory covers within-strategy drift.

## 13. Adaptive Memory

**Established.** Prioritised experience replay [Schaul2016] replays transitions in proportion to TD-error magnitude.

**Relevance.** Retention and replay priorities in episodic memory (D11) use TD-error surprise as one factor. The episodic/semantic/procedural split itself is a [PROPOSED] engineering abstraction, cognitively inspired. We do not claim biological fidelity.

## 14. Distributed Knowledge Reconciliation

**Established.** CRDTs [Shapiro2011] guarantee convergence of replicas whose merge is commutative, associative and idempotent (strong eventual consistency). Vector clocks [Lamport1978] identify concurrent updates.

**Relevance.** HPSM/ADKR (D12, D13) need eventual consistency across partitions without a master. CRDTs give convergence of the *data structure*. *Semantic* conflicts, such as two robots disagreeing about a target, still need evidence-based resolution. We separate these two layers.

## 15. Collaborative SLAM

**Established.** Lajoie et al. [Lajoie2022] survey C-SLAM. They identify robustness, communication and resource management as major challenges. DOOR-SLAM [Lajoie2020] is distributed, peer-to-peer and outlier-resilient. Kimera-Multi [Tian2022] provides distributed metric-semantic SLAM. Swarm-SLAM [Lajoie2024] is a sparse, decentralised, open-source C-SLAM framework that was tested with three robots on an ad-hoc network.

**Relevance.** We need a C-SLAM backend for the ROS 2 phase (D15). Swarm-SLAM is the strongest candidate because it is decentralised, open source, designed for intermittent communication, and has a demonstrated three-robot experiment. The final choice depends on criteria in [COLLABORATIVE_SLAM](../mathematical_model/COLLABORATIVE_SLAM.md).

## 16. Multi-Robot Exploration

**Established.** Frontier-based exploration [Yamauchi1997] drives robots to the boundary between known and unknown space. Burgard et al. [Burgard2005] coordinate multiple robots by trading off target utility against travel cost and discounting the utility of targets already assigned.

**Relevance.** Frontiers form the candidate goal set for our RL. Burgard-style coordination is baseline B2.

## 17. Active Perception

**Established.** Bajcsy et al. [Bajcsy2018] revisit active perception: an agent selects sensing actions to improve its perception of the world.

**Relevance.** Choosing *which robot* goes *where* to verify a target (AMAV) is an active-perception decision. We formalise it with expected information gain.

## 18. Multi-Agent Target Verification and Sequential Testing

**Established.** Wald's SPRT [Wald1945] accepts or rejects a hypothesis as soon as the log-likelihood ratio crosses one of two thresholds set from the desired error rates.

**Relevance.** AMAV (D14) needs a principled "enough evidence" rule. SPRT gives one, and its "continue sampling" region maps naturally to VerificationPending/Unverified when the budget runs out.

**Limitation.** SPRT assumes independent observations. Repeated views from the same robot and viewpoint are correlated, so we add an independence discount ([MULTI_AGENT_VERIFICATION](../mathematical_model/MULTI_AGENT_VERIFICATION.md)).

## 19. Fault-Tolerant Robotics

**Established.** ALLIANCE [Parker1998] achieves fault-tolerant multi-robot cooperation through behaviour-based motivations (impatience, acquiescence), so tasks are taken over when a teammate fails. The φ-accrual failure detector [Hayashibara2004] outputs a continuous suspicion level that adapts to network conditions.

**Relevance.** D16 requires distinguishing communication loss from robot failure. φ-accrual handles the timing evidence. A Bayesian combination with physical evidence (last battery, motion state, distance to comms range) is [PROPOSED].

## 20. Reward Design in Multi-Agent Systems

**Established.** Difference rewards, the team utility minus the utility without agent i, are aligned with the global objective while being more sensitive to the agent's own actions [Wolpert2001; Agogino2008].

**Relevance.** This directly addresses D6's concern about "harmful competition or reward manipulation".

## 21. Multi-Objective Decision Making

**Established.** Hayes et al. [Hayes2022] give a practical guide to multi-objective RL and planning. It covers the trade-offs between scalarisation and Pareto approaches and the role of the utility function.

**Relevance.** MOAC (D24) balances five communication objectives. We start with linear scalarisation over a finite weight set, which is simple and interpretable, and acknowledge its known inability to reach non-convex Pareto regions.

## 22. Experimental Methodology for Learning Agents

**Established.** Henderson et al. [Henderson2018] show that RL results are sensitive to seeds and implementation details. Colas et al. [Colas2019] compare statistical tests for RL comparisons, including false-positive rates and power. Holm [Holm1979] gives a multiple-testing correction. Cliff [Cliff1993] defines an ordinal effect size, and Efron and Tibshirani [Efron1993] define the bootstrap.

**Relevance.** These shape our statistical protocol ([STATISTICAL_ANALYSIS](../experiments/STATISTICAL_ANALYSIS.md)).

---

## Synthesis

1. Each component we need has an established, lightweight formalism.
2. The literature treats these components **mostly in isolation**: learning *or* trust *or* language *or* C-SLAM. Integrated systems (e.g., Kimera-Multi, Swarm-SLAM) focus on perception and mapping and do not include adaptive social learning or emergent language.
3. The closest precedents for *learning-to-share* (Tan 1993; Torrey & Taylor 2013; da Silva et al. 2017) do not include trust, consensus, memory reconciliation or communication-language evolution. They are not evaluated on exploration-and-verification missions with unreliable networks.
4. This motivates the research gap in [RESEARCH_GAP.md](RESEARCH_GAP.md). The gap is about *integration and empirical study*, not new component algorithms.
