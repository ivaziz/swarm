# Testing Strategy

**Status:** [PROPOSED]. This file specifies the testing architecture. The label-by-label oracles, the defect regression rows and the scenario catalogue are in [TEST_PLAN](TEST_PLAN.md). *Update 2026-12-05:* MS0 is recorded (DECISION_LOG 23); P1 test code exists in `code/tests/` (386 tests pass on the development machine on Python 3.14 and 3.13 (385 and 1 skipped on 3.11), [code/README](../code/README.md) §3). Everything below remains the specification.

## 1. Test Levels

| Level | Scope | Examples | Runs in |
|---|---|---|---|
| Unit | Single equation or function | RW-3 counts unique coverage correctly; TR-1 bounds; JS divergence on known distributions; SPRT thresholds from α_err, β_err | every commit |
| Property-based | Invariants over random inputs (Hypothesis) | CRDT merge commutative/associative/idempotent; replicas equal after full anti-entropy under random partitions; no two contradictory DECIDEs under random partitions; CBBA conflict-free on connected graphs; ω ∈ [0,1] always; safety messages never compressed | every commit (bounded example budget), nightly (large budget) |
| Mechanism sanity | Mechanism on a synthetic problem | LinUCB on linear synthetic data (regret flattens); TD on a small known MDP; naming game with 3 agents converges on shared words for frequent meanings | every commit (short), nightly (full) |
| Integration | Module combinations | Detection → evidence sharing → verification → team status; failure → reallocation; partition → reconnection | nightly, and before a phase gate |
| System / scenario | Full missions | Scenario catalogue (TEST_PLAN §4) per map layout and comm condition | before a phase gate |
| Soak | Long runs | Memory bounds, no invariant violations, no unbounded growth | weekly, and before the P9 gate |
| Fault injection | Adversity on purpose | §4 below; TEST_PLAN §4 scenarios with faults | nightly |
| Statistical acceptance | Pre-registered population tests | MAV-8 rule for M-FPR and M-FRR (P8); H1–H7 analyses (P10) | once per gate, on held-out data |
| Regression | Fixed seeds and audited defects | Metric values unchanged unless intended; one test per audit defect (TEST_PLAN §3) | every commit |
| Reproducibility | Bit-identical re-runs on the reference container (same build and platform, [ENVIRONMENT_PLAN](ENVIRONMENT_PLAN.md) §5) | [REPRODUCIBILITY](../experiments/REPRODUCIBILITY.md) §5 | every commit (short run), each gate (10 % re-run) |

## 2. Invariant Catalogue (asserted at runtime in debug builds)

1. Independence (I1)–(I3).
2. Bounds: α_i, ω, T, ς, η, D, q̂ in their domains.
3. Every target hypothesis has exactly one state.
4. Unverified never transitions to Rejected without new evidence.
5. Quorum required for every DECIDE.
6. No message of a safety type contains private symbols.
7. Memory sizes ≤ capacities.
8. Monitoring outputs are never read by decision modules (static import check).
9. No pheromone-like state (static review checklist item).
10. Bandit matrices satisfy A ⪰ λ_A I (CB-4) [PROPOSED].
11. Vector clocks are contiguous: vc_i[j] = s implies all of j's updates 1…s are in the G-Set ([PRIVATE_SHARED_KNOWLEDGE](../mathematical_model/PRIVATE_SHARED_KNOWLEDGE.md) §3) [PROPOSED].
12. Beliefs equal the recomputation over unique evidence ids (MAV-1); an incremental shortcut never diverges from it [PROPOSED].
13. Every quantity that enters a comparison carries a unit tag, and both sides of the comparison carry the same tag (§5.4) [PROPOSED].

## 3. Test Architecture [PROPOSED]

### 3.1 Directory layout

*Rewritten 2026-12-05 to the folders that exist (owner decision D5, option B; [DECISION_LOG](../DECISION_LOG.md) entry 27).* The test tree is `code/tests/`, beside the source tree `code/src/swarmsim/`. It has five areas:
- **unit**: one file per simulator module group, holding the oracle tests of TEST_PLAN §2 for the labels that the module implements;
- **integration**: the Phase 1 acceptance tests that run module chains and whole episodes;
- **regression**: one test per audit defect, named by its audit identifier (for example `test_e2_…`, `test_d9_…`), so a search for the identifier finds the test;
- **validation**: tests against independent oracles (exact geometry, exact rational arithmetic, theory-based statistical bounds) and of the experiment tooling; written by the developer, so not independent QA;
- **qa_independent**: the provisional QA suite with its design, signatures and report (`QA_REPORT.md`).

