# Phase 1 Engineering Decisions P1–P9

**Authority:** These decisions were made by the project team under the supervisor's general engineering and scientific delegation (DECISION_LOG 25). The supervisor did not approve any of these technical solutions individually.

**Scope:** These are simulator and baseline decisions. None of them changes a decision D1–D29 or an equation label of the mathematical model. Symbols are listed in [NOTATION §14](../mathematical_model/NOTATION.md) (row SIMULATOR). Code and tests are in [code/README](../code/README.md).

**Evidence status values:**
- **Theory:** a derivation or a property of the specification.
- **Verified:** checked by a test against an independent oracle.
- **Provisional:** a modelling choice whose parameter values still need calibration data, which does not exist yet.

## P1 Energy model

| Item | Content |
|---|---|
| Decision | ΔE^sim = e_mv·Δs + e_turn·∫\|ω\|dt + e_idle·dt per step. A robot with E ≤ 0 is dead. |
| Rationale | RW-1 needs an energy increment ΔE (M04), and MODULE_SPECIFICATIONS does not prescribe a form. The three terms charge travel, turning and time separately. The turn term integrates \|ω\|, so turning in place costs energy (audit E6). |
| Alternatives | (a) A quadratic, drag-like term in v: no data supports any curvature. (b) A motor-current model: it needs a motor model the project does not have. (c) Distance only: makes turning in place free, which is wrong for a differential drive. |
| Trade-offs | Linear in its parameters, so e_mv, e_turn and e_idle can be fitted by least squares from one log of a real platform. It ignores acceleration and payload. |
| Implementation | `robot.move` |
| Tests | `test_e6_turn_energy_is_the_integrated_rotation` (hand value \|ω\|·dt), `test_command_limits_and_energy_formula` |
| Status | **Final as a form; values provisional (ENG-0).** Calibration: least squares on a platform log (EXPERIMENTAL_DESIGN §5). |

## P2 Channel delivery probability

| Item | Content |
|---|---|
| Decision | q_ji = (1 − p_loss)·(1 − (d/R_comm)^{b_d})·a_occ^{n_occ}·(1 − p_extra), with ℓ_ji = 0 beyond R_comm. Delay d_min + (d̄ − d_min)·Exp(1), with d_min ≥ dt. |
| Delivery step (QA finding F-10) [APPROVED] (owner, DECISION_LOG 38) | The delay d ≥ 0 is sampled in continuous time and is not quantised to steps. The arrival time is t_a = t_s + d, with t_s the send time. Step boundaries are t_k = t_0 + k·dt with t_0 = 0. A message is delivered in the step that ends at the first boundary not earlier than its arrival: k = ⌈(t_a − t_0)/dt⌉. An arrival exactly on a boundary belongs to that step, not the next one. The rule is stated in real arithmetic. The implementation (`Simulator.step`, `EventQueue.pop_until`) computes t_k = k·dt by one multiplication and compares t_a ≤ t_k in IEEE-754 double precision with no epsilon (ε = 0). It can therefore differ from the real-arithmetic rule only when t_a lies within rounding error of a boundary, which has probability zero for the continuous delay distribution above. Because d ≥ d_min ≥ dt, every arrival is at least one step length after its send time (t_a ≥ t_s + dt). Events delivered in the same step are processed in event-queue order: time, then robot index, then event-type index ([ENVIRONMENT_PLAN §5.2](ENVIRONMENT_PLAN.md)). |
| Rationale | EXPERIMENTAL_DESIGN §3 asks for a "distance-dependent delivery probability with occlusion attenuation". The earlier form only had a hard cut-off at R_comm. The new factor falls continuously from 1 at d = 0 to 0 at R_comm, so link quality degrades with distance instead of jumping from full quality to nothing at the range limit. b_d sets the shape: b_d → ∞ recovers the hard cut-off, b_d = 1 gives a linear fall. |
| Alternatives | (a) A hard cut-off (previous): not distance-dependent inside the range. (b) Log-distance path loss with an SNR threshold and a logistic packet model: physically richer, but it needs radio parameters (transmit power, noise floor, path-loss exponent) that the project has not chosen. It can replace the distance factor without changing the interface. (c) A Gilbert–Elliott bursty channel: needed only if burst losses matter; deferred. |
| Trade-offs | Two shape parameters (R_comm, b_d) are easy to calibrate from a delivery-versus-distance curve. Losses are independent across messages, so there are no bursts. |
| Implementation | `channel.distance_factor`, `Channel.quality`, `Channel.transmit` |
| Tests | Binomial tests against q (`test_loss_rate_*`, `test_occlusion_*`). Continuity and monotonicity property: `test_distance_factor_is_continuous_and_monotone` (independent of the formula). Delay KS: `test_delay_distribution_ks`. |
| Status | **Provisional.** Form chosen by theory; values ENG-0. Calibration: delivery fraction against distance bins from a radio test or the P11 Gazebo plug-in. |

