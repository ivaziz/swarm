# Phase P3 Close Report - Navigation, C-SLAM Emulator and CBBA

Phase: P3 | Gate: "B1–B3 pilots; CBBA conflict-freedom property" (PROJECT_ROADMAP.md §1)
Window: 2026-12-10 to 2026-12-11 | Commits: `d1bcb2c`..`98f703a` (139 commits), plus the commit that carries this report
CI: run **48805879489** on **`98f703a`**: all six jobs passed. Job times: doc 10 s, security 10 s, ros-floor 53 s, reference-platform (main) 5 min 47 s, t18-container 7 min 33 s, dev 24 min 40 s. **Owner-reported:** the session sandbox cannot read GitHub Actions (§9).
Seats active: ROLE1 Orchestrator, ROLE2 Swarm module owner, ROLE3 SLAM / navigation owner, ROLE4 Simulation / infra owner, ROLE5 Independent reviewer, ROLE6 Findings owner
Status: COMPLETE WITH CARRIED ITEMS (DECISION_LOG 115)

**Scope of the CI run.** Run 48805879489 covers every code, configuration and record commit of the phase up to `98f703a`. The commit that carries this report changes only Markdown: this report, the PHASE-STATUS COMPLETE row, PROJECT_STATUS, STATE, DECISION_LOG 115 and the two progress logs. It is not covered by that run. The earlier run 48788333133 (`2aaa958`) does not include `49edb70` or anything after it, so it is not cited as the close evidence.

**Orchestrator re-run on the same head.** On a clean `git archive 98f703a` export: `685 passed, 1 skipped in 485.71s`; doccheck 10 of 10 PASS lines.

## 1. What the phase promised

| ID | Criterion (verbatim) | Source |
|---|---|---|
| A1 | "M-MAPC (a) above a stated level on nominal runs." | IMPLEMENTATION_ROADMAP Phase 3, acceptance criteria |
| A2 | "CBBA reaches conflict-free allocations in connected tests." | IMPLEMENTATION_ROADMAP Phase 3, acceptance criteria |
| A3 | "Anchored positions move consistently under simulated loop closures." | IMPLEMENTATION_ROADMAP Phase 3, acceptance criteria |
| C1 | "B1–B3 evaluated in engineering runs (not the protocol pilots P-1…P-6)." | IMPLEMENTATION_ROADMAP Phase 3, completion condition |
| D1 | "mapping + navigation + allocation; baselines B2 and B3 runnable." | IMPLEMENTATION_ROADMAP Phase 3, deliverables |
| G1 | "the 'stated level' of M-MAPC (a) is fixed before the P3 gate from the B1 runs of P1 and written into the scenario fixture of SCN-01" | PHASE_READINESS P3, acceptance (added) |

## 2. What shipped, against those criteria

| ID | Verdict | Evidence |
|---|---|---|
| A1 | PASS, judged at zero drift, **with the ENG-0 limitation below** | `code/results/ROW8-MAPC-LEVEL.log` (committed command `python -m tests.validation.row8_mapc_level`; ROLE5 reproduced it byte for byte, SHA-256 `e2ad6be3…dcf83`). B2 and B3 score 1.000 on seeds 1, 2, 3 at zero drift, against the level 0.9922524744841691 (DECISION_LOG 111, 112, 113 (a)) |
| A2 | PASS | M22 row 6: property test "random bids, connected graphs ⇒ no duplicate winners", the RL-4 rows, A18 #42 and CL-17 u1–u12 (DECISION_LOG 91, 101); green in run 48805879489 |
| A3 | PASS | M04 row 4: the CS-3 rows and the anchored-position test under loop closures (DECISION_LOG 104); green in run 48805879489 |
| C1 | PASS | B1, B2 and B3 evaluated from the committed command and stored log of A1 (row 8, DECISION_LOG 112) |
| D1 | PASS | M02, M03, M04, M22, M23 rows PASS (DECISION_LOG 94, 101, 104, 106); B2 and B3 run end to end through `run_episode` (row 7, DECISION_LOG 108, 112) |
| G1 | PASS | `scenario.eval.mapc_a_level` in `code/configs/scenarios/SCN-01.toml`, procedure CAL-MAPC-1@train, from a selection of P1-code B1 runs (`train`/0, seeds 1–3), reproduced at the P1 commit `1e32ad1` (DECISION_LOG 111 (b)); review PASS `c523758`, re-check `79d1113` |

### 2.1 The comparison route, and the limitation it carries

**Route (owner decision, final, DECISION_LOG 113 (a)).** The P3 M-MAPC (a) gate is judged in the zero-drift M02 regime. That is the regime in which B1's 0.05 m pose estimate is comparable with the M04/M02 pose of B2 and B3.

**Limitation [explicit, not a footnote].** At the ENG-0 odometry drift rates, B2 and B3 **fail** the same level on every pinned seed:

| Baseline | Regime | M-MAPC (a), seeds 1 / 2 / 3 | Against 0.99225 |
|---|---|---|---|
| B2 | zero drift | 1.000 / 1.000 / 1.000 | above |
| B3 | zero drift | 1.000 / 1.000 / 1.000 | above |
| B2 | ENG-0 drift | 0.798 / 0.727 / 0.805 | **below, every seed** |
| B3 | ENG-0 drift | 0.683 / 0.855 / 0.600 | **below, every seed** |

What this means:
- The P3 pass on A1 is a pass of the mapping stack when the pose is good. It is not a pass under realistic odometry drift.
- The row 7b diagnosis attributes the shortfall to pose error, not to the mapping rules [HYPOTHESIS, 3 seeds × 2 baselines]:
  - zero drift alone restores B2 and B3 to M-COV 0.987 to 1.000;
  - ROLE5 measured that cells left unclassed are not the cause (P3_MMAPC_LEVEL_REVIEW item 2).
- The ENG-0 rates are placeholders. They are calibrated from the platform specification, and then in Gazebo in P11. Until that calibration is done, the gap from 0.600–0.855 up to 0.99225 is an open result (Q-P3-DRIFT in OPEN_RESEARCH_QUESTIONS).
- Every later report of this gate carries these two rows beside the verdict.

## 3. What went wrong

**Findings.** P3 raised 133 independent-review findings, R5-16 to R5-148, all from ROLE5. The count is from `docs/qa/FINDINGS_REGISTER.md` at `98f703a`:

| Severity | Total | Closed | Open, carried to P4 |
|---|---|---|---|
| Critical | 0 | 0 | 0 |
| Major | 9 | 9 | 0 |
| Minor | 50 | 39 | 11 |
| Low | 74 | 33 | 41 |
| **Total** | **133** | **81** | **52** |

- No Critical finding was raised. All 9 Major findings are closed.
- The 52 open findings are all Minor or Low. Each moves to P4 with the owner named in its register row (§7).
- **Register discrepancy, reported rather than corrected after the CI head.** The register still shows two of the 52 as open:
  - R5-45, which DECISION_LOG 103 and 107 (d) record as closed through CL-18;
  - R5-63, whose measurement DECISION_LOG 111 (a) records as done: 0.6956 with and without the plan.

  The true open count is therefore at most 50. ROLE6 corrects both rows at the start of P4. The figure 52 is kept here because it is what the register says.