**Required from Phase 5 onward:** a **property** area with property-based tests written with the Hypothesis package (in the research lock), grouped by invariant family (CRDT and vector clocks, consensus safety under random network partitions, domain bounds, communication safety). The Phase 5 and Phase 7 gates (§7) depend on it. The other areas planned earlier (sanity problems for the learners, a scenario catalogue as data, the statistical acceptance procedure of MAV-8, and read-only fixtures, §3.2) are added when the phase that first needs them starts.

Each test module carries a phase marker (`pytest.mark.gate`, the phase that first gates on it). Level and label markers are present only on some tests; they must be added before the coverage report of §6 can be generated from them.

### 3.2 Fixtures and test data

| Fixture family | Content | Ground truth available |
|---|---|---|
| Synthetic bandit instances | Linear contextual bandits with known θ* per arm, fixed context sequences, a stationary and a switching variant | optimal arm per step, hence per-step regret |
| Synthetic MDP / SMDP instances | Small chains and grids with known transitions and rewards; options with known durations τ_u | exact Q under a fixed policy (linear solve) |
| Synthetic evidence streams | Stage scores drawn from known class-conditional densities (for example equal-variance Gaussians), so LLR_e has a closed form | true class per item; exact LLR |
| Scripted maps | Small hand-built maps with known reachable-cell count, known unique-coverage events, known loop closures | exact ΔCov, ΔCov_i^uniq, pose-graph ground truth |
| Decoy placements | Placement files with a known decoy set 𝒟^dec and real-target set, several decoys per episode (m̄) | FP_g per decoy, X, n_dec |
| Calibration datasets | Simulated detector scores labelled real/decoy, split into calibration, pilot and held-out parts by seed | held-out part used only by the MAV-8 test |
| Fault schedules | Timed partitions, packet-loss profiles, robot failures, corrupted-evidence injections | which robot is faulty, when, and how |
| Lexicon fixtures | Scripted dialogues with a known intended meaning per utterance, version changes, unknown words | intended z per message |