## P3 Stage scores and their dependence on range and viewing angle

| Item | Content |
|---|---|
| Decision | Stage scores are equal-variance Gaussians. Real targets have mean s̄^decoy + v^view·(s̄^real − s̄^decoy), with v^view(r, b) = max(0, 1 − r/r^cam)·(1 − β_off·\|b\|/(φ^cam/2)). Here b is the bearing in the camera frame, which is the viewing angle the robot observes. |
| Rationale | MAV §3 calibrates p_stage "binned by range and viewing angle". The earlier emulator made the scores independent of the viewpoint, which made that calibration empty and the MAV-2b viewpoint bins meaningless for evidence quality. The view quality makes evidence weaken with distance and towards the image edge. It keeps equal variances, so the P1 oracle of TEST_PLAN §2.8 (closed-form LLR) still holds at known v. |
| Alternatives | (a) Range-independent scores (previous): contradicts the MAV §3 binning. (b) Variance growing with range: changes the LLR form to unequal variances, which can be added later without an interface change. (c) An angle relative to the target's own heading: objects carry no orientation in P1, and the robot cannot observe it. |
| Trade-offs | It is linear and has one parameter per effect. It does not model occlusion by partial overlap, lighting or motion blur. |
| Implementation | `perception.view_quality`, `GaussianStageModel.mean` / `sample` / `llr(v)`, `perception.detect` |
| Tests | `test_view_quality_hand_values` (hand values), `test_emulated_scores_follow_the_configured_gaussians` (KS at the hand value v = 1/3), `test_calibrated_bin_means_match_the_analytic_expectation` (analytic E[v] per bin) |
| Status | **Provisional.** The functional form is a modelling assumption, verified to behave as specified. The values (s̄, σ, β_off) are ENG-0. **Consequence, observed:** with the ENG-0 means a single detection has LLR ≤ 1.75 < A^SPRT = 4.06, so B1 confirms nothing (Q-SIM3). |

## P4 c_LLR calibration method

