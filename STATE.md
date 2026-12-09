# STATE

Updated: 2026-12-09 15:55 by FINDINGS OWNER   |   Phase: P2
Commit: the commit that carries this file (`git log -1 --format=%h -- STATE.md`); parent 38d3b38

## Seats

| Seat | Status | Holding |
|---|---|---|
| ROLE1 Orchestrator | done | P2 ownership table and briefs, implementation/P2_BRIEFS.md |
| ROLE2 Swarm module owner | idle | M05 brief issued, starts after F-20 |
| ROLE3 SLAM / navigation owner | idle | - (cannot start until D-8 clears) |
| ROLE4 Simulation / infra owner | idle | - |
| ROLE5 Independent reviewer | idle | F-20 re-run of T-33 due |
| ROLE6 Findings owner | done | F-20 fixed in code, code/src/swarmsim/units.py |
| ROLE7 Experiments / statistics | idle | not needed until P10 |
| ROLE8 ROS 2 / Gazebo | idle | not needed until P11 |
| ROLE9 Research / citations | idle | not needed until P10 |

## In flight

| Lane | Module | Owner | Hand-back due |
|---|---|---|---|
| Findings | F-20 (Critical), fixed in code, independent re-run of T-33 and CI pending | ROLE5 | not set |
| Swarm | M05, brief in implementation/P2_BRIEFS.md §3 | ROLE2 | after F-20 closes |

## Last completed handoff

From: ROLE6_FINDINGS_OWNER   To: ROLE5_INDEPENDENT_REVIEWER   Artifact: code/tests/unit/test_units.py (T-33), docs/qa/FINDINGS_REGISTER.md row F-20   Date: 2026-12-09

## Next action

ROLE5_INDEPENDENT_REVIEWER: re-run T-33 (code/tests/unit/test_units.py) against swarmsim.units and give PASS or FAIL for F-20.

## Blocked

| What | Owner | Since | Unblocks when |
|---|---|---|---|
| D-8, freeze IMapProvider with the SLAM lane | ROLE1, agreed with ROLE3 | 2026-12-07 | the interface version is agreed and recorded. Needed before the P2 and P3 lanes split; P3 has zero slack |
| F-13 cannot close in P2: reward (M06) and discount (M09) are built in P4 | project owner | 2026-12-09 | closed 2026-12-09: rescoped to the P4 close conditions (DECISION_LOG 54) |

## Open decisions for the owner

| Decision | Blocks | Raised |
|---|---|---|
| T1-3, reward ordering | P4 | open since Phase 0 |
| T1-4, cost ratios and decoy budget | P8 | open since Phase 0 |

## Pointer

Authoritative files: PHASE-STATUS.md (state, with the command and its output), docs/qa/FINDINGS_REGISTER.md (findings), DECISION_LOG.md (decisions), PROJECT_STATUS.md (phase state). This file carries no evidence of its own.