The calibration, pilot and held-out partitions are fixed by seed lists in the config, so no fixture used to fit a parameter (c_LLR, likelihood tables, pilot design point p_1) is ever reused for its acceptance test (§13.1 of [MULTI_AGENT_VERIFICATION](../mathematical_model/MULTI_AGENT_VERIFICATION.md#131-p8-acceptance-criterion-for-the-error-rates-resolves-g-2-proposed-supervisor)).

### 3.3 Determinism and seeding

- Every test derives its random streams from one master seed per test, as in [REPRODUCIBILITY](../experiments/REPRODUCIBILITY.md): one named stream per stochastic element, so adding a draw in one stream never shifts another.
- The default CI run uses a fixed seed list, so every test is deterministic and a failure is always reproducible from its (commit, config hash, seed).
- A nightly job re-runs the property, sanity and Monte-Carlo tests with fresh seeds. A failing fresh seed is added to the fixed list as a regression example.
- Property-based tests store their shrunk counterexamples in the fixtures area, so a found failure becomes a permanent example.
- Tests never depend on wall-clock time. Simulated time is injected.
- Each robot instance is checked for hidden shared state by running the same seed with the robots in one process and in separate processes; the logs must be identical (roadmap P2 risk).

## 4. Fault and Adversity Tests

Packet loss sweeps, partitions at protocol-critical moments (mid-negotiation, mid-anti-entropy), robot failure during a meeting, a faulty peer with corrupted evidence or degraded strategies, map loop-closure jumps, clock offsets inside and outside the bound δ_clk, reordered and duplicated relayed messages, long silences for the failure detector. The concrete scenarios and their expected observables are TEST_PLAN §4.

**Fault end times (D9, [DECISION_LOG](../DECISION_LOG.md) entry 27).** Every fault in a schedule may carry an end time; without one it is permanent. A "dead" robot failure with an end time revives the robot at that time (if its battery is not empty): it moves and communicates again, and its controller resumes with the map and path it held before. This realises the intermittent failure of the fault-injection study (FAILURE_RECOVERY §9, ABLATION_STUDIES). Regression test: `test_d9_dead_fault_with_end_time_revives_the_robot` in `code/tests/regression/test_audit_defects.py`.

**Fault-schedule document format (QA finding F-2) [APPROVED] (owner, DECISION_LOG 41).** Derived from what the Phase 1 parser accepts (`faults.parse_fault`, `faults.parse_schedule`, `Scenario.from_dict`).

- **Top level.** A scenario is a table with `family` (string, the map family), `index` (integer, the map index within the family) and `faults` (array of fault tables; optional, default empty). Other top-level keys are ignored.
- **Targets.** A fault names robots by robot id: an integer in [0, N), where N is the number of robots and ids follow the depot slots.
- **Times.** `t_start` and `t_end` are simulated seconds, given as an integer or a float (not a boolean, not NaN). They must satisfy 0 ≤ t_start < t_end. An absent `t_end` means +∞ (permanent), and an explicit infinite `t_end` means the same. A fault is active on the half-open interval t_start ≤ t < t_end.
- **Fields of a fault entry.** Keys outside the eight below are rejected. A key that belongs to another kind (for example `mode` on a `loss` fault) is accepted and ignored.

  | Key | Type, unit | robot_failure | partition | loss | sensor_fault |
  |---|---|---|---|---|---|
  | `kind` | string | required | required | required | required |
  | `t_start` | number, s | required | required | required | required |
  | `t_end` | number, s | optional, default +∞ | optional, default +∞ | optional, default +∞ | optional, default +∞ |
  | `robots` | array of distinct robot ids | required, non-empty | accepted, ignored | optional; empty or absent means every link, otherwise every link with an endpoint in the list | required, non-empty |
  | `mode` | string: `dead` or `immobile` | required | — | — | — |
  | `groups` | array of arrays of robot ids | — | required: at least two non-empty groups, each robot in exactly one | — | — |
  | `extra_loss` | number in [0, 1], probability | — | — | required | — |
  | `sensor` | string: `range` or `camera` | — | — | — | required |

- **Combination.** Overlapping faults are allowed. Active `loss` faults on a link combine as 1 − Π(1 − extra_loss). The parsed schedule is sorted by (t_start, kind in the order robot_failure, partition, loss, sensor_fault, robots, groups).
- **Rejections.** Each rejection raises `FaultError`, a `ValueError`: an entry that is not a table or has an unknown key; an unknown kind; a non-numeric or NaN time; t_start < 0 or t_end ≤ t_start; robot ids that are not integers in [0, N) or repeat; a missing or invalid `mode`, `sensor` or `extra_loss`, or empty `robots`, for the kinds that require them; partition groups that do not split all N robots into at least two non-empty groups. A fault injected at run time is validated by the same rules, and its rejection is raised as `SimulatorError`.
- **Known deviations (open implementation finding IF-1, findings register).** The parser accepts a boolean as a robot id, because a boolean is an integer in Python. A scenario table without `family` or `index` raises `KeyError`, not `FaultError`.

## 5. Oracles and Tolerances [PROPOSED]

No tolerance in the test plan is a free number. Each one is derived by one of the rules below, and each test states which rule it uses.

### 5.1 Exact and closed-form values (floating point)

- Expected values are computed exactly first (rationals, such as RW-6's λ^ROC = 137/300, 77/300, …), then compared with the float64 result.
- Tolerance: |x − x*| ≤ γ_k · Σ|terms|, with γ_k = k·u/(1 − k·u), u = 2⁻⁵³ the float64 unit roundoff and k the number of floating-point operations on the longest evaluation path of the expression under test. This is the standard worst-case forward-error bound for k rounded operations. k is counted from the formula, not tuned.
- Pure domain and logic checks (ω ∈ [0,1], quorum counts, state transitions, vector-clock values) use exact comparisons, with no tolerance.
- Matrix bounds (A ⪰ λ_A I) are checked through the smallest eigenvalue: λ_min(A) ≥ λ_A − d·u·‖A‖₂, with d the matrix dimension. A backward-stable symmetric eigensolver has error of order u·‖A‖₂; the factor d is the convention adopted here and is stated in the test.
- Functions evaluated by a library special-function routine (erfc, log-erfc, Beta quantile) are compared with the routine's documented accuracy, quoted in the test, or with an independent closed form (TEST_PLAN §2 gives these cases).

### 5.2 Statistical oracles

- **Level.** Statistical unit and sanity tests use a = 0.05, the significance level of [STATISTICAL_ANALYSIS](../experiments/STATISTICAL_ANALYSIS.md) and of MAV §13.1. In the nightly fresh-seed run, the statistical tests of one module form a family and are Holm-corrected [Holm1979], as in STATISTICAL_ANALYSIS.
- **Nightly statistical family manifest, version 1 (QA finding F-9) [APPROVED] (owner, DECISION_LOG 47).** The members are the tests marked `statistical` in `code/tests` on 2026-12-07. A family is one test file, which tests one module group. Each test case is one member, so each parametrized case counts separately. A member contributes one p-value. If it makes m_c > 1 null checks, that is min(1, m_c · smallest p-value), the Bonferroni value its internal split already uses or implies. An interval check contributes the p-value of the matching test (Wald test of c = 1 for c_LLR; exact one-sided binomial test of rate ≤ e^{−A} for B1). Negative controls must reject at level a. They are not family members: a negative control that fails to reject fails the run.

  | Family | Members (null checks) | Negative controls |
  |---|---|---|
  | `unit/test_robot` | `test_m04_noise_distribution` (2 KS) | — |
  | `unit/test_sensors_perception` | `test_range_noise_distribution`, `test_c_llr_interval_covers_one_on_correct_data`, `test_detection_rate_binomial`, `test_emulated_scores_follow_the_configured_gaussians` (8 KS) | `test_c_llr_negative_control_flags_overconfidence` |
  | `unit/test_channel_faults_events` | `test_loss_rate_matches_configuration_binomial`, `test_occlusion_attenuation_binomial`, `test_delay_distribution_ks` | — |
  | `validation/test_independent_oracles` | `test_reliability_of_calibrated_probabilities_on_fresh_data` (first check), `test_b1_decoy_confirmations_stay_within_the_single_test_rate` | second check of the reliability test |
  | `validation/test_experiments` | `test_single_look_crossing_matches_monte_carlo_of_the_oracle_llr` for v = 1.0, 0.6, 0.3 (2 binomial each) | — |

  The tests of `code/tests/qa_independent/` belong to the independent QA and are outside this manifest. Adding, removing or changing a member creates a new manifest version with its own DECISION_LOG entry.
- **Missing-result policy (F-9).** A member or negative control that is skipped, errors, is marked expected-to-fail, or does not run invalidates the whole nightly run. An invalid run counts as a failed gate, and the cause must be named. Holm is never applied to a partial family. Its error guarantee holds only for the declared family, and dropping a member silently both changes m and can remove the one test that would have rejected. A failing member is a statistical rejection, handled by the fresh-seed rule of §3.3. A fixed-seed CI run reports each test's outcome on its own and applies no Holm correction (frozen QA design T-37).
- **Status of the nightly run.** The code has no nightly job, no fresh-seed mechanism, no manifest file and no Holm step. Each test asserts at level a with a fixed seed. Adopting the manifest and the policy above therefore needs code and CI changes. Those changes are QA finding F-21, which stays open.
- **Direction.** A test that a rate does not exceed a theoretical bound b (for example the Ville bound) fails only if the one-sided Clopper–Pearson *lower* bound at level a [ClopperPearson1934] exceeds b. So the test fails only on significant evidence of a violation, and a correct implementation fails with probability ≤ a per fresh seed.
- **Sample size.** The number of Monte-Carlo replicates M is the smallest M for which a true rate of 2b is detected with power ≥ 0.8, found by the same exact binomial search as the MAV §13.1 table. The power 0.8 is the convention of STATISTICAL_ANALYSIS. The factor 2 is the smallest violation the test is required to catch; it is a stated design choice of the test, reported with the result.
- **Power check (mutation).** Each such test has a negative control: a deliberately broken variant (for example LLR inflated by an overconfident c_LLR) that the test must flag. A test that cannot flag its control is not accepted.
- **Distribution checks** (channel loss, sensor emulator) use an exact binomial test for rates and a one-sample Kolmogorov–Smirnov test for continuous distributions, two-sided at level a.
- **Range-sensor noise (QA finding F-1) [APPROVED] (owner, DECISION_LOG 39).** Model and beam outcome classes: [P1_ENGINEERING_DECISIONS P9](P1_ENGINEERING_DECISIONS.md#p9-range-sensor-noise-model). Write e_i = m_i − r_i for a hit beam i at true range r_i, Φ for the standard normal distribution function.
  - **Classification.** Each beam is assigned to exactly one class: uncensored, censored low (returned 0), censored high (returned r_max^rng), or no hit. No-hit beams are excluded from both tests below and reported as their own count with the hit rate, so that a change in hit rate cannot be read as a change in noise.
  - **Uncensored samples.** Conditional on being uncensored, e_i follows N(0, σ_r²) truncated to (−r_i, r_max^rng − r_i), so the bounds differ from sample to sample. Each sample is mapped by its own truncated distribution function, u_i = [Φ(e_i/σ_r) − Φ(−r_i/σ_r)] / [Φ((r_max^rng − r_i)/σ_r) − Φ(−r_i/σ_r)]. Under the null the u_i are independent and uniform on (0, 1), and one KS test against the uniform distribution tests them all. Because σ_r is constant, no range binning is needed.
  - **Censored counts.** Under the null, beam i is censored low with probability p_low,i = Φ(−r_i/σ_r) and censored high with probability p_high,i = 1 − Φ((r_max^rng − r_i)/σ_r). Hit beams are binned by true range. In each bin the low and high counts are each tested with an exact binomial test against the bin's mean probability. The exact null of a count is Poisson-binomial, with variance Σ p_i(1 − p_i) ≤ n·p̄(1 − p̄), so narrow bins keep the binomial close to it. The expected count of a bin is Σ p_i over its samples.
  - **Level and sample size.** All tests are two-sided at level a and are Holm-corrected within the nightly family. Negative control: σ_r doubled, which both tests must flag. The sample size is the smallest n for which the negative control is flagged with power ≥ 0.8. The factor 2 and the power 0.8 follow the convention of the "Sample size" item above. A censored-count bin that cannot reach this power is reported as "not testable", never as passed.

### 5.3 Metamorphic relations and boundary guards

Where no closed form exists, a test asserts a relation between two runs (for example "changing λ_0 does not change any SPRT decision", MAV-7) or the behaviour at a domain edge (for example "Z_j(w) = 0 gives ẑ = ∅", EC-2). These need no tolerance beyond §5.1.

### 5.4 Dimensional tags

Every quantity that is compared or summed in a decision rule carries a unit tag in debug builds: reward (amount), reward rate (per primitive step), count, nats, metres, probability, dimensionless. Arithmetic propagates the tags; a comparison or sum of mismatched tags raises an error. This makes the unit defects of audit A18 (#4–#8, #12) and A19 (#5, #6) a test failure rather than a review finding.

## 6. Coverage Rule

- Every one of the 83 labels of [MATHEMATICAL_MODEL_REPORT](../reports/MATHEMATICAL_MODEL_REPORT.md) has at least one oracle test (TEST_PLAN §2). A new or changed label is not merged until its row exists.
- Every defect listed in [CONSISTENCY_AUDIT](../reports/CONSISTENCY_AUDIT.md) §9 has a regression test (TEST_PLAN §3).
- Line or branch coverage is reported but is not a gate; label and defect coverage are.

## 7. CI Gating per Phase [PROPOSED]

A phase is complete only when its tests pass in CI ([IMPLEMENTATION_ROADMAP](IMPLEMENTATION_ROADMAP.md)). Gates are cumulative: a later phase re-runs all earlier gates.

| Phase | Gate adds |
|---|---|
| P0 | `tools/doccheck.py` exits 0; consistency audit |
| P1 | determinism and reproducibility tests; channel and sensor distribution checks (§5.2); MAV-2a stage-score emulator unit tests; logging-schema tests |
| P2 | II-1 hash test; SF-1/SF-3 update-order and read-set test; write-access audit; process-isolation test; invariants 1–3 |
| P3 | CS-1, CS-2, CS-3 tests; CBBA conflict-freedom property; RL-4 common-shift test; M-MAPC (a) on nominal scenario |
| P4 | RW, CB, RL, HL, BD oracle rows (SE rows gate at P7 with M20); synthetic bandit and MDP sanity; dimensional-tag checks of RW, BD; pilots completed per [PILOT_PROTOCOLS](../experiments/PILOT_PROTOCOLS.md): P-2 Stage A, P-3 Stage 0, and P-1 as the last P4 task |
| P5 | TR, KS, NC, MP, CR, MO oracle rows; NC-2 partition safety property; faulty-peer trust test; budget compliance |
| P6 | EC, VM, SC oracle rows; safety-type non-compression property; historical decoding after version change |
| P7 | CRDT convergence and vector-clock properties; relay-loop no-double-counting; MM, KR, KT, SI rows; compaction tests |
| P8 | MAV and FR oracle rows; Ville Monte-Carlo test; MAV-8 equivalence test; pilot P-6 passed, then pilot P-4 completed (it fixes the pre-registered n_dec); only then the MAV-8 acceptance test on held-out data |
| P9 | full scenario catalogue; soak run with zero invariant violations; full regression suite |
| P10 | analysis-script tests on synthetic data with known effects; independent 10 % re-run |
| P11 | launch tests; scenario subset in Gazebo; message-interface conformance |