| Item | Content |
|---|---|
| Decision | (1) CAL-PSTAGE-1: a per-viewpoint-bin Gaussian fit (class means, pooled σ) on the **calibration** partition. Bins with fewer than n_min detections per class give LLR = 0. (2) CAL-CLLR-1: c_LLR is the maximum-likelihood slope of σ(λ₀ + c·LLR) on the **pilot** partition, clipped to (0, 1]. (3) Check: a reliability diagram with a Hosmer–Lemeshow-type χ² on fresh data. |
| Fitting conventions (QA finding F-4) [APPROVED] (owner, DECISION_LOG 42) | As implemented in `calibration.calibrate`, `fit_binned`, `emulate` and `perception.fit_c_llr`, `viewpoint_bin`. **Partitions:** CAL-PSTAGE-1 uses emulated detections from seed `scenario.calibration.pstage_seed` (calibration partition) for the Gaussian fits. CAL-CLLR-1 uses a second emulation from seed `scenario.calibration.cllr_seed` (pilot partition) for the slope. Both draw only from the emulator's `calibration` stream, which no run uses (E14), so evaluation data enter neither fit. Configuration check 4 also rejects a P entry whose procedure names the test or evaluation partition. **Sample:** `n_samples` detections per partition, with viewpoints uniform over range [0, r^cam) and bearing [−φ^cam/2, φ^cam/2]. Each is real with probability `prior_real`, and its scores are drawn at the true view quality. **Bins:** computed from the *measured* viewpoint (r_m, b_m), the true one plus the detection noise, with r_m ≥ 0. Range bin ⌊r_m/Δr⌋, with Δr = `scenario.perception.range_bin` and no upper edge, so the number of range bins follows the data. Bearing bin ⌊(b_m + π)/(2π)·K⌋ mod K, with K = `bearing_bins` and b_m wrapped to [−π, π). Bins are half-open, so a value on an edge belongs to the upper bin. **Stage model:** per bin and per stage, the class means are sample means. σ is the pooled within-class standard deviation √(SS/(n_real + n_decoy − 2)): the unbiased pooled variance, not the maximum-likelihood one. A bin enters the model only if each class has at least n_min = `n_min_per_bin` detections and all four σ are positive. Empty, sparse and degenerate (σ = 0) bins are left out, and a bin absent from the model gives LLR = 0. Rows are stored sorted by (range bin, bearing bin). **c_LLR:** the LLRs of the pilot data are computed with c = 1. The fit is the one-parameter logistic model P(real \| e) = σ(λ₀ + c·LLR_e), with offset λ₀ = logit(`prior_real`). It uses Newton's method from c = 1, stopping when \|step\| ≤ 10⁻¹²·max(1, \|c\|), with at most 100 iterations (implementation defaults). There is no fit, and no entry is produced, for: fewer than 2 samples; data separable by the LLR sign; zero Fisher information (all LLRs 0); non-convergence. Each raises `ValueError`. A Wald interval at level a = 0.05 is reported but not used for the entry. The stored entry is min(1, ĉ), and the unclipped ĉ is printed with it. No lower clip is applied: a non-positive ĉ produces an entry that the configuration check rejects for its domain (0, 1], which departs from "clipped to (0, 1]" above (open implementation finding IF-3). **Ties:** none arise. Means and σ have no ties, and the Newton iteration is deterministic. **Check:** reliability over 10 equal-width probability bins, with the statistic summed over non-empty bins with positive variance and referred to χ² with one degree of freedom per such bin. **Disjointness of the two partitions** rests on the two seeds differing, which no check enforces (open implementation finding IF-2). |
| Rationale | MAV §3 asks for c_LLR "so that predicted probabilities match observed frequencies (reliability-diagram calibration)". The maximum-likelihood slope minimises the log-loss, a strictly proper scoring rule. The probabilities that minimise it are the ones that best match the observed frequencies, which the reliability diagram then checks on data used by neither fit. Fitting the diagram directly with binned least squares depends on the bin choice and discards information. LLR = 0 for an uncalibrated bin can never move the SPRT statistic, so it is safe for the Ville bound. |
| Alternatives | (a) Binned least squares on the reliability diagram: bin-dependent. (b) Isotonic regression: not a single scale factor, so it contradicts the one-parameter c_LLR of MAV §3. (c) Platt scaling with an intercept: the intercept would absorb the prior λ₀, which MAV-7 keeps out of the test statistic. |
| Trade-offs | Viewpoints are sampled uniformly over the visible region, not from robot trajectories. The real viewpoint distribution of runs is not used yet. |
| Implementation | `calibration.emulate`, `fit_binned`, `BinnedStageModel`, `reliability`, `calibrate`; `perception.fit_c_llr`; tool `python -m swarmsim.calibration` |
| Tests | `test_reliability_of_calibrated_probabilities_on_fresh_data`, with a negative control that must be flagged. `test_stored_calibration_entries_are_reproducible_from_their_procedure`. `test_c_llr_interval_covers_one_on_correct_data`, plus its negative control. |
| Status | **Final as a method** (theory plus tests). Its result on the ENG-0 emulator: 14 calibrated bins and c_LLR = 0.977. This is the value after the E14 correction (dedicated calibration stream, DECISION_LOG 26). The earlier value 1.0061 → 1.0 came from the shared stream and is obsolete; correcting the stale value is E17. Re-run whenever the perception parameters change; the reproducibility test fails otherwise. |

## P5 B1 and the true density

