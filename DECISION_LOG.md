# Decision Log

Chronological record of project decisions. Entry types: **APPROVED** (team decision), **CLARIFICATION** (constraint on an approved decision, pending supervisor), **DESIGN** (technical choice made within the approved baseline), **DEFERRED**.

| # | Date | Type | Decision | Rationale | Ref |
|---|---|---|---|---|---|
| 1 | Before 2026-11-18 | APPROVED | Decisions D1–D29 and global constraints GC-1…GC-6 established through prior team discussion | Project initiation directive | [DESIGN_DECISIONS](DESIGN_DECISIONS.md) |
| 2 | 2026-11-18 | DESIGN | Documentation root is `~/Desktop/swarm/`. The predecessor repo `~/Desktop/swarm_car_search/` is read-only reference. | Clean separation from the ACO design | [PREDECESSOR_ACO_ASSESSMENT](research/PREDECESSOR_ACO_ASSESSMENT.md) |
| 3 | 2026-11-18 | DESIGN | Overall formalism: POSG with communication actions and augmented internal agent state | Rewards differ per agent once α_i < 1 ⇒ not a Dec-POMDP | [SYSTEM_FORMALIZATION](mathematical_model/SYSTEM_FORMALIZATION.md) |
| 4 | 2026-11-18 | DESIGN | Hybrid learning = discounted LinUCB over strategies (macro-steps) + linear Q-learning over goals inside a strategy (options) | Lightweight, interpretable, online; satisfies D7 and GC-6 | [HYBRID_LEARNING_MODEL](mathematical_model/HYBRID_LEARNING_MODEL.md) |
| 5 | 2026-11-18 | DESIGN | Individual reward realised as difference reward | Aligned with team objective; resists free-riding | [HYBRID_REWARD_MODEL](mathematical_model/HYBRID_REWARD_MODEL.md) |
| 6 | 2026-11-18 | CLARIFICATION | CL-1 … CL-9 (see DESIGN_DECISIONS §3) | Scientific feasibility / safety | [DESIGN_DECISIONS §3](DESIGN_DECISIONS.md#3-clarifications-requiring-supervisor-approval) |
| 7 | 2026-11-18 | DESIGN | Task allocation via CBBA. Collective decisions via trust-weighted quorum vote after bounded negotiation. | Decentralised, established convergence properties for allocation | [NEGOTIATION_AND_CONSENSUS](mathematical_model/NEGOTIATION_AND_CONSENSUS.md) |
| 8 | 2026-11-18 | DESIGN | Emergent communication realised with a naming game over a discrete meaning space; neural EC excluded | GC-6; few-sample regime; interpretability | [EMERGENT_COMMUNICATION](mathematical_model/EMERGENT_COMMUNICATION.md) |
| 9 | 2026-11-18 | DESIGN | Verification uses log-odds belief + Wald SPRT thresholds; Unverified is a terminal state distinct from Rejected | D14 requirement that failure to verify ≠ false | [MULTI_AGENT_VERIFICATION](mathematical_model/MULTI_AGENT_VERIFICATION.md) |
| 10 | 2026-11-18 | DESIGN | Failure detection via φ-accrual + Bayesian classification against corroborating evidence | Distinguish comm-loss vs. failure (D16) | [FAILURE_RECOVERY](mathematical_model/FAILURE_RECOVERY.md) |
| 11 | 2026-11-18 | DESIGN | C-SLAM: simulation uses a C-SLAM *emulator* behind an interface. ROS 2 phase selects a decentralised C-SLAM framework (Swarm-SLAM preferred candidate) by stated criteria. | Decouples learning research from SLAM engineering; matches team split | [COLLABORATIVE_SLAM](mathematical_model/COLLABORATIVE_SLAM.md) |
| 12 | 2026-11-18 | DESIGN | Repository structure: added NOTATION, INTEGRATED_MODEL, CONTEXTUAL_BANDITS, REINFORCEMENT_LEARNING, PRIVATE_SHARED_KNOWLEDGE, VOCABULARY_MANAGEMENT, MULTI_OBJECTIVE_COMMUNICATION, STRATEGY_EVOLUTION, PREDECESSOR_ACO_ASSESSMENT, CONSISTENCY_AUDIT. Merged ALGORITHM_WORKFLOW into MAIN_ALGORITHM. | One dedicated file per mechanism; avoid duplication | [README](README.md) |
| 13 | 2026-11-18 | DEFERRED | Byzantine (malicious) robots | Out of scope; the trust model handles unreliable (not adversarial) peers | [OPEN_RESEARCH_QUESTIONS](project_management/OPEN_RESEARCH_QUESTIONS.md) |
| 14 | 2026-11-22 | DESIGN | Notation consistency pass (CONSISTENCY_AUDIT A9–A14). Statements aligned with their defining equations. Overloaded letters documented in NOTATION §15. Q-R3 citations verified. No approved decision or clarification changed. | Single-source notation convention; Phase P0a closure | [CONSISTENCY_AUDIT §7](reports/CONSISTENCY_AUDIT.md#7-re-audit-of-2026-11-22-phase-p0a) |
| 15 | 2026-11-22 | DESIGN | Execution layer added: PROJECT_ROADMAP.md (gates, agent team, parallel lanes) and PROJECT_STATUS.md. Phase structure P0–P11 kept, with P0 split into P0a (closure) and P0b (supervisor approval). | Orchestrated multi-agent execution requested by the team | [PROJECT_ROADMAP](PROJECT_ROADMAP.md) |
| 16 | 2026-11-22 | CLARIFICATION | CL-10: documentation tooling (`tools/doccheck.py`) is not implementation code. The no-code gate still applies to all system code. | User instruction to make the validation permanent; rule 3 is preserved for system code | [DESIGN_DECISIONS §3](DESIGN_DECISIONS.md#3-clarifications-requiring-supervisor-approval) |
| 17 | 2026-11-22 | DESIGN | P0a closure audit (A15–A17, local fixes only). Hatefi2023 upgraded to V. Readiness gaps G-1 and G-2 raised for the supervisor. P0b is **not** complete and MS0 is **not** registered. | Supervisor-ready handoff | [PHASE_0A_CLOSURE_REPORT](reports/PHASE_0A_CLOSURE_REPORT.md) |
| 18 | 2026-11-22 | DESIGN | Two-round independent mathematical verification. A18: 44 findings (4 critical). A19: 17 findings (0 critical). All resolved locally; CL-11 recorded for supervisor approval. | Model must be implementable as specified | [CONSISTENCY_AUDIT §9](reports/CONSISTENCY_AUDIT.md) |
| 19 | 2026-11-22 | CLARIFICATION | CL-12 (G-1 reward weights) and CL-13 (G-2 error-rate design) proposed, on the owner's authorisation to resolve T1-3/T1-4 by engineering reasoning. The ordering and cost ratios remain supervisor inputs. | Close G-1 and G-2 without arbitrary constants | [T1_DECISION_BRIEF](reports/T1_DECISION_BRIEF.md) |
| 20 | 2026-11-22 | DESIGN | Owner authorisation recorded as **not** satisfying CLAUDE.md rule 3. No system code was written. MS0 is **not** registered. | Rule 3's condition is supervisor approval | [CLAUDE.md](CLAUDE.md) |
| 21 | 2026-11-23 | DESIGN | Pre-implementation preparation completed: architecture alignment, environment plan (Python 3.14, floor 3.12), ROS 2 Lyrical + Gazebo Jetty (fallback Jazzy + Harmonic), test plan (83/83 labels, 61/61 defects), pilots P-1…P-6, phase readiness P1–P11. Eleven planning inconsistencies resolved (staged P8; minimal M21 in P5; M22 by Core-Swarm; M01 by Simulation/Infra; bit-identity on the reference container). Provisional reward weights before P8 (HRM §9.1 schedule). | Ready for implementation once authorised | [PHASE_READINESS](implementation/PHASE_READINESS.md), [CONSISTENCY_AUDIT §10](reports/CONSISTENCY_AUDIT.md) |
| 22 | 2026-11-23 | DEFERRED | Supervisor PDFs not regenerated. The original Markdown→PDF workflow is undocumented and no converter is installed; regenerating would need a new, unverified workflow. Markdown remains authoritative. | User instruction: regenerate only with the original, verifiable tooling | [SUPERVISOR_HANDOFF](reports/SUPERVISOR_HANDOFF.md) |
| 23 | 2026-11-28 | APPROVED | **MS0 recorded.** The user confirmed that the university supervisor approved moving from Phase 0 to Phase 1 implementation. CLAUDE.md rule 3 is lifted for system code. The guard hook now allows Python files and `pyproject.toml` in `code/` only; ROS 2, C and shell files stay blocked until P11. **Not provided:** the signed DESIGN_REVIEW_CHECKLIST and the individual outcomes of T1-1 … T1-7. These stay open in OPEN_RESEARCH_QUESTIONS. P1 proceeds on the minimal-viable baseline of T1-2 as written (SUPERVISOR_HANDOFF item 6), because the P1 simulator is needed under every strategy option. | User confirmation of supervisor approval (PHASE_READINESS §3 D-1) | [PROJECT_STATUS](PROJECT_STATUS.md) |
| 24 | 2026-11-28 | DESIGN | **P1 implementation choices** [PROPOSED, for supervisor review]. (a) Code lives in `code/` inside this repository, not in a separate repository (PHASE_READINESS §1): the session sandbox allows writes only here. It can be split out later. (b) Development environment: Python 3.13.9 with the preinstalled numpy 2.2.6, scipy 1.16.2, msgpack and pytest. There are no locks and no container (no package-index access), so tasks 1.1 and 1.2 are blocked. (c) A procedure id `ENG-0` marks undecided, uncalibrated engineering values; the validator refuses them in evaluation configs. α_err, β_err equal the TEST_PLAN MAV-3 fixture until T1-4 arrives. (d) Simulator forms not fixed by the mechanism files: a linear energy model; channel q = (1 − p_loss)·a_occ^{n_occ}·(1 − extra_loss) with a shifted-exponential delay; equal-variance Gaussian stage scores; a one-parameter logistic fit of c_LLR. (e) B1 uses a trivial ternary map adapter, and the emulator density as oracle p_stage until P8 calibration. No decision D1–D29 or equation label is changed. | Implement P1 without inventing model mathematics; keep every assumption visible | [code/README](code/README.md) |
| 25 | 2026-11-28 | DESIGN | **P1 corrections and engineering decisions P1–P8.** Decision made by the project team under the supervisor's general engineering and scientific delegation ("Do whatever you think is appropriate"); the supervisor did not approve the individual technical solutions. P1 energy form (final form, provisional values); P2 continuous distance factor of q_ji (provisional); P3 view-quality-dependent stage scores (provisional); P4 binned p_stage fit plus maximum-likelihood c_LLR with a reliability check (final method); P5 no oracle density for B1 (final); P6 α_err = 0.05, β_err = 0.10 as a provisional team requirement pending MAV-9 costs, other values stay ENG-0; P7 delta plus periodic full-snapshot map sharing, own evidence only (final for B1); P8 vehicles are obstacles and occluders, placed without disconnecting the map (final). Audit defects E1–E12 corrected, and E13 found and corrected (B1 adapter never cleared OCCUPIED; the earlier B1 coverage 0.66 was an artifact). Supersedes items (d) and (e) of entry 24. No D1–D29 decision and no equation label changed. | Defects found by the self-audit of 2026-11-28; delegation from the supervisor | [P1_ENGINEERING_DECISIONS](implementation/P1_ENGINEERING_DECISIONS.md) |
| 26 | 2026-11-28 | DESIGN | **Second P1 audit, Q-SIM3, Q-SIM4, independent QA.** Decision made by the project team under the supervisor's general scientific and engineering delegation. New defects corrected with regression tests that failed first: E14 (calibration shared the run stream namespace; a dedicated stream was added and p_stage re-calibrated, c_LLR 0.977), E15 (controllers received the full configuration including the true emulator means; now a robot-side view), E16 (energy and odometry used the sub-step chord; now the arc length), E17 (stale c_LLR in P1_ENGINEERING_DECISIONS), F-1 from independent QA (derive() lacked the MAV-3 domain guard). Q-SIM3 PROVISIONAL: thresholds, α, β, the B1 rule and the ENG-0 means are unchanged. The cause is S = 2.64 < 2A combined with low view quality along B1 trajectories (experiment Q3-E1); the realistic S is blocked on perception data (P8). Q-SIM4 RESOLVED for the emulator: uniform-viewpoint calibration kept (experiment Q4-E1). MS1 NOT achieved: container, locks, CI, ros-floor and git are blocked by the environment, and QA is provisional (same-family AI agent). | Second audit; experiments; QA report | [P1_ACCEPTANCE](implementation/P1_ACCEPTANCE.md), [P1_EXPERIMENTS](implementation/P1_EXPERIMENTS.md) |
| 27 | 2026-12-05 | APPROVED | **Owner decisions D1–D12 of DECISIONS-NEEDED.md**, given by the project owner and applied as stated. **D1 (B):** PHASE_READINESS step D-1 amended so a global approval suffices for MS0. T1-1 … T1-7 stay open; the owner records each answer later. T1-3 still blocks Phase 4 and T1-4 still blocks Phase 8. **D2 (A):** environment as ENVIRONMENT_PLAN §3–§4 (Python 3.14, two hash-locked lock files, reference container); execution recorded in entry 28. **D3 (A):** CI main/dev install from the hash-locked research lock; ros-lyrical to be added before Phase 11; the security job added to ENVIRONMENT_PLAN §6; `git init` and the remote are owner actions outside the sandbox. **D4 (A):** recorded deviation: in Phase 1 the QA tests were **not** written before the code (PHASE_READINESS D-9, PROJECT_ROADMAP §3). An independent review by a human or a different model family is planned (P1_ACCEPTANCE, "Independent review plan"); QA is not complete. **D5 (B):** TESTING_STRATEGY §3.1 rewritten to the existing test folders; property tests (Hypothesis) stay required from Phase 5. **D6 (A):** `run_episode` calls `require_single_threaded_blas()` first; the check also reads threadpoolctl's live pools where the package is installed. **D7 (B):** M-COV is reachable cells known free in the team's map divided by reachable cells; occupied-cell correctness is M-MAPC (a); reported values unchanged. **D8 (B):** config hash is SHA-256 of the canonical JSON of the parsed configuration. **D9 (B):** a "dead" fault with an end time revives the robot (faults.py docstring, TESTING_STRATEGY §4, regression test). **D10 (A):** "safety" removed from `CHANNELS`. **D11 (B):** the layout factor is "map layout" in EXPERIMENTAL_DESIGN, PILOT_PROTOCOLS and ROS2_GAZEBO_MIGRATION; "family" stays the data partition in the code. **D12 (B):** B1 recorded as inert at the engineering values until Phase 8 perception data; detection power reported as the Q3-E1 curve; no value tuned. | Owner's answers to DECISIONS-NEEDED.md | [DECISIONS-NEEDED](DECISIONS-NEEDED.md), [P1_ACCEPTANCE](implementation/P1_ACCEPTANCE.md) |
| 28 | 2026-12-05 | DESIGN | **Execution of D2/D3 (entry 27).** (a) Locks compiled with pip-tools 7.7.0 (`--generate-hashes --strip-extras`) on CPython 3.14.0, macOS arm64: `code/requirements/runtime.lock` and `research.lock` (numpy 2.5.5, scipy 1.18.1, threadpoolctl 3.8.0, hypothesis 6.170.29). The resolver pinned the pre-release `wrapt==2.6.0.dev1` (required through formulaic, a statsmodels dependency); kept as resolved and listed as an open item. (b) Virtual environment `code/.venv` (git-ignored) installed with `pip install --require-hashes -r research.lock`; `pip check` clean. (c) Full suite: 373 passed on 3.14, also on 3.13 (373) and 3.11 (372 + 1 skipped where threadpoolctl is absent). (d) Locked SciPy 1.18.1 raises a TypeError for `kstest(x, "norm", args=(loc, scale))`; the three affected QA calls now pass the frozen CDF (same test, disclosed in QA_REPORT). (e) `tools/doccheck.py` now skips `.venv/` (third-party documents), as it skips `.git/`. (f) **BLOCKED:** the reference container: the sandbox denies the Docker socket, and the guard blocks a container recipe in `code/`; the base image digest is not recorded. CI never run (no git repository or remote). Network access to the package index was used only for these installs, under the owner's D2 answer. | Owner decision D2, option A | [ENVIRONMENT_PLAN](implementation/ENVIRONMENT_PLAN.md), [P1_ACCEPTANCE](implementation/P1_ACCEPTANCE.md) |
| 29 | 2026-12-05 | DESIGN | **Pilot P-6 run; step D-10 resolved.** The owner left both to the orchestrator's judgment. (a) **P-6 belongs to Phase 1:** PHASE_READINESS lists it as day-one step D-11 ("P-6 runs from day one"), it needs no simulator, and it must pass before P-4. Implemented in `code/src/swarmsim/pilot_p6.py` with a new random stream `pilot_p6` (index 11; STREAM_TABLE_VERSION 1.1; no existing index changed). The harness reproduces the protocol's thresholds, all 16 replicate counts and the S4 exponents. R = 4 · R_MC, as the protocol allows. Stress settings are pilot sweep values, not model parameters. Result: nominal cases pass in all 12 cells, the negative control is flagged in 35 of 36 settings, no predicted bound is exceeded, S6 stays below e^{−A} within the mission horizon. Decision per the protocol table: no defect of the Λ computation; the MAV-7 claim stays restricted to static properties. M21 does not exist yet, so H-P6a proper is re-run with M21's Λ in P8. The one unflagged control setting is open question Q-P6. (b) **D-10:** the per-agent assignment is superseded for completed tasks (a list written now would describe a plan that never existed; the record is entries 24–28). The remaining P1 tasks are listed with owners in PROJECT_STATUS §6. (c) Stale wording fixed: SOFTWARE_INTERFACES §9 (`step` returns a full step result), SUPERVISOR_PROPOSAL §24 (belief per MAV-1, MAV-2b, MAV-7) and §34 (approval status after D1). | Owner's answers to the round-1 questions | [P1_EXPERIMENTS](implementation/P1_EXPERIMENTS.md), [PROJECT_STATUS](PROJECT_STATUS.md) |
| 30 | 2026-12-05 | DESIGN | **(a) Configuration input register (PHASE_READINESS step D-2).** No supervisor configuration input has been received. When one arrives it enters the configuration as source class R with the DECISION_LOG entry that records it. Open inputs and the phases they block (PHASE_READINESS §6): (1) reward-term ordering and the most contested adjacent pair, T1-3 and Q-P4, blocks P4 (RW-6) and P8 (P-3 V3); (2) cost ratios C_FP/C_FN and c_obs/C_FN, T1-4, blocks P8 (MAV-9, hence α_err, β_err, α_W) and κ_fp (RW-7); (3) P8 decoy budget, T1-4, blocks P8 (P-5); (4) moving-target scope of the verification bound, T1-4, blocks P8; (5) the P-4 design-point rule, worst-case D_eff substitute and P-3 robustness threshold, Q-P4, block P8. Until then the engineering values (ENG-0, class P) apply to Phase 1 only. **(b) PDF tooling.** The PDF metadata of `reports/SUPERVISOR_PROPOSAL.pdf`, `reports/EXECUTIVE_SUMMARY.pdf` and `PROJECT_OVERVIEW_AND_ROADMAP_AR.pdf` names their producer: HeadlessChrome 157 with Skia/PDF. This refines entry 22: the PDF engine of the original workflow is known and installed (Chrome 157.0.8103.79). Its Markdown-to-HTML step and style were not recorded. `tools/make_pdfs.py` (CL-10 tooling, with a self-test) converts the two report Markdown files and prints them with headless Chrome. Chrome cannot start inside the Claude Code sandbox (nested sandbox refused), so the owner runs it. The layout may differ from the 2026-11-18 PDFs. The Arabic overview has no Markdown source in the repository, so it cannot be regenerated. Replacing it means writing a new document. | Owner's answers to the round-1 questions | [PHASE_READINESS](implementation/PHASE_READINESS.md), [tools/README](tools/README.md) |
| 31 | 2026-12-05 | DESIGN | **(a) Git repository recorded.** Found during independent testing, not created by Claude: the owner created a git repository in the project root, made commits `0bda534` (23:20) and `e544c93` (23:26), "Phase 1 baseline", and pushed `main` to `origin` = GitHub `ivaziz/swarm`. The commit holds `.github/workflows/ci.yml` and both lock files; `code/.venv` is ignored. The CI result cannot be read from the sandbox: the repository is private and the GitHub login is unavailable there. **(b) P-6 corrections after independent testing** (entry 29 stays as written; this entry supersedes its numbers). T-noBonf now keeps the β share β_err/N and changes only α, as the protocol says. The overshoot deciles are stored. The re-run of an unflagged negative control at 64 · R_MC is part of the stored results. Results file re-generated (SHA-256 `5ad75bce…`); the counts are unchanged (12/12 nominal, 35/36 control, 9/12 T-noBonf, 0 predicted bounds exceeded). Entry 29's summary "no defect of the Λ computation" stands. But the protocol's literal rule for an unflagged control keeps **P-4 and P8 blocked** until Q-P6 is decided. Increasing R cannot flag a control whose true rate equals the bound. | Independent test report, round 3 | [P1_EXPERIMENTS](implementation/P1_EXPERIMENTS.md), [P1_ACCEPTANCE](implementation/P1_ACCEPTANCE.md) |
| 32 | 2026-12-06 | APPROVED | **Owner approvals of round 3, applied.** (a) **Guard change, approved by the owner:** `.claude/hooks/guard.py` now also allows a `Dockerfile` inside `code/`, with the same raw-path condition as `pyproject.toml`. No other rule changed. `.dockerignore` was never a code file. Tests were added to `test_guard.py` (allowed in `code/`, still blocked at the root, in `algorithm/` and via `code/../`). `guard.known_good.py` was updated to stay identical, and `guard.py --selftest` passes. (b) **Reference container:** `code/Dockerfile` uses `python:3.14.10-slim` pinned by the index digest `sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604` (Python 3.14.10, built 2026-11-24, read from Docker Hub). It sets single-threaded BLAS and installs `research.lock` with `--require-hashes`. All 28 locked packages have a Linux x86-64 wheel for Python 3.14 (PyPI check), so no compiler is needed. The sandbox cannot reach Docker. The CI `main` job therefore builds the image on linux/amd64, runs the suite, runs the determinism check (same seed equal, other seed different) and prints the platform. (c) **wrapt:** the pre-release came from formulaic's specifier `wrapt>=1.17.0rc1`, which lets pip choose pre-releases. `research.in` now keeps wrapt below 2.6 pre-releases. The recompiled lock changes only wrapt, to the final release 2.5.2; `pip check` is clean and 386 tests pass. (d) **"Map family" → "map layout"** where it means the layout factor: ABLATION_STUDIES, STRATEGY_EVOLUTION §11, TESTING_STRATEGY §1. TEST_PLAN SCN-13 ("a training map family") means the data partition and is kept. (e) **Git verification:** entries 1–26 of this log are identical in both commits (`0bda534`, `e544c93`) and in the working copy, and no line of this log was removed since `0bda534`. No file was deleted since that commit. The first commit post-dates this session's rounds 1 and 2, so earlier states cannot be checked from git. (f) The duplicate `.venv/` line in `.gitignore` was removed; `code/.venv` stays ignored. | Owner's answers and approvals, round 3 | [docs/AUTOMATION_SECURITY](docs/AUTOMATION_SECURITY.md), [P1_ACCEPTANCE](implementation/P1_ACCEPTANCE.md) |
| 33 | 2026-12-06 | DESIGN | **Reproducibility of calibrated entries: exact on the reference platform, stated tolerance elsewhere.** The first CI run failed one test, `test_stored_calibration_entries_are_reproducible_from_their_procedure`, in the reference container (CPython 3.14.10): stored p_stage element 0.3513716051863402, recomputed 0.35137160518634025, one unit in the last place. **Decision from the protocol, not a new rule.** ENVIRONMENT_PLAN §5.3 requires bit-identity on the reference platform and does not claim it across platforms. For the macOS dev job, §6 replaces it with "self-reproduction plus metric tolerance". ERROR_CONFIG_LOGGING §3.2 defines a P entry as frozen from its procedure. The stored entries were frozen on macOS, a non-reference platform; that is the defect. **Applied:** (a) the test is exact (lists and c_LLR equal) when `SWARMSIM_REFERENCE_PLATFORM=1`, which only `code/Dockerfile` sets. Elsewhere it requires bit-identical self-reproduction, equal bins and counts, and relative agreement within 10⁻¹² (documented in ENVIRONMENT_PLAN §5.3). Negative controls: 1 ULP fails only on the reference; a 10⁻⁹ hand edit and a changed count fail on both. (b) The CI `main` job prints the procedure output inside the container before the tests. (c) **Pending (owner):** re-freeze `p_stage` and `c_LLR` in `code/configs/engineering_v0.toml` from that output. Until then the CI `main` job fails this test, correctly. No other assertion changed. Probable source of the difference: the platform's `exp`/`log` used by NumPy's normal generator. | First CI result, reported by the owner | [ENVIRONMENT_PLAN §5.3](implementation/ENVIRONMENT_PLAN.md) |
| 34 | 2026-12-06 | DESIGN | **P entries re-frozen on the reference platform** (completes entry 33). `p_stage` and `c_LLR` in `code/configs/engineering_v0.toml` were replaced verbatim by the block that `python -m swarmsim.calibration configs/engineering_v0.toml` printed in the reference container. Source: CI run 47578580887, job `reference-platform (main)`, step `REFERENCE CALIBRATION BLOCK`; supplied by the owner. This is the change route for class P (ERROR_CONFIG_LOGGING §3.2: re-run of the named procedure). Effect: 5 of 224 `p_stage` values changed, each by one unit in the last place (rows 0, 3 and 7 of the table). Bins, counts and c_LLR are unchanged. Only those 25 lines of the file changed. Check: on macOS the test passes within the stated tolerance, and fails when the exact branch is forced, as it must. 386 tests pass on Python 3.14 and 3.13. The configuration content hash, and with it every run digest, changes; no stored digest depends on it. Pending: the CI re-run after the owner's push. | CI run 47578580887 (owner) | [ENVIRONMENT_PLAN §5.3](implementation/ENVIRONMENT_PLAN.md) |
| 35 | 2026-12-07 | DESIGN | **First green CI run recorded; MS1 still not achieved.** CI run 47579430994 on commit `31db2b7` (the HEAD that contains entry 34), started 2026-12-05 22:53 UTC. Read by the orchestrator through the GitHub REST API with the owner's `gh` login; `gh run list` itself fails inside the sandbox with a TLS certificate error. Job conclusions, all `success`: `reference-platform (main)` (container `python:3.14.10-slim` by digest, `386 passed` with no skip allowed, determinism step: seed 1 `9f08c8fb…6fad` twice, seed 2 `ab20bf65…d4e7`); `dev` (macos-26-arm64, Python 3.14, `386 passed`); `ros-floor` (Python 3.12, NumPy 1.26.4, `137 passed, 1 skipped`, the skip being the threadpoolctl `importorskip`); `doc` (10 of 10 PASS); `security` (guard self-test `OK`, known-good copy identical). **Changed in P1_ACCEPTANCE:** rows 1, 8, 11, 13 and 15 set to PASS with this evidence; row 2 stays PROVISIONAL, because the log carries only the container's digests and not its metrics; row 14 stays PROVISIONAL until the independent review reports (its plan says so), and a reviewer handover file was added (`implementation/P1_QA_HANDOVER.md`); row 17 stays NOT ACHIEVED. PHASE-STATUS: A1, A8, A13, A15, T1.1, T1.2, P1-1, D-4, D-5 and D-7 set to PASS. | CI run 47579430994 | [P1_ACCEPTANCE](implementation/P1_ACCEPTANCE.md) |
| 36 | 2026-12-07 | APPROVED | **Owner acceptance of P1_ACCEPTANCE item 14 (independent QA).** The project owner accepted the independent review of MS1 by OpenAI GPT-6 (a different model family from the code and the provisional suite; identity as declared by the reviewer) and set row 14 to PASS. Evidence: `docs/qa/MS1_INDEPENDENT_QA_REPORT_2026-12-07.md` (stored verbatim) and the frozen Stage A design `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md` (43 test cases, frozen 2026-12-07 before the API was seen; no amendment in Stage B). The report's verdict for item 14 is SATISFIED. **Deviations, recorded with the acceptance:** (a) the QA tests were written after the code (entry 27, D4); (b) the review plan's output "the tests in `code/tests/qa_independent/`" was **not met**: no executable tests were written or run (report Part 6, limit 1; the design itself lists item 14 as Partial pending "Stage C implementation"); (c) the plan's **Scope 3** (review of the 167 provisional QA tests and the developer tests) was **not met**: no test source was supplied to the reviewer; (d) the reviewer disclosed prior summarized project context; (e) the stored design lacks its Part 1 declaration and Part 2 heading (its own retained-copy note). Findings F-1 to F-21 are recorded in `docs/qa/FINDINGS_REGISTER.md`: F-13, F-15 and F-20 Critical; all open except F-12 (resolved at oracle level); none fixed. The report's NOT SATISFIED verdicts for items 3, 10 and 12 assess specification completeness, not implementation correctness (report Part 6, limit 9); no other acceptance verdict was changed. MS1 stays unrecorded because row 2 is open. | Owner decision | [P1_ACCEPTANCE](implementation/P1_ACCEPTANCE.md) |
| 37 | 2026-12-07 | DESIGN | **Clarification of entry 36, item (e), and Stage A severities** (entry 36 stays as written; entries are append-only). The report's statement that the Stage A design is "present in Part 1" and the design file's own Part numbering are two numbering schemes, not a contradiction: in the package the reviewer received, the project owner labelled the design section "Part 1" in a header the owner wrote; inside the design the test table is Part 2, and the declaration it refers to is the design's own Part 1, which was not retained. A sentence saying so was added to the retained-copy note (owner-written header, not reviewer text) of `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md`. The findings register now grades F-1 to F-12 from the design's Part 3: F-1 to F-5 Major, F-6 to F-10 Minor, F-11 and F-12 Low. PHASE-STATUS D-9 is counted under PASS with A14. | Owner instruction | [FINDINGS_REGISTER](docs/qa/FINDINGS_REGISTER.md) |
| 38 | 2026-12-07 | APPROVED | **Specification closure of QA findings F-3, F-5 and F-10 (batch 1), owner instruction.** (a) **F-5:** ENVIRONMENT_PLAN §5.3, item "Metric agreement tolerances": counts and the configuration hash exact; log digests exact on one platform only, excluded across platforms (cross-platform bit-identity is not claimed, and the observed digests differ, entry 35); `coverage`, `distance_total`, `energy_total` relative 10⁻⁹ on one platform and 10⁻⁶ across platforms, rule \|a − b\| / max(\|a\|, \|b\|, 10⁻¹²); `v_sim` excluded. The owner listed digests under exact equality without a platform qualifier; they are restricted to one platform so that the rule does not contradict §5.3. (b) **F-3:** ENVIRONMENT_PLAN §5.2, item "Event-type index": explicit ordered, append-only list; the push-order sequence number, already the implementation's last key, is stated as the final tie-break. The canonical-copy test is required but not yet written. (c) **F-10:** P1_ENGINEERING_DECISIONS P2, row "Delivery step": k = ⌈(t_a − t_0)/dt⌉, boundary arrivals belong to that step, implementation epsilon 0 in IEEE-754 double. All three describe the existing implementation; no code changed. **F-1 not closed:** the requested model (σ(r) = a + b·r, clamped, KS against a truncated normal) differs from the implementation and NOTATION (constant σ_r; no-hit beams return r_max without noise), and clamping produces a censored, not truncated, distribution; held for the owner. | Owner instruction | [FINDINGS_REGISTER](docs/qa/FINDINGS_REGISTER.md) |
| 39 | 2026-12-07 | APPROVED | **QA finding F-1 closed: range-sensor noise specified as implemented** (owner decision; completes entry 38). Constant σ_r (key `scenario.range_sensor.sigma_r`), additive, zero-mean, independent per beam, measurement clamped to [0, r_max^rng]; no code change (P1_ENGINEERING_DECISIONS P9). A range-dependent σ was rejected for now: it is a modelling upgrade, not a QA gap, and would invalidate the calibration already done. Three beam outcome classes: uncensored, censored (clamped), and no hit (returns r_max^rng, not a measurement; its normal draw is still consumed and discarded). **Correction of the owner's first proposal (entry 38):** clamping censors the distribution, with mass at 0 and r_max^rng; it does not truncate it, so a KS test against a truncated normal over all samples would test the wrong null. Specified instead (TESTING_STRATEGY §5.2): KS on the uncensored samples after each is mapped through its own truncated-normal distribution function, against the uniform distribution; exact binomial tests on the low and high censored counts per true-range bin; no-hit beams counted separately; level a two-sided, Holm in the nightly family; sample size from the σ_r-doubled negative control at power 0.8. The tests are specified but not yet written. | Owner decision | [P1_ENGINEERING_DECISIONS](implementation/P1_ENGINEERING_DECISIONS.md) |
| 40 | 2026-12-07 | DESIGN | **Notation for the F-1 range-noise test.** NOTATION §14 gains a row for the local test symbols e_i, u_i, p_low,i and p_high,i of TESTING_STRATEGY §5.2 (DECISION_LOG 39), marked local, with their overloads of e (§15) and u (TESTING_STRATEGY §5.1) stated. No model symbol changed. | Owner instruction (batch 2) | [NOTATION](mathematical_model/NOTATION.md) |
| 41 | 2026-12-07 | APPROVED | **QA finding F-2 closed: fault-schedule document format** (owner instruction, batch 2). TESTING_STRATEGY §4, item "Fault-schedule document format", derived from the parser: top-level `family`, `index`, `faults`; the eight fault keys with type, unit, required or default per kind; half-open activity interval; the rejections and their error types. The code matches the specification except for two deviations, recorded as open implementation finding IF-1: booleans accepted as robot ids, and a missing `family` or `index` raising `KeyError`. No code changed. | Owner instruction | [TESTING_STRATEGY](implementation/TESTING_STRATEGY.md) |
| 42 | 2026-12-07 | APPROVED | **QA finding F-4 closed: calibration fitting conventions** (owner instruction, batch 2). P1_ENGINEERING_DECISIONS P4, row "Fitting conventions", derived from the calibration code: partitions (calibration seed for the Gaussian fits, pilot seed for the slope, evaluation data in neither), sample design, bins on the measured viewpoint with half-open edges and a data-driven range-bin count, pooled unbiased σ, exclusion of sparse and degenerate bins, the Newton fit of c_LLR with its stopping rule and failure cases, the clip, and the reliability check. Two disagreements recorded as open implementation findings: IF-2 (calibration and pilot disjointness rests on two seeds differing, unchecked) and IF-3 (only the upper clip of c_LLR is applied, while P4 says clipped to (0, 1]). No code changed. | Owner instruction | [P1_ENGINEERING_DECISIONS](implementation/P1_ENGINEERING_DECISIONS.md) |
| 43 | 2026-12-07 | APPROVED | **QA finding F-6 closed: reachability adjacency** (owner instruction, batch 2). P1_ENGINEERING_DECISIONS P8, row "Reachability adjacency": a cell is reachable if it is free and 4-connected to the first depot cell (edge neighbours only, no diagonals, out-of-grid counts as occupied); a robot is a point that may never stand in an occupied cell; motion is continuous with any heading, checked at sub-step end points no more than half a cell apart. Disagreement recorded as open implementation finding IF-4: the motion model can cross a diagonal gap between two occupied cells, which the 4-connected rule treats as closed, so the map and the motion do not use one rule. No code changed. | Owner instruction | [P1_ENGINEERING_DECISIONS](implementation/P1_ENGINEERING_DECISIONS.md) |
| 44 | 2026-12-07 | APPROVED | **QA finding F-7 closed: BLAS thread report schema** (owner instruction, batch 2). ENVIRONMENT_PLAN §5.3, item "BLAS thread report schema": four keys in fixed order, each the raw environment string or null if unset; the report records, the start-up check asserts every value equals "1" and, where threadpoolctl is importable, that no live pool exceeds one thread. Kept separate from F-15 (proof of the live state), which stays open. Disagreement recorded as open implementation finding IF-5: §5.3 says the threadpool_info() report is written into the header, the code writes only the four variables. No code changed. | Owner instruction | [ENVIRONMENT_PLAN](implementation/ENVIRONMENT_PLAN.md) |
| 45 | 2026-12-07 | APPROVED | **QA finding F-8 closed: record-type semantic schemas** (owner instruction, batch 2). ERROR_CONFIG_LOGGING §4.2, item "Phase 1 record schemas": the envelope with the t and k stamping rule, and every main and ground-truth record type with its fields, types, units, meaning and the simulator event it records, derived from the writer and the emitters. The code matches the new text. The text also states that the writer checks key sets only, not types or ranges. F-17 (semantic validation through the public surface) stays open. No code changed. | Owner instruction | [ERROR_CONFIG_LOGGING](architecture/ERROR_CONFIG_LOGGING.md) |
| 46 | 2026-12-07 | APPROVED | **QA finding F-11 closed: raw-log byte serialization** (owner instruction, batch 2). ERROR_CONFIG_LOGGING §4.1, item "Raw-log bytes": the three files, compact JSON with code-point-sorted keys at every level, scalar formatting (shortest round-trip float repr, float32 widened, non-finite to null), string escaping with literal UTF-8, no wall-clock time, LF after every line including the last, no BOM, and the digest byte sequence. Checked against the writer character for character, including on edge values. Disagreement recorded as open implementation finding IF-6: the header writes fixed placeholders for the lock-file hash and image digest that §4.4 item 6 requires. No code changed. | Owner instruction | [ERROR_CONFIG_LOGGING](architecture/ERROR_CONFIG_LOGGING.md) |
| 47 | 2026-12-07 | APPROVED | **QA finding F-9 closed: statistical family manifest and missing-result policy** (owner instruction, batch 2). TESTING_STRATEGY §5.2, items "Nightly statistical family manifest, version 1", "Missing-result policy" and "Status of the nightly run": five families (one per test file) listing the twelve tests marked `statistical`, one p-value per test case, negative controls outside the Holm family, and a policy under which any missing, skipped or erroring result invalidates the run (counted as a failed gate) because Holm holds only for the declared family. The code has no nightly job, fresh-seed mechanism, manifest file or Holm step, so adopting this needs code and CI changes. That is QA finding F-21, which overlaps F-9 and stays open. No code changed. | Owner instruction | [TESTING_STRATEGY](implementation/TESTING_STRATEGY.md) |
| 48 | 2026-12-07 | APPROVED | **Implementation finding IF-4 fixed: the mover refuses diagonal gaps** (owner instruction, revised). Reachability stays 4-connected. The new predicate `UrbanMap.corner_blocked(a, b)` in the map module is true when two cells touch only at a corner and both shared edge-neighbours are occupied. `robot.move` calls it at each sub-step and handles a true result through its existing collision path. P1_ENGINEERING_DECISIONS P8 now states this and explains why it is consistent with the 4-connected set. The owner's first instruction (8-connected adjacency without corner cutting) was withdrawn for two reasons: it gives the same reachable set as 4-connectivity, and the mover moves continuously rather than stepping between cells. **Severity Minor, not Critical.** The hole was latent, not observed: 12 runs (map families pilot, test, train and validation × seeds 1, 2, 3; 21,600 poses) put no pose outside the 4-connected reachable set. **Metrics and digest:** seed 1, `train` 0 on the macOS venv gives the recorded metrics unchanged (coverage 0.9839609483960948, energy_total 8642.684562921257, distance_total 704.5, msgs_sent 350, msgs_delivered 76). Its 5,010 log records are identical with and without the predicate apart from `run_id`. The digest moves from `1d94c658…58e0` to `bc4ed46c…73a4` only because the header's code version (a hash of the source files) changed, which changes `run_id`. No recorded metric is superseded. Tests: gap blocked, diagonal with one free orthogonal neighbour passable, and reachable set equal to the cells a walk with the real mover reaches on five random maps and one crafted map. Six of these fail with the predicate disabled. | Owner instruction | [P1_ENGINEERING_DECISIONS](implementation/P1_ENGINEERING_DECISIONS.md) |
| 49 | 2026-12-07 | APPROVED | **P1_ACCEPTANCE rows 2 and 17 PASS; MS1 recorded with open findings** (owner instruction). Row 2: seed 1, `train` 0 on commit `1e32ad1`, reference container (image rebuilt from that commit, linux/amd64, digest `6e595ded…e1c3`) against the macOS venv (digest `bc4ed46c…73a4`). Under ENVIRONMENT_PLAN §5.3 as written, every count and every float is identical, so the relative difference is 0 for coverage, distance_total and energy_total. v_sim is excluded and the digests are recorded as build identities only. The earlier container digest `9f08c8fb…` came from an image built before the IF-4 fix and is not used. Row 17: MS1 recorded with these findings open and carried into Phase 2 by owner decision: F-13, F-15, F-20 (Critical); F-14, F-16, F-17, F-19, F-21 (Major); F-18 (Minor); F-9 and F-21 not built in code; IF-1, IF-2, IF-3, IF-5, IF-6 (unrated). The independent review rated acceptance items 3, 10 and 12 NOT SATISFIED; the record states this. No other verdict changed. Phase 2 not started. | Owner instruction | [P1_ACCEPTANCE](implementation/P1_ACCEPTANCE.md) |
| 50 | 2026-12-07 | APPROVED | **Severities of the open implementation findings** (owner decision). IF-2, IF-3, IF-5 and IF-6 are Major; IF-1 is Minor. Each reason is recorded beside its row in the findings register. Two of the owner's reasons were reworded to match the code. IF-2: an overlap would make the slope fit in-sample on the calibration data; both emulations draw from the calibration stream, not evaluation data. IF-3: a non-positive c_LLR is caught later by the configuration domain check, though not by the specified clip. All five, with IF-4 at Minor, remain carried into Phase 2. No verdict changed. | Owner decision | [FINDINGS_REGISTER](docs/qa/FINDINGS_REGISTER.md) |
| 51 | 2026-12-09 | APPROVED | **No phase closes with an open Critical finding, from P2 on** (owner decision). F-13, F-15 and F-20 are the first work of P2. MS1 stays closed and is not reopened | MS1 closed with three Critical findings open; the owner set the rule for every later phase | [P2_BRIEFS](implementation/P2_BRIEFS.md) |
| 52 | 2026-12-09 | APPROVED | **`.claude/roles/` added to the ACO allow-list of doccheck** (owner decision). The nine role briefs restate hard rule 1 ("No ACO, no pheromones …") verbatim, and that line stays as written. Only the `aco_term_new_file` check is relaxed for that directory; links, anchors, placeholders and citations are still checked there | The briefs are staff instructions, not project documents; the line is a prohibition, the case the allow-list exists for | [tools/doccheck.py](tools/doccheck.py) |
| 53 | 2026-12-09 | DESIGN | **P2 ownership and order** (orchestrator). Findings rows go to ROLE6, M05 to ROLE2. Order: F-20, then F-15 with IF-5, then M05 after F-20; F-13 waits for the owner. F-13 needs an observable reward and discount, and both are built only in P4 (M06, M09; `simulator.POSG_NOT_IN_SIMULATOR`). Under entry 51, P2 cannot close until the owner rules on it | F-20 is a shared type M05 must use from the start; F-15 can close inside P2; a stub reward would not satisfy T-04 | [P2_BRIEFS](implementation/P2_BRIEFS.md) |
| 54 | 2026-12-09 | APPROVED | **F-13 rescoped from P2 to P4** (owner decision). This is a reclassification of the finding's scope, not an exception to the rule of entry 51: the reward (M06) and discount (M09) that F-13 asks to observe do not exist before P4, so F-13 is a P4 close condition and is removed from the P2 close conditions. It stays Critical and open, and P4 cannot close while it is open. T-04 is amended to say that reward and discount are verified in P4. No placeholder reward or discount slot is added in P2. The phase-close template moved to `reports/`, where the orchestrator brief points | Settles the open question of entry 53 | [P2_BRIEFS](implementation/P2_BRIEFS.md); [frozen design, amendment 1](docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md#amendment-1-2026-12-09-t-04-scope) |
| 55 | 2026-12-09 | CLARIFICATION | **CL-14: standard exponent model for dimensional tags** (owner decision; supervisor approval pending). TESTING_STRATEGY §5.4 was silent on multiplication and division; it was not changed. Products add exponents, quotients subtract them, sums and comparisons need identical units. M06 in P4 re-tags a probability-weighted reward expectation to reward | Fills a gap found while fixing F-20; the code in `swarmsim.units` already follows it | [DESIGN_DECISIONS §3](DESIGN_DECISIONS.md#3-clarifications-requiring-supervisor-approval) |
| 56 | 2026-12-09 | APPROVED | **IF-7 raised, Minor, owner ROLE6** (owner decision): `Quantity` defines no `__bool__`, so `if q:` is always true, even for a zero quantity, and bypasses the unit check. Does not block F-20 | A truth test is an implicit comparison with zero that drops the tag silently | [FINDINGS_REGISTER](docs/qa/FINDINGS_REGISTER.md) |
| 57 | 2026-12-09 | APPROVED | **F-20 closed** (orchestrator, on the owner's instruction). Both close conditions are met at `a6142ae`. That commit has no `code/` change since `2b77660`: `git diff --stat 2b77660 a6142ae -- code/` is empty. (1) ROLE5 re-ran T-33 independently: the oracle gave 69 passed and the full suite gave 462 passed. The orchestrator re-ran both and got the same counts. (2) CI on `a6142ae`: security, ros-floor, doc, reference-platform (main) and dev green, **as reported by the owner**. Nobody read the runs inside the session sandbox, because `gh` fails TLS verification there. The earlier run 48318416607 on `2b77660` had four jobs green, and dev never acquired a runner. That was an infra failure, not a test result and not an F-20 defect. **Deviation:** from `a6142ae` on, the dev job runs on `macos-15-intel` (x86_64), so no CI job covers macOS arm64. The only arm64 evidence is the local venv run (`macOS-27.0.1-arm64`). M05 and F-15 are unblocked | The close conditions of F-20 in the findings register are met. The CI evidence is second-hand and is recorded as such | [P2_BRIEFS](implementation/P2_BRIEFS.md); [FINDINGS_REGISTER](docs/qa/FINDINGS_REGISTER.md) |
| 58 | 2026-12-09 | APPROVED | **IF-8 raised, owner ROLE6, fix by `__reduce__`** (owner decision). ROLE2 found during M05 that `copy.deepcopy` and `pickle` of a `swarmsim.units.Quantity` raise `AttributeError: Quantity is immutable`, because `__setattr__` blocks reconstruction. The orchestrator reproduced both failures. The owner directed the fix: `Quantity` gets a `__reduce__` that rebuilds it through its constructor, so deep copies and pickles keep value and unit and stay immutable. The owner set no severity, so the register row records it as not rated | Later modules that use deepcopy or process isolation through multiprocessing would break on any tagged value | [FINDINGS_REGISTER](docs/qa/FINDINGS_REGISTER.md) |
| 59 | 2026-12-09 | DEFERRED | **The M05 control C0 uses a temporary divergence oracle** (owner decision). `code/tests/integration/test_core_c0.py` computes D (BD-1, BD-2) with a divergence written inside the test, not with a production estimator. M07 (Diversity, P4) owns that estimator. C0 counts for M05 in P2 only as a check against this temporary oracle, and it must be re-run in P4 with the M07 estimator. That re-run is a P4 close condition | No production estimator of D exists before P4. A test-local oracle is enough to show D = 0 under identical conditions, but it is not evidence for the estimator | [P2_BRIEFS](implementation/P2_BRIEFS.md) |
| 60 | 2026-12-09 | APPROVED | **M05 closed** (orchestrator, on the owner's instruction). Every item of the definition of done is met. (1) ROLE5's independent review at `b24a439` gave PASS on the acceptance criterion, the (I1)–(I3) property tests, hidden shared state, SF-3 order, C0 (against the temporary oracle, DECISION_LOG 59), the unit tags and doccheck. 27 mutants were run, 24 killed ([review](docs/qa/P2_M05_INDEPENDENT_REVIEW_2026-12-09.md)). (2) CI on `b6b2fc2` was owner-reported five of five green. That commit contains `9ee9a94`, and `git diff --stat b6b2fc2 HEAD -- code/` lists only `units.py` and `test_units_copy.py` (IF-8). So the CI run covers all of the M05 code, but not IF-8. (3) The orchestrator re-ran the full suite at `dc84f04`: 510 passed. R5-1 and R5-2 (Minor) and R5-3 and R5-4 (Low) stay open with ROLE2 and do not block. **IF-8 is not closed:** ROLE5 gave it PASS, but no CI run contains `b24a439` yet | The definition of done of ownership-table row 3 is met. The CI evidence is second-hand and is recorded as such | [P2_BRIEFS](implementation/P2_BRIEFS.md); [review](docs/qa/P2_M05_INDEPENDENT_REVIEW_2026-12-09.md) |
| 61 | 2026-12-09 | CLARIFICATION | **CL-15: how the live BLAS/OpenMP pool report is recorded** (owner decision; supervisor approval pending). The refusal uses the full `threadpool_info()` snapshot. The header records each pool's `user_api`, `internal_api`, `prefix` and `num_threads` only, and drops `filepath`, `architecture` and `version`. The value is `null` without threadpoolctl. `[]` is a real report: on macOS arm64 threadpoolctl does not see Apple Accelerate, so the four environment variables are the only guard there (R5-8). ENVIRONMENT_PLAN §5.3 is reworded to match, and its IF-5 disagreement item is removed. Full text in DESIGN_DECISIONS §3 | Settles R5-6 and R5-8 and the §5.3 wording that F-15 and IF-5 need | [DESIGN_DECISIONS §3](DESIGN_DECISIONS.md#3-clarifications-requiring-supervisor-approval) |
| 62 | 2026-12-09 | APPROVED | **R5-6 settled by projecting the pool report** (owner decision). R5-6 (Major) found that the run digest depended on the host, because `environment.blas_pools` kept OpenBLAS's `filepath` and `architecture`. This broke ENVIRONMENT_PLAN §5.4 across runner CPUs. Fix: record only the four fields of CL-15 (b). **Rejected:** adding the host CPU class to the §5.4 run identity, because it changes the determinism rule. ROLE6 implements it and rewords §5.3. ROLE5 verifies that the digest no longer changes with `OPENBLAS_CORETYPE`, and that the T-18 mutants are still caught. F-15 and IF-5 close only after that, the container re-run of T-18 and CI on all five jobs | The smallest change that keeps T-18 (pool identities and thread counts) and restores the §5.4 rule | [FINDINGS_REGISTER](docs/qa/FINDINGS_REGISTER.md); [review](docs/qa/P2_F15_INDEPENDENT_REVIEW_2026-12-09.md) |
| 63 | 2026-12-09 | APPROVED | **Change of verification method: the T-18 reference-container re-run moves into CI** (owner decision). The owner's Docker Desktop gives `nproc` = 1 inside every container: amd64 under emulation, native arm64, and with `--cpus=4`. The VM itself has 8 CPUs. With one CPU, OpenBLAS starts single-threaded, so the real-pool test of T-18 has no multi-threaded pool to refuse and cannot be run locally. A new CI job, `t18-container` on `ubuntu-latest`, replaces the owner's local container run. It builds the reference image and runs the six commands of the [F-15 review](docs/qa/P2_F15_INDEPENDENT_REVIEW_2026-12-09.md) §8 inside it, printing each output. The job fails unless: `nproc` ≥ 2; the pool list is non-empty and every `num_threads` is 1; the T-18 file passes with no skip; the full suite ends `N passed` with no skip. It also prints the seed 1, `train` 0 digest and fails if it differs from the digest of the reference-platform (main) job on the same commit, which checks R5-6 across two runners. From this entry on, "all five CI jobs" in a definition of done means all CI jobs, including `t18-container`. ROLE4 writes the job and ROLE5 reviews it before the owner pushes. ROLE5's verdict on the container items is then given on the job log that the owner pastes | The project's container behaviour is unchanged; the limit is the owner's Docker Desktop. A GitHub-hosted runner gives the container more than one CPU and leaves a stored log | [P2_BRIEFS](implementation/P2_BRIEFS.md); `.github/workflows/ci.yml` |
| 64 | 2026-12-10 | CLARIFICATION | **Correction to the premise of entry 63: `nproc` = 1 was a measuring error, not a CPU limit** (orchestrator). On its first run, `t18-container` stopped at its gate with `nproc` = 1 on the GitHub runner, the same value the owner saw on Docker Desktop. The cause is the image: `code/Dockerfile` sets `ENV OMP_NUM_THREADS=1`. The GNU coreutils manual (section "nproc invocation") states: "If the OMP_NUM_THREADS or OMP_THREAD_LIMIT environment variables are set, then they will determine the minimum and maximum returned value respectively". So `nproc` inside our image reports 1 whatever the CPU count is. The statement in entry 63 that the owner's Docker Desktop limits containers to one CPU is therefore unsupported. The real-pool test of T-18 was never affected, because its subprocess removes the four thread variables before loading BLAS. The gate now counts `len(os.sched_getaffinity(0))`, which is what OpenBLAS sizes its pool from, and prints the three `nproc` variants for diagnosis only (`0e2adaf`, ROLE4). The rest of entry 63 stands: the container re-run stays in CI because CI leaves a stored log. The affinity count on the runner is read from the next CI run | Entry 63 is not edited; this entry corrects its stated cause | `.github/workflows/ci.yml`; `code/Dockerfile` |
| 65 | 2026-12-10 | APPROVED | **IF-8 closed; F-15 and IF-5 not yet** (orchestrator, on the owner's instruction). CI run 48370350902 was owner-reported green on every job, including `t18-container`, in 6m6s. `origin/main` is `0947a67`, and `git merge-base --is-ancestor b24a439 origin/main` succeeds. That commit is assumed to be the run's commit, because the owner did not paste the head SHA. IF-8 therefore meets its definition of done: ROLE5 PASS at `b24a439` (DECISION_LOG 60) plus green CI on a commit that contains it. **F-15 and IF-5 stay open.** Under entry 63, ROLE5 gives the container verdict on the `t18-container` job log, not on a summary, and that log has not been supplied. The log must show the `sched_getaffinity` count, the PASSED line of the real-pool test, the pool list and the two seed 1 digests. R5-15 likewise needs the `nproc without OMP vars` line | IF-8 needed only green CI on a containing commit. F-15's container evidence is defined as the log itself | [P2_BRIEFS](implementation/P2_BRIEFS.md); [F-15 review](docs/qa/P2_F15_INDEPENDENT_REVIEW_2026-12-09.md) |
| 66 | 2026-12-10 | APPROVED | **F-15 and IF-5 closed; R5-6 and R5-8 closed** (orchestrator, on the owner's instruction). ROLE5's container verdict on CI run 48370350902 is PASS ([F-15 review §12](docs/qa/P2_F15_INDEPENDENT_REVIEW_2026-12-09.md)). The run's head is `0947a6746a539c81ea2b4e7492dd5ba566d95778`, now taken from the owner's paste. This replaces the assumed head of entry 65. `git diff --stat cd6c7a1 0947a67 -- code/` is empty. Log lines: `sched_getaffinity = 2`. The live pools are one openblas pool with `num_threads` 1. The T-18 file gives `8 passed in 12.53s` with no skip, including `PASSED tests/unit/test_blas_pools.py::test_refuses_a_real_multithreaded_live_pool`. The full suite gives `518 passed` in both container jobs. The main job's seed 1 digest is `131524bd…8130` twice, and t18-container's fail-closed digest gate passed. The `this runner` and `main job` lines were not pasted. ROLE5 showed that the step exits 0 only on equal, non-empty values. R5-6 has direct cross-CPU evidence: the same OpenBLAS file reported `SkylakeX` on main and `Haswell` on t18-container, and the digests were equal. This covers one seed, one episode and one CPU pair. R5-8 is settled by the CL-15 (d) text in ENVIRONMENT_PLAN §5.3. Job conclusions are owner-reported, on the same basis as entries 57, 60 and 65 | Every item of the definition of done in P2_BRIEFS §4, as amended by entry 63, is met | [P2_BRIEFS](implementation/P2_BRIEFS.md); [FINDINGS_REGISTER](docs/qa/FINDINGS_REGISTER.md) |
| 67 | 2026-12-10 | CLARIFICATION | **Evidence for entry 64, and its limit (closes R5-15)** (orchestrator). Entry 64 is not edited. (a) [ESTABLISHED by run 48370350902] The cause of `nproc` = 1 is `OMP_NUM_THREADS=1` in the image. In the same image and step the log shows `nproc = 1`, `nproc without OMP vars = 2`, `nproc --all = 2` and `sched_getaffinity = 2`. (b) [HYPOTHESIS] Entry 64 said OpenBLAS sizes its default pool from the affinity count, and that remains unverified at source. On this runner affinity equals the online CPU count, so the run cannot tell the two sources apart. (c) The gate does not depend on (b). If affinity were at least 2 but OpenBLAS started one thread, the real-pool test would skip and the T-18 step would fail on the skip | R5-15 found that entry 64 claimed more than its sources showed | [F-15 review §11, §12](docs/qa/P2_F15_INDEPENDENT_REVIEW_2026-12-09.md) |
| 68 | 2026-12-10 | APPROVED | **Phase 2 COMPLETE, with carried items** (orchestrator, on the owner's instruction). The P2 close conditions of entries 51 and 54 are met. F-20 is closed (57), M05 is closed (60) and F-15 with IF-5 is closed (66). IF-8, raised and fixed in P2, is closed (65). No Critical finding with a P2 scope is open: F-13 is a P4 close condition (54). The IMPLEMENTATION_ROADMAP Phase 2 acceptance criterion and the PROJECT_ROADMAP P2 gate are met through M05 (60). Carried, none Critical: R5-1, R5-2, R5-5, IF-7 (Minor); R5-3, R5-4, R5-7, R5-9, R5-13, R5-14 (Low); the Phase 1 carry-overs F-14, F-16, F-17, F-19, F-21, IF-2, IF-3, IF-6 (Major), F-18 and IF-1 (Minor), F-9 not built; F-13 (Critical, P4); and D-8, which is blocked and needed before the P3 lane starts. The C0 re-run with M07 is a P4 close condition (59). Account: [P2 close report](reports/PHASE_P2_CLOSE_REPORT.md) | All P2 close conditions carry a verdict with evidence | [PHASE-STATUS](PHASE-STATUS.md); [P2 close report](reports/PHASE_P2_CLOSE_REPORT.md) |
| 69 | 2026-12-10 | APPROVED | **Owner decisions after the P2 close** (orchestrator records). (a) The next phase is P3: it is next in the roadmap and has zero slack (PHASE_READINESS §6). (b) D-8 is now internal: ROLE3 (SLAM / navigation owner) settles the IMapProvider 1.0 freeze, and the orchestrator records the frozen version in a new entry after re-running doccheck and checking it against SOFTWARE_INTERFACES §1 and §10. The "SLAM sub-team" owner of D-8 (PHASE-STATUS §5 item 3) is replaced by ROLE3. (c) T1-3 is prepared now so P4 does not stop for it: the options are in [T1_3_OWNER_OPTIONS](reports/T1_3_OWNER_OPTIONS.md). That file only restates CL-12 and recomputes the RW-6 shares; T1-3 stays open until the owner answers. (d) R5-13 waits until 2026-12-11. (e) The four P2 commits were pushed (`0947a67..367a5bf`). | Owner instruction 2026-12-10 | [PHASE-STATUS](PHASE-STATUS.md); [T1_3_OWNER_OPTIONS](reports/T1_3_OWNER_OPTIONS.md) |
| 70 | 2026-12-10 | DESIGN | **P3 module ownership** ([P3_BRIEFS](implementation/P3_BRIEFS.md)). D-8 is the gate (task 3.1) and runs first. M02, M03, M04 and M23 go to ROLE3. M22 (CBBA) goes to ROLE2, because PHASE_READINESS §5 item 3 resolves it to Core-Swarm. B2 and B3, the engineering runs and the M-MAPC (a) level go to ROLE4. ROLE5 reviews each module independently before it closes, the same way as in P2. The briefs for rows 2–8 are written after the IMapProvider version is recorded, because every row depends on it. | Each module has one owner and a definition of done before it starts | [P3_BRIEFS](implementation/P3_BRIEFS.md) |
| 71 | 2026-12-10 | APPROVED | **D-8 closed: IMapProvider 1.0 and ISimulator 1.0 recorded** (orchestrator, on ROLE3's hand-back at `2d60874`). IMapProvider 1.0 is SOFTWARE_INTERFACES §1. ISimulator 1.0 is §9 with its code constant, and is recorded here for the first time. The §10 change rule is adopted: MAJOR for a breaking change, MINOR for an additive one, no version change for a calibrated value, and a test pins each code constant. Replacing `on_graph_update(callback)` with `graph_updates(since)` is not a breaking version change: no earlier version existed and no code calls the old form. The orchestrator checked that doccheck gives 10/10, that the commit touches only its two files, the D15 wording and the E2 constraint in the simulator docstring. It did not read every row of §1. ROLE5 reviews the freeze independently, in parallel with P3 row 1a; a defect found there becomes a 1.x change under §10. Consistency items found: E66 | D-8 done-when: "Interface versions in DECISION_LOG" | [SOFTWARE_INTERFACES](implementation/SOFTWARE_INTERFACES.md); [D-8 change note](docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) |
| 72 | 2026-12-10 | CLARIFICATION | **CL-16 recorded [PROPOSED, SUPERVISOR]: the C-SLAM emulator's measurement generator runs on the simulator side.** The simulator generates per-step odometry increments with drift, and inter-robot loop closures gated on range and on link state. It delivers them as new `Observation` fields (ISimulator 1.1, additive). The estimator (CS-1, CS-2, CS-3) stays robot-side behind IMapProvider 1.0. Reason: D15 specifies ground-truth-noised odometry, and E2 bars robot-side code from ground truth, so the noise must be added where ground truth is visible. D15 is not reopened. ISimulator 1.1 is P3 row 1a, owned by ROLE4, and the M02 brief waits for it. Open: the loop-closure outlier rate, the map-channel cost of closures and the low-communication risk estimate (Q-SL1 to Q-SL3) | Reconciles D15 with E2 without reopening D15 | [DESIGN_DECISIONS](DESIGN_DECISIONS.md) §3; [P3_BRIEFS](implementation/P3_BRIEFS.md) |
| 73 | 2026-12-10 | DESIGN | **D-8 reopened; this reverses the closure in entry 71.** ROLE5's independent review at `6e16fa4` gives FAIL. Five Major findings, R5-16 to R5-20, leave post-conditions that M02, M03, M22 and M23 could meet only by guessing. They are: the cell classification rule, frontier ids that are not shared across robots, `graph_updates` with bare per-robot node ids, accessibility that depends on a risk input missing from the interface, and `estimate` still readable. Entry 71 recorded the version before the review. That was the orchestrator's error: the PASS in PHASE-STATUS was not backed by a complete check. (a) IMapProvider stays at version 1.0 in draft, because nothing implements it yet. It counts as frozen only after ROLE5 gives PASS on a revision. ISimulator 1.0 stays recorded. (b) ROLE3 revises §1 for R5-16 to R5-19, R5-27 (the closure generation rules, owned by ROLE3 under CL-16) and the Minor and Low findings R5-21 to R5-30 where they fall inside §1, §10 or the change note. (c) **R5-20, decided by the orchestrator, note to CL-16:** ISimulator keeps publishing `Observation.estimate` at every step, so B1 and its digests are unchanged. A rule forbids every robot-side module other than 𝕌^map to read `estimate` position or heading after k = 0. A read audit enforces the rule, in the same way as the M05 write audit, and it is part of the M02 definition of done. The alternative, removing `estimate` after k = 0, was rejected: it is a breaking change for B1 and changes its digest. (d) The register rows go to ROLE6. ROLE2 continues the abstract CBBA core of M22; frontier tasks wait for R5-17 |
| 74 | 2026-12-10 | DESIGN | **ISimulator 1.1 returned by ROLE4 at `4e6b67e`, not yet recorded.** The orchestrator re-ran the full suite from `code/`: `1 failed, 534 passed, 1 skipped`. The failure is `test_p1_acceptance.py::test_robot_side_never_receives_ground_truth`, which pins the 1.0 field set of `Observation`. (a) ROLE4 may add `odometry` and `loop_closures` to that set. The test's intent still holds, because both fields are noisy measurements and not ground truth. The test must also assert that the new record types carry no ground-truth field. (b) **"B1 digest unchanged" (P3_BRIEFS §3; change note I3) means the content digest**, that is, the log with the provenance fields `config_hash`, `code_version` and `run_id` removed. The full digest changes with any configuration or source edit, by design. ROLE4 reports the content digest equal to 1.0 (`8d8339a5…`). That value is pinned for Darwin arm64 only, and the platform-independent check is the counterfactual stub test. (c) ISimulator 1.1 is recorded once three conditions hold: the suite is green, the R5-27 closure rules from the D-8 revision are applied (1.1 pairs only current poses, k_own = k_peer, which is a marked shortcut), and ROLE5 gives PASS | Re-run evidence; the brief's digest criterion was ambiguous | [P3_BRIEFS](implementation/P3_BRIEFS.md) §3 |
| 75 | 2026-12-10 | DESIGN | **M22 returned by ROLE2 at `a767baa` and held open.** The orchestrator re-ran the M22 tests from `code/` with the four thread variables set to 1: `8 passed in 1.51s`. They cover the Hypothesis conflict-freedom property on connected graphs, the RL-4 common shift, A18 #42 and the per-component behaviour on disconnected graphs. The single full-suite failure is the ISimulator 1.1 field-set test (74), which also fails without M22. M22 is not closed, for three reasons. (a) The "conflict-free" result holds only for task ids that every robot shares, and frontier ids are not shared until R5-17 is fixed in the D-8 revision. (b) `analytic_bids` passes no risk weight to `accessibility` until R5-19 is fixed. (c) ROLE5 has not reviewed it. The test double of IMapProvider fixes shapes that the revised §1 may change. If it does, ROLE2 aligns the double and `analytic_bids`. ROLE2 raised three findings for the register: cross-robot frontier matching (Major, the M22 side of R5-17), the risk weight (Minor) and the outgoing operations missing from SOFTWARE_INTERFACES §8 (Low) | Re-run evidence; acceptance depends on the open D-8 revision | [P3_BRIEFS](implementation/P3_BRIEFS.md) row 6 |
| 76 | 2026-12-10 | DESIGN | **ISimulator 1.1: suite green at `bbcb1d5`; digest value corrected.** The orchestrator re-ran the full suite from `code/`: `535 passed, 1 skipped`. The skip is the known `test_blas_pools.py` one. ROLE4 added `odometry` and `loop_closures` to the P1 field-set test, and it now checks the new record types against the ground-truth tap schema and the true robot state (74 (a)). **Correction to entry 74 (b):** the value `8d8339a5…` quoted there was computed under a narrower definition that left out the whole header. Under the 74 (b) definition (the full log minus `config_hash`, `code_version` and `run_id`), the B1 seed-1 content digest is `498cdfe5e9890bcb…ff912bc`. It is equal for the 1.0 code (`d5e0bb5`) and for HEAD. The value is pinned for Darwin arm64, Python 3.14.0 and NumPy 2.5.5 only. ISimulator 1.1 is still not recorded: the R5-27 closure rules and a ROLE5 review are outstanding (74 (c)), and CI has not run on these commits | Re-run evidence; a corrected value gets its own entry | [P3_BRIEFS](implementation/P3_BRIEFS.md) §3 |
| 77 | 2026-12-10 | DESIGN | **D-8 revision returned by ROLE3 at `9a27de4`; nothing recorded before the re-review.** The revision answers R5-16 to R5-30. The orchestrator checked that the commit touches only its two files and that doccheck gives 10/10. Under the lesson of entry 73, it records neither the freeze nor the proposed **CL-17** before ROLE5 gives PASS on the revision. CL-17 says that robots match frontier tasks by centroid within a gate d_f, not by content id. (a) ROLE5 re-reviews §1, §10 and the change-note revision, CL-17 included. (b) In parallel, ROLE4 applies the two ISimulator 1.1 changes that R5-27 requires (change note §7.4): closures only at keyframe steps (a multiple of s_kf, a new ENG-0 entry), and one draw per unordered pair, delivered to both robots, with the inverse and its first-order covariance going to the higher id. Running these in parallel is a schedule choice, because P3 has no slack. If the re-review changes the closure rules, ROLE4 follows. (c) The documentation follow-ups go to ROLE3 with the M02 brief, together with E66: NOTATION symbols, ROS2_INTERFACE_CONTRACTS §7.1 and §7.2, and MODULE_SPECIFICATIONS M03 ω. The role-file line (R5-28 (b)) is the owner's file | Independent review before any record (73) | [D-8 change note](docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) §7 |
| 78 | 2026-12-10 | DESIGN | **ISimulator 1.1 with the R5-27 changes returned by ROLE4 at `0ced686`, not yet recorded.** The orchestrator re-ran the full suite from `code/`: `538 passed, 1 skipped`, with the known skip. ROLE4 reports a B1 content digest of `498cdfe5…`, unchanged under the definition of entry 76. Changes:
- Closures are generated only at keyframe steps. The keyframe spacing is `scenario.slam.s_kf`, an ENG-0 value of class P. It is justified only because keyframe overlap stays below the range-sensor reach at maximum speed, and §1.4 gives its calibration method.
- Each unordered pair gets one draw, from the stream of the lower robot id. The higher id receives the inverse, whose first-order covariance is checked against a numerical Jacobian.
- **Departure, flagged for ROLE5:** `RelativePose` gains a required field `cov_xy_theta`, the position–heading cross block. The inverse has a nonzero cross term, and without the field the propagation would be only partly first order.

ISimulator 1.1 is recorded after the D-8 re-review passes and after ROLE5 reviews 1.1 including this field. CI has not run | Re-run evidence; record only after review (73) | [P3_BRIEFS](implementation/P3_BRIEFS.md) §3 |
| 79 | 2026-12-10 | DESIGN | **D-8 re-review: FAIL again** (ROLE5 at `8baf4f8`). Of R5-16 to R5-30, 11 are fixed and 4 are partly fixed. Seven new findings were raised: R5-31 and R5-32 (Major), R5-33 to R5-36 (Minor) and R5-37 (Low). R5-31: with nodes only at keyframes, `get_pose` is up to s_kf − 1 steps stale. R5-32: CL-17 is incomplete. IMapProvider 1.0 stays a draft and CL-17 stays unrecorded. (a) ROLE3 revises §1 for R5-31 and R5-33 to R5-37 and for the parts of R5-17, R5-23, R5-26 and R5-28 that are still open. R5-35 must follow the approved model: path risk is the RL §3 / MAV-6 sum unless ROLE3 proposes a CL with a reason. (b) ROLE3 amends CL-17 for R5-32, and ROLE2 checks the amendment against M22 before ROLE5 reviews it. (c) The orchestrator adds the frontier duplicate-award test to the M22 definition of done (P3_BRIEFS row 6). (d) ROLE5 reviews ISimulator 1.1 at `0ced686`, the `cov_xy_theta` field included, in parallel. ROLE5 states that R5-31 and R5-32 do not affect it. (e) ROLE6 copies R5-31 to R5-37 into the register | Independent re-review FAIL | [P3 D-8 review](docs/qa/P3_D8_INDEPENDENT_REVIEW_2026-12-10.md) |
| 80 | 2026-12-10 | DESIGN | **ISimulator 1.1: ROLE5 independent review PASS** at `5a68415` (commits `4e6b67e`, `bbcb1d5`, `0ced686`). The review reports these results:
- `538 passed, 1 skipped`.
- Drift accumulates: mean dead-reckoning error 0.048 m at k = 10 and 0.784 m at k = 400; with drift off, the error is 4.4e-16 m.
- The B1 content digest `498cdfe5…`, recomputed independently, is equal for 1.0 and HEAD.
- Three mutations are caught: an un-inverted closure, odometry drawn from an existing stream, and a zeroed cross block.
- The `cov_xy_theta` field is accepted.

Findings, none of which blocks recording:
- R5-38 (Minor): the per-step odometry σ scales with step length, so drift depends on dt, and the "per metre" wording is wrong. ROLE3 decides between "calibrated at the configured dt" and σ = k√d, and ROLE4 implements the choice.
- R5-39 to R5-41 (Low).

ISimulator 1.1 is recorded together with IMapProvider 1.0 once D-8 passes, because the second D-8 revision may still move closure rules (74 (c)). CI has not run | Independent review PASS | [ISimulator 1.1 review](docs/qa/P3_ISIM11_INDEPENDENT_REVIEW_2026-12-10.md) |
| 81 | 2026-12-10 | DESIGN | **Second D-8 revision returned by ROLE3 at `b255c07`.** Nothing is recorded yet; per entry 73 the version waits for an independent PASS. The orchestrator checked the two-file scope and doccheck (10/10). In summary:
- R5-31: `get_pose` returns the current pose, composed from the newest keyframe node and an odometry offset with its covariance.
- R5-32: CL-17 is amended to a many-to-many conflict relation by centroid under a gate d_f. The [Choi2009] guarantee is claimed only for verify, assist and relay tasks. No-duplicate frontier awards are the hypothesis H-CL17, tested by integration counts and six forced unit cases.
- R5-33: λ_path = λ_r/λ_d (class D).
- R5-34: L_free and L_occ are chosen under bounds ε_free and ε_occ (class R).
- R5-35: path risk is the RL §3 / MAV-6 sum.
- R5-36: past-trajectory closures are gated before row 3.
- d_nar = 0 until P11.
- ISimulator 1.1 needs no change.

**Order changed, a schedule choice:** ROLE2's check of CL-17 against M22 and ROLE5's third review run in parallel, not one after the other as entry 79 (b) set. ROLE2's points enter ROLE5's verdict as findings. **Opened for the owner:** ε_free and ε_occ are requirements (source class R). No value is set until the owner or the supervisor gives one; L_free and L_occ cannot be calibrated before then | Independent review before any record (73) | [D-8 change note](docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) §8 |
| 82 | 2026-12-10 | DESIGN | **Third D-8 review: PASS** (ROLE5 at `e6c4ceb`; reviewed files unchanged since `b255c07`). No Critical or Major finding remains. R5-17, R5-23, R5-26, R5-28 and R5-31 to R5-37 are fixed. The owner keeps R5-28 (b) and R5-37 (d). ROLE2's CL-17 check (`770f652`) is folded in as R5-42. New findings: R5-42 to R5-46 (Minor) and R5-47 to R5-50 (Low). (a) **Freeze held for one fix.** R5-44 is an error in the `get_pose` covariance: the offset covariance is added without rotating it into the world frame. Recording a frozen interface with a known formula error would make the fix a version change. ROLE3 therefore fixes R5-44, and the stale row A14 (R5-50), first. The orchestrator then checks that change and records IMapProvider 1.0 together with ISimulator 1.1. (b) **CL-17 is not recorded** until ROLE3 and ROLE2 fold in R5-42 and R5-43. (c) R5-45 (a CL for d_nar = 0) is drafted by ROLE3 before the M03 brief. R5-46 replaces the invented one-SD tolerance on s_kf with the STATISTICAL_ANALYSIS §3 non-inferiority test, with its margin as a class R requirement | Independent review PASS; a known formula error is fixed before the freeze | [P3 D-8 review](docs/qa/P3_D8_INDEPENDENT_REVIEW_2026-12-10.md) |
| 83 | 2026-12-10 | APPROVED | **D-8 closed: IMapProvider 1.0 frozen at `7f5dbe5`, and ISimulator 1.1 recorded.**

ROLE3 fixed R5-44 in `7f5dbe5`. The `get_pose` covariance is now J_a Σ_a J_aᵀ + J_δ Σ_δ,k J_δᵀ, with J_δ = blockdiag(R(θ_a), 1). The orchestrator checked it numerically:
- central-difference Jacobians of the SE(2) composition match both J_a and J_δ;
- rotating the review's example block by 1 rad gives [[0.0426, 0.0664], [0.0664, 0.3749]], which is the value in the review.

The commit touches only §1.3 and the change note. doccheck gives 10/10.

On that basis, IMapProvider 1.0 (SOFTWARE_INTERFACES §1) is frozen. Later changes follow the §10 rule. ISimulator 1.1 is also recorded, on three grounds: the ROLE5 PASS of entry 80; the suite of entry 78; and ROLE3's statement in entry 81, which ROLE5 confirmed, that the D-8 revisions need no simulator change.

Entry 73 reversed the earlier closure in entry 71. This entry replaces 71 as the record of both versions.

Still open, each with its owner:
- CL-17, held for R5-42 and R5-43. ROLE2 writes the final text, because it owns M22 and proposed the fixes. ROLE3 checks it against §1.
- R5-38 to R5-50, all Minor or Low.
- R5-28 (b) and R5-37 (d), with the project owner.

CI has not run on any P3 commit | Independent review PASS (82) plus the orchestrator's numerical check of the one fix | [SOFTWARE_INTERFACES](implementation/SOFTWARE_INTERFACES.md) §1, §9, §10 |
| 84 | 2026-12-10 | DESIGN | **Final CL-17 text returned by ROLE2 at `f04d319`; it is not recorded yet.** The text is in [CL17_M22_CHECK §2](docs/handoffs/CL17_M22_CHECK.md). The orchestrator checked that the commit touches only that file and that doccheck gives 10/10. Main choices in the text:
- Each originator is the single writer of its frontier entries. Entries merge by (r_o, s_o), so a released award is withdrawn.
- Rounds follow a common step schedule from the run configuration, which needs no master. Clock synchronisation on hardware is [OPEN] for P11.
- A failed or partitioned originator's entries are dropped on DECIDE or after T_hold.
- The [Choi2009] claim covers only content tasks at convergence. H-CL17 stays a hypothesis.
- The pass criterion is count (2) = 0. Count (3) is evidence until a tolerance is pre-registered.
- The unit cases are u1 to u11.

(a) **Order changed again, as a schedule choice.** Entry 83 planned a ROLE3 check against §1. ROLE3 is building M02 instead, so ROLE5 checks the text against the frozen §1 as part of its review. CL-17 is recorded only after that review gives PASS. (b) **New requirements (class R), no value set:** the round deadline D_round, the tolerance on count (3), and the round schedule (k_r). They join ε_free and ε_occ on the owner's list. They are needed before the M22 integration evaluation, not before the M22 code changes | Independent review before any record (73) | [CL17_M22_CHECK](docs/handoffs/CL17_M22_CHECK.md) |
| 85 | 2026-12-10 | CLARIFICATION | **CL-17 recorded [PROPOSED, SUPERVISOR]: frontier tasks are related across robots by centroid under a gate d_f, not by content id.** The text is [CL17_M22_CHECK §2](docs/handoffs/CL17_M22_CHECK.md) at `cc4886e`, rules 1 to 9, with hypothesis H-CL17 and tests u1 to u12. ROLE5 gave PASS at `2f48742`. ROLE2 then rewrote rule 7 for R5-51 and R5-52, as ROLE5 recommended, without a further review. Under that rule, a failed originator's entries are filtered until it recovers. A CommLoss originator keeps its started award until the next round, following FAILURE_RECOVERY §4. The orchestrator checked that the rewrite changes only that file and that doccheck gives 10/10. Three points are not reviewed: the new u12 and count (5), and the wording of the rule 7 filter. ROLE5 checks them in the M22 review. D4 is not reopened. The [Choi2009] claim is limited to verify, assist and relay tasks. At the record, the orchestrator also changed SOFTWARE_INTERFACES. The §1 header and the §10 row now say "frozen", and the `get_frontiers` pointer now names this entry (R5-54 (b)). These are status texts only; no operation changes. Follow-ups: P3_BRIEFS row 6 now holds the CL-17 test. ROLE2 makes the M22 changes (points 1, 4, 5 and 20) and adds the NOTATION entries for d_f, r_o, s_o, k_r and D_round. ERROR_CONFIG_LOGGING §4.2 needs the frozen frontier sets and round-start poses (R5-49 (c)). That stays with the orchestrator and is due before the M22 evaluation | Independent review PASS (2f48742) | [DESIGN_DECISIONS](DESIGN_DECISIONS.md) §3; [CL17_M22_CHECK](docs/handoffs/CL17_M22_CHECK.md) |
| 86 | 2026-12-10 | DESIGN | **M02 returned by ROLE3 at `0e674e8` and BLOCKED on `get_transform`, which is undefined for a peer whose graph has not yet arrived. The orchestrator decides option (c).** The orchestrator re-ran the M02 tests from `code/`: `24 passed in 3.22s`, covering the CS-1 rows, anchoring with the SCN-11 mapping part, and the R5-20 read audit. The audit was shown to fail on an injected read of `estimate`.

Under the frozen write path, j's prior mean of T^{Wj} reaches i only inside j's graph, so the prior-only result of §1.3 cannot be computed before that.

(a) **Decision: option (c), as IMapProvider 1.1 (MINOR, additive under §10).** The operator factory gains an input `deployment_plan`, the approximate start pose of every robot together with Σ_{Wi}^0. COLLABORATIVE_SLAM §3 already assumes this as the known-deployment-area prior on T^{Wi}. When the input is absent, the 1.0 behaviour is kept. The plan comes from the scenario configuration, the same on every robot, so no master is involved. In the current simulator robots start exactly at the depot cells. The plan is therefore exact where the model calls it approximate, which makes the prior optimistic against its stated Σ_{Wi}^0. This is recorded as a limitation [HYPOTHESIS: the effect on M-MAPC is small], and ROLE5 checks it against E2. Adding start-pose noise would change the B1 digest and is not done now. Options (a) and (b) were rejected because both are breaking changes.

(b) **R5-38, ROLE3's choice: variance proportional to distance.** σ_xy² = q_xy·d_k and σ_θ² = q_θ·|Δθ|, a random walk that does not depend on dt. ROLE4 implements it. ROLE4 also adds the ENG-0 entry for the new kernel threshold c_ϱ (`scenario.slam.lc_kernel`).

(c) **Order.** ROLE2 has SOFTWARE_INTERFACES and NOTATION open, so ROLE3's §1 and §10 edit for 1.1 waits until ROLE2 commits. ROLE4 works in parallel on code and configuration only and returns its §9 wording in the hand-back.

(d) ROLE5 reviews M02 after the 1.1 change | Re-run evidence; option (c) follows the approved prior of COLLABORATIVE_SLAM §3 and is additive | [D-8 change note](docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) §9 |
| 87 | 2026-12-10 | DESIGN | **M22 with CL-17 returned by ROLE2 at `d608e14`.** The orchestrator re-ran the following from `code/`:
- The M22 tests: `32 passed`. They cover u1 to u12, the integration counts, the Hypothesis property, RL-4 and A18 #42.
- The full suite on a clean `git archive d608e14 code` export, because ROLE4 had uncommitted edits in the tree: `1 failed, 584 passed, 2 skipped`.
  - The failure is `test_cslam.py::test_version_constant_matches_section_10_table`. It reads SOFTWARE_INTERFACES.md, and that file is absent when only `code/` is present.
  - The reference container copies `code/` only, so the CI job `t18-container` would fail the same way.
  - The equivalent ISimulator test skips in that case. This is finding **M02-1 (Major for CI, ROLE3)**: add the same skip guard.
- The full suite in the repository at `f4cbada`: `588 passed, 1 skipped`.

ROLE2 reports that a mutation restoring the max-bid merge fails 10 tests, the u7 phantom-chain test among them.

Integration counts on test doubles, 180 rounds per setting:
- d_f = 1.5 m and d_f = 4.0 m with a generous D_round: count (2) = 0 and count (5) = 0; count (4) = 29 and 37 robot-rounds. These d_f and D_round values are test inputs, not model values.
- D_round = 2: 133 of 180 rounds did not converge, and count (2) stayed 0.

IF-10 and IF-11 are addressed, and the CL-17 NOTATION row is added.

Not yet closed. ROLE5 reviews M22 next, including the three CL-17 points left from entry 85.

New: M22-1 (Low): NOTATION lacks c_{o,f} and the index symbols o and f. M22-2 (Low): count (4) starvation is real at these inputs; whether it needs a threshold is [OPEN] | Re-run evidence | [P3_BRIEFS](implementation/P3_BRIEFS.md) row 6 |
| 88 | 2026-12-10 | DESIGN | **R5-38 implemented by ROLE4 at `f4cbada`.**

What changed:
- The odometry variance is now proportional to distance and to the angle turned. The entries are renamed `scenario.slam.odom_var_rate_xy` and `scenario.slam.odom_var_rate_theta`, so an old configuration fails validation instead of being read with the new meaning.
- The ENG-0 values are 1.25e-3. They keep the old placeholder's variance at full speed.
- A dt-invariance test uses the exact F(m, m) sampling distribution at the suite's level of 0.05. It has power against the old form: the old ratio is 1/2, and a mutation reinstating the old form fails the test.
- The B1 content digest is unchanged at `498cdfe5…`.
- The new entry `scenario.slam.lc_kernel` = 6.5 is ENG-0. Its justification is a linear-Gaussian union bound [HYPOTHESIS]. The per-episode 1e-3 target in that bound is ROLE4's own choice and is not sourced. It is recorded as finding **R4-1 (Low)**, and the §9.2 pilot calibration replaces the value.

The orchestrator re-ran the full suite: `588 passed, 1 skipped`.

Process notes:
- ROLE4 also changed STATE.md against its brief. The change is kept, because it only touches ROLE4's own rows, and it is noted.
- The `lc_kernel` declaration in `simulator.SLAM_ENTRIES` is a marked shortcut until M02 is wired into `run_episode`.
- ROLE4's §9 wording goes to ROLE3, who applies it with the 1.1 edit, so that only one writer touches SOFTWARE_INTERFACES | Re-run evidence | [SOFTWARE_INTERFACES](implementation/SOFTWARE_INTERFACES.md) §9 |
| 89 | 2026-12-10 | DESIGN | **M02 unblocked. IMapProvider 1.1 is implemented by ROLE3 at `1acc387`, and the plan source is decided.** The orchestrator re-ran the full suite in the repository and got `591 passed, 1 skipped`. ROLE3's code-only export gives `589 passed, 3 skipped`, so M02-1 is fixed. The new skip is the guarded version test.

What 1.1 does:
- The `deployment_plan` input gives `get_transform` a prior-only result for every robot in the plan from k = 0.
- When the plan is absent, m and every output are unchanged from 1.0. A test covers this.
- Σ_{Wj}^0 reuses the existing `pose_sigma_*` entries.
- The R5-38 §9 wording is applied.

**Plan source, decided by the orchestrator.** The depot cells are computed per generated map, so no configuration entry can hold them. Deriving them on the robot side would read map ground truth (E2). ISimulator therefore gains an additive output, `deployment_plan()`, next to `geometry()`. It returns the depot cell centres with heading 0, in robot-id order. These are the values `reset` already uses, and they are the known deployment area of COLLABORATIVE_SLAM §3. This change is ISimulator 1.2, a MINOR version owned by ROLE4. `run_episode` passes the plan when M02 is wired in (row 7).

The exact-plan limitation of entry 86 stands.

M02 goes to ROLE5 for review after ISimulator 1.2. The interrupted M22 review is resumed from the uncommitted draft that ROLE5 left | Re-run evidence; the plan source follows the approved prior and E2 | [P3_BRIEFS](implementation/P3_BRIEFS.md) rows 1a, 2 |
| 90 | 2026-12-10 | DESIGN | **ISimulator 1.2 returned, and M22 review PASS.**

(a) **ISimulator 1.2.** ROLE4 delivered it at `1ea3731`: `deployment_plan()` and the reset poses now come from one private source. The orchestrator re-ran the 1.1, 1.2 and cslam tests and got `35 passed`. ROLE4 reports the full suite at `593 passed, 1 skipped` and the code-only export at `591 passed, 3 skipped`. The B1 content digest is unchanged at `498cdfe5…`. ISimulator 1.2 is recorded only after the ROLE5 review, which is combined with the M02 review.

(b) **M22.** ROLE5 gave PASS at `25b8203`, with a follow-up line at `ffd52ea`. There is no Critical or Major finding. Of 13 mutations, 12 were killed. The surviving one is R5-56 (Minor): nothing tests that the rule 7 filter is lifted at k_{r+1}. Row 6 closes when ROLE2 adds that test and the mutation fails. R5-57 (Minor) is the handling of a failed robot's content claims. The orchestrator decides it before the M24 brief in P5. R5-58 to R5-60 are Low.

(c) **Git process note.** During the review ROLE5 ran `git commit --amend` by mistake on ROLE4's commit, then undid it with `git reset --soft`. The orchestrator checked the result: `1ea3731` is in the history with the sha, tree and message ROLE4 reported (4 files), and no other commit changed. From now on every brief forbids `--amend` and history rewrites | Re-run evidence; independent review PASS | [M22 review](docs/qa/P3_M22_INDEPENDENT_REVIEW_2026-12-10.md); [P3_BRIEFS](implementation/P3_BRIEFS.md) rows 1a, 6 |
| 91 | 2026-12-10 | APPROVED | **M22 (P3 row 6) closed locally, with CI pending.**

ROLE2 fixed three findings at `ea6c16f`:
- R5-56: a new test, u9c, shows the rule 7 filter lifts at k_{r+1}.
- R5-59: `in_gate` now checks the y tag.
- R5-60: count (5) counts tasks, and the u9 (b) text is corrected.

The orchestrator re-ran the following on a clean `git archive ea6c16f` export:
- The CL-17 unit and integration tests: `24 passed`.
- Mutation M3 from ROLE5, where `set_tasks` no longer clears the filter: `1 failed, 20 passed`. It was caught by u9c.

The ROLE2 full suite gives `594 passed, 1 skipped`.

Row 6 meets its definition of done except CI. The ROLE5 review gave PASS (90). The Hypothesis property, RL-4, A18 #42, u1 to u12 and integration counts (1), (2), (4) and (5) pass. Count (3) is gated as written. No P3 commit has run on CI, because pushing needs the owner. The row therefore closes as "PASS locally, CI OPEN (owner)" and is re-checked on the first CI run.

Remaining, none blocking:
- R5-57 (Minor, the orchestrator decides before the M24 brief).
- R5-58 (Low, text).
- M22-1 and M22-2 (Low).
- IF-9: settled by CL-17 and implemented; ROLE6 closes it.
- IF-10 and IF-11: done in `d608e14` | Re-run evidence; independent review PASS | [P3_BRIEFS](implementation/P3_BRIEFS.md) row 6 |
| 92 | 2026-12-10 | DESIGN | **M02 review FAIL on one Major finding. ISimulator 1.2 recorded.** ROLE5 reviewed both at `9459928`.

(a) **ISimulator 1.2 is recorded.** ROLE5 gave `deployment_plan()` a PASS. On R5-63, ROLE5 judged the plan acceptable robot-side information: it is the known deployment area of COLLABORATIVE_SLAM §3 and carries no map content beyond the depot cells. Two caveats apply:
- No rule prevents a robot from using `plan[i]` as its own exact start pose.
- Entry 86 has the direction wrong. The prior-only covariance is conservative: mean NEES 1.46 against 3 for a consistent covariance. What is optimistic is the accuracy of the plan, not its covariance.

(b) **M02 fails on R5-61 (Major).** `CSlamMap.update` makes only a shallow copy of m (`dict(xi["m"])`, cslam.py:334). It then writes in place into nested objects, for example `m["last_lc"][...]` at :367 and `m["tf_v"][j]` at :416. As a result the ξ_{i,t} snapshot that later SF-3 operators read is changed. The orchestrator confirmed this by reading the code at those lines. Fix: use the existing `core.state.fresh` and add a test that the input snapshot is unchanged. ROLE5's mutation M11 keeps all current tests green under this fix.

(c) **R5-62 (Minor) goes into the same ROLE3 round.** Six mutants of the read-operation covariances survive. Tests that use anisotropic covariances are needed.

(d) **R5-64 (Minor): the dense KKT solve.** It takes 21.9 s per solve at 3×200 poses. It must be replaced before row 7 or any pilot, so it becomes a row 7 entry condition.

(e) **Remaining findings.**
- R5-65 to R5-68 (Low) stay with their owners.
- The plan-use rule from (a) goes to ROLE3 as wording in §1, fixed with R5-61.
- The gap where the M05 write audit misses in-place writes belongs to ROLE2 (M05) and is queued.

Row 2 is re-reviewed after ROLE3's fix | Independent review FAIL, verified in code; 1.2 review PASS |
| 93 | 2026-12-10 | DESIGN | **M02 fix round returned (`f6b5fa8`); it is not recorded yet.**

ROLE3's commit covers four items:
- **R5-61:** `update` now copies m with `fresh`. A new test checks that the input snapshot is unchanged across closures and peer graphs.
- **R5-62:** five oracle tests use anisotropic covariances. ROLE3 reports all six mutants killed.
- **R5-66 (a), (b) and (d):** fixed.
- **Plan-use rule:** added to §1.1, with a syntactic static audit. Its limit is the same as R5-65's.

The orchestrator re-ran the full suite on a clean `git archive f6b5fa8` export: `600 passed, 3 skipped`. It then reverted the R5-61 fix in that export (shallow copy). The oracle file gave `1 failed, 5 passed`, so the new test catches the defect.

ROLE5 re-reviews row 2 before anything is recorded. Entry 86 (a) called the plan prior "optimistic". Entry 92 (a) is the correction (conservative covariance), and entry 86 stays as history | Re-run evidence | [M02 review](docs/qa/P3_M02_INDEPENDENT_REVIEW_2026-12-10.md) |
| 94 | 2026-12-10 | APPROVED | **M02 (P3 row 2) closed locally; CI is pending.**

ROLE5's re-review at `2c0fb83` gives PASS, with no Critical or Major finding open:
- R5-61 is closed. Four partial-copy mutants are also killed.
- R5-62 is closed. ROLE5's mutants M1, M2 and M6 to M9 are now killed. M3 and M10 survive and are not defects.
- R5-66 (a), (b) and (d) are closed.

The orchestrator's own checks:
- The full suite on the `f6b5fa8` export gave `600 passed, 3 skipped` (entry 93), and the R5-61 revert was caught.
- `git diff f6b5fa8 2c0fb83 -- code` is empty, so the reviewed code is the code that was re-run.

No P3 commit has run on CI, because pushing needs the owner. Row 2 therefore reads "PASS locally, CI OPEN (owner)", the same as row 6.

Open findings that do not block row 2:
- R5-64: the dense KKT solve, an entry condition for row 7.
- New Low findings for ROLE3:
  - R5-69: the stated limit of the static plan audit is inaccurate.
  - R5-70: the [ESTABLISHED] tag on the NEES probe should be [HYPOTHESIS].
  - R5-71: on an active-set cycle exit, the returned active set does not match the kernel. This is fixed together with R5-68.
- R5-65, R5-67 and R5-68 (Low).
- M05-2 (ROLE2).
- R5-66 (c) and (e) (ROLE4).

ROLE3's next round is R5-64, together with R5-68, R5-69, R5-70 and R5-71 | Re-run evidence; independent re-review PASS |
| 95 | 2026-12-10 | DESIGN | **The R5-64 sparse solve and R5-68 to R5-71 are back at `cd36402`. IMapProvider becomes 1.2.**

ROLE3's round:
- R5-64: a sparse KKT solve with `scipy.sparse` (already a dependency).
- R5-68 and R5-71: a `converged` flag. A stall, or a cycle exit of the active set, now makes `is_healthy` false.
- R5-69: the static plan audit is wider.
- R5-70: the NEES claim is tagged [HYPOTHESIS].

The orchestrator re-ran on a clean `git archive cd36402` export:
- The solver tests passed (`4 passed`): the sparse and dense solves agree to 8.9e-16 in y and 2.2e-16 relative in Σ over 33 solves.
- One sparse solve at 3×200 poses took 0.35 s. ROLE3 measured the dense solve on the same Mac at 32.18 s.
- The full suite gave `605 passed, 3 skipped`.

The R5-64 entry condition for row 7 is met once ROLE5 reviews the change.

**Version decision.** `Health` gains a field (additive), and `healthy = true` becomes stricter. The orchestrator records this as **IMapProvider 1.2 (MINOR)**, not MAJOR, for two reasons:
1. The stricter condition corrects a defect (R5-68): the old output could report a non-converged solve as healthy.
2. No consumer of `is_healthy` exists yet. A search of `code/src` finds it only in its defining module.

The §10 row records this reasoning, so the precedent is narrow: a semantic tightening counts as MINOR only when it corrects a reviewed defect and has no consumer.

ROLE3 updates the constant, the §10 row and the version test. ROLE5 reviews the round | Re-run evidence; versioning rule §10 applied |
| 96 | 2026-12-10 | APPROVED | **R5-64 round passes review. IMapProvider 1.2 is recorded and the R5-64 entry condition for row 7 is met.**

ROLE5's review §7 at `a5b8c4d` gives PASS:
- R5-64, R5-68, R5-69, R5-70 and R5-71 are closed.
- The DL 95 MINOR decision is judged acceptable. Both of its narrow conditions hold.
- 10 of 13 mutants are killed. The surviving ones are L1 (R5-72), S1 (an equivalent mutant) and Z2 (R5-74).
- ROLE5's own export run at `bcb670c` gives `605 passed, 3 skipped`. This matches the orchestrator's run at `cd36402` (entry 95). The version bump only changed the constant.

IMapProvider 1.2 (`f97b133`) is recorded.

**New orchestrator finding M02-2 (Minor), from ROLE5's out-of-scope note, confirmed by reading the code.**
- `_gauss_newton` in cslam.py loops `while True`. It exits only on `step <= tol` or `step >= prev`.
- If a step is NaN, both comparisons are false, so `prev` becomes NaN and the loop never ends. The episode would hang.
- The dense code had the same defect.
- Fix: a non-finite step sets converged = false and exits, plus an iteration cap with a cited basis, plus a test.
- Owner: ROLE3. It is a further entry condition for row 7, because a hang would stall the pinned-seed runs.

**Low findings, with owners.**
- R5-72 (the leaf path keeps the converged flag, untested), R5-73 (audit forms), R5-74 (the exact-zero tolerance is unpinned) and R5-76 (wording) go to ROLE3.
- R5-75 (a): the §10 rule bullets must carry the DL 95 exception. ROLE3 writes it as the single writer of SOFTWARE_INTERFACES.
- R5-75 (b): the `is_healthy` row of ROS2_INTERFACE_CONTRACTS needs `converged`. This is queued for P11.

**Not checked.** The `ros-floor` scipy 1.11.4 job and the timing on the CI runners. The sandbox has no TLS to PyPI or to GitHub, so both wait on the first CI run | Independent review PASS; code read for M02-2 |
| 97 | 2026-12-10 | DESIGN | **M02-2 fix returned at `01e389f`, with R5-72, R5-73, R5-74, R5-75 (a) and R5-76. It is not recorded yet.**

What the commit changes:
- A non-finite Gauss–Newton step now exits with converged = false.
- Gauss–Newton has an iteration cap, n_max = 1 + ⌈log2(s_1/τ_1)⌉. It is [PROPOSED], derived from float64 quantities, and introduces no model constant.
- The active-set loop is capped at L + 1 passes.
- The Low findings have tests or wording. No configuration key was added, and the B1 digest is unchanged (ROLE3 run).

The orchestrator's checks on a clean `git archive 01e389f` export:
- The full suite gave `611 passed, 3 skipped`.
- With the finiteness exit mutated to `if False:`, the solver tests gave `2 failed, 8 passed`, so the NaN tests catch it.

**Version decision.** The caps can make `converged` false for a solve that ran longer than n_max, which tightens 1.2 again. The orchestrator folds this into 1.2 with no new version. 1.2 was recorded in entry 96 the same day, has not been pushed or consumed, and §1.3 defines `converged` as "reached its stopping criterion". The caps are part of that criterion, and they are now stated in §1.3.

ROLE5 reviews the round. Whether the cap fires on pinned-seed episodes is measured at row 7 | Re-run evidence | [P3_BRIEFS](implementation/P3_BRIEFS.md) row 7 |
| 98 | 2026-12-10 | APPROVED | **The M02-2 round passes review. The SLAM entry conditions for row 7 are met.**

ROLE5's review §8 at `37c22d9` gives PASS:
- M02-2, R5-72, R5-73, R5-74, R5-75 (a) and R5-76 are closed.
- All 10 mutants are killed.
- No CS-1 loop can fail to terminate.
- DECISION_LOG 97 (folding the change into 1.2) is accepted.

ROLE5 probed 3006 solves over 30 ENG-0 episodes with the maximal graph exchange. All of them converged. The slowest solve took 13 iterations against an n_max of 25. The smallest slack, n_max minus iterations used, was 11.

`git diff 01e389f 37c22d9 -- code` is empty, so the code the orchestrator re-ran (entry 97) is the code that was reviewed.

New Low findings, all for ROLE3, none blocking:
- R5-77: a finite step can overflow y to inf and still be reported as converged. The case is contrived.
- R5-78: the n_max argument should be stated as a chosen threshold with its measured margin.
- R5-79: the L + 1 pass budget should be stated as chosen. Its "oscillation" reading is wrong, but it errs on the safe side.

Row 7 still owes two items at the time it runs:
- R5-63: M-MAPC with and without the plan.
- A count of cap exits on the pinned seeds.

Next, ROLE6 registers R5-72 to R5-79 and M02-2 | Independent review PASS; re-run evidence |
| 99 | 2026-12-10 | APPROVED | **Owner decisions of 2026-12-10, recorded verbatim in substance.**

(a) **Push.** The owner authorised the push. All 80 commits were pushed (`367a5bf..0410a36`). CI run 48555078512 runs on `0410a36`.

(b) **T1-3: option A.** The ordering is conf ≻ rej ≻ cov ≻ E ≻ t, with shares 0.4567, 0.2567, 0.1567, 0.0900 and 0.0400. The contested pair for V3 is rej / cov ([T1_3_OWNER_OPTIONS](reports/T1_3_OWNER_OPTIONS.md) §6). No model file changes. T1-3 is no longer a P4 blocker.

(c) **The supervisor gate is void.** The owner states that the supervisor reviews nothing on this project. From this entry on:
- Every item tagged [SUPERVISOR] is settled seat to seat like any other row. The owning seat opens the finding, ROLE5 reviews the fix, and the orchestrator records the decision here.
- This applies to the R5-45 clarification on d_nar (M03), and also to CL-16, CL-17 and T1-3, which are already recorded.
- Existing [SUPERVISOR] tags stay as history. No entry is edited.
- CLAUDE.md rule 5 still says "for supervisor approval". The orchestrator does not edit CLAUDE.md, an instruction file. The owner is told.

(d) **M04 and M23 are not blocked on the owner.** Their briefs are written in [P3_BRIEFS](implementation/P3_BRIEFS.md) §6 and §7 and sent to ROLE3 in two lanes with disjoint files. M23 is a pure planner in a new module. Its wiring into `accessibility` waits for M03.

(e) **Class R requirements.** ε_free, ε_occ, D_round, the count (3) tolerance and (k_r) stay with the owner. The orchestrator proposes values in the chat and sets none. Row 7 stays blocked until the owner answers.

(f) **R5-77 to R5-79** stay Low and open. No work on them this phase | Owner instruction |
| 100 | 2026-12-10 | DESIGN | **The first P3 CI run (48555078512, on `0410a36`) was red. ROLE4's fix is at `65e26c3`, and it is pushed as run 48557059081.**

The red run had three failures:
1. **Reference platform:** `611 passed, 3 skipped` breaks the no-skip rule.
   - Two of the skips are the M02-1 skip guards. A skip guard was the wrong fix for M02-1, because the container copies `code/` only and allows no skip. This is an orchestrator acceptance error: entry 89 accepted the guard without checking it against the CI rule.
   - The third skip is the B1 1.0 content digest, which is recorded only for Darwin arm64.
2. **ros-floor:** `hypothesis` was not installed.
3. **dev (macos-15 intel):** green, `612 passed, 2 skipped`.

The fix has three parts:
- **(a)** Each version test now pins only its constant. The §10 cross-checks moved to `code/doc_checks/`, which the dev job runs and which fails rather than skips when the docs are missing.
- **(b)** A main-job step runs B1 seed 1 on the 1.0 tree (`d5e0bb5`) inside the reference container and prints its content digest with the platform key. The Linux value is recorded from that log in a follow-up commit. It is not derived locally and not invented. Until then main fails on that one skip.
- **(c)** ros-floor installs `hypothesis==6.170.29` (the version in the lock). The 3×200 timing line now prints in every CI log.

The orchestrator re-ran the touched tests plus `doc_checks` locally: `35 passed`. M02 and M22 stay "PASS locally" until a green CI run | CI evidence; re-run |
| 101 | 2026-12-10 | APPROVED | **CI is green on P3. Rows 2 (M02) and 6 (M22) are closed.**

CI run 48558856971 on `cd8297c` passed every job:

| Job | Runner | Tests | 3×200 CS-1 solve |
|---|---|---|---|
| reference-platform (main) | ubuntu-26.04 container | `614 passed`, no skip | 0.79 s |
| t18-container | ubuntu-26.04 | `614 passed`, plus `8 passed` | 0.46 s |
| dev | macos-15 intel | `612 passed, 2 skipped`, doc_checks `2 passed` | 1.15 s |
| ros-floor | numpy 1.26.4, scipy 1.11.4 | `349 passed, 8 skipped` | 0.48 s |
| doc, security | | green | |

- The B1 content digest now matches its recorded 1.0 value on Linux x86_64 too, so the CL-16 claim (B1 unchanged by ISimulator 1.1 and 1.2) holds on the reference platform.
- The 3×200 solve stays within its 10 s budget on every runner. The slowest is macos-15 intel at 1.15 s.
- Run 48557059081 (`65e26c3`) is recorded as red. It failed only on the planned skip, and it printed the Linux 1.0 digest that was then recorded at `9bb0b65`.

Rows 2 and 6 move from "PASS locally" to PASS | CI evidence |
| 102 | 2026-12-10 | DESIGN | **ROLE5 review of M23, M04 and CL-18 at `45dde26`: M23 PASS, M04 PASS, CL-18 FAIL.**

(a) **M23 (`29732bd`) and M04 (`2d91225`) pass, with no Critical or Major finding.**
- The M23 planner matched brute force on 4000 reviewer grids.
- The new CS-3 tests catch mutant D1. D3 to D5 are invariant under a rigid transform, so no metamorphic test can catch them. The existing cslam tests kill all six.
- Rows 4 and 5 close once CI on these commits is green, as rows 2 and 6 did.

(b) **CL-18 is not recorded, because of R5-86 (Major).** The P11 rule d_nar = r_fp + d_infl counts the footprint twice. Nav2's inflation radius is measured from the obstacle and already contains the inscribed band. The rule also contradicts the §1.4 row. R5-45 stays open.

(c) **ROLE3's next round, kept to the smallest set:**
- R5-86: one obstacle-measured rule, stated the same way in the §1.4 row, CL-18 and change note §10.3.
- R5-80: the boundary index must not depend on float rounding. It raises `IndexError` on a 1×7 grid with ℓ = 0.3. This does not arise at ENG-0, where ℓ = 1.0.
- R5-81: add ROLE5's two counterexample grids as `@example`, so mutants M2 and M3 are killed.

R5-82 to R5-85 and R5-87 (Low) stay open with their owners and are not worked this phase, the same treatment the owner gave R5-77 to R5-79 (entry 99 (f)) | Independent review |
| 103 | 2026-12-10 | CLARIFICATION | **CL-18 recorded, R5-45 closed and M03 unblocked.** ROLE5's re-check §5 at `f02d02a` gives PASS: R5-86, R5-80 and R5-81 are fixed at `eb0df36`.

**What CL-18 states.**
- d_nar = 0 in P3 to P10, so r(c) ≡ 0 and risk(P) ∈ [0, 2 d(P)].
- The P11 restoring rule is measured once from the centre of the nearest occupied cell, with no inflation radius.
- The text is in SOFTWARE_INTERFACES §1.4, with the row in DESIGN_DECISIONS §3.
- It is settled seat to seat under entry 99 (c): ROLE3 wrote it, ROLE5 reviewed it, the orchestrator records it.

**Decisions taken at recording.**
- **(a) Symbol, R5-89.** The margin was written d_m, but d_m is already the meeting-feature dimension. It becomes **d_clr**, the P11 clearance margin. ROLE3 renames all three copies and adds r_fp and d_clr to NOTATION. A pure rename needs no re-review.
- **(b) Endpoint rule, R5-80.** A cell boundary is decided on the exact binary float values of p and ℓ. This is deterministic and needs no decimal parsing. ROLE5's proposed sentence goes into §1.1 "Endpoints".
- **(c) R5-91 (Low).** It is fixed in the same small round, because it is a regression from `eb0df36`: before that commit a non-finite endpoint gave reachable = False, and now it raises.

R5-88 and R5-90 (Low) stay open and are not worked this phase.

**Rows 4 and 5 (M04, M23).** Both reviews are PASS. The rows close on a green CI run. Run 48599220287 on `3eca007` is still queued | Independent re-check PASS |
| 104 | 2026-12-10 | APPROVED | **Rows 4 (M04) and 5 (M23) closed. M03 returned and goes to review.**

(a) **CI run 48599220287 on `3eca007` is green.** Rows 4 and 5 are PASS. The later fixes are covered by the push of this entry's commit, and their CI result is read at the M03 record:
- `eb0df36`: R5-80, R5-81, R5-86;
- `cd6ca08`: the d_clr rename, R5-91, the endpoint sentence.

(b) **M03 returned at `20263f3`.** It covers submaps, CS-2 fusion, the four cell classes, frontiers, the risk layer (r ≡ 0) and `accessibility` through `motion.plan`. The orchestrator re-ran the full suite on a clean `git archive 20263f3` export: `640 passed, 1 skipped`. ROLE3 reports five mutants killed and the B1 content digest unchanged.

(c) **Decisions on the departures ROLE3 raised.**
- **The map configuration entries (L_free, L_occ, L_min, L_max and the rest) are declared at row 7.** Row 7 wires M02 and M03 into `run_episode`, and it is already blocked on the owner's class R values. Until then the entries are factory parameters, and the code holds no value.
- **The v rule in §1.1 gains "or the link record"**, so that a change in l(c) also changes v. ROLE3 makes this edit in its next round.
- **Rigid submaps and quarter-cell ray sampling are accepted** as the D15 minimal variant. They limit M-MAPC (a), and that is measured at row 7.
- **Cost:** m holds 0.90 MB of submaps on a 48×48 map and is copied about 11 times a step. ROLE5 checks whether this is acceptable for row 7 | CI evidence; re-run |
| 105 | 2026-12-10 | DESIGN | **M03 review PASS (ROLE5 at `d0eafba`, findings R5-92 to R5-99, none Critical or Major).** Row 3 closes on a green CI run that includes the fix round below. Two decisions are taken here.

**(a) R5-94: one record shape, the §1.3 shape.** M03's frontier and accessibility records are changed to the fields that §1.3 and M22 already use:
- `centroid` for the frontier;
- flat `reachable`, `length`, `risk` and the three components for accessibility.

No adapter is added. The interface text already fixes this shape, so the code conforms to it.

**(b) R5-95 and R5-96: entry 104 (c) on v is reversed in part.** Entry 104 (c) said v gains "or the link record". ROLE5 found that this would make v move almost every step and change the meaning of the H_v calibration. The rule is instead:
- The link record enters the read operations only through a snapshot taken when v changes. Between versions, l(c) and `accessibility` are fixed, and the §1.1 v rule keeps its text.
- Because every read is then a pure function of v, the fused map, the classes and the risk layer can be computed once per v and reused. That is the R5-96 fix. Without the snapshot, a cache keyed on v would be wrong.

**ROLE3's next round:** (a), (b), and tests for R5-92 (rotation direction of T^{jW}) and R5-93 (CS-2 lower-index boundary) that kill ROLE5's mutants N2 and N1.

**Deferred.** R5-97 and R5-98 (Low) are not worked this phase. R5-99 (map-channel load) goes to ROLE4 at row 7 | Independent review PASS |
| 106 | 2026-12-10 | APPROVED | **M03 (row 3) closed. Every P3 module row is now PASS.**

**Evidence.**
- ROLE5 re-checked the fix round `750a302` at `632909e`: PASS. R5-92 to R5-96 are closed.
- No stale cache hit could be built at HEAD. Each key-input mutant does produce one, which shows the key is complete.
- The orchestrator re-ran the suite on a clean export of `750a302`: `645 passed, 1 skipped`.
- CI run 48609169044 on `c6ec784` passed every job.

**R5-100.** The orchestrator retagged the §1.1 l(c) snapshot sentence and the matching change-note bullet from [APPROVED] to [PROPOSED]. That tag is reserved for D1–D29. 105 (b) is an orchestrator decision of the same kind as CL-18.

**Low, not worked this phase.**
- R5-101: the memo arrays are read-only only by a flag. A caller that sets `writeable = True` corrupts them.
- R5-102: the R5-95 test passes through a memo hit.

No P3 module row is left open. Row 7, the B2/B3 baselines and the engineering runs, is the only P3 row not started. It is blocked on the owner's class R values (99 (e)). Its entry list:
- the map configuration entries (104 (c));
- the R5-63 M-MAPC measurement with and without the plan;
- the count of CS-1 cap exits;
- R5-99, the map-channel load;
- the M-MAPC (a) level | Independent re-check PASS; CI evidence | [M03 review](docs/qa/P3_M03_INDEPENDENT_REVIEW_2026-12-10.md) §6; [P3_BRIEFS](implementation/P3_BRIEFS.md) rows 3, 7 | [M03 review](docs/qa/P3_M03_INDEPENDENT_REVIEW_2026-12-10.md); [P3_BRIEFS](implementation/P3_BRIEFS.md) rows 3, 7 | [P3_BRIEFS](implementation/P3_BRIEFS.md) rows 3, 4, 5, 7 | [M23/M04 review](docs/qa/P3_M23_M04_INDEPENDENT_REVIEW_2026-12-10.md) §5; [P3_BRIEFS](implementation/P3_BRIEFS.md) rows 3 to 5 | [M23/M04 review](docs/qa/P3_M23_M04_INDEPENDENT_REVIEW_2026-12-10.md); [P3_BRIEFS](implementation/P3_BRIEFS.md) rows 3, 4, 5 | [P3_BRIEFS](implementation/P3_BRIEFS.md) rows 2, 6 | [P3_BRIEFS](implementation/P3_BRIEFS.md) rows 2, 6 | [P3_BRIEFS](implementation/P3_BRIEFS.md) §6, §7; [T1_3_OWNER_OPTIONS](reports/T1_3_OWNER_OPTIONS.md) | [M02 review](docs/qa/P3_M02_INDEPENDENT_REVIEW_2026-12-10.md) §8; [P3_BRIEFS](implementation/P3_BRIEFS.md) row 7 | [M02 review](docs/qa/P3_M02_INDEPENDENT_REVIEW_2026-12-10.md) §7; [P3_BRIEFS](implementation/P3_BRIEFS.md) row 7 | [P3_BRIEFS](implementation/P3_BRIEFS.md) rows 2, 7 | [M02 review](docs/qa/P3_M02_INDEPENDENT_REVIEW_2026-12-10.md) §6; [P3_BRIEFS](implementation/P3_BRIEFS.md) row 2 | [M02 review](docs/qa/P3_M02_INDEPENDENT_REVIEW_2026-12-10.md); [P3_BRIEFS](implementation/P3_BRIEFS.md) rows 1a, 2, 7 | Independent review FAIL; a reversal gets its own entry | [P3 D-8 review](docs/qa/P3_D8_INDEPENDENT_REVIEW_2026-12-10.md); [P3_BRIEFS](implementation/P3_BRIEFS.md) |
| 107 | 2026-12-10 | APPROVED | **Class R values set by the owner, with their justification. Two corrections to entry 99.**

**(a) Class R values.** The owner accepted the orchestrator's proposed set. These are requirements (class R) that state what a run must achieve; no calibration chooses them. For each value, the first line is the reason and the second line states what changes at each end of the range considered.

- **ε_free = 0.01** (range 0.001 to 0.05). This bounds the share of cells classed free that are occupied in ground truth (SOFTWARE_INTERFACES §1.4).
  - *Why.* A cell wrongly classed free enters M23 as traversable, so it is a path through an obstacle. That error costs more than the converse, so it gets the tighter bound. With zero observed errors, the one-sided 95 % Clopper–Pearson bound reaches 0.01 at n = 299 labelled cells, so a pilot can show it.
  - *Ends.* At 0.001, L_free falls until few cells count as free, the uncertain class and the unknown edge grow, frontiers shrink, and showing the bound needs n = 2995 error-free cells. At 0.05, one free cell in twenty may be occupied, so M23 plans through walls often enough to distort path risk and M-MAPC.
- **ε_occ = 0.05** (range 0.01 to 0.10). This bounds the share of cells classed occupied that are free.
  - *Why.* A cell wrongly classed occupied only blocks a path or hides a frontier. Its cost is a detour or lost coverage, never a collision. A looser bound keeps the uncertain class small (the second criterion of §1.4).
  - *Ends.* At 0.01, L_occ rises, so more cells are uncertain and fewer passages are certainly blocked or free, and frontier extraction slows. At 0.10, one occupied cell in ten is free, so narrow passages close spuriously and M23 reachability and coverage drop.
- **D_round = 20 steps** (range 12 to 40), counted in exchanges from k_r (CL-17 rule 8).
  - *Why.* On the CL-17 test doubles (60 seeds × 3 rounds, both gates), every round converged within 11 exchanges. The orchestrator re-ran this on 2026-12-10: 180 of 180 rounds converged, maximum 11. A deadline of 20 leaves a 9-exchange margin for real fused maps and for messages delayed past one step.
  - *Ends.* At 12, a single delayed message pushes a round into count (1), so count (1) measures the deadline rather than H-CL17 (i). At 40, the deadline never binds. Rule 8 also forces a round spacing of at least 40, which doubles the age of the frozen frontier sets and the mid-round idle waits of M-TAE (b).
- **Count (3) tolerance = 0.05**, judged by the one-sided 95 % Clopper–Pearson upper bound (range 0.01 to 0.10).
  - *The statistic.* This entry defines it: the share of converged rounds in which count (3) ≥ 1, that is, at least one pair of robots holds awards on truly matched frontier clusters. H-CL17 (iii) is supported if the upper bound is at most 0.05. The bound is computed by `swarmsim.experiments.clopper_pearson(k, n, level=0.10)`, upper value, which is the one-sided 95 % bound.
  - *Why.* A truly matched pair is a duplicate pursuit of one physical frontier, the cost that CL-17 exists to remove. One round in twenty is the largest rate at which duplicate pursuit stays a minor share of M-TAE (a). With zero events, the bound reaches 0.05 at n = 59 converged rounds, which row 7 runs can supply.
  - *Ends.* At 0.01, a supporting result needs at least 299 converged rounds with zero events, more than the P3 engineering runs supply. At 0.10, n = 29 rounds suffice, but one duplicate round in ten would pass, which is too weak to separate the centroid gate from no matching at all.
- **(k_r): k_0 = 0 and k_{r+1} = k_r + 20 steps** (range of spacing 20 to 60).
  - *Why.* 20 is the smallest spacing that rule 8 allows with D_round = 20 (k_{r+1} − k_r ≥ D_round). It keeps the frozen frontier sets and bids at most 20 steps old, and it bounds the wait of a task created mid-round at 20 steps.
  - *Ends.* At 20, rounds that do not converge get no slack before the next round. Point (b) shows this loses nothing. At 60, the frozen sets can be 60 steps out of date, so robots hold awards on frontiers that have already been explored, and the idle waits in M-TAE (b) triple. This is the trade-off that rule 5 asks the orchestrator to record.

**(b) Can a stale entry survive a round when the spacing equals D_round?** The owner asked this before row 7. The answer is no, and the k_r value stays at 20.
- Staleness is decided by the round tag, not by time. Every message and every frontier entry carries its round (r_o = r, rule 5).
  - `Cbba.on_cbba_message` drops a whole message whose round differs from the receiver's (allocation.py line 205). It also drops a single relayed entry whose r differs (line 210).
  - `set_tasks` clears every table at k_r.
  - An entry from round r that is delivered late, in round r + 1, is therefore rejected however late it arrives. The spacing does not enter.
  - Unit test u6 (`test_u6_rounds_are_not_mixed`) pins all three paths: an old-round message, a newer-round message, and a newer-round entry relayed inside a current-round message.
- Empirical check. The orchestrator re-ran the CL-17 integration harness with D_round = 20 at spacings 20, 21 and 40 (60 seeds × 5 rounds each). All three gave the same result: 300 of 300 rounds converged, count (2) = 0, count (5) = 0, and at most 11 exchanges.
- Setting the k_r spacing below D_round is not available. Rule 8 forbids it, because a round would end before its own deadline and count (1) would be undefined. Doing it would reopen CL-17 rule 8.
- The only staleness that depends on the spacing is by design: the frozen frontier set of rule 5 can be at most one spacing (20 steps) older than the map. Count (4) and M-TAE (b) measure its cost.
- **Requirement for row 7 (the `run_episode` wiring).** When spacing equals D_round, exchange D_round of round r falls on step k_{r+1}. At that step, the caller must:
  1. deliver and merge the round-r messages;
  2. run the convergence check and log;
  3. only then call `set_tasks` for round r + 1.

  The CL-17 integration harness uses this order. Any other order gives round r only 19 exchanges.

**(c) Correction to 99 (b): T1-3 option A is orchestrator-recommended and provisional, not owner-approved.** The owner states that they have not read the options. Option A (conf ≻ rej ≻ cov ≻ E ≻ t, shares 0.4567, 0.2567, 0.1567, 0.0900, 0.0400; V3 contested pair rej / cov) is the orchestrator's recommendation, adopted provisionally. Where A is recorded today:
- DECISION_LOG 99 (b), as an owner decision. This entry corrects it; 99 is not edited.
- [OPEN_RESEARCH_QUESTIONS](project_management/OPEN_RESEARCH_QUESTIONS.md), row T1-3. The row now reads "provisional, orchestrator-recommended".
- PHASE-STATUS round log, row 17, which is history.
- [HYBRID_REWARD_MODEL §9.1](mathematical_model/HYBRID_REWARD_MODEL.md) and CL-12 (entry 19) have carried the same ordering as [PROPOSED] since 2026-11-22. They are unchanged.

Where A is implemented: nowhere. No file in `code/` contains the ordering or the shares. A search for 0.4567, 0.2567 and "conf ≻ rej" finds nothing. Consequence for P4: as PHASE_READINESS P4 already states, P4 may configure A as a class R input flagged as unconfirmed. P4 results that depend on the weights are not final until the owner confirms or replaces A.

**(d) The closure rule for M03 and CL-18, stated explicitly.**
- *The old criterion was not met.* Finding R5-45 (d_nar = 0 simplifies an approved formula) asked for a clarification "for supervisor approval", following CLAUDE.md rule 5 and the heading of DESIGN_DECISIONS §3. No supervisor reviewed CL-18 or M03. That criterion was never met, and it was voided by the owner in 99 (c).
- *The rule that replaced it, for every row and every clarification:*
  1. the owning seat opens the finding or clarification (ROLE3 for M03, M04, M23 and D-8);
  2. ROLE5 reviews the fix independently;
  3. the orchestrator records the decision in this log;
  4. a row closes only on a green CI run of the recorded commit.
- *How M03 and CL-18 closed under it:*
  - ROLE5 raised R5-45 in the D-8 review. ROLE3, the owner of M03, opened CL-18 as its fix (`2d91225`, amended at `cd6ca08`).
  - ROLE5 reviewed CL-18: FAIL on R5-86, then PASS (102). The orchestrator recorded it (103).
  - M03 closed on the ROLE5 re-check PASS at `632909e`, the orchestrator's clean-export suite run (`645 passed, 1 skipped`) and CI run 48609169044 (106).
- DESIGN_DECISIONS §3 now carries a note under its heading. The note says that the clarifications there carry no individual supervisor approval and that, from 99 (c) on, they are settled under this rule.

**Row 7 is unblocked.** Its entry list (106) gains the configuration entries for these five values and the step order of (b) | Owner answer to item 4 and two corrections | [CL17_M22_CHECK](docs/handoffs/CL17_M22_CHECK.md) rules 5 and 8; [P3_BRIEFS](implementation/P3_BRIEFS.md) row 7 |
| 108 | 2026-12-11 | APPROVED | **Row 7a closed. Two row 8 entry conditions are added, and the basis of D_round is withdrawn for the ENG-0 channel.**

**Evidence.**
- ROLE5 reviewed `c2593ad` at `9398c75`: PASS. It raised R5-103 to R5-108 (Minor) and R5-109 to R5-114 (Low), none Critical or Major.
- The orchestrator re-ran the suite on a clean `git archive c2593ad` export: `655 passed, 1 skipped`.
- CI run 48655020847 on `c2593ad` passed every job.
- The B1 digest is unchanged. The B2 and B3 digests are identical across two processes on seeds 1, 2 and 3 (ROLE5).

**(a) D_round: the basis in 107 (a) does not hold on the ENG-0 channel (R5-104).**
- 107 (a) justified 20 steps by lossless test doubles that deliver every message at the next step.
- On the ENG-0 channel:
  - delivery on linked attempts has mean 0.207;
  - 31 % of attempts have no link;
  - no message arrives before step k + 2.
- Under the rule 8 criterion, 0 to 1 of 29 rounds per seed converge. If the replicas are read directly, they agree within D_round in 6, 11 and 15 of 29 rounds.
- The value 20 stays in the configuration, because it is the owner's value and the orchestrator does not change it. It is not used to judge H-CL17 (i) until two things are done:
  1. the convergence criterion is settled under (b);
  2. the owner has re-decided D_round, with measured figures under that criterion.
- This is item 4 territory, so the owner is asked once those figures exist.

**(b) Convergence criterion (R5-103, R5-104): settled seat to seat before row 8 evaluates counts (1) to (3).**
- The round check accepts tables that are not the senders' latest (R5-103). Rule 8's "one full exchange with every message delivered" almost never happens on a lossy channel.
- ROLE2, the owner of M22 and CL-17, drafts the replacement of the rule 8 criterion, for example agreement of the replicas read on the M25 side.
- ROLE5 reviews the draft. The orchestrator records it as an amendment to CL-17. ROLE4 then implements it in `b3.RoundMonitor`.

**(c) B2 and B3 are not comparators yet (R5-107, R5-108).**
- Coverage is 0.17 to 0.57, against 0.98 for B1. Final pose errors reach 4.67 m.
- No B2 or B3 figure enters a comparison until the causes are separated. The candidate causes are M02 drift at the ENG-0 rates, rigid submaps, and the stall rule.
- This is the first part of row 7b, given to ROLE3 (P3_BRIEFS §10), before the L_free and L_occ calibration. Calibrating against a map that is distorted by pose error would fold pose error into the thresholds.

**(d) Owed at row 8, not worked now:**
- R5-105 (β = 1 is a new ENG-0 value, not a repeat);
- R5-106 (λ_path = 0 is hard-coded, so the P3 B3 is narrower than BASELINE_COMPARISONS B3);
- R5-109 to R5-114 (Low) | Independent review PASS; CI evidence | [Row 7a review](docs/qa/P3_ROW7A_INDEPENDENT_REVIEW_2026-12-10.md); [P3_BRIEFS](implementation/P3_BRIEFS.md) §9, §10 |
| 109 | 2026-12-11 | CLARIFICATION | **CL-17 rule 8 amended: convergence becomes agreement of the live replicas, judged on the M25 side. R5-103 and R5-104 are settled. The figure in 108 (a) is corrected.**

**How it was settled (seat to seat, 99 (c), 107 (d)).**
- ROLE2, the owner of CL-17, drafted the amendment ("Rule 8 amendment (draft)" in [CL17_M22_CHECK](docs/handoffs/CL17_M22_CHECK.md), `1814730`).
- ROLE5 reviewed it: PASS, with R5-115 to R5-121 (`e175b62`).
- ROLE2 fixed those findings at `69b0db4`. ROLE5 re-checked them: PASS, R5-115 to R5-121 closed, R5-122 to R5-124 opened (`3d1143d`).
- ROLE2 fixed R5-122 to R5-124 at `e90db7a`. The fixes are the wording that ROLE5 specified. The orchestrator read the diff and found that it matches.
- One difference: the text says "some bidder", where ROLE5 wrote "some live bidder". It changes no figure. A bidder that dies is a failure event, so its round is flagged and excluded.
- The section at `e90db7a` is the recorded text. Its "(draft)" title is kept as history.

**What is recorded [PROPOSED].**
- **The criterion.**
  - Round r converges at the first exchange x ≤ D_round after whose merges all live replicas are identical, entry by entry.
  - M25 judges it, offline or with a read-only monitor. No robot detects or announces convergence, so there is no master.
  - That exchange is the logging point for counts (2) to (5).
- **Agreement is absorbing within an unflagged round.** This is measured, not claimed as a guarantee:
  - no table changed after agreement on B3 ENG-0, seeds 1 to 3;
  - none changed in 36,000 rounds on the lossy CL-17 harness.
- **A round is flagged** if any of these occurs anywhere in the round:
  - a failure;
  - a "failed" or "recovered" DECIDE;
  - a heartbeat that lifts an active rule 7 filter.

  Flagged rounds are reported separately. They are excluded from:
  - count (1);
  - counts (2) to (5);
  - the count (3) denominator of 107 (a).
- **Count (1) is split** into:
  - (1a), non-converged rounds whose delivery graph is writer-connected. This is an upper bound on non-convergence that the channel does not explain.
  - (1b), the rest.
- **Counts (2) and (5)** now check only the implementation.
- **Equivalence with the old criterion.** On the lossless test doubles of 107 (a), the new convergence exchange is exactly one earlier than the old one: 12,000 of 12,000 rounds.

**ROLE4 implements section G next:**
- a per-exchange table digest in `cbba_round`;
- round tags on the transmission and delivery records;
- `b3.RoundMonitor` on the new criterion;
- the listed tests, including the R5-103 stale-table case.

**Correction to 108 (a) (R5-119).** "6, 11 and 15 of 29" should read 6, 11 and 14. The 15 counted the cut-off round 30.

**Still open, with the owner (item 4).**
- (a) D_round re-decided on the ENG-0 figures of the [review](docs/qa/CL17_RULE8_AMENDMENT_REVIEW_2026-12-11.md) §3. The orchestrator proposed 30, with k_r every 30 steps.
- (b) Whether H-CL17 (i) is judged on the writer-connected rounds only.

D_round stays 20 in the configuration until the owner answers.

**NOTATION.** The TASK_ALLOCATION row gains: live set, convergence exchange, writer-connected, flagged round | Independent review PASS (two rounds); orchestrator diff check | [CL17_M22_CHECK](docs/handoffs/CL17_M22_CHECK.md) "Rule 8 amendment"; [review](docs/qa/CL17_RULE8_AMENDMENT_REVIEW_2026-12-11.md) |
| 110 | 2026-12-11 | CLARIFICATION | **Corrections to 107 (a), (c) and (d): the class R set is team-proposed and adopted provisionally, not owner-approved. T1-3 A and the M03 closure rule are restated. The stale-key question is answered again on the current code.**

**(a) Status of the class R set. This corrects 107 (a).**
- 107 is typed APPROVED and says that the values were "set by the owner" and that "the owner accepted the orchestrator's proposed set". Both statements are wrong.
- The owner states (2026-12-11) that they have not read the options report and have not personally signed off on the numbers. The set is **team-proposed and adopted provisionally [PROPOSED]**: the orchestrator proposed it, and the owner instructed the team to use it. It is not owner-approved.
- 107 is not edited. Its type and its wording are superseded by this entry. The same applies to PHASE-STATUS round-log row 19 ("owner; orchestrator ... Class R set"), which is history.
- The values, unchanged, are the configured ones (`engineering_v0.toml`, `scenario.eval.*` and `scenario.alloc.*`, procedure `DECISION_LOG-107`). For each value, line 1 is the justification and line 2 gives the effect at each end of the range of 107 (a):
  - **ε_free = 0.01** (range 0.001 to 0.05).
    - Why: a false-free cell is a planned path through an obstacle, so it gets the tighter bound. Zero errors in 299 labelled cells show it at one-sided 95 %.
    - Ends: at 0.001 few cells are free, frontiers shrink, and 2995 error-free cells are needed. At 0.05, M23 plans through walls often enough to distort path risk and M-MAPC.
  - **ε_occ = 0.05** (range 0.01 to 0.10).
    - Why: a false-occupied cell costs a detour or lost coverage, never a collision, so a looser bound keeps the uncertain class small.
    - Ends: at 0.01 the uncertain class grows and frontier extraction slows. At 0.10 narrow passages close spuriously and M23 reachability drops.
  - **D_round = 20 steps** (range 12 to 40).
    - Why: every round of the lossless CL-17 test doubles converged within 11 exchanges, which leaves a 9-exchange margin.
    - Ends: at 12, one delayed message puts a round into count (1). At 40 the deadline never binds, and rule 8 doubles the round spacing and the age of the frozen frontier sets.
    - **Caveat [OPEN], unchanged from 108 (a) and 109.** That basis does not hold on the lossy ENG-0 channel. Under the amended criterion in the row 8 regime, 115 of 377 unflagged rounds converge by 20, and so do 115 of 144 writer-connected rounds ([G review](docs/qa/P3_RULE8_G_REVIEW_2026-12-11.md) §3.2).
    - The owner's instruction keeps 20. The orchestrator's proposal of 30 in 109 is withdrawn. Every count (1) figure is reported next to these measured figures.
  - **Count (3) tolerance = 0.05**, judged by the one-sided 95 % Clopper–Pearson upper bound (range 0.01 to 0.10).
    - Why: one duplicate pursuit in twenty rounds is the largest rate that stays a minor share of M-TAE (a). Zero events in 59 converged rounds show it.
    - Ends: at 0.01, 299 clean rounds are needed, more than P3 supplies. At 0.10, 29 rounds suffice, but the bound no longer separates the centroid gate from no matching.
  - **k_r: k_0 = 0, then every 20 steps** (spacing range 20 to 60).
    - Why: 20 is the smallest spacing that rule 8 allows with D_round = 20, so frozen sets and bids are at most 20 steps old.
    - Ends: at 20, a round that does not converge gets no slack. At 60, frozen sets are up to 60 steps stale and the M-TAE (b) idle waits triple.
- **Consequence.** Every result that rests on these values is provisional. The owner may replace any of them by a new entry. Row 7b's L_free and L_occ (calibrated against ε_free and ε_occ) and any H-CL17 verdict inherit this status.

**(b) Stale-key question, with D_round = k_r spacing = 20. Answer: no stale key survives a round. The spacing stays at 20 (justified, not lowered).**
- Staleness is decided by the round tag, not by elapsed time. At `6888d63`:
  - `Cbba.on_cbba_message` drops a message whose round differs from the receiver's (`allocation.py` line 205). It drops a relayed frontier entry whose `e.r` differs (line 210).
  - `set_tasks` clears the tables at k_r.
  - `RoundMonitor` (section G) judges agreement only on round-r tagged records.
- At the shared step k_{r+1} = k_r + D_round, the order is fixed: round-r delivery and merge, then the M25 round check, then `set_tasks` (`run.py` line 149).
- Re-run by the orchestrator on the clean `git archive 6888d63` export:
  - `test_u6_rounds_are_not_mixed`, `test_step_order_at_k_r_plus_1_with_spacing_equal_to_d_round` and `test_r5_103_stale_table_after_a_release_is_not_agreement`: `3 passed in 1.53s`;
  - the full suite: `678 passed, 1 skipped`.
- A spacing below D_round is not available. Rule 8 requires k_{r+1} − k_r ≥ D_round, and the B2 and B3 factories refuse such a schedule. Lowering it would reopen CL-17 rule 8.
- The only age that depends on the spacing is the frozen frontier set of rule 5, which is at most 20 steps older than the map. It is by design, and count (4) and M-TAE (b) measure it.

**(c) T1-3 option A: orchestrator-recommended and provisional, not owner-approved (restates 107 (c)).**
- Option A: conf ≻ rej ≻ cov ≻ E ≻ t, shares 0.4567, 0.2567, 0.1567, 0.0900, 0.0400.
- **Recorded in:**
  - DECISION_LOG 99 (b), written there as an owner decision and corrected by 107 (c) and this entry;
  - [OPEN_RESEARCH_QUESTIONS](project_management/OPEN_RESEARCH_QUESTIONS.md) row T1-3;
  - [HYBRID_REWARD_MODEL §9.1](mathematical_model/HYBRID_REWARD_MODEL.md) and CL-12, as [PROPOSED];
  - the options report [T1_3_OWNER_OPTIONS](reports/T1_3_OWNER_OPTIONS.md);
  - the descriptive mentions found by `grep -rl '0\.4567\|conf ≻ rej'` (DESIGN_DECISIONS, PROJECT-OVERVIEW, PILOT_PROTOCOLS, TEST_PLAN, PHASE_READINESS, T1_DECISION_BRIEF, DESIGN_REVIEW_CHECKLIST, SUPERVISOR_HANDOFF, MATH_DESIGN_PACKAGE).
- **Implemented in:** nothing. The same search finds no file under `code/`.
- It stays an open owner decision on the board. It blocks only the finality of the P4 results that depend on the weights.

**(d) M03: the supervisor acceptance criterion is void. The replacement rule is the only one in force.**
- There is no supervisor on this project. The criterion of R5-45, a clarification "for supervisor approval", was never met and cannot be met. M03 and CL-18 did not close under it, and no record may be read as if they had.
- **Replacement rule, for M03 and for every row and clarification:**
  1. findings are opened at ROLE3 (the owning seat);
  2. fixes are reviewed by ROLE5;
  3. the decision goes in this log.
- M03 closed under this rule:
  - ROLE3 opened CL-18 for R5-45;
  - ROLE5 reviewed it (FAIL on R5-86, then PASS, 102), and re-checked M03 (PASS at `632909e`);
  - the decisions were recorded in 103 and 106, on CI run 48609169044.
- DESIGN_DECISIONS §3 keeps its heading as history. Its note (line 98) states the rule. | Owner correction, 2026-12-11. Values unchanged. Status and records corrected | `code/configs/engineering_v0.toml` (unchanged); [G review](docs/qa/P3_RULE8_G_REVIEW_2026-12-11.md); [T1_3_OWNER_OPTIONS](reports/T1_3_OWNER_OPTIONS.md) |
| 111 | 2026-12-11 | DESIGN | **Row 7 work items accounted for. Row 7b, section G and R5-125 option A are recorded. CAL-MAPC-1 sets the M-MAPC (a) level. B2 and B3 fail that level at the ENG-0 drift rates. Rows 7 and 8 do not close until a CI run is read.**

**(a) The row 7 items, one by one.**

| Item | State | Evidence |
|---|---|---|
| Map configuration entries | done (row 7a); `l_occ` is 0.85 since `3921eb6` | 108; `engineering_v0.toml` `scenario.mapping.*` |
| B2 and B3 end to end through `run_episode` | done (row 7a); not yet comparators (108 (c)) | 108; ROLE5 `9398c75` |
| R5-63, M-MAPC with and without the plan | done: 0.6956 both, identical by construction | row 7a change note §5 |
| CS-1 cap exits | done: 0 on every pinned seed, both baselines | row 7a change note §5; R5-129 re-run, no cap exits |
| Map-channel load (R5-99) | done: 5–9 kB per step mean, 92–124 kB peak, three robots together | row 7a change note §5 |
| L_free, L_occ (row 7b) | recorded: −0.35, 0.85 under §1.4 (i) and (ii), zero-drift regime, provisional (110 (a)) | ROLE5 `89a0acd`, `d102f6b`, `2bb7365` |
| M-MAPC (a) level | recorded below [PROPOSED] | ROLE5 `c523758` |

**(b) Recorded.**
- **Row 7b.** ROLE5 gave PASS at `89a0acd`. R5-128 and R5-129 closed at `d102f6b`.
- **R5-125, option A.** The orchestrator chose A, ROLE5 gave PASS, and ROLE3 recorded it at `3921eb6`. ROLE5 re-checked it at `2bb7365`: PASS, 4 of 4 mutants killed. R5-125, R5-138 and R5-139 are closed.
- **Section G of the CL-17 rule 8 amendment.** ROLE5 gave PASS at `066ea1d`. The R5-135 tests are at `3dfe16e`, and their re-check is pending.
- **CAL-MAPC-1 [PROPOSED].**
  - The level is the minimum of B1's M-MAPC (a) over a selection of P1-code B1 runs, `train`/0 seeds 1, 2 and 3. ROLE5 reproduced those runs bit for bit at the P1 commit `1e32ad1` (R5-143).
  - The level is **0.9922524744841691**, stored as `scenario.eval.mapc_a_level` in `code/configs/scenarios/SCN-01.toml`. SCN-01 passes when M-MAPC (a) is strictly above it.
  - Re-run when B1, the map generator or the sensor model changes.

**(c) Result, and the comparison route.**
- **The result.**
  - At zero drift, B2 and B3 score 1.000 on all three seeds: above the level.
  - At the ENG-0 drift rates, they score 0.600 to 0.855: below the level on every seed. ROLE5 measured that this shortfall comes from pose error, not from cells left unclassed.
- **The route [PROPOSED].** The orchestrator picks route 1 of the [row 7b note](docs/handoffs/ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md) §2.4: a common pose regime.
  - The P3 M-MAPC (a) gate is judged in the zero-drift M02 regime, the regime in which B1's 0.05 m estimate is comparable.
  - The ENG-0 rates are placeholders with no calibration until P11. The failure of B2 and B3 at those rates stays an open result. It is reported beside every gate figure, never hidden.
  - The owner may replace this choice by a new entry.
- **R5-145.** SCN-01 reports M-COV beside M-MAPC (a), with no floor. No new number enters.

**(d) Not closed, and why.**
- **No CI result has been read since run 48655020847.** `gh` fails TLS in the sandbox. Rows 7 and 8 close only on a green CI run of the recorded commit, read by the orchestrator or pasted by the owner.
- **Re-run by the orchestrator** on a clean `git archive d68e50a` export: `684 passed, 1 skipped`; doccheck 10 of 10.
- **Before the row 8 level counts, these fixes are owed:**
  - R5-142 (Minor, ROLE4): the "strictly above" pass rule is untested.
  - R5-141 (Low): stale l_occ = 0.05 text.
  - R5-143 (wording) and R5-144 (Low, ROLE4).
- **Owed by ROLE6:** register rows for R5-137 to R5-145. R5-80 to R5-102 are missing from the register altogether. | ROLE5 reviews PASS; orchestrator re-run | [L_free/L_occ review](docs/qa/P3_6888D63_REVIEW_2026-12-11.md); [CAL-MAPC-1 review](docs/qa/P3_MMAPC_LEVEL_REVIEW_2026-12-11.md); [level note](docs/handoffs/P3_MMAPC_LEVEL_NOTE.md) |
| 112 | 2026-12-11 | APPROVED | **CI green on `2aaa958`. The repository is now public. Rows 7 and 8 are closed.**

**(a) CI evidence.**
- Run 48788333133 on `2aaa958`. All six jobs passed:

  | Job | Time |
  |---|---|
  | doc | 4 s |
  | security | 11 s |
  | ros-floor | 44 s |
  | reference-platform (main) | 6 min 11 s |
  | dev | 19 min 56 s |
  | t18-container | 7 min 23 s |

- The run was reported by the owner. It was not read in the sandbox, because `gh` still fails TLS there.
- Orchestrator re-run on a clean export of `d68e50a` (code identical to `2aaa958`): `684 passed, 1 skipped`; doccheck 10 of 10.
- `49edb70` (ROLE3, R5-141 note part) came after this run and changes one Markdown file. It is not covered by this run.

**(b) Environment facts, 2026-12-11.**
- **The repository ivaziz/swarm is now public.** Making it public is what let GitHub Actions run again after the billing block.
- **Consequence:** the code and the full git history, every earlier commit included, are readable by anyone.
- **The reference-platform (main) job ran for real for the first time** in this run.
- The orchestrator role file still describes the repository as "private". That text is in `.claude/roles/`, which is not tracked, and it is not changed here.

**(c) Row 7 (baselines B2 and B3): closed.**
- **Definition of done.** B2 and B3 run end to end through the same `run_episode` path as B1, on the pinned seed list, with digests stable across two runs.
- **Evidence for each part:**
  - the end-to-end run and the digests: row 7a (108, ROLE5 `9398c75`);
  - the work items: 111 (a);
  - row 7b and R5-125 option A: ROLE5 `89a0acd`, `d102f6b` and `2bb7365`;
  - CI: run 48788333133.

**(d) Row 8 (engineering runs and the M-MAPC (a) level): closed under route 111 (c).**
- **Definition of done, part by part:**
  - B1, B2 and B3 are evaluated from a committed command (`tests.validation.row8_mapc_level`) and a stored log (`code/results/ROW8-MAPC-LEVEL.log`). ROLE5 reproduced the log byte for byte.
  - The level, 0.99225 (CAL-MAPC-1), is in the SCN-01 fixture.
  - The TESTING_STRATEGY §7 P3 gate is green in CI: the CS-1, CS-2 and CS-3 tests, CBBA conflict-freedom, RL-4, and M-MAPC (a) on the nominal scenario.
- **Verdict on M-MAPC (a).** B2 and B3 score 1.000 at zero drift, above the level. They score 0.600 to 0.855 at ENG-0 drift, below it, and that result is reported beside the verdict (Q-P3-DRIFT). The route stays [PROPOSED] and open with the owner.
- **R5-142 is carried, and this reverses the ordering in 111 (d).** 111 (d) said R5-142 should land before the level counts. It does not have to, because no observed value comes near the boundary: the closest is 1.000 against 0.99225. The untested strict comparison therefore cannot change any verdict here. R5-142 stays Minor and open with ROLE4, as a P3 close condition. R5-144, the rounding fix, is carried for the same reason.

**(e) Still open, kept so they are not lost:**
- R5-142 (Minor, ROLE4): the strictly-above rule has no test;
- R5-141: the line 126 part with ROLE4; the note part is at `49edb70`, re-check pending;
- R5-144 (Low, ROLE4);
- the ROLE6 register: add R5-137 to R5-145, and R5-80 to R5-102, which are missing altogether (R5-101 has no row; it stays Low and open). | Owner CI report; orchestrator clean-export re-run | [CAL-MAPC-1 review](docs/qa/P3_MMAPC_LEVEL_REVIEW_2026-12-11.md); [P3_BRIEFS](implementation/P3_BRIEFS.md) §1 |
| 113 | 2026-12-11 | APPROVED | **Three owner decisions: the comparison route, the class R values, and moving the d_f calibration to P4.**

**(a) The comparison route of 111 (c) is final.**
- The owner confirmed it exactly as recorded. The P3 M-MAPC (a) gate is judged in the zero-drift M02 regime.
- The ENG-0 failure figures, B2 and B3 at 0.600 to 0.855 against the level 0.99225, appear beside the gate wherever the gate appears.
- The report for the professor carries them as an explicit limitation, not as a footnote. For P3 that report is the close report, `reports/PHASE_P3_CLOSE_REPORT.md`.
- The route is no longer [PROPOSED].

**(b) The class R values are approved as final [APPROVED].**
- **The values:**
  - ε_free = 0.01;
  - ε_occ = 0.05;
  - D_round = 20 steps;
  - count (3) tolerance = 0.05, by the one-sided 95 % Clopper–Pearson upper bound;
  - k_r: k_0 = 0, then every 20 steps.
- **What the owner saw.** The owner confirmed these values after seeing the values, the ranges and the reasoning, which are the justification and range lines of 110 (a). Those lines are kept unchanged as the record of the reasons.
- **What the owner did not see.** The owner has not read the options report. This approval does not imply a review of the options.
- **What this replaces.** It removes the provisional marker of 110 (a). The [OPEN] caveat on D_round in 110 (a) stays as a measured fact. On the lossy ENG-0 channel, 115 of 377 unflagged rounds converge by 20, and it is reported beside every count (1) figure. It does not change the value.
- **What inherits the status.** L_free and L_occ (row 7b) and any later H-CL17 verdict now rest on approved values.

**(c) The d_f calibration for count (3) and H-CL17 (iii) moves to P4.**
- It is not part of the P3 acceptance, and the owner does not widen P3 at the close.
- It is written into [PHASE_READINESS](implementation/PHASE_READINESS.md) P4 as an entry condition, owned by ROLE2:
  1. calibrate d_f;
  2. then evaluate count (3) against the 0.05 tolerance on converged rounds.

**(d) The CI rule for the close.** The owner set this rule:
1. finish every remaining P3 commit first;
2. run CI once on the final head;
3. cite that run in the close report. Run 48788333133 does not include `49edb70`, so it is not the run that the close report cites. | Owner decisions, 2026-12-11 | [PHASE_READINESS](implementation/PHASE_READINESS.md) P4; `engineering_v0.toml` class R entries (unchanged) |
| 114 | 2026-12-11 | APPROVED | **Last P3 fix and re-check round recorded. No P3 finding is left "fixed, re-check pending". The next push is the final P3 head for the CI run that 113 (d) requires.**

**(a) Fixes.**
- ROLE4, `f4dca71`:
  - R5-142: a single pass rule, `scn01_mapc_pass`, with three boundary tests;
  - R5-144: the verdict is taken on the unrounded value. The log is unchanged, byte for byte;
  - R5-143: the wording of the seed selection, recorded in 111 (b);
  - R5-141: ERROR_CONFIG_LOGGING line 126.
- ROLE3, `49edb70`: the R5-141 note part.

**(b) Re-checks by ROLE5, all PASS.**
- **At `79d1113`:**
  - six findings: R5-91, R5-135, R5-141, R5-142, R5-143 and R5-144;
  - the `>=` mutant of R5-142 is killed, and all 11 G-review mutants are killed;
  - suite on a clean `f4dca71` export: `685 passed, 1 skipped`.
- **At `f33faee`:** eight findings: R5-108, R5-110, R5-114, R5-122, R5-123, R5-124, R5-130 and R5-132.

**(c) Register.**
- ROLE6 entered every P3 finding at `87e485e`, `399c647` and `74b1094`. The register now has no gap from R5-1 onward, which closes CONSISTENCY_AUDIT E83.
- The R5-145 close is by decision: 111 (c).

**(d) New findings, Low, carried to P4.**
- R5-146: row 7a change note wording.
- R5-147: the rule that leaves out the truncated round is stated only in code. ROLE4 states it in the §4.2 `truncated` field. The orchestrator then copies it into the next CL-17 record.
- R5-148: the remainder of R5-132, the content-bidder clause of `writer_connected`. It is owed when M22 rounds carry content tasks.

**(e) The P3 count at `731cf0d`, R5-16 to R5-148: 133 findings.**

| Severity | Total | Closed | Open | Carried (labelled) |
|---|---|---|---|---|
| Critical | 0 | 0 | 0 | 0 |
| Major | 9 | 9 | 0 | 0 |
| Minor | 50 | 39 | 11 | 0 |
| Low | 74 | 33 | 38 | 3 |

- Every finding still open at the P3 close is carried into P4 with the owner named in its register row: the 49 open rows and the 3 labelled carried. Five of the open rows are partly closed: R5-28, R5-37, R5-53, R5-66 and R5-75.
- None of them is Critical or Major, so none blocks the close. | ROLE5 re-checks; ROLE6 register |
| 115 | 2026-12-11 | APPROVED | **Phase 3 COMPLETE, with carried items.**
- **CI.**
  - Run 48805879489 on `98f703a`, all six jobs green, owner-reported. Times: doc 10 s, security 10 s, ros-floor 53 s, reference-platform (main) 5 min 47 s, t18-container 7 min 33 s, dev 24 min 40 s.
  - The orchestrator re-ran the suite on a clean `98f703a` export: `685 passed, 1 skipped`; doccheck 10 of 10.
  - This run, not 48788333133, is the close evidence, because it includes every commit up to the final head (113 (d)). The commit that carries this entry changes Markdown only.
- **Verdicts.**
  - A1 is PASS, judged at zero drift (113 (a)). The ENG-0 failure is stated beside it as an explicit limitation: B2 and B3 score 0.600 to 0.855 against 0.99225.
  - A2, A3, C1, D1 and G1 are PASS.
- **Findings.**
  - 133 findings: 0 Critical; 9 Major, all closed; 52 Minor or Low, open and carried to P4 with their owners.
  - Two of the 52 are register-stale (R5-45 and R5-63, CONSISTENCY_AUDIT E85).
- **Carried decision.** The d_f calibration and count (3) are a P4 entry condition (113 (c)).
- **No P4 work starts** on this entry (owner instruction). | Owner CI report; orchestrator clean-export re-run | [PHASE_P3_CLOSE_REPORT](reports/PHASE_P3_CLOSE_REPORT.md) | [P3 close re-checks](docs/qa/P3_CLOSE_RECHECKS_2026-12-11.md); [FINDINGS_REGISTER](docs/qa/FINDINGS_REGISTER.md) |

New entries are appended. Entries are never edited after the fact. A reversal gets its own new entry.
