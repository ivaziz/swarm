# Phase 3: Module Ownership and Task Briefs

Written by the Orchestrator on 2026-12-10 ([DECISION_LOG](../DECISION_LOG.md) entries 69 and 70). Each definition of done was written before its work started. The rows record the current state, not evidence. Evidence goes into [PHASE-STATUS](../PHASE-STATUS.md) when a row returns.

**Phase acceptance criterion** (IMPLEMENTATION_ROADMAP Phase 3, verbatim): "M-MAPC (a) above a stated level on nominal runs. CBBA reaches conflict-free allocations in connected tests. Anchored positions move consistently under simulated loop closures."

**Completion condition:** "B1–B3 evaluated in engineering runs (not the protocol pilots P-1…P-6)."

The stated M-MAPC (a) level is fixed from the P1 B1 runs before the P3 gate, and it is written into the SCN-01 fixture (PHASE_READINESS, P3).

## 1. Ownership table

| # | Module or row | Tasks (PHASE_READINESS P3) | Owner role | Definition of done | Status |
|---|---|---|---|---|---|
| 1 | D-8: IMapProvider 1.0 freeze (gate) | 3.1 | ROLE3 SLAM / navigation owner | Done when SOFTWARE_INTERFACES §1 states IMapProvider 1.0 with each operation's inputs, outputs, units (F-20 tags), pre-conditions and post-conditions, and §10 records the version. The change note must list every difference from the M05 `StubMap` and from ISimulator 1.0. doccheck must be 10 of 10. The orchestrator records the version in DECISION_LOG. Serves the P3 risk line "freeze `IMapProvider` early" | closed 2026-12-10: IMapProvider 1.0 frozen at `7f5dbe5` (DECISION_LOG 83) |
| 1a | ISimulator 1.1: measurement generator (CL-16) | 3.2, simulator side | ROLE4 Simulation / infra owner | Done when `Observation` carries two new fields: per-step odometry increments with drift, and inter-robot loop closures gated on range and on link state. Each must be drawn from its own named stream, and each robot must receive only its own measurements. `ISIMULATOR_VERSION` must be "1.1" and SOFTWARE_INTERFACES §9 and §10 must say so. A test must show that the B1 seed-1 digest is unchanged from 1.0 (the CL-16 hypothesis). If the digest changes, that is a finding to report, not to hide. The full suite must be green and doccheck 10 of 10. Serves "anchored positions move consistently under simulated loop closures" (DECISION_LOG 72) | closed 2026-12-10: ISimulator 1.1 recorded (DECISION_LOG 83); R5-38 to R5-41 open ISimulator 1.2 recorded (DECISION_LOG 92); |
| 2 | M02 C-SLAM emulator | 3.2 | ROLE3 | Done when drift and inter-robot loop closures conform to CS-1 and are reached only through IMapProvider 1.0. The CS-1 test rows must pass, plus the SCN-11 mapping part. Serves "anchored positions move consistently under simulated loop closures" | IMapProvider 1.1 at `1acc387` (DECISION_LOG 89); plan source ISimulator 1.2 with ROLE4; ROLE5 review after PASS 2026-12-10 (DECISION_LOG 94, CI run 48558856971, 101); |
| 3 | M03 Global mapping | 3.3, 3.5 | ROLE3 | Done when CS-2 fusion applies the per-submap clamp with ω^{map} = 1 until P5, with no double counting, and frontier ids are deterministic from content. The CS-2 rows must pass. Serves "M-MAPC (a) above a stated level" | waits for row 1 |
| 4 | M04 State estimation and anchoring | 3.4 | ROLE3 | Done when `derive_position` agrees with the current graph (CS-3), and when the CS-3 rows and the anchored-position test under loop closures pass. Serves "anchored positions move consistently" | waits for row 1 |
| 5 | M23 Motion | 3.6 | ROLE3 | Done when grid A* with a risk cost returns valid paths, and `accessibility` matches the planner. The path-validity tests must pass | waits for row 1 |
| 6 | M22 Allocation (CBBA) | 3.7 | ROLE2 Swarm module owner | Done when CBBA with L_b = 1, analytic bids and the RL-4 common bid shift passes the property test "random bids, connected graphs ⇒ no duplicate winners", the RL-4 rows, and regression A18 #42. The CL-17 tests must also pass (DECISION_LOG 85; [CL17_M22_CHECK](../docs/handoffs/CL17_M22_CHECK.md) §2): unit cases u1 to u12; and the integration counts (1), (2), (4), (5) on test doubles, with pass when count (2) = 0 and count (5) = 0 in every converged round. Count (3) waits for M02, M03, the M25 labels and d_f. Serves "CBBA reaches conflict-free allocations in connected tests" | PASS 2026-12-10 at `ea6c16f` (DECISION_LOG 91; CI run 48558856971, 101) |
| 7 | Baselines B2 and B3 | 3.8 | ROLE4 Simulation / infra owner (7a, brief §9); ROLE3 (7b, L_free and L_occ calibration) | Done when B2 and B3 run end to end through the same `run_episode` path as B1, on the pinned seed list, with digests stable across two runs | waits for rows 2–6 entry conditions met: R5-64 (DECISION_LOG 96), M02-2 (98); owed at row 7: R5-63 M-MAPC with and without the plan, count of CS-1 cap exits; |
| 8 | Engineering runs and the M-MAPC (a) level | 3.9, 3.10 | ROLE4, reviewed by ROLE5 | Done when B1–B3 are evaluated in engineering runs from a committed command and a stored log. The M-MAPC (a) level must be recorded in the SCN-01 fixture, and every P3 gate of TESTING_STRATEGY §7 must be green. Serves the completion condition | waits for row 7 |

