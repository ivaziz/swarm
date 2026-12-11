# STATE

Updated: 2026-12-11 by ORCHESTRATOR   |   Phase: P3
Commit: the commit that carries this file (`git log -1 --format=%h -- STATE.md`); parent c523758

## Seats

| Seat | Status | Holding |
|---|---|---|
| ROLE1 Orchestrator | working | rows 7 and 8 recorded (DECISION_LOG 110, 111); waiting on a CI read |
| ROLE2 Swarm module owner | idle | queued: R5-1..R5-4 |
| ROLE3 SLAM / navigation owner | done | R5-125 option A `3921eb6`; queued: R5-137 (Low), R5-141 note pointers |
| ROLE4 Simulation / infra owner | done | CAL-MAPC-1 `d68e50a`; queued: R5-142 (Minor), R5-144, R5-143 wording, R5-141 ERROR_CONFIG_LOGGING line 126 |
| ROLE5 Independent reviewer | done | CAL-MAPC-1 PASS `c523758`; queued: R5-135 re-check |
| ROLE6 Findings owner | done | register `87e485e`; queued: R5-137..R5-145, missing R5-80..R5-102 |
| ROLE7 Experiments / statistics | idle | not needed until P10 |
| ROLE8 ROS 2 / Gazebo | idle | not needed until P11 |
| ROLE9 Research / citations | idle | not needed until P10 |

## In flight

| Lane | Module | Owner | Hand-back due |
|---|---|---|---|
| none | | | |

## Last completed handoff

From: ROLE5_INDEPENDENT_REVIEWER   To: ROLE1_ORCHESTRATOR   Artifact: c523758 (CAL-MAPC-1 review PASS)   Date: 2026-12-11

## Next action

ROLE4: fix R5-142 (one tested `scn01_mapc_pass` rule), R5-144 and R5-141 line 126, then ROLE5 re-check, then rows 7 and 8 close on a green CI run.

## Blocked

| What | Owner | Since | Unblocks when |
|---|---|---|---|
| CI reads: `gh` fails TLS in the sandbox | project owner | 2026-12-09 | every CI result needs an owner paste until the sandbox can reach api.github.com |

## Open decisions for the owner

| Decision | Blocks | Raised |
|---|---|---|
| Class R set (ε_free, ε_occ, D_round, count (3) tolerance, k_r): team-proposed, adopted provisionally, not owner-approved (DECISION_LOG 110 (a)) | finality of every result that rests on them | 2026-12-11 |
| Comparison route: P3 M-MAPC (a) gate judged at zero drift, ENG-0 reported beside it (111 (c)) | P3 close | 2026-12-11 |
| T1-3: option A is provisional, orchestrator-recommended, not read by the owner (DECISION_LOG 110 (c)); options in reports/T1_3_OWNER_OPTIONS.md | P4 results (A may be configured, flagged unconfirmed) | open since Phase 0 |
| T1-4, cost ratios and decoy budget | P8 | open since Phase 0 |
| CI dev job now on macos-15-intel: arm64 not covered by CI. Keep it, or restore an arm64 job | nothing yet | 2026-12-09 |

## Pointer

Authoritative files: PHASE-STATUS.md (state, with the command and its output), docs/qa/FINDINGS_REGISTER.md (findings), DECISION_LOG.md (decisions), PROJECT_STATUS.md (phase state). This file carries no evidence of its own.
