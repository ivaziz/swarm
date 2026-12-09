# Phase 3: Module Ownership and Task Briefs

Written by the Orchestrator on 2026-12-10 ([DECISION_LOG](../DECISION_LOG.md) entries 69 and 70). Each definition of done was written before its work started. The rows record the current state, not evidence. Evidence goes into [PHASE-STATUS](../PHASE-STATUS.md) when a row returns.

**Phase acceptance criterion** (IMPLEMENTATION_ROADMAP Phase 3, verbatim): "M-MAPC (a) above a stated level on nominal runs. CBBA reaches conflict-free allocations in connected tests. Anchored positions move consistently under simulated loop closures."

**Completion condition:** "B1–B3 evaluated in engineering runs (not the protocol pilots P-1…P-6)."

The stated M-MAPC (a) level is fixed from the P1 B1 runs before the P3 gate, and it is written into the SCN-01 fixture (PHASE_READINESS, P3).

## 1. Ownership table

| # | Module or row | Tasks (PHASE_READINESS P3) | Owner role | Definition of done | Status |
|---|---|---|---|---|---|
| 1 | D-8: IMapProvider 1.0 freeze (gate) | 3.1 | ROLE3 SLAM / navigation owner | Done when SOFTWARE_INTERFACES §1 states IMapProvider 1.0 with each operation's inputs, outputs, units (F-20 tags), pre-conditions and post-conditions, and §10 records the version. The change note must list every difference from the M05 `StubMap` and from ISimulator 1.0. doccheck must be 10 of 10. The orchestrator records the version in DECISION_LOG. Serves the P3 risk line "freeze `IMapProvider` early" | dispatched 2026-12-10 |
| 2 | M02 C-SLAM emulator | 3.2 | ROLE3 | Done when drift and inter-robot loop closures conform to CS-1 and are reached only through IMapProvider 1.0. The CS-1 test rows must pass, plus the SCN-11 mapping part. Serves "anchored positions move consistently under simulated loop closures" | waits for row 1 |
| 3 | M03 Global mapping | 3.3, 3.5 | ROLE3 | Done when CS-2 fusion applies the per-submap clamp with ω^{map} = 1 until P5, with no double counting, and frontier ids are deterministic from content. The CS-2 rows must pass. Serves "M-MAPC (a) above a stated level" | waits for row 1 |
| 4 | M04 State estimation and anchoring | 3.4 | ROLE3 | Done when `derive_position` agrees with the current graph (CS-3), and when the CS-3 rows and the anchored-position test under loop closures pass. Serves "anchored positions move consistently" | waits for row 1 |
| 5 | M23 Motion | 3.6 | ROLE3 | Done when grid A* with a risk cost returns valid paths, and `accessibility` matches the planner. The path-validity tests must pass | waits for row 1 |
| 6 | M22 Allocation (CBBA) | 3.7 | ROLE2 Swarm module owner | Done when CBBA with L_b = 1, analytic bids and the RL-4 common bid shift passes the property test "random bids, connected graphs ⇒ no duplicate winners", the RL-4 rows, and regression A18 #42. Serves "CBBA reaches conflict-free allocations in connected tests" | waits for row 1 |
| 7 | Baselines B2 and B3 | 3.8 | ROLE4 Simulation / infra owner | Done when B2 and B3 run end to end through the same `run_episode` path as B1, on the pinned seed list, with digests stable across two runs | waits for rows 2–6 |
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