ROLE5 reviews rows 2–8 independently before each closes, the same way as in P2. All five CI jobs and the t18-container job must be green on every merge.

Carried findings stay with their owners and do not block a P3 row:
- R5-1 … R5-4 stay with ROLE2.
- R5-14 stays with ROLE4.
- R5-9, R5-5 and IF-7 stay with ROLE6.

F-13 is a P4 close condition (DECISION_LOG 54).

## 2. Brief: D-8

```
Module: D-8 (IMapProvider 1.0 freeze; P3 gate, task 3.1)   Phase: P3   Owner: ROLE3 SLAM / navigation owner
Read: implementation/SOFTWARE_INTERFACES.md §1, §9, §10; mathematical_model/COLLABORATIVE_SLAM.md (CS-1, CS-2,
      CS-3, §8); implementation/MODULE_IMPLEMENTATION_PLAN.md rows M02, M03, M04, M23; code/src/swarmsim/core/stubs.py
      (StubMap, the M05 consumer); code/src/swarmsim/simulator.py (ISimulator 1.0); code/src/swarmsim/units.py
Acceptance criterion: "SLAM team interface mismatch ⇒ freeze `IMapProvider` early, jointly with the SLAM
      sub-team." (IMPLEMENTATION_ROADMAP Phase 3, Risks); "Interface versions in DECISION_LOG"
      (PHASE_READINESS D-8, done-when)
Definition of done: SOFTWARE_INTERFACES §1 is headed "IMapProvider 1.0" and gives, for every operation, the
      inputs, outputs with unit tags, pre-conditions and post-conditions; §10 records IMapProvider 1.0 and
      ISimulator 1.0 and the rule for a breaking change; a change note lists every difference from the
      current §1 table, from StubMap and from ISimulator 1.0, each with its reason; no number is invented
      (unknown parameters get a calibration method); doccheck 10 of 10
Files you may write: implementation/SOFTWARE_INTERFACES.md (§1 and §10 only);
      docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md (new)
Hand back: the frozen §1 and §10 text, the change note, and the doccheck output
Blocked by: nothing (owner decision, DECISION_LOG 69)
```

## 3. Brief: ISimulator 1.1 (row 1a)