| Item | Content |
|---|---|
| Decision | B1 uses the calibrated p_stage and c_LLR from the configuration. It never receives the emulator's generating densities or the ground-truth map. |
| Rationale | BASELINE_COMPARISONS: "All baselines use the same simulator, perception model …". An oracle density would give B1 information that no robot of the proposed system gets, which biases every comparison in B1's favour. It also hid the P3 consequence. |
| Alternatives | (a) Keep the oracle until P8 (previous): biased. (b) Uncalibrated fixed weights: arbitrary. |
| Implementation | `baselines/b1.py` (`B1Controller.for_robot(robot_id, geometry, config)`), `run.run_episode` |
| Tests | `test_e2_controllers_never_receive_the_ground_truth_map` (no UrbanMap, no Simulator, no object with `occupied`, `reachable` or `mu_real`), `test_robot_side_never_receives_ground_truth` |
| Status | **Final.** Verified. **Correction (second audit, E15):** the first implementation still passed the whole configuration to the controller, including the true emulator means, so "never receives the generating densities" did not hold. Since DECISION_LOG 26 the controller receives `Config.view(ROBOT_SIDE_PREFIXES)` only. Test: `test_e15_robot_side_config_holds_no_world_or_emulator_parameters`. |

## P6 ENG-0 values and α_err, β_err

| Item | Content |
|---|---|
| Decision | α_err = 0.05 and β_err = 0.10 become a **provisional team requirement** (source R, DECISION_LOG-25) until the MAV-9 cost ratios exist. All other simulator values stay ENG-0, and the validator keeps refusing them in evaluation configurations. |
| Rationale | The MAV-9 rule derives α_err and β_err from the cost ratios C_FP/C_FN and c_obs/C_FN (T1-4), and no costs exist. Inventing costs to reproduce chosen rates would be circular. The values are those of the TEST_PLAN MAV-3 fixture and are conventional error-rate levels. Calling them a requirement makes the choice traceable. The other values need data (EXPERIMENTAL_DESIGN §5), so promoting them would invent constants (CLAUDE.md rule 4). |
| Alternatives | (a) Keep everything ENG-0: hides that α and β were in fact chosen. (b) Choose costs and derive the rates with MAV-9: no basis for any cost value. |
| Implementation | `code/configs/engineering_v0.toml` |
| Tests | `test_check4_evaluation_partition_and_engineering_values`, `test_run_refuses_*` |
| Status | **Provisional.** Re-decided when the MAV-9 cost inputs exist (P8). |

## P7 Map sharing and retransmission

| Item | Content |
|---|---|
| Decision | Every share_period the robot sends a delta of its own cells. Every full_share_period it sends a full snapshot of its own cells (anti-entropy). There are no ACKs or retransmissions in B1. Received maps go to a peer layer that keeps the latest value per sender (by message seq). The robot uses peer cells only where it has no evidence of its own, and it shares only its own evidence. |
| Rationale | BASELINE_COMPARISONS says B1 "shares the map", nothing more. Under loss, a lost delta was lost forever before, and robot maps diverged by 17 % (audit probe). Periodic full snapshots bound the staleness by full_share_period without the ACK machinery of M19 (P5), in the spirit of D26 anti-entropy. Sharing only own cells respects "no forwarding of foreign frames" (COMMUNICATION_ARCHITECTURE). |
| Alternatives | (a) ACK plus retransmission: M19 belongs to P5, and B1 would then partly test D21. (b) Full snapshots every share: higher bytes. (c) Relaying peer cells: forbidden. |
| Trade-offs | Snapshot bytes grow with the map. Peer information is up to full_share_period old. |
| Implementation | `baselines/b1.py` (`GridMap.delta`, `snapshot`, `merge`, `grid`) |
| Tests | `test_peer_layer_is_latest_per_sender_and_occupied_dominates`, `test_map_merge_does_not_depend_on_delivery_order` (property), `test_own_evidence_overrides_peers_and_snapshots_share_only_own_cells` |
| Status | **Final for B1**; the period values are ENG-0. |

**Related correction (E13, found during this work):** B1's first map adapter never cleared OCCUPIED. Every pose- or range-noise error became permanent, blocked streets and stopped robots. In every map family one robot never moved once the range refinement had removed an accidental masking. The adapter now keeps per-cell log-odds evidence: l_hit > 0 > l_miss, clamped, never applied to the robot's own cell. **The B1 coverage reported earlier (0.66) was an artifact of this defect.** After the fix, coverage over the same runs is 0.97–1.00.

## P8 Vehicles as obstacles and occluders

