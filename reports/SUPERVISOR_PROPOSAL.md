# Mathematical Design and Scientific Formulation of an Adaptive Multi-Agent Swarm Intelligence Architecture

**Graduation Project — Phase 0 Design Report for Supervisor Review**
**Date:** 18 November 2026 (revised 22 November 2026: clarification CL-10, notation consistency fixes A9–A17; revised 5 December 2026: status, and the formulas of §10, §16, §24 and §26 aligned with the mechanism files) · **Status:** MS0 recorded on 28 November 2026 ([DECISION_LOG](../DECISION_LOG.md) entry 23); the Phase 1 simulator is in progress in `code/` and MS1 is not recorded; no experimental results for the research hypotheses.

> Reading guide: each section gives the essential formulation. Full derivations, parameter tables and validation plans are in the linked repository files. All symbols are defined in [NOTATION](../mathematical_model/NOTATION.md). Status tags: [APPROVED] team decision · [ESTABLISHED] cited method · [PROPOSED] our mechanism · [HYPOTHESIS] to be tested.

---

## Abstract

We propose a decentralised architecture for a team of three identical, independently learning mobile robots that explore an unknown urban environment, build a shared map, and search for and verify vehicles under unreliable communication. The system is formalised as a partially observable stochastic game (POSG) with explicit communication actions. Each agent's internal state is augmented with private memory, trust, a lexicon and learning parameters. Each robot learns online with a factored, discounted contextual bandit over a four-dimensional behavioural strategy space, combined with linear semi-Markov reinforcement learning over goals. Learned values become bids in a consensus-based decentralised auction (CBBA). Knowledge sharing is value-of-information-gated. Received information is weighted by context-conditioned Beta-reputation trust. Transferred strategies pass a six-stage receiver-side evaluation that includes a trial with a statistical test. Collective decisions require a quorum. Shared knowledge is replicated as conflict-free replicated data types, with typed, evidence-based conflict resolution. A naming-game vocabulary evolves on top of a frozen safety-critical core language. Vehicle verification uses Wald's sequential probability ratio test with an evidence-independence discount and an explicit *Unverified* outcome. Each component is established. The contribution under study is their coherent integration and the empirical question of whether independently learning robots that share selectively, while regulating their behavioural diversity, outperform simpler decentralised baselines. We specify seven falsifiable hypotheses, six baselines, eight ablation groups and a statistical protocol. No results are claimed.

## 1. Introduction

Multi-robot search in unknown, communication-limited environments is a recurring application: post-disaster search, security patrol, and locating stolen or missing vehicles. Established methods solve parts of this problem well. Frontier-based exploration [Yamauchi1997], coordinated exploration [Burgard2005], decentralised task allocation [Choi2009] and collaborative SLAM [Lajoie2022] all address pieces of it. These systems are mostly *designed* rather than *learning*, and their cooperation rules are fixed. Our team's previous system used Ant Colony Optimisation with pheromone fields. This project deliberately starts again from first principles, without ACO ([PREDECESSOR_ACO_ASSESSMENT](../research/PREDECESSOR_ACO_ASSESSMENT.md)).

## 2. Problem Statement

Given three robots with identical initial intelligence, an unknown urban map, unreliable links and possible robot failures, design a decentralised system in which each robot:
1. learns its own behaviour online;
2. decides what knowledge to share and whom to believe;
3. reaches collective decisions without a leader;
4. verifies vehicle detections with controlled error rates;
5. keeps operating through disconnections and failures;

and evaluate scientifically whether this improves collective performance.

## 3. Research Motivation

- Fixed cooperation rules cannot adapt to changing environments and teammates.
- Unconditional sharing spreads errors and makes robots identical, which can remove useful behavioural diversity [Bettini2025].
- Learning-to-share literature [Tan1993; Torrey2013; DaSilva2017] does not address trust, persistent knowledge reconciliation, evolving communication or mission-level verification together.

## 4. Objectives