```
Module: ISimulator 1.1, measurement generator (CL-16)   Phase: P3   Owner: ROLE4 Simulation / infra owner
Read: DECISION_LOG 71, 72; DESIGN_DECISIONS §3 CL-16; docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md §3 (I1–I5)
      and §4; mathematical_model/COLLABORATIVE_SLAM.md §9; implementation/SOFTWARE_INTERFACES.md §9, §10;
      code/src/swarmsim/simulator.py, streams.py, channel.py, robot.py, units.py
Acceptance criterion: "Anchored positions move consistently under simulated loop closures."
      (IMPLEMENTATION_ROADMAP Phase 3); this row supplies the drift and closures that criterion needs
Definition of done: Observation gains (a) a per-step odometry increment in the robot frame (Δx, Δy METRES,
      Δθ DIMENSIONLESS), ground-truth increment plus drift noise, and (b) a tuple of inter-robot loop closures
      (peer, own step, peer step, relative SE(2) measurement, covariance blocks), generated only when the
      two true positions are within the loop-closure range and the link is up at the current step; each
      from its own named StreamFactory stream; each robot receives only its own; the ground-truth tap
      stays M25-only; drift and closure parameters enter the configuration as engineering values
      (source class P, as ENG-0) with the calibration method from SOFTWARE_INTERFACES §1.4 cited,
      never as a claimed physical value; ISIMULATOR_VERSION = "1.1" with SOFTWARE_INTERFACES §9 and §10
      updated; a test pins the constant to the §10 table; a test shows the B1 seed-1 digest is unchanged
      from 1.0 (if it changes, report it as a finding with the cause, do not adjust the test); full
      suite green; doccheck 10 of 10
Files you may write: code/src/swarmsim/simulator.py; code/src/swarmsim/streams.py (stream names only);
      code/configs/engineering_v0.toml (new keys only); new test files under code/tests/unit/;
      implementation/SOFTWARE_INTERFACES.md (§9 and the ISimulator row of §10 only)
Hand back: code + tests + a change note (in the commit message), the full-suite output and the digest test output
Blocked by: nothing (DECISION_LOG 72)
```

## 4. Brief: M22 Allocation (row 6)

```
Module: M22   Phase: P3   Owner: ROLE2 Swarm module owner
Read: mathematical_model/NEGOTIATION_AND_CONSENSUS.md (CBBA section); mathematical_model/REINFORCEMENT_LEARNING.md
      (RL-4); implementation/SOFTWARE_INTERFACES.md §1 (IMapProvider 1.0) and §8 (IAllocator);
      implementation/MODULE_IMPLEMENTATION_PLAN.md row M22; implementation/TEST_PLAN.md A18 #42;
      implementation/TESTING_STRATEGY.md §7 gate P3; code/src/swarmsim/core/ (M05), units.py
Acceptance criterion: "CBBA reaches conflict-free allocations in connected tests." (IMPLEMENTATION_ROADMAP Phase 3)
Definition of done: CBBA with L_b = 1 behind IAllocator (set_tasks, set_bids, on_cbba_message,
      current_award, conflicts); analytic bids computed only from IMapProvider 1.0 outputs (no ground
      truth, E2), with the RL-4 common bid shift; Hypothesis property test "random bids, connected graphs
      ⇒ no duplicate winners"; the RL-4 common-shift test; regression A18 #42 (bids frozen within a round);
      per-component behaviour on a disconnected graph documented, and the property claimed only for
      connected graphs; every compared quantity carries F-20 unit tags; no robot is a master (hard rule 2);
      full suite green; doccheck 10 of 10. ROLE5 reviews it independently before it closes
Files you may write: code/src/swarmsim/allocation.py (new); new test files under code/tests/unit/ and
      code/tests/regression/
Hand back: code + the key tests above + a change note
Blocked by: nothing; IMapProvider 1.0 is recorded (DECISION_LOG 71). Use a test double of IMapProvider,
      not M02, which is not built yet
```

## 5. Brief: M02 C-SLAM emulator, estimator side (row 2)

```
Module: M02   Phase: P3   Owner: ROLE3 SLAM / navigation owner
Read: implementation/SOFTWARE_INTERFACES.md §1 (IMapProvider 1.0, frozen, DECISION_LOG 83) and §9 (ISimulator 1.1);
      mathematical_model/COLLABORATIVE_SLAM.md (CS-1, §9); DESIGN_DECISIONS CL-16; docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md;
      code/src/swarmsim/core/ (M05 operator form, write audit, II-1 hash); code/src/swarmsim/units.py
Acceptance criterion: "Anchored positions move consistently under simulated loop closures."
      (IMPLEMENTATION_ROADMAP Phase 3)
Definition of done: the robot-side map operator of §1 (init and update in the M05 operator form, m built
      only from M05 value types) with the pose graph: one keyframe node per s_kf steps, one odometry factor
      per keyframe interval composed from Observation.odometry (§1.1), closure factors per rules 1–6, the
      per-robot CS-1 solve (D15 minimal variant); get_pose, get_transform, graph_updates and is_healthy as
      specified; IMAPPROVIDER_VERSION = "1.2" (DECISION_LOG 95) with a test pinning it to §10; the R5-20 read audit: a test
      that fails if any robot-side module other than the map operator reads Observation.estimate position
      or heading after k = 0 (DECISION_LOG 73 (c)); the CS-1 test rows and the SCN-11 mapping part; a test
      that anchored positions move consistently after a closure; the R5-38 choice (per-step σ calibrated at
      the configured dt, or σ = k√d), stated in the change note, implemented by ROLE4 if code changes;
      every quantity F-20 tagged; no number invented; full suite green; doccheck 10 of 10.
      Documentation follow-ups in the same hand-back: NOTATION symbols (change note §7.3, §8.3),
      ROS2_INTERFACE_CONTRACTS §7.1 and §7.2 (E66 (a), R5-47), MODULE_SPECIFICATIONS M03 ω (R5-22),
      COLLABORATIVE_SLAM §9: the intra-robot closure sum is empty in 1.0 (R5-36)
Files you may write: code/src/swarmsim/cslam.py (new); new test files under code/tests/unit/ and
      code/tests/regression/; mathematical_model/NOTATION.md (new symbols only);
      implementation/ROS2_INTERFACE_CONTRACTS.md (§7.1, §7.2); architecture/MODULE_SPECIFICATIONS.md (row M03);
      mathematical_model/COLLABORATIVE_SLAM.md (§9, one sentence); docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md
Hand back: code + tests + a change note; the test commands with their real output
Blocked by: nothing (DECISION_LOG 83). M03 and M23 briefs follow; M03 waits for the R5-45 CL on d_nar
```