| Item | Content |
|---|---|
| Decision | Real targets and decoys occupy their cell. They block motion, range beams, camera line of sight and the channel, like any occupied cell. They are placed only where occupying them disconnects no reachable cell. |
| Rationale | The targets are parked or standing vehicles (EXPERIMENTAL_DESIGN §3, "parking lots, occluders"). Treating them as non-physical let robots drive through them and see through them. The connectivity rule keeps coverage well defined and prevents a vehicle from sealing off an alley. |
| Alternatives | (a) Non-physical targets (previous): unrealistic, and undocumented. (b) Obstacles without a connectivity rule: a vehicle in a 1-cell alley would cut the map. |
| Reachability adjacency (QA finding F-6) [APPROVED] (owner, DECISION_LOG 43) | As implemented in the map module's flood fill and in `robot.move`. **Map rule:** a cell is reachable if and only if it is free and 4-connected to the first depot cell through free cells. 4-connected means sharing an edge (north, south, east, west); diagonal neighbours are not adjacent. Cells outside the grid count as occupied. The set is computed by breadth-first flood fill and recomputed after objects are placed. Placement never removes a cell from it (Decision above). A free cell that is not 4-connected to the depot is not reachable, and the coverage metric does not count it. Map tests use this rule. **Occupancy:** a robot is a point, and its position may never lie in an occupied cell or outside the grid. `robot.move` checks the position at the end of each sub-step and stops at the last free point (no penetration). **Motion:** continuous unicycle motion with any heading, so diagonal motion is permitted. Sub-steps are at most half a cell long, and only their end points are checked. **Diagonal gaps (IF-4, resolved, DECISION_LOG 48):** at each sub-step the mover also refuses, through its existing collision path, a sub-step whose start and end cells touch only at a corner and whose two shared edge-neighbours are both occupied. The test is `UrbanMap.corner_blocked`, the single predicate for this rule. Before this, a straight path through such a corner had no checked point inside an occupied cell, so the mover could cross a gap the map treats as closed. This is consistent with a 4-connected reachable set, not a contradiction. A diagonal sub-step is legal only when one shared edge-neighbour is free, and that free cell already joins the two cells by edges. The cells the mover can reach are therefore exactly the 4-connected reachable set. Allowing diagonal adjacency without corner cutting would give the same set. |
| Implementation | `maps.place_objects`, `maps.with_objects`, `Simulator.reset` |
| Tests | `test_vehicles_block_motion_sensing_and_view` (all families), `test_physical_and_accounting_invariants` (no robot inside an occupied cell, 12 runs) |
| Status | **Final.** Verified. Vehicles are static in P1. |

## P9 Range-sensor noise model

QA finding F-1 (independent MS1 review). [APPROVED] (owner, DECISION_LOG 39): this section specifies the model as implemented.

| Item | Content |
|---|---|
| Decision | Additive, zero-mean noise, independent across beams, with one standard deviation σ_r (configuration key `scenario.range_sensor.sigma_r`), constant in range. For a beam that hits a surface at true range r, the unclamped measurement is m = r + ε with ε ~ N(0, σ_r²), and the returned value is m clamped to [0, r_max^rng] (clamped, not dropped). |
| Beam outcome classes | (1) **Uncensored:** the beam hits a surface and m lies strictly inside (0, r_max^rng); the returned value is a noise sample. (2) **Censored:** the beam hits a surface and m falls outside [0, r_max^rng]; the returned value is the boundary, 0 or r_max^rng. (3) **No hit:** the beam hits nothing within r_max^rng; it returns r_max^rng with `hit = False` and no noise. This is not a measurement. One normal is still drawn for every beam, including a no-hit beam, and discarded, so the draw count depends on the beam count only (ENVIRONMENT_PLAN §5.1). Classes (1) and (2) carry `hit = True`; a returned value equal to 0 or r_max^rng with `hit = True` identifies class (2), and an unclamped value equal to a boundary has probability zero. |
| Rationale | The specification describes what was built. Clamping models a sensor that reports its limits rather than losing the beam. |
| Alternatives | (a) A range-dependent standard deviation σ(r) = σ_0 + σ_1·r: a modelling upgrade, not a QA gap. Adopting it now would invalidate the calibration already done; it needs its own decision and evidence. (b) Dropping out-of-range measurements instead of clamping: it changes the beam count seen by the map and is not what the code does. |
| Trade-offs | Clamping **censors** the distribution: probability mass collects at 0 and r_max^rng. It does not truncate it, so a single normal or truncated-normal null over every hit beam is the wrong null; the tests in TESTING_STRATEGY §5.2 ("Range-sensor noise") separate the classes. |
| Implementation | `sensors.scan`, `sensors.cast` |
| Tests | Specified in TESTING_STRATEGY §5.2 ("Range-sensor noise"), not yet written: the outcome-classification test, the KS test on class (1) and the binomial tests on class (2). The existing `test_range_noise_distribution` checks a plain normal in a geometry where clamping is negligible; it is a special case. |
| Status | **Final as a form; value ENG-0.** Calibration: the standard deviation of range residuals against a surveyed target on the real platform. |