| ID | Objective |
|---|---|
| O1 | A single coherent mathematical model integrating all 29 approved mechanisms |
| O2 | A decentralised architecture (25 modules) and algorithm with explicit local/collective/event/periodic structure |
| O3 | An experimental protocol testing hypotheses H1–H7 against established baselines |
| O4 | A phased implementation plan from a Python simulator to ROS 2/Gazebo |

## 5. Related Work

Summary of [LITERATURE_REVIEW](../research/LITERATURE_REVIEW.md) and [RELATED_WORK_COMPARISON](../research/RELATED_WORK_COMPARISON.md):
- **Formal models.** Dec-POMDPs are NEXP-complete [Bernstein2002]. POSGs allow per-agent rewards [Hansen2004; Oliehoek2016].
- **Learning.** Independent vs. cooperative Q-learners [Tan1993]. Non-stationarity in MARL [HernandezLeal2019]. LinUCB [Li2010]. Linear Thompson sampling [Agrawal2013]. Discounted UCB [Garivier2011]. Options [Sutton1999].
- **Social learning.** Teacher–student advising [Torrey2013; DaSilva2017]. Social learning strategies [Laland2004].
- **Diversity.** Social entropy [Balch2000]. System Neural Diversity [Bettini2025].
- **Coordination.** Contract Net [Smith1980]. CBBA [Choi2009]. Consensus [OlfatiSaber2007]. MRTA taxonomy [Gerkey2004]. ALLIANCE [Parker1998].
- **Trust.** Beta reputation [Josang2002]. MAS trust survey [Ramchurn2004].
- **Distributed data.** Logical clocks [Lamport1978]. CRDTs [Shapiro2011]. φ-accrual failure detection [Hayashibara2004].
- **Language.** Naming games [Steels1995; Steels2003]. Deep emergent communication [Foerster2016; Lazaridou2020].
- **Mapping.** C-SLAM survey [Lajoie2022]. DOOR-SLAM [Lajoie2020]. Kimera-Multi [Tian2022]. Swarm-SLAM [Lajoie2024].
- **Verification.** SPRT [Wald1945]. Active perception [Bajcsy2018].
- **Continual learning.** EWC [Kirkpatrick2017]. Review [Parisi2019]. Behaviour repertoires [Cully2015].

## 6. Research Gap

Within the reviewed literature, no decentralised multi-robot system couples independently learning agents with selective, trust-gated, receiver-evaluated knowledge and strategy transfer and with evolving communication conventions, *and* evaluates whether this yields useful emergent diversity and improved team performance in an exploration-and-verification mission under unreliable communication ([RESEARCH_GAP](../research/RESEARCH_GAP.md)). We claim no component-level novelty ([NOVELTY_ANALYSIS](../research/NOVELTY_ANALYSIS.md)).

## 7. System Overview

Each robot runs an identical stack of 25 modules in five layers: perception and mapping, individual intelligence, social intelligence, communication, and action, plus operations ([SYSTEM_ARCHITECTURE](../architecture/SYSTEM_ARCHITECTURE.md)). There are two *separate* shared stores: the C-SLAM map and the knowledge repository. Learning state, memory, trust and private vocabulary never leave a robot except as proposals that a receiver evaluates.

## 8. Three-Robot Formalisation

POSG with communication ([SYSTEM_FORMALIZATION](../mathematical_model/SYSTEM_FORMALIZATION.md)):

𝔊 = ⟨𝒩 = {1,2,3}, 𝒮, {𝒜_i = 𝒰_i × (𝒞_i ∪ {∅})}, P, {R_i}, {𝒪_i}, {O_i}, G_t, γ⟩.

Messages are delivered with probability q_ij·ℓ_ij after a delay, inside P. Each robot acts on an augmented internal state ξ_i = (m_i, x_i, b_i^𝒢, 𝓗_i, 𝓚_i, T_i, Λ_i, Θ_i, z_i), updated by a fixed composition

𝕌_i = 𝕌^lex ∘ 𝕌^learn ∘ 𝕌^mem ∘ 𝕌^recon ∘ 𝕌^trust ∘ 𝕌^verify ∘ 𝕌^map,

