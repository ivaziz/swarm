# Glossary

Terms are listed alphabetically. Symbols are defined in [NOTATION](mathematical_model/NOTATION.md). This file gives only the meanings of the words.

| Term | Definition |
|---|---|
| **Acceptance weight (ω)** | Bounded score in [0,1] with which a receiver weights an incoming information item. It is the product of source reliability, evidence quality, context compatibility and confidence. |
| **ADKR** | Adaptive Distributed Knowledge Reconciliation (D13). Detects, classifies and resolves conflicts between knowledge replicas. |
| **ADR** | Adaptive Diversity Regulation (D5). Measures and regulates behavioural diversity. |
| **AEPS** | Adaptive Experience + Policy Sharing (D8). |
| **AHM** | Adaptive Hierarchical Memory (D11). Episodic, semantic and procedural memory. |
| **AKS** | Adaptive Knowledge Sharing (D2). Decides when, what, to whom and how much to share. |
| **AKT** | Adaptive Knowledge Transfer (D28). Chooses the *granularity* of what is transferred. |
| **AMAV** | Adaptive Multi-Agent Verification (D14). |
| **Anti-entropy** | A synchronisation procedure in which replicas exchange summaries (vector clocks) and then the missing updates. |
| **ASE** | Adaptive Strategy Evolution (D9). |
| **ASI** | Adaptive Strategy Integration (D27). |
| **Beta reputation** | Trust model in which positive/negative evidence counts parameterise a Beta distribution (Jøsang & Ismail 2002). |
| **CBBA** | Consensus-Based Bundle Algorithm. Decentralised auction plus consensus task allocation (Choi, Brunet & How 2009). |
| **C-SLAM** | Collaborative Simultaneous Localisation and Mapping. |
| **Context class (κ)** | A discrete label for the kind of information (map, target evidence, strategy, …) combined with the environment context, used to condition trust. |
| **Contextual bandit** | Sequential decision problem in which, at each round, the learner sees a context, picks an arm, and observes that arm's reward only. |
| **CRDT** | Conflict-free Replicated Data Type. A replicated structure whose merge is commutative, associative and idempotent, so replicas converge (Shapiro et al. 2011). |
| **Dec-POMDP** | Decentralised POMDP. Cooperative multi-agent model with one shared reward (Bernstein et al. 2002). |
| **Difference reward** | Individual reward equal to team utility minus the team utility with the agent's contribution removed (Wolpert & Tumer 2001). |
| **EC** | Emergent Communication (D19). |
| **Episode** | One mission from deployment to termination. |
| **HACR** | Hybrid Autonomous Communication Recovery (D26). |
| **HAE** | Hybrid Adaptive Evaluation (D29). |
| **HAMP** | Hybrid Adaptive Meeting Protocol (D18). |
| **HAV** | Hybrid Adaptive Vocabulary (D22). |
| **HCA** | Hybrid Communication Adaptation (D25). |
| **HCRM** | Hybrid Communication Reliability Mechanism (D21). |
| **HLE** | Hybrid Language Evolution (D20). |
| **HPSM** | Hybrid Private + Shared Memory (D12). |
| **HSC** | Hybrid Semantic Consistency (D23). |
| **HSCV** | Hybrid Self-Correction + Collective Verification (D10). |
| **Lexicon** | A robot's mapping between symbols and meanings, with association scores and versions. |
| **LinUCB** | Linear Upper-Confidence-Bound contextual bandit (Li et al. 2010). |
| **Macro-step (k)** | Interval during which one strategy z is active. It ends on completion of the selected goal, on timeout, or on an interrupting event. |
| **Meeting** | A collective, synchronous negotiation round among all reachable robots, triggered by HAMP. |
| **MOAC** | Multi-Objective Adaptive Communication (D24). |
| **Naming game** | Agent-based language model in which agents converge on shared symbol-meaning conventions through repeated interactions (Steels 1995). |
| **Option** | Temporally extended action (Sutton, Precup & Singh 1999). Here, a strategy z executed over a macro-step. |
| **φ-accrual detector** | Failure detector that outputs a continuous suspicion level instead of a binary verdict (Hayashibara et al. 2004). |
| **POSG** | Partially Observable Stochastic Game. Like a Dec-POMDP, but each agent may have its own reward. |
| **Provenance** | Record of where an item came from and how it was derived. |
| **Quorum** | Minimum number of robots, ⌊N/2⌋+1, that must participate in a collective decision. For N = 3 the quorum is 2. |
| **Semantic drift** | Divergence of symbol meanings between robots over time. |
| **SPRT** | Sequential Probability Ratio Test (Wald 1945). |
| **Strategy (z)** | A point in the four-dimensional behavioural space: exploration strategy, risk tolerance, planning strategy, information seeking. |
| **Strategy library** | Procedural memory holding strategy/policy snapshots with performance statistics. |
| **Shared Team Knowledge Repository** | Logically shared, physically replicated store of *knowledge* items (targets, semantic facts, lexicon promotions). It is **distinct from** the shared SLAM map. |
| **Target states** | Detected → VerificationPending → {Confirmed, Rejected, Unverified}. |
| **Trial adoption** | Temporary use of a received strategy component, under a sequential test, before permanent integration. |
| **Vector clock** | A vector of per-robot counters giving a causality partial order on updates. |
| **VoI** | Value of Information. The expected improvement in decision quality from obtaining (or sending) an item. |