## Q-SIM3 B1 detection power (DECISION_LOG 26)

| Item | Content |
|---|---|
| Question | With the ENG-0 values B1 confirms no target (largest single-detection LLR 1.75 < A^SPRT = 4.06). Why, and what follows? |
| Root cause (mathematical) | For the equal-variance model at view quality v, a single detection has LLR \| real ~ N(v²S/2, v²S), with S = Σ_k (Δ_k/σ_k)² = 2.64. At v = 1, P(LLR ≥ A) = Φ((S/2 − A)/√S) = 0.046. On average a single detection reaches A only if S ≥ 2A ≈ 8.1, which is κ ≥ 1.75. |
| Root cause (experimental, Q3-E1) | 89 % of B1's detections of real targets have v < 0.5, because frontier exploration never approaches targets. Both causes act together. Detection power rises monotonically with κ: P(confirm) = 0.00 [0, 0.04] at κ = 1 and 0.57 [0.47, 0.67] at κ = 3. False confirmations are 0/100 [0, 0.036] for every κ. |
| SPRT validity | B1 tests every detection on its own. Ville's bound applies to one accumulated likelihood-ratio statistic, so it gives **no** per-hypothesis guarantee for B1. The per-decoy false-confirmation probability is bounded only by n·e^{−A} (union bound, 0.30 on average). Accumulation with the independence discount is MAV-1/MAV-2b (M21, P8), which is exactly what B1 lacks. |
| Decision | (1) Keep A^SPRT, α_err, β_err and B1's single-detection rule unchanged: the rule *is* the baseline's definition (BASELINE_COMPARISONS). (2) Keep the ENG-0 stage-score means. No data justifies another value, and choosing κ so that B1 "works" would tune the simulator to the baseline. (3) Report B1's detection power as the Q3-E1 operating curve against S. |
| Alternatives rejected | Lowering A, or raising α_err: forbidden, it manufactures success. Adopting κ ≥ 1.75 without perception data: an invented constant. Making B1 approach targets: that changes the baseline definition. |
| Status | **PROVISIONAL.** The mechanism is resolved, analytically and experimentally. The realistic value of S is **blocked** on M01 calibration data from the perception pipeline (PHASE_READINESS P8). |

## Q-SIM4 Calibration viewpoint population (DECISION_LOG 26)

| Item | Content |
|---|---|
| Question | Should CAL-PSTAGE-1 sample viewpoints from robot trajectories instead of uniformly over the visible region? |
| Analysis | Calibration is per viewpoint bin. If scores depend on the viewpoint only through quantities the bins resolve, the within-bin population matters only through the within-bin spread of v. A trajectory population concentrates data in few bins and leaves the rest uncalibrated (LLR = 0). |
| Evidence (Q4-E1) | On held-out B1 trajectory detections from the pilot family, the uniform calibration is reliable (p = 0.77 at κ = 1, 0.56 at κ = 2) and has lower log-loss than a trajectory-fitted model at both κ. The trajectory fit fails the reliability test at κ = 1 (p = 0.0055), and 95 evaluation detections fall into bins it has not calibrated (14 for the uniform calibration). |
| Decision | Keep CAL-PSTAGE-1 with uniform viewpoints. |
| Status | **RESOLVED for the P1 emulator, experimentally validated.** Repeat Q4-E1 with real perception data in P8, because a real pipeline may depend on factors the bins do not resolve. |