**Other things that went wrong.**
- **D-8, the `IMapProvider` freeze, failed review twice before it passed.** The closure in entry 71 was reversed in 73. The freeze passed at the third review (82, 83).
- **M02 blocked on `get_transform`.** The operation was undefined for a peer whose graph had not arrived (86). IMapProvider went to 1.1 (89) and then to 1.2 (95, 96).
- **The first P3 CI run was red:** run 48555078512 on `0410a36` (100).
- **CL-18 failed review on R5-86** before it passed (102, 103).
- **Two measured bases were withdrawn:**
  - The basis for D_round was withdrawn on the ENG-0 channel (108 (a)). The CL-17 rule 8 convergence criterion was then amended (109).
- **The first L_occ calibration was superseded:**
  - The first value, 0.05, made M03 act as the sign rule on observed cells (R5-125).
  - The §1.4 margin condition (option A) moved L_occ back to 0.85 (111).
- **DECISION_LOG 107 misstated the owner's position twice.** It typed the class R values as owner-set when they were not, and it called T1-3 A an owner decision. Both were corrected in entries 107 (c) and 110.
- **The findings register had no rows for R5-80 to R5-102** until `399c647` (CONSISTENCY_AUDIT E83, E84).
- **A session ended at the usage limit mid-task.** The board was then 7 commits stale and was reconciled from git at the start of the next session (110).

### 3.1 Every finding

Source: the register at `98f703a`. "How it was resolved" is the register status text up to its history part, without links. The full text and its links are in the register row.

