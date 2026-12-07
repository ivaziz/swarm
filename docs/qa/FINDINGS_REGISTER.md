# QA Findings Register

**Created:** 2026-12-07. **Scope:** findings of the independent MS1 review by OpenAI GPT-6 ([MS1_INDEPENDENT_QA_REPORT_2026-12-07](MS1_INDEPENDENT_QA_REPORT_2026-12-07.md)). New findings are appended. A finding's row is changed only to record its resolution, with the date and the evidence.

**Numbering.** The IDs are the reviewer's own. F-1 to F-12 come from the reviewer's Stage A test design (version 2.0, frozen 2026-12-07). The design is stored as [MS1_STAGE_A_FROZEN_DESIGN_v2](MS1_STAGE_A_FROZEN_DESIGN_v2.md); their wording below is the reviewer's summary in Part 3 of the report, and their severities come from the design's own Part 3 (graded 2026-12-07). These IDs are separate from finding F-1 of the earlier provisional QA ([QA_REPORT](../../code/tests/qa_independent/QA_REPORT.md) §3, `derive()` domain guard, resolved 2026-11-28).

**Nature.** The report assesses specification completeness and evidentiary capability, not implementation correctness (report Part 6, limit 9). No finding has been fixed in the change that created this register.

| ID | Raised | Stage | Severity | Finding (report wording) | Status |
|---|---|---|---|---|---|
| F-1 | 2026-12-07 | A | Major (design Part 3, `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md`) | Range-sensor noise distribution unspecified | resolved 2026-12-07 in the specification: model in [P1_ENGINEERING_DECISIONS P9](../../implementation/P1_ENGINEERING_DECISIONS.md#p9-range-sensor-noise-model), test nulls in [TESTING_STRATEGY §5.2](../../implementation/TESTING_STRATEGY.md#52-statistical-oracles), item "Range-sensor noise" (DECISION_LOG 39). This is the review's F-1, not the provisional-QA F-1. The tests it specifies (beam-outcome classification, KS on uncensored samples, binomial on censored counts) are not yet written |
| F-2 | 2026-12-07 | A | Major (design Part 3, `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md`) | Fault-schedule document format unspecified | resolved 2026-12-07 in the specification: [TESTING_STRATEGY §4](../../implementation/TESTING_STRATEGY.md#4-fault-and-adversity-tests), item "Fault-schedule document format" (DECISION_LOG 41). Two parser deviations: IF-1 |
| F-3 | 2026-12-07 | A | Major (design Part 3, `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md`) | Event-type index assignments unspecified | resolved 2026-12-07 in the specification: [ENVIRONMENT_PLAN §5.2](../../implementation/ENVIRONMENT_PLAN.md#52-ordering), item "Event-type index" (DECISION_LOG 38). The canonical-copy test it requires is not yet written |
| F-4 | 2026-12-07 | A | Major (design Part 3, `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md`) | Calibration fitting conventions incomplete | resolved 2026-12-07 in the specification: [P1_ENGINEERING_DECISIONS P4](../../implementation/P1_ENGINEERING_DECISIONS.md#p4-c_llr-calibration-method), row "Fitting conventions" (DECISION_LOG 42). Code disagreements: IF-2, IF-3 |
| F-5 | 2026-12-07 | A | Major (design Part 3, `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md`) | Cross-platform metric tolerances incomplete | resolved 2026-12-07 in the specification: [ENVIRONMENT_PLAN §5.3](../../implementation/ENVIRONMENT_PLAN.md#53-floating-point-and-blas-threads), item "Metric agreement tolerances" (DECISION_LOG 38) |
| F-6 | 2026-12-07 | A | Minor (design Part 3, `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md`) | Reachability adjacency unspecified | resolved 2026-12-07 in the specification: [P1_ENGINEERING_DECISIONS P8](../../implementation/P1_ENGINEERING_DECISIONS.md#p8-vehicles-as-obstacles-and-occluders), row "Reachability adjacency" (DECISION_LOG 43). Map and motion disagree: IF-4 |
| F-7 | 2026-12-07 | A | Minor (design Part 3, `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md`) | BLAS report schema incomplete | resolved 2026-12-07 in the specification: [ENVIRONMENT_PLAN §5.3](../../implementation/ENVIRONMENT_PLAN.md#53-floating-point-and-blas-threads), item "BLAS thread report schema" (DECISION_LOG 44). Header content disagrees with §5.3: IF-5. F-15 stays open |
| F-8 | 2026-12-07 | A | Minor (design Part 3, `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md`) | Complete record-type semantic schemas incomplete | resolved 2026-12-07 in the specification: [ERROR_CONFIG_LOGGING §4.2](../../architecture/ERROR_CONFIG_LOGGING.md#42-what-is-logged), item "Phase 1 record schemas" (DECISION_LOG 45). Code matches; F-17 stays open |
| F-9 | 2026-12-07 | A | Minor (design Part 3, `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md`) | Statistical family manifest incomplete | resolved 2026-12-07 in the specification: [TESTING_STRATEGY §5.2](../../implementation/TESTING_STRATEGY.md#52-statistical-oracles), items "Nightly statistical family manifest, version 1" and "Missing-result policy" (DECISION_LOG 47). Needs code and CI changes; overlaps F-21, which stays open |
| F-10 | 2026-12-07 | A | Minor (design Part 3, `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md`) | Delay step-boundary conversion incomplete | resolved 2026-12-07 in the specification: [P1_ENGINEERING_DECISIONS P2](../../implementation/P1_ENGINEERING_DECISIONS.md#p2-channel-delivery-probability), row "Delivery step" (DECISION_LOG 38) |
| F-11 | 2026-12-07 | A | Low (design Part 3, `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md`) | Raw-log canonical byte serialization incomplete | resolved 2026-12-07 in the specification: [ERROR_CONFIG_LOGGING §4.1](../../architecture/ERROR_CONFIG_LOGGING.md#41-record-format), item "Raw-log bytes" (DECISION_LOG 46). Header placeholders: IF-6 |
| F-12 | 2026-12-07 | A | Low (design Part 3, `docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md`) | Resolved by the frozen design for T-05, T-09, T-11, T-26 and T-27, at the specification-oracle level; the API limitations of F-16 remain separate | resolved (oracle level) |
| F-13 | 2026-12-07 | B | **Critical** | Complete POSG mapping cannot be evidenced through the public surface; reward and discount correspondence not independently observable (SYSTEM_FORMALIZATION §3–5) | open |
| F-14 | 2026-12-07 | B | Major | The G-5 provenance oracle cannot establish that every calibration output came only from its permitted partition (P4; ERROR_CONFIG_LOGGING §3; ENVIRONMENT_PLAN §5.3) | open |
| F-15 | 2026-12-07 | B | **Critical** | The live BLAS/OpenMP pool report and pre-numerical-library refusal cannot be independently evidenced (ERROR_CONFIG_LOGGING §4.4; ENVIRONMENT_PLAN §5.1–5.3; D6) | open |
| F-16 | 2026-12-07 | B | Major | Both per-robot SPRT thresholds and both team-level Wald–Ville bounds are not exposed as observable outputs (MULTI_AGENT_VERIFICATION §2–4; NOTATION §14) | open |
| F-17 | 2026-12-07 | B | Major | Complete semantic record validation, evidence recomputation and independence-discount ordering cannot be verified through the public surface (ERROR_CONFIG_LOGGING §4.1–4.4; MULTI_AGENT_VERIFICATION §2–4) | open |
| F-18 | 2026-12-07 | B | Minor | Reachability adjacency convention unspecified, so connectivity preservation has no independent oracle (P8; EXPERIMENTAL_DESIGN §3) | open |
| F-19 | 2026-12-07 | B | Major | No step-level causal trace, so the full operator-order oracle cannot be established (TESTING_STRATEGY §2 invariant 1) | open |
| F-20 | 2026-12-07 | B | **Critical** | No dimensional quantity or unit-tag interface; the frozen dimensional-tag test cannot be executed (TESTING_STRATEGY §2 invariant 13; §5.4) | open |
| F-21 | 2026-12-07 | B | Major | No versioned nightly statistical family manifest or missing-result policy (TESTING_STRATEGY §5.2; §3.10) | open |

## Implementation findings raised while closing specification gaps

Raised by the project (orchestrator) on 2026-12-07 while specifying the conventions the code actually follows. Each is a place where the code departs from an existing or newly written specification. Severity is left for the owner to set.

| ID | Raised by | Severity | Finding | Status |
|---|---|---|---|---|
| IF-1 | F-2 work | unrated | The fault parser accepts a boolean as a robot id (a boolean is an integer in Python), and `Scenario.from_dict` raises `KeyError`, not `FaultError`, when `family` or `index` is missing (TESTING_STRATEGY §4, "Fault-schedule document format") | open |
| IF-2 | F-4 work | unrated | The calibration (`pstage_seed`) and pilot (`cllr_seed`) emulations are disjoint only if the two seeds differ; no configuration check enforces it, and equal seeds would make the pilot data identical to the calibration data (P1_ENGINEERING_DECISIONS P4) | open |
| IF-3 | F-4 work | unrated | `calibrate` stores min(1, ĉ) and applies no lower clip, while P4 states "clipped to (0, 1]"; a non-positive ĉ yields an entry the configuration check rejects (P1_ENGINEERING_DECISIONS P4) | open |
| IF-4 | F-6 work | Minor (latent: 0 of 21,600 poses outside the 4-connected reachable set in 12 runs, 4 map families × seeds 1, 2, 3) | The reachable set is 4-connected, but `robot.move` moves a point continuously and checks only sub-step end points, so a robot can cross the shared corner of two diagonally adjacent free cells whose common edge-neighbours are occupied; the map and the motion do not use one rule (P1_ENGINEERING_DECISIONS P8) | resolved 2026-12-07: `UrbanMap.corner_blocked` called from `robot.move`; [P1_ENGINEERING_DECISIONS P8](../../implementation/P1_ENGINEERING_DECISIONS.md#p8-vehicles-as-obstacles-and-occluders), row "Reachability adjacency" (DECISION_LOG 48) |
| IF-5 | F-7 work | unrated | ENVIRONMENT_PLAN §5.3 says the `threadpool_info()` report is written into the M25 log header; the code checks the live pools (where threadpoolctl is installed) but records only the four environment variables (`environment.blas_threads`) | open |
| IF-6 | F-11 work | unrated | `make_header` writes the fixed placeholders `lock_hash` = `none:unlocked-development-environment` and `image_digest` = `none`, while ERROR_CONFIG_LOGGING §4.4 item 6 requires the dependency lock-file hash and the container image digest, so equal headers do not imply equal environments | open |

## Findings carried into Phase 2

MS1 was recorded on 2026-12-07 with the findings below open ([P1_ACCEPTANCE, MS1 record](../../implementation/P1_ACCEPTANCE.md#ms1-record-2026-12-07); DECISION_LOG 49). **Reason for deferral, the same for every row:** each was logged and graded before the milestone was recorded, and fixing it was deferred to Phase 2 by an explicit owner decision.

| ID | Severity | Finding | What remains |
|---|---|---|---|
| F-13 | **Critical** | POSG mapping not evidenced through the public surface | Expose reward and discount correspondence |
| F-15 | **Critical** | Live BLAS/OpenMP pool state and pre-numerical-library refusal not independently evidenced | Evidence of the live pool state (see also IF-5) |
| F-20 | **Critical** | No dimensional quantity or unit-tag interface | Build the interface so the frozen test can run |
| F-14 | Major | G-5 provenance oracle cannot establish calibration partitions | Observable provenance of calibration outputs (see also IF-2) |
| F-16 | Major | SPRT thresholds and team-level Wald–Ville bounds not exposed | Expose them as outputs |
| F-17 | Major | Semantic record validation not verifiable through the public surface | Semantic validation against the record schemas of ERROR_CONFIG_LOGGING §4.2 |
| F-19 | Major | No step-level causal trace | A trace that supports the operator-order oracle |
| F-21 | Major | No nightly statistical family or missing-result policy in code | Build the nightly job, fresh seeds and Holm step specified for F-9 |
| F-18 | Minor | No independent oracle for connectivity preservation | Independent oracle for the adjacency rule specified in P8 |
| F-9 | Minor | Statistical family manifest | Specified (TESTING_STRATEGY §5.2) but not built; built together with F-21 |
| IF-1 | unrated | Fault parser: boolean robot ids; `KeyError` on a missing `family` or `index` | Code fix |
| IF-2 | unrated | Calibration and pilot seeds may be equal | Configuration check |
| IF-3 | unrated | No lower clip of c_LLR | Code fix or specification change |
| IF-5 | unrated | Header records the BLAS variables, not the live pool report | Code fix or specification change |
| IF-6 | unrated | Header lock hash and image digest are placeholders | Record the real values |