which makes each step acyclic. A POSG is used instead of a Dec-POMDP because rewards differ per agent whenever α_i > 0. Because the individual term is a difference reward, the game is nearly cooperative: individual and team objectives are aligned. Exact solution is intractable [Bernstein2002], so we use decentralised online learners and claim no optimality.

## 9. Independent Intelligence

ξ_{i,0} = ξ_0 except for the identity, start pose and random seed (II-1). Invariants: each robot's parameters, private memory and replica are written only by that robot. Behavioural differences arise from different experiences and seeds. A control condition (identical seeds and poses, no communication) must show near-zero diversity ([INDEPENDENT_INTELLIGENCE](../mathematical_model/INDEPENDENT_INTELLIGENCE.md)).

## 10. Adaptive Behavioural Diversity

Each robot's strategy-selection profile p_i^d over each of the four dimensions (exploration, risk, planning, information seeking) is computed over a window. Team diversity is

D_k = ¼ Σ_d mean_{i<j} JS(p_i^d ‖ p_j^d) ∈ [0, ln 2].

A performance-coupled target D*_k (finite-difference extremum seeking on the team reward rate, BD-3) and a bounded feedback law η_{i,k+1} = [η_{i,k} + κ_D · ŝ_{η,i,k} · (D*_k − D̂_{i,k})]_{η_min}^{η_max} (BD-4) on each robot's bandit exploration coefficient regulate diversity. The sign ŝ_{η,i,k} of ∂D̂/∂η is estimated online after a probing step, not assumed [HYPOTHESIS]. A diversity gate (BD-5) prevents strategy adoption from collapsing the team into identical policies ([BEHAVIORAL_DIVERSITY](../mathematical_model/BEHAVIORAL_DIVERSITY.md)).

## 11. Hybrid Reward

R_i = α_i R_i^ind + (1 − α_i) R^col [APPROVED form].
- R^col is an event-based team reward (new coverage, confirmations, correct rejections, false positives, energy, time), with priority-ordered weights normalised from pilot data.
- R_i^ind is a difference reward with a closed form: credit only for cells *uniquely* observed and for verification evidence that was *pivotal*. Racing a teammate earns nothing [Wolpert2001; Agogino2008].
- α_i = α_max − (α_max − α_min) ρ̂^red is a bounded rule of measured redundancy. It is *not* learned, which prevents reward manipulation (CL-4) ([HYBRID_REWARD_MODEL](../mathematical_model/HYBRID_REWARD_MODEL.md)).

## 12. Learning Architecture

- **Contextual bandit (macro-steps):** four factored sub-bandits with discounted LinUCB (CB-1 … CB-4). The macro-step reward is a *rate*, to avoid bias toward long macro-steps.
- **RL (goals):** linear value Q_i(ξ, u; z) = w_i^⊤ψ(u; z) learned by semi-MDP SARSA with clipped weights. The strategy z enters through the features.
- **Coupling:** Q-values are CBBA bids, frozen per allocation round, so learning shapes coordination while CBBA keeps allocation conflict-free [Choi2009].

Details: [HYBRID_LEARNING_MODEL](../mathematical_model/HYBRID_LEARNING_MODEL.md).

## 13. Adaptive Knowledge Sharing

VoI_ij(x) = κ_type rel_j(x) Δ_j(x). The robot sends the set that maximises Σ(VoI − λ_c cost) under budget B (a knapsack, solved greedily). κ_type is learned from receivers' usefulness feedback carried in ACKs. Robots query peers only when their own uncertainty is high enough to justify the cost, at a threshold set by the information-seeking level ([ADAPTIVE_KNOWLEDGE_SHARING](../mathematical_model/ADAPTIVE_KNOWLEDGE_SHARING.md)).

## 14. Adaptive Trust

T_ij^κ = (r+1)/(r+s+2), per peer and information class [Josang2002], updated with forgetting from later checks. The acceptance weight is

ω = T · Q^ev · C^ctx · conf ∈ [0,1],

the product of the four approved factors. Probabilistic evidence contributes ω·ρ^ind·LLR inside a recomputation over unique evidence ids, which prevents rumour amplification ([ADAPTIVE_TRUST](../mathematical_model/ADAPTIVE_TRUST.md)).

