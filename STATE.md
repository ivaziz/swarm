# STATE

Updated: 2026-12-09 23:30 by SIMULATION / INFRA OWNER   |   Phase: P2
Commit: the commit that carries this file (`git log -1 --format=%h -- STATE.md`); parent c04ea83

## Seats

| Seat | Status | Holding |
|---|---|---|
| ROLE1 Orchestrator | done | DECISION_LOG 63 (T-18 container run moves to CI); t18-container job briefed to ROLE4 |
| ROLE2 Swarm module owner | idle | R5-1..R5-4 (Minor/Low), queued |
| ROLE3 SLAM / navigation owner | idle | - (cannot start until D-8 clears) |
| ROLE4 Simulation / infra owner | done | CI job t18-container written in ci.yml (DECISION_LOG 63), awaiting ROLE5 review |
| ROLE5 Independent reviewer | done | CL-15 and R5-6 verified at cd6c7a1: R5-6, R5-8, CL-15 PASS; F-15 with IF-5 PASS except T-18 container re-run and CI (OPEN, owner); R5-9 (Low) raised |
| ROLE6 Findings owner | idle | queued: R5-9 (§5.3 first bullet), R5-5, IF-7 |
| ROLE7 Experiments / statistics | idle | not needed until P10 |
| ROLE8 ROS 2 / Gazebo | idle | not needed until P11 |
| ROLE9 Research / citations | idle | not needed until P10 |

## In flight

| Lane | Module | Owner | Hand-back due |
|---|---|---|---|
| Findings | F-15 (Critical) with IF-5 at cd6c7a1, ROLE5 PASS outside the container; R5-6 verified | ROLE1 (verdict) | after the t18-container job and CI |
| Infra | CI job t18-container | ROLE5 review | not set |
| Findings | IF-8, ROLE5 PASS, waiting for CI on a commit containing b24a439 | ROLE1 (verdict) | next owner CI report |

## Last completed handoff

From: ROLE4_SIMULATION_INFRA_OWNER   To: ROLE1_ORCHESTRATOR   Artifact: .github/workflows/ci.yml job t18-container   Date: 2026-12-09

## Next action

ROLE5_INDEPENDENT_REVIEWER: review the t18-container job in .github/workflows/ci.yml against DECISION_LOG 63 before the owner pushes.

## Blocked

| What | Owner | Since | Unblocks when |
|---|---|---|---|
| F-15 container re-run of T-18: the sandbox denies the docker socket, and the owner's Docker Desktop gives nproc = 1 | ROLE4 | 2026-12-09 | moved into CI as job t18-container (DECISION_LOG 63); unblocks when that job runs green on a pushed commit |
| D-8, freeze IMapProvider with the SLAM lane | ROLE1, agreed with ROLE3 | 2026-12-07 | the interface version is agreed and recorded. Needed before the P2 and P3 lanes split; P3 has zero slack |
| F-20 CI evidence: `gh` cannot reach the GitHub API from the sandbox | project owner | 2026-12-09 | closed 2026-12-09: owner reported five of five green on a6142ae (DECISION_LOG 57). `gh` still fails TLS in the sandbox, so later CI reads also need the owner |
| F-13 cannot close in P2: reward (M06) and discount (M09) are built in P4 | project owner | 2026-12-09 | closed 2026-12-09: rescoped to the P4 close conditions (DECISION_LOG 54) |

## Open decisions for the owner

| Decision | Blocks | Raised |
|---|---|---|
| T1-3, reward ordering | P4 | open since Phase 0 |
| T1-4, cost ratios and decoy budget | P8 | open since Phase 0 |
| IF-8 severity (fixed in code, ROLE5 PASS; register says not rated) | nothing | 2026-12-09 |
| CI dev job now on macos-15-intel: arm64 not covered by CI. Keep it, or restore an arm64 job | nothing yet | 2026-12-09 |

## Pointer

Authoritative files: PHASE-STATUS.md (state, with the command and its output), docs/qa/FINDINGS_REGISTER.md (findings), DECISION_LOG.md (decisions), PROJECT_STATUS.md (phase state). This file carries no evidence of its own.
