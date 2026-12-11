# Open Research Questions

Triaged into three tiers, as required. IDs are referenced from the design files.

## Tier 1 — Must Resolve Before Supervisor Approval

| ID | Question | Context | Proposed resolution |
|---|---|---|---|
| T1-1 | Approve clarifications CL-1 … CL-15? | [DESIGN_DECISIONS §3](../DESIGN_DECISIONS.md) | Supervisor review |
| T1-2 | Is the "minimal-viable realisation" strategy acceptable as the implementation baseline, with extensions optional? | Scope and feasibility | Supervisor review |
| T1-3 | Task-priority ordering for R^col terms | HYBRID_REWARD_MODEL §9.1 | **Provisional, orchestrator-recommended (DECISION_LOG 107 (c), correcting 99 (b)): option A**; not read or approved by the owner; implemented nowhere in `code/`, conf ≻ rej ≻ cov ≻ E ≻ t, V3 contested pair rej / cov. Earlier: **Proposed resolution 2026-11-22 (CL-12):** ordering conf ≻ rej ≻ cov ≻ E ≻ t; weights by RW-5–RW-7; G-1 closed. Supervisor confirms or replaces the ordering. Owner options prepared 2026-12-10: [T1_3_OWNER_OPTIONS](../reports/T1_3_OWNER_OPTIONS.md). |
| T1-4 | Target verification error rates α_err, β_err (requirements, not tuning) | MULTI_AGENT_VERIFICATION §12.1 | **Procedure fixed 2026-11-22 (CL-13):** values from MAV-9, given the supervisor's cost ratios C_FP/C_FN and c_obs/C_FN plus the P8 decoy budget. The values remain open until those inputs are given. |
| T1-5 | Is framing a 3-robot team as "swarm intelligence" acceptable, given swarm literature emphasises large N? | LITERATURE_REVIEW §1 | Use "decentralised multi-robot team with swarm-inspired principles" in the report |
| T1-6 | Is an emergent "language" limited to a compression code over a fixed meaning space acceptable for D19–D20? | EMERGENT_COMMUNICATION §9 | Supervisor review |
| T1-7 | Agreement that no convergence/optimality claim is made, and that results are empirical | CL-3 | Supervisor review |

## Tier 2 — Can Resolve During Implementation Design