## 15. Distributed Negotiation

Routine allocation uses CBBA. Collective decisions follow PROPOSE → evidence → ACCEPT / COUNTER / OBJECT (safety objections veto) → at most R_max rounds → vote. A decision passes iff the participants form a quorum (⌊N/2⌋+1 = 2) and a majority votes YES, with no safety veto (NC-1). The DECIDE message carries the vote list. Trust enters evidence evaluation, *not* the tally, so all robots compute the same outcome. Quorum intersection prevents contradictory decisions under partition ([NEGOTIATION_AND_CONSENSUS](../mathematical_model/NEGOTIATION_AND_CONSENSUS.md)).

## 16. Adaptive Meeting Protocol

A robot requests a meeting iff a fixed safety trigger holds (failure, emergency, safety conflict, critical battery, long partition healed), or iff ΔÛ_meet − C_meet > 0 and t − t_last_meet > T_cool (MP-3), where ΔÛ_meet = σ(ω_m^⊤ f_{i,t}) · V̄_change · W_post · N_reach is the expected benefit as a total amount of reward (MP-1) and C_meet is the meeting cost (MP-2). ω_m is learned across episodes by logistic regression, with exploration meetings to reduce selection bias ([ADAPTIVE_MEETING_PROTOCOL](../mathematical_model/ADAPTIVE_MEETING_PROTOCOL.md)).

## 17. Hierarchical Memory

- Episodic memory: bounded, with a rank-based retention priority mixing surprise, recency, use and context rarity (MM-1). Rarity protects against forgetting.
- Semantic memory: Beta counts of region-class target priors, a strategy–context performance table, and relation triples.
- Procedural memory: the strategy library. Evicted episodes are compressed into semantic statistics ([MEMORY_MODEL](../mathematical_model/MEMORY_MODEL.md)).

## 18. Private and Shared Knowledge

