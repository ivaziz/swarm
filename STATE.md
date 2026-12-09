# STATE

Updated: 2026-12-09 18:00 by ORCHESTRATOR   |   Phase: P2
Commit: the commit that carries this file (`git log -1 --format=%h -- STATE.md`); parent f88df65

## Seats

| Seat | Status | Holding |
|---|---|---|
| ROLE1 Orchestrator | done | F-20 closed (DECISION_LOG 57), M05 handed out |
| ROLE2 Swarm module owner | done | M05 handed back to ROLE1 for review (code/src/swarmsim/core/) |
| ROLE3 SLAM / navigation owner | idle | - (cannot start until D-8 clears) |
| ROLE4 Simulation / infra owner | idle | - |
| ROLE5 Independent reviewer | done | F-20: T-33 PASS at a6142ae |
| ROLE6 Findings owner | idle | mark F-20 closed in the register, then F-15 with IF-5, then IF-7 |
| ROLE7 Experiments / statistics | idle | not needed until P10 |
| ROLE8 ROS 2 / Gazebo | idle | not needed until P11 |
| ROLE9 Research / citations | idle | not needed until P10 |

## In flight

| Lane | Module | Owner | Hand-back due |
|---|---|---|---|
| Swarm | M05, brief in implementation/P2_BRIEFS.md §3 | ROLE2 | not set |

## Last completed handoff

From: ROLE5_INDEPENDENT_REVIEWER   To: ROLE1_ORCHESTRATOR   Artifact: F-20 T-33 re-run at a6142ae, commit f88df65   Date: 2026-12-09

## Next action

ROLE2_SWARM_MODULE_OWNER: build M05 to the brief in implementation/P2_BRIEFS.md §3 and hand back code, key tests and a change note.

## Blocked

| What | Owner | Since | Unblocks when |
|---|---|---|---|
| D-8, freeze IMapProvider with the SLAM lane | ROLE1, agreed with ROLE3 | 2026-12-07 | the interface version is agreed and recorded. Needed before the P2 and P3 lanes split; P3 has zero slack |
| F-20 CI evidence: `gh` cannot reach the GitHub API from the sandbox | project owner | 2026-12-09 | closed 2026-12-09: owner reported five of five green on a6142ae (DECISION_LOG 57). `gh` still fails TLS in the sandbox, so later CI reads also need the owner |
| F-13 cannot close in P2: reward (M06) and discount (M09) are built in P4 | project owner | 2026-12-09 | closed 2026-12-09: rescoped to the P4 close conditions (DECISION_LOG 54) |

## Open decisions for the owner

| Decision | Blocks | Raised |
|---|---|---|
| T1-3, reward ordering | P4 | open since Phase 0 |
| T1-4, cost ratios and decoy budget | P8 | open since Phase 0 |
| CI dev job now on macos-15-intel: arm64 not covered by CI. Keep it, or restore an arm64 job | nothing yet | 2026-12-09 |

## Pointer

Authoritative files: PHASE-STATUS.md (state, with the command and its output), docs/qa/FINDINGS_REGISTER.md (findings), DECISION_LOG.md (decisions), PROJECT_STATUS.md (phase state). This file carries no evidence of its own.