## 6. Brief: M23 Motion planner (row 5)

```
Module: M23   Phase: P3   Owner: ROLE3 SLAM / navigation owner
Read: implementation/SOFTWARE_INTERFACES.md §1.1 (risk layer and path risk R5-23, planner R5-19 / R5-37 (b),
      λ_path R5-33), the §1.3 accessibility row, §1.4; REINFORCEMENT_LEARNING §3; MULTI_AGENT_VERIFICATION MAV-6;
      architecture/MODULE_SPECIFICATIONS.md row M23; DECISION_LOG 48 (4-connected mover) and 99
Acceptance criterion: "Grid A* with risk cost" returns valid paths (MODULE_IMPLEMENTATION_PLAN M23, metric:
      path validity)
Definition of done: a pure planner over a cell grid that does not depend on M03.
      Inputs: the occupied mask; the three risk indicators u, r, l per cell, each in {0, 1}; the cell size ℓ
      (METRES); λ_path (DIMENSIONLESS, ≥ 0); two endpoints in F_W (METRES).
      Behaviour: exactly the §1.1 planner, namely
      - 4-connected moves; every non-occupied cell is traversable;
      - a move into c′ costs ℓ (1 + λ_path ρ(c′)), and costs are compared as N(P) + λ_path R(P);
      - A* with the Manhattan heuristic;
      - the canonical, lexicographically smallest minimum-cost path, found with a backward cost-to-go search;
      - a boundary point maps to the lower index; a = b gives length 0 and risk 0.
      Outputs: reachable, d(P), risk(P) and its three components, with the §1.3 units.
      Tests: optimality checked against brute-force search on small random grids (Hypothesis); the canonical
      path does not change when the neighbour order is permuted; the heuristic is admissible; unreachable
      goal; occupied endpoint; risk(P) in [0, 3 d(P)]; the three components sum to risk(P); mistagged units are
      rejected; the R5-20 read audit stays green.
      Wiring into CSlamMap.accessibility waits for M03 (row 3), which supplies L_W, the cell classes and the
      risk layer. Until then accessibility is not changed.
      Every quantity F-20 tagged; no number invented; full suite green; doccheck 10 of 10.
Files you may write: code/src/swarmsim/motion.py (new); code/tests/unit/test_motion*.py (new)
Hand back: code + tests + a change note; the test commands with their real output. Any wording needed in
      SOFTWARE_INTERFACES goes in the change note, not the file, because the M04 lane holds §1 this round
Blocked by: nothing (DECISION_LOG 99)
```

## 7. Brief: M04 State estimation and anchoring (row 4), with finding R5-45

