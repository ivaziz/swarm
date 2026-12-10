# STATE

Updated: 2026-12-10 by ORCHESTRATOR   |   Phase: P3
Commit: the commit that carries this file (`git log -1 --format=%h -- STATE.md`); parent cd36402

## Seats

| Seat | Status | Holding |
|---|---|---|
| ROLE1 Orchestrator | working | P3 integration; briefs for M02–M04, M23 after row 1a |
| ROLE2 Swarm module owner | done | M22 PASS locally (DECISION_LOG 91); queued: M05 audit misses in-place writes (92), R5-1..R5-4 |
| ROLE3 SLAM / navigation owner | working | IMapProvider 1.2 version bump (DECISION_LOG 95); round cd36402 done |
| ROLE4 Simulation / infra owner | done | ISimulator 1.2 at 1ea3731 (DECISION_LOG 90); R4-1; R5-13 owner |
| ROLE5 Independent reviewer | working | review of cd36402: sparse solve, converged flag, plan audit (DECISION_LOG 95) |
| ROLE6 Findings owner | done | register 8d0ddff; R5-63 kept open for the row 7 M-MAPC measurement (accepted); queued R5-9, R5-5, IF-7 |
| ROLE7 Experiments / statistics | idle | not needed until P10 |
| ROLE8 ROS 2 / Gazebo | idle | not needed until P11 |
| ROLE9 Research / citations | idle | not needed until P10 |

## In flight

| Lane | Module | Owner | Hand-back due |
|---|---|---|---|
| A | M02 cd36402 review (rows 2, 7 entry) | ROLE5 | on return |
| A2 | IMapProvider 1.2 bump | ROLE3 | on return |

## Last completed handoff

From: ROLE3_SLAM_NAVIGATION_OWNER   To: ROLE1_ORCHESTRATOR   Artifact: R5-64 sparse solve + R5-68..R5-71, commit cd36402   Date: 2026-12-10

## Next action

PROJECT_OWNER: authorise the push so CI runs on P3 (rows 2 and 6 close only on CI); then ROLE3 R5-64 and ROLE6 register round.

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
