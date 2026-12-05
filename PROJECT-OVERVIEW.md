# Project Overview: Adaptive Autonomous Swarm Intelligence System

**What this file is.** One unified explanation of the whole repository at `~/Desktop/swarm/`: the design documentation (Phase 0) and the Phase 1 Python code in `code/`. It was written on 2026-11-29 after reading every file in the project, including the three Portable Document Format (PDF) files, whose text was extracted the same day (the list of files read and excluded is in [Appendix A](#appendix-a-files-read-and-excluded)). It does not replace any project file. Where it states a fact, the fact comes from a named file. Where it infers something, the text says **(inference)**. Where something is not in the project, the text says **not found in the project**.

**Writing conventions.**
- Every abbreviation is spelled out at its first use, and all of them are collected in [§4](#4-abbreviations-and-code-names).
- One exception: the predecessor project's coordination method is always written in full as "Ant Colony Optimization". The project's own checker (`tools/doccheck.py` (documentation checker)) rejects the short form and some related words in any file outside a reviewed allow-list, and this file is not on that list.
- Equations are written in the same Unicode notation the project uses (for example α, Λ, ∑). Every symbol is explained where the equation appears.
- File references are relative to the project root, for example `code/src/swarmsim/channel.py` (swarm simulator, the Phase 1 Python package).

## Table of Contents

- [Glossary](#glossary)
1. [What This Project Is](#1-what-this-project-is)
2. [How It Is Put Together](#2-how-it-is-put-together)
3. [Mathematical and Computational Models](#3-mathematical-and-computational-models)
4. [Abbreviations and Code Names](#4-abbreviations-and-code-names)
5. [Intended Versus Actual Behaviour](#5-intended-versus-actual-behaviour)
6. [Data](#6-data)
7. [Screens and Flows](#7-screens-and-flows)
8. [Current State](#8-current-state)
9. [Risks, Assumptions and Open Questions](#9-risks-assumptions-and-open-questions)
- [Appendix A. Files Read and Excluded](#appendix-a-files-read-and-excluded)

---

## Glossary

Every short form, code name, model identifier, task and constraint identifier, metric name, unit and abbreviated file, field or function name used in this document, with its full meaning. Codes that exist only in this project are explained in words; where a code stands for nothing, the table says it is a label, not an acronym. In the text, each one is also written in full at its first use, with the short form in brackets after it.

| Short form | Full meaning |
|---|---|
| % | percent |
| `.DS_Store` | Desktop Services Store, macOS folder metadata |
| `.pyc` | Python compiled bytecode file |
| `__init__.py` | Python package initialiser |
| `__pycache__` | Python bytecode cache folder |
| A18 | audit round 1 of the mathematical verification, 44 findings numbered #1 to #44 |
| A19 | audit round 2 of the mathematical verification, 17 findings numbered #1 to #17 |
| `A_SPRT` | upper threshold of the sequential test |
| AB1 | ablation group 1, learning and reward |
| AB2 | ablation group 2, sharing and transfer |
| AB3 | ablation group 3, trust |
| AB3-c | ablation group 3, variant c (geometric mean of the trust factors) |
| AB4 | ablation group 4, negotiation and meetings |
| AB5 | ablation group 5, diversity regulation |
| AB6 | ablation group 6, language |
| AB7 | ablation group 7, memory and knowledge |
| AB8 | ablation group 8, verification |
| ACK | acknowledgement |
| ADKR | Adaptive Distributed Knowledge Reconciliation, mechanism of decision 13 |
| ADR | Adaptive Diversity Regulation, mechanism of decision 5 |
| AEPS | Adaptive Experience and Policy Sharing, mechanism of decision 8 |
| AHM | Adaptive Hierarchical Memory, mechanism of decision 11 |
| AHP | Analytic Hierarchy Process |
| AI | artificial intelligence |
| AKS | Adaptive Knowledge Sharing, mechanism of decision 2 |
| AKT | Adaptive Knowledge Transfer, mechanism of decision 28 |
| ALG-0 | pseudocode procedure 0, initialisation |
| ALG-1 | pseudocode procedure 1, the main control loop |
| `alpha_err` | team false-confirmation requirement |
| `alpha_rob` | per-robot false-confirmation share |
| AMAV | Adaptive Multi-Agent Verification, mechanism of decision 14 |
| ANOVA | analysis of variance |
| API | application programming interface |
| `API_SIGNATURES.md` | listing of application-programming-interface signatures |
| argmax | the argument that maximises |
| AS-1 | system assumption 1, robots are cooperative and not malicious |
| AS-6 | system assumption 6, the environment is static within an episode except slowly moving targets |
| ASE | Adaptive Strategy Evolution, mechanism of decision 9 |
| ASI | Adaptive Strategy Integration, mechanism of decision 27 |
| atan2 | two-argument arctangent |
| B1 | baseline 1, independent greedy frontier exploration |
| `b1.py` | baseline 1 controller module |
| `B1Controller` | baseline 1 controller class |
| B2 | baseline 2, coordinated frontier exploration |
| B2–B6 | baselines 2 to 6 |
| B3 | baseline 3, auction allocation with hand-designed bids |
| B4 | baseline 4, independent learners without sharing |
| B5 | baseline 5, the predecessor Ant Colony Optimization system (conditional) |
| B6 | baseline 6, unconditional-sharing learners |
| `B_SPRT` | lower threshold of the sequential test |
| BCa | bias-corrected and accelerated (bootstrap) |
| BD-1 | Behavioural Diversity equation 1 (an equation label of this project) |
| BD-2 | Behavioural Diversity equation 2 (an equation label of this project) |
| BD-3 | Behavioural Diversity equation 3 (an equation label of this project) |
| BD-4 | Behavioural Diversity equation 4 (an equation label of this project) |
| BD-5 | Behavioural Diversity equation 5 (an equation label of this project) |
| BD-n | Behavioural Diversity equation n (label prefix) |
| `beta_err` | team false-rejection requirement |
| `beta_rob` | per-robot false-rejection share |
| Beta⁻¹ | inverse of the Beta cumulative distribution function (quantile) |
| BFS | breadth-first search |
| BLAS | Basic Linear Algebra Subprograms |
| C-SLAM | collaborative simultaneous localisation and mapping |
| C0 | control condition 0, the symmetry check (identical seeds and start poses, no communication) |
| C1 | robotics-contract source 1 |
| C5 | robotics-contract source 5 |
| `c_LLR` | calibration factor of the log-likelihood ratio |
| c_LLR | calibration factor of the log-likelihood ratio |
| CAL-CLLR-1 | calibration procedure 1 of the log-likelihood-ratio factor |
| `CAL-CLLR-1@pilot` | calibration-factor procedure 1 run on the pilot data partition |
| CAL-PSTAGE-1 | calibration procedure 1 of the stage-score model |
| `CAL-PSTAGE-1@calibration` | stage-score calibration procedure 1 run on the calibration data partition |
| `cam_fov` | camera field of view |
| `cam_range` | camera range |
| CB-1 | Contextual Bandits equation 1 (an equation label of this project) |
| CB-1 … CB-3 | Contextual Bandits equations 1 to 3 |
| CB-2 | Contextual Bandits equation 2 (an equation label of this project) |
| CB-3 | Contextual Bandits equation 3 (an equation label of this project) |
| CB-4 | Contextual Bandits equation 4 (an equation label of this project) |
| CB-n | Contextual Bandits equation n (label prefix) |
| CBBA | Consensus-Based Bundle Algorithm |
| CI | continuous integration |
| `ci.yml` | continuous-integration workflow file in YAML ("YAML Ain't Markup Language") |
| CL-1 | clarification 1, frozen safety vocabulary |
| CL-1 … CL-13 | clarifications 1 to 13 |
| CL-1 … CL-9 | clarifications 1 to 9 |
| CL-10 | clarification 10, documentation tooling is not system code |
| CL-10 … CL-13 | clarifications 10 to 13 |
| CL-11 | clarification 11, equation corrections from the mathematical verification |
| CL-12 | clarification 12, reward-weight derivation |
| CL-13 | clarification 13, error-rate design |
| CL-2 | clarification 2, replicated shared repository |
| CL-3 | clarification 3, no convergence claims |
| CL-4 | clarification 4, rule-based reward weight |
| CL-5 | clarification 5, quorum of two of three robots |
| CL-6 | clarification 6, heuristic priors for rare-event learners |
| CL-7 | clarification 7, eight grouped ablations |
| CL-8 | clarification 8, symmetry breaking by seeds and experience |
| CL-9 | clarification 9, factored strategy bandit |
| CL-n | a clarification with number n |
| CLAUDE | Claude, the artificial-intelligence assistant whose instruction file is CLAUDE.md |
| `CLAUDE.md` | instruction file for Claude, the artificial-intelligence assistant |
| clip | limit a value to an interval |
| `config_hash` | configuration hash |
| `conftest.py` | shared pytest configuration and fixtures |
| CP | Clopper–Pearson exact binomial interval |
| `cpython-311` | CPython (the reference Python implementation) version 3.11 |
| CR-1 | Communication Reliability equation 1 (an equation label of this project) |
| CR-2 | Communication Reliability equation 2 (an equation label of this project) |
| CR-3 | Communication Reliability equation 3 (an equation label of this project) |
| CR-n | Communication Reliability equation n (label prefix) |
| CRDT | Conflict-free Replicated Data Type |
| CS-1 | Collaborative Mapping equation 1 (an equation label of this project) |
| CS-1 … CS-3 | Collaborative Mapping equations 1 to 3 |
| CS-2 | Collaborative Mapping equation 2 (an equation label of this project) |
| CS-3 | Collaborative Mapping equation 3 (an equation label of this project) |
| CS-n | Collaborative Mapping equation n (label prefix) |
| CTDE | centralised training with decentralised execution |
| D-1 | day-one checklist step 1 of the phase-readiness plan (record milestone 0); in the quality-assurance report, D-1 … D-3 are disclosed deviations |
| D-9 | day-one checklist step 9 of the phase-readiness plan (tests written before the code) |
| D1 | approved design decision 1, identical architecture and independent learning |
| D10 | approved design decision 10, Hybrid Self-Correction and Collective Verification |
| D11 | approved design decision 11, Adaptive Hierarchical Memory |
| D12 | approved design decision 12, Hybrid Private and Shared Memory |
| D13 | approved design decision 13, Adaptive Distributed Knowledge Reconciliation |
| D14 | approved design decision 14, Adaptive Multi-Agent Verification |
| D15 | approved design decision 15, Hybrid Collaborative Mapping |
| D16 | approved design decision 16, hybrid failure recovery |
| D17 | approved design decision 17, structured intelligent communication |
| D18 | approved design decision 18, Hybrid Adaptive Meeting Protocol |
| D19 | approved design decision 19, Emergent Communication |
| D1–D29 | the approved design decisions 1 to 29 |
| D2 | approved design decision 2, Adaptive Knowledge Sharing |
| D20 | approved design decision 20, Hybrid Language Evolution |
| D21 | approved design decision 21, Hybrid Communication Reliability |
| D22 | approved design decision 22, Hybrid Adaptive Vocabulary |
| D23 | approved design decision 23, Hybrid Semantic Consistency |
| D24 | approved design decision 24, Multi-Objective Adaptive Communication |
| D25 | approved design decision 25, Hybrid Communication Adaptation |
| D26 | approved design decision 26, Hybrid Autonomous Communication Recovery |
| D27 | approved design decision 27, Adaptive Strategy Integration |
| D28 | approved design decision 28, Adaptive Knowledge Transfer |
| D29 | approved design decision 29, Hybrid Adaptive Evaluation |
| D3 | approved design decision 3, Adaptive Trust |
| D4 | approved design decision 4, hybrid negotiation and distributed consensus |
| D5 | approved design decision 5, Adaptive Diversity Regulation |
| D6 | approved design decision 6, individual plus collective reward |
| D7 | approved design decision 7, hybrid reinforcement learning and contextual bandits |
| D8 | approved design decision 8, Adaptive Experience and Policy Sharing |
| D9 | approved design decision 9, Adaptive Strategy Evolution |
| `D_eff` | design effect |
| DDA | digital differential analyser |
| DDS | Data Distribution Service |
| Dec-POMDP | decentralised partially observable Markov decision process |
| `DECISION_LOG-1` | decision-log entry 1 |
| `DECISION_LOG-25` | decision-log entry 25 |
| `det_index` | detection index |
| `dist` | distance increment |
| `doccheck.py` | documentation checker |
| dt | step length |
| E1 | Phase 1 defect 1, message to a dead receiver recorded as delivered |
| E10 | Phase 1 defect 10, missing bytes per channel |
| E11 | Phase 1 defect 11, ad hoc test tolerances |
| E12 | Phase 1 defect 12, simulator symbols missing from the notation |
| E13 | Phase 1 defect 13, map adapter never cleared occupied cells |
| E14 | Phase 1 defect 14, calibration shared a run random stream |
| E15 | Phase 1 defect 15, controllers received the whole configuration |
| E16 | Phase 1 defect 16, energy used the chord instead of the arc length |
| E17 | Phase 1 defect 17, stale calibration factor in a document |
| E1–E17 | Phase 1 defects 1 to 17 |
| E2 | Phase 1 defect 2, controllers received the true map |
| E3 | Phase 1 defect 3, fault injection without validation |
| E4 | Phase 1 defect 4, last street band exceeded its bound |
| E5 | Phase 1 defect 5, misspelt configuration entries accepted |
| E6 | Phase 1 defect 6, turn energy used the wrapped heading change |
| E7 | Phase 1 defect 7, motion cancellation near zero turn rate |
| E8 | Phase 1 defect 8, wrong status count and outdated security texts |
| E9 | Phase 1 defect 9, untyped message payloads |
| `e_idle` | energy per second |
| `e_move` | energy per metre moved |
| `e_mv` | energy per metre moved (notation-file spelling) |
| `e_turn` | energy per radian turned |
| EC | Emergent Communication, mechanism of decision 19 (also the prefix of its equation labels) |
| EC-1 | Emergent Communication equation 1 (an equation label of this project) |
| EC-1 … EC-3 | Emergent Communication equations 1 to 3 |
| EC-2 | Emergent Communication equation 2 (an equation label of this project) |
| EC-3 | Emergent Communication equation 3 (an equation label of this project) |
| EC-n | Emergent Communication equation n (label prefix) |
| EIG | expected information gain |
| ENG-0 | engineering placeholder procedure: an uncalibrated value, refused in evaluation configurations |
| EOL | end of life |
| erfc | complementary error function |
| EWC | Elastic Weight Consolidation |
| EWMA | exponentially weighted moving average |
| exp | exponential function |
| F-1 | independent quality-assurance finding 1, the missing domain guard of the derivation tool |
| F1 | fixed meeting trigger 1, robot failure |
| F2 | fixed meeting trigger 2, emergency message |
| F3 | fixed meeting trigger 3, safety conflict |
| F4 | fixed meeting trigger 4, critical battery |
| F5 | fixed meeting trigger 5, long partition healed |
| `fov` | field of view |
| FR-1 | Failure Recovery equation 1 (an equation label of this project) |
| FR-2 | Failure Recovery equation 2 (an equation label of this project) |
| FR-3 | Failure Recovery equation 3 (an equation label of this project) |
| FR-4 | Failure Recovery equation 4 (an equation label of this project) |
| FR-n | Failure Recovery equation n (label prefix) |
| G-1 | readiness gap 1, how the reward ordering becomes weights |
| G-2 | readiness gap 2, the error-rate acceptance tolerance |
| GB | gigabyte |
| GC | global constraint |
| GC-1 | global constraint 1, no Ant Colony Optimization |
| GC-1 … GC-6 | global constraints 1 to 6 |
| GC-2 | global constraint 2, no master robot |
| GC-3 | global constraint 3, no implementation code before approval |
| GC-4 | global constraint 4, no fabricated science |
| GC-5 | global constraint 5, three robots, scalable architecture |
| GC-6 | global constraint 6, lightweight interpretable learners |
| GPU | graphics processing unit |
| GT | ground truth |
| `GT_SCHEMAS` | ground-truth record schemas |
| H1 | hypothesis 1, learning beats fixed-strategy baselines and improves across episodes |
| H1–H7 | hypotheses 1 to 7 |
| H2 | hypothesis 2, regulated diversity beats suppressed and unregulated diversity |
| H3 | hypothesis 3, trust-gated, receiver-evaluated sharing beats no sharing and unconditional sharing |
| H4 | hypothesis 4, adaptive meetings are as efficient as always meeting at lower communication cost |
| H5 | hypothesis 5, the emergent vocabulary reduces bytes without more decoding errors |
| H6 | hypothesis 6, multi-robot verification improves precision at acceptable time cost |
| H7 | hypothesis 7, performance degrades gracefully under faults |
| HACR | Hybrid Autonomous Communication Recovery, mechanism of decision 26 |
| HAE | Hybrid Adaptive Evaluation, mechanism of decision 29 |
| HAMP | Hybrid Adaptive Meeting Protocol, mechanism of decision 18 |
| HAV | Hybrid Adaptive Vocabulary, mechanism of decision 22 |
| HCA | Hybrid Communication Adaptation, mechanism of decision 25 |
| HCRM | Hybrid Communication Reliability Mechanism, mechanism of decision 21 |
| HL-1 | Hybrid Learning Model equation 1 (an equation label of this project) |
| HL-2 | Hybrid Learning Model equation 2 (an equation label of this project) |
| HL-n | Hybrid Learning Model equation n (label prefix) |
| HLE | Hybrid Language Evolution, mechanism of decision 20 |
| HPSM | Hybrid Private and Shared Memory, mechanism of decision 12 |
| HSC | Hybrid Semantic Consistency, mechanism of decision 23 |
| HSCV | Hybrid Self-Correction and Collective Verification, mechanism of decision 10 |
| `hyp` | hypothesis identifier |
| i.e., e.g. | Latin abbreviations; replaced in this document by "that is" and "for example" |
| I1 | independence invariant 1, learning parameters written only by their robot |
| I2 | independence invariant 2, private memory never written by a peer |
| I3 | independence invariant 3, replica written only by its robot's merge |
| I4 | independence invariant 4, no fixed role mapping |
| `IAllocator` | task-allocation interface |
| ICC | intra-cluster correlation |
| `IComm` | communication interface |
| `IConsensus` | consensus interface |
| II-1 | Independent Intelligence equation 1 (an equation label of this project) |
| II-n | Independent Intelligence equation n (label prefix) |
| `IKnowledgeStore` | knowledge-store interface |
| `ILearner` | learner interface |
| `ILexicon` | lexicon interface |
| `IMapProvider` | map-provider interface |
| IMP-1 | implemented calculation 1 of this document (a label of this document, not an acronym) |
| IMP-10 | implemented calculation 10 of this document (a label of this document, not an acronym) |
| IMP-11 | implemented calculation 11 of this document (a label of this document, not an acronym) |
| IMP-11–IMP-14 | implemented calculations of this document 11 to 14 |
| IMP-12 | implemented calculation 12 of this document (a label of this document, not an acronym) |
| IMP-13 | implemented calculation 13 of this document (a label of this document, not an acronym) |
| IMP-14 | implemented calculation 14 of this document (a label of this document, not an acronym) |
| IMP-15 | implemented calculation 15 of this document (a label of this document, not an acronym) |
| IMP-16 | implemented calculation 16 of this document (a label of this document, not an acronym) |
| IMP-17 | implemented calculation 17 of this document (a label of this document, not an acronym) |
| IMP-18 | implemented calculation 18 of this document (a label of this document, not an acronym) |
| IMP-19 | implemented calculation 19 of this document (a label of this document, not an acronym) |
| IMP-2 | implemented calculation 2 of this document (a label of this document, not an acronym) |
| IMP-20 | implemented calculation 20 of this document (a label of this document, not an acronym) |
| IMP-21 | implemented calculation 21 of this document (a label of this document, not an acronym) |
| IMP-22 | implemented calculation 22 of this document (a label of this document, not an acronym) |
| IMP-23 | implemented calculation 23 of this document (a label of this document, not an acronym) |
| IMP-24 | implemented calculation 24 of this document (a label of this document, not an acronym) |
| IMP-25 | implemented calculation 25 of this document (a label of this document, not an acronym) |
| IMP-26 | implemented calculation 26 of this document (a label of this document, not an acronym) |
| IMP-26–IMP-30 | implemented calculations of this document 26 to 30 |
| IMP-27 | implemented calculation 27 of this document (a label of this document, not an acronym) |
| IMP-28 | implemented calculation 28 of this document (a label of this document, not an acronym) |
| IMP-29 | implemented calculation 29 of this document (a label of this document, not an acronym) |
| IMP-3 | implemented calculation 3 of this document (a label of this document, not an acronym) |
| IMP-30 | implemented calculation 30 of this document (a label of this document, not an acronym) |
| IMP-31 | implemented calculation 31 of this document (a label of this document, not an acronym) |
| IMP-32 | implemented calculation 32 of this document (a label of this document, not an acronym) |
| IMP-32–IMP-34 | implemented calculations of this document 32 to 34 |
| IMP-33 | implemented calculation 33 of this document (a label of this document, not an acronym) |
| IMP-34 | implemented calculation 34 of this document (a label of this document, not an acronym) |
| IMP-35 | implemented calculation 35 of this document (a label of this document, not an acronym) |
| IMP-36 | implemented calculation 36 of this document (a label of this document, not an acronym) |
| IMP-37 | implemented calculation 37 of this document (a label of this document, not an acronym) |
| IMP-38 | implemented calculation 38 of this document (a label of this document, not an acronym) |
| IMP-39 | implemented calculation 39 of this document (a label of this document, not an acronym) |
| IMP-4 | implemented calculation 4 of this document (a label of this document, not an acronym) |
| IMP-40 | implemented calculation 40 of this document (a label of this document, not an acronym) |
| IMP-41 | implemented calculation 41 of this document (a label of this document, not an acronym) |
| IMP-42 | implemented calculation 42 of this document (a label of this document, not an acronym) |
| IMP-43 | implemented calculation 43 of this document (a label of this document, not an acronym) |
| IMP-44 | implemented calculation 44 of this document (a label of this document, not an acronym) |
| IMP-45 | implemented calculation 45 of this document (a label of this document, not an acronym) |
| IMP-46 | implemented calculation 46 of this document (a label of this document, not an acronym) |
| IMP-47 | implemented calculation 47 of this document (a label of this document, not an acronym) |
| IMP-48 | implemented calculation 48 of this document (a label of this document, not an acronym) |
| IMP-49 | implemented calculation 49 of this document (a label of this document, not an acronym) |
| IMP-5 | implemented calculation 5 of this document (a label of this document, not an acronym) |
| IMP-50 | implemented calculation 50 of this document (a label of this document, not an acronym) |
| IMP-6 | implemented calculation 6 of this document (a label of this document, not an acronym) |
| IMP-7 | implemented calculation 7 of this document (a label of this document, not an acronym) |
| IMP-8 | implemented calculation 8 of this document (a label of this document, not an acronym) |
| IMP-9 | implemented calculation 9 of this document (a label of this document, not an acronym) |
| IMU | inertial measurement unit |
| `INegotiation` | negotiation interface |
| `ISimulator` | simulator interface; the leading I means interface |
| `ITrust` | trust interface |
| `IVerification` | verification interface |
| JS | Jensen–Shannon (divergence) |
| JSON | JavaScript Object Notation |
| JSONL | JSON Lines |
| KAI | name of robot 2 (a project label, not an acronym) |
| KL | Kullback–Leibler (divergence) |
| KR-1 | Knowledge Reconciliation equation 1 (an equation label of this project) |
| KR-n | Knowledge Reconciliation equation n (label prefix) |
| KS-1 | Adaptive Knowledge Sharing equation 1 (an equation label of this project) |
| KS-1 … KS-6 | Adaptive Knowledge Sharing equations 1 to 6 |
| KS-2 | Adaptive Knowledge Sharing equation 2 (an equation label of this project) |
| KS-3 | Adaptive Knowledge Sharing equation 3 (an equation label of this project) |
| KS-4 | Adaptive Knowledge Sharing equation 4 (an equation label of this project) |
| KS-5 | Adaptive Knowledge Sharing equation 5 (an equation label of this project) |
| KS-6 | Adaptive Knowledge Sharing equation 6 (an equation label of this project) |
| KS-n | Adaptive Knowledge Sharing equation n (label prefix) |
| KT-1 | Knowledge Transfer equation 1 (an equation label of this project) |
| KT-2 | Knowledge Transfer equation 2 (an equation label of this project) |
| KT-n | Knowledge Transfer equation n (label prefix) |
| L1 | feedback loop 1, trust and sharing |
| L1–L6 | feedback loops 1 to 6 |
| L2 | feedback loop 2, diversity and learning |
| L3 | feedback loop 3, reward and redundancy |
| L4 | feedback loop 4, transfer and diversity |
| L5 | feedback loop 5, meetings and disagreement |
| L6 | feedback loop 6, language and reliability |
| `l_clamp` | log-odds clamp |
| `l_hit` | log-odds added for a hit |
| `l_miss` | log-odds added for a miss |
| `Lambda_i` | capital lambda of robot i, reserved field name |
| `Lambda_ig` | capital lambda for robot i and hypothesis g, the test statistic |
| LinUCB | Linear Upper Confidence Bound bandit |
| LLR | log-likelihood ratio |
| ln | natural logarithm |
| logit | log-odds function ln(p/(1−p)) |
| LTS | long-term support |
| LWW | last-writer-wins |
| m | metre |
| M-COLL | metric collective performance |
| M-COMM | metric communication overhead |
| M-COV | metric coverage |
| M-CREL | metric communication reliability |
| M-DACC | metric detection accuracy |
| M-DIV | metric behavioural diversity |
| M-ENERGY | metric energy |
| M-FPR | metric false-positive rate |
| M-FRR | metric false-rejection rate |
| M-FRT | metric failure-recovery time |
| M-KTE | metric knowledge-transfer effectiveness |
| M-MAPC | metric map consistency |
| M-PATH | metric path length |
| M-PR | metric precision and recall |
| M-SEM | metric semantic alignment |
| M-TAE | metric task-allocation efficiency |
| M-TTD | metric time to detection |
| m/s | metres per second |
| M01 | module 1, Perception |
| M01–M25 | modules 01 to 25 |
| M02 | module 2, Collaborative Mapping |
| M03 | module 3, Global Mapping |
| M04 | module 4, Local State Estimation |
| M05 | module 5, Intelligence Core |
| M05–M09 | modules 05 to 09 |
| M06 | module 6, Adaptive Decision-Making (reward) |
| M07 | module 7, Diversity Regulator |
| M08 | module 8, Contextual Bandit |
| M09 | module 9, Reinforcement Learning |
| M10 | module 10, Knowledge Sharing |
| M10–M14 | modules 10 to 14 |
| M11 | module 11, Trust |
| M12 | module 12, Negotiation |
| M13 | module 13, Consensus |
| M14 | module 14, Meeting Protocol |
| M15 | module 15, Memory |
| M16 | module 16, Knowledge Reconciliation |
| M17 | module 17, Emergent Communication |
| M17–M19 | modules 17 to 19 |
| M18 | module 18, Language Evolution |
| M19 | module 19, Communication Reliability |
| M20 | module 20, Strategy Transfer |
| M21 | module 21, Target Verification |
| M22 | module 22, Task Allocation |
| M23 | module 23, Motion Planning |
| M24 | module 24, Failure Recovery |
| M25 | module 25, Monitoring and Evaluation |
| MADDPG | Multi-Agent Deep Deterministic Policy Gradient |
| `MAP` | message type of a map message |
| MARL | multi-agent reinforcement learning |
| `MATH_DESIGN_PACKAGE.md` | mathematical design package |
| MAV-1 | Multi-Agent Verification equation 1 (an equation label of this project) |
| MAV-1 … MAV-6 | Multi-Agent Verification equations 1 to 6 |
| MAV-2a | Multi-Agent Verification equation 2a (an equation label of this project) |
| MAV-2b | Multi-Agent Verification equation 2b (an equation label of this project) |
| MAV-3 | Multi-Agent Verification equation 3 (an equation label of this project) |
| MAV-4 | Multi-Agent Verification equation 4 (an equation label of this project) |
| MAV-5 | Multi-Agent Verification equation 5 (an equation label of this project) |
| MAV-6 | Multi-Agent Verification equation 6 (an equation label of this project) |
| MAV-7 | Multi-Agent Verification equation 7 (an equation label of this project) |
| MAV-8 | Multi-Agent Verification equation 8 (an equation label of this project) |
| MAV-9 | Multi-Agent Verification equation 9 (an equation label of this project) |
| MAV-n | Multi-Agent Verification equation n (label prefix) |
| max, min | maximum, minimum |
| MC | Monte Carlo |
| MM-1 | Memory Model equation 1 (an equation label of this project) |
| MM-n | Memory Model equation n (label prefix) |
| MO-1 | Multi-Objective Communication equation 1 (an equation label of this project) |
| MO-n | Multi-Objective Communication equation n (label prefix) |
| MOAC | Multi-Objective Adaptive Communication, mechanism of decision 24 |
| mod | remainder after division |
| MP-1 | Adaptive Meeting Protocol equation 1 (an equation label of this project) |
| MP-2 | Adaptive Meeting Protocol equation 2 (an equation label of this project) |
| MP-3 | Adaptive Meeting Protocol equation 3 (an equation label of this project) |
| MP-n | Adaptive Meeting Protocol equation n (label prefix) |
| MRTA | multi-robot task allocation |
| MS0 | milestone 0, scientific design approved |
| MS1 | milestone 1, deterministic simulator and baseline 1 running |
| MS10 | milestone 10, pre-registration and main experiments |
| MS11 | milestone 11, replication in the Robot Operating System 2 and Gazebo |
| MS12 | milestone 12, thesis submission |
| MS2 | milestone 2, independent-robot framework |
| MS3 | milestone 3, mapping, allocation and baselines 2 and 3 |
| MS4 | milestone 4, learning robots (baseline 4) |
| MS5 | milestone 5, walking skeleton of social communication |
| MS6 | milestone 6, emergent communication |
| MS7 | milestone 7, memory, reconciliation, transfer and strategy evolution |
| MS8 | milestone 8, verification and fault tolerance |
| MS9 | milestone 9, integrated system 1.0 with frozen configuration |
| `msgpack` | MessagePack binary serialisation library |
| `msgs_delivered` | number of messages delivered |
| `msgs_dropped_receiver_dead` | messages dropped because the receiver was dead |
| `msgs_sent` | number of transmissions attempted |
| `mu_decoy_plate` | mean (mu) of the plate score of a decoy |
| `mu_real_det` | mean (mu) of the detector score of a real target |
| `n_beams` | number of beams |
| `n_dec` | number of placed decoys |
| `n_obs` | number of observations |
| NaN | not a number |
| Nav2 | the Navigation 2 stack of the Robot Operating System 2 |
| NC-1 | Negotiation and Consensus equation 1 (an equation label of this project) |
| NC-2 | Negotiation and Consensus equation 2 (an equation label of this project) |
| NC-n | Negotiation and Consensus equation n (label prefix) |
| NEX | name of robot 1 (a project label, not an acronym) |
| NEXP | non-deterministic exponential time (complexity class) |
| `np.unique` | the NumPy (Numerical Python) unique-values function |
| NumPy | Numerical Python, the array library |
| O-1 | independent quality-assurance observation 1, chord instead of arc length |
| O-2 | independent quality-assurance observation 2, stale calibration factor in a document |
| O-3 | independent quality-assurance observation 3, the 22 % delivery rate |
| `omega_max` | maximum turn rate |
| ORA | name of robot 3 (a project label, not an acronym) |
| P-1 | pilot protocol 1, diversity-actuator sign |
| P-1 … P-6 | pilot protocols 1 to 6 |
| P-2 | pilot protocol 2, replay hypothesis |
| P-3 | pilot protocol 3, reward-weight sensitivity |
| P-4 | pilot protocol 4, false-positive and false-rejection validation |
| P-5 | pilot protocol 5, sample-size feasibility |
| P-6 | pilot protocol 6, synthetic guarantee check |
| P0 | Phase 0, scientific design |
| P0a | Phase 0a, design closure |
| P0b | Phase 0b, supervisor approval |
| P0–P11 | phases 0 to 11 |
| P1 | Phase 1, Python simulation foundation |
| P1 (engineering decision) | Phase 1 engineering decision 1, energy model |
| P10 | Phase 10, scientific experiments |
| P11 | Phase 11, port to the Robot Operating System 2 and Gazebo |
| `P1_ENGINEERING_DECISIONS.md` | Phase 1 engineering decisions |
| P1–P8 | Phase 1 engineering decisions 1 to 8 |
| P2 | Phase 2, independent robot intelligence |
| P2 (engineering decision) | Phase 1 engineering decision 2, channel delivery probability |
| P2–P11 | phases 2 to 11 |
| P2–P9 | phases 2 to 9 |
| P3 | Phase 3, navigation and mapping emulator |
| P3 (engineering decision) | Phase 1 engineering decision 3, view-quality stage scores |
| P4 | Phase 4, adaptive decision-making |
| P4 (engineering decision) | Phase 1 engineering decision 4, calibration method |
| P5 | Phase 5, intelligent communication |
| P5 (engineering decision) | Phase 1 engineering decision 5, no oracle density for the baseline |
| P6 | Phase 6, emergent communication |
| P6 (engineering decision) | Phase 1 engineering decision 6, provisional error rates |
| P7 | Phase 7, memory and strategy evolution |
| P7 (engineering decision) | Phase 1 engineering decision 7, map sharing |
| P8 | Phase 8, verification and fault tolerance |
| P8 (engineering decision) | Phase 1 engineering decision 8, vehicles as obstacles |
| P9 | Phase 9, full integration |
| `p_loss` | probability of message loss |
| `p_stage` | calibrated stage-score probability model |
| p_stage | calibrated stage-score probability model |
| PCG64 | permuted congruential generator, 64-bit |
| PDF | Portable Document Format |
| `PHASE_0A_CLOSURE_REPORT.md` | closure report of Phase 0a |
| `pos_sigma` | position-noise standard deviation |
| POSG | Partially Observable Stochastic Game |
| `POSG_COMPONENTS` | map from the partially observable stochastic game elements to code |
| PostToolUse | the Claude Code hook event that runs after a tool call |
| PreToolUse | the Claude Code hook event that runs before a tool call |
| `pyproject.toml` | Python project configuration file |
| Q-A2 | open question, allocation auction with longer bundles |
| Q-ART | open question, aligned-rank-transform factorial statistics |
| Q-B1 | open question, malicious robots |
| Q-C1 | open question, channel parameters |
| Q-D1 | open question, stability of the diversity gains |
| Q-E1 | open question, forgetting penalty for linear learners |
| Q-F1 | open question, final feature lists |
| Q-H1 | open question, Shapley versus difference rewards |
| Q-K2 | open question, compaction versus late evidence |
| Q-L2 | open question, learning over options instead of the strategy bandit |
| Q-L3 | open question, Thompson sampling versus upper confidence bound |
| Q-M1 | open question, meaning catalogue |
| Q-MO1 | open question, learned versus rule-based communication weights |
| Q-N1 | open question, notation freeze |
| Q-P1 | open question, perception emulator fidelity |
| Q-P4 | open question, pilot-design conventions |
| Q-R3 | open question, citations of the change detector and rank weights |
| Q-S1 | open question, scaling beyond three robots |
| Q-SIM1 | open question, simulator model forms |
| Q-SIM1 – Q-SIM4 | open questions on the simulator 1 to 4 |
| Q-SIM2 | open question, simulator parameter classes |
| Q-SIM3 | open question, baseline 1 detection power |
| Q-SIM4 | open question, calibration viewpoint population |
| Q-SLAM | open question, choice of the collaborative-mapping framework |
| Q-SLAM2 | open question, port of Swarm-SLAM to a supported robotics release |
| Q-T1 | open question, trust persistence across episodes |
| Q-TR1 | open question, product versus geometric mean of trust factors |
| Q-V1 | open question, non-myopic verification planning |
| Q-V2 | open question, error-rate tolerance |
| Q-xx | any open-question code of the form Q-letters-number |
| Q3-E1 | engineering experiment 1 on baseline detection power (for open question Q-SIM3) |
| Q4-E1 | engineering experiment 1 on the calibration viewpoint population (for open question Q-SIM4) |
| QA | quality assurance |
| `QA_DESIGN.md` | independent quality-assurance test design |
| `qa_independent` | independent quality-assurance tests |
| `QA_REPORT.md` | independent quality-assurance report |
| QMIX | monotonic value-function factorisation method for multi-agent learning |
| QoS | quality of service |
| R-LIT-1 | open question: run a broader systematic literature search |
| R1 | project risk 1, scope too large |
| R10 | project risk 10, gap claim weakened |
| R11 | project risk 11, migration too costly |
| R12 | project risk 12, repository growth |
| R13 | project risk 13, hidden reintroduction of field-based coordination |
| R2 | project risk 2, learning gives no gain |
| R3 | project risk 3, coupled learners unstable |
| R4 | project risk 4, vocabulary gives no benefit |
| R5 | project risk 5, perception miscalibration |
| R6 | project risk 6, mapping interface changes late |
| R7 | project risk 7, compute time |
| R8 | project risk 8, protocol bugs |
| R9 | project risk 9, supervisor rejects a clarification |
| `r_max` | maximum range |
| rad | radian |
| rad/s | radians per second |
| RAM | random-access memory |
| README | "read me", the conventional entry document of a folder |
| REQ-F01 | functional requirement 1 |
| REQ-F52 | functional requirement 52 |
| REQ-N01 | non-functional requirement 1 |
| REQ-N07 | non-functional requirement 7 |
| RL | reinforcement learning |
| RL-1 | Reinforcement Learning equation 1 (an equation label of this project) |
| RL-1 … RL-3 | Reinforcement Learning equations 1 to 3 |
| RL-2 | Reinforcement Learning equation 2 (an equation label of this project) |
| RL-3 | Reinforcement Learning equation 3 (an equation label of this project) |
| RL-4 | Reinforcement Learning equation 4 (an equation label of this project) |
| RL-5 | Reinforcement Learning equation 5 (an equation label of this project) |
| RL-n | Reinforcement Learning equation n (label prefix) |
| RMW | Robot Operating System middleware interface |
| `rng.integers` | integer draw of a random-number generator |
| ROC | rank-order centroid |
| ROS | Robot Operating System |
| `ros-floor` | continuous-integration job on the oldest supported robotics Python and NumPy versions |
| ROS2 | Robot Operating System 2 (as written in file names) |
| `ROS2_GAZEBO_MIGRATION.md` | plan for porting to the Robot Operating System 2 and Gazebo |
| RTF | real-time factor |
| `run_id` | run identifier |
| RW-1 | Hybrid Reward Model equation 1 (an equation label of this project) |
| RW-1 … RW-7 | Hybrid Reward Model equations 1 to 7 |
| RW-2 | Hybrid Reward Model equation 2 (an equation label of this project) |
| RW-3 | Hybrid Reward Model equation 3 (an equation label of this project) |
| RW-4 | Hybrid Reward Model equation 4 (an equation label of this project) |
| RW-5 | Hybrid Reward Model equation 5 (an equation label of this project) |
| RW-5 … RW-7 | Hybrid Reward Model equations 5 to 7 |
| RW-6 | Hybrid Reward Model equation 6 (an equation label of this project) |
| RW-7 | Hybrid Reward Model equation 7 (an equation label of this project) |
| RW-n | Hybrid Reward Model equation n (label prefix) |
| s | second |
| S1 | environment-plan source 1 |
| S13 | environment-plan source 13 |
| SARSA | state–action–reward–state–action learning rule |
| SC-1 | Semantic Consistency equation 1 (an equation label of this project) |
| SC-2 | Semantic Consistency equation 2 (an equation label of this project) |
| SC-n | Semantic Consistency equation n (label prefix) |
| SciPy | Scientific Python, the scientific-computing library |
| SCN-01 | integration scenario 1, nominal mission |
| SCN-13 | integration scenario 13, long soak run |
| SDF | Simulation Description Format |
| SE | standard error |
| SE-1 | Strategy Evolution equation 1 (an equation label of this project) |
| SE-2 | Strategy Evolution equation 2 (an equation label of this project) |
| SE-3 | Strategy Evolution equation 3 (an equation label of this project) |
| SE-n | Strategy Evolution equation n (label prefix) |
| SF-1 | System Formalisation equation 1 (an equation label of this project) |
| SF-1 … SF-4 | System Formalisation equations 1 to 4 |
| SF-2 | System Formalisation equation 2 (an equation label of this project) |
| SF-3 | System Formalisation equation 3 (an equation label of this project) |
| SF-4 | System Formalisation equation 4 (an equation label of this project) |
| SF-n | System Formalisation equation n (label prefix) |
| SHA-256 | Secure Hash Algorithm, 256-bit |
| SI-1 | Adaptive Strategy Integration equation 1 (an equation label of this project) |
| SI-2 | Adaptive Strategy Integration equation 2 (an equation label of this project) |
| SI-n | Adaptive Strategy Integration equation n (label prefix) |
| `sigma_app` | standard deviation (sigma) of the appearance score |
| `sigma_r` | range-noise standard deviation |
| sign | sign of a number (−1, 0, +1) |
| sinc | sin(h)/h |
| SLAM | simultaneous localisation and mapping |
| SMDP | semi-Markov decision process |
| SND | System Neural Diversity |
| SPRT | Sequential Probability Ratio Test |
| SQL | Structured Query Language |
| sqrt | square root |
| `swarmsim` | swarm simulator, the Phase 1 Python package |
| T1 | Tier 1, the questions to settle before approval |
| T1-1 | Tier-1 supervisor question 1, approve clarifications 1 to 13 |
| T1-1 … T1-7 | Tier-1 supervisor questions 1 to 7 |
| T1-2 | Tier-1 supervisor question 2, minimal-viable scope |
| T1-3 | Tier-1 supervisor question 3, reward priority ordering |
| T1-4 | Tier-1 supervisor question 4, verification error rates (cost ratios and decoy budget) |
| T1-5 | Tier-1 supervisor question 5, swarm framing for three robots |
| T1-6 | Tier-1 supervisor question 6, scope of the emergent language |
| T1-7 | Tier-1 supervisor question 7, no convergence or optimality claims |
| `T1_DECISION_BRIEF.md` | brief on Tier-1 supervisor questions 3 and 4 |
| T_end | mission end time |
| `T_end` | end time of the mission |
| TD | temporal difference |
| `test_monitoring_b1.py` | tests of monitoring and baseline 1 |
| `test_p1_acceptance.py` | Phase 1 acceptance tests |
| `test_qa_mav.py` | quality-assurance tests of multi-agent verification |
| TOML | Tom's Obvious, Minimal Language (configuration format) |
| `tomllib` | Python's TOML-reading library |
| tr | trace of a matrix |
| TR-1 | Adaptive Trust equation 1 (an equation label of this project) |
| TR-2 | Adaptive Trust equation 2 (an equation label of this project) |
| TR-3 | Adaptive Trust equation 3 (an equation label of this project) |
| TR-4 | Adaptive Trust equation 4 (an equation label of this project) |
| TR-5 | Adaptive Trust equation 5 (an equation label of this project) |
| TR-6 | Adaptive Trust equation 6 (an equation label of this project) |
| TR-7 | Adaptive Trust equation 7 (an equation label of this project) |
| TR-n | Adaptive Trust equation n (label prefix) |
| UCB | upper confidence bound |
| UCB1 | the classic upper-confidence-bound rule for multi-armed bandits |
| V-partial | reference status 'verified, partially' |
| `v_max` | maximum speed |
| v_sim | simulator speed in simulated seconds per wall-clock second |
| `vbin` | viewpoint bin |
| VM-1 | Vocabulary Management equation 1 (an equation label of this project) |
| VM-2 | Vocabulary Management equation 2 (an equation label of this project) |
| VM-n | Vocabulary Management equation n (label prefix) |
| VoI | value of information |
| W0 | week 0, the week of supervisor approval |
| W40 | week 40 after supervisor approval |
| ° | degree of angle |
| σ(x) | logistic function 1/(1 + e^−x) |
| Φ | standard normal cumulative distribution function |

---

## 1. What This Project Is

### 1.1 In one paragraph

This is a university graduation project called the *Adaptive Autonomous Swarm Intelligence System* ([README.md](README.md), [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)). Three identical ground robots are meant to explore an unknown urban area, build a shared map, and search for and verify specific vehicles (and decoys that look like them), while their radio links are unreliable and robots may fail. Each robot learns by itself, decides what to share and whom to believe, and takes part in team decisions without any leader robot. The scientific question is whether independently learning robots that share selectively and keep their behaviour diverse do better as a team than simpler decentralised methods. The project is two things at once: a large **scientific design** (research, mathematics, architecture, experiment plan; about 95 Markdown files), and the start of an **implementation**: a deterministic two-dimensional (2-D) Python simulator with one simple baseline robot controller, built in Phase 1.

### 1.2 Who it is for

| Audience | What they use | Source |
|---|---|---|
| The project team (students) | Design files, the simulator, the logs | [README.md](README.md) reading order |
| The university supervisor | The supervisor proposal, the design review checklist, the decision brief | [reports/SUPERVISOR_PROPOSAL.md](reports/SUPERVISOR_PROPOSAL.md), [reports/DESIGN_REVIEW_CHECKLIST.md](reports/DESIGN_REVIEW_CHECKLIST.md) |
| Two sub-teams: "Swarm Coordination" and "SLAM and Localization" (SLAM = Simultaneous Localisation and Mapping) | The interface between the intelligence layer and the map layer (`IMapProvider` (map-provider interface)) so both can work in parallel | [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) §6, [implementation/SOFTWARE_INTERFACES.md](implementation/SOFTWARE_INTERFACES.md) |
| Readers of the future thesis | Experiment results (none exist yet) | [project_management/PROJECT_MILESTONES.md](project_management/PROJECT_MILESTONES.md) milestone 12, thesis submission (MS12) |

The deliverable is defined as "a research system plus evidence", explicitly **not a commercial product** ([PROJECT_ROADMAP.md](PROJECT_ROADMAP.md) §1). No end customer, price, user account or currency appears anywhere in the project.

### 1.3 The problem it solves

Multi-robot search in an unknown area with poor communication is usually solved with fixed, hand-designed cooperation rules: frontier exploration, coordinated exploration, auction-based task allocation, collaborative mapping ([research/LITERATURE_REVIEW.md](research/LITERATURE_REVIEW.md)). The team's earlier project used Ant Colony Optimization with spatial attraction/repulsion fields; this project deliberately starts over without it ([research/PREDECESSOR_ACO_ASSESSMENT.md](research/PREDECESSOR_ACO_ASSESSMENT.md)). The new design asks robots to **learn** how to behave, **choose** what to share, **judge** how reliable peers are, **verify** vehicle sightings with controlled error rates, and **keep working** through disconnections and failures. The research gap claimed is about *integrating* known methods and testing the combination, not about any new single algorithm ([research/RESEARCH_GAP.md](research/RESEARCH_GAP.md), [research/NOVELTY_ANALYSIS.md](research/NOVELTY_ANALYSIS.md)).

### 1.4 What an ordinary day of using it looks like

**Today (what is actually possible).** A team member works on a laptop with Python. A typical day:

1. Run the test suite: `cd code && python3 -m pytest -q tests` (370 tests; they passed again on 2026-11-29 in 49 seconds (s) on Python 3.13.9 during the writing of this file).
2. Run one simulated mission of the baseline controller baseline 1, independent greedy frontier exploration (B1) on one generated city map, for example `PYTHONPATH=src python3 -m swarmsim.run --config configs/engineering_v0.toml --seed 1 --family train --index 0`. It prints a log digest, the simulator speed and the episode metrics. The run on 2026-11-29 printed coverage 0.984, 0 confirmed targets, 350 transmissions attempted, 76 delivered, total distance 704.5 metres (m) and simulator speed 293 simulated seconds per wall-clock second.
3. After changing perception parameters, re-run the calibration tool (`python -m swarmsim.calibration`) and paste its output into the configuration; after changing error requirements, re-run the derivation tool (`python -m swarmsim.config`).
4. Run an engineering experiment (`python -m swarmsim.experiments qsim3 …`) and record the result in the experiment and decision documents.
5. Edit design documents; an automated hook re-runs `tools/doccheck.py` after every Markdown edit made through Claude Code.

There is no graphical interface, no server and no database ([§7](#7-screens-and-flows)).

**As designed (what a mission will look like once phases P2–P9 exist).** Three robots (the names of robot 1 (NEX), robot 2 (KAI) and robot 3 (ORA) are project labels, not acronyms) start in a known area. Each robot picks a behaviour style every macro-step with a learning method, scores possible goals with a value function, and bids for goals in a decentralised auction. When a robot sees a vehicle, evidence accumulates until a sequential statistical test says "confirm" or "reject"; another robot from another angle is preferred for extra evidence. Important team facts need two of three robots to agree. Robots share knowledge only when it is worth the radio cost, weigh incoming messages by trust, and may develop short code words for frequent messages. When a link fails they keep working and reconcile later; when a robot fails, peers detect it and take over its tasks. Many missions run in sequence, and learning carries over ([PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) §2, [reports/EXECUTIVE_SUMMARY.md](reports/EXECUTIVE_SUMMARY.md)).

### 1.5 Rules that govern the project

These rules come from [CLAUDE.md](CLAUDE.md) and [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md) §1 (global constraints GC-1 … GC-6, where GC = Global Constraint):

| Rule | Meaning | How it is enforced |
|---|---|---|
| No Ant Colony Optimization | Not in the design; allowed only as related work and as baseline 5, the predecessor Ant Colony Optimization system (B5) | `tools/doccheck.py` (forbidden-term check); manual review (TESTING_STRATEGY invariant 9) |
| No master robot | Fully decentralised; shared knowledge is replicated on each robot | Design rule; checked by review |
| No implementation code before supervisor approval | Lifted on 2026-11-28 for Python in `code/` only (milestone 0, scientific design approved (MS0), "design approved", DECISION_LOG entry 23); ROS 2 (Robot Operating System 2) and Gazebo (robot simulator) files stay blocked until Phase 11, port to the Robot Operating System 2 and Gazebo (P11) | Claude Code hook `.claude/hooks/guard.py` |
| No fake science | Every reference verified and given a status | [research/REFERENCES.md](research/REFERENCES.md); doccheck `unknown_citation` |
| Do not reopen the 29 approved design decisions 1 to 29 (D1–D29) | Changes are recorded as clarifications, each with a number n (CL-n) | Process rule |
| The predecessor folder `~/Desktop/swarm_car_search/` is read-only | Never modified | Hook, permission rule and operating-system sandbox |
| Exactly three robots at first, but scalable (global constraint 5, three robots, scalable architecture (GC-5)); lightweight interpretable learners (global constraint 6, lightweight interpretable learners (GC-6)) | — | Design rule |

---

## 2. How It Is Put Together

### 2.1 The two halves of the repository

| Half | What it is | Size | State |
|---|---|---|---|
| Scientific design (Phase 0) | Markdown files: research, mathematical model (29 files), architecture, algorithm, implementation plans, experiment plans, reports, project management | 95 Markdown files in the whole repository (checker count on 2026-11-29) | Complete as a proposal; parts approved as a whole by the supervisor (MS0), individual items not recorded |
| Phase 1 code (`code/`) | Python package `swarmsim`: simulator, configuration, calibration, logging, baseline B1, experiments; tests | 18 Python source files, 24 Python test files plus 3 quality assurance (QA) documents | In progress; milestone 1, deterministic simulator and baseline 1 running (MS1) not achieved |
| Tooling | `tools/doccheck.py` (documentation checker), `.claude/` hooks and settings, `.github/workflows/ci.yml` (continuous-integration workflow file in YAML ("YAML Ain't Markup Language")) | — | Working locally; the CI (Continuous Integration) workflow has never run |

### 2.2 Folder map

| Folder | Content | Key files |
|---|---|---|
| root | Entry documents and logs | `README.md`, `PROJECT_OVERVIEW.md`, `PROJECT_REQUIREMENTS.md`, `DESIGN_DECISIONS.md`, `DECISION_LOG.md`, `RESEARCH_PROGRESS_LOG.md`, `PROJECT_ROADMAP.md`, `PROJECT_STATUS.md`, `GLOSSARY.md`, `CLAUDE.md` (instruction file for Claude, the artificial-intelligence assistant), an Arabic overview PDF |
| `research/` | Literature review, related-work matrix, gap, novelty, predecessor assessment, 67 verified references | `REFERENCES.md` |
| `mathematical_model/` | One file per mechanism (26), plus notation, overview, integrated model | `NOTATION.md`, `INTEGRATED_MODEL.md` |
| `architecture/` | 25 modules M01–M25, data flow, communication, interaction scenarios, error/config/logging rules | `MODULE_SPECIFICATIONS.md`, `ERROR_CONFIG_LOGGING.md` |
| `algorithm/` | Mission lifecycle, decision hierarchy, task allocation, learning lifecycle, pseudocode | `PSEUDOCODE.md` |
| `implementation/` | Roadmap phases 0 to 11 (P0–P11), module plan, technology stack, interfaces, test strategy and plan, environment plan, ROS 2 plans, phase readiness, Phase 1 decisions, acceptance and experiments | `IMPLEMENTATION_ROADMAP.md`, `PHASE_READINESS.md`, `P1_*.md` |
| `experiments/` | Hypotheses, metrics, baselines, ablations, statistics, reproducibility, pilot protocols | `PILOT_PROTOCOLS.md` |
| `reports/` | Supervisor proposal, executive summary, equation catalogue, checklist, audits, handoff, decision brief; two PDFs | `MATHEMATICAL_MODEL_REPORT.md`, `CONSISTENCY_AUDIT.md` |
| `project_management/` | Timeline, milestones, risks, open questions | `OPEN_RESEARCH_QUESTIONS.md` |
| `docs/` | Security description of the Claude Code hooks | `AUTOMATION_SECURITY.md` |
| `tools/` | Documentation checker | `doccheck.py` |
| `code/` | Python package, configuration, tests, results | see §2.4 |
| `.claude/` | Hook scripts and settings for Claude Code | `hooks/guard.py`, `settings.json` |
| `.github/workflows/` | CI definition (never run) | `ci.yml` |

### 2.3 The designed architecture (not yet built)

The design ([architecture/SYSTEM_ARCHITECTURE.md](architecture/SYSTEM_ARCHITECTURE.md), [architecture/MODULE_SPECIFICATIONS.md](architecture/MODULE_SPECIFICATIONS.md)) gives every robot the same 25 modules in six layers. There is no team server.

| Layer | Modules |
|---|---|
| Perception and mapping | M01 Perception, module 2, Collaborative Mapping (M02) Collaborative SLAM, M03 Global Mapping, M04 Local State Estimation |
| Individual intelligence | M05 Intelligence Core, M06 Adaptive Decision-Making (reward), M07 Diversity Regulator, M08 Contextual Bandit, M09 Reinforcement Learning, M15 Memory |
| Social intelligence | M10 Knowledge Sharing, M11 Trust, M12 Negotiation, M13 Consensus, M14 Meeting Protocol, M16 Knowledge Reconciliation, M20 Strategy Transfer, M21 Target Verification |
| Communication | M17 Emergent Communication, M18 Language Evolution, M19 Communication Reliability |
| Action | M22 Task Allocation, M23 Motion Planning |
| Operations | M24 Failure Recovery, M25 Monitoring and Evaluation |

Key design principles:
- **Two separate shared stores.** The collaborative map (pose graph and occupancy grids, owned by M02/M03, "map channel") and the Shared Team Knowledge Repository (evidence, decisions, status, vocabulary, owned by M16, "knowledge channel"). The repository is logically one store but physically a copy on every robot, kept consistent by Conflict-free Replicated Data Types (CRDTs) (clarification 2, replicated shared repository (CL-2)).
- **Share evidence, derive beliefs privately.** Robots replicate immutable evidence records; each robot computes its own beliefs with its own trust weights ([mathematical_model/PRIVATE_SHARED_KNOWLEDGE.md](mathematical_model/PRIVATE_SHARED_KNOWLEDGE.md) §2).
- **Three channels.** Map, knowledge and control ([architecture/COMMUNICATION_ARCHITECTURE.md](architecture/COMMUNICATION_ARCHITECTURE.md) §1).
- **Measurement isolation.** M25 reads everything and is read by nothing that decides.
- **Fixed update order per step** (equation System Formalisation equation 3 (SF-3)): map → verify → trust → reconcile → memory → learn → lexicon.

### 2.4 The implemented architecture (Phase 1)

Only a simulator, its infrastructure and one baseline controller exist. The Python package is `code/src/swarmsim/`.

| File | Role | Designed counterpart |
|---|---|---|
| `__init__.py` (Python package initialiser) | Package version 0.1.0 | — |
| `streams.py` | Named, seeded random-number streams; robot seed; thread-pool check | ENVIRONMENT_PLAN §5.1 |
| `config.py` | Configuration loader, validator checks 1–4, derived entries (equation Multi-Agent Verification equation 3 (MAV-3)) | ERROR_CONFIG_LOGGING §3 |
| `maps.py` | Procedural city maps, vehicle placement | EXPERIMENTAL_DESIGN §3 |
| `robot.py` | Motion, energy, death, pose estimate (M04 minimal) | M04 |
| `sensors.py` | Range sensor, line of sight | — |
| `perception.py` | Camera detection emulator (M01 minimal), view quality, stage scores, oracle log-likelihood ratio, calibration fit of calibration factor of the log-likelihood ratio (c_LLR) | M01, Multi-Agent Verification equation 2a (MAV-2a) |
| `calibration.py` | Calibration of the stage-score table calibrated stage-score probability model (p_stage) and of c_LLR; reliability test | MULTI_AGENT_VERIFICATION §3 |
| `channel.py` | Radio channel: link, delivery probability, delay, graph components | SYSTEM_FORMALIZATION §3, §5 |
| `messages.py` | Typed message schema (`MapDelta` only) and wire size | approved design decision 17, structured intelligent communication (D17) |
| `faults.py` | Fault schedule format and active-fault queries | TESTING_STRATEGY §4 |
| `events.py` | Deterministic event queue | REPRODUCIBILITY §1 |
| `simulator.py` | The `ISimulator` (simulator interface; the leading I means interface) facade: `reset`, `step`, `inject`, ground-truth tap | SOFTWARE_INTERFACES §9 |
| `monitoring.py` | M25 skeleton: record schemas, canonical JSON (JavaScript Object Notation), digest, header | M25 |
| `baselines/b1.py` (baseline 1 controller module) | Baseline B1 controller with its own grid map | BASELINE_COMPARISONS B1 |
| `run.py` | Episode runner and command-line entry point; episode metrics | — |
| `experiments.py` | Engineering experiments engineering experiment 1 on baseline detection power (Q3-E1) and engineering experiment 1 on the calibration viewpoint population (Q4-E1) | P1_EXPERIMENTS |

Internal dependencies (who imports whom):

```mermaid
flowchart LR
  streams --> maps
  streams --> calibration
  maps --> robot
  maps --> sensors
  robot --> perception
  sensors --> perception
  sensors --> channel
  faults --> channel
  messages --> channel
  perception --> calibration
  config --> simulator
  maps --> simulator
  robot --> simulator
  sensors --> simulator
  perception --> simulator
  channel --> simulator
  faults --> simulator
  events --> simulator
  streams --> simulator
  calibration --> b1
  channel --> b1
  messages --> b1
  robot --> b1
  sensors --> b1
  simulator --> b1
  b1 --> run
  calibration --> run
  config --> run
  monitoring --> run
  simulator --> run
  run --> experiments
  calibration --> experiments
  perception --> experiments
```

### 2.5 What runs where

- Everything runs in **one Python process** on one machine. The three robots are three `B1Controller` (baseline 1 controller class) objects inside the same process; the simulator is one `Simulator` object ([code/src/swarmsim/run.py](code/src/swarmsim/run.py) `run_episode`).
- There is no network service, no database server and no parallel execution. Robots exchange messages only through the simulated `Channel`.
- Time is simulated: step length dt = 0.5 s, mission length mission end time (T_end) = 300 s, so 600 steps per episode with the engineering configuration.
- The designed system (Phase 11) would run each robot as its own set of ROS 2 (Robot Operating System 2) nodes in its own ROS domain, with Gazebo as physics simulator ([implementation/ROS2_GAZEBO_MIGRATION.md](implementation/ROS2_GAZEBO_MIGRATION.md)). None of that exists.

### 2.6 What is stored where

| Data | Where | Written by | Format |
|---|---|---|---|
| Configuration | `code/configs/engineering_v0.toml` | by hand, except derived and calibrated entries, which are pasted from the tools' output | TOML (Tom's Obvious, Minimal Language) |
| Episode logs | Only in memory, unless `--out DIR` is given: then `header.json`, `main.jsonl`, `ground_truth.jsonl` | `Monitor.write` | JSON Lines (one JavaScript Object Notation record per line) |
| Experiment results | `code/results/Q3-E1.json`, `Q4-E1-k1.json`, `Q4-E1-k2.json` | `python -m swarmsim.experiments … --out` | JSON |
| Design knowledge | Markdown files | team and Claude Code | Markdown |
| Learning state, trust, memory, CRDT replicas | Designed only; **not found in the project** as data | — | — |

`.gitignore` excludes `code/logs/`, so run logs are meant to be regenerated from configuration and seed, not versioned.

### 2.7 External dependencies

| Package | Version in the development environment | Used for | Source |
|---|---|---|---|
| Python | 3.13.9 (documented and confirmed on 2026-11-29); `pyproject.toml` (Python project configuration file) requires ≥ 3.12 | Language | [code/README.md](code/README.md) §1 |
| numpy | 2.2.6 | Arrays, random generators (PCG64, permuted congruential generator, 64-bit) | `requirements/runtime.in` (lower bound ≥ 1.26) |
| scipy | 1.16.2 | Statistics (normal, beta, chi-squared distributions), logistic function | runtime (≥ 1.11) |
| msgpack | 1.1.1 | Message byte counts | runtime (≥ 1.0) |
| pytest | 9.0.3 | Tests | research input list |
| hypothesis, threadpoolctl, statsmodels, pandas, matplotlib | listed in `requirements/research.in` but **not used by any code or test** found in the project | — | — |

No lock file and no container exist. The plan wants Python 3.14 with hash-locked pins ([implementation/ENVIRONMENT_PLAN.md](implementation/ENVIRONMENT_PLAN.md) §3, §4); that is blocked because the package index cannot be reached from the sandbox ([code/README.md](code/README.md) §5).

### 2.8 Tooling and enforcement

| Tool | What it does | File |
|---|---|---|
| Documentation checker | Ten checks over all Markdown: broken links and anchors, placeholders, forbidden predecessor terms, unknown citation keys, Mermaid semicolons, equation-label uniqueness and catalogue match | `tools/doccheck.py`, explained in `tools/README.md` |
| the Claude Code hook event that runs before a tool call (PreToolUse) hook | Before every file edit or shell command made by Claude Code: blocks writes into the predecessor folder (rule 6) and creation of non-Python code or code outside `code/`, `tools/`, `.claude/` (rule 3); fails closed | `.claude/hooks/guard.sh`, `guard.py`, `guard.known_good.py` (byte-identical copy used as fallback) |
| the Claude Code hook event that runs after a tool call (PostToolUse) hook | After every Markdown edit: runs the documentation checker and reports failures | same |
| Permission rules and sandbox | Deny edits to the predecessor; ask before editing hooks and settings; operating-system sandbox limits writes | `.claude/settings.json`, explained in `docs/AUTOMATION_SECURITY.md` |
| Hook test suite | 12 test methods over about 101 hook cases in a throw-away directory tree | `.claude/hooks/test_guard.py` |
| CI workflow | Jobs `doc`, `security`, `main`, `dev`, `ros-floor` (continuous-integration job on the oldest supported robotics Python and NumPy versions); never run because no git repository exists | `.github/workflows/ci.yml` |

A consequence of the hook: a `Dockerfile` in `code/` is blocked, which is one reason the reference container does not exist ([implementation/P1_ACCEPTANCE.md](implementation/P1_ACCEPTANCE.md) row 1).

---

## 3. Mathematical and Computational Models

### 3.0 How to read this section

The project contains two very different kinds of mathematics:

- **Part A (§3.1–§3.10): implemented.** Calculations that exist as Python code in `code/src/swarmsim/` and run today. Each subsection gives the equation exactly as the code computes it, the function that computes it, and what the code does at the edges. Only two of the 83 labelled design equations are implemented: **MAV-2a** (stage log-likelihood ratio) and **MAV-3** (sequential-test thresholds). Everything else in Part A is simulator, calibration, baseline or experiment mathematics decided in Phase 1 (Phase 1 engineering decisions 1 to 8 (P1–P8), [implementation/P1_ENGINEERING_DECISIONS.md](implementation/P1_ENGINEERING_DECISIONS.md)).
- **Part B (§3.11–§3.21): designed, not implemented.** The 83 labelled equations of the mathematical model ([reports/MATHEMATICAL_MODEL_REPORT.md](reports/MATHEMATICAL_MODEL_REPORT.md)), grouped by mechanism file. For these, "the file and function that implements it" is always **not implemented**; the defining Markdown file is named instead, together with the phase that is planned to implement it.
- **Part C (§3.22): statistical and test formulas** used by the plans (tolerances, sample sizes, pilot rules).

**Mathematical function names** used below, written in full once: ln is the natural logarithm, exp the exponential function, sqrt the square root, atan2 the two-argument arctangent, sinc(h) = sin(h)/h, erfc the complementary error function, logit(p) = ln(p/(1 − p)), tr the trace of a matrix, argmax the argument that maximises, clip limits a value to an interval, mod is the remainder after division, sign gives −1, 0 or +1, σ(x) = 1/(1 + e^{−x}) is the logistic function, Φ is the standard normal cumulative distribution function, and Beta⁻¹ is the quantile (inverse cumulative distribution) of the Beta distribution.

Every subsection answers the same questions. To keep the document readable they are written as short labelled lines:
**Purpose** (what it is for) · **Equation** · **Symbols** · **Where** (file and function) · **In → Out** · **Edges** (zero, negative, empty, missing, very large, rounding) · **Order** (what feeds it, what it feeds) · **Alternatives** (only when the project states them).

**What the three PDF files add to the models.** None of the three PDFs contains an equation that is not in the Markdown files. `reports/EXECUTIVE_SUMMARY.pdf` has no equations. `reports/SUPERVISOR_PROPOSAL.pdf` (2026-11-18) contains the older Sequential Probability Ratio Test (SPRT) thresholds A = ln((1 − β_err)/α_err) and B = ln(β_err/(1 − α_err)) without the division by N that the code implements (implemented calculation 2 of this document (IMP-2)), the older diversity law η ← clip(η + κ_D(D* − D̂)) without the online sign estimate of Behavioural Diversity equation 4 (BD-4), the older meeting rule σ(ω_mᵀf)·V̄_change − C_meet > 0 without the W_post·N_reach factor of Adaptive Meeting Protocol equation 1 (MP-1), and φ = −log₁₀(1 − F(Δt)) without the log-domain form of Failure Recovery equation 1 (FR-1). `PROJECT_OVERVIEW_AND_ROADMAP_AR.pdf` (2026-11-25, Arabic) reproduces the current forms of System Formalisation equations 1 to 4 (SF-1 … SF-4), Hybrid Reward Model equations 1 to 7 (RW-1 … RW-7) (including the rank-order centroid (ROC) weights 0.4567, 0.2567, 0.1567, 0.0900, 0.0400 and κ_fp), Contextual Bandits equations 1 to 3 (CB-1 … CB-3), Reinforcement Learning equations 1 to 3 (RL-1 … RL-3), Behavioural Diversity equation 2 (BD-2), BD-4, Adaptive Trust equation 1 (TR-1), Adaptive Trust equation 3 (TR-3), Adaptive Trust equation 4 (TR-4), Adaptive Trust equation 5 (TR-5), Adaptive Knowledge Sharing equation 1 (KS-1), Adaptive Knowledge Sharing equation 3 (KS-3), Knowledge Transfer equation 1 (KT-1), Knowledge Transfer equation 2 (KT-2), Adaptive Strategy Integration equation 1 (SI-1), Adaptive Strategy Integration equation 2 (SI-2), Negotiation and Consensus equation 1 (NC-1), Adaptive Meeting Protocol equation 3 (MP-3), Multi-Agent Verification equation 1 (MAV-1), MAV-3, Multi-Agent Verification equation 7 (MAV-7) and Collaborative Mapping equation 2 (CS-2), all consistent with Part B.

There is **no money in this project**, so no currency rounding exists anywhere. Numeric rounding appears only where stated (integer floors for cells and bins, and floating-point tolerances in tests).

#### Order of calculation in one simulated step (as implemented)

`Simulator.step` in [code/src/swarmsim/simulator.py](code/src/swarmsim/simulator.py) fixes this order. Its docstring states it, and the code follows it.

| # | What happens | Formulas used |
|---|---|---|
| 0 | Before the step, each controller has already acted on the previous observation (`B1Controller.act`): merge delivered maps, update own map, evaluate detections, decide shares, compute a command | §3.8 |
| 1 | Apply faults active at time t (health flags) | §3.6 (implemented calculation 35 of this document (IMP-35), implemented calculation 36 of this document (IMP-36)) |
| 2 | Stamp each outgoing message with the sender's sequence number and send time t | — |
| 3 | Channel decides acceptance and arrival time for every (message, receiver) pair, at time t | §3.6 (implemented calculations of this document 32 to 34 (IMP-32–IMP-34)) |
| 4 | Move every robot in id order | §3.3 (implemented calculations of this document 11 to 14 (IMP-11–IMP-14)) |
| 5 | Advance time: k ← k + 1, t ← k·dt | §3.7 (implemented calculation 39 of this document (IMP-39)) |
| 6 | Apply faults again at the new time | §3.6 |
| 7 | Sense: pose estimate, range scan, camera detections | §3.3 (implemented calculation 15 of this document (IMP-15)), §3.4 |
| 8 | Deliver every queued message with arrival time ≤ t; a dead receiver's messages are dropped and logged as `receiver_dead` | §3.7 (implemented calculation 38 of this document (IMP-38)) |
| 9 | Record the communication graph | §3.6 (implemented calculation 37 of this document (IMP-37)) |

At episode end, `episode_metrics` computes the metrics (§3.9), and the monitor computes the digest (§3.10).

---

### 3.1 Configuration and derived values

#### IMP-1. Domain checks of configuration values

- **Purpose.** Reject any configuration value outside the domain stated by the mechanism file before step 0 (validator check 3 of [architecture/ERROR_CONFIG_LOGGING.md](architecture/ERROR_CONFIG_LOGGING.md) §3.4).
- **Equation.** A value passes spec `int>=k` iff it is an integer, not a boolean, and ≥ k; `>0` iff a finite number > 0; `>=0` iff finite and ≥ 0; an interval such as `(0,1]` iff finite and inside it, with round or square brackets meaning open or closed; `(-inf,inf)` iff finite; `table` iff a non-empty list of non-empty lists of finite non-boolean numbers; `str` iff a non-empty string; `bool` iff a boolean.
- **Where.** `config.check_domain(value, spec)`; specs are collected per module in each module's `REQUIRED_ENTRIES` and merged by `config.merge_required`.
- **In → Out.** (value, spec) → `None` if valid, else an error message.
- **Edges.** not a number (NaN) and ±∞ fail every numeric spec. `True` is rejected for integer specs even though Python treats it as 1. An unknown spec string raises `ValueError` (a programming error, not a configuration error). If two modules declare different specs for the same entry, `merge_required` raises `ValueError`.
- **Order.** Runs inside `Config.validate`, after checks 1 (missing or unknown entries, source class, procedure format) and 2 (derived entries), before any simulation.

#### IMP-2. Error-rate shares and sequential-test thresholds (equation MAV-3, implemented)

- **Purpose.** Turn the team error requirements into the thresholds of Wald's Sequential Probability Ratio Test (SPRT). The upper threshold A^SPRT is what baseline B1 compares each detection against.
- **Equation.**
  ```
  α^rob = α_err / N          β^rob = β_err / N
  A^SPRT = ln( (1 − β^rob) / α^rob )
  B^SPRT = ln( β^rob / (1 − α^rob) )
  ```
- **Symbols.** α_err: allowed probability that a decoy is ever confirmed by the team (false confirmation); β_err: allowed probability that a real target is ever rejected (false rejection); N: number of robots; α^rob, β^rob: each robot's Bonferroni share; ln: natural logarithm.
- **Where.** `config.DERIVED` (four lambda rules), `config.derive` (writes them), `Config._check_derived` (check 2: stored value must equal the recomputation exactly).
- **In → Out.** α_err = 0.05, β_err = 0.10, N = 3 → α^rob = 1/60 = 0.016667, β^rob = 1/30 = 0.033333, A^SPRT = ln 58 = 4.0604, B^SPRT = ln(2/59) = −3.3844 (values stored in the configuration, class D, procedure `MAV-3`).
- **Edges.** `derive` refuses N < 1, α_err or β_err outside (0, 1), and α^rob + β^rob ≥ 1 (which would make B ≥ A); this guard was added after independent finding independent quality-assurance finding 1, the missing domain guard of the derivation tool (F-1). `validate` check 3 additionally rejects α^rob + β^rob ≥ 1. Check 2 uses exact floating-point equality, so a hand-typed rounded value such as 4.06 is rejected. Missing inputs make check 2 report "cannot recompute".
- **Order.** Inputs are requirement entries; outputs feed B1's confirmation rule (implemented calculation 46 of this document (IMP-46)). B^SPRT is required by B1's entry list but never used by B1.
- **Alternatives.** The earlier form without division by N was replaced by clarification 13, error-rate design (CL-13) (audit round 2 of the mathematical verification, 17 findings numbered #1 to #17 (A19) #4) so that the team-level bound α_W holds ([mathematical_model/MULTI_AGENT_VERIFICATION.md](mathematical_model/MULTI_AGENT_VERIFICATION.md) §4).

#### IMP-3. Configuration content hash

- **Purpose.** Identify the configuration of a run.
- **Equation.** `content_hash = SHA-256( JSON(raw, keys sorted, separators "," and ":", non-ASCII kept, NaN forbidden) )` as a hexadecimal string. Secure Hash Algorithm, 256-bit (SHA-256) is the Secure Hash Algorithm with a 256-bit output.
- **Where.** `Config.__init__`.
- **Edges.** The hash is over the parsed TOML, not the file bytes. Comments, whitespace and entry order in the file therefore do not change it (inference from the code). `Config.view` keeps the full configuration's hash.
- **Alternatives.** [implementation/ENVIRONMENT_PLAN.md](implementation/ENVIRONMENT_PLAN.md) §2.1 says "SHA-256 of the file bytes"; the code differs (see §5).

### 3.2 Random streams and scenario identity

#### IMP-4. Named random streams

- **Purpose.** Each source of randomness has its own reproducible stream, so adding or changing one never shifts another ([implementation/ENVIRONMENT_PLAN.md](implementation/ENVIRONMENT_PLAN.md) §5.1).
- **Equation.** `stream(name, robot) = Generator(PCG64(SeedSequence(master_seed, spawn_key = (i,) or (i, robot))))`, with i the fixed index of the name in `STREAM_TABLE` (version 1.0): map_generation 0, target_placement 1, sensor_noise 2 (per robot), channel 3, failure_injection 4, robot_seed 5 (per robot), learner_exploration 6 (per robot), cbba_tiebreak 7 (per robot), perception 8 (per robot), pose_noise 9 (per robot), calibration 10.
- **Where.** `streams.seed_sequence`, `streams.StreamFactory.generator`.
- **Edges.** A negative, non-integer or boolean master seed raises `StreamError`. Asking for a per-robot stream without a robot id (or the reverse), an unknown name, or the same stream twice in one run raises `StreamError`. Python's `hash()` and global random state are never used.
- **Order.** Created in `Simulator.reset`: target_placement, channel, pose_noise per robot, sensor_noise per robot, perception per robot. The calibration stream is used only by calibration procedures (fix of Phase 1 defect 14, calibration shared a run random stream (E14)). failure_injection, robot_seed, learner_exploration and cbba_tiebreak are reserved and unused by any run (learner_exploration is used by one test).

#### IMP-5. Robot seed ζ_i

- **Equation.** `ζ_i = (hi << 32) | lo`, where (hi, lo) are the first two 32-bit words of the `robot_seed` stream's state for robot i.
- **Where.** `streams.robot_seed`. **Not used by the simulator or B1**; tested only.

#### IMP-6. Map seed per family

- **Purpose.** A map depends only on (family, index), never on the run seed, and the four data partitions never share a map.
- **Equation.** `map_seed = start(family) + index`, with ranges train [0, 1 000 000), validation [1 000 000, 2 000 000), test [2 000 000, 3 000 000), pilot [3 000 000, 4 000 000). The map generator then uses stream `map_generation` of that seed.
- **Where.** `maps.map_seed`.
- **Edges.** Unknown family, negative index, index ≥ 1 000 000 or a non-integer index raise `MapError`.

#### IMP-7. Scenario identifier

- **Equation.** `scenario_id = "<family>-<index>-" + (first 8 hex characters of SHA-256(repr(faults)) or "nofault")`.
- **Where.** `simulator.Scenario.scenario_id`. Used in the run header and the run identifier (implemented calculation 49 of this document (IMP-49)).

### 3.3 City map, vehicles and robot motion

#### IMP-8. Street and block bands with exact bounds

- **Purpose.** Along each axis, lay out street, block, street, …, street so that every street width lies in [street_width_min, street_width_max] and every block size in [block_size_min, block_size_max]; the map starts and ends with a street. An earlier version could make the last street 13 cells wide against a maximum of 4 (Phase 1 defect 4, last street band exceeded its bound (E4)).
- **Equation.** A feasibility table over remainders r = 1 … L (L = map length in cells):
  ```
  ok[r] = ∃ w ∈ W, b ∈ Bk : (w = r)  or  (r − w − b ≥ 1 and ok[r − w − b])
  ```
  where W = {street_width_min … street_width_max} and Bk = {block_size_min … block_size_max}. Then, from cursor 0: draw a street width uniformly among the widths that keep the remainder completable, mark it as street; stop if the axis is full; draw a block size uniformly among sizes b with ok[remainder − b] true; repeat.
- **Where.** `maps._bands(rng, length, p)`.
- **In → Out.** Axis length, bounds, random generator → boolean street mask.
- **Edges.** If ok[L] is false, `MapError` ("no street/block sequence fits"). If a minimum exceeds its maximum, `generate_map` raises `MapError` first. Uniform draws use `rng.integers(len(choices))` (integer draw of a random-number generator).
- **Order.** Rows first, then columns, from the same `map_generation` stream; then implemented calculation 9 of this document (IMP-9).

#### IMP-9. Block contents, regions and the depot

- **Purpose.** Turn the street grid into a city with buildings, parking lots with occluders, and alleys.
- **Equation (per block, in row-major order).** With probability p_parking the block becomes PARKING (free), and each inner cell becomes an occupied occluder with probability occluder_density, except a one-cell free margin on all four sides. Otherwise, with probability p_alley, an alley of width aw = min(alley_width, block_height − 2, block_width − 2) is cut through the middle, horizontally or vertically with a fair coin (only if aw ≥ 1). Otherwise the block stays BUILDING (occupied). Street cells are free.
- **Depot.** The first n_robots reachable street cells of the top street row, taken every second cell: depot_i = row_cells[2·i].
- **Where.** `maps.generate_map`.
- **Edges.** No street cell ⇒ `MapError`. Fewer than n_robots depot cells ⇒ `MapError` ("map too small"). The fair coin for the alley orientation is marked in the code as a shortcut. Arrays are made read-only.
- **Regions.** BUILDING = 0, STREET = 1, PARKING = 2, ALLEY = 3.

#### IMP-10. Reachability (flood fill)

- **Equation.** reachable = all free cells 4-connected (up, down, left, right) to a start cell, by breadth-first search.
- **Where.** `maps._flood`. In `generate_map` the start is the first street cell; in `with_objects` and `place_objects` it is depot[0].
- **Edges.** If the start cell is occupied, nothing is reachable.

#### IMP-11. Vehicle placement that never disconnects the map (engineering decision P8)

- **Purpose.** Place real targets and decoys as physical obstacles without cutting off any street, alley or parking cell.
- **Equation.** Candidates = reachable, non-depot cells whose region weight is > 0 (weights: street 1.0, parking 2.0, alley 1.0). Repeat until n_targets + n_decoys cells are chosen: draw one candidate with probability weight / ∑ weights (without replacement); tentatively occupy it; keep it only if the flood fill from depot[0] reaches exactly (n_reach − already_chosen − 1) cells; otherwise free it again (it is not eligible).
- **Where.** `maps.place_objects`, then `maps.with_objects` marks the chosen cells occupied and recomputes reachability.
- **In → Out.** Base map, target parameters, `target_placement` stream → tuple of `PlacedObject`.
- **Edges.** If candidates run out before enough objects are placed, `MapError`. The first n_targets chosen objects are real (object ids 0 … n_targets − 1), the rest are decoys. Candidate order is row-major, so it is deterministic.

#### IMP-12. Vehicle attributes

- **Equation.** Each real target draws (colour, plate prefix) uniformly from {0 … n_attribute_values − 1}². Each decoy copies the attributes of a uniformly chosen real target, "to stress verification"; with no real targets, decoys draw their own.
- **Where.** `maps.place_objects`. Attributes are logged as ground truth but **not used by any calculation** in Phase 1 (inference from the code: no reader of `attributes` exists other than the placement log).

#### IMP-13. Command limits and sub-steps

- **Purpose.** Bound the motion command and never skip an occupied cell.
- **Equation.** v = clip(v_cmd, −v_max, v_max), ω = clip(ω_cmd, −ω_max, ω_max); both are 0 if the robot is immobile. Number of sub-steps n = max(1, ⌈ |v|·dt / (0.5 · cell_size) ⌉).
- **Where.** `robot.move`.
- **Edges.** A non-finite command raises `ValueError`. A dead robot returns its state unchanged with distance 0 and energy 0.

#### IMP-14. Unicycle motion in a numerically stable form

- **Purpose.** Integrate differential-drive motion exactly for a constant (v, ω) over one sub-step without cancellation when ω is near 0 (Phase 1 defect 7, motion cancellation near zero turn rate (E7): error up to 6.2·10⁻⁷ m before the fix).
- **Equation.**
  ```
  h = ω·dt / 2
  s = v·dt·sinc(h),   sinc(h) = sin(h)/h,  or 1 − h²/6 + h⁴/120 if |h| < 10⁻⁴
  x' = x + s·cos(θ + h)
  y' = y + s·sin(θ + h)
  θ' = wrap(θ + ω·dt),   wrap(a) = ((a + π) mod 2π) − π
  ```
- **Symbols.** (x, y): position in metres; θ: heading in radians; v: speed; ω: turn rate; dt: duration of the sub-step.
- **Where.** `robot.integrate`, `robot._sinc`, `robot.wrap`.
- **Edges.** At ω = 0 the formula is exactly the straight line. The Taylor branch has truncation error below h⁶/5040. wrap maps any angle into [−π, π).
- **Alternatives.** The textbook form v/ω·(sin(θ + ω dt) − sin θ) was replaced because it cancels near ω = 0.

#### IMP-15. Collision stop, distance and energy (engineering decision P1)

- **Purpose.** Charge travel, turning and time separately, and stop at the last free point.
- **Equation (per step).**
  ```
  for each of the n sub-steps:  (x', y', θ') = integrate(x, y, θ, v, ω, dt/n)
      if cell(x', y') is not free:  collided = true, stop
      Δs += |v|·dt/n            (arc length, not chord; defect E16)
      rot += |ω|·dt/n           (integrated |ω|, not wrapped heading change; defect E6)
  ΔE = e_move·Δs + e_turn·rot + e_idle·dt
  battery' = battery − ΔE ;  alive' = (battery' > 0)
  ```
- **Symbols.** e_move = 10 per metre, e_turn = 2 per radian, e_idle = 1 per second (engineering values with procedure id engineering placeholder procedure: an uncalibrated value, refused in evaluation configurations (ENG-0), that is uncalibrated placeholders); battery_capacity = 10 000.
- **Where.** `robot.move`.
- **Edges.** The idle term is charged for the whole dt even if the robot collided or is immobile. Battery may become negative; "dead" means battery ≤ 0. A collision on the first sub-step leaves the robot where it was. Cells outside the map are not free.
- **Order.** Feeds the ground-truth `pose` records, total distance and total energy (implemented calculation 47 of this document (IMP-47)).
- **Alternatives (stated).** A quadratic drag term, a motor-current model, and distance-only energy were rejected ([implementation/P1_ENGINEERING_DECISIONS.md](implementation/P1_ENGINEERING_DECISIONS.md) Phase 1, Python simulation foundation (P1)).

#### IMP-16. Pose estimate (module M04, minimal)

- **Equation.** x̂ = x + σ_xy·e₀, ŷ = y + σ_xy·e₁, θ̂ = wrap(θ + σ_θ·e₂), with e₀, e₁, e₂ independent standard normal draws from the robot's `pose_noise` stream; battery and health flags are passed exactly.
- **Where.** `robot.estimate`. σ_xy = 0.05 m, σ_θ = 0.01 radians (rad).
- **Edges.** Always draws three normals, so the number of draws never depends on the state (determinism). Robot-side code receives only this estimate, never the true pose.

### 3.4 Sensing and perception

#### IMP-17. Range-sensor beam directions

- **Equation.** If n_beams > 1: angles = linspace(−fov/2, fov/2, n_beams), excluding the end point when fov = 2π (so beams do not duplicate); if n_beams = 1: one beam at angle 0. Angles are relative to the heading.
- **Where.** `sensors.beam_angles`. Configuration: 36 beams, fov 2π, so beams every 10 degrees (°).

#### IMP-18. Ray casting with hit refinement

- **Purpose.** Find the distance to the first occupied cell along each beam with an error far below the range noise.
- **Equation.** Sample points at t = step, 2·step, … ≤ r_max, with step = 0.25·cell_size; the first sample inside an occupied cell (or outside the map) is a hit. The hit distance is then refined by 20 bisection steps between the last free sample and the first occupied one. True range = refined distance if hit, else r_max.
- **Where.** `sensors.cast`.
- **Edges.** Cells outside the map count as occupied, so a beam leaving the map "hits" the edge. Bisection error ≤ 0.25·cell_size / 2²⁰ ≈ 2.4·10⁻⁷ m. A documented shortcut: a beam that clips a cell corner along a chord shorter than one marching step can miss that cell; the code comment proposes an exact grid traversal (DDA, digital differential analyser) as the upgrade.

#### IMP-19. Range noise

- **Equation.** measured = clip(true + σ_r·e, 0, r_max) if the beam hit, else measured = r_max with no noise; one normal draw e per beam regardless of hit.
- **Where.** `sensors.scan`. σ_r = 0.05 m, r_max = 8 m.
- **Edges.** Clipping keeps ranges in [0, r_max]. A robot that is dead or has a range-sensor fault returns empty arrays (`Simulator._observe`).

#### IMP-20. Occluding cells and line of sight

- **Equation.** Sample the segment between two points at n − 1 interior points, n = max(1, ⌈d / (0.25·cell_size)⌉); n_occ = number of distinct occupied cells hit by those samples, excluding the two end cells. Line of sight ⇔ n_occ = 0.
- **Where.** `sensors.occluding_cells`, `sensors.line_of_sight`.
- **Edges.** Two points in the same or adjacent cells give 0. Out-of-map samples count as occupied.
- **Order.** Used by the camera (implemented calculation 21 of this document (IMP-21)) and by the channel (implemented calculation 32 of this document (IMP-32)).

#### IMP-21. Camera visibility and detection

- **Purpose.** Decide which objects a robot detects in one step.
- **Equation.** For each object (in object-id order): true range r = ‖object − robot‖, bearing b = wrap(atan2(Δy, Δx) − θ). Visible iff r ≤ r_cam (6 m), |b| ≤ φ_cam/2 (φ_cam = 120°) and line of sight. For a visible object the code always draws u ~ Uniform(0, 1), four stage scores (implemented calculation 23 of this document (IMP-23)) and two normals (implemented calculation 24 of this document (IMP-24)); it is detected iff u < p_detect (0.8).
- **Where.** `perception.detect`.
- **In → Out.** Robot state, objects, physical map, stage model, parameters, time, `perception` stream → list of `Detection` (robot id, time, four scores, measured range and bearing, viewpoint bin) and, separately, the ground-truth object ids (passed to the monitor only).
- **Edges.** Dead robot or camera fault ⇒ no detections and no draws. Vehicles are obstacles, so one vehicle can hide another (Phase 1 engineering decision 8, vehicles as obstacles (Phase 8, verification and fault tolerance (P8))). The robot uses the **true** pose here (the camera is a ground-truth emulator), while B1 places the detection in the world using its **estimated** pose (implemented calculation 45 of this document (IMP-45)).

#### IMP-22. View quality (engineering decision P3)

- **Purpose.** Make evidence weaker with distance and towards the image edge, so that calibrating "binned by range and viewing angle" (as MULTI_AGENT_VERIFICATION §3 requires) has content.
- **Equation.**
  ```
  v(r, b) = max(0, 1 − r / r_cam) · (1 − β_off · min(1, |b| / (φ_cam / 2)))
  ```
- **Symbols.** r: true range; b: true bearing in the camera frame; r_cam: camera range; φ_cam: camera field of view; β_off = 0.5: off-axis degradation.
- **Where.** `perception.view_quality`.
- **Edges.** v ∈ [0, 1]; v = 1 at the camera centre, 0 at or beyond r_cam; at the image edge v is halved. The `min(1, …)` clamp is in the code but not in the documented formula; it only matters for bearings outside the field of view, which the detector already excludes.
- **Alternatives (stated).** Range-independent scores (rejected: makes binning meaningless); variance growing with range (would change the log-likelihood ratio (LLR) to unequal variances; deferred); target-orientation angle (objects have no orientation in P1).

#### IMP-23. Stage scores

- **Purpose.** Emulate the four perception stages of the predecessor pipeline: detector (det), plate similarity (plate), appearance (app), track consistency (trk).
- **Equation.** For stage k: s_k ~ Normal(mean_k, σ_k²) with
  ```
  mean_k = μ_decoy,k                                   for a decoy
  mean_k = μ_decoy,k + v · (μ_real,k − μ_decoy,k)      for a real target
  ```
- **Values.** μ_real = (1.0, 0.8, 0.8, 0.6), μ_decoy = (0, 0, 0, 0), σ = (1, 1, 1, 1), all ENG-0.
- **Where.** `GaussianStageModel.mean`, `.sample`.
- **Edges.** At v = 0 a real target is statistically indistinguishable from a decoy.

#### IMP-24. Measured range and bearing of a detection

- **Equation.** r_m = max(0, r + σ_pos·e₀), b_m = wrap(b + σ_brg·e₁) with σ_pos = 0.2 m and σ_brg = 0.02 rad.
- **Where.** `perception.measure`.

#### IMP-25. Viewpoint bin

- **Purpose.** Quantise the measured relative pose so that calibration and (in the design) the independence discount Multi-Agent Verification equation 2b (MAV-2b) work per viewpoint.
- **Equation.** range_bin = ⌊r_m / 2.0⌋ (integer division), bearing_bin = ⌊(b_m + π) / (2π) · 8⌋ mod 8.
- **Where.** `perception.viewpoint_bin`.
- **Edges.** With a 120° camera only bearing bins 2–5 occur; range bins 0–2 occur, and 3 only when noise pushes the measured range past 6 m. That is why the stored calibration has 14 bins (all 12 of bins 0–2 × 2–5, plus (3, 3) and (3, 4)) (inference from the configuration and the formula).

#### IMP-26. Oracle stage log-likelihood ratio (closed form of MAV-2a)

- **Purpose.** Reference value for tests and calibration diagnostics; **not used by robots** (Phase 1 engineering decision 5, no oracle density for the baseline (Phase 5, intelligent communication (P5))).
- **Equation.** For equal-variance Gaussians at known view quality v:
  ```
  LLR = c_LLR · ∑_k ((μ1_k − μ0_k) / σ_k²) · (s_k − (μ1_k + μ0_k) / 2)
  μ1_k = μ_decoy,k + v·(μ_real,k − μ_decoy,k),  μ0_k = μ_decoy,k
  ```
- **Where.** `GaussianStageModel.llr`; `llr_from_densities` computes the same quantity from log densities as an independent check.
- **Edges.** c_LLR must lie in (0, 1], else `ValueError`. Scores must be four finite numbers, else `ValueError`. At v = 0 the LLR is exactly 0.

### 3.5 Calibration of the perception model (procedures CAL-PSTAGE-1 and CAL-CLLR-1)

#### IMP-27. Calibration sampling (emulation)

- **Purpose.** Produce labelled detections at viewpoints uniformly spread over the camera's visible region.
- **Equation.** For each of n_samples = 20 000 samples: r ~ Uniform[0, r_cam), b ~ Uniform[−φ_cam/2, φ_cam/2], real with probability prior_real = 0.5, v = v(r, b), scores from IMP-23, then (r_m, b_m) from IMP-24 and the viewpoint bin from implemented calculation 25 of this document (IMP-25).
- **Where.** `calibration.emulate(model, p, n, prior_real, seed)` using the dedicated `calibration` stream of the given seed (900 001 for calibration procedure 1 of the stage-score model (CAL-PSTAGE-1), 900 002 for calibration procedure 1 of the log-likelihood-ratio factor (CAL-CLLR-1)).
- **Edges.** The calibration stream is never used by a run, so calibration randomness can never coincide with a run that has the same master seed (defect E14).

#### IMP-28. Binned stage model with pooled standard deviation (CAL-PSTAGE-1)

- **Purpose.** The calibrated p_stage that robots use instead of the true generating densities.
- **Equation.** For each viewpoint bin with at least n_min = 30 real and 30 decoy samples:
  ```
  μ1 = mean of real scores,  μ0 = mean of decoy scores   (per stage)
  σ  = sqrt( (∑ (real − μ1)² + ∑ (decoy − μ0)²) / (n_real + n_decoy − 2) )   (pooled within-class)
  ```
  Bins with fewer samples, or with any σ ≤ 0, are left out.
- **Where.** `calibration.fit_binned`; stored as configuration rows `[range bin, bearing bin, n_real, n_decoy, μ1 ×4, μ0 ×4, σ ×4]` (16 numbers, `calibration.ROW`) by `BinnedStageModel.to_rows`, read back by `from_rows`.
- **Edges.** `from_rows` rejects rows of the wrong length, duplicate bins and non-positive σ.

#### IMP-29. Binned log-likelihood ratio used by robots (MAV-2a as implemented)

- **Equation.**
  ```
  LLR_e = c_LLR · ∑_k ((μ1_k − μ0_k) / σ_k²) · (s_k − (μ1_k + μ0_k) / 2)    using the bin of the detection
  LLR_e = 0                                                                 if the bin is not calibrated
  ```
- **Where.** `BinnedStageModel.llr(scores, vbin, c_llr)` (viewpoint bin).
- **Edges.** An uncalibrated bin gives exactly 0, which "can never move the SPRT statistic". c_LLR outside (0, 1] or malformed scores raise `ValueError`. With the stored engineering values the largest single-detection LLR observed is about 1.75 ([code/README.md](code/README.md) §4).
- **Order.** Feeds B1's confirmation rule (IMP-46) and the experiment statistics.

#### IMP-30. Calibration factor c_LLR (CAL-CLLR-1, engineering decision P4)

- **Purpose.** Shrink over-confident LLRs so that predicted probabilities match observed frequencies.
- **Equation.** Maximum-likelihood slope c of the one-parameter logistic model
  ```
  P(real | e) = σ(λ₀ + c · LLR_e),   σ(x) = 1 / (1 + e^{−x}),   λ₀ = ln(prior / (1 − prior))
  ```
  found by Newton's method from c = 1:
  ```
  p = σ(λ₀ + c·L);  score = ∑ (y − p)·L;  info = ∑ p(1 − p)·L²;  c ← c + score / info
  ```
  until |step| ≤ 10⁻¹² · max(1, |c|) (at most 100 iterations). Wald interval: c ± z_{1−a/2} / sqrt(info) at level a = 0.05. Stored value: min(1, ĉ).
- **Symbols.** L: LLRs of the pilot samples computed with c = 1; y: 1 for real, 0 for decoy.
- **Where.** `perception.fit_c_llr`; orchestrated by `calibration.calibrate`.
- **In → Out.** Pilot LLRs and labels → `Calibration(c_hat, ci, level, n)`; the configuration stores the clipped value 0.9770389814973887 (procedure `CAL-CLLR-1@pilot` (calibration-factor procedure 1 run on the pilot data partition)).
- **Edges.** Fewer than 2 samples, mismatched shapes or labels other than 0/1 raise `ValueError`. If no sample has an LLR sign opposite to its label, the data are separable and the maximum is at infinity: `ValueError`. Zero Fisher information (all LLRs 0): `ValueError`. No convergence in 100 iterations: `ValueError`. The estimate is not clipped inside the function; the caller clips at 1.
- **Alternatives (stated).** Binned least squares on the reliability diagram (bin-dependent), isotonic regression (not a single factor), Platt scaling with an intercept (would absorb the prior that MAV-7 keeps out of the test statistic).

#### IMP-31. Reliability test (Hosmer–Lemeshow type)

- **Purpose.** Check on fresh data that calibrated probabilities match frequencies.
- **Equation.** Ten equal-width probability bins on [0, 1]. For each non-empty bin with E = ∑ p (expected count), O = ∑ y (observed count), n = bin size:
  ```
  statistic = ∑ (O − E)² / (E · (1 − E/n))     over bins with E(1 − E/n) > 0
  p-value   = 1 − F_χ²(statistic; dof),  dof = number of such bins
  ```
- **Where.** `calibration.reliability`.
- **Edges.** Empty bins report NaN means and are skipped. dof = 0 gives p-value 1.
- **Order.** Used by the validation test on fresh seed 900 003 (with a negative control that must fail) and by experiment Q4-E1.

### 3.6 Radio channel and faults

#### IMP-32. Link availability

- **Equation.** ℓ_ij = 1 iff both robots are alive, their distance d ≤ R_comm (20 m), and no active partition fault puts them in different groups; otherwise 0.
- **Where.** `Channel.link`.

#### IMP-33. Delivery probability (engineering decision P2)

- **Purpose.** Make delivery fall continuously with distance and with walls between robots.
- **Equation.**
  ```
  q_ji = (1 − p_loss) · f(d) · a_occ^{n_occ} · (1 − p_extra)
  f(d) = 1 − (d / R_comm)^{b_d}  for d < R_comm,  0 otherwise
  ```
- **Symbols.** p_loss = 0.1: base loss; b_d = 2: distance exponent; a_occ = 0.8: attenuation per occluding cell; n_occ: occluding cells on the segment (implemented calculation 20 of this document (IMP-20)); p_extra: loss added by active loss faults (IMP-36).
- **Where.** `channel.distance_factor`, `Channel.quality`.
- **Edges.** f(0) = 1, f(R_comm) = 0, continuous and non-increasing. Each wall cell multiplies delivery by 0.8, so 10 cells of building give about 0.11. b_d → ∞ would recover a hard cut-off, b_d = 1 a linear fall.
- **Alternatives (stated).** Hard cut-off (previous), log-distance path loss with a signal-to-noise threshold (needs radio parameters the project has not chosen), a bursty Gilbert–Elliott channel (deferred).

#### IMP-34. Acceptance and delay of one transmission

- **Equation.** For every (message, receiver) pair, in (sender, sequence) order and receivers in id order (self excluded), draw u ~ Uniform(0, 1) and e ~ Exp(1) **always**. If ℓ = 0: outcome `no_link`. Else if u ≥ q: `lost`. Else accepted, arrival = t_send + d_min + (d̄ − d_min)·e with d_min = 0.5 s, d̄ = 1.0 s.
- **Where.** `Channel.transmit`.
- **Edges.** `Channel` refuses d_min < dt (so delivery is at least one step later) and d̄ < d_min. Unknown sender or destination raises `ValueError`. Because the two draws happen even without a link, link changes never shift later draws. "Accepted" is not "delivered": a receiver that is dead at arrival time drops the message (Phase 1 defect 1, message to a dead receiver recorded as delivered (E1)).

#### IMP-35. Partition separation

- **Equation.** separated(i, j, t) is true iff some active partition fault has i and j in different groups.
- **Where.** `FaultState.separated`. A robot in no group of an active partition raises `FaultError` (validation should have prevented it).

#### IMP-36. Combined extra loss of several loss faults

- **Equation.** p_extra = 1 − ∏_f (1 − extra_loss_f) over active loss faults that apply to the link (a fault with no robot list applies to every link; otherwise to links touching a listed robot).
- **Where.** `FaultState.extra_loss`. Two faults of 0.5 give 0.75.

#### IMP-37. Communication graph and connected components

- **Equation.** E_t = {(i, j), i < j : ℓ_ij = 1}; components by union-find with path halving, returned sorted.
- **Where.** `Channel.graph`, `channel.components`. The graph is logged each step; components are only used in tests.

#### IMP-38. Fault activity and health flags

- **Equation.** A fault is active iff t_start ≤ t < t_end (t_end = ∞ if absent). Each step: alive = (battery > 0) and no active "dead" failure; mobile = no active "immobile" failure; range_ok, camera_ok = no active sensor fault of that kind.
- **Where.** `Fault.active`, `Simulator._apply_faults`; schedules parsed and validated by `faults.parse_fault` / `parse_schedule` / `validate_fault`.
- **Edges.** Validation rejects unknown keys, t_start < 0, t_end ≤ t_start, robot ids outside [0, N) or duplicated, a "dead"/"immobile" mode or sensor kind missing, extra_loss outside [0, 1], and partitions that do not split all robots into ≥ 2 non-empty groups. **Inference:** because alive is recomputed every step, a "dead" fault with a finite t_end revives the robot when it ends; no document states whether that is intended.

### 3.7 Simulator bookkeeping

#### IMP-39. Simulation time

- **Equation.** t = k · dt after k steps (not repeated addition, so no rounding accumulates). The run ends when t ≥ T_end.
- **Where.** `Simulator.step`, `Simulator.done`.

#### IMP-40. Event queue order

- **Equation.** Events are ordered by (time, robot index, event-type index, insertion sequence); `pop_until(t)` returns all events with time ≤ t in that order.
- **Where.** `events.EventQueue`. Event types: delivery 0, fault_start 1, fault_end 2; only deliveries are ever pushed (faults are evaluated by time instead).
- **Edges.** NaN or negative time and unknown types raise `ValueError`. The sequence number makes the order total, so payloads are never compared.

#### IMP-41. Message size

- **Equation.** size = number of bytes of msgpack(payload.to_wire()) with binary types enabled.
- **Where.** `messages.wire_size`. Only `MapDelta` exists; the wire form is {"cells": [...], "vals": [...], "full": bool}.

### 3.8 Baseline B1 controller

B1 is "independent greedy frontier exploration: each robot goes to its nearest frontier, shares the map, and treats a single detection with Λ ≥ A^SPRT as Confirmed" ([experiments/BASELINE_COMPARISONS.md](experiments/BASELINE_COMPARISONS.md)). It receives only its observation, its delivered messages, the map shape and cell size, and a robot-side configuration view (defects Phase 1 defect 2, controllers received the true map (E2) and Phase 1 defect 15, controllers received the whole configuration (E15)).

#### IMP-42. Own occupancy evidence (log-odds map adapter)

- **Purpose.** A robot-side map in which a single wrong hit is corrected by later free observations (Phase 1 defect 13, map adapter never cleared occupied cells (E13): the first adapter never cleared "occupied", blocked streets and made the earlier coverage 0.66 an artifact).
- **Equation.** For every scan, using the **estimated** pose: cells crossed by a beam at sample distances t < range − step (step = 0.25·cell_size), plus the robot's own cell, get L ← L + l_miss; the cell at distance range + 0.5·step of every hit beam (excluding the own cell) gets L ← L + l_hit; then L ← clip(L, −l_clamp, l_clamp). A cell's own state is OCCUPIED if L > 0, FREE if L ≤ 0 and seen, UNKNOWN if never seen.
- **Values.** l_hit = 0.85, l_miss = −0.4, l_clamp = 3.5 (ENG-0, class T).
- **Where.** `GridMap.integrate_scan`, `GridMap.own_state`.
- **Edges.** Requires l_hit > 0 > l_miss and l_clamp > 0. Cells outside the grid are ignored. A wrong hit (+0.85) followed by three pass-throughs (−1.2) is FREE again (unit test). The code takes the unique set of cells over all beams (`np.unique` (the NumPy (Numerical Python) unique-values function) in `_flat`), so in one scan a cell receives l_miss at most once and l_hit at most once, however many beams touch it; a cell crossed by one beam and hit by another receives both (reading of the code).

#### IMP-43. Peer layer and planning view

- **Equation.** For each sender, keep the latest reported value per cell, where "latest" means the highest message sequence number (`merge` updates a cell only if the stored seq < new seq). Peers combine to OCCUPIED if any peer reports occupied, otherwise FREE if any reports free, otherwise UNKNOWN. Planning view = own state where the robot has its own evidence, otherwise the combined peer layer.
- **Where.** `GridMap.merge`, `GridMap.grid`.
- **Edges.** A cell index ≥ grid size raises `ValueError`. Reordered deliveries cannot roll a cell back; the result does not depend on delivery order (property test).

#### IMP-44. Map sharing schedule (engineering decision P7)

- **Equation.** At observation time t: if t − last_full ≥ 30 s, broadcast a full snapshot of all own seen cells and reset both timers; else if t − last_share ≥ 5 s, broadcast the cells whose own state changed since the last share (only if non-empty) and reset the share timer.
- **Where.** `B1Controller.act`, `GridMap.delta`, `GridMap.snapshot`.
- **Edges.** The first step (timers at −∞) sends a full snapshot. A robot shares only its own evidence, never peer cells. There are no acknowledgements or retransmissions.

#### IMP-45. Frontier path and motion command

- **Equation.** Frontier = a cell other than the start that has an UNKNOWN 4-neighbour; breadth-first search over FREE cells (the start counts as free) returns the shortest cell path to the nearest frontier. The path is kept while its goal is still a frontier and no path cell after the first is OCCUPIED; otherwise it is recomputed. Steering towards the next path cell (or the one after, if within 0.3 m):
  ```
  err = wrap(atan2(ty − y, tx − x) − θ)
  ω = clip(k_heading · err, −ω_max, ω_max)      k_heading = 2
  v = v_max  if |err| < heading_tolerance (0.5 rad),  else 0
  ```
- **Where.** `GridMap.frontier_path`, `B1Controller._drive`, `_is_frontier`.
- **Edges.** No frontier ⇒ command (0, 0) (the robot idles). Start outside the grid ⇒ no path.

#### IMP-46. Hypotheses and the single-detection confirmation rule

- **Purpose.** B1's (deliberately weak) verification.
- **Equation.** World position of a detection from the **estimated** pose: (bx, by) = (x̂ + r_m cos(θ̂ + b_m), ŷ + r_m sin(θ̂ + b_m)). Associate to the nearest existing hypothesis within assoc_radius = 2 m (ties by hypothesis id), else create a new hypothesis in state "Detected". Then
  ```
  Λ = ω · ρ^ind · LLR_e  with  ω = ρ^ind = 1   ⇒   Λ = LLR_e      (IMP-29)
  if state = Detected and Λ ≥ A^SPRT:  state ← Confirmed
  ```
- **Where.** `B1Controller._detection`.
- **Edges.** Confirmed is permanent; there is no rejection, no accumulation over detections, no team decision and no use of B^SPRT. Every detection creates or updates a hypothesis (no detection threshold). With the engineering values A^SPRT = 4.06 is above the largest single LLR (≈ 1.75), so **B1 confirms nothing** (open open question, baseline 1 detection power (Q-SIM3), §8).

### 3.9 Episode metrics (module M25 skeleton)

#### IMP-47. Metrics computed at episode end

- **Where.** `run.episode_metrics`, computed from ground-truth records and read-only taps on the controllers' maps.

| Metric | Exact computation | Edge behaviour |
|---|---|---|
| `coverage` | \|{cells FREE in the union of all controllers' planning grids} ∩ reachable\| / max(1, \|reachable\|) | Counts peer-reported FREE cells too; ignores whether OCCUPIED cells are correct; denominator protected against 0 |
| `n_confirmed` | number of distinct (robot, hypothesis id) pairs that ever logged state Confirmed | — |
| `n_confirmed_real`, `n_confirmed_decoy` | number of distinct ground-truth objects behind those first confirmations, split by class | A wrongly associated hypothesis is attributed to the object of the detection that confirmed it |
| `n_real`, `n_decoy` | placed objects by class | — |
| `distance_total` | ∑ of `dist` (distance increment) over all ground-truth pose records | — |
| `energy_total` | ∑ of `energy` over all pose records | Includes idle energy of every robot, dead robots contribute 0 |
| `msgs_sent` (number of transmissions attempted) | number of `transmission` records, that is (message, receiver) pairs, not messages | A broadcast to 2 peers counts 2 |
| `msgs_delivered` (number of messages delivered) | delivery records with outcome `delivered` | Equals the number of map merges in B1 (regression test E1) |
| `msgs_dropped_receiver_dead` (messages dropped because the receiver was dead) | delivery records with outcome `receiver_dead` | — |

#### IMP-48. Simulator speed v_sim

- **Equation.** simulator speed in simulated seconds per wall-clock second (v_sim) = simulated time / wall-clock time of the episode (`time.perf_counter`), or ∞ if the wall time is 0.
- **Where.** `run.run_episode`. Measured outside the logs, so it cannot change the digest. Reported 155–230 in [code/README.md](code/README.md); 293 on 2026-11-29 for train-0, seed 1.

### 3.10 Logging and reproducibility

#### IMP-49. Canonical records, run identifier and log digest

- **Equation.**
  ```
  canonical(x) = JSON(x with numpy types → Python, tuples → lists, non-finite floats → null; keys sorted; compact)
  source_hash  = SHA-256 over (relative path ‖ bytes) of every .py file of the package, sorted by path
  code_version = "swarmsim 0.1.0 src:" + first 16 hex of source_hash
  run_id       = first 16 hex of SHA-256("config_hash|seed|scenario_id|code_version")
  digest       = SHA-256 over canonical(header) + "\n", each main record + "\n", "--ground-truth--\n", each ground-truth record + "\n"
  ```
- **Where.** `monitoring.canonical`, `source_hash`, `make_header`, `Monitor.digest`.
- **Edges.** A record whose payload fields differ from its schema, an unknown record type, or a value of an unloggable type raises `SchemaError`. Non-finite floats become `null`, so they never break JSON. The header's `lock_hash` is the fixed string "none:unlocked-development-environment" and `image_digest` is "none" (marked as a shortcut until a locked environment and container exist).
- **Order.** Acceptance test: same configuration, seed and scenario ⇒ same digest; different seed or scenario ⇒ different digest.

#### IMP-50. Engineering-experiment statistics (Q3-E1, Q4-E1)

- **Where.** `code/src/swarmsim/experiments.py`.

| Quantity | Equation | Edges |
|---|---|---|
| Clopper–Pearson interval (exact binomial confidence interval) | lower = Beta⁻¹(a/2; k, n − k + 1) if k > 0 else 0; upper = Beta⁻¹(1 − a/2; k + 1, n − k) if k < n else 1; a = 0.05 | n = 0 gives (0, 1) |
| Stage-score separation | S = ∑_k ((μ_real,k − μ_decoy,k) / σ_k)²; engineering value 2.64 | — |
| Single-detection crossing probability (oracle LLR at known v) | LLR \| real ~ N(v²S/2, v²S), LLR \| decoy ~ N(−v²S/2, v²S); P(LLR ≥ A \| real) = 1 − Φ((A − v²S/2)/(v√S)), P(LLR ≥ A \| decoy) = 1 − Φ((A + v²S/2)/(v√S)) | v ≤ 0 gives (0, 0); at v = 1, S = 2.64: 0.046 for real targets |
| Separation scaling | μ_real,k ← μ_decoy,k + κ·(μ_real,k − μ_decoy,k), so S scales with κ²; p_stage and c_LLR are re-calibrated for each κ | κ is a sensitivity factor, never adopted |
| Union bound on a decoy's false confirmation | min(1, mean looks per decoy · e^{−A}); 17.5 · e^{−4.06} = 0.30 | Loose by construction |
| View-quality quartile of a detection | min(3, ⌊4v⌋) | — |
| Mean log-loss | −mean(y ln(p + 10⁻³⁰⁰) + (1 − y) ln(1 − p + 10⁻³⁰⁰)), p = σ(λ₀ + LLR) | The tiny constant avoids ln 0 |

The experiment results are in [§8.7](#87-evidence-and-test-results).

---

### Part B: Designed Mathematical Model (not implemented)

Every equation below is a **proposal** (tag [PROPOSED] unless noted) in the named mechanism file. "Implemented" is **no** for every label except MAV-2a and MAV-3 (see IMP-2, implemented calculations of this document 26 to 30 (IMP-26–IMP-30)). "Phase" is the phase whose test gate first covers the label ([implementation/TEST_PLAN.md](implementation/TEST_PLAN.md) §2). Parameter values are deliberately not numbers: each parameter has a calibration procedure instead ([experiments/EXPERIMENTAL_DESIGN.md](experiments/EXPERIMENTAL_DESIGN.md) §5). The project's symbol table is [mathematical_model/NOTATION.md](mathematical_model/NOTATION.md).

**Three timescales.** t = primitive control step; k = macro-step (one strategy active; ends after n_goal goals, after T_k^max steps, or on an interrupting event); e = episode (one mission). Learning state persists across episodes.

**Per-step update order (designed).** One primitive step of robot i applies, in this order: map (Collaborative Mapping equations 1 to 3 (CS-1 … CS-3)) → verification (Multi-Agent Verification equations 1 to 6 (MAV-1 … MAV-6)) → trust (TR-1, Adaptive Trust equation 2 (TR-2)) → reconciliation (Knowledge Reconciliation equation 1 (KR-1)) → memory (Memory Model equation 1 (MM-1)) → learning (Reinforcement Learning equation 2 (RL-2), Reinforcement Learning equation 3 (RL-3); Contextual Bandits equation 4 (CB-4) at macro-step end; BD-4; Strategy Evolution equation 1 (SE-1), Strategy Evolution equation 2 (SE-2); SI-1, SI-2) → lexicon (Emergent Communication equations 1 to 3 (EC-1 … EC-3), Vocabulary Management equation 1 (VM-1), Vocabulary Management equation 2 (VM-2), Semantic Consistency equation 1 (SC-1), Semantic Consistency equation 2 (SC-2)). Each operator reads only results of earlier operators or of the previous step, so a step has no circular dependency ([mathematical_model/INTEGRATED_MODEL.md](mathematical_model/INTEGRATED_MODEL.md) §2–§3). Cross-step feedback loops L1–L6 (trust–sharing, diversity–learning, reward–redundancy, transfer–diversity, meetings–disagreement, language–reliability) are bounded but **no stability or convergence is claimed** (clarification 3, no convergence claims (CL-3)).

### 3.11 System formalisation

#### SF-1 Internal-state update
- **Purpose.** Each robot acts on its own information state, updated from its action and observation.
- **Equation.** ξ_{i,t+1} = 𝕌_i(ξ_{i,t}, a_{i,t}, o_{i,t+1}), with ξ_{i,t} = (m, x, b^𝒢, 𝓗, 𝓚, T, Λ, Θ, z): map, pose estimate, target beliefs, memory (episodic, semantic, procedural), knowledge-repository replica, trust table, lexicon, learning parameters, active strategy.
- **Context.** The whole system is a Partially Observable Stochastic Game (POSG) 𝔊 = ⟨𝒩, 𝒮, {𝒜_i}, P, {R_i}, {𝒪_i}, {O_i}, 𝒢𝓇, γ⟩; a POSG is chosen over a Decentralised Partially Observable Markov Decision Process (Dec-POMDP) because rewards differ per robot. A message is delivered after a delay d ≥ 1 step with probability q·ℓ, inside the transition kernel P.
- **Defined in.** [mathematical_model/SYSTEM_FORMALIZATION.md](mathematical_model/SYSTEM_FORMALIZATION.md). **Phase** Phase 2, independent robot intelligence (P2). **Implemented** no (the simulator's POSG elements are mapped to code by `simulator.POSG_COMPONENTS` (map from the partially observable stochastic game elements to code), an existence check only).

#### SF-2 Hierarchical policy
- **Equation.** z ~ π^B(· | φ; θ) (bandit, per macro-step); u ~ π^Q(· | ξ, z; w) (reinforcement learning, within the macro-step); c = π^C(ξ) (communication: sharing, transfer granularity, profile, protocol rules).
- **Defined in.** SYSTEM_FORMALIZATION §4. **Phase** P2.

#### SF-3 Fixed update order
- **Equation.** 𝕌_i = 𝕌^lex ∘ 𝕌^learn ∘ 𝕌^mem ∘ 𝕌^recon ∘ 𝕌^trust ∘ 𝕌^verify ∘ 𝕌^map (applied right to left).
- **Purpose.** Removes circular dependencies within a step. Map first (poses feed verification), verification before trust (outcomes are trust evidence), trust before reconciliation (resolvers weight by trust), memory before learning (replay includes the current experience), lexicon last.
- **Defined in.** SYSTEM_FORMALIZATION §4; justified in INTEGRATED_MODEL §3. **Phase** P2.

#### SF-4 Team objective
- **Equation.** Γ_e = ∑_t γ_Γ^t · R^col(t), with γ_Γ ∈ (0, 1] an evaluation discount (1 for finite missions).
- **Purpose.** The episode team return; metric collective performance (M-COLL). No equilibrium or optimum is computed, because finite-horizon Dec-POMDPs are NEXP-complete (non-deterministic exponential time).
- **Defined in.** SYSTEM_FORMALIZATION §6. **Phase** Phase 4, adaptive decision-making (P4) (computed offline by M25).

#### II-1 Identical initialisation
- **Equation.** ξ_{i,0} = ξ_0 for every robot except the label i, start pose x_{i,0} and seed ζ_i. Concretely: A = λ_A·I and b = 0 for every bandit arm, w = w_0, empty memories, trust counts r = s = 0 (trust 0.5), identical core lexicon.
- **Invariants.** (independence invariant 1, learning parameters written only by their robot (I1)) learning parameters are written only by their robot; (independence invariant 2, private memory never written by a peer (I2)) private memory is never written by a peer; (independence invariant 3, replica written only by its robot's merge (I3)) the replica is written only by the robot's merge; (independence invariant 4, no fixed role mapping (I4)) no fixed role mapping.
- **Defined in.** [mathematical_model/INDEPENDENT_INTELLIGENCE.md](mathematical_model/INDEPENDENT_INTELLIGENCE.md). **Phase** P2. **Check.** Control condition control condition 0, the symmetry check (C0) (identical seeds and poses, no communication) should give diversity ≈ 0.

### 3.12 Reward

All from [mathematical_model/HYBRID_REWARD_MODEL.md](mathematical_model/HYBRID_REWARD_MODEL.md); approved form R_i = α_i R_i^ind + β_i R^col with β_i = 1 − α_i (approved design decision 6, individual plus collective reward (D6)).

#### RW-1 Collective reward
- **Equation.** R^col(t) = w_cov·ΔCov(t) + w_conf·N_conf(t) + w_rej·N_rej(t) − w_fp·N_fp(t) − c_E·ΔE(t) − c_t·Δt.
- **Symbols.** ΔCov: newly mapped cells; N_conf, N_rej: *first* confirmations / correct rejections per association cluster (one physical object), so re-confirming earns nothing; N_fp: clusters whose first confirmation later proves false, counted once and charged to the macro-step of that confirmation; ΔE: team energy; Δt: step duration; w and c: task-priority weights from Hybrid Reward Model equations 5 to 7 (RW-5 … RW-7).
- **Edges.** Bounded per step (coverage per step and counts are bounded). Online, each robot computes it from its own possibly incomplete replica and gets delayed corrections (Hybrid Learning Model equation 1 (HL-1), Hybrid Learning Model equation 2 (HL-2)).
- **Phase** P4.

#### RW-2 / RW-3 Difference reward
- **Equation.** R_i^ind(t) = R^col(t) − R^col_{−i}(t) (Hybrid Reward Model equation 2 (RW-2)), which in closed form is w_cov·ΔCov_i^uniq + w_conf·N_conf,i^pivot + w_rej·N_rej,i^pivot − w_fp·N_fp,i^pivot − c_E·ΔE_i (Hybrid Reward Model equation 3 (RW-3)). ΔCov_i^uniq counts cells first observed at t by i and by nobody else at t; "pivot" means the threshold would not have been crossed without i's evidence (MAV §8).
- **Purpose.** Racing a teammate to the same frontier earns zero unique coverage but costs energy. It is the standard one-step approximation [Agogino2008].
- **Phase** P4.

#### RW-4 Reward weight rule (clarification CL-4)
- **Equation.** α_i(t) = α_max − (α_max − α_min)·ρ̂_{i,t}^red, β_i = 1 − α_i; ρ̂^red = cells seen by ≥ 2 robots / cells seen, within a window W_ρ.
- **Edges.** If no cell was observed in W_ρ, ρ̂ keeps its previous value (ρ̂_0 = 0), so no division by zero. 0 < α_min ≤ α_max < 1.
- **Why.** α is not learned by the policy it rewards, which blocks reward manipulation. **Alternative.** A fixed α chosen by grid search is the Phase 4 default; exact Shapley credit (8 coalitions for N = 3) is an offline analysis tool. **Phase** P4.

#### RW-5 Term scales
- **Equation.** s_k = median over pilot episodes of the episode total of term k, under a frozen reference policy π_ref. N_fp uses s_conf.
- **Edges.** A zero median is replaced by a structural bound (number of targets, reachable cells, N·E_max, T_max). Until verification exists (P8), target terms use those structural bounds. **Phase** P4 (calibration step, frozen into the configuration).

#### RW-6 Rank-order-centroid weights (clarification CL-12)
- **Equation.** λ_r^ROC = (1/n)·∑_{l=r}^{n} 1/l; w_k = λ_{rank(k)}^ROC / s_k. For n = 5: (137, 77, 47, 27, 12)/300 = (0.4567, 0.2567, 0.1567, 0.0900, 0.0400).
- **Why.** It is the centroid of all weight vectors consistent with the ordering, so it needs no free constant. Proposed ordering: conf ≻ rej ≻ cov ≻ E ≻ t (supervisor input Tier-1 supervisor question 3, reward priority ordering (T1-3)). Ties: average the vertices that remain.
- **Alternatives rejected.** Analytic Hierarchy Process (AHP, needs 10 elicited pairwise judgements), direct points, lexicographic priority, learned Lagrangian weights; rank-sum, rank-reciprocal and equal weights are kept as sensitivity arms. **Phase** P4.

#### RW-7 False-positive weight
- **Equation.** φ̄_fp^req = π_0 α_W / (π_0 α_W + π_1 r̂_1); w_fp = κ_fp·w_conf; κ_fp = 1/φ̄_fp^req = 1 + π_1 r̂_1 / (π_0 α_W).
- **Symbols.** π_0, π_1: decoy and real-target base rates; r̂_1: pilot recall; α_W: team false-confirmation bound (MAV-3/MAV-7).
- **Purpose.** Confirming pays only while the share of false confirmations stays within what the verification requirement allows. Until P8, κ_fp uses r̂_1 = 1 (most deterrent). **Phase** P4 (values frozen after P8).

### 3.13 Learning

#### CB-1 / CB-2 Strategy selection (discounted linear upper-confidence-bound (UCB) bandit)
- **Equation.** upper confidence bound (UCB)(z^d) = φ^⊤θ̂_{z^d} + η·sqrt(φ^⊤ A_{z^d}^{−1} φ); z^d = argmax over the levels of dimension d (ties broken by the robot's seed).
- **Context.** Strategy space 𝒵 = exploration × risk × planning × information seeking, 3 levels each; run as **four sub-bandits** (12 arms) instead of one 81-arm bandit (clarification 9, factored strategy bandit (CL-9)). Context φ ∈ [0, 1]^10: bias, mission progress, frontier density, unexplored fraction, pending verifications nearby, battery, mean link quality, redundancy, reward-trend sign mapped to {0, ½, 1}, peer proximity.
- **Defined in.** [mathematical_model/CONTEXTUAL_BANDITS.md](mathematical_model/CONTEXTUAL_BANDITS.md); Linear Upper Confidence Bound bandit (LinUCB) (Linear Upper Confidence Bound) is [Li2010]. **Phase** P4.

#### CB-3 Macro-step reward rate
- **Equation.** G_{i,k} = (1/τ_k)·∑_{t=t_k}^{t_k+τ_k−1} R_i(t).
- **Why a rate.** A sum would favour strategies that make macro-steps long. The constant time cost shifts every arm equally.

#### CB-4 Discounted update with centring
- **Equation.** For every arm: A ← γ_b A + (1 − γ_b) λ_A I, b ← γ_b b; for the chosen arm additionally A ← A + φφ^⊤, b ← b + (G − Ḡ^b)φ; θ̂ = A^{−1}b; then Ḡ^b ← γ_b Ḡ^b + (1 − γ_b) G (Ḡ^b_0 = 0).
- **Edges.** By induction A ⪰ λ_A I, so A stays invertible. Centring on Ḡ^b stops shrinkage from making neglected arms look good when rewards are mostly negative. Cost: the discount is not a rank-1 update, so about 12 × 10³ operations per macro-step. **Calibration.** λ_A ∈ {0.1, 1, 10}, γ_b ∈ {0.95, 0.98, 0.99, 1.0}.

#### RL-1 Goal value
- **Equation.** Q_i(ξ, u; z) = w_i^⊤ ψ_{i,t}(u; z), with one shared weight vector w and features ψ ∈ [0, 1]^{d_q}: expected information gain, travel cost / range_max, path risk / risk_max, clipped battery margin, target prior, ρ^ind·EIG (expected information gain, Multi-Agent Verification equation 5 (MAV-5)) for verification goals, peer claim, peer proximity, look-ahead bonus. The strategy z scales features.
- **Candidates.** Frontier clusters, targets to verify, "assist robot j", "return/regroup", "hold".
- **Initial weights.** w_0 = (κ_EIG, −λ_d·range_max, −λ_r·risk_max) on the verification features, so before learning a verification bid equals Multi-Agent Verification equation 6 (MAV-6) at level 2 of every dimension.
- **Defined in.** [mathematical_model/REINFORCEMENT_LEARNING.md](mathematical_model/REINFORCEMENT_LEARNING.md). **Phase** P4.

#### RL-2 / RL-3 Semi-Markov SARSA update
- **Equation.** δ = ∑_{l=0}^{τ_u−1} γ^l R_i(t + l) + γ^{τ_u}·Q(ξ′, u′; z′) − Q(ξ, u; z) (RL-2); w ← clip(w + α_q·δ·ψ, −w_max, w_max) element-wise (RL-3).
- **Why on-policy.** Off-policy learning with function approximation and bootstrapping is a known instability risk. state–action–reward–state–action learning rule (SARSA) = state–action–reward–state–action; TD = temporal difference.

#### RL-4 Bids for the auction
- **Equation.** bid_i(u) = Q_i(ξ, u; z); bid⁺ = Q + w_max·d_q + ε_b, the same shift for every robot, so bid⁺ ≥ ε_b > 0.
- **Context.** Bids feed the Consensus-Based Bundle Algorithm (CBBA) [Choi2009] with bundle length 1; bids are frozen for an allocation round so CBBA's convergence argument applies. A per-robot shift was a critical audit finding (audit round 1 of the mathematical verification, 44 findings numbered #1 to #44 (A18) #3). **Phase** Phase 3, navigation and mapping emulator (P3) (analytic bids) and P4.

#### RL-5 Monte-Carlo replay
- **Equation.** G_ε^Monte Carlo (MC) = ∑_{l=0}^{H_MC−1} γ^l R_{src(ε)}(t_ε + l); w ← clip(w + α_q·ω_ε·(G_ε^MC − w^⊤ψ_ε)·ψ_ε). ω_ε = 1 for own records, the reception trust weight for peer records.
- **Why.** No bootstrap, so replaying old or peer records is not off-policy bootstrapping. Bias toward the behaviour policy is a [HYPOTHESIS] tested by pilot protocol 2, replay hypothesis (P-2). H_MC rule: smallest integer with γ^{H_MC}·w_max·d_q ≤ σ_δ (TD-error noise).

#### HL-1 / HL-2 Delayed reward correction
- **Equation.** When a past reward is corrected by ΔR(t): for each dimension, b_{z^d_old} ← b + γ_b^{Δk}·(ΔR/τ_old)·φ_old (HL-1, A unchanged); w ← clip(w + α_q·γ^l·ΔR·ψ_old) (HL-2). Corrections older than H_corr are dropped.
- **Purpose.** Credit the arm and goal that earned the reward, not whichever is updated next (audit A18 #25). HL-1 is first-order and ignores the effect on Ḡ^b.
- **Defined in.** [mathematical_model/HYBRID_LEARNING_MODEL.md](mathematical_model/HYBRID_LEARNING_MODEL.md). **Phase** P4.

### 3.14 Behavioural diversity

All from [mathematical_model/BEHAVIORAL_DIVERSITY.md](mathematical_model/BEHAVIORAL_DIVERSITY.md). **Phase** P4 (Behavioural Diversity equation 5 (BD-5) end to end in Phase 7, memory and strategy evolution (P7)).

#### BD-1 Behaviour profile
- **Equation.** p_{i,k}^d(ℓ) = (n_{i,k}^d(ℓ) + ε_L) / (∑_ℓ′ n + L_d ε_L) over the last W_D macro-steps.
- **Edges.** Laplace smoothing ε_L keeps every probability > 0.

#### BD-2 Team diversity
- **Equation.** D_k = ¼ ∑_d [2/(N(N−1))·∑_{i<j} JS(p_i^d ‖ p_j^d)] ∈ [0, ln 2], with JS the Jensen–Shannon divergence in nats.
- **Context.** Profiles (12 numbers) ride on heartbeats; each robot computes its own estimate D̂.

#### BD-3 Performance-coupled target (extremum seeking)
- **Equation.** Every W_P macro-steps: s*_k = s*_{k−W_P}·sign(P̄_k − P̄_{k−W_P}) (keep the direction if the sign is 0; first update at n = 2), and D*_{k+1} = clip(D*_k + κ_*·s*_k, D^lo, D^hi).
- **Fix.** The earlier form never moved the target (critical audit A18 #1).

#### BD-4 Exploration actuator with an online sign estimate
- **Equation.** ŝ_η = sign((D̂_k − D̂_{k−W_P})·(η_{k−1} − η_{k−1−W_P})) when the η change is ≥ Δη_probe/2 and non-zero, else keep the previous sign; η_{k+1} = clip(η_k + κ_D·ŝ_η·(D*_k − D̂_k), η_min, η_max). Window 1 uses η_init, window 2 a probe η_init + Δη_probe, actuation starts at 2W_P.
- **Why.** More exploration can make all robots more alike, so the sign of ∂D/∂η is unknown (critical audit A18 #2). [HYPOTHESIS], pilot protocol 1, diversity-actuator sign (P-1); fallback: fixed η.

#### BD-5 Diversity gate on adoption
- **Equation.** Adopt a peer strategy only if Ĝ_gain^div > λ_div·max(0, D^lo − D̂_after), with Ĝ_gain^div = H_use·[perf_x.mean − perf_i.mean − standard error (SE)(perf_x) − SE(perf_i)] in i's context cluster.

### 3.15 Trust

All from [mathematical_model/ADAPTIVE_TRUST.md](mathematical_model/ADAPTIVE_TRUST.md); Beta reputation is [Josang2002]. Context classes: map, target evidence, strategy/policy, lexicon, status. **Phase** P5.

#### TR-1 Source reliability
- **Equation.** T_ij^κ = (r_ij^κ + 1)/(r_ij^κ + s_ij^κ + 2) ∈ (0, 1); r, s = positive and negative evidence.

#### TR-2 Evidence update with forgetting
- **Equation.** Consistent check of strength w_o: r ← λ_T r + w_o, s ← λ_T s; contradicted: s ← λ_T s + w_o, r ← λ_T r.
- **Edges.** For λ_T < 1, r + s ≤ max w_o/(1 − λ_T). Unchecked items change nothing ("absence of evidence is not evidence").

#### TR-3 Evidence quality, frozen at reception
- **Equation.** Q^ev = (1 − e^{−n_obs/n_0})·e^{−age^rec/τ_age}, age^rec = t^rec − t^obs.
- **Edges.** n_obs = 0 ⇒ 0. Computed once and never again, so peer evidence does not keep decaying (audit A18 #17).

#### TR-4 Context compatibility
- **Equation.** C^ctx = exp(−d_ctx²/(2σ_ctx²)); for map and target evidence d_ctx = sqrt(tr(J Σ_T J^⊤)) (positional spread in metres caused by the frame-transform uncertainty); strategy: distance between mean contexts; lexicon: version distance; status: 0.

#### TR-5 Acceptance weight
- **Equation.** ω_ij(μ) = T · Q^ev · C^ctx · conf ∈ [0, 1]; for target evidence conf ≡ 1 (and the interpretation confidence ≡ 1) to keep the verification bound valid.
- **Alternative.** Geometric mean ω^{1/4}, tested in ablation group 3, variant c (AB3-c).

#### TR-6 Evidence contribution
- **Equation.** Δλ_{i,g}(e) = ω·ρ_e^ind·LLR_e, used only inside the full recomputation MAV-1 over unique evidence ids (never incrementally), so relayed evidence counts once.

#### TR-7 Leave-one-source-out check
- **Equation.** Λ^{−j}_{i,g} = ∑_{e ∉ retracted ∪ E_g^j} ω ρ LLR; j's evidence is checked against Confirmed if Λ^{−j} ≥ A^SPRT, against Rejected if Λ^{−j} ≤ B^SPRT, and not checked otherwise.
- **Why.** Evidence that alone moved the belief over a threshold would otherwise be rewarded for agreeing with itself (audit A18 #18).

### 3.16 Knowledge sharing and transfer

#### KS-1 Value of information (VoI)
- **Equation.** VoI_ij(x) = κ_type(x)·rel_j(x)·Δ_j(x): learned scale × relevance ∈ [0, 1] × information proxy (new cells for maps, Adaptive Knowledge Sharing equation 5 (KS-5) for evidence, estimated gain for strategies, priority for experiences).
- **Defined in.** [mathematical_model/ADAPTIVE_KNOWLEDGE_SHARING.md](mathematical_model/ADAPTIVE_KNOWLEDGE_SHARING.md). **Phase** P5 (Adaptive Knowledge Sharing equations 1 to 6 (KS-1 … KS-6)).

#### KS-2 Learning the VoI scale
- **Equation.** κ_type ← clip(κ_type + α_κ·(y_obs − κ_type·rel·Δ)·rel·Δ, 0, κ_max).

#### KS-3 Budgeted selection
- **Equation.** Maximise ∑ (value of information (VoI) − λ_c·cost) subject to ∑ cost ≤ B; solved greedily by VoI/cost; only positive net value; broadcast when ≥ 2 receivers value the same item. Safety messages bypass it.

#### KS-4 When to ask peers
- **Equation.** Send a QUERY on topic q iff U_i^unc(q)·κ_query^{type(q)} − λ_c·cost(QUERY) > θ_query(z^info). Uncertainty: binary entropy of a target belief, unknown map fraction, or bandit confidence width.

#### KS-5 Kullback–Leibler belief-shift value
- **Equation.** Δ_j^KL(e) = KL(Bern(σ(λ̂_j + ρ·LLR)) ‖ Bern(σ(λ̂_j))) ≥ 0, with KL(Bern(p) ‖ Bern(q)) = p ln(p/q) + (1 − p) ln((1 − p)/(1 − q)).
- **Why.** Positive for confirming and contradicting evidence alike (audit A18 #7).

#### KS-6 Receiver-reported gain
- **Equation.** y_obs = clip(used·decision_changed·ΔR_j^obs, −y_max, y_max), ΔR_j^obs = W_KS·(r̄_j^post − r̄_j^pre).
- **Edges.** Symmetric clip so noise does not bias κ upward (audit A19 #12); items whose post-use window is cut by the episode end are excluded; a lost usefulness report is not treated as 0.

#### KT-1 Receiver usefulness of a transfer
- **Equation.** Û_j(x_g) = Ĝ_j(x_g)·app_j(x_g), app_j = exp(−‖φ̄_x − φ̄_j‖²/(2σ_ctx²)); for whole strategies (g3) and components (g4) Ĝ_j = H_use·max(0, mean difference − one standard error each).
- **Granularity.** g1 raw experiences, g2 extracted knowledge, g3 strategy, g4 policy component.
- **Defined in.** [mathematical_model/KNOWLEDGE_TRANSFER.md](mathematical_model/KNOWLEDGE_TRANSFER.md). **Phase** P7.

#### KT-2 Granularity choice
- **Equation.** g* = argmax_g [Û_j(x_g) − λ_c·cost(x_g)]; the winner enters KS-3.

#### SI-1 Offline gain on own replay data
- **Equation.** Ĝ_gain^off = err(w_i) − err(w_x) − c_se·SE(difference), err(w) = mean over own records of (G_ε^MC − w^⊤ψ_ε)².
- **Context.** One of six gates applied by the receiver (Hybrid Adaptive Evaluation, mechanism of decision 29 (HAE), Hybrid Adaptive Evaluation): context, reliability, risk, offline gain, diversity (BD-5), trial.
- **Defined in.** [mathematical_model/ADAPTIVE_STRATEGY_INTEGRATION.md](mathematical_model/ADAPTIVE_STRATEGY_INTEGRATION.md). **Phase** P7.

#### SI-2 Online trial test
- **Equation.** Over T_trial macro-steps in blocks of B_blk, use the candidate with probability p_trial; Δ̂ = mean block reward with candidate − mean without; accept iff the one-sided Welch test on block means rejects Δ ≤ 0 at level a_trial.
- **Outcomes.** Accept: adopt or integrate; inconclusive with Δ̂ > 0: blend w ← (1 − ρ_b)w_i + ρ_b w_x with ρ_b = ω·min(1, Δ̂/Δ_ref); otherwise reject (and update trust).

#### SE-1 Library replacement
- **Equation.** ℓ* = argmax over library entries of [perf_ℓ(c_now).mean − λ_sw·𝟙[ℓ ≠ active]], only entries with ≥ n_sw samples.
- **Defined in.** [mathematical_model/STRATEGY_EVOLUTION.md](mathematical_model/STRATEGY_EVOLUTION.md). **Phase** P7.

#### SE-2 Page–Hinkley change alarm
- **Equation.** g_k = ∑_{k′≤k} (Ḡ_{k′} − G_{k′} − δ_PH); alarm when g_k − min_{k′≤k} g_{k′} > λ_PH; reset after an alarm or a replacement [Page1954; Hinkley1971].

#### SE-3 Penalty against forgetting (extension)
- **Equation.** w ← w + α_q·[δψ − λ_ewc·F ⊙ (w − w*)] (an adaptation of Elastic Weight Consolidation, EWC; validity for linear learners is a [HYPOTHESIS]).

### 3.17 Coordination

#### NC-1 Collective-decision rule
- **Equation.** A proposal passes iff |participants| ≥ ⌊N/2⌋ + 1 and |YES| > |participants|/2 and no standing safety veto. For N = 3: quorum 2.
- **Context.** Routine allocation is CBBA; collective decisions (target status, hazard flags, failures, vocabulary, protocol changes) use PROPOSE → ACCEPT/COUNTER/OBJECT → at most R_max rounds → vote → DECIDE. Trust enters when evaluating evidence, not in the tally, so all robots compute the same result.
- **Defined in.** [mathematical_model/NEGOTIATION_AND_CONSENSUS.md](mathematical_model/NEGOTIATION_AND_CONSENSUS.md). **Phase** P5.

#### NC-2 Vote lock per decision key
- **Equation.** Robot j votes YES on π only if lock_j(key(π)) is empty or equals ballot b_π = (counter, proposer id), b_π is the highest open ballot seen for the key, and the proposal's "last decided ballot" equals j's own; then lock ← b_π. Locks release on DECIDE or after T_lock ≥ deadline + δ_clk.
- **Argument.** For N = 3 two YES sets always share a robot, which can hold only one lock, so two contradictory decisions on one key cannot both pass (argued, not proven; assumes non-malicious robots and bounded clock offset).

#### MP-1 Meeting benefit
- **Equation.** p^meet = σ(ω_m^⊤ f); ΔÛ_meet = p^meet·V̄_change·W_post·N_reach (an amount of reward).
- **Defined in.** [mathematical_model/ADAPTIVE_MEETING_PROTOCOL.md](mathematical_model/ADAPTIVE_MEETING_PROTOCOL.md). **Phase** P5.

#### MP-2 Meeting cost
- **Equation.** C_meet = N_reach·T̂_meet·max(0, r̄_R − r̄_R^pause) + λ_c·bytes_meet (the clip stops negative reward phases making meetings look free, audit A19 #6).

#### MP-3 Meeting rule
- **Equation.** Request a meeting iff a fixed safety trigger holds (F1 robot failure, fixed meeting trigger 2, emergency message (F2) emergency, F3 safety conflict, F4 critical battery, F5 long partition healed) or (ΔÛ_meet − C_meet > 0 and the cooldown T_cool has passed). ω_m is learned across episodes by logistic regression, with occasional exploration meetings.

### 3.18 Memory and knowledge

#### MM-1 Episodic retention priority
- **Equation.** prio(ε) = ν_1·rk_δ + ν_2·rk_rec + ν_3·rk_use + ν_4·rk_rare, ν on the simplex; each rk is a normalised rank (TD-error size, recency, retrieval count, context rarity). Eviction removes the lowest priority after compressing it into semantic memory; replay samples ∝ prio^{a_p}.
- **Edges.** Rank-based, so scaling raw values changes nothing.
- **Defined in.** [mathematical_model/MEMORY_MODEL.md](mathematical_model/MEMORY_MODEL.md). **Phase** P7.

#### KR-1 Escalation of a conflict
- **Equation.** Escalate to collective verification or a collective decision iff impact > θ_esc and resolved confidence < θ_conf (impact = VoI of the item for current decisions).
- **Context.** Six conflict classes with class-specific resolvers: spatial (Mahalanobis gate), semantic (trust-weighted category counts), temporal (decay exp(−(t_now − t_e)/τ_temp^prop), the only time decay; τ = ∞ for static targets), evidence (fuse, verify if still undecided), knowledge (pool own-origin Beta counts privately), policy (never merged). No universal last-writer-wins rule.
- **Defined in.** [mathematical_model/KNOWLEDGE_RECONCILIATION.md](mathematical_model/KNOWLEDGE_RECONCILIATION.md). **Phase** P7.

The data model of the replicated repository (grow-only sets, single-writer registers, contiguous vector clocks with a gap buffer, episode-end compaction into unweighted sealed summaries) is in [mathematical_model/PRIVATE_SHARED_KNOWLEDGE.md](mathematical_model/PRIVATE_SHARED_KNOWLEDGE.md); it has no equation label but a test row "(Hybrid Private and Shared Memory, mechanism of decision 12 (HPSM))" (Hybrid Private + Shared Memory).

### 3.19 Language and communication

#### EC-1 Inventing a word
- **Equation.** Invent a private symbol for meaning z iff f_i(z)·(L(z) − L_w) ≥ θ_inv and no word w with ς_i(w, z) ≥ θ_use exists (f: frequency; L(z): verbose length in bytes; L_w: symbol length; ς: association score). Words come from a per-robot code space, so they never collide.
- **Defined in.** [mathematical_model/EMERGENT_COMMUNICATION.md](mathematical_model/EMERGENT_COMMUNICATION.md) (naming game [Steels1995]). Safety message types are never compressed (clarification 1, frozen safety vocabulary (CL-1)). **Phase** Phase 6, emergent communication (P6).

#### EC-2 Decoding
- **Equation.** ẑ_j = argmax_z P_j(z | w, ctx), P ∝ ς_j(w, z)·P_j(z | ctx).
- **Edges.** If the normaliser is 0 (unknown word), decoding fails, interpretation confidence = 0 and a verbose resend is requested; no arbitrary guess.

#### EC-3 Association update (lateral inhibition)
- **Equation.** Success: ς(w, z) ← ς + δ_+^eff·(1 − ς) for speaker and hearer, competing words ← (1 − δ_−)·ς; failure: speaker ς ← (1 − δ_−)ς, hearer ς(w, z_true) ← max(ς, ς_0). δ_+^eff = δ_+·clip((L(z) − L_w)/L_ref, 0, 1).
- **Edges.** Scores stay in [0, 1].

#### VM-1 / VM-2 Promotion to the core vocabulary
- **Equation.** Candidate iff |users(w)| ≥ 2 and n_use ≥ n_min and n_succ/n_use ≥ θ_prom and the meaning is not safety-critical (VM-1); refined: lower Beta-posterior quantile q of Beta(n_succ + 1, n_use − n_succ + 1) ≥ θ_prom (VM-2). Promotion then needs a quorum decision.
- **Defined in.** [mathematical_model/VOCABULARY_MANAGEMENT.md](mathematical_model/VOCABULARY_MANAGEMENT.md); lifecycle in [mathematical_model/LANGUAGE_EVOLUTION.md](mathematical_model/LANGUAGE_EVOLUTION.md). **Phase** P6.

#### SC-1 Semantic drift
- **Equation.** Δ^sem = (1/|𝒲^sh|)·∑ 𝟙[some two robots decode w differently] over words known to ≥ 2 robots; 0 when there are none.
- **Defined in.** [mathematical_model/SEMANTIC_CONSISTENCY.md](mathematical_model/SEMANTIC_CONSISTENCY.md). **Phase** P6.

#### SC-2 Digest synchronisation probability
- **Equation.** p^sync = clip(p_min^sync + κ_s·(Δ̂^sem + ê^dec), p_min^sync, 1).

#### CR-1 Link-quality estimate
- **Equation.** q̂ ← (1 − β_q)·q̂ + β_q·𝟙[acknowledgement (ACK) received within T_ack].
- **Defined in.** [mathematical_model/COMMUNICATION_RELIABILITY.md](mathematical_model/COMMUNICATION_RELIABILITY.md). **Phase** P5.

#### CR-2 Interpretation confidence
- **Equation.** c^int = P_j(ẑ | w, ctx)·𝟙[version known]·plaus_j(ẑ); verbose content has c^int = 1; decode failure gives 0.

#### CR-3 Echo verification probability
- **Equation.** p^ver = 1 for critical types, else clip(κ_v·(1 − c^int), 0, 1)·𝟙[q̂ ≥ q_min].

#### MO-1 Communication profile choice
- **Equation.** h = argmax_h [𝛌^MO(ctx)^⊤ f̄_h(ctx) + η_c·sqrt(ln n_c(ctx)/n_h(ctx))], an untried profile first (UCB1-style); f = (efficiency, accuracy, cooperative performance, cost, decision improvement); 𝛌^MO comes from a rule table converted by rank-order-centroid weights.
- **Defined in.** [mathematical_model/MULTI_OBJECTIVE_COMMUNICATION.md](mathematical_model/MULTI_OBJECTIVE_COMMUNICATION.md). **Phase** P5.

### 3.20 Verification

All from [mathematical_model/MULTI_AGENT_VERIFICATION.md](mathematical_model/MULTI_AGENT_VERIFICATION.md). **Phase** P8 (MAV-2a emulator side in P1; a minimal MAV-1 and MAV-7 in P5).

#### MAV-1 Target belief
- **Equation.** λ_{i,g} = λ_0(g) + ∑_{e ∈ E_g \ retracted} ω_{i,e}·ρ_e^ind·LLR_e, recomputed over unique evidence ids. λ_0 = logit of the region-class prior.

#### MAV-2a Stage log-likelihood ratio (implemented, see IMP-26–IMP-30)
- **Equation.** LLR_e = c_LLR·∑_stage ln[p_stage(s | real)/p_stage(s | not real)], p_stage calibrated per range and viewing-angle bin, c_LLR ∈ (0, 1].
- **Design versus code.** The design leaves the density family open (histograms or a fitted model); the code uses equal-variance Gaussians with pooled σ per viewpoint bin.

#### MAV-2b Independence discount
- **Equation.** ρ_e^ind = 1 for the first evidence of its (robot, viewpoint bin) cluster by order of reception, else ρ_c ∈ (0, 1). **Not implemented**: B1 uses ρ = 1.

#### MAV-3 Thresholds (implemented, see IMP-2)

#### MAV-4 When to verify
- **Equation.** Request verification iff B^SPRT < Λ_{i,g} < A^SPRT and max_j V_j(g) > 0; otherwise stay VerificationPending until the budget (K_ver attempts or T_ver) expires, then Unverified.
- **States.** Detected → VerificationPending → Confirmed / Rejected / Unverified; Unverified is never Rejected; team status needs a quorum DECIDE.

#### MAV-5 Expected information gain (EIG)
- **Equation.** P(pos) = p·P_D + (1 − p)·P_FA; EIG = H_b(p) − [P(pos)·H_b(p_pos) + P(neg)·H_b(p_neg)], p = σ(λ), p_pos = p·P_D/P(pos), p_neg = p(1 − P_D)/P(neg), H_b = binary entropy; a zero-probability outcome contributes 0.

#### MAV-6 Verifier value
- **Equation.** V_j(g) = κ_EIG·ρ_j^ind(g)·EIG_j(g) − λ_d·d_j(g) − λ_r·risk_j(g), subject to accessibility and battery feasibility.

#### MAV-7 Test statistic
- **Equation.** Λ_{i,g} = λ_{i,g} − λ_0(g) = ∑ ω ρ LLR. Every threshold comparison uses Λ, never λ.
- **Guarantee (established, under four enforced assumptions).** P(decoy ever team-Confirmed) ≤ N·α^rob/(1 − β^rob) = α_err/(1 − β_err/N) = α_W; P(real target ever team-Rejected) ≤ β_W = β_err/(1 − α_err/N) (Ville's inequality, [FischerRamdas2026]). Assumptions: correct likelihoods, conditional independence (via ρ^ind), weights fixed before values are seen, no value-based retraction. Claimed for static targets only.
- **Note.** B1 applies A^SPRT to single, fresh detections, so this guarantee does not hold for B1 ([implementation/P1_ENGINEERING_DECISIONS.md](implementation/P1_ENGINEERING_DECISIONS.md), Q-SIM3).

#### MAV-8 Phase 8 acceptance test
- **Equation.** FP_g = 𝟙[decoy g ever team-Confirmed], X = ∑ FP_g over n_dec placed decoys; PASS iff U_CP(X/D_eff, n_dec/D_eff; a) ≤ α_W **and** U_boot ≤ α_W, where U_CP(x, m; a) = Beta⁻¹(1 − a; x + 1, m − x) (one-sided Clopper–Pearson), D_eff = max(1, 1 + (m̄ − 1)·ICC) (design effect from the intra-cluster correlation), U_boot = cluster-bootstrap upper bound (≥ 10⁴ resamples), a = 0.05.
- **Sample sizes (illustrative).** For α_err = 0.05, β_err = 0.10: α_W = 0.05172; 325 decoys if the true rate is α_err/2; at least 57 decoys can pass at all.

#### MAV-9 Choosing α_err and β_err
- **Equation.** R(α_err, β_err) = π_0 C_FP α_W + π_1 C_FN β_W + c_obs·[π_0 E_0[N] + π_1 E_1[N]], with Wald's average sample numbers E_0[N], E_1[N]; grid search subject to the decoy budget. Inputs C_FP/C_FN and c_obs/C_FN must come from the supervisor (Tier-1 supervisor question 4, verification error rates (T1-4)); until then α_err = 0.05 and β_err = 0.10 are a provisional team requirement (Phase 1 engineering decision 6, provisional error rates (P6)).

### 3.21 Failure recovery and collaborative mapping

#### FR-1 Suspicion level (φ-accrual detector)
- **Equation.** φ_ij(t) = −log₁₀ SF(t − t^last), SF = 1 − F of Normal(μ_h, σ̃_h²), σ̃_h = max(σ_h, σ_min); evaluated in the log domain: φ = −(ln ½ + ln erfc(u))/ln 10, u = (Δt − μ_h)/(σ̃_h √2).
- **Edges.** The log form stays finite for long silences; σ_min handles perfectly periodic heartbeats.
- **Defined in.** [mathematical_model/FAILURE_RECOVERY.md](mathematical_model/FAILURE_RECOVERY.md) [Hayashibara2004]. **Phase** P8.

#### FR-2 Failure versus communication loss
- **Equation.** Naive Bayes: P(H_fail | ev) = P(H_fail)∏ P(ev_m | H_fail) / ∑_H P(H)∏ P(ev_m | H); tables (n + 1)/(n_H + B_m) from fault injection; prior (n_fail^susp + 1)/(n^susp + 2). Evidence: suspicion level, last battery/health, predicted out-of-range probability, whether the third robot still hears it, known dead zone.

#### FR-3 Assistance rule
- **Equation.** Assist iff P_rec·V_rec − λ_d·d − λ_r·risk > 0, battery feasible, and no safety objection.

#### FR-4 Value of the failed robot's unsynchronised data
- **Equation.** V_rec = ∑_type κ_type·rel̄_type·Δ̄_type·n̂_type^miss, n̂^miss from the vector-clock gap split by the outbox type fractions.

#### CS-1 Pose-graph optimisation
- **Equation.** min_x ∑ ‖r_odom‖²_Σ + ∑ ϱ(‖r_LC‖_Σ) + ∑ ϱ(‖r_ILC‖_Σ) (odometry, intra-robot and inter-robot loop-closure residuals; ϱ a robust kernel). Owned by the chosen collaborative-SLAM framework.
- **Defined in.** [mathematical_model/COLLABORATIVE_SLAM.md](mathematical_model/COLLABORATIVE_SLAM.md). **Phase** P3.

#### CS-2 Map fusion without double counting
- **Equation.** L_W(c) = clip(L_0 + ∑_i ω_fi^map(c)·[L_i^sub(T^{iW}c) − L_0], L_min, L_max), each submap also clamped. **Not implemented**: B1 uses its own simpler log-odds adapter and a peer layer (implemented calculation 42 of this document (IMP-42), implemented calculation 43 of this document (IMP-43)).

#### CS-3 Anchored positions
- **Equation.** p_W(e) = T^{Wi}(x_node) ⊕ o_rel(e): positions are re-derived from the pose graph, so they move consistently after a loop closure.

### 3.22 Part C: statistical and test formulas used by the plans

| Formula | Equation | Where | State |
|---|---|---|---|
| Floating-point tolerance | \|x − x*\| ≤ γ_k·∑\|terms\|, γ_k = k·u/(1 − k·u), u = 2⁻⁵³, k = operations on the longest path | [implementation/TESTING_STRATEGY.md](implementation/TESTING_STRATEGY.md) §5.1 | **Implemented in tests** (for example the k = 12 bound of the motion test, k = 11 for MAV-2a) |
| Statistical test level and direction | a = 0.05; a rate fails a bound b only if its one-sided Clopper–Pearson lower bound exceeds b; every such test has a negative control | TESTING_STRATEGY §5.2 | Implemented in tests (for example B1 decoy crossings ≤ e^{−A}) |
| Distribution checks | exact binomial for rates, one-sample Kolmogorov–Smirnov for continuous distributions | §5.2 | Implemented in tests |
| Pilot compute cost | C_pilot = ∑_conditions n_seeds·(E_train + E_eval)·T̄_ep / v_sim | [experiments/PILOT_PROTOCOLS.md](experiments/PILOT_PROTOCOLS.md) §0 | Planned; v_sim now measured |
| Scale precision for Hybrid Reward Model equation 5 (RW-5) | relative error e < (1 − 0.610)/(1 + 0.610) ≈ 0.24 from the largest adjacent ROC ratio | pilot protocol 3, reward-weight sensitivity (P-3) | Planned |
| Minimum pilot decoys | n_pilot ≥ ln 0.2 / ln(1 − α_W) (155, 31, 30, 15 for the four candidate rows) | pilot protocol 4, false-positive and false-rejection validation (P-4) | Planned |
| Design point | p_1 = U_CP(X/D̂_eff, n_pilot/D̂_eff; 0.2) | P-4 | Planned, needs supervisor approval |
| Ville check thresholds | A^SPRT = 5.670, 4.060, 4.025, 3.367 for the four candidate (α_err, β_err) rows; per-robot bound e^{−A}; stress-case bounds e^{−r*A} | pilot protocol 6, synthetic guarantee check (P-6) | Planned; runnable without a simulator, not started |
| Statistical analysis | Welch / Mann–Whitney / Wilcoxon, Kruskal–Wallis with Holm correction, aligned-rank-transform ANOVA (analysis of variance), Kaplan–Meier and log-rank, Cliff's δ, bias-corrected and accelerated (BCa) bootstrap with ≥ 10 000 resamples, ≥ 30 seeds per cell, power ≥ 0.8 | [experiments/STATISTICAL_ANALYSIS.md](experiments/STATISTICAL_ANALYSIS.md) | Planned (Phase 10) |

---

## 4. Abbreviations and Code Names

This section groups the terms by kind. The complete two-column list is the [Glossary](#glossary) near the top.

### 4.1 Technical abbreviations

| Short form | Full term | Meaning in this project |
|---|---|---|
| ACK | Acknowledgement | Receipt message; two phases in the design (delivery, usefulness) |
| AHP | Analytic Hierarchy Process | Weighting method rejected for RW-6 |
| ANOVA | Analysis of variance | Planned Phase 10 statistics |
| API | Application Programming Interface | Used for `code/tests/qa_independent/API_SIGNATURES.md`, a signatures-only listing |
| BCa | Bias-corrected and accelerated (bootstrap) | Confidence-interval method |
| BFS | Breadth-first search | Reachability and B1 frontier search |
| BLAS | Basic Linear Algebra Subprograms | Numeric library whose thread count is pinned to 1 for determinism |
| CBBA | Consensus-Based Bundle Algorithm | Decentralised task-allocation auction [Choi2009] |
| CI | Continuous Integration | Automated test jobs (`.github/workflows/ci.yml`, never run) |
| CP | Clopper–Pearson | Exact binomial confidence interval |
| CRDT | Conflict-free Replicated Data Type | Replicated store whose merge always converges |
| C-SLAM | Collaborative Simultaneous Localisation and Mapping | Shared map built by several robots |
| CTDE | Centralised training, decentralised execution | Property of QMIX and MADDPG, reason they are not baselines |
| DDA | Digital differential analyser | Exact grid traversal, proposed upgrade for ray casting |
| DDS | Data Distribution Service | ROS 2 middleware |
| Dec-POMDP | Decentralised Partially Observable Markov Decision Process | Cooperative model with one shared reward, not chosen |
| EIG | Expected information gain | MAV-5 |
| EOL | End of life | Of a software release |
| EWC | Elastic Weight Consolidation | Forgetting-prevention method, SE-3 |
| EWMA | Exponentially weighted moving average | CR-1 |
| GT | Ground truth | True simulator state, readable only by M25 |
| ICC | Intra-cluster (intra-episode) correlation | MAV-8 design effect |
| IMU | Inertial measurement unit | Planned Gazebo sensor |
| JS | Jensen–Shannon (divergence) | BD-2 |
| JSON, JSONL | JavaScript Object Notation; JSON Lines | Log and result formats |
| KL | Kullback–Leibler (divergence) | KS-5 |
| KS (in statistics) | Kolmogorov–Smirnov (test) | Distribution tests; not the same as the label prefix KS |
| LinUCB | Linear Upper Confidence Bound | Contextual bandit [Li2010] |
| LLR | Log-likelihood ratio | Evidence strength of one observation |
| LTS | Long-term support | ROS 2 release type |
| LWW | Last-writer-wins | Conflict rule the design avoids except for single-writer keys |
| MADDPG | Multi-Agent Deep Deterministic Policy Gradient | Related work only |
| MARL | Multi-agent reinforcement learning | Related work |
| MC | Monte Carlo | RL-5 replay targets, simulation tests |
| MRTA | Multi-robot task allocation | Related work |
| Nav2 | ROS 2 Navigation stack | Planned motion planner in Phase 11 |
| PCG64 | Permuted congruential generator, 64-bit | NumPy random generator used for every stream |
| POSG | Partially Observable Stochastic Game | The formal model |
| QA | Quality assurance | Independent test agent |
| QMIX | Monotonic value-function factorisation method | Related work only |
| QoS | Quality of service | ROS 2 delivery settings |
| RL | Reinforcement learning | Goal selection |
| RMW | ROS middleware (interface) | ROS 2 transport layer |
| ROC | Rank-order centroid | RW-6 and MO-1 weights |
| ROS 2 | Robot Operating System 2 | Phase 11 platform |
| RTF | Real-time factor | Gazebo speed |
| SARSA | State–action–reward–state–action | On-policy TD control, RL-2 |
| SDF | Simulation Description Format | Gazebo world files (blocked until P11) |
| SE (in statistics) | Standard error | KT-1, SI-1, BD-5 |
| SHA-256 | Secure Hash Algorithm, 256-bit | Hashes and digests |
| SLAM | Simultaneous Localisation and Mapping | — |
| SMDP | Semi-Markov decision process | RL over variable-length goals |
| SND | System Neural Diversity | Diversity metric [Bettini2025] |
| SPRT | Sequential Probability Ratio Test | Wald's stopping rule [Wald1945] |
| TD | Temporal difference | RL error δ |
| TOML | Tom's Obvious, Minimal Language | Configuration format |
| UCB, UCB1 | Upper confidence bound (UCB1: the classic multi-armed bandit rule) | CB-1, MO-1 |
| VoI | Value of information | KS-1 |

### 4.2 Project code names

| Code | Full meaning | Where defined |
|---|---|---|
| D1–D29 | The 29 approved design decisions (for example D14 multi-agent verification) | DESIGN_DECISIONS §2 |
| GC-1 … GC-6 | Global constraints | DESIGN_DECISIONS §1 |
| CL-1 … CL-13 | Clarifications awaiting individual supervisor approval | DESIGN_DECISIONS §3 |
| REQ-F01 … REQ-F52, REQ-N01 … REQ-N07 | Functional and non-functional requirements | PROJECT_REQUIREMENTS |
| AKS, AEPS, AKT, ASE, ASI, HAE, ADR, AHM, HPSM, ADKR, HSCV, AMAV, HAMP, EC, HLE, HCRM, HAV, HSC, MOAC, HCA, HACR | Decision mechanism names: Adaptive Knowledge Sharing (D2), Adaptive Experience and Policy Sharing (D8), Adaptive Knowledge Transfer (D28), Adaptive Strategy Evolution (D9), Adaptive Strategy Integration (D27), Hybrid Adaptive Evaluation (D29), Adaptive Diversity Regulation (D5), Adaptive Hierarchical Memory (D11), Hybrid Private and Shared Memory (D12), Adaptive Distributed Knowledge Reconciliation (D13), Hybrid Self-Correction and Collective Verification (D10), Adaptive Multi-Agent Verification (D14), Hybrid Adaptive Meeting Protocol (D18), Emergent Communication (D19), Hybrid Language Evolution (D20), Hybrid Communication Reliability Mechanism (D21), Hybrid Adaptive Vocabulary (D22), Hybrid Semantic Consistency (D23), Multi-Objective Adaptive Communication (D24), Hybrid Communication Adaptation (D25), Hybrid Autonomous Communication Recovery (D26) | GLOSSARY, DESIGN_DECISIONS |
| M01 … M25 | The 25 per-robot modules | MODULE_SPECIFICATIONS |
| P0 … P11 (P0a, P0b) | Project phases; P0a design closure, P0b supervisor approval | PROJECT_ROADMAP |
| MS0 … MS12 | Milestones (MS0 design approved, MS1 simulator and B1, …, MS12 thesis) | PROJECT_MILESTONES |
| P1 … P8 (engineering decisions) | Phase 1 engineering decisions: P1 energy, P2 channel, P3 view quality, P4 calibration method, P5 no oracle density for B1, P6 provisional error rates, P7 map sharing, P8 vehicles as obstacles. Not the same as phases P1–P8 | P1_ENGINEERING_DECISIONS |
| P-1 … P-6 | Pilot protocols | PILOT_PROTOCOLS |
| B1 … B6 | Baselines: greedy frontier, coordinated frontier, CBBA with hand-made bids, independent learners, predecessor (Ant Colony Optimization, conditional), unconditional sharing | BASELINE_COMPARISONS |
| AB1 … AB8 | Ablation groups | ABLATION_STUDIES |
| H1 … H7 | Experimental hypotheses; also "HAE gates H1–H6" inside ADAPTIVE_STRATEGY_INTEGRATION | EXPERIMENTAL_DESIGN |
| C0 | Symmetry control condition | EXPERIMENTAL_DESIGN §4 |
| M-COV, M-TTD, M-DACC, M-PR, M-FPR, M-FRR, M-PATH, M-ENERGY, M-COMM, M-TAE, M-FRT, M-MAPC, M-DIV, M-KTE, M-CREL, M-SEM, M-COLL | Metrics: coverage, time to detection, detection accuracy, precision/recall, false-positive rate, false-rejection rate, path length, energy, communication overhead, task-allocation efficiency, failure-recovery time, map consistency, diversity, knowledge-transfer effectiveness, communication reliability, semantic alignment, collective performance | EVALUATION_METRICS |
| SCN-01 … SCN-13 | Integration scenarios | TEST_PLAN §4 |
| T1-1 … T1-7 | Tier-1 questions for the supervisor | OPEN_RESEARCH_QUESTIONS |
| Q-xx (for example Q-SIM3, Q-N1, R-LIT-1) | Tier-2/3 open questions | OPEN_RESEARCH_QUESTIONS |
| G-1, G-2 | Readiness gaps (reward-weight conversion; error-rate acceptance), both closed by proposals CL-12 and CL-13 | T1_DECISION_BRIEF |
| A1 … A19 | Audit findings (A18 and A19 are the two mathematical verification rounds with numbered items #1 … #44 and #1 … #17) | CONSISTENCY_AUDIT |
| E1 … E17 | Phase 1 implementation defects found by self-audit and QA | CONSISTENCY_AUDIT §11 |
| F-1, O-1 … O-3, D-1 … D-3 | Independent QA finding, observations and disclosed deviations | `code/tests/qa_independent/QA_REPORT.md` |
| ENG-0 | Procedure id meaning "uncalibrated engineering value"; refused in evaluation configurations | `code/src/swarmsim/config.py`, DECISION_LOG 24 |
| R, P, T, D (source classes) | Requirement, pilot-calibrated, tuned, derived | ERROR_CONFIG_LOGGING §3.2 |
| CAL-PSTAGE-1, CAL-CLLR-1 | Calibration procedures of p_stage and c_LLR | `calibration.py` |
| Q3-E1, Q4-E1 | Engineering experiments for Q-SIM3 and Q-SIM4 | P1_EXPERIMENTS |
| NEX, KAI, ORA | Robot labels, identifiers only | PROJECT_OVERVIEW |
| `ISimulator`, `IMapProvider`, `IKnowledgeStore`, `ILearner`, `ITrust`, `IComm`, `ILexicon`, `IVerification`, `INegotiation`, `IConsensus`, `IAllocator` | Interface contracts (I = interface); only `ISimulator` 1.0 is implemented (class `Simulator`) | SOFTWARE_INTERFACES |
| SF, II, RW, CB, RL, HL, BD, TR, KS, KT, SI, SE, NC, MP, MM, KR, EC, VM, SC, CR, MO, MAV, FR, CS | Equation-label prefixes: System Formalisation, Independent Intelligence, Reward, Contextual Bandit, Reinforcement Learning, Hybrid Learning, Behavioural Diversity, Trust, Knowledge Sharing, Knowledge Transfer, Strategy Integration, Strategy Evolution, Negotiation and Consensus, Meeting Protocol, Memory Model, Knowledge Reconciliation, Emergent Communication, Vocabulary Management, Semantic Consistency, Communication Reliability, Multi-Objective communication, Multi-Agent Verification, Failure Recovery, Collaborative SLAM | MATHEMATICAL_MODEL_REPORT |
| L1 … L6; (L1) … (L4); (I1) … (I4) | Feedback loops; language invariants; independence invariants | INTEGRATED_MODEL, LANGUAGE_EVOLUTION, INDEPENDENT_INTELLIGENCE |
| F1 … F5 | Fixed meeting triggers | ADAPTIVE_MEETING_PROTOCOL |
| AS-1 … AS-6 | System assumptions | SYSTEM_FORMALIZATION §7 |
| R1 … R13 | Project risks | RISK_REGISTER |
| S1 … S13, C1 … C5 | Source lists of the environment and ROS 2 documents | ENVIRONMENT_PLAN, ROS2 files |
| W0 … W40 | Weeks after supervisor approval | MASTER_TIMELINE |

### 4.3 Code field and symbol names

| Name in code | Stands for |
|---|---|
| `N` | Number of robots |
| `T_end` | Mission horizon |
| `p_loss` | Base message-loss probability |
| `alpha_err`, `beta_err` | Team error requirements α_err, β_err |
| `alpha_rob`, `beta_rob` | Per-robot shares α^rob, β^rob |
| `A_SPRT`, `B_SPRT` | SPRT thresholds |
| `p_stage` | Calibrated class-conditional stage-score model |
| `c_LLR` | LLR calibration factor |
| `dt` | Step length |
| `v_max`, `omega_max` | Speed and turn-rate limits |
| `e_move`, `e_turn`, `e_idle` | Energy coefficients (`e_mv` in NOTATION) |
| `mu_real_det`, `mu_decoy_plate`, `sigma_app`, … | Stage-score means (μ, written s̄ in NOTATION because μ means "message" there) and standard deviations for det(ector), plate, app(earance), tr(ac)k |
| `offaxis_degradation` | β_off |
| `comm_range`, `distance_exponent`, `occlusion_factor` | R_comm, b_d, a_occ |
| `l_hit`, `l_miss`, `l_clamp` | B1 map log-odds parameters |
| `Lambda_ig` | Λ_{i,g}, the SPRT statistic (logged field) |
| `Lambda_i`, `D_eff`, `n_dec` | Reserved field names so later phases cannot collide (audit A19 #17) |
| `vbin`, `viewpoint_bin` | (range bin, bearing bin) |
| `hyp` | Robot-local hypothesis id |
| `det_index` | Index of a detection within its robot step |
| `q` | Delivery probability q_ji |
| `GT_SCHEMAS`, `RECORD_SCHEMAS` | Ground-truth and main log schemas |
| `POSG_COMPONENTS` | Mapping from POSG tuple elements to code |
| `ROBOT_SIDE_PREFIXES` | Configuration prefixes a controller may see |
| `MapDelta` | Map-channel message (changed cells, or a full snapshot) |
| `B1Controller`, `GridMap`, `Hypothesis` | B1 controller, its map, its target hypothesis |

---

## 5. Intended Versus Actual Behaviour

### 5.1 By subsystem

| Subsystem | Intended (design) | Actual (code, 2026-11-29) | Gap |
|---|---|---|---|
| Robot intelligence (modules 05 to 09 (M05–M09)) | Bandit strategies, reinforcement learning (RL) goals, hybrid reward, diversity regulation | None. B1 is a fixed frontier explorer | Phases P2, P4 not started |
| Social intelligence (modules 10 to 14 (M10–M14), M16, M20) | VoI sharing, trust, negotiation, quorum, meetings, CRDT repository, transfer | None. B1 broadcasts map cells on a timer and trusts every peer cell | P5, P7 not started |
| Verification (M21) | Accumulated evidence Λ over unique ids, independence discount, SPRT with Confirmed/Rejected/Unverified, verifier selection, quorum team status | Single detection compared with A^SPRT; only Detected → Confirmed; no rejection, no accumulation, no team status | P8 not started |
| Perception (M01) | Real detector pipeline later; emulator now, calibrated per range and angle | Emulator with view quality, equal-variance Gaussian scores, binned calibration, c_LLR fit, reliability test | Matches the P1 scope; real data blocked (P8) |
| Mapping (M02, M03) | collaborative simultaneous localisation and mapping (C-SLAM) emulator behind `IMapProvider`, fusion CS-2, anchors Collaborative Mapping equation 3 (CS-3) | B1's own `GridMap`: log-odds own evidence plus a peer layer; no pose graph, no transforms, no `IMapProvider` | P3 not started |
| State estimation (M04) | Ground truth plus noise | Implemented as designed (`robot.estimate`) | — |
| Communication (modules 17 to 19 (M17–M19)) | Three channels, typed schema of about 20 message types, ACKs, echo, vocabulary | One message type (`MapDelta`) on the map channel; `messages.CHANNELS` lists four channel names (map, knowledge, control, safety) while the design lists three | P5, P6 not started; naming difference |
| Allocation and motion (M22, M23) | CBBA with learned bids, grid A* with risk cost | B1 breadth-first path to nearest frontier, proportional heading controller | P3 not started |
| Failure recovery (M24) | φ-accrual detection, Bayesian classification, reallocation | Faults are injected by schedule; robots do not detect them | P8 not started |
| Monitoring (M25) | Full logging levels, metrics, Multi-Agent Verification equation 8 (MAV-8) rows | Skeleton: 4 main record types, 8 ground-truth types, 11 episode metrics, digest | Partial (P1 scope) |
| Simulator | Deterministic 2-D city, channel, faults, ground-truth tap, `ISimulator` | Implemented and tested | Bit identity on a reference container not tested |
| Configuration | One versioned document, source classes, validator checks 1–4 | Implemented; check 2 covers only the four MAV-3 derived entries; the "two homes" check covers only four groups (`NOTATION_GROUPS`) | Partial by design (only P1 symbols exist) |

### 5.2 Conflicts between documents and code, as decisions

One row per conflict. **Which is authoritative** is a judgement from the evidence: "code" when the code is the newer or the working behaviour, "documents" when the code looks unfinished or mistaken, "needs a decision" when only the project owner can settle it. **Who decides** is either "Claude, because it is a stale document" or "the project owner, because it is a design choice". Rows that need the project owner come first. Line numbers refer to the files as they were on 2026-11-29.

| # | What the documents say | What the code actually does | Which is authoritative | What must change | Who decides |
|---|---|---|---|---|---|
| 1 | `experiments/EVALUATION_METRICS.md` line 7, metric coverage (M-COV): coverage counts cells *correctly classified free or occupied in the fused map*, divided by reachable cells, from ground truth | `run.episode_metrics` counts cells FREE in the union of the three robots' planning grids (own evidence plus peer reports) that are reachable, divided by reachable cells (IMP-47); occupied cells and wrong FREE cells outside the reachable set are ignored | needs a decision | Either change `code/src/swarmsim/run.py` `episode_metrics` to the M-COV definition, or add a row "Phase 1 coverage proxy" to `experiments/EVALUATION_METRICS.md` and rename the code metric | the project owner, because it is a design choice |
| 2 | No document says what happens when a fault of kind "robot_failure", mode "dead", has an end time | `Simulator._apply_faults` recomputes `alive` every step from battery and *active* faults, so the robot comes back to life when the fault ends (IMP-38, reading of the code) | needs a decision | Either forbid `t_end` for mode "dead" in `code/src/swarmsim/faults.py` `parse_fault`, or document revival in the `faults.py` module docstring and in `implementation/TESTING_STRATEGY.md` §4 | the project owner, because it is a design choice |
| 3 | `implementation/ENVIRONMENT_PLAN.md` §5.3 (line 155): each run reads the thread-pool report, "refuses to start if any pool reports more than one thread" | `run.run_episode` only writes the thread environment variables into the log header; `streams.require_single_threaded_blas` exists but no run calls it; threadpoolctl is not installed | documents | Call `require_single_threaded_blas()` at the start of `run_episode` in `code/src/swarmsim/run.py` (and switch to threadpoolctl once the locked environment exists), or relax §5.3 | the project owner, because it is a design choice |
| 4 | `implementation/ENVIRONMENT_PLAN.md` §2.1 (line 30): "Config hash = SHA-256 (`hashlib`) of the file bytes" | `Config.__init__` hashes canonical JSON of the parsed document, so comments, spacing and entry order do not change the hash (implemented calculation 3 of this document (IMP-3)) | needs a decision | Either change `ENVIRONMENT_PLAN.md` line 30 to "SHA-256 of the canonical JSON of the parsed configuration", or change `code/src/swarmsim/config.py` `Config.__init__` to hash the file bytes | the project owner, because it is a design choice |
| 5 | `architecture/COMMUNICATION_ARCHITECTURE.md` §1 and `reports/SUPERVISOR_PROPOSAL.md` line 212: "Three channels carry traffic: map, knowledge and control" | `messages.CHANNELS = ("map", "knowledge", "control", "safety")`; only "map" is used | needs a decision | Either remove "safety" from `CHANNELS` in `code/src/swarmsim/messages.py`, or add a safety channel to `COMMUNICATION_ARCHITECTURE.md` §1 | the project owner, because it is a design choice |
| 6 | `experiments/EXPERIMENTAL_DESIGN.md` §2 (line 24): map families are "Grid-like urban; irregular urban; dense occlusion"; `implementation/ROS2_GAZEBO_MIGRATION.md` (plan for porting to the Robot Operating System 2 and Gazebo) §5.1 (line 115) uses the same families | `maps.MAP_FAMILY_SEED_RANGES` uses "family" for the data partition (train, validation, test, pilot); only one layout generator exists | needs a decision | Choose one meaning of "family"; then either rename the partition key in `code/src/swarmsim/maps.py` (for example "partition") or rename the layout factor in `EXPERIMENTAL_DESIGN.md` §2; add the two missing layout generators before Phase 10, scientific experiments (P10) | the project owner, because it is a design choice |
| 7 | `implementation/PHASE_READINESS.md` day-one checklist step 1 of the phase-readiness plan (record milestone 0); in the quality-assurance report, D-1 … D-3 are disclosed deviations (D-1) (line 434): MS0 is recorded "with the signed DESIGN_REVIEW_CHECKLIST, and the outcome of each Tier-1 question Tier-1 supervisor questions 1 to 7 (T1-1 … T1-7)" | MS0 was recorded and code written (DECISION_LOG entry 23), but the signed checklist and the individual outcomes were not provided | needs a decision | Obtain the signed `reports/DESIGN_REVIEW_CHECKLIST.md` and the T1-1 … T1-7 outcomes, and record them as a new DECISION_LOG entry; or record a decision that the global approval replaces them | the project owner, because it is a design choice |
| 8 | `implementation/PHASE_READINESS.md` day-one checklist step 9 of the phase-readiness plan (D-9) (line 442) and `PROJECT_ROADMAP.md` §3: QA writes tests from the interfaces before the code, and never tests code it wrote | The developer agent wrote the code and 203 tests; a separate agent of the same model family wrote 167 tests afterwards | needs a decision | Decide whether the provisional QA counts for MS1; if not, plan human or other-family QA and record it in `implementation/P1_ACCEPTANCE.md` row 14 | the project owner, because it is a design choice |
| 9 | `implementation/ENVIRONMENT_PLAN.md` §3–§4 and `implementation/TECHNOLOGY_STACK.md` line 9: CPython 3.14, hash-locked exact pins, a reference container | Development runs on Python 3.13.9 with unpinned packages; no lock file; no container | documents | Network access for `pip-compile --generate-hashes`; a decision whether the hook may allow `code/Dockerfile`; then build the container (P1 task 1.1) | the project owner, because it is a design choice |
| 10 | `implementation/ENVIRONMENT_PLAN.md` §6 CI matrix: jobs doc, main, dev, ros-lyrical, ros-floor, installing from the locks | `.github/workflows/ci.yml` has doc, security, main, dev, ros-floor; no ros-lyrical; installs from unpinned input lists; never run because no git repository exists | documents | Create the git repository and remote (outside the sandbox), switch the jobs to `--require-hashes` locks, add ros-lyrical before P11, and add the security job to `ENVIRONMENT_PLAN.md` §6 | the project owner, because it is a design choice |
| 11 | `experiments/BASELINE_COMPARISONS.md` B1 is meant as the "value of any coordination or learning" baseline, which implies it confirms some targets | With the engineering stage-score values B1 confirms 0 of 100 targets (experiment Q3-E1); the cause is a separation S = 2.64 < 2A and low view quality | needs a decision | Provide perception calibration data or approve realistic stage-score values (open question Q-SIM3), then update `code/configs/engineering_v0.toml` and recalibrate | the project owner, because it is a design choice |
| 12 | `implementation/TESTING_STRATEGY.md` §3.1 and `implementation/ENVIRONMENT_PLAN.md` §2.3: property-based tests with Hypothesis; test areas unit, property, sanity, integration, scenario, regression, statistical, fixtures | No test uses Hypothesis; folders are unit, regression, validation, integration, qa_independent | needs a decision | Either adopt the planned layout in `code/tests/` (property area with Hypothesis, scenario fixtures) by P5, or update `TESTING_STRATEGY.md` §3.1 to the current layout | the project owner, because it is a design choice |
| 13 | `reports/SUPERVISOR_PROPOSAL.pdf` (2026-11-18) lists clarifications "CL-1 … CL-9" and uses A = ln((1−β_err)/α_err); `PROJECT_OVERVIEW_AND_ROADMAP_AR.pdf` (2026-11-25) states that no system code exists ("0 %") and that MS0 is still awaited | The Markdown proposal has clarifications 1 to 13 (CL-1 … CL-13); the configuration and `config.DERIVED` divide by N; code exists and MS0 is recorded | code | Regenerate both PDFs from current Markdown with the team's original tool (DECISION_LOG entry 22); the Arabic PDF needs a new status section | the project owner, because it is a design choice |
| 14 | `implementation/PHASE_READINESS.md` §1 (line 18): "One code repository, separate from this design repository." | Code lives in `code/` inside this folder (DECISION_LOG entry 24, item a) | code | Add to `PHASE_READINESS.md` §1 that the code currently lives in `code/` per DECISION_LOG 24 | Claude, because it is a stale document |
| 15 | `implementation/SOFTWARE_INTERFACES.md` §9 (line 100): `reset(seed, scenario) → initial observations` | `Simulator.reset` returns a full `StepResult` (observations, empty deliveries, ground-truth tap) | code | Change line 100 to `reset(seed, scenario) → StepResult (observations, empty deliveries, ground-truth tap)` | Claude, because it is a stale document |
| 16 | `README.md` line 3: "**No implementation code exists yet** by design" | `code/` holds the Phase 1 package; MS0 was recorded 2026-11-28 | code | Rewrite the banner of `README.md` to the P1 status | Claude, because it is a stale document |
| 17 | `README.md` repository map (lines 21–39) | Omits `code/`, `docs/` and `.github/` | code | Add the three folders to the map | Claude, because it is a stale document |
| 18 | `implementation/IMPLEMENTATION_ROADMAP.md` line 3: "**No implementation has started.**" | P1 is in progress | code | Replace the banner with the current phase status | Claude, because it is a stale document |
| 19 | `implementation/PHASE_READINESS.md` line 3: "**No implementation has started and none may start** …" | P1 is in progress | code | Replace the status line | Claude, because it is a stale document |
| 20 | `implementation/TESTING_STRATEGY.md` line 3: "No test code exists or may be written before the supervisor approves the mathematical model" | 370 tests exist | code | Replace the status line | Claude, because it is a stale document |
| 21 | `implementation/TEST_PLAN.md` line 3: "Specification only; no test code exists" | 370 tests exist | code | Replace the status line | Claude, because it is a stale document |
| 22 | `implementation/ENVIRONMENT_PLAN.md` line 3: "Nothing is installed and no environment file exists yet" | `code/pyproject.toml`, two requirement input lists and `ci.yml` exist | code | Replace the status line | Claude, because it is a stale document |
| 23 | `reports/MATH_DESIGN_PACKAGE.md` (mathematical design package) line 3 and `reports/SUPERVISOR_HANDOFF.md` line 4: "Not approved"; "No system code exists" | MS0 recorded; code exists | code | Add a dated "superseded by DECISION_LOG 23" note under each status line | Claude, because it is a stale document |
| 24 | `reports/PHASE_0A_CLOSURE_REPORT.md` (closure report of Phase 0a) line 3: "P1 has **not** started, and no system code exists." | Same | code | Add a dated "superseded" note (the report itself is a snapshot of 2026-11-22) | Claude, because it is a stale document |
| 25 | `reports/SUPERVISOR_PROPOSAL.md` line 4 status, line 163 thresholds, line 89 diversity law, line 124 meeting rule, line 176 suspicion formula | Status contradicted by `code/`; the thresholds contradict MAV-3 as implemented; the three formulas are older than the mechanism files | code | Update the status line, line 163 to α^rob = α_err/N, and lines 89, 124, 176 to the forms of BD-4, MP-3 and FR-1 | Claude, because it is a stale document |
| 26 | `PROJECT_STATUS.md` line 76 ("P1 code and tests by the same agent") and §6 lines 78–81 ("Until then, no system code is written") | Provisional independent QA exists; code exists | code | Update the QA row and rewrite §6 "Next Execution Steps" for P1 | Claude, because it is a stale document |
| 27 | `PROJECT_STATUS.md` line 39: checker result over "87 files" (2026-11-22) | The checker now reads 96 Markdown files and still passes | code | Refresh the §3 numbers | Claude, because it is a stale document |
| 28 | `project_management/OPEN_RESEARCH_QUESTIONS.md` line 35, open question, error-rate tolerance (Q-V2): "α_W = α_err/(1−β_err)" | MULTI_AGENT_VERIFICATION §4 and clarification CL-13 define α_W = α_err/(1 − β_err/N), consistent with the per-robot shares in the configuration | documents (the mechanism file) | Change the formula in line 35 to α_err/(1−β_err/N) | Claude, because it is a stale document |
| 29 | `RESEARCH_PROGRESS_LOG.md` line 33: "Before Phase 1: confirm C-SLAM framework choice …" | Phase 1 has started; the framework is still not chosen | code | Reword the "Next Research Actions" item to "before Phase 3" | Claude, because it is a stale document |

**Count.** 13 rows need the project owner (rows 1–13); 16 rows are stale documents Claude can fix (rows 14–29). Entries in `DECISION_LOG.md` that say "MS0 is **not** registered" (entries 17 and 20) are not listed: the log is append-only, and those entries were true on their dates.

### 5.2a Documents that are now wrong

Each sentence below is quoted exactly from the file named, and the code (or a later recorded decision) contradicts it. None of these documents was edited in this task.

| File | Exact sentence | Contradicted by |
|---|---|---|
| `README.md` (line 3) | "This repository contains the research, mathematical model, architecture, algorithm, experimental methodology and implementation roadmap of a decentralised three-robot learning system. **No implementation code exists yet** by design: implementation begins only after supervisor approval of the mathematical model." | `code/`, DECISION_LOG entry 23 |
| `implementation/IMPLEMENTATION_ROADMAP.md` (line 3) | "**No implementation has started.** Phase 1 begins only after supervisor approval of Phase 0." | `code/` |
| `implementation/PHASE_READINESS.md` (line 3) | "**No implementation has started and none may start** until the user confirms that the supervisor has approved the mathematical model (Claude, the artificial-intelligence assistant whose instruction file is CLAUDE.md (CLAUDE).md rule 3, PROJECT_ROADMAP §2)." | DECISION_LOG entry 23, `code/` |
| `implementation/PHASE_READINESS.md` (line 18) | "One code repository, separate from this design repository." | `code/` inside this folder, DECISION_LOG entry 24 |
| `implementation/TESTING_STRATEGY.md` (line 3) | "No test code exists or may be written before the supervisor approves the mathematical model (CLAUDE.md rule 3)." | `code/tests/` (370 tests) |
| `implementation/TEST_PLAN.md` (line 3) | "Specification only; no test code exists (CLAUDE.md rule 3)." | `code/tests/` |
| `implementation/ENVIRONMENT_PLAN.md` (line 3) | "Nothing is installed and no environment file exists yet." | `code/pyproject.toml`, `code/requirements/*.in` |
| `implementation/ENVIRONMENT_PLAN.md` (line 30) | "Config hash = SHA-256 (`hashlib`) of the file bytes." | `config.Config.__init__` |
| `implementation/ENVIRONMENT_PLAN.md` (line 155) | "At start-up, each run reads `threadpoolctl.threadpool_info()`, refuses to start if any pool reports more than one thread, and writes the report into the M25 log header (S11)." | `run.run_episode` |
| `implementation/SOFTWARE_INTERFACES.md` (line 100) | "`reset(seed, scenario) → initial observations`" | `Simulator.reset` |
| `experiments/EVALUATION_METRICS.md` (line 7) | "Cov(t) = \|{cells correctly classified free/occupied in fused map}\| / \|{reachable cells}\| (ground truth (GT))." | `run.episode_metrics` |
| `architecture/COMMUNICATION_ARCHITECTURE.md` (§1 table) and `reports/SUPERVISOR_PROPOSAL.md` (line 212) | "Three channels carry traffic: map, knowledge and control." | `messages.CHANNELS` (four names) |
| `reports/MATH_DESIGN_PACKAGE.md` (line 3) | "Submitted for supervisor approval. **Not approved.** MS0 is not registered and no system code exists (CLAUDE.md rule 3)." | DECISION_LOG entry 23 |
| `reports/SUPERVISOR_HANDOFF.md` (line 4) | "**Status:** not approved. No system code exists." | DECISION_LOG entry 23 |
| `reports/PHASE_0A_CLOSURE_REPORT.md` (line 3) | "P1 has **not** started, and no system code exists." | `code/` |
| `reports/SUPERVISOR_PROPOSAL.md` (line 4) | "**Status:** design only; no implementation, no experimental results." | `code/`, `code/results/` |
| `reports/SUPERVISOR_PROPOSAL.md` (line 163) | "**SPRT thresholds:** A = ln((1−β_err)/α_err), B = ln(β_err/(1−α_err)) [Wald1945]." | `config.DERIVED` (division by N) |
| `reports/SUPERVISOR_PROPOSAL.pdf` (page 9–10) | "Tier 1 (before approval): approval of clarifications CL-1 ... CL-9" and "in particular CL-1 ... CL-9 and Tier-1 items Tier-1 supervisor question 1, approve clarifications 1 to 13 (T1-1) ... Tier-1 supervisor question 7, no convergence or optimality claims (T1-7)" | DESIGN_DECISIONS §3 (CL-1 … CL-13) |
| `PROJECT_OVERVIEW_AND_ROADMAP_AR.pdf` (page 1, page 3) | "لا يوجد كود للنظام بعد" ("there is no system code yet") and "التنفيذ 0%" ("implementation 0 %") | `code/` |
| `PROJECT_STATUS.md` (line 76) | "P1 code and tests by the same agent; PROJECT_ROADMAP §5 requires independent QA before MS1" | `code/tests/qa_independent/QA_REPORT.md` (independent quality-assurance report) |
| `PROJECT_STATUS.md` (line 81) | "Then MS0 is recorded in DECISION_LOG and P1 planning starts under PROJECT_ROADMAP §3. Until then, no system code is written." | DECISION_LOG entry 23 |
| `project_management/OPEN_RESEARCH_QUESTIONS.md` (line 35) | "the P8 tolerance is derived, not chosen: test against α_W = α_err/(1−β_err) with MAV-8" | MULTI_AGENT_VERIFICATION §4 |
| `RESEARCH_PROGRESS_LOG.md` (line 33) | "Before Phase 1: confirm C-SLAM framework choice with the SLAM sub-team (criteria in COLLABORATIVE_SLAM.md §7)." | P1 has started |


### 5.3 Places where the code fills a gap the design left open

These are engineering decisions P1–P8 made "under the supervisor's general delegation", not individually approved (DECISION_LOG 25): the linear energy model, the continuous distance factor of the channel, the view-quality model of stage scores, the calibration method, no oracle density for B1, provisional α_err and β_err, delta plus snapshot map sharing, and vehicles as obstacles.

---

## 6. Data

### 6.1 There is no database

**Not found in the project:** no database engine, no SQL (Structured Query Language) schema, no migrations, no tables in the database sense. All persistent data are text files (TOML, JSON, JSON Lines, Markdown). The "tables" of this section are configuration entries, in-memory records, log record schemas and result files.

### 6.2 Configuration entries (`code/configs/engineering_v0.toml`)

Header: `[meta] config_version = "0.1.0"`, `purpose = "engineering"`. Each entry is a TOML table with exactly `value`, `source` and `procedure`; anything else is rejected. Class R must cite `DECISION_LOG-<n>` (or ENG-0); classes P and T must cite `<procedure>@<partition>` (or ENG-0) where the partition is not `test` or `evaluation`; class D must have a derivation rule and must equal its recomputation. ENG-0 is accepted only in an engineering configuration. The run validates against `run.REQUIRED_ENTRIES`, and every entry outside that set is rejected (Phase 1 defect 5, misspelt configuration entries accepted (E5)).

| Entry path | Value | Class | Procedure | Meaning | Used by |
|---|---|---|---|---|---|
| `SYSTEM_FORMALIZATION.N` | 3 | R | `DECISION_LOG-1` (decision-log entry 1) | number of robots N | simulator, MAV-3 derivation |
| `EVALUATION_METRICS.T_end` (end time of the mission) | 300 | R | `ENG-0` | mission horizon in simulated seconds | simulator `done` |
| `EXPERIMENTAL_DESIGN.p_loss` (probability of message loss) | 0.1 | R | `ENG-0` | base message-loss probability | channel q |
| `MULTI_AGENT_VERIFICATION.alpha_err` (team false-confirmation requirement) | 0.05 | R | `DECISION_LOG-25` (decision-log entry 25) | team false-confirmation requirement α_err | MAV-3 derivation |
| `MULTI_AGENT_VERIFICATION.beta_err` (team false-rejection requirement) | 0.1 | R | `DECISION_LOG-25` | team false-rejection requirement β_err | MAV-3 derivation |
| `MULTI_AGENT_VERIFICATION.alpha_rob` (per-robot false-confirmation share) | 0.0166667 | D | `MAV-3` | per-robot share α_err/N | B1 (domain check only) |
| `MULTI_AGENT_VERIFICATION.beta_rob` (per-robot false-rejection share) | 0.0333333 | D | `MAV-3` | per-robot share β_err/N | B1 (domain check only) |
| `MULTI_AGENT_VERIFICATION.A_SPRT` (upper threshold of the sequential test) | 4.06044 | D | `MAV-3` | upper SPRT threshold | B1 confirmation rule |
| `MULTI_AGENT_VERIFICATION.B_SPRT` (lower threshold of the sequential test) | -3.38439 | D | `MAV-3` | lower SPRT threshold | required by B1 but never used by it |
| `MULTI_AGENT_VERIFICATION.p_stage` (calibrated stage-score probability model) | table of 14 rows | P | `CAL-PSTAGE-1@calibration` (stage-score calibration procedure 1 run on the calibration data partition) | calibrated stage-score table, 14 viewpoint bins | B1 LLR |
| `MULTI_AGENT_VERIFICATION.c_LLR` (calibration factor of the log-likelihood ratio) | 0.977039 | P | `CAL-CLLR-1@pilot` | calibration factor of the LLR | B1 LLR |
| `scenario.sim.dt` | 0.5 | R | `ENG-0` | simulation step length (s) | simulator, robot motion, channel check |
| `scenario.map.width_cells` | 48 | R | `ENG-0` | map width in cells | map generator |
| `scenario.map.height_cells` | 48 | R | `ENG-0` | map height in cells | map generator |
| `scenario.map.cell_size` | 1 | R | `ENG-0` | cell edge length (m) | all geometry |
| `scenario.map.street_width_min` | 2 | R | `ENG-0` | minimum street width (cells) | band generator |
| `scenario.map.street_width_max` | 4 | R | `ENG-0` | maximum street width (cells) | band generator |
| `scenario.map.block_size_min` | 5 | R | `ENG-0` | minimum block size (cells) | band generator |
| `scenario.map.block_size_max` | 9 | R | `ENG-0` | maximum block size (cells) | band generator |
| `scenario.map.p_parking` | 0.25 | R | `ENG-0` | probability a block becomes a parking lot | block contents |
| `scenario.map.p_alley` | 0.3 | R | `ENG-0` | probability a non-parking block gets an alley | block contents |
| `scenario.map.alley_width` | 1 | R | `ENG-0` | alley width (cells) | block contents |
| `scenario.map.occluder_density` | 0.15 | R | `ENG-0` | probability an inner parking cell is an occluder | block contents |
| `scenario.targets.n_targets` | 4 | R | `ENG-0` | number of real target vehicles | placement |
| `scenario.targets.n_decoys` | 4 | R | `ENG-0` | number of decoy vehicles | placement |
| `scenario.targets.weight_street` | 1 | R | `ENG-0` | placement weight of street cells | placement |
| `scenario.targets.weight_parking` | 2 | R | `ENG-0` | placement weight of parking cells | placement |
| `scenario.targets.weight_alley` | 1 | R | `ENG-0` | placement weight of alley cells | placement |
| `scenario.targets.n_attribute_values` | 8 | R | `ENG-0` | number of colour / plate-prefix values | attributes |
| `scenario.robot.v_max` (maximum speed) | 1 | R | `ENG-0` | maximum linear speed (metres per second, m/s) | motion clip, B1 drive |
| `scenario.robot.omega_max` (maximum turn rate) | 1 | R | `ENG-0` | maximum turn rate (radians per second, rad/s) | motion clip, B1 drive |
| `scenario.robot.battery_capacity` | 10000 | R | `ENG-0` | initial battery (energy units) | robot start state |
| `scenario.robot.e_move` (energy per metre moved) | 10 | P | `ENG-0` | energy per metre driven | energy model |
| `scenario.robot.e_turn` (energy per radian turned) | 2 | P | `ENG-0` | energy per radian turned | energy model |
| `scenario.robot.e_idle` (energy per second) | 1 | P | `ENG-0` | energy per second | energy model |
| `scenario.robot.pose_sigma_xy` | 0.05 | P | `ENG-0` | pose-estimate noise, position (m) | M04 estimate |
| `scenario.robot.pose_sigma_theta` | 0.01 | P | `ENG-0` | pose-estimate noise, heading (rad) | M04 estimate |
| `scenario.range_sensor.n_beams` (number of beams) | 36 | R | `ENG-0` | number of range beams | range sensor |
| `scenario.range_sensor.fov` (field of view) | 6.28319 | R | `ENG-0` | range-sensor field of view (rad, 2π = full circle) | range sensor |
| `scenario.range_sensor.r_max` (maximum range) | 8 | R | `ENG-0` | maximum range (m) | range sensor |
| `scenario.range_sensor.sigma_r` (range-noise standard deviation) | 0.05 | P | `ENG-0` | range noise standard deviation (m) | range sensor |
| `scenario.perception.cam_range` (camera range) | 6 | R | `ENG-0` | camera range r_cam (m) | visibility, view quality |
| `scenario.perception.cam_fov` (camera field of view) | 2.0944 | R | `ENG-0` | camera field of view φ_cam (rad, 120°) | visibility, view quality, calibration |
| `scenario.perception.p_detect` | 0.8 | P | `ENG-0` | detection probability of a visible object | detect |
| `scenario.perception.pos_sigma` (position-noise standard deviation) | 0.2 | P | `ENG-0` | range-measurement noise of a detection (m) | measure |
| `scenario.perception.bearing_sigma` | 0.02 | P | `ENG-0` | bearing-measurement noise (rad) | measure |
| `scenario.perception.range_bin` | 2 | T | `ENG-0` | range-bin width for viewpoint bins (m) | viewpoint bin |
| `scenario.perception.bearing_bins` | 8 | T | `ENG-0` | number of bearing bins over 2π | viewpoint bin |
| `scenario.perception.mu_real_det` (mean (mu) of the detector score of a real target) | 1 | P | `ENG-0` | mean of the det stage score of a real target at view quality 1 | stage scores |
| `scenario.perception.mu_real_plate` | 0.8 | P | `ENG-0` | mean of the plate stage score of a real target at view quality 1 | stage scores |
| `scenario.perception.mu_real_app` | 0.8 | P | `ENG-0` | mean of the app stage score of a real target at view quality 1 | stage scores |
| `scenario.perception.mu_real_trk` | 0.6 | P | `ENG-0` | mean of the trk stage score of a real target at view quality 1 | stage scores |
| `scenario.perception.mu_decoy_det` | 0 | P | `ENG-0` | mean of the det stage score of a decoy | stage scores |
| `scenario.perception.mu_decoy_plate` (mean (mu) of the plate score of a decoy) | 0 | P | `ENG-0` | mean of the plate stage score of a decoy | stage scores |
| `scenario.perception.mu_decoy_app` | 0 | P | `ENG-0` | mean of the app stage score of a decoy | stage scores |
| `scenario.perception.mu_decoy_trk` | 0 | P | `ENG-0` | mean of the trk stage score of a decoy | stage scores |
| `scenario.perception.sigma_det` | 1 | P | `ENG-0` | standard deviation of the det stage score (both classes) | stage scores |
| `scenario.perception.sigma_plate` | 1 | P | `ENG-0` | standard deviation of the plate stage score (both classes) | stage scores |
| `scenario.perception.sigma_app` (standard deviation (sigma) of the appearance score) | 1 | P | `ENG-0` | standard deviation of the app stage score (both classes) | stage scores |
| `scenario.perception.sigma_trk` | 1 | P | `ENG-0` | standard deviation of the trk stage score (both classes) | stage scores |
| `scenario.perception.offaxis_degradation` | 0.5 | P | `ENG-0` | β_off, view-quality loss at the image edge | view quality |
| `scenario.channel.comm_range` | 20 | R | `ENG-0` | communication range R_comm (m) | link, distance factor |
| `scenario.channel.occlusion_factor` | 0.8 | P | `ENG-0` | a_occ, attenuation per occluding cell | channel q |
| `scenario.channel.delay_min` | 0.5 | P | `ENG-0` | minimum delay d_min (s) | delay |
| `scenario.channel.delay_mean` | 1 | P | `ENG-0` | mean delay d̄ (s) | delay |
| `scenario.channel.distance_exponent` | 2 | P | `ENG-0` | b_d, shape of the distance factor | distance factor |
| `scenario.b1.share_period` | 5 | T | `ENG-0` | period of delta map shares (s) | B1 |
| `scenario.b1.k_heading` | 2 | T | `ENG-0` | proportional heading gain | B1 drive |
| `scenario.b1.heading_tolerance` | 0.5 | T | `ENG-0` | heading error below which B1 drives forward (rad) | B1 drive |
| `scenario.b1.waypoint_tolerance` | 0.3 | T | `ENG-0` | distance at which B1 skips to the next waypoint (m) | B1 drive |
| `scenario.b1.assoc_radius` | 2 | T | `ENG-0` | radius for associating a detection to a hypothesis (m) | B1 hypotheses |
| `scenario.b1.full_share_period` | 30 | T | `ENG-0` | period of full map snapshots (s) | B1 |
| `scenario.b1.l_hit` (log-odds added for a hit) | 0.85 | T | `ENG-0` | log-odds added to a hit cell | B1 map |
| `scenario.b1.l_miss` (log-odds added for a miss) | -0.4 | T | `ENG-0` | log-odds added to a passed-through cell | B1 map |
| `scenario.b1.l_clamp` (log-odds clamp) | 3.5 | T | `ENG-0` | log-odds clamp | B1 map |
| `scenario.calibration.prior_real` | 0.5 | R | `ENG-0` | share of real targets in calibration samples | calibration |
| `scenario.calibration.n_samples` | 20000 | R | `ENG-0` | samples per calibration procedure | calibration |
| `scenario.calibration.n_min_per_bin` | 30 | R | `ENG-0` | minimum detections per class for a calibrated bin | calibration |
| `scenario.calibration.pstage_seed` | 900001 | R | `ENG-0` | seed of CAL-PSTAGE-1 | calibration |
| `scenario.calibration.cllr_seed` | 900002 | R | `ENG-0` | seed of CAL-CLLR-1 | calibration |

"Used by" names the code that reads the value. Classes and procedures are exactly as stored. Every ENG-0 value is an uncalibrated engineering placeholder, **not** a decided or calibrated value.

### 6.3 The calibrated stage-score table (`MULTI_AGENT_VERIFICATION.p_stage`)

14 rows, one per calibrated viewpoint bin, 16 numbers each:

| Position | Content |
|---|---|
| 0, 1 | range bin (0–3), bearing bin (2–5) |
| 2, 3 | number of real and decoy calibration samples in the bin (for example 1340 and 1223 for bin (0, 3)) |
| 4–7 | fitted real-target means of det, plate, app, trk |
| 8–11 | fitted decoy means |
| 12–15 | pooled standard deviations |

The table and c_LLR must be reproducible by `python -m swarmsim.calibration`; a validation test fails if they are hand-edited. The comment above the table records "unclipped c_LLR = 0.9770389814973887".

### 6.4 In-memory records of the simulator

| Record (file) | Fields | Purpose / dependants |
|---|---|---|
| `UrbanMap` (`maps.py`) | family, index, cell_size, occupied (bool H×W), region (int8 H×W), reachable (bool H×W), depot (start cells) | Physical world; read-only arrays; only the simulator and M25 see it |
| `PlacedObject` (`maps.py`) | object_id, is_real, cell, x, y, region, attributes (colour, plate prefix) | Ground truth of targets and decoys |
| `RobotState` (`robot.py`) | robot_id, x, y, theta, battery, alive, mobile, range_ok, camera_ok, odometer, collisions | True robot state; `odometer` and `collisions` are updated but not logged or used elsewhere (inference) |
| `StateEstimate` (`robot.py`) | robot_id, x, y, theta, battery, alive, mobile, range_ok, camera_ok | What a controller receives |
| `RangeScan` (`sensors.py`) | angles, ranges, hits, true_ranges | true_ranges never reach controllers |
| `Detection` (`perception.py`) | robot_id, t_obs, scores (4), rel_range, rel_bearing, viewpoint_bin | No object id or class label (metric isolation) |
| `Observation` (`simulator.py`) | robot_id, t, k, estimate, scan_angles, scan_ranges, scan_hits, detections | Per robot per step |
| `StepResult` (`simulator.py`) | t, k, observations, deliveries, tap | Return of `reset` and `step` |
| `GroundTruthTap` | list of (robot id, record type, payload) | Read by M25 only |
| `MapGeometry` | shape, cell_size | The only map information a controller gets |
| `Scenario` | family, index, faults | Defines a scenario; `scenario_id` |
| `Fault` (`faults.py`) | kind, t_start, t_end, robots, groups, mode, sensor, extra_loss | Fault schedule entries |
| `Message`, `Transmission` (`channel.py`) | sender, seq, dest, payload, t_send; receiver, channel_ok, reason, t_arrival, q | Channel bookkeeping |
| `Event` (`events.py`) | time, robot, type_index, seq, payload | Delivery queue |
| `GridMap` (`baselines/b1.py`) | logodds, seen, peer_val per sender, peer_seq per sender, changed | B1's map |
| `Hypothesis` (`baselines/b1.py`) | hyp, x, y, state, n_obs | B1's targets; `n_obs` (number of observations) is counted but not used |
| `B1Controller` | robot_id, shape, cell_size, params, robot_params, p_stage, a_sprt, c_llr, map, hypotheses, path, last_share, last_full | One per robot |
| `Calibration`, `Labelled`, `Reliability`, `BinnedStageModel`, `GaussianStageModel` | see §3.5 | Calibration objects |
| `Config`, `Entry` (`config.py`) | version, purpose, entries, content_hash; path, value, source, procedure | Configuration |
| `EpisodeResult` (`run.py`) | digest, metrics, monitor, v_sim, controllers | Output of one episode |

### 6.5 Message schema

`MapDelta` (type `MAP` (message type of a map message), channel `map`): `cells` (strictly increasing non-negative flat row-major indices), `vals` (0 = FREE, 1 = OCCUPIED, same length), `full` (true for a periodic snapshot). Anything else raises `MessageError`, and the simulator refuses untyped payloads (Phase 1 defect 9, untyped message payloads (E9)).

### 6.6 Log records

Every record: `run_id` (run identifier), `config_hash` (configuration hash), `robot` (−1 for system records), `t`, `k`, `module`, `type`, `payload`. Payload fields must match the schema exactly. Every field name and meaning is listed in `monitoring.FIELD_REGISTRY`.

| Stream | Record type | Payload fields | Written when |
|---|---|---|---|
| main | `step` | x, y, theta, battery, alive, goal, idle, bytes_sent, bytes_by_type | Every controller step (estimated pose) |
| main | `detection` | det_index, hyp, scores, llr, Lambda_ig, state, viewpoint_bin | Every detection evaluated by B1 |
| main | `map_merge` | sender, cells_changed | Every delivered map message |
| main | `episode` | the 11 metrics of IMP-47 | Once, at the end (module "M25") |
| ground truth | `placement` | object_id, is_real, cell, x, y, region, attributes | At reset |
| ground truth | `reachable` | n_cells, cells_sha256 | At reset |
| ground truth | `pose` | x, y, theta, dist, energy, battery, alive, mobile, collided | Every robot every step |
| ground truth | `transmission` | msg_type, sender, receiver, seq, size, t_send, channel_ok, reason, t_arrival, q | Every (message, receiver) pair |
| ground truth | `delivery` | msg_type, sender, receiver, seq, t_arrival, outcome | At arrival |
| ground truth | `detection_link` | det_index, object_id, is_real, view_quality | Every detection |
| ground truth | `fault_onset` | kind, robots, groups, t_start, t_end, mode, sensor, extra_loss | Once per fault |
| ground truth | `graph` | edges | Every step |

The designed logging (ERROR_CONFIG_LOGGING §4.2) has many more levels (per message, per received item, per collective decision, per macro-step, per transfer, per failure, per meeting, snapshots, MAV-8 rows); **none of those exist yet**.

### 6.7 Run header

`run_id`, `config_hash`, `code_version`, `seed`, `scenario_id`, `lock_hash` ("none:unlocked-development-environment"), `image_digest` ("none"), `environment` (Python and Numerical Python, the array library (NumPy) versions, machine, operating system, Basic Linear Algebra Subprograms (BLAS) thread variables).

### 6.8 Result files (`code/results/`)

| File | Content |
|---|---|
| `Q3-E1.json` | For κ ∈ {1, 1.5, 1.75, 2, 2.5, 3}: S, A^SPRT, c_LLR, analytic crossing probabilities, per-detection crossings by class and by view-quality quartile with intervals, per-target detection and confirmation counts, decoy false confirmations, mean looks per decoy, union bound; validation family, seeds 1–25 |
| `Q4-E1-k1.json`, `Q4-E1-k2.json` | Uniform versus trajectory calibration at κ = 1 and 2: bins, c_LLR, mean log-loss, reliability statistic, degrees of freedom and p-value; fit seeds 1–20, evaluation seeds 21–40, pilot family |

### 6.9 Designed data that does not exist yet

From [architecture/DATA_FLOW.md](architecture/DATA_FLOW.md) §4 and [mathematical_model/PRIVATE_SHARED_KNOWLEDGE.md](mathematical_model/PRIVATE_SHARED_KNOWLEDGE.md) §3: the replicated knowledge repository (grow-only sets of evidence records with id (origin, seq), target records, DECIDE records, single-writer status registers, lexicon records, task ledger, coverage digest, own-origin knowledge counts), vector clocks with a gap buffer, a private reception table (t^rec, Q^ev, ω per item), pooled knowledge counts, a delayed-correction queue, episodic/semantic/procedural memory, learning parameters, trust tables and lexicons. **None of these exists in code.**

---

## 7. Screens and Flows

### 7.1 No graphical interface

**Not found in the project:** no web page, desktop window, dashboard, visualisation or plot code. All interaction is through the command line and Markdown files. The plan names matplotlib for future figures (Phase 10).

### 7.2 Command-line entry points and what happens behind each

| Command | What the user sees | What happens behind it |
|---|---|---|
| `PYTHONPATH=src python3 -m swarmsim.run --config C --seed S --family F --index I [--out DIR]` | Digest, v_sim, then one line per metric | Load and validate the configuration (checks 1–4 plus unknown entries) → build `Simulator` → `reset` (map, objects, channel, streams, robots at the depot cells with heading 0, that is along the +x axis) → start the monitor with the header → build three B1 controllers from the map geometry and the robot-side configuration view → loop until t ≥ T_end: each controller acts on its observation and deliveries, then `step` → compute metrics → log the episode record → compute the digest; with `--out`, write the three log files |
| `PYTHONPATH=src python3 -m swarmsim.config C` | The derived entries as TOML text | Read the file, take all non-D values, run `derive` (MAV-3), print; the user pastes the output into the configuration |
| `PYTHONPATH=src python3 -m swarmsim.calibration C` | The `p_stage` and `c_LLR` entries as TOML text, with a comment giving the bin count and the unclipped c_LLR | Run CAL-PSTAGE-1 (20 000 samples, seed 900 001) and CAL-CLLR-1 (20 000 samples, seed 900 002); print |
| `python -m swarmsim.experiments qsim3 --config C --seeds 25 --kappas 1 1.5 2 2.5 3 [--out F]` | JSON result | For each κ: scale the separation, recalibrate, run B1 on validation maps 1 … n with seed = map index, aggregate (implemented calculation 50 of this document (IMP-50)) |
| `python -m swarmsim.experiments qsim4 --config C --seeds 40 [--kappas 2] [--out F]` | JSON result | Run B1 on pilot maps, split seeds in halves, fit a trajectory calibration on the first half, compare with the stored uniform calibration on the second half |
| `python3 -m pytest -q tests` (in `code/`) | Test summary | 370 tests (§8.7) |
| `python3 tools/doccheck.py` | One PASS/FAIL line per check | Read every Markdown file and run the ten checks |
| `python3 -I .claude/hooks/guard.py --selftest` | unittest output and hook timings | Build a throw-away tree and exercise the hook |

Errors surface as Python exceptions with messages, for example `ConfigError` listing every failed check with its number, `MapError`, `FaultError`, `SimulatorError`, `SchemaError`.

### 7.3 Designed flows (not implemented)

The designed robot behaviour is described as flows rather than screens:
- **Mission lifecycle** ([algorithm/MAIN_ALGORITHM.md](algorithm/MAIN_ALGORITHM.md) §1): initialise (pseudocode procedure 0, initialisation (ALG-0)) → macro-step starts with a strategy → per-step loop (pseudocode procedure 1, the main control loop (ALG-1), 15 lines in [algorithm/PSEUDOCODE.md](algorithm/PSEUDOCODE.md)) → goal completion triggers learning and a new auction → macro-step end triggers bandit update, diversity regulation, change detection and consolidation → events (detection, suspicion, meeting trigger, reconnection) branch into verification, failure recovery, meetings or anti-entropy → episode end persists learning.
- **Six interaction scenarios** ([architecture/ROBOT_INTERACTION.md](architecture/ROBOT_INTERACTION.md)): routine allocation, detection and multi-agent verification, disagreement leading to a meeting, strategy transfer, failure and recovery, emergent vocabulary introduction.
- **Disconnection and reconnection** ([architecture/COMMUNICATION_ARCHITECTURE.md](architecture/COMMUNICATION_ARCHITECTURE.md) §6): exchange clocks and versions, send missing updates in priority order (status, decisions, evidence, annotations, lexicon, experiences), merge, resolve conflicts, synchronise the map, align vocabularies, re-run allocation, and hold a meeting if the separation was long.
- **Decision hierarchy** ([algorithm/DECISION_MAKING.md](algorithm/DECISION_MAKING.md)): safety → strategy → goal → communication → collective → meta; higher levels constrain lower ones.

---

## 8. Current State

### 8.1 Phase position

| Phase | State | Evidence |
|---|---|---|
| P0a Design closure | Complete (2026-11-22) | CONSISTENCY_AUDIT §7–§8 |
| P0a+ Mathematical design package | Complete as a proposal | CONSISTENCY_AUDIT §9 |
| P0a++ Pre-implementation preparation | Complete | CONSISTENCY_AUDIT §10, PHASE_READINESS |
| P0b Supervisor approval (MS0) | Recorded 2026-11-28 on the user's confirmation that the supervisor approved moving to Phase 1; the signed checklist and the individual answers to T1-1 … T1-7 were **not** provided | DECISION_LOG 23 |
| P1 Simulation foundation | **In progress**; 12 of 15 tasks implemented with tests; MS1 **not** achieved | P1_ACCEPTANCE |
| phases 2 to 11 (P2–P11) | Not started (gated on MS1) | PROJECT_STATUS |

PROJECT_STATUS estimates the whole roadmap at "about 6–8 % by weight".

### 8.2 Finished

- The scientific design: 29 decisions with realisations, 13 clarifications, 83 labelled equations each defined once, 25 module specifications, pseudocode, interfaces, a test plan with an oracle per label and a regression row per audit defect, experiment and pilot protocols, a timeline and a risk register.
- The documentation checker and the security hooks, with their own tests.
- Phase 1 tasks 1.3–1.13 and 1.15: random streams, configuration and validator, map generator, motion and energy, range sensor, perception emulator, channel, faults, event queue, `ISimulator` 1.0, M25 skeleton, M04 minimal, B1, runner, v_sim measurement.
- Two engineering experiments (Q3-E1, Q4-E1) with stored results.
- Seventeen implementation defects (Phase 1 defects 1 to 17 (E1–E17)) and one QA finding (F-1) fixed, each with a regression test that failed before the fix.

### 8.3 Half finished

| Item | What exists | What is missing |
|---|---|---|
| Task 1.2 CI | `ci.yml` written | Never run: no git repository (the sandbox refuses `git init`), no remote, jobs install unpinned |
| Task 1.14 independent QA | 167 tests by a separate agent, designed before seeing the application programming interface (API) | The agent is the same model family, so QA is "provisional"; not covered: vehicle occlusion of beams and camera, the fault parser, the event tie rule |
| Q-SIM3 (B1 detection power) | Mechanism explained analytically and by experiment | Realistic stage-score separation needs perception data (P8) |
| M25 monitoring | Skeleton schemas and metrics | Most designed log levels and metrics |
| Validator | Checks 1–4 for the P1 entries | Derivation rules for later D entries (for example κ_fp, w_k) |

### 8.4 Not started

Everything of phases P2–P11: the robot core and invariants, the C-SLAM emulator, CBBA, all learners, sharing, trust, negotiation, meetings, vocabulary, memory, CRDT repository, transfer, full verification, failure recovery, baselines B2–B6, ablations, pilots pilot protocols 1 to 6 (P-1 … P-6) (P-6 needs no simulator and is runnable now), the Phase 10 experiments, the ROS 2 / Gazebo port and the thesis.

### 8.5 Blocked

| Item | Blocked by |
|---|---|
| Task 1.1: Python 3.14 environment, hash-locked locks, reference container | The package index is unreachable from the sandbox; Docker socket denied; the hook blocks a `Dockerfile` in `code/` (a security decision for the user) |
| Acceptance row 1: bit-identical logs on the reference container | No container |
| Acceptance row 8: `ros-floor` job (Python 3.12, NumPy 1.26) | No Python 3.12 installed (confirmed on 2026-11-29: `python3.12` not found) and no package index |
| Acceptance row 13: CI `main` and `dev` green | No git repository |
| Reward weights (P4) | Supervisor input T1-3 (ordering) |
| α_err, β_err, the MAV-8 pre-registration (P8) | Supervisor inputs T1-4 (cost ratios, decoy budget, moving-target scope) |
| C-SLAM framework | Swarm-SLAM supports only the end-of-life ROS 2 Foxy; a port is needed (open question, port of Swarm-SLAM to a supported robotics release (Q-SLAM2)); no written agreement on `IMapProvider` from the SLAM sub-team |
| Supervisor PDFs | Must be regenerated with the team's original tool, which is not documented or installed (DECISION_LOG 22) |

### 8.6 Unverified

- Cross-platform metric agreement: only Python 3.13 / NumPy 2.2.6 against Python 3.11 / NumPy 2.4.4 (identical metrics except energy_total at about 10⁻¹⁴ relative); neither is a reference platform.
- Every ENG-0 parameter value (map, robot, sensors, channel, B1): no calibration data.
- Whether B1 is a meaningful detection baseline (Q-SIM3).
- Whether the uniform calibration holds for a real perception pipeline (open question, calibration viewpoint population (Q-SIM4) resolved only for the emulator).
- Every hypothesis hypotheses 1 to 7 (H1–H7) and every [HYPOTHESIS] tag in the model (BD-4 sign, Reinforcement Learning equation 5 (RL-5) bias, EWC for linear learners, the SPRT bound for moving targets, coupled-learner stability).
- The ROS 2 compute estimates (8–16 cores, 16–32 gigabyte (GB) random-access memory (RAM), one graphics processing unit (GPU)).
- Whether the user was actually shown the "ask" permission prompts for hook edits (AUTOMATION_SECURITY §7).
- The exact printed ROC formula in two closed-access papers (Barron1992, BarronBarrett1996 marked reference status 'verified, partially' (V-partial)).
- The figures and layout of the three PDF files: only their text was extracted (Appendix A), so diagrams inside them were not seen.

### 8.7 Evidence and test results

**Test suite.** `python3 -m pytest -q tests` in `code/`: **370 passed** (documented 2026-11-28; reproduced on 2026-11-29 in 49 s with Python 3.13.9, bytecode writing disabled). Breakdown from [code/README.md](code/README.md) §3: unit 107, regression 28, validation 55, integration 13, independent QA 167.

| Test group | Examples |
|---|---|
| Unit | MAV-3 fixture values (α^rob = 1/60, A = ln 58), validator checks 1–4, stream independence, map structure, exact straight-line and arc motion, energy formula, binomial loss rate, Kolmogorov–Smirnov delay, partition rules, event ties, wall-hit range, line of sight, MAV-2a against Scientific Python, the scientific-computing library (SciPy) densities, c_LLR interval covers 1 with a 2× over-confident negative control, B1 map and confirmation rule |
| Regression | E1 dropped message to a dead robot, E2/E15 no ground truth or emulator parameters reach controllers, E3 fault injection validated, E4 band bounds on 25 maps × 4 families, E5 misspelt entries, Phase 1 defect 6, turn energy used the wrapped heading change (E6) turn energy, E7 exact rational Taylor oracle, E13 robots move and never block their own cell, E14 calibration stream, Phase 1 defect 16, energy used the chord instead of the arc length (E16) arc length |
| Validation (independent oracles) | Exact geometry of 25 beams, exact rational MAV-2a, hand values of view quality, analytic bin means, reliability on fresh data with negative control, stored calibration reproducible, vehicles block motion and sight, invariants over 12 runs with a partition and a death, order-independent map merge, B1 decoy crossings ≤ e^{−A} |
| Integration | Same seed ⇒ same digest; fresh interpreter with random hash seed reproduces the digest; POSG mapping; channel rates in a full run; B1 end to end on all four families; validator refusal; messages never shift sensor streams; faults take effect |
| Independent QA | 53 designed cases, 167 items; finding F-1 fixed; observations independent quality-assurance observation 1, chord instead of arc length (O-1) (chord versus arc, became E16), independent quality-assurance observation 2, stale calibration factor in a document (O-2) (stale c_LLR in a document, became Phase 1 defect 17, stale calibration factor in a document (E17)), independent quality-assurance observation 3, the 22 % delivery rate (O-3) (22 % delivery explained: 194 of 350 transmissions had no link, 156 linked with mean q 0.502, 76 delivered against about 78 expected) |

**Experiment Q3-E1** (validation family, 25 runs per κ, 100 real targets and 100 decoys per κ, A^SPRT = 4.06 fixed):

| κ | S | c_LLR | P(cross \| real, v = 1), analytic | P(confirm) [95 % interval] | false confirmations [95 % interval] |
|---|---|---|---|---|---|
| 1.0 | 2.64 | 0.977 | 0.046 | 0.00 [0.00, 0.04] | 0/100 [0, 0.036] |
| 1.5 | 5.94 | 0.975 | 0.327 | 0.03 [0.01, 0.09] | 0/100 |
| 1.75 | 8.09 | 0.970 | 0.497 | 0.08 [0.04, 0.15] | 0/100 |
| 2.0 | 10.56 | 0.964 | 0.646 | 0.14 [0.08, 0.22] | 0/100 |
| 2.5 | 16.50 | 0.948 | 0.849 | 0.37 [0.28, 0.47] | 0/100 |
| 3.0 | 23.76 | 0.929 | 0.946 | 0.57 [0.47, 0.67] | 0/100 |

92 of 100 real targets were detected at least once; 89 % of real-target detections had view quality v < 0.5 (755 + 730 of 1 673) because frontier exploration never approaches targets. Conclusion recorded: S = 2.64 < 2A ≈ 8.1 and low view quality act together.

**Experiment Q4-E1** (pilot family; 2 612 fit and 2 574 evaluation detections): the uniform calibration has lower log-loss (0.6648 versus 0.6731 at κ = 1; 0.5924 versus 0.6014 at κ = 2) and passes the reliability test (p = 0.77 and 0.56), while the trajectory fit fails it at κ = 1 (p = 0.0055) and leaves 95 evaluation detections in uncalibrated bins (14 for the uniform calibration). Decision: keep the uniform calibration.

**Documentation checker** on 2026-11-29 (before this file was added): 95 files, 67 reference keys, 83 labels defined and 83 catalogued, all ten checks PASS.

---

## 9. Risks, Assumptions and Open Questions

### 9.1 Project risks (from [project_management/RISK_REGISTER.md](project_management/RISK_REGISTER.md))

| Id | Risk | Score (likelihood × impact, 1–9) |
|---|---|---|
| project risk 1, scope too large (R1) | Scope too large for a graduation timeline | 9 |
| project risk 2, learning gives no gain (R2) | Learning gives no measurable improvement over baseline 3, auction allocation with hand-designed bids (B3) | 6 |
| project risk 5, perception miscalibration (R5) | Perception miscalibration gives a high false-positive rate | 6 |
| project risk 6, mapping interface changes late (R6) | SLAM interface changes late | 6 |
| project risk 8, protocol bugs (R8) | Protocol bugs (deadlock, contradictory decisions) | 6 |
| project risk 3, coupled learners unstable (R3), project risk 4, vocabulary gives no benefit (R4), project risk 7, compute time (R7), project risk 10, gap claim weakened (R10), project risk 11, migration too costly (R11) | Unstable coupled learners; vocabulary gives no benefit; compute time; gap claim weakened; ROS 2 migration too costly | 4 each |
| project risk 9, supervisor rejects a clarification (R9), project risk 13, hidden reintroduction of field-based coordination (R13) | Supervisor rejects a key clarification; hidden reintroduction of the excluded field-based coordination | 3 each |
| project risk 12, repository growth (R12) | Unbounded repository growth | 2 |

### 9.2 Risks found while reading the project

| Risk | Why it matters |
|---|---|
| Governance gap at MS0 | Approval was reported as a whole; CL-1 … CL-13 and T1-1 … T1-7 have no individual outcomes, yet later phases depend on them (T1-3 blocks P4 weights, T1-4 blocks P8) |
| Stale documents | At least ten documents still say "no implementation" (§5.2 row 1); PROJECT_STATUS contradicts itself; the supervisor PDFs are older than the mathematics they summarise |
| Single detection baseline is inert | With the engineering values B1 never confirms anything, so any comparison "full system versus B1" on confirmations is trivial until realistic perception values exist |
| Determinism safeguard not enforced | Runs do not refuse to start with multi-threaded BLAS (§5.2 row 8); bit identity relies on the caller setting environment variables |
| No version control | The project folder is not a git repository, so there is no history, no CI and no way to tag configurations, although REPRODUCIBILITY requires a code commit in the run identifier (the code uses a source hash instead) |
| Coverage metric definition differs from the plan | Comparisons made now with `coverage` will not match M-COV as specified |
| Very large design | 83 equations and 25 modules for a graduation project (R1); the cut lines in MASTER_TIMELINE exist but no calendar mapping does |
| AI-agent QA only | All code and all tests were written by artificial intelligence (AI) agents of one model family; no human review is recorded |

### 9.3 Assumptions made while writing this file

1. The Phase 1 code that ran on 2026-11-29 is the code described here; no uncommitted alternative exists (there is no version control to check against).
2. Statements marked "(inference)" are readings of the code, for example that a finite "dead" fault revives a robot, that comments do not change the configuration hash, and that `odometer`, `collisions`, `attributes` and `Hypothesis.n_obs` are not used by any calculation.
3. "Phase" in Part B is the first CI gate listed in TEST_PLAN, taken as the planned implementation phase.
4. The text of the three PDF files was extracted with a PDF library; Arabic text came out in visual (reversed) order and was read after Unicode normalisation. Figures were not seen. The Arabic PDF's statements were compared with the Markdown sources it names.
5. "Who it is for" is taken from the reading guides and team descriptions; the project names no external users.

### 9.4 Open questions

**Recorded by the project** ([project_management/OPEN_RESEARCH_QUESTIONS.md](project_management/OPEN_RESEARCH_QUESTIONS.md)):
- Tier 1 (supervisor): T1-1 approve CL-1 … CL-13; T1-2 minimal-viable scope; T1-3 reward ordering; T1-4 cost ratios and decoy budget; Tier-1 supervisor question 5, swarm framing for three robots (T1-5) "swarm" framing for three robots; Tier-1 supervisor question 6, scope of the emergent language (T1-6) language limited to a compression code; T1-7 no convergence claims.
- Tier 2 (implementation design): open question, allocation auction with longer bundles (Q-A2) CBBA with longer bundles, Q-K2 compaction versus late evidence, open question, choice of the collaborative-mapping framework (Q-SLAM) and Q-SLAM2 framework choice and port, open question, final feature lists (Q-F1) feature lists, open questions on the simulator 1 to 4 (Q-SIM1 – Q-SIM4) simulator values and calibration, Q-M1 meaning catalogue, Q-C1 channel parameters, open question, citations of the change detector and rank weights (Q-R3) residual, open question: run a broader systematic literature search (R-LIT-1) systematic literature search, open question, perception emulator fidelity (Q-P1) perception fidelity, Q-T1 trust persistence, open question, pilot-design conventions (Q-P4) pilot conventions, open question, aligned-rank-transform factorial statistics (Q-ART) factorial statistics, Q-N1 notation freeze.
- Tier 3 (experimental optimisation): open question, learning over options instead of the strategy bandit (Q-L2), open question, Thompson sampling versus upper confidence bound (Q-L3), open question, stability of the diversity gains (Q-D1), open question, product versus geometric mean of trust factors (Q-TR1), open question, forgetting penalty for linear learners (Q-E1), open question, learned versus rule-based communication weights (Q-MO1), open question, non-myopic verification planning (Q-V1), open question, scaling beyond three robots (Q-S1), open question, malicious robots (Q-B1), open question, Shapley versus difference rewards (Q-H1).

**Raised while writing this file** (not recorded elsewhere):
1. Is it intended that a robot killed by a "dead" fault with an end time comes back to life when the fault ends (IMP-38)?
2. Should `run_episode` refuse to start unless BLAS pools are single-threaded, as ENVIRONMENT_PLAN §5.3 requires?
3. Should the `coverage` metric follow M-COV (fused map, correct free and occupied cells) or is the current union-of-planning-grids definition the intended Phase 1 proxy?
4. Should the configuration hash be over the file bytes (ENVIRONMENT_PLAN) or the parsed content (code)?
5. Is the fourth channel name `safety` in `messages.CHANNELS` intended, given the design's three channels?
6. Which documents should be updated to remove the "no implementation" banners, and should the supervisor PDFs be regenerated before the next review?
7. Will the three map layout families of EXPERIMENTAL_DESIGN (grid-like, irregular, dense occlusion) be added to the generator, and under which name, given that "family" already means the data partition in the code?
8. Who signs off the individual clarifications and Tier-1 answers that MS0 left open, and when?
9. Raised by `PROJECT_OVERVIEW_AND_ROADMAP_AR.pdf` §7.6: the six-gate evaluation of approved design decision 29, Hybrid Adaptive Evaluation (D29) contains a diversity gate (hypothesis 5, the emergent vocabulary reduces bytes without more decoding errors (H5)) that is not one of the six criteria listed in the decision, and the design uses a sequence of gates rather than one weighted score. The PDF states that if the team meant a single weighted scoring function, that would be a change of realisation needing a new clarification. Which reading does the team intend?
10. Raised by the same PDF §7.6: the gate order in the design (compatibility, reliability, risk, gain, trial) differs from the order in which decision D29 lists the criteria. Is the cheapest-first execution order accepted as not changing the decision?
11. Raised by the PDFs being outdated: should the Arabic overview and the two supervisor PDFs be regenerated now that code exists (all three still say there is no code), and with which tool, since DECISION_LOG 22 records that the original converter is undocumented?

---

## Appendix A. Files Read and Excluded

The project contains **160 files** besides this one (no `.git` folder exists). **155 files were read in full**; 5 were excluded.

### A.1 Files read

| Area | Count | Files |
|---|---|---|
| `.claude` | 5 | `.claude/hooks/guard.known_good.py`, `.claude/hooks/guard.py`, `.claude/hooks/guard.sh`, `.claude/hooks/test_guard.py`, `.claude/settings.json` |
| `.github` | 1 | `.github/workflows/ci.yml` |
| `(root)` | 12 | `.gitignore`, `CLAUDE.md`, `DECISION_LOG.md`, `DESIGN_DECISIONS.md`, `GLOSSARY.md`, `PROJECT_OVERVIEW.md`, `PROJECT_OVERVIEW_AND_ROADMAP_AR.pdf`, `PROJECT_REQUIREMENTS.md`, `PROJECT_ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `RESEARCH_PROGRESS_LOG.md` |
| `algorithm` | 5 | `algorithm/DECISION_MAKING.md`, `algorithm/LEARNING_LIFECYCLE.md`, `algorithm/MAIN_ALGORITHM.md`, `algorithm/PSEUDOCODE.md`, `algorithm/TASK_ALLOCATION.md` |
| `architecture` | 6 | `architecture/COMMUNICATION_ARCHITECTURE.md`, `architecture/DATA_FLOW.md`, `architecture/ERROR_CONFIG_LOGGING.md`, `architecture/MODULE_SPECIFICATIONS.md`, `architecture/ROBOT_INTERACTION.md`, `architecture/SYSTEM_ARCHITECTURE.md` |
| `code` | 2 | `code/README.md`, `code/pyproject.toml` |
| `code/configs` | 1 | `code/configs/engineering_v0.toml` |
| `code/requirements` | 2 | `code/requirements/research.in`, `code/requirements/runtime.in` |
| `code/results` | 3 | `code/results/Q3-E1.json`, `code/results/Q4-E1-k1.json`, `code/results/Q4-E1-k2.json` |
| `code/src/swarmsim` | 18 | `code/src/swarmsim/__init__.py`, `code/src/swarmsim/baselines/__init__.py`, `code/src/swarmsim/baselines/b1.py`, `code/src/swarmsim/calibration.py`, `code/src/swarmsim/channel.py`, `code/src/swarmsim/config.py`, `code/src/swarmsim/events.py`, `code/src/swarmsim/experiments.py`, `code/src/swarmsim/faults.py`, `code/src/swarmsim/maps.py`, `code/src/swarmsim/messages.py`, `code/src/swarmsim/monitoring.py`, `code/src/swarmsim/perception.py`, `code/src/swarmsim/robot.py`, `code/src/swarmsim/run.py`, `code/src/swarmsim/sensors.py`, `code/src/swarmsim/simulator.py`, `code/src/swarmsim/streams.py` |
| `code/tests/__init__.py` | 1 | `code/tests/__init__.py` |
| `code/tests/conftest.py` (shared pytest configuration and fixtures) | 1 | `code/tests/conftest.py` |
| `code/tests/integration` | 2 | `code/tests/integration/__init__.py`, `code/tests/integration/test_p1_acceptance.py` (Phase 1 acceptance tests) |
| `code/tests/qa_independent` | 10 | `code/tests/qa_independent/API_SIGNATURES.md` (listing of application-programming-interface signatures), `code/tests/qa_independent/QA_DESIGN.md` (independent quality-assurance test design), `code/tests/qa_independent/QA_REPORT.md`, `code/tests/qa_independent/conftest.py`, `code/tests/qa_independent/test_qa_channel.py`, `code/tests/qa_independent/test_qa_config.py`, `code/tests/qa_independent/test_qa_mav.py` (quality-assurance tests of multi-agent verification), `code/tests/qa_independent/test_qa_robot_perception.py`, `code/tests/qa_independent/test_qa_run.py`, `code/tests/qa_independent/test_qa_streams_maps.py` |
| `code/tests/regression` | 2 | `code/tests/regression/__init__.py`, `code/tests/regression/test_audit_defects.py` |
| `code/tests/unit` | 8 | `code/tests/unit/__init__.py`, `code/tests/unit/test_channel_faults_events.py`, `code/tests/unit/test_config.py`, `code/tests/unit/test_maps.py`, `code/tests/unit/test_monitoring_b1.py` (tests of monitoring and baseline 1), `code/tests/unit/test_robot.py`, `code/tests/unit/test_sensors_perception.py`, `code/tests/unit/test_streams.py` |
| `code/tests/validation` | 3 | `code/tests/validation/__init__.py`, `code/tests/validation/test_experiments.py`, `code/tests/validation/test_independent_oracles.py` |
| `docs` | 1 | `docs/AUTOMATION_SECURITY.md` |
| `experiments` | 7 | `experiments/ABLATION_STUDIES.md`, `experiments/BASELINE_COMPARISONS.md`, `experiments/EVALUATION_METRICS.md`, `experiments/EXPERIMENTAL_DESIGN.md`, `experiments/PILOT_PROTOCOLS.md`, `experiments/REPRODUCIBILITY.md`, `experiments/STATISTICAL_ANALYSIS.md` |
| `implementation` | 13 | `implementation/ENVIRONMENT_PLAN.md`, `implementation/IMPLEMENTATION_ROADMAP.md`, `implementation/MODULE_IMPLEMENTATION_PLAN.md`, `implementation/P1_ACCEPTANCE.md`, `implementation/P1_ENGINEERING_DECISIONS.md` (Phase 1 engineering decisions), `implementation/P1_EXPERIMENTS.md`, `implementation/PHASE_READINESS.md`, `implementation/ROS2_GAZEBO_MIGRATION.md`, `implementation/ROS2_INTERFACE_CONTRACTS.md`, `implementation/SOFTWARE_INTERFACES.md`, `implementation/TECHNOLOGY_STACK.md`, `implementation/TESTING_STRATEGY.md`, `implementation/TEST_PLAN.md` |
| `mathematical_model` | 29 | `mathematical_model/ADAPTIVE_KNOWLEDGE_SHARING.md`, `mathematical_model/ADAPTIVE_MEETING_PROTOCOL.md`, `mathematical_model/ADAPTIVE_STRATEGY_INTEGRATION.md`, `mathematical_model/ADAPTIVE_TRUST.md`, `mathematical_model/BEHAVIORAL_DIVERSITY.md`, `mathematical_model/COLLABORATIVE_SLAM.md`, `mathematical_model/COMMUNICATION_RELIABILITY.md`, `mathematical_model/CONTEXTUAL_BANDITS.md`, `mathematical_model/EMERGENT_COMMUNICATION.md`, `mathematical_model/FAILURE_RECOVERY.md`, `mathematical_model/HYBRID_LEARNING_MODEL.md`, `mathematical_model/HYBRID_REWARD_MODEL.md`, `mathematical_model/INDEPENDENT_INTELLIGENCE.md`, `mathematical_model/INTEGRATED_MODEL.md`, `mathematical_model/KNOWLEDGE_RECONCILIATION.md`, `mathematical_model/KNOWLEDGE_TRANSFER.md`, `mathematical_model/LANGUAGE_EVOLUTION.md`, `mathematical_model/MATHEMATICAL_MODEL_OVERVIEW.md`, `mathematical_model/MEMORY_MODEL.md`, `mathematical_model/MULTI_AGENT_VERIFICATION.md`, `mathematical_model/MULTI_OBJECTIVE_COMMUNICATION.md`, `mathematical_model/NEGOTIATION_AND_CONSENSUS.md`, `mathematical_model/NOTATION.md`, `mathematical_model/PRIVATE_SHARED_KNOWLEDGE.md`, `mathematical_model/REINFORCEMENT_LEARNING.md`, `mathematical_model/SEMANTIC_CONSISTENCY.md`, `mathematical_model/STRATEGY_EVOLUTION.md`, `mathematical_model/SYSTEM_FORMALIZATION.md`, `mathematical_model/VOCABULARY_MANAGEMENT.md` |
| `project_management` | 4 | `project_management/MASTER_TIMELINE.md`, `project_management/OPEN_RESEARCH_QUESTIONS.md`, `project_management/PROJECT_MILESTONES.md`, `project_management/RISK_REGISTER.md` |
| `reports` | 11 | `reports/CONSISTENCY_AUDIT.md`, `reports/DESIGN_REVIEW_CHECKLIST.md`, `reports/EXECUTIVE_SUMMARY.md`, `reports/EXECUTIVE_SUMMARY.pdf`, `reports/MATHEMATICAL_MODEL_REPORT.md`, `reports/MATH_DESIGN_PACKAGE.md`, `reports/PHASE_0A_CLOSURE_REPORT.md`, `reports/SUPERVISOR_HANDOFF.md`, `reports/SUPERVISOR_PROPOSAL.md`, `reports/SUPERVISOR_PROPOSAL.pdf`, `reports/T1_DECISION_BRIEF.md` (brief on Tier-1 supervisor questions 3 and 4) |
| `research` | 6 | `research/LITERATURE_REVIEW.md`, `research/NOVELTY_ANALYSIS.md`, `research/PREDECESSOR_ACO_ASSESSMENT.md`, `research/REFERENCES.md`, `research/RELATED_WORK_COMPARISON.md`, `research/RESEARCH_GAP.md` |
| `tools` | 2 | `tools/README.md`, `tools/doccheck.py` |

### A.2 Files excluded

| File | Size (bytes) | Reason |
|---|---|---|
| `.DS_Store` (Desktop Services Store, macOS folder metadata) | 14340 | macOS Finder metadata (Desktop Services Store), binary, no project content |
| `.claude/.DS_Store` | 6148 | macOS Finder metadata (Desktop Services Store), binary, no project content |
| `code/.DS_Store` | 6148 | macOS Finder metadata (Desktop Services Store), binary, no project content |
| `code/src/swarmsim/__pycache__/__init__.cpython-311.pyc` (Python bytecode cache folder) | 522 | compiled Python bytecode (Python compiled file), generated from the `.py` sources, which were read |
| `code/src/swarmsim/__pycache__/config.cpython-311.pyc` | 23858 | compiled Python bytecode (Python compiled file), generated from the `.py` sources, which were read |

### A.3 How the three PDF files were read

- **First attempt (original document, 2026-11-29):** the Read tool needs the page renderer `pdftoppm`, and no command-line converter (`pdftotext`, `qpdf`, `mutool`, Ghostscript) was installed, so the content was not read.
- **Second attempt (this addendum):** the pure-Python PDF library pypdf 7.2.0 was installed into a temporary folder outside the project and run with Python 3.13 to extract the text of every page. Arabic text was normalised with Unicode compatibility normalisation (NFKC). Nothing was installed into the project.
- `PROJECT_OVERVIEW_AND_ROADMAP_AR.pdf`: 23 pages, created 2026-11-25. An Arabic overview and roadmap of the repository as it stood on 2026-11-25: idea and goals, problem, proposed system, the mechanisms table, the current state ("0 %" implementation, MS0 awaited), the key equations of the model with their meanings, the phases P0–P11 with the timeline, next steps, expected outputs, research challenges and Tier-1/2/3 questions. It is consistent with the Markdown of that date and is now outdated on status (§5.2 row 13). Its §7.6 raises the gate-structure questions added to §9.4 (questions 9 and 10).
- `reports/EXECUTIVE_SUMMARY.pdf`: 2 pages, created 2026-11-18. Text identical to `reports/EXECUTIVE_SUMMARY.md` (checked section by section); no conflict with the code.
- `reports/SUPERVISOR_PROPOSAL.pdf`: 10 pages, created 2026-11-18. The proposal before the revisions of 2026-11-22: it names clarifications CL-1 … CL-9 only (not CL-10 … CL-13), and its formulas are the older forms listed in §3.0. It contradicts the code on the SPRT thresholds and on the implementation status (§5.2 rows 13 and 25).
- What may still be missing: diagrams and figures in the PDFs (only text was extracted), and any text the library could not decode.

### A.4 Other notes on reading

- `.claude/hooks/guard.known_good.py` was compared byte for byte with `guard.py` after `guard.py` was read; the two are identical.
- `code/results/Q3-E1.json` was read through a script that printed every row with all its field groups; the two `Q4-E1` files were printed in full.
- `CLAUDE.md` was read as the project's instruction file.
- The predecessor project `~/Desktop/swarm_car_search/` lies outside this project folder and was not opened. It is described only through [research/PREDECESSOR_ACO_ASSESSMENT.md](research/PREDECESSOR_ACO_ASSESSMENT.md).
- Commands run while writing (none writes to the project): the documentation checker; the test suite with bytecode writing disabled (no new `__pycache__` folder appeared); one B1 episode without `--out`; the derivation tool; version checks of the installed Python interpreters; the PDF text extraction (output kept outside the project).