```
Module: M04   Phase: P3   Owner: ROLE3 SLAM / navigation owner
Read: COLLABORATIVE_SLAM CS-3; SOFTWARE_INTERFACES §1 (derive_position, get_pose); architecture/MODULE_SPECIFICATIONS.md
      row M04 (inputs to RW-1 ΔE and FR-2 ev_2; REQ-F04, REQ-F50); MODULE_IMPLEMENTATION_PLAN row M04;
      docs/qa/P3_M02_INDEPENDENT_REVIEW_2026-12-10.md (derive_position and anchoring are already reviewed);
      docs/qa/FINDINGS_REGISTER.md row R5-45; DECISION_LOG 82 and 99
Acceptance criterion: "Anchored positions move consistently under simulated loop closures." (IMPLEMENTATION_ROADMAP Phase 3)
Definition of done:
      (a) A gap table. It lists each CS-3 test row and each M04 duty, including the local pose that RW-1 ΔE and
          FR-2 ev_2 use. For each it states where the item is met today (cslam.py derive_position, tests,
          robot.py) with the test name, or "missing".
      (b) Every missing item implemented and tested. The table names the source of the local pose. If RW-1 ΔE
          or FR-2 ev_2 still reads the P1 ground truth plus noise, it states whether E2 and the R5-20 rule
          allow that.
      (c) R5-45, settled seat to seat as a finding fix, not as a supervisor item (DECISION_LOG 99). Write the
          clarification text: scope P3 to P10, the reason (a point robot has no footprint), and the rule that
          restores d_nar in P11. Place it in SOFTWARE_INTERFACES §1.4 and in the change note. ROLE5 reviews
          it; ROLE1 records it.
      Every quantity F-20 tagged; no number invented; full suite green; doccheck 10 of 10.
Files you may write: code/src/swarmsim/cslam.py; code/tests/unit/test_cslam*.py; code/tests/unit/test_m04*.py (new);
      implementation/SOFTWARE_INTERFACES.md (§1); docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md
Hand back: the gap table, code + tests and the R5-45 text; the test commands with their real output
Blocked by: nothing (DECISION_LOG 99)
```

## 8. Brief: M03 Global mapping (row 3)

```
Module: M03   Phase: P3   Owner: ROLE3 SLAM / navigation owner
Read: SOFTWARE_INTERFACES §1.1 (observation counts R5-21, CS-2 evaluation R5-22, cell classes R5-16,
      risk layer R5-23 with CL-18), §1.2 (ω^map ≡ 1 until P5), §1.3 rows get_fused_map, get_frontiers and
      accessibility, §1.4 (L_free, L_occ, ε_free, ε_occ); COLLABORATIVE_SLAM CS-2; CL-17 (frontier centroids);
      DECISION_LOG 103
Acceptance criterion: "M-MAPC (a) above a stated level on nominal runs" (IMPLEMENTATION_ROADMAP Phase 3).
      The level is fixed at row 7 and is not part of this row
Definition of done: in cslam.py, the operations below are built behind the frozen IMapProvider 1.2 signatures,
      with no signature change.
      - Per-robot submaps hold raw inverse-sensor contributions and the counts n_j.
      - CS-2 fusion with ω^map ≡ 1 and the per-submap clamp, nearest-cell resampling (lower index on a
        boundary) and no double counting.
      - get_fused_map.
      - The four cell classes, with L_free and L_occ read from the configuration as class P values with a
        calibration method. Do not calibrate them here. Their bounds ε_free and ε_occ are class R and wait
        for the owner (DECISION_LOG 99 (e)).
      - get_frontiers, with ids deterministic from content and centroids in F_W.
      - The risk layer u, r and l. r ≡ 0 under CL-18.
      - accessibility, wired to swarmsim.motion.plan with the same λ_path.
      Tests: the CS-2 rows of TEST_PLAN; the no-double-count property; frontier-id determinism under
      permutation; accessibility equal to motion.plan on the fused grid; the R5-20 read audit green.
      Every quantity F-20 tagged; no number invented; full suite green; doccheck 10 of 10.
Files you may write: code/src/swarmsim/cslam.py; code/tests/unit/test_cslam*.py; code/tests/unit/test_m03*.py (new);
      code/configs/engineering_v0.toml (new keys only: ENG-0, class P, with a method);
      implementation/SOFTWARE_INTERFACES.md (§1); docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md
Hand back: code + tests + a change note; the test commands with their real output; the B1 content digest unchanged
Blocked by: nothing (DECISION_LOG 103)
```

## 9. Brief: B2 and B3 through `run_episode` (row 7)

Row 7 runs in two lanes in sequence, because the M03 threshold calibration needs runs from the wired stack. Lane 7a is below. Lane 7b is ROLE3's calibration of L_free and L_occ against ε_free = 0.01 and ε_occ = 0.05, by the SOFTWARE_INTERFACES §1.4 method. It is briefed when 7a hands back.