| ID | Question | File |
|---|---|---|
| Q-A2 | CBBA with bundle length > 1 using learned bids: is a diminishing-marginal-gain correction needed? | TASK_ALLOCATION §3 |
| Q-K2 | Compaction of evidence sets concurrent with late-arriving evidence: exact semantics | PRIVATE_SHARED_KNOWLEDGE §6 |
| Q-P3-DRIFT | At which calibrated M02 odometry drift rates do B2 and B3 meet the CAL-MAPC-1 M-MAPC (a) level? At the ENG-0 placeholder rates they fail it on every pinned seed (0.600 to 0.855 against 0.99225), and at zero drift they pass. The rates are calibrated from the platform specification, then in Gazebo in P11 (DECISION_LOG 111 (c)) | [P3_MMAPC_LEVEL_NOTE](../docs/handoffs/P3_MMAPC_LEVEL_NOTE.md) |
| Q-SLAM | Final C-SLAM framework choice (ROS 2 support, sensors, compute, licence), jointly with the SLAM sub-team | COLLABORATIVE_SLAM §8 |
| Q-F1 | Feature sets φ (bandit) and ψ (RL): final lists and normalisation | CONTEXTUAL_BANDITS §4, REINFORCEMENT_LEARNING §3 |
| Q-SIM1 | *Resolved by the team, provisional (DECISION_LOG 25):* energy form, continuous distance factor, view-quality-dependent stage scores. Open: calibration data for their parameters | P1_ENGINEERING_DECISIONS P1–P3 |
| Q-SIM3 | *PROVISIONAL (DECISION_LOG 26): mechanism resolved, analytically and by experiment Q3-E1 (S = 2.64 < 2A, and 89 % of B1's detections have v < 0.5). The realistic S is blocked on M01 calibration data (P8).* Original question: with the ENG-0 stage-score means a single detection never reaches A^SPRT (largest LLR observed 1.75 < 4.06), so B1 confirms nothing. Which stage-score separation is realistic for the perception pipeline? This decides whether B1 is a meaningful detection baseline | P1_ENGINEERING_DECISIONS P3 |
| Q-SIM4 | *RESOLVED for the P1 emulator (DECISION_LOG 26, experiment Q4-E1): the uniform calibration is reliable on trajectory detections and beats a trajectory fit. Repeat with real data in P8.* Original question: CAL-PSTAGE-1 samples viewpoints uniformly over the visible region. Should calibration instead use the viewpoint distribution of robot trajectories (pilot runs)? | P1_ENGINEERING_DECISIONS P4 |
| Q-SIM2 | Values of the simulator scenario factors (map size, speeds, sensor ranges, channel parameters): which are requirements (R) and which are calibrated (P)? All are ENG-0 placeholders now | code/configs/engineering_v0.toml |
| Q-M1 | Meaning catalogue for EC: which meaning types to include first (place references first) | EMERGENT_COMMUNICATION §3 |
| Q-C1 | Channel model parameters (range, loss, delay) representative of the target radio | SYSTEM_FORMALIZATION §3 |
| Q-R3 | **Resolved 2026-11-22:** [Page1954], [Hinkley1971], [Barron1992], [BarronBarrett1996] and [Hatefi2023] were verified and added to REFERENCES §K. Residual: the exact printed form of the ROC formula in the closed-access originals has not been read. | STRATEGY_EVOLUTION §4, MULTI_OBJECTIVE_COMMUNICATION §4 |
| R-LIT-1 | Broader systematic literature search (e.g., Scopus/IEEE Xplore queries) to confirm the gap | RELATED_WORK_COMPARISON §3 |
| Q-P1 | Perception emulator fidelity: how scores depend on range/angle/occlusion | MULTI_AGENT_VERIFICATION §3 |
| Q-T1 | Should trust persist across episodes? (experimental factor) | LEARNING_LIFECYCLE §3 |
| Q-V2 | **Resolved 2026-11-22 (CL-13):** the P8 tolerance is derived, not chosen: test against α_W = α_err/(1−β_err/N) with MAV-8 | MULTI_AGENT_VERIFICATION §13.1 |
| Q-P4 | Pilot-design conventions to confirm with the supervisor: the P-4 design point (one-sided 80 % upper bound of the pilot FPR); the worst-case D_eff = m̄ when ICC is not estimable; the weight-robustness threshold of 1/2 in P-3; who names the "most contested adjacent pair" for V3 (linked to T1-3) | [PILOT_PROTOCOLS](../experiments/PILOT_PROTOCOLS.md) |
| Q-P6 | Pilot P-6 (2026-12-05): at large θ the overshoot slack of the bound absorbs a 1.5-fold LLR miscalibration (rate ≈ e^{−A} at 64 · R_MC), so the bound check alone cannot detect it there. Under the protocol's decision table an unflagged control keeps P-4 and P8 blocked, and more replicates cannot flag it (DECISION_LOG 31). Should the control be restricted to the settings where it has power (small θ, or c ≥ 2), should a direct calibration test of LLR_e be added, or both? Supervisor decision, needed before P-4. | PILOT_PROTOCOLS §P-6; P1_EXPERIMENTS, P-6 finding 2 |
| Q-ART | Phase 10: no mature Python package for aligned-rank-transform ANOVA was found. Validate an own implementation against a reference dataset, or use a different non-parametric factorial method | ENVIRONMENT_PLAN, STATISTICAL_ANALYSIS |
| Q-SLAM2 | Swarm-SLAM needs a port from ROS 2 Foxy to the chosen distribution (Lyrical, fallback Jazzy); effort to be estimated with the SLAM sub-team before P11 | ROS2_GAZEBO_MIGRATION P11.4 |
| Q-N1 | Notation freeze: rename the symbols that are still overloaded (z as meaning, g as granularity, e as evidence, c as cell or cluster, q, φ, ε, ℓ, H gates vs. hypotheses, L loops vs. invariants) so that each letter has one meaning; then re-run the symbol cross-check (CONSISTENCY_AUDIT §7) | NOTATION §15 |

## Tier 3 — Can Be Deferred to Experimental Optimisation

| ID | Question | File |
|---|---|---|
| Q-L2 | Replace the myopic strategy bandit with RL over options? | HYBRID_LEARNING_MODEL §3 |
| Q-L3 | Thompson sampling vs. LinUCB; factored vs. product bandit | CONTEXTUAL_BANDITS §8 |
| Q-D1 | Stability margins for diversity regulation gains κ_D, κ_* | BEHAVIORAL_DIVERSITY §5 |
| Q-TR1 | Product vs. geometric mean in ω | ADAPTIVE_TRUST §3.5 |
| Q-E1 | EWC-style penalty benefit for linear learners | STRATEGY_EVOLUTION §5 |
| Q-MO1 | Learned 𝛌^MO vs. rule table | MULTI_OBJECTIVE_COMMUNICATION §4 |
| Q-V1 | Non-myopic verification planning | MULTI_AGENT_VERIFICATION §11 |
| Q-S1 | Scaling to N ≫ 3 (gossip anti-entropy, sampled diversity) | SYSTEM_ARCHITECTURE §5 |
| Q-B1 | Byzantine/malicious robots | SYSTEM_FORMALIZATION AS-1 |
| Q-H1 | Shapley vs. difference rewards as an offline analysis | HYBRID_REWARD_MODEL §5 |
| Q-SL1 | Loop-closure outlier rate of the emulator (the cases the CS-1 robust kernel handles). Set per scenario in the M02 brief; re-estimated from the selected C-SLAM framework | [D-8 change note](../docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) §4; CL-16 |
| Q-SL2 | Map-channel bandwidth spent on loop-closure keyframe exchange (ISimulator 1.1 gates closures on link state only) | D-8 change note §4; CL-16 |
| Q-SL3 | Robot-side estimate of link quality at a cell, for the low-communication component of path risk (M23) | D-8 change note §5, item 5 |