The Shared Team Knowledge Repository is logically shared but physically replicated per robot as per-key CRDTs (G-Sets of immutable evidence and decisions; single-writer registers only for a robot's own status) [Shapiro2011]. **Evidence is shared; beliefs are derived privately.** During disconnection robots keep acting. On reconnection, vector-clock anti-entropy, CRDT merge and typed conflict resolution run, covering six conflict classes with no universal last-writer-wins rule ([PRIVATE_SHARED_KNOWLEDGE](../mathematical_model/PRIVATE_SHARED_KNOWLEDGE.md), [KNOWLEDGE_RECONCILIATION](../mathematical_model/KNOWLEDGE_RECONCILIATION.md)).

## 19. Emergent Communication

A naming game [Steels1995] runs over a discrete meaning space: place references, situation codes, attribute bundles and message templates. A robot invents a short word when the expected byte saving f(z)(L(z) − L_w) exceeds a threshold. It introduces the word with the full core-language encoding, which grounds the meaning unambiguously. Associations follow the lateral-inhibition update EC-3, with scores in [0,1]. Safety-critical message types are never compressed ([EMERGENT_COMMUNICATION](../mathematical_model/EMERGENT_COMMUNICATION.md)).

## 20. Language Evolution

The language consists of a shared core (versioned, changed only by quorum decision, with a frozen safety subset), private vocabularies, and learned foreign words. A word is promoted when ≥ 2 robots speak it successfully and the lower Beta-posterior bound of its success rate exceeds θ_prom (VM-2). Modification follows map changes. Retired words remain decodable ([LANGUAGE_EVOLUTION](../mathematical_model/LANGUAGE_EVOLUTION.md), [VOCABULARY_MANAGEMENT](../mathematical_model/VOCABULARY_MANAGEMENT.md)).

## 21. Communication Reliability

ACK with retransmission and a link-quality EWMA (CR-1). Interpretation confidence c^int = P(ẑ | w, ctx) · version match · plausibility (CR-2). Adaptive echo verification with probability 1 for critical messages, otherwise κ_v(1 − c^int), suppressed on poor links (CR-3) ([COMMUNICATION_RELIABILITY](../mathematical_model/COMMUNICATION_RELIABILITY.md)).

## 22. Semantic Consistency

The drift measure is Δ^sem = the fraction of shared words decoded differently by different robots (SC-1). Robots estimate it from exchanged lexicon digests. Digest-synchronisation probability rises with estimated drift and decode failures (SC-2). Messages carry versions, so historical meanings are preserved ([SEMANTIC_CONSISTENCY](../mathematical_model/SEMANTIC_CONSISTENCY.md)). Multi-objective adaptation chooses communication profiles by a UCB rule over scalarised objectives (efficiency, accuracy, cooperation, cost, decision improvement), with condition-dependent weights. Proven improvements can be adopted team-wide by quorum ([MULTI_OBJECTIVE_COMMUNICATION](../mathematical_model/MULTI_OBJECTIVE_COMMUNICATION.md)).

## 23. Strategy Integration and Knowledge Transfer

- **Transfer granularity** (raw experience / extracted knowledge / whole strategy / policy component) is chosen by expected receiver usefulness Ĝ·app minus cost (KT-1, KT-2).
- **Receivers apply six gates:** context compatibility, source reliability, risk, offline gain on their own replay data (SI-1), diversity, and an online trial with a one-sided Welch test (SI-2). The outcome is adopt, integrate a component, blend, reject, or archive.
- **Strategy evolution** uses a snapshot library with Page–Hinkley change detection, replacement, probation and restore. This mitigates catastrophic forgetting together with rarity-aware rehearsal. An EWC-style penalty [Kirkpatrick2017] is an extension whose benefit for linear learners is a hypothesis.

Details: [KNOWLEDGE_TRANSFER](../mathematical_model/KNOWLEDGE_TRANSFER.md), [ADAPTIVE_STRATEGY_INTEGRATION](../mathematical_model/ADAPTIVE_STRATEGY_INTEGRATION.md), [STRATEGY_EVOLUTION](../mathematical_model/STRATEGY_EVOLUTION.md).

## 24. Multi-Agent Verification

- **Belief:** λ_{i,g} = λ_0(g) + Σ_{e∈E_g \ retracted} ω_{i,e} · ρ_e^ind · LLR_e (MAV-1). Stage LLRs from the perception pipeline are calibrated on held-out data. ρ_e^ind = 1 for the first evidence from its (robot, viewpoint-bin) cluster and ρ_c otherwise, so repeated evidence from the same robot and viewpoint is discounted (MAV-2b). The thresholds below are compared with the evidence statistic Λ_{i,g} = λ_{i,g} − λ_0(g) (MAV-7), never with λ_{i,g}.
- **SPRT thresholds:** A^SPRT = ln((1 − β^rob)/α^rob), B^SPRT = ln(β^rob/(1 − α^rob)) [Wald1945], with the per-robot Bonferroni shares α^rob = α_err/N and β^rob = β_err/N, so that the team-level bound meets the requirement (MAV-3) [PROPOSED].
- **States:** Detected → VerificationPending → {Confirmed, Rejected, Unverified}. Unverified means the budget was exhausted or the target was inaccessible, and it is *not* Rejected.
- **Verifier selection:** V_j = κ_EIG ρ^ind EIG_j − λ_d d_j − λ_r risk_j, subject to accessibility and battery, with a closed-form binary-sensor EIG that depends on each robot's sensor model. These values are the initial RL weights for verification bids, so analytic and learned behaviour are one mechanism.
- **Team status** requires a quorum decision.

Details: [MULTI_AGENT_VERIFICATION](../mathematical_model/MULTI_AGENT_VERIFICATION.md).

## 25. Collaborative SLAM Integration

The map and the knowledge stores are separate. Local frames are anchored by a known deployment area and refined by inter-robot loop closures. The pose graph is optimised by robust least squares (CS-1) inside the chosen framework. The fused occupancy map is built from per-robot submaps, which avoids double counting (CS-2). Spatial knowledge is anchored to pose nodes, so positions re-derive consistently after loop closures (CS-3). The simulation uses a C-SLAM emulator behind `IMapProvider`. For ROS 2, Swarm-SLAM [Lajoie2024] is the preferred candidate, subject to criteria to be verified with the SLAM sub-team ([COLLABORATIVE_SLAM](../mathematical_model/COLLABORATIVE_SLAM.md)).

## 26. Failure Recovery

The φ-accrual suspicion φ_{ij}(t) = −log₁₀ SF_{ij}(t − t_{ij}^last), with SF = 1 − F, F the CDF of N(μ_h, σ̃_h²) and σ̃_h = max(σ_h, σ_min), evaluated in the log domain (FR-1) [Hayashibara2004], is combined with corroborating evidence (last battery and health, predicted out-of-range probability, relay reports, known dead zones) in a naive-Bayes posterior P(H_fail | ev), calibrated by fault injection. Under CommLoss, unstarted tasks are re-auctioned after T_hold. Under Failed, the robot notifies the team, triggers a fixed meeting, records a quorum decision, re-auctions tasks, and assists iff U_assist = P_rec · V_rec − λ_d · d_i(j) − λ_r · risk_i(j) > 0, the battery is feasible and there is no safety objection (FR-3) ([FAILURE_RECOVERY](../mathematical_model/FAILURE_RECOVERY.md)).

## 27. Integrated Mathematical Model

[INTEGRATED_MODEL](../mathematical_model/INTEGRATED_MODEL.md) provides:
- the coupled per-step update table;
- the justification of the update order;
- six cross-step feedback loops (trust–sharing, diversity–learning, reward–redundancy, transfer–diversity, meetings–disagreement, language–reliability), each passing through a bounded quantity and monitored, with no stability claimed;
- consistency checks (normalisation, bounds, units, single writer, no master, no pheromone-like field, no universal LWW);
- the per-robot computational budget (all polynomial, dominated by ray-casting);
- a simplification register.

A full equation catalogue is in [MATHEMATICAL_MODEL_REPORT](MATHEMATICAL_MODEL_REPORT.md).

## 28. Main Algorithm

Initialisation (ALG-0) is followed by a per-step loop (ALG-1):
1. receive and process messages;
2. perceive and update the map;
3. verify;
4. update trust;
5. reconcile;
6. compute the reward;
7. update memory;
8. learn and select a goal on completion (RL bids → CBBA);
9. end the macro-step (bandit update, diversity, change detection);
10. failure check;
11. meeting check;
12. heartbeat;
13. communication window;
14. lexicon maintenance.

Every operation is classified as local, collective, asynchronous, event-triggered or periodic ([MAIN_ALGORITHM](../algorithm/MAIN_ALGORITHM.md), [PSEUDOCODE](../algorithm/PSEUDOCODE.md)).

## 29. System Architecture

The architecture has 25 modules (M01–M25), each with responsibilities, I/O, state, mathematical dependencies, communication needs and failure conditions ([MODULE_SPECIFICATIONS](../architecture/MODULE_SPECIFICATIONS.md)). Three channels carry traffic: map, knowledge and control. The monitoring module is isolated from decision making ([COMMUNICATION_ARCHITECTURE](../architecture/COMMUNICATION_ARCHITECTURE.md), [DATA_FLOW](../architecture/DATA_FLOW.md), [ROBOT_INTERACTION](../architecture/ROBOT_INTERACTION.md)).

## 30. Experimental Validation Plan

- **Hypotheses H1–H7:** learning benefit, useful diversity, trust-gated sharing, adaptive meetings, emergent vocabulary, verification, graceful degradation.
- **Baselines B1–B6:** greedy frontiers, Burgard coordination, CBBA without learning, independent learners, the predecessor ACO system (conditional), unconditional sharing.
- **Ablations AB1–AB8**, including a reward-hacking probe and 2×2 interaction designs.
- **Focused studies:** fault injection and forgetting.
- **Design:** procedurally generated maps with disjoint train/validation/test sets; ≥ 30 seeds per cell from a power analysis; equal tuning budgets for all variants.
- **Statistics:** Welch / Mann–Whitney / Wilcoxon tests, Holm correction, bootstrap confidence intervals, Cliff's δ, Kaplan–Meier for detection times, non-inferiority margins fixed in advance, and pre-registration.

Details: [experiments/](../experiments/EXPERIMENTAL_DESIGN.md).

## 31. Expected Contributions (conditional on results)

C1, a coherent formal integration of the 29 mechanisms. C2, evidence about diversity-preserving social learning. C3, robustness of receiver-evaluated, trust-gated transfer to unreliable peers. C4, a safety-partitioned emergent vocabulary. C5, a reproducible benchmark protocol. C2–C4 are claimed only if the corresponding hypotheses are supported.

## 32. Limitations

- No convergence or optimality guarantees for the coupled learners (CL-3).
- Three robots is small for "swarm" claims. The framing is a decentralised team with swarm-inspired principles.
- The emergent "language" is a compression code over a fixed meaning space, not open-ended language.
- Results are primarily simulation-based. The ROS 2/Gazebo replication is reduced, and sim-to-real is untested.
- Non-Byzantine assumption: unreliable peers are handled, malicious ones are not.
- Naive-Bayes and independence assumptions (perception stages, failure evidence) are mitigated by calibration but not eliminated.
- Several mechanisms rely on proxies (VoI, meeting benefit, usefulness feedback).

## 33. Unresolved Research Questions

Tier 1 (before approval): approval of clarifications CL-1 … CL-13; the minimal-viable-first scope; the reward-priority ordering; the verification error targets; the swarm framing; the scope of emergent language; and acceptance of empirical-only claims. Tiers 2 and 3 are listed in [OPEN_RESEARCH_QUESTIONS](../project_management/OPEN_RESEARCH_QUESTIONS.md).

## 34. Supervisor Approval Requirements

Approval of the items in [DESIGN_REVIEW_CHECKLIST](DESIGN_REVIEW_CHECKLIST.md), in particular CL-1 … CL-13 and Tier-1 items T1-1 … T1-7. *Update 2026-12-05:* MS0 was recorded on the supervisor's global approval ([DECISION_LOG](../DECISION_LOG.md) entry 23), and by owner decision D1 (entry 27) the signed checklist is not required for MS0. CL-1 … CL-13 and T1-1 … T1-7 remain open; T1-3 is needed before Phase 4 and T1-4 before Phase 8.

## 35. Implementation Feasibility

The roadmap has Phases 0–11 with acceptance criteria, minimal-viable-first module versions, a walking skeleton by Phase 5, explicit cut lines, and a ≈ 38–40-week plan after approval for two parallel sub-teams ([IMPLEMENTATION_ROADMAP](../implementation/IMPLEMENTATION_ROADMAP.md), [MASTER_TIMELINE](../project_management/MASTER_TIMELINE.md)). All learners are linear or tabular, and no deep-learning framework is required.

## 36. Conclusion

The design turns an ambitious set of 29 approved requirements into one consistent, decentralised, computationally modest model built from established components. Each component has explicit equations, bounds, calibration procedures and a validation experiment. Its scientific value depends on experiments not yet run. The design is ready for supervisor evaluation, and implementation will begin only after approval.

## 37. Verified References

The full list, with DOIs and verification status, is in [research/REFERENCES.md](../research/REFERENCES.md). Keys cited in this report:

Agogino2008 · Agrawal2013 · Bajcsy2018 · Balch2000 · Bernstein2002 · Bettini2025 · Burgard2005 · Choi2009 · Cully2015 · DaSilva2017 · Foerster2016 · Garivier2011 · Gerkey2004 · Hansen2004 · Hayashibara2004 · HernandezLeal2019 · Josang2002 · Kirkpatrick2017 · Lajoie2020 · Lajoie2022 · Lajoie2024 · Laland2004 · Lamport1978 · Lazaridou2020 · Li2010 · Oliehoek2016 · OlfatiSaber2007 · Parisi2019 · Parker1998 · Ramchurn2004 · Shapiro2011 · Smith1980 · Steels1995 · Steels2003 · Sutton1999 · Tan1993 · Tian2022 · Torrey2013 · Wald1945 · Wolpert2001 · Yamauchi1997

Statistical-method references used in §30: Colas2019 · Cliff1993 · Efron1993 · Henderson2018 · Holm1979.