```
Row: 7a   Phase: P3   Owner: ROLE4 Simulation / infra owner
Read: experiments/BASELINE_COMPARISONS (B2, B3); CL17_M22_CHECK rules 5 and 8; SOFTWARE_INTERFACES §1 and §10;
      DECISION_LOG 104 (c), 106, 107 (a) and (b); code/src/swarmsim/run.py, baselines/, cslam.py, motion.py,
      robot.py, allocation.py
Definition of done:
      - B2 (coordinated frontier exploration, [Burgard2005]) and B3 (CBBA with hand-designed bids, M22,
        no learning, no trust, no EC) run end to end through run_episode as controller factories, the
        same path as B1. Robot side: M04 pose, M02 + M03 map (IMapProvider 1.2), M23 paths; B3 adds M22.
        No ground truth on the robot side (R5-20 read audit green).
      - Configuration entries declared, each with its source class and DECISION_LOG entry:
        - class R (107 (a)): ε_free, ε_occ, D_round, the count (3) tolerance and the schedule (k_r);
        - the map entries of 104 (c) (L_free, L_occ, L_min, L_max and the rest), with their current
          class and method.
        No new number.
      - Round step order at k_{r+1} (107 (b)):
        1. deliver and merge the round-r messages;
        2. run the convergence check and log;
        3. call set_tasks.
        One test pins this order with spacing = D_round.
      - Logged per run:
        - CS-1 cap exits (a count);
        - map-channel bytes per step (R5-99);
        - M-MAPC with and without the deployment plan (R5-63). One pair of runs is enough here.
      - Pinned seed list. The content digests of B2 and B3 are identical across two runs. The B1 digest
        is unchanged.
      - Full suite green, with the container no-skip rule respected; doccheck 10 of 10.
Not in this row:
      - the M-MAPC (a) level and the count (3) evaluation (row 8);
      - the d_f calibration (ROLE2);
      - any change to cslam.py, motion.py or allocation.py. Report it as a finding to the owning seat.
Files you may write: code/src/swarmsim/run.py; code/src/swarmsim/baselines/ (new files for B2 and B3);
      code/src/swarmsim/config.py; code/configs/engineering_v0.toml; code/tests/ (new files);
      architecture/ERROR_CONFIG_LOGGING.md (§3 and §4 entries); a change note in docs/handoffs/
Hand back: the commits; the test commands with their real output; the two digests per baseline; the
      logged counts; a list of every departure
Never: git commit --amend, rebase or reset
Blocked by: nothing (DECISION_LOG 107)
```

Row 7a closed (DECISION_LOG 108).

## 10. Brief: row 7b, diagnosis of B2/B3, then L_free and L_occ calibration

```
Row: 7b   Phase: P3   Owner: ROLE3 SLAM / navigation owner
Read: DECISION_LOG 107 (a), 108 (c); row 7a review (docs/qa/P3_ROW7A_INDEPENDENT_REVIEW_2026-12-10.md)
      R5-107, R5-108, R5-114; docs/handoffs/ROW7A_B2_B3_CHANGE_NOTE.md; SOFTWARE_INTERFACES §1.4 (method)
Part 1, diagnosis (R5-108). On the pinned seeds, separate the causes of B2/B3 coverage 0.17–0.57 and
      final pose errors up to 4.67 m. Vary one factor at a time, in scratch runs or tests, not in shipped
      defaults:
      - M02 odometry drift (zero drift against ENG-0);
      - rigid submaps;
      - the stall rule (on or off, R5-107).
      Report each factor's effect on M-COV, M-MAPC (a) and pose error. Any fix in cslam.py is yours; any fix
      in baselines/ or run.py is reported as a finding for ROLE4.
Part 2, calibration. Calibrate L_free and L_occ by the §1.4 method against ε_free = 0.01 and
      ε_occ = 0.05, on training-seed runs, with ground truth used offline only. Use the pose regime that
      Part 1 shows is representative, and state it. Report the Clopper–Pearson bounds and n.
      Correct the "B1's rule" claim (R5-114).
Files you may write: code/src/swarmsim/cslam.py; code/tests/ (new files); code/configs/engineering_v0.toml
      (the L_free and L_occ values, with class and method only); a change note in docs/handoffs/
Hand back: commits; commands with real output; a factor table for Part 1; the calibrated values with
      n and bounds; departures
Never: git commit --amend, rebase or reset
Blocked by: nothing (DECISION_LOG 108)
```