| Finding | Severity | Raised by | Owner | How it was resolved | Evidence | Status |
|---|---|---|---|---|---|---|
| R5-16 | Major | ROLE5 (P3 D-8 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83). Earlier: fixed in 9a27de4, verified by ROLE5 at 8baf4f8; closes when D-8 passes | register row R5-16 | closed |
| R5-17 | Major | ROLE5 (P3 D-8 review) | ROLE3, ROLE2 | closed 2026-12-10 (DECISION_LOG 83) | register row R5-17 | closed |
| R5-18 | Major | ROLE5 (P3 D-8 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83). Earlier: fixed in 9a27de4, verified by ROLE5 at 8baf4f8; closes when D-8 passes | register row R5-18 | closed |
| R5-19 | Major | ROLE5 (P3 D-8 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83). Earlier: fixed in 9a27de4, verified by ROLE5 at 8baf4f8; closes when D-8 passes | register row R5-19 | closed |
| R5-20 | Major | ROLE5 (P3 D-8 review (CL-16)) | ROLE1 | closed 2026-12-10 (DECISION_LOG 83). Earlier: fixed in 9a27de4, verified by ROLE5 at 8baf4f8; closes when D-8 passes | register row R5-20 | closed |
| R5-21 | Minor | ROLE5 (P3 D-8 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83). Earlier: fixed in 9a27de4, verified by ROLE5 at 8baf4f8; closes when D-8 passes | register row R5-21 | closed |
| R5-22 | Minor | ROLE5 (P3 D-8 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83). Earlier: fixed in 9a27de4, verified by ROLE5 at 8baf4f8; closes when D-8 passes | register row R5-22 | closed |
| R5-23 | Minor | ROLE5 (P3 D-8 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83) | register row R5-23 | closed |
| R5-24 | Minor | ROLE5 (P3 D-8 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83). Earlier: fixed in 9a27de4, verified by ROLE5 at 8baf4f8; closes when D-8 passes | register row R5-24 | closed |
| R5-25 | Minor | ROLE5 (P3 D-8 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83). Earlier: fixed in 9a27de4, verified by ROLE5 at 8baf4f8; closes when D-8 passes | register row R5-25 | closed |
| R5-26 | Minor | ROLE5 (P3 D-8 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83) | register row R5-26 | closed |
| R5-27 | Minor | ROLE5 (P3 D-8 review (CL-16)) | ROLE3, ROLE4 | closed 2026-12-10 (DECISION_LOG 83). Earlier: fixed in 9a27de4, verified by ROLE5 at 8baf4f8; closes when D-8 passes | register row R5-27 | closed |
| R5-28 | Low | ROLE5 (P3 D-8 review) | ROLE3, ROLE1 | ROLE3's part: closed 2026-12-10 (DECISION_LOG 83); (b) stays open with the project owner | register row R5-28 | open |
| R5-29 | Low | ROLE5 (P3 D-8 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83). Earlier: fixed in 9a27de4, verified by ROLE5 at 8baf4f8; closes when D-8 passes | register row R5-29 | closed |
| R5-30 | Low | ROLE5 (P3 D-8 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83). Earlier: fixed in 9a27de4, verified by ROLE5 at 8baf4f8; closes when D-8 passes | register row R5-30 | closed |
| R5-31 | Major | ROLE5 (P3 D-8 re-review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83) | register row R5-31 | closed |
| R5-32 | Major | ROLE5 (P3 D-8 re-review (CL-17)) | ROLE3, ROLE2, ROLE1 | closed 2026-12-10 (DECISION_LOG 83) | register row R5-32 | closed |
| R5-33 | Minor | ROLE5 (P3 D-8 re-review) | ROLE3, ROLE1 | closed 2026-12-10 (DECISION_LOG 83) | register row R5-33 | closed |
| R5-34 | Minor | ROLE5 (P3 D-8 re-review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83) | register row R5-34 | closed |
| R5-35 | Minor | ROLE5 (P3 D-8 re-review) | ROLE3, ROLE1 | closed 2026-12-10 (DECISION_LOG 83) | register row R5-35 | closed |
| R5-36 | Minor | ROLE5 (P3 D-8 re-review (CL-16)) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83) | register row R5-36 | closed |
| R5-37 | Low | ROLE5 (P3 D-8 re-review) | ROLE3 | (a) to (c): closed 2026-12-10 (DECISION_LOG 83); (d) stays open with the project owner | register row R5-37 | open |
| R5-38 | Minor | ROLE5 (P3 ISimulator 1.1 review) | ROLE3, ROLE4 | closed 2026-12-10 (DECISION_LOG 88): implemented by ROLE4 at `f4cbada`; the odometry variance is proportional to distance and to the angle turned, and a dt-invariance test fails on a mutation reinstat … | register row R5-38 | closed |
| R5-39 | Low | ROLE5 (P3 ISimulator 1.1 review) | ROLE3, ROLE4 | open (ROLE3 / ROLE4; DECISION_LOG 80) | register row R5-39 | open |
| R5-40 | Low | ROLE5 (P3 ISimulator 1.1 review) | ROLE4 | open (ROLE4; DECISION_LOG 80) | register row R5-40 | open |
| R5-41 | Low | ROLE5 (P3 ISimulator 1.1 review) | ROLE4 | open (ROLE4; DECISION_LOG 80) | register row R5-41 | open |
| R5-42 | Minor | ROLE5 (P3 D-8 third review (CL-17)) | ROLE3, ROLE2, ROLE1 | open (owners as named in the row; DECISION_LOG 82) | register row R5-42 | open |
| R5-43 | Minor | ROLE5 (P3 D-8 third review (CL-17)) | ROLE3, ROLE1, ROLE2 | open (owners as named in the row; DECISION_LOG 82) | register row R5-43 | open |
| R5-44 | Minor | ROLE5 (P3 D-8 third review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 83): fixed by ROLE3 in `7f5dbe5`; the `get_pose` covariance is J_a Σ_a J_aᵀ + J_δ Σ_δ,k J_δᵀ with J_δ = blockdiag(R(θ_a), 1), checked numerically by the orchestrator. E … | register row R5-44 | closed |
| R5-45 | Minor | ROLE5 (P3 D-8 third review) | ROLE3, ROLE1 | open (owners as named in the row; DECISION_LOG 82) | register row R5-45 | open |
| R5-46 | Minor | ROLE5 (P3 D-8 third review) | ROLE3, ROLE1 | open (owners as named in the row; DECISION_LOG 82) | register row R5-46 | open |
| R5-47 | Low | ROLE5 (P3 D-8 third review) | ROLE3, ROLE1 | open (owners as named in the row; DECISION_LOG 82) | register row R5-47 | open |
| R5-48 | Low | ROLE5 (P3 D-8 third review) | ROLE3 | open (owners as named in the row; DECISION_LOG 82) | register row R5-48 | open |
| R5-49 | Low | ROLE5 (P3 D-8 third review (CL-17)) | ROLE3, ROLE1 | open (owners as named in the row; DECISION_LOG 82) | register row R5-49 | open |
| R5-50 | Low | ROLE5 (P3 D-8 third review) | ROLE3, ROLE4 | open (owners as named in the row; DECISION_LOG 82) | register row R5-50 | open |
| R5-51 | Minor | ROLE5 (P3 CL-17 final text review (`f04d319`)) | ROLE2 | closed 2026-12-10 (DECISION_LOG 85). ROLE2 rewrote rule 7 before the record: a CommLoss originator keeps its started award until k_{r+1}, following FAILURE_RECOVERY §4. ROLE5 checked the CommLoss half … | register row R5-51 | closed |
| R5-52 | Minor | ROLE5 (P3 CL-17 final text review (`f04d319`)) | ROLE2, ROLE1 | closed 2026-12-10 (DECISION_LOG 85). Rule 7 states a filter on receipt, and u9 (a) runs on the line i–j–o with j's DECIDE after i's; P3_BRIEFS row 6 holds the CL-17 tests (DECISION_LOG 85). ROLE5 foun … | register row R5-52 | closed |
| R5-53 | Minor | ROLE5 (P3 CL-17 final text review (`f04d319`)) | ROLE2, ROLE1 | ROLE2's part closed 2026-12-10 (DECISION_LOG 85): the recorded text has one exchange per step, the mid-round waits counted in M-TAE (b), and (k_r) as class R. ROLE1's part is open (ROLE1 records the t … | register row R5-53 | open |
| R5-54 | Low | ROLE5 (P3 CL-17 final text review (`f04d319`)) | ROLE2, ROLE1 | closed 2026-12-10 (DECISION_LOG 85). (a) The recorded d_f paragraph recomputes the cell sets from `get_fused_map`. (b) At the record the orchestrator updated the §1 header, the §10 row and the `get_fr … | register row R5-54 | closed |
| R5-55 | Low | ROLE5 (P3 CL-17 final text review (`f04d319`)) | ROLE2, ROLE1 | closed 2026-12-10 (DECISION_LOG 85, 87, 90, 91). The recorded text has u8 "at most one", u12 and count (5), and P3_BRIEFS row 6 holds them (85). M22 implements them (87), ROLE5 gave PASS on u8, u12 an … | register row R5-55 | closed |
| R5-56 | Minor | ROLE5 (P3 M22 review) | ROLE2 | closed 2026-12-10 (DECISION_LOG 91): fixed by ROLE2 at `ea6c16f`; the new test u9c shows the rule 7 filter lifts at k_{r+1} | register row R5-56 | closed |
| R5-57 | Minor | ROLE5 (P3 M22 review) | ROLE1, ROLE2 | open (ROLE1 decides before the M24 brief, P5; DECISION_LOG 90) | register row R5-57 | open |
| R5-58 | Low | ROLE5 (P3 M22 review) | ROLE1, ROLE2 | open (owners as named; DECISION_LOG 90) | register row R5-58 | open |
| R5-59 | Low | ROLE5 (P3 M22 review) | ROLE2 | closed 2026-12-10 (DECISION_LOG 91): fixed by ROLE2 at `ea6c16f`; `in_gate` now checks the y tag | register row R5-59 | closed |
| R5-60 | Low | ROLE5 (P3 M22 review) | ROLE2, ROLE1 | closed 2026-12-10 (DECISION_LOG 91): fixed by ROLE2 at `ea6c16f`; count (5) counts tasks and the u9 (b) text is corrected | register row R5-60 | closed |
| R5-61 | Major | ROLE5 (P3 M02 review) | ROLE3, ROLE2 | closed 2026-12-10 (DECISION_LOG 94), at re-review `2c0fb83` (M02 review §6.2): `update` copies m with `fresh`, and the live-snapshot test kills M11r and four partial copies. The ROLE2 M05 hardening is … | register row R5-61 | closed |
| R5-62 | Minor | ROLE5 (P3 M02 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 94), at re-review `2c0fb83` (M02 review §6.2): the new oracles kill M1, M2, M6, M7, M8 and M9 | register row R5-62 | closed |
| R5-63 | Minor | ROLE5 (P3 M02 review) | ROLE1, ROLE3 | open (row 7: the M-MAPC measurement with and without the plan; M02 review §6.2). Owed at row 7, together with a count of cap exits on the pinned seeds (DECISION_LOG 98). Done 2026-12-10: the plan-use  … | register row R5-63 | open |
| R5-64 | Minor | ROLE5 (P3 M02 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 96), review §7 `a5b8c4d` (M02 review §7) | register row R5-64 | closed |
| R5-65 | Low | ROLE5 (P3 M02 review) | ROLE3 | open (owners as named; DECISION_LOG 92 (e)) | register row R5-65 | open |
| R5-66 | Low | ROLE5 (P3 M02 review) | ROLE3, ROLE4, ROLE1 | (a), (b) and (d): closed 2026-12-10 (DECISION_LOG 94), at re-review `2c0fb83` (M02 review §6.2); the residual case of (b) is R5-71. (c) and (e): open (owners as named; DECISION_LOG 92 (e)) | register row R5-66 | open |
| R5-67 | Low | ROLE5 (P3 M02 review) | ROLE3 | open (owners as named; DECISION_LOG 92 (e)) | register row R5-67 | open |
| R5-68 | Low | ROLE5 (P3 M02 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 96), review §7 `a5b8c4d`; the leaf-path test gap is R5-72 | register row R5-68 | closed |
| R5-69 | Low | ROLE5 (P3 M02 re-review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 96), review §7 `a5b8c4d`; the residual forms are R5-73 | register row R5-69 | closed |
| R5-70 | Low | ROLE5 (P3 M02 re-review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 96), review §7 `a5b8c4d` | register row R5-70 | closed |
| R5-71 | Low | ROLE5 (P3 M02 re-review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 96), review §7 `a5b8c4d`; the argument's wording is R5-76 | register row R5-71 | closed |
| R5-72 | Low | ROLE5 (P3 M02 R5-64 round) | ROLE3 | closed 2026-12-10 (DECISION_LOG 98), review §8 `37c22d9`; fixed in `01e389f` | register row R5-72 | closed |
| R5-73 | Low | ROLE5 (P3 M02 R5-64 round) | ROLE3 | closed 2026-12-10 (DECISION_LOG 98), review §8 `37c22d9`; fixed in `01e389f` | register row R5-73 | closed |
| R5-74 | Low | ROLE5 (P3 M02 R5-64 round) | ROLE3 | closed 2026-12-10 (DECISION_LOG 98), review §8 `37c22d9`; fixed in `01e389f` | register row R5-74 | closed |
| R5-75 | Low | ROLE5 (P3 M02 R5-64 round) | ROLE1 | (a): closed 2026-12-10 (DECISION_LOG 98), review §8 `37c22d9`; fixed in `01e389f`. (b): open, queued for P11 (DECISION_LOG 96) | register row R5-75 | open |
| R5-76 | Low | ROLE5 (P3 M02 R5-64 round) | ROLE3 | closed 2026-12-10 (DECISION_LOG 98), review §8 `37c22d9`; fixed in `01e389f` | register row R5-76 | closed |
| R5-77 | Low | ROLE5 (P3 M02 M02-2 round) | ROLE3 | open (ROLE3; DECISION_LOG 98) | register row R5-77 | open |
| R5-78 | Low | ROLE5 (P3 M02 M02-2 round) | ROLE3 | open (ROLE3; DECISION_LOG 98) | register row R5-78 | open |
| R5-79 | Low | ROLE5 (P3 M02 M02-2 round) | ROLE3 | open (ROLE3; DECISION_LOG 98) | register row R5-79 | open |
| R5-80 | Minor | ROLE5 (P3 M23 review) | ROLE3, ROLE1 | closed 2026-12-10 (DECISION_LOG 103), re-check §5 PASS at `f02d02a`: `_index` decides the cell on the exact values `Fraction(p) / Fraction(ℓ)`, test `test_boundary_decided_on_exact_float_values`; fixe … | register row R5-80 | closed |
| R5-81 | Minor | ROLE5 (P3 M23 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 103), re-check §5 PASS at `f02d02a`: mutants M2 and M3 each fail on the new `@example` cases; fixed in `eb0df36` | register row R5-81 | closed |
| R5-82 | Low | ROLE5 (P3 M23 review) | ROLE3 | open (ROLE3; DECISION_LOG 102 (c): Low, not worked this phase) | register row R5-82 | open |
| R5-83 | Low | ROLE5 (P3 M23 review) | ROLE3, ROLE1 | open (ROLE3, ROLE1; DECISION_LOG 102 (c): Low, not worked this phase) | register row R5-83 | open |
| R5-84 | Low | ROLE5 (P3 M04 review) | ROLE3 | open (ROLE3; DECISION_LOG 102 (c): Low, not worked this phase) | register row R5-84 | open |
| R5-85 | Low | ROLE5 (P3 M04 review) | ROLE3 | open (ROLE3; DECISION_LOG 102 (c): Low, not worked this phase) | register row R5-85 | open |
| R5-86 | Major | ROLE5 (P3 CL-18 review) | ROLE3, ROLE1, ROLE5 | closed 2026-12-10 (DECISION_LOG 103, CL-18 recorded), re-check §5 PASS at `f02d02a`: one P11 rule, measured once from the centre of the nearest occupied cell, in identical words in the §1.4 d_nar row, … | register row R5-86 | closed |
| R5-87 | Low | ROLE5 (P3 CL-18 review) | ROLE3 | open (ROLE3; DECISION_LOG 102 (c): Low, not worked this phase) | register row R5-87 | open |
| R5-88 | Low | ROLE5 (P3 CL-18 re-check) | ROLE3 | open (ROLE3; DECISION_LOG 103: Low, not worked this phase) | register row R5-88 | open |
| R5-89 | Minor | ROLE5 (P3 CL-18 re-check) | ROLE1, ROLE3 | closed 2026-12-10 (DECISION_LOG 103 (a)): the margin is renamed d_clr, and r_fp and d_clr are defined in NOTATION, at `cd6ca08`. 103 (a) rules that a pure rename needs no re-review | register row R5-89 | closed |
| R5-90 | Low | ROLE5 (P3 CL-18 re-check) | ROLE3, ROLE1 | open (ROLE3 or ROLE1; DECISION_LOG 103: Low, not worked this phase) | register row R5-90 | open |
| R5-91 | Low | ROLE5 (P3 M23 re-check) | ROLE3 | closed 2026-12-11, ROLE5 re-check of `cd6ca08` recorded at `79d1113` (P3_CLOSE_RECHECKS §1, §2.5, §3.5): PASS. `_index` returns None for a non-finite p, so `plan` gives reachable = False for nan and ± … | register row R5-91 | closed |
| R5-92 | Minor | ROLE5 (P3 M03 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 106), re-check §6.1 at `632909e`: mutant N2 is killed by `test_cs2_rotated_peer_ray_lands_on_the_world_cells_it_crossed`; fixed in `750a302` | register row R5-92 | closed |
| R5-93 | Minor | ROLE5 (P3 M03 review) | ROLE3 | closed 2026-12-10 (DECISION_LOG 106), re-check §6.1 at `632909e`: mutant N1 is killed by `test_cs2_start_on_a_cell_corner_reads_the_lower_index`; fixed in `750a302` | register row R5-93 | closed |
| R5-94 | Minor | ROLE5 (P3 M03 review) | ROLE1 | closed 2026-12-10 (DECISION_LOG 106), re-check §6.1 at `632909e`: M03 records take the §1.3 shape (DECISION_LOG 105 (a)), test `test_analytic_bids_run_on_m03_records`; fixed in `750a302` | register row R5-94 | closed |
| R5-95 | Minor | ROLE5 (P3 M03 review) | ROLE3, ROLE1 | closed 2026-12-10 in code (DECISION_LOG 106), re-check §6.1 at `632909e`: the link record enters the reads through a snapshot taken when v changes, and the §1.1 v rule keeps its text (DECISION_LOG 105 … | register row R5-95 | closed |
| R5-96 | Minor | ROLE5 (P3 M03 review) | ROLE3, ROLE4 | closed 2026-12-10 (DECISION_LOG 106), re-check §6.1 at `632909e`: fused layers computed once per input key, key complete; fixed in `750a302`. The residual Low items are R5-101 and R5-102 | register row R5-96 | closed |
| R5-97 | Low | ROLE5 (P3 M03 review) | ROLE3 | open (ROLE3; DECISION_LOG 105: Low, deferred) | register row R5-97 | open |
| R5-98 | Low | ROLE5 (P3 M03 review) | ROLE3, ROLE4 | open (ROLE3 or ROLE4; DECISION_LOG 105: Low, deferred) | register row R5-98 | open |
| R5-99 | Low | ROLE5 (P3 M03 review) | ROLE4, ROLE3 | closed 2026-12-11 (DECISION_LOG 111 (a), item done): map-channel bytes per step are logged at row 7a (`map_bytes_mean`, `map_bytes_max`), 5–9 kB mean and 92–124 kB peak for the three robots together ( … | register row R5-99 | closed |
| R5-100 | Minor | ROLE5 (P3 M03 fix-round re-check) | ROLE1, ROLE3 | closed 2026-12-10 (DECISION_LOG 106): the orchestrator retagged the §1.1 l(c) snapshot sentence and the change note §12.1 bullet from [APPROVED] to [PROPOSED] | register row R5-100 | closed |
| R5-101 | Low | ROLE5 (P3 M03 fix-round re-check) | ROLE3 | open (ROLE3; DECISION_LOG 106: Low, not worked this phase) | register row R5-101 | open |
| R5-102 | Low | ROLE5 (P3 M03 fix-round re-check) | ROLE3 | open (ROLE3; DECISION_LOG 106: Low, not worked this phase) | register row R5-102 | open |
| R5-103 | Minor | ROLE5 (P3 row 7a review) | ROLE1, ROLE4, ROLE5 | closed 2026-12-11 (DECISION_LOG 109): the rule 8 criterion is now agreement of the live replicas. Implemented in `c96a597`; ROLE5 section G review PASS at `066ea1d`, where mutant M1 (the old check res … | register row R5-103 | closed |
| R5-104 | Minor | ROLE5 (P3 row 7a review) | ROLE1, ROLE4 | closed 2026-12-11 (DECISION_LOG 109): the rule 8 criterion moved. The D_round re-decision stays with the owner (DECISION_LOG 109, "Still open" (a)) | register row R5-104 | closed |
| R5-105 | Minor | ROLE5 (P3 row 7a review) | ROLE1, ROLE4 | open (ROLE1, ROLE4; owed at row 8, DECISION_LOG 108 (d)) | register row R5-105 | open |
| R5-106 | Minor | ROLE5 (P3 row 7a review) | ROLE1, ROLE4 | open (ROLE1, ROLE4; owed at row 8, DECISION_LOG 108 (d)) | register row R5-106 | open |
| R5-107 | Minor | ROLE5 (P3 row 7a review) | ROLE4 | open (ROLE4; DECISION_LOG 108 (c)). Row 7b found that the stall rule is not a cause (`e12ba59`, ROLE5 PASS at `89a0acd`); the expiry and the test are not done | register row R5-107 | open |
| R5-108 | Minor | ROLE5 (P3 row 7a review) | ROLE5, ROLE3, ROLE4 | closed 2026-12-11, ROLE5 re-check of `d7fd8e0` (note) and `e12ba59` (diagnosis) recorded at `f33faee` (P3_CLOSE_RECHECKS §6.1, §6.2.1, §6.3.1): PASS. Change note §3 departure 5 (line 40) and §4 (line  … | register row R5-108 | closed |
| R5-109 | Low | ROLE5 (P3 row 7a review) | ROLE4 | open (ROLE4; owed at row 8, DECISION_LOG 108 (d)) | register row R5-109 | open |
| R5-110 | Low | ROLE5 (P3 row 7a review) | ROLE5, ROLE4 | closed 2026-12-11, ROLE5 re-check of `c96a597` recorded at `f33faee` (P3_CLOSE_RECHECKS §6.1, §6.2.2, §6.3.2, §6.3.3): PASS. B3 seed 1 on `train`/0 logs 30 `cbba_round` records, the last (round 30) wi … | register row R5-110 | closed |
| R5-111 | Low | ROLE5 (P3 row 7a review) | ROLE4 | open (ROLE4; owed at row 8, DECISION_LOG 108 (d)) | register row R5-111 | open |
| R5-112 | Low | ROLE5 (P3 row 7a review) | ROLE4 | open (ROLE4; owed at row 8, DECISION_LOG 108 (d)) | register row R5-112 | open |
| R5-113 | Low | ROLE5 (P3 row 7a review) | ROLE4 | open (ROLE4; owed at row 8, DECISION_LOG 108 (d)) | register row R5-113 | open |
| R5-114 | Low | ROLE5 (P3 row 7a review) | ROLE5, ROLE4 | closed 2026-12-11, ROLE5 re-check of `e12ba59` (toml) and `d7fd8e0` (note §2) recorded at `f33faee` (P3_CLOSE_RECHECKS §6.1, §6.2.3): PASS. Change note line 26 now says "This is not B1's rule", with t … | register row R5-114 | closed |
| R5-115 | Minor | ROLE5 (CL-17 rule 8 amendment review) | ROLE2 | closed 2026-12-11 by the ROLE5 re-check of `69b0db4` at `3d1143d` (review § Re-check, R.1) | register row R5-115 | closed |
| R5-116 | Minor | ROLE5 (CL-17 rule 8 amendment review) | ROLE2 | closed 2026-12-11 by the ROLE5 re-check of `69b0db4` at `3d1143d` (review § Re-check, R.1) | register row R5-116 | closed |
| R5-117 | Low | ROLE5 (CL-17 rule 8 amendment review) | ROLE2, ROLE4 | closed 2026-12-11 by the ROLE5 re-check of `69b0db4` at `3d1143d` (review § Re-check, R.1) | register row R5-117 | closed |
| R5-118 | Low | ROLE5 (CL-17 rule 8 amendment review) | ROLE2, ROLE4 | closed 2026-12-11 by the ROLE5 re-check of `69b0db4` at `3d1143d` (review § Re-check, R.1) | register row R5-118 | closed |
| R5-119 | Low | ROLE5 (CL-17 rule 8 amendment review) | ROLE1, ROLE2 | closed 2026-12-11: draft corrected at `69b0db4` (ROLE5 re-check at `3d1143d`); the record corrected in DECISION_LOG 109 ("Correction to 108 (a)"); entry 108 is not edited | register row R5-119 | closed |
| R5-120 | Low | ROLE5 (CL-17 rule 8 amendment review) | ROLE2 | closed 2026-12-11 by the ROLE5 re-check of `69b0db4` at `3d1143d` (review § Re-check, R.1) | register row R5-120 | closed |
| R5-121 | Low | ROLE5 (CL-17 rule 8 amendment review) | ROLE2 | closed 2026-12-11 by the ROLE5 re-check of `69b0db4` at `3d1143d` (review § Re-check, R.1) | register row R5-121 | closed |
| R5-122 | Minor | ROLE5 (CL-17 rule 8 amendment re-check (69b0db4)) | ROLE2 | closed 2026-12-11, ROLE5 re-check of `e90db7a` recorded at `f33faee` (P3_CLOSE_RECHECKS §6.1, §6.2.4): PASS. Amendment E (CL17_M22_CHECK line 131) has the specified wording ("some bidder" for "some li … | register row R5-122 | closed |
| R5-123 | Minor | ROLE5 (CL-17 rule 8 amendment re-check (69b0db4)) | ROLE2, ROLE4 | closed 2026-12-11, ROLE5 re-check of `e90db7a` recorded at `f33faee` (P3_CLOSE_RECHECKS §6.1, §6.2.4): PASS. C.2 (line 110) and E (line 136) say "a heartbeat from o that lifts an active rule 7 filter  … | register row R5-123 | closed |
| R5-124 | Low | ROLE5 (CL-17 rule 8 amendment re-check (69b0db4)) | ROLE2 | closed 2026-12-11, ROLE5 re-check of `e90db7a` recorded at `f33faee` (P3_CLOSE_RECHECKS §6.1, §6.2.4): PASS. E excludes flagged rounds from the main count (1), from counts (2) to (5) and from the coun … | register row R5-124 | closed |
| R5-125 | Minor | ROLE5 (P3 row 7b review) | ROLE3, ROLE5 | closed 2026-12-11 (DECISION_LOG 111), ROLE5 re-check of `3921eb6` at `2bb7365`: option A recorded (§1.4 condition (ii), toml `l_occ` = 0.85, the window in `select()`), 4 of 4 mutants killed | register row R5-125 | closed |
| R5-126 | Minor | ROLE5 (P3 row 7b review) | ROLE1 | open (ROLE1) | register row R5-126 | open |
| R5-127 | Low | ROLE5 (P3 row 7b review) | ROLE3 | open (ROLE3) | register row R5-127 | open |
| R5-128 | Minor | ROLE5 (P3 row 7b review) | ROLE3 | closed 2026-12-11 (DECISION_LOG 111), ROLE5 review of `6888d63` at `d102f6b` §2: the regression test fails on the parent and passes on the fix | register row R5-128 | closed |
| R5-129 | Low | ROLE5 (P3 row 7b review) | ROLE5, ROLE3 | closed 2026-12-11 (DECISION_LOG 111), ROLE5 review of `6888d63` at `d102f6b` §3: all 6 `xy0` arms re-run and every printed figure matches | register row R5-129 | closed |
| R5-130 | Low | ROLE5 (P3 row 7b review) | ROLE1, ROLE4 | closed 2026-12-11, ROLE5 re-check of `d7fd8e0` and `f4dca71` (line 126) recorded at `f33faee` (P3_CLOSE_RECHECKS §6.1, §6.2.1, §6.2.3): PASS. ERROR_CONFIG_LOGGING line 126 gives class P, `CAL-LTHR-1@t … | register row R5-130 | closed |
| R5-131 | Low | ROLE5 (P3 rule 8 section G review) | ROLE4, ROLE2 | open (ROLE4) | register row R5-131 | open |
| R5-132 | Low | ROLE5 (P3 rule 8 section G review) | ROLE4 | closed 2026-12-11, ROLE5 re-check of `d7fd8e0` recorded at `f33faee` (P3_CLOSE_RECHECKS §6.1, §6.2.5): PASS. ERROR_CONFIG_LOGGING §4.2 (line 189) now says the content-bidder clause of amendment E is n … | register row R5-132 | closed |
| R5-133 | Low | ROLE5 (P3 rule 8 section G review) | ROLE4 | open (ROLE4) | register row R5-133 | open |
| R5-134 | Low | ROLE5 (P3 rule 8 section G review) | ROLE4 | open (ROLE4) | register row R5-134 | open |
| R5-135 | Minor | ROLE5 (P3 rule 8 section G review) | ROLE4 | closed 2026-12-11, ROLE5 re-check of `3dfe16e` recorded at `79d1113` (P3_CLOSE_RECHECKS §1, §2.4, §3.4): PASS. All eleven G-review mutants (M1 to M10, M7b) are killed by `test_round_monitor_rule8.py`  … | register row R5-135 | closed |
| R5-136 | Low | ROLE5 (P3 rule 8 section G review) | ROLE1, ROLE4 | open (ROLE1): STATE.md last changed at `b6f1e44`, before the section G hand-back | register row R5-136 | open |
| R5-137 | Low | ROLE5 (P3 review of 6888d63) | ROLE3 | open (ROLE3) | register row R5-137 | open |
| R5-138 | Low | ROLE5 (P3 review of 6888d63) | ROLE3 | closed 2026-12-11 (DECISION_LOG 111), ROLE5 re-check of `3921eb6` at `2bb7365` (R5): the two sentences are back in §6 item 5 | register row R5-138 | closed |
| R5-139 | Low | ROLE5 (P3 review of 6888d63) | ROLE5 | closed 2026-12-11 (DECISION_LOG 111), ROLE5 re-check of `3921eb6` at `2bb7365` (R2): §1.4 states the one-sided 95 % level with 107 (a) as its source and why (i) stays a point rate; `select()` passes t … | register row R5-139 | closed |
| R5-140 | Low | ROLE5 (P3 re-check of 3921eb6) | ROLE1, ROLE3 | closed 2026-12-11: DECISION_LOG 110 committed at `d900285` | register row R5-140 | closed |
| R5-141 | Low | ROLE5 (P3 re-check of 3921eb6) | ROLE3 | closed 2026-12-11, ROLE5 re-check of `49edb70` and `f4dca71` recorded at `79d1113` (P3_CLOSE_RECHECKS §1, §2.3, §3.3): PASS. Note §3.2 and §3.3 mark 0.05 as the rule (i) result, superseded by §7.4; ER … | register row R5-141 | closed |
| R5-142 | Minor | ROLE5 (P3 row 8, CAL-MAPC-1 review) | ROLE4 | closed 2026-12-11, ROLE5 re-check of `f4dca71` recorded at `79d1113` (P3_CLOSE_RECHECKS §1, §2.1, §3.1): PASS. `scn01_mapc_pass(m, level)` is `m is not None and m > level`, the runner uses it, `test_s … | register row R5-142 | closed |
| R5-143 | Minor | ROLE5 (P3 row 8, CAL-MAPC-1 review) | ROLE4 | closed 2026-12-11, ROLE5 re-check of `f4dca71` recorded at `79d1113` (P3_CLOSE_RECHECKS §1, §2.2): PASS. Note §1 cites P1_ACCEPTANCE rows 1, 2 and 5 and states the seeds as a selection (`train`/0, see … | register row R5-143 | closed |
| R5-144 | Low | ROLE5 (P3 row 8, CAL-MAPC-1 review) | ROLE4 | closed 2026-12-11, ROLE5 re-check of `f4dca71` recorded at `79d1113` (P3_CLOSE_RECHECKS §1, §2.1, §3.2): PASS. The runner passes the unrounded `mapc_a_raw` to `scn01_mapc_pass`; the rounded `mapc_a` i … | register row R5-144 | closed |
| R5-145 | Low | ROLE5 (P3 row 8, CAL-MAPC-1 review) | ROLE1 | closed 2026-12-11 by decision (DECISION_LOG 111 (c)): SCN-01 reports M-COV beside M-MAPC (a), with no floor | register row R5-145 | closed |
| R5-146 | Low | ROLE5 (P3 close re-check (remaining fixed rows)) | ROLE4 | open, carried to P4 (ROLE4) | register row R5-146 | open |
| R5-147 | Low | ROLE5 (P3 close re-check (remaining fixed rows)) | ROLE4, ROLE1 | open, carried to P4 (ROLE4; ROLE1 for the copy into E or DECISION_LOG 109) | register row R5-147 | open |
| R5-148 | Low | ROLE5 (P3 close re-check (remaining fixed rows)) | ROLE4 | open, carried to P4 (ROLE4) | register row R5-148 | open |

## 4. What blocked, and what it cost

| Blocker | Owner | Days lost | What unblocked it |
|---|---|---|---|
| `gh` fails TLS inside the sandbox, so no seat can read CI | project owner | under one day per CI result. Every result needed an owner paste | Owner pastes. Still in force |
| GitHub Actions billing block on the private repository | project owner | not recorded in the repository | The owner made the repository public (DECISION_LOG 112 (b)) |
| D-8 freeze: two review FAILs | ROLE3 | under one day (2026-12-10, entries 73–83) | Third revision, review PASS (82) |
| M02 blocked on `get_transform` for unseen peers | ROLE3 | under one day (86–89) | IMapProvider 1.1 and a decided plan source (89) |
| Red first CI run | ROLE4 | under one day (100–101) | Fix `65e26c3`, run 48557059081 |
| Row 7 waited on the class R values | project owner | under one day (106–107) | Values given. Provisional in 110, final in 113 |
| Session stopped at the usage limit | ROLE1 | under one day | Reconciled from git (110) |

## 5. Decisions taken

| DECISION_LOG # | Type | What changed | File it changed |
|---|---|---|---|
| 69 | APPROVED | Owner decisions after the P2 close | DECISION_LOG |
| 70 | DESIGN | P3 module ownership | P3_BRIEFS |
| 71, 73 | APPROVED, DESIGN | D-8 closed, then reopened | SOFTWARE_INTERFACES §1, §10 |
| 72 | CLARIFICATION | CL-16: the measurement generator runs on the simulator side | DESIGN_DECISIONS §3 |
| 74–82 | DESIGN | ISimulator 1.1 and the D-8 review rounds | SOFTWARE_INTERFACES; simulator.py |
| 83 | APPROVED | IMapProvider 1.0 frozen; ISimulator 1.1 recorded | SOFTWARE_INTERFACES §10 |
| 84, 85 | DESIGN, CLARIFICATION | CL-17: frontier tasks related by centroid under d_f | DESIGN_DECISIONS §3; CL17_M22_CHECK |
| 86–90 | DESIGN | M02 block and unblock; IMapProvider 1.1; ISimulator 1.2; M22 review | SOFTWARE_INTERFACES; cslam.py; allocation.py |
| 91, 94 | APPROVED | M22 and M02 closed locally | P3_BRIEFS |
| 92, 93, 95–98 | DESIGN, APPROVED | M02 fix rounds; IMapProvider 1.2 | cslam.py; SOFTWARE_INTERFACES |
| 99 | APPROVED | Owner decisions of 2026-12-10 | DECISION_LOG |
| 100, 101 | DESIGN, APPROVED | Red CI fixed; rows 2 and 6 closed | ci.yml; P3_BRIEFS |
| 102, 103 | DESIGN, CLARIFICATION | CL-18 FAIL, then recorded; R5-45 closed | DESIGN_DECISIONS §3; SOFTWARE_INTERFACES §1.4 |
| 104–106 | APPROVED, DESIGN | M04, M23 and M03 closed | P3_BRIEFS |
| 107 | APPROVED | Class R values (status later corrected by 110, made final by 113); T1-3 A provisional; the M03 closure rule | engineering_v0.toml; OPEN_RESEARCH_QUESTIONS |
| 108 | APPROVED | Row 7a closed; D_round basis withdrawn for ENG-0 | P3_BRIEFS §10 |
| 109 | CLARIFICATION | CL-17 rule 8 amended: agreement of live replicas | CL17_M22_CHECK |
| 110 | CLARIFICATION | Corrections to 107: class R team-proposed; T1-3 A and M03 rule restated | DECISION_LOG; PHASE-STATUS |
| 111 | DESIGN | Row 7 items; R5-125 option A; CAL-MAPC-1 | SOFTWARE_INTERFACES §1.4; engineering_v0.toml; SCN-01.toml |
| 112 | APPROVED | CI green on `2aaa958`; repository public; rows 7 and 8 closed | P3_BRIEFS; PHASE-STATUS |
| 113 | APPROVED | Route final; class R final; d_f calibration moved to P4 | PHASE_READINESS P4 |
| 114 | APPROVED | Last fix and re-check round; register complete | FINDINGS_REGISTER |
| 115 | APPROVED | Phase 3 COMPLETE with carried items | PHASE-STATUS; this report |

### 5.1 Class R values, final (DECISION_LOG 113 (b))

**What the owner reviewed.** The owner confirmed these five values after seeing the values, the ranges and the reasoning below. **The owner did not read the options report**, and this approval does not imply a review of the options.

For each value below:
- *Why* is its justification;
- *Ends* says what changes at each end of its range.

These lines are those of DECISION_LOG 110 (a).

- **ε_free = 0.01** (range 0.001 to 0.05).
  - *Why:* a false-free cell is a planned path through an obstacle, so it gets the tighter bound. Zero errors in 299 labelled cells show it at one-sided 95 %.
  - *Ends:* at 0.001, few cells are free, frontiers shrink, and 2995 error-free cells are needed. At 0.05, M23 plans through walls often enough to distort path risk and M-MAPC.
- **ε_occ = 0.05** (range 0.01 to 0.10).
  - *Why:* a false-occupied cell costs a detour or lost coverage, never a collision, so a looser bound keeps the uncertain class small.
  - *Ends:* at 0.01, the uncertain class grows and frontier extraction slows. At 0.10, narrow passages close spuriously and M23 reachability drops.
- **D_round = 20 steps** (range 12 to 40).
  - *Why:* every round of the lossless CL-17 test doubles converged within 11 exchanges, a 9-exchange margin.
  - *Ends:* at 12, one delayed message puts a round into count (1). At 40, the deadline never binds, and rule 8 doubles the round spacing and the age of frozen frontier sets.
  - *Measured fact, kept beside the value:* on the lossy ENG-0 channel, 115 of 377 unflagged rounds converge by 20.
- **Count (3) tolerance = 0.05**, judged by the one-sided 95 % Clopper–Pearson upper bound (range 0.01 to 0.10).
  - *Why:* one duplicate pursuit in twenty rounds is the largest rate that stays a minor share of M-TAE (a). Zero events in 59 converged rounds show it.
  - *Ends:* at 0.01, 299 clean rounds are needed. At 0.10, 29 suffice, but the bound no longer separates the centroid gate from no matching.
- **k_r: k_0 = 0, then every 20 steps** (spacing range 20 to 60).
  - *Why:* 20 is the smallest spacing rule 8 allows with D_round = 20, so frozen sets and bids are at most 20 steps old.
  - *Ends:* at 20, a round that does not converge gets no slack. At 60, frozen sets are up to 60 steps stale, and the M-TAE (b) idle waits triple.

**Stale key with spacing = D_round.** No stale key survives a round. Staleness is decided by the round tag, not by time. The step order at k_{r+1} is fixed: deliver, then check, then `set_tasks`. Three tests pin it (DECISION_LOG 110 (b)).

## 6. What changed in the repository

- `code/src/swarmsim/cslam.py` (new): the M02 C-SLAM emulator and the M03 fused map behind IMapProvider 1.2, with the sparse CS-1 solve. Non-diagonal free blocks are handled in covariance form (R5-128).
- `code/src/swarmsim/motion.py` (new): the M23 grid A* with a risk cost, and `accessibility`.
- `code/src/swarmsim/allocation.py` (new): M22 CBBA with L_b = 1, analytic bids, RL-4 and the CL-17 rules.
- `code/src/swarmsim/baselines/b2.py`, `b3.py` (new): B2 (coordinated frontier exploration) and B3 (CBBA, hand-designed bids). They include `RoundMonitor` on the amended rule 8.
- `code/src/swarmsim/simulator.py`, `streams.py`: ISimulator 1.1 and 1.2. These add odometry increments with drift, inter-robot loop closures and named streams.
- `code/src/swarmsim/run.py`, `monitoring.py`: B2 and B3 through `run_episode`; the map metrics, round tags and per-exchange digests.
- `code/configs/engineering_v0.toml`: the class R entries, the M03 map entries, and L_free −0.35 / L_occ 0.85 (CAL-LTHR-1).
- `code/configs/scenarios/SCN-01.toml` (new): the M-MAPC (a) level (CAL-MAPC-1).
- `code/tests/`: unit tests for M02, M03, M04, M22, M23 and ISimulator 1.1/1.2; integration tests for CL-17 counts, B2/B3 and rule 8; regression tests A18 #42 and the R5-20 read audit; validation harnesses for rows 7b and 8.
- `code/results/ROW8-MAPC-LEVEL.log` (new): the stored log of the level and of the B2/B3 scores.
- `implementation/SOFTWARE_INTERFACES.md`: IMapProvider 1.0 to 1.2 and ISimulator 1.1 to 1.2. §1.4 now carries the classification rule with the margin condition (ii).
- `implementation/P3_BRIEFS.md` (new): the ownership table and the briefs. `implementation/PHASE_READINESS.md`: the P4 entry condition for d_f.
- `architecture/ERROR_CONFIG_LOGGING.md`: the §3.3 map entries and the §4.2 round records.
- `DESIGN_DECISIONS.md` §3: CL-16, CL-17 and CL-18, with the note on the seat-to-seat rule.
- `docs/handoffs/`: change notes for D-8, row 7a, row 7b, the M-MAPC level, CL-17 and R5-38.
- `docs/qa/`: thirteen independent review and re-check files, and the findings register.
- `DECISION_LOG.md` 69–115, `PHASE-STATUS.md`, `PROJECT_STATUS.md`, `STATE.md`, `RESEARCH_PROGRESS_LOG.md`, `reports/CONSISTENCY_AUDIT.md`, `project_management/OPEN_RESEARCH_QUESTIONS.md` (Q-P3-DRIFT).

## 7. Carried into the next phase

| Item | Kind (finding / blocker / decision) | ID | Owner | Why it could not close here |
|---|---|---|---|---|
| d_f calibration, then count (3) and H-CL17 (iii) against the 0.05 tolerance | decision (P4 entry condition) | DECISION_LOG 113 (c); PHASE_READINESS P4 | ROLE2 | Not part of the P3 acceptance; the owner does not widen P3 at the close |
| B2/B3 below the M-MAPC (a) level at ENG-0 drift | open result | Q-P3-DRIFT; R5-126 | ROLE1, ROLE3 | Needs calibrated drift rates (platform specification, then P11) |
| Open findings, ROLE3 | finding | R5-37, R5-48, R5-65, R5-67, R5-77, R5-78, R5-79, R5-82, R5-84, R5-85, R5-87, R5-88, R5-97, R5-101, R5-102, R5-127, R5-137 (all Low) | ROLE3 | Not blocking |
| Open findings, ROLE3 with ROLE1 / ROLE2 / ROLE4 | finding | R5-28, R5-39, R5-42, R5-43, R5-45 (register-stale, §3), R5-46, R5-47, R5-49, R5-50, R5-66, R5-83, R5-90, R5-98 | ROLE3 and as named | Not blocking |
| Open findings, ROLE4 | finding | R5-40, R5-41, R5-107, R5-109, R5-111, R5-112, R5-113, R5-131, R5-133, R5-134, R5-146, R5-147, R5-148 | ROLE4 (R5-131 with ROLE2; R5-147 with ROLE1) | Not blocking. R5-148 is owed when M22 rounds carry content tasks |
| Open findings, ROLE1 | finding | R5-53, R5-57, R5-58, R5-63 (register-stale, §3), R5-75, R5-105, R5-106, R5-126, R5-136 | ROLE1 (with ROLE2, ROLE3 or ROLE4 as named) | Not blocking |
| Register corrections for R5-45 and R5-63 | finding bookkeeping | §3 | ROLE6 | Found after the final CI head |
| CI reads in the sandbox | blocker | STATE.md | project owner | `gh` TLS failure persists |
| T1-3 option A provisional | decision | DECISION_LOG 110 (c) | project owner | Blocks only the finality of P4 results that depend on the weights |
| T1-4 cost ratios and decoy budget | decision | STATE.md | project owner | Needed by P8 |
| macOS arm64 not covered by CI | decision | STATE.md | project owner | Not decided |
| P2 carry-overs untouched in P3 | finding | R5-1 to R5-4 and the others of the P2 close report §7 | as named there | Not P3 close conditions |

## 8. Visual evidence

None. The phase evidence is tabular: M-MAPC (a) and M-COV per baseline, regime and seed, in `code/results/ROW8-MAPC-LEVEL.log`. No figure script was committed in P3. A bar chart of M-MAPC (a) by regime against the level is the obvious visual. It would have to be produced by a committed script from that log before it could count as evidence.

## 9. Honest accounting

- **Repository visibility.**
  - ivaziz/swarm became **public** on 2026-12-11. The reason was a GitHub Actions billing block on the private repository, which stopped CI runs. Making the repository public is what let Actions run again (owner-reported, DECISION_LOG 112 (b)).
  - What it means: **the code and the full git history, every earlier commit included, are readable by anyone.** This covers every decision log entry, every review and every earlier state of every file.
  - Making the repository private again does not withdraw copies already taken.
  - The orchestrator role file in the untracked `.claude/roles/` still says "private".
- **The CI billing block.**
  - While the repository was private, GitHub Actions were blocked by billing, according to the owner. The dates are not recorded in this repository.
  - According to the owner, the **reference-platform (main)** and **ros-floor** jobs ran for real for the first time after the repository went public. So the first runs that executed them are 48788333133 and 48805879489.
  - Earlier P3 runs reported as green (48558856971, 48599220287, 48609169044, 48655020847) are therefore not evidence for those two jobs. They remain evidence for the jobs that did run.
- **Claimed and not independently verified.**
  - Every CI conclusion in this phase is owner-reported. No seat read GitHub Actions directly.
  - The orchestrator re-ran the suite on clean exports instead: `684 passed, 1 skipped` on `d68e50a`; `685 passed, 1 skipped` on `98f703a`.
  - The B1 values behind the level have not been checked on the reference container.
- **The stuck ROLE3 subagent.**
  - The ROLE3 subagent dispatched to record R5-125 option A delivered `3921eb6`. The owner later resumed it from its transcript view, and it delivered `49edb70` (the R5-141 note part).
  - It then stayed waiting on a shell of its own from 14:29.
  - The orchestrator could not stop it: no stop tool was available in the session, and the sandbox hides processes that another command started.
  - The owner judged it cosmetic and told the team to ignore it. Both of its commits were re-checked by ROLE5 (`2bb7365`, `79d1113`). It made no later commit.
- **Waived, and on whose decision.**
  - No acceptance item was waived.
  - A1 is judged at zero drift by owner decision (113 (a)), with the ENG-0 failure stated in §2.1.
  - The d_f calibration and count (3) moved to P4 by owner decision (113 (c)).
- **Cut, and what the cut costs later.**
  - P3 does not show H-CL17 (iii). Until P4, no claim about duplicate pursuit under the centroid gate is supported.
  - λ_path = 0 is hard-coded, so the P3 B3 is narrower than the B3 of BASELINE_COMPARISONS (R5-106).
- **Known to be fragile, and what would expose it.**
  - The level 0.99225 rests on three B1 runs of one scenario. It must be re-run if B1, the map generator or the sensor model changes.
  - L_free and L_occ are lattice points of the ENG-0 ΔL_hit and ΔL_miss. They are re-run when those are calibrated.
  - The ENG-0 B2/B3 runs are chaotic: single-seed M-COV moves by up to 0.57 under neutral changes. Three seeds cannot rank B2 against B3 under drift.
  - The Clopper–Pearson n counts cells that share scans, so the bounds are optimistic in n (R5-127).

## 10. Pointers

PHASE-STATUS rows: §1 Phase 3 row; round log rows 14–24
Findings register rows: R5-16 to R5-148
DECISION_LOG entries: 69–115
CI runs:
- 48555078512 (`0410a36`, red);
- 48557059081;
- 48558856971;
- 48599220287;
- 48609169044;
- 48655020847 (`c2593ad`);
- 48788333133 (`2aaa958`);
- **48805879489 (`98f703a`, the close run)**.

Figures: none (§8)
