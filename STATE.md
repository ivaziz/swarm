# STATE

Updated: 2026-12-10 by ROLE4 SIMULATION / INFRA OWNER   |   Phase: P3
Commit: the commit that carries this file (`git log -1 --format=%h -- STATE.md`); parent 8baf4f8

## Seats

| Seat | Status | Holding |
|---|---|---|
| ROLE1 Orchestrator | working | P3 integration; briefs for M02–M04, M23 after row 1a |
| ROLE2 Swarm module owner | working | M22 changes for CL-17 (DECISION_LOG 85); R5-1..R5-4 queued |
| ROLE3 SLAM / navigation owner | blocked | M02 at 0e674e8: IMapProvider 1.1 deployment_plan after ROLE2 commits (DECISION_LOG 86) |
| ROLE4 Simulation / infra owner | done | R5-38 (b) odometry and `scenario.slam.lc_kernel` handed back; §9 wording with ROLE1; R5-13 owner |
| ROLE5 Independent reviewer | done | CL-17 review PASS (2f48742); next: M02, M22 |
| ROLE6 Findings owner | done | register closed F-15, IF-5, IF-8, R5-6, R5-8, R5-15 (7589409); R5-16..R5-30 added (6acad02); R5-42..R5-50 added (d1eee5a); next: close the D-8 rows fixed under DECISION_LOG 83; queued R5-9, R5-5, IF-7 |
| ROLE7 Experiments / statistics | idle | not needed until P10 |
| ROLE8 ROS 2 / Gazebo | idle | not needed until P11 |
| ROLE9 Research / citations | idle | not needed until P10 |

## In flight

| Lane | Module | Owner | Hand-back due |
|---|---|---|---|
| A | M02: IMapProvider 1.1 (row 2) | ROLE3 | after ROLE2 commits |
| A | R5-38 odometry (row 1a) | ROLE4 | returned; ROLE1 applies the §9 wording |
| C | M22 changes for CL-17 (row 6) | ROLE2 | on return; then ROLE5 reviews M22 |

## Last completed handoff

From: ROLE3_SLAM_NAVIGATION_OWNER   To: ROLE1_ORCHESTRATOR   Artifact: M02, commit 0e674e8 (blocked)   Date: 2026-12-10

## Next action

ROLE3_SLAM_NAVIGATION_OWNER: hand back M02 (implementation/P3_BRIEFS.md §5).

## Blocked

| What | Owner | Since | Unblocks when |
|---|---|---|---|
| M03 brief | ROLE1 | 2026-12-10 | the R5-45 CL on d_nar is drafted; ε_free, ε_occ from the owner for calibration |
| CI reads: `gh` fails TLS in the sandbox | project owner | 2026-12-09 | every CI result needs an owner paste until the sandbox can reach api.github.com |

## Open decisions for the owner

| Decision | Blocks | Raised |
|---|---|---|
| CL-16, CL-17 (supervisor confirms) | nothing yet | 2026-12-10 |
| T1-3, reward ordering, plus the V3 contested pair: options in reports/T1_3_OWNER_OPTIONS.md | P4 | open since Phase 0 |
| T1-4, cost ratios and decoy budget | P8 | open since Phase 0 |
| IF-8 severity (closed; register says not rated) | nothing | 2026-12-09 |
| Class R requirements with no value: ε_free, ε_occ (M03 calibration); D_round, count (3) tolerance, round schedule k_r (M22 evaluation) | M03, M22 evaluation | 2026-12-10 |
| CI dev job now on macos-15-intel: arm64 not covered by CI. Keep it, or restore an arm64 job | nothing yet | 2026-12-09 |

## Pointer

Authoritative files: PHASE-STATUS.md (state, with the command and its output), docs/qa/FINDINGS_REGISTER.md (findings), DECISION_LOG.md (decisions), PROJECT_STATUS.md (phase state). This file carries no evidence of its own.
