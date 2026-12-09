# STATE

Updated: 2026-12-09 21:00 by ORCHESTRATOR   |   Phase: P2
Commit: the commit that carries this file (`git log -1 --format=%h -- STATE.md`); parent 8cb5196

## Seats

| Seat | Status | Holding |
|---|---|---|
| ROLE1 Orchestrator | blocked | F-15: owner decision on R5-6, container T-18 and CI pending |
| ROLE2 Swarm module owner | idle | R5-1..R5-4 (Minor/Low), queued |
| ROLE3 SLAM / navigation owner | idle | - (cannot start until D-8 clears) |
| ROLE4 Simulation / infra owner | idle | - |
| ROLE5 Independent reviewer | done | F-15 with IF-5 PASS at 4f3c0f7 except T-18 container re-run and CI (OPEN, owner); R5-5..R5-8 raised |
| ROLE6 Findings owner | done | F-15 with IF-5 fixed in code, handed to ROLE1 (ROLE5 T-18 container re-run and CI pending; CL-15 proposed); then IF-7 |
| ROLE7 Experiments / statistics | idle | not needed until P10 |
| ROLE8 ROS 2 / Gazebo | idle | not needed until P11 |
| ROLE9 Research / citations | idle | not needed until P10 |

## In flight

| Lane | Module | Owner | Hand-back due |
|---|---|---|---|
| Findings | F-15 (Critical) with IF-5 at 4f3c0f7, ROLE5 PASS on the Mac; R5-6 (Major) open | ROLE1 (verdict) | after R5-6 decision, container run and CI |
| Findings | IF-8, ROLE5 PASS, waiting for CI on a commit containing b24a439 | ROLE1 (verdict) | next owner CI report |

## Last completed handoff

From: ROLE5_INDEPENDENT_REVIEWER   To: ROLE1_ORCHESTRATOR   Artifact: docs/qa/P2_F15_INDEPENDENT_REVIEW_2026-12-09.md, commit 8cb5196   Date: 2026-12-09

## Next action

Project owner: decide R5-6 (how the host-dependent BLAS fields enter the run digest), then ROLE1 records CL-15 and briefs ROLE6.

## Blocked

| What | Owner | Since | Unblocks when |
|---|---|---|---|
| F-15 container re-run of T-18: the sandbox denies the docker socket | project owner | 2026-12-09 | the owner runs the six commands in docs/qa/P2_F15_INDEPENDENT_REVIEW_2026-12-09.md and pastes the output |
| D-8, freeze IMapProvider with the SLAM lane | ROLE1, agreed with ROLE3 | 2026-12-07 | the interface version is agreed and recorded. Needed before the P2 and P3 lanes split; P3 has zero slack |
| F-20 CI evidence: `gh` cannot reach the GitHub API from the sandbox | project owner | 2026-12-09 | closed 2026-12-09: owner reported five of five green on a6142ae (DECISION_LOG 57). `gh` still fails TLS in the sandbox, so later CI reads also need the owner |
| F-13 cannot close in P2: reward (M06) and discount (M09) are built in P4 | project owner | 2026-12-09 | closed 2026-12-09: rescoped to the P4 close conditions (DECISION_LOG 54) |

## Open decisions for the owner

| Decision | Blocks | Raised |
|---|---|---|
| T1-3, reward ordering | P4 | open since Phase 0 |
| T1-4, cost ratios and decoy budget | P8 | open since Phase 0 |
| R5-6 (Major): digest depends on host BLAS `filepath` and `architecture`; breaks ENVIRONMENT_PLAN §5.4 across runner CPUs. Settled together with CL-15 | F-15 close | 2026-12-09 |
| IF-8 severity (fixed in code, ROLE5 PASS; register says not rated) | nothing | 2026-12-09 |
| CI dev job now on macos-15-intel: arm64 not covered by CI. Keep it, or restore an arm64 job | nothing yet | 2026-12-09 |

## Pointer

Authoritative files: PHASE-STATUS.md (state, with the command and its output), docs/qa/FINDINGS_REGISTER.md (findings), DECISION_LOG.md (decisions), PROJECT_STATUS.md (phase state). This file carries no evidence of its own.
