# Phase Status (Phase 0 and Phase 1)

**Last updated:** 2026-12-07, round 5 (first green CI run 47579430994 recorded, [DECISION_LOG](DECISION_LOG.md) entry 35; independent QA accepted by the owner, entry 36). **Scope:** Phase 0 (design documentation) and Phase 1 (Python simulation foundation, `code/`) only. No later phase was started.

**Statuses.**

- **PASS**: checked by running a command; the evidence column gives the command and its real output.
- **WAIVED (D1)**: no longer required for the phase, by the owner's decision D1 (a global approval suffices for MS0). The item itself stays open for the owner.
- **OPEN (owner)**: the owner's own answer, which the owner said will come later. Not needed for Phase 0 or 1.
- **BLOCKED**: cannot be done inside this session. Each one needs an action outside the Claude Code sandbox, a person, or the university; §5 gives the exact action.

**Abbreviations.** MS0/MS1 = Milestone 0 ("design approved") and Milestone 1 ("deterministic simulator and baseline 1 running"). CI = Continuous Integration (automatic test runs on every push). QA = Quality Assurance (tests written by someone other than the developer). BLAS = Basic Linear Algebra Subprograms (the numeric library under NumPy). POSG = Partially Observable Stochastic Game (the formal model of the system). B1 = Baseline 1 (robots that explore greedily without coordinating). SLAM = Simultaneous Localisation and Mapping. PDF = Portable Document Format. KS = Kolmogorov–Smirnov (a statistical test). SPRT = Sequential Probability Ratio Test.

## 1. Summary

| Phase | PASS | WAIVED (D1) | OPEN (owner) | BLOCKED | FAIL | Verdict |
|---|---|---|---|---|---|---|
| Phase 0 | 22 | 5 | 3 | 3 | 0 | Done for everything that can be done inside the sandbox. Left: the PDFs (one command on your Mac), the university calendar, and your later T1 answers. |
| Phase 1 | 46 | 1 | 0 | 1 | 0 | **MS1 recorded 2026-12-07 with open findings** (DECISION_LOG 49). Row 2: container and Mac metrics identical on `1e32ad1`. Open and carried into Phase 2: F-13, F-15, F-20 (Critical); F-14, F-16, F-17, F-19, F-21 (Major); F-18 (Minor); F-9 not built; IF-1, IF-2, IF-3, IF-5, IF-6 ([register](docs/qa/FINDINGS_REGISTER.md#findings-carried-into-phase-2)). Left blocked: D-8 (SLAM sub-team, needed before the P2 and P3 lanes split). |
| Phase 2 | 6 | 0 | 0 | 0 | 0 | **COMPLETE 2026-12-10, with carried items** (DECISION_LOG 68; [close report](reports/PHASE_P2_CLOSE_REPORT.md)). PASS: P2-A acceptance criterion, P2-G gate (C0 against a temporary oracle, DECISION_LOG 59), F-20, F-15 with IF-5, M05, no open Critical with P2 scope. CI run 48370350902 on `0947a67`: all six jobs green, owner-reported. Carried, none Critical with P2 scope: F-13 (Critical, P4); R5-1, R5-2, R5-5, IF-7 (Minor); R5-3, R5-4, R5-7, R5-9, R5-13, R5-14 (Low); the Phase 1 carry-overs; D-8 blocked. |
| Phase 3 | 6 | 0 | 0 | 0 | 0 | **IN PROGRESS.** PASS: D-8 (IMapProvider 1.2), M02, M22, M04, M23, M03 (CI runs 48558856971, 48599220287, 48609169044; DECISION_LOG 101, 104, 106); CL-18 recorded (103). Class R values team-proposed and adopted provisionally, not owner-approved (110, correcting 107). Row 7a PASS (CI 48655020847; 108). CL-17 rule 8 amended (109); section G PASS (ROLE5 `066ea1d`). Row 7b recorded with R5-125 option A (L_free −0.35, L_occ 0.85; 111). M-MAPC (a) level CAL-MAPC-1 = 0.99225, ROLE5 PASS `c523758`. B2/B3 pass it at zero drift and fail it at ENG-0 drift (111 (c)). **Rows 7 and 8 closed** (112; CI run 48788333133 on `2aaa958`, all six jobs green, owner-reported). Open for the P3 close: R5-142, R5-141 (line 126), R5-144, register rows |

## 2. Evidence

### Round 5 (2026-12-07)

| Command | Output |
|---|---|
| `python3 tools/doccheck.py` | `files=98 reference_keys=67 labels_defined=83 catalogue_labels=83`; 10 of 10 PASS (before this round's edits) |
| `python3 -I .claude/hooks/guard.py --selftest` | `Ran 18 tests in 4.288s` `OK` |
| `cd code && .venv/bin/python -m pytest -q -p no:cacheprovider` | `386 passed in 47.89s` |
| `gh run list -R ivaziz/swarm --limit 10` | fails in the sandbox: `tls: failed to verify certificate: x509: OSStatus -26276` |
| GitHub REST API `actions/runs` with the `gh` login token (same query) | `47579430994 main 31db2b7 completed success`; `47578580887`, `47577763196`, `47571187748`: `failure` |
| GitHub REST API `runs/47579430994/jobs` and the run logs | `reference-platform (main)` success: `SWARMSIM_REFERENCE_PLATFORM = 1`, `386 passed in 71.34s`, `seed 1: digest 9f08c8fb…6fad` twice, `seed 2: digest ab20bf65…d4e7`, numpy 2.5.5, scipy 1.18.1, OpenBLAS `num_threads: 1`. `dev` success (macos-26-arm64): `386 passed in 43.95s`. `ros-floor` success (Python 3.12): `137 passed, 1 skipped in 7.05s`. `doc` success: 10 PASS. `security` success: `Ran 18 tests … OK` |
| Seed 1, `train` 0 on the Mac venv, all BLAS pools pinned | `digest 1d94c658…58e0`, `coverage 0.9839609483960948`, `energy_total 8642.684562921257`, `distance_total 704.5`, `msgs_sent 350`, `msgs_delivered 76` (container metrics not in the CI log, so row 2 is not closed) |
| `python3 tools/make_pdfs.py` | Chrome exits with status 21; both PDFs unchanged (2026-11-18) |

### Round 4 (2026-12-06)

| Command | Output |
|---|---|
| `python3 tools/doccheck.py` | `files=98 reference_keys=67 labels_defined=83 catalogue_labels=83`; 10 of 10 checks PASS |
| `python3 -I .claude/hooks/guard.py --selftest` (with the new Dockerfile tests) | `Ran 18 tests … OK`; `cmp guard.py guard.known_good.py`: identical |
| `cd code && .venv/bin/python -m pytest -q -p no:cacheprovider` (CPython 3.14.0, new lock) | `386 passed` |
| `.venv/bin/python -m pip check` | `No broken requirements found.` (wrapt 2.5.2) |
| Docker Hub registry, `python:3.14-slim` | index digest `sha256:f57c4c23…a604`, `PYTHON_VERSION=3.14.10` |
| `pip download --only-binary=:all: … --platform manylinux x86_64 --python-version 3.14 -r research.lock` (independent tester) | 28 wheels, no source package: the container needs no compiler |
| Git: decision log entries 1–26 in commits `0bda534`, `e544c93` and the working copy | identical (26 of 26); no line removed, no file deleted since `0bda534` |
| `docker info` inside the sandbox | `permission denied … docker.sock` (expected) |
| Independent test agent, round 4 | 25 PASS, 2 FAIL (out-of-date README §5 and this file); both fixed and re-checked |

## 3. Phase 0 requirements

| ID | Requirement (source) | Status | Evidence |
|---|---|---|---|
| P0-1, P0-3, P0-4, P0-6, P0-7 | Signed design-review checklist and its sections A, B, D, E | WAIVED (D1) | PHASE_READINESS step D-1 amended (DECISION_LOG 27) |
| P0-2, P0-5, P0-8 | Answers T1-1 … T1-7, approval of CL-1 … CL-13, values for T1-3 and T1-4 | OPEN (owner) | Listed with the phases they block (DECISION_LOG 30 (a)) |
| P0-9 | MS0 recorded | PASS | DECISION_LOG 23 |
| P0-10 … P0-15 | Consistency audit clean; doccheck; self-test; symbol audits; citations; brief and closure report | PASS | doccheck 10/10; CONSISTENCY_AUDIT §12–§16 list every defect found as fixed |
| P0-16, P0-33 | Regenerate the outdated PDFs | BLOCKED | `tools/make_pdfs.py` ready; Chrome cannot start inside the sandbox (§5, item 5) |
| P0-17 | Map the timeline to university deadlines | BLOCKED | Needs the university calendar |
| P0-18 … P0-24 | Links, excluded-algorithm terms, placeholders, citation keys, equation labels, Mermaid, guard self-test | PASS | doccheck 10/10; guard `OK` |
| P0-25 … P0-32 | Stale-document corrections | PASS | CONSISTENCY_AUDIT §12, §14, §16 |

## 4. Phase 1 requirements

Acceptance rows use the numbering of [P1_ACCEPTANCE](implementation/P1_ACCEPTANCE.md). The **reference platform** is the container (CPython 3.14.10, linux/amd64); the `code/.venv` environment (CPython 3.14.0, macOS) is the locked development environment.

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| A1 | Bit-identical logs on the reference container | PASS | CI run 47579430994, determinism step: seed 1 `9f08c8fb…` in two container runs, seed 2 `ab20bf65…`; the step asserts both |
| A2 | Metrics agree across platforms | PASS | Seed 1, `train` 0 on `1e32ad1`: container and macOS venv metrics identical under ENVIRONMENT_PLAN §5.3 ([P1_ACCEPTANCE row 2 evidence](implementation/P1_ACCEPTANCE.md#row-2-evidence-cross-platform-metric-comparison-2026-12-07); DECISION_LOG 49) |
| A1a, A11 | Bit-identical logs and determinism test on the development machine and in the container | PASS | development machine: same seed `8024b770…` twice, other seed `eee0cca9…` (round 4); container: as A1 |
| A3, A4, A6, A7, A9, A10, A12, A5, A16 | POSG mapping; statistics; seed sensitivity; validator; MAV-2a; KS tests; logging schema; B1 on all families; v_sim | PASS | within the 386 passing tests |
| A8, A13 | CI `ros-floor`, `main`, `dev` green | PASS | CI run 47579430994: `ros-floor` `137 passed, 1 skipped` (threadpoolctl not installed there); `reference-platform (main)` `386 passed`; `dev` `386 passed` |
| A14 | Independent QA | PASS (owner acceptance, with recorded deviations) | Review by OpenAI GPT-6, 2026-12-07: [report](docs/qa/MS1_INDEPENDENT_QA_REPORT_2026-12-07.md), [frozen Stage A design](docs/qa/MS1_STAGE_A_FROZEN_DESIGN_v2.md), [findings register](docs/qa/FINDINGS_REGISTER.md) (F-13, F-15, F-20 Critical; all open except F-12). No executable tests, Scope 3 not performed (DECISION_LOG 36) |
| A15 | Python 3.14, hash-locked locks, container | PASS | Venv and locks (round 2); container built from the pinned digest in CI run 47579430994, `research.lock` with `--require-hashes` |
| A17 | MS1 recorded | PASS (with open findings) | Recorded 2026-12-07 ([P1_ACCEPTANCE MS1 record](implementation/P1_ACCEPTANCE.md#ms1-record-2026-12-07); DECISION_LOG 49) |
| T1.1, T1.2 | Environment; CI | PASS | as A15, A13 |
| T1.3 … T1.15 | All other Phase 1 tasks | PASS | tests pass |
| P1-1 | Deliverables (container, CI) | PASS | as A15, A13 |
| P1-4 | Independent QA | PASS (owner acceptance, with recorded deviations) | as A14 |
| P1-2 | Precondition: MS0 and T1-2 | WAIVED (D1) | Global approval suffices |
| P1-3 | Phase 1 test set | PASS | 386 passed |
| D-1, D-2, D-3, D-6, D-10, D-11 | MS0; input register; status files; repository; task owners; pilot P-6 | PASS | DECISION_LOG 23, 27, 29–31 |
| D-4, D-5 | Versions, locks, container by digest | PASS | Base digest pinned in `code/Dockerfile`; built in CI run 47579430994 |
| D-7 | CI green on the repository | PASS | CI run 47579430994, five of five jobs `success` |
| D-8 | Freeze IMapProvider with the SLAM sub-team | PASS | IMapProvider 1.0 frozen at `7f5dbe5`, and ISimulator 1.1 recorded (DECISION_LOG 83). Third ROLE5 review PASS at `e6c4ceb` (82), after two FAIL rounds (73, 79). The R5-44 fix was checked numerically by the orchestrator. `python3 tools/doccheck.py`: 10 PASS lines. CL-17 open (R5-42, R5-43) |
| D-9 | QA tests before code | Deviation recorded (D4), accepted with item 14 | Counted under PASS with A14 (owner acceptance, DECISION_LOG 36) |

Reasoning for D-10 (owner left it to the orchestrator): superseded for completed tasks (a list written now would describe a plan that never existed); the remaining tasks are listed with owners in [PROJECT_STATUS §6](PROJECT_STATUS.md) (DECISION_LOG 29). Pilot P-6: [P1_EXPERIMENTS](implementation/P1_EXPERIMENTS.md), P-6.

## 5. Blocked items: the exact action each needs

0. **CI (closed 2026-12-07).** CI run 47579430994 on `31db2b7`: all five jobs green (DECISION_LOG 35). Nothing more is needed for A1, A8, A13, A15, T1.1, T1.2, D-4, D-5 and D-7.
1. **Cross-platform metrics (A2): closed 2026-12-07** (DECISION_LOG 49). The text below is kept as the record of the request. The CI log carries the container's digests, not its metrics. On your Mac, from `code/`:
   ```bash
   docker build --platform linux/amd64 -t swarm-ref . && \
   docker run --rm --platform linux/amd64 swarm-ref python -m swarmsim.run --config configs/engineering_v0.toml --seed 1 --family train --index 0
   ```
   Send back the whole output, every line from `digest` to the last metric. I compare it with the Mac's line in §2 (round 5). The integer counts must be equal, and the floating-point metrics must agree within floating-point tolerance. The digests already differ (`9f08c8fb…` against `1d94c658…`), which is allowed but means the comparison can still fail. Alternative: approve a CI step that prints this full output in the `reference-platform (main)` job (a change to `.github/workflows/ci.yml`, which I do not make without your approval).
2. **Independent QA (A14, P1-4): closed 2026-12-07** by owner acceptance of the OpenAI GPT-6 review (DECISION_LOG 36). Its open findings are in the [findings register](docs/qa/FINDINGS_REGISTER.md); none is fixed yet.
3. **D-8: no longer blocked (2026-12-10, DECISION_LOG 69).** D-8 is now internal. ROLE3 freezes IMapProvider 1.0 as the P3 gate, and the orchestrator records the version.
4. **University calendar (P0-17).** Provide the deadlines.
5. **PDFs (P0-16, P0-33).** `python3 tools/make_pdfs.py` in your terminal, then read the two PDFs before sending them. Tried again in the sandbox on 2026-12-07: Chrome exits with status 21, and both PDFs are unchanged.
6. **T1-1 … T1-7 (P0-2, P0-5, P0-8).** Your answers, when you have them (D1 = B keeps them open). T1-3 blocks Phase 4 and T1-4 blocks Phase 8; neither blocks MS1 or Phase 2. The T1-3 options are prepared in [T1_3_OWNER_OPTIONS](reports/T1_3_OWNER_OPTIONS.md) (DECISION_LOG 69).
7. **Q-P6 (supervisor).** The P-6 negative control at large θ (§6). Needed before Phase 4.

## 6. Owner questions: all answered or decided

| Question | Outcome |
|---|---|
| "Map family" in four more files | Done where it means the layout (three files); TEST_PLAN SCN-13 means the train partition and keeps "family" (DECISION_LOG 32) |
| wrapt pre-release | Replaced by the final release 2.5.2; only wrapt changed in the lock (DECISION_LOG 32). Raise the `wrapt<2.6.0.dev0` bound in `research.in` once a final 2.6 exists |
| Duplicate `.venv/` in `.gitignore` | Removed; `code/.venv` is still ignored |
| Arabic overview PDF (decided by the orchestrator) | Marked outdated, not rewritten. It has no source, it is an informational team document, not part of the supervisor package, and the Markdown files are authoritative (DECISION_LOG 22). A new Arabic overview would be a new document whose scope you set. |
| Q-P6, the P-6 negative control at large θ (not decided) | Left for the supervisor. It changes the acceptance rule of a protocol that needs supervisor approval. It matters before Phase 4 and does not affect Phase 1 |

## 7. Round log

| Round | Date | Agents | Result |
|---|---|---|---|
| 1 | 2026-12-05 | Requirements → Planning → Coding → Testing | 8 stale-document defects fixed (E18–E25); 0 FAIL |
| 2 | 2026-12-05 | Owner's answers as plan; orchestrator coded; independent testing | D1–D12 applied; environment built; E26–E28; 1 FAIL fixed |
| 3 | 2026-12-05 | same | Pilot P-6; D-2 register; D-10; PDF tool; E29–E33; 3 FAIL (wording) fixed |
| 4b | 2026-12-06 | owner's CI report; orchestrator | First CI run: `main` 385 passed, 1 failed (calibration entry, 1 ULP). Decided from the protocol: exact on the reference platform, relative tolerance 1e-12 elsewhere (E36, DECISION_LOG 33); re-freeze pending |
| 4 | 2026-12-06 | same | Guard rule and tests; container recipe pinned by digest; CI main in the container; wrapt 2.5.2; map layout; git check; E34–E35. Testing: 25 PASS, 2 FAIL (out-of-date README §5 and this file), fixed and re-checked |
| 5 | 2026-12-07 | orchestrator | Read CI run 47579430994 through the GitHub API: five of five jobs green on `31db2b7`. A1, A8, A13, A15, T1.1, T1.2, P1-1, D-4, D-5 and D-7 set to PASS (DECISION_LOG 35). Reviewer handover written. MS1 not recorded: A2 (container metrics) and A14 (reviewer). Phase 2 not started |
| 6 | 2026-12-07 | owner (container run); orchestrator | Row 2 compared on `1e32ad1`: container and Mac metrics identical. A2 and A17 PASS; **MS1 recorded with open findings** (DECISION_LOG 49). Findings carried into Phase 2 listed in the findings register. Phase 2 not started |
| 7 | 2026-12-09 | owner (decisions); orchestrator | No phase closes with an open Critical, from P2 (DECISION_LOG 51). doccheck allow-list extended to `.claude/roles/` (52). P2 ownership table and first briefs written: [P2_BRIEFS](implementation/P2_BRIEFS.md) (53). F-13 needs the owner. Phase 2 planned, not started |
| 8 | 2026-12-09 | owner (decision); orchestrator | F-13 rescoped to P4 (DECISION_LOG 54); T-04 amended; P2 close conditions: F-15, F-20, M05. F-20 brief handed to ROLE6 |
| 9 | 2026-12-09 | owner (CI report); ROLE5; orchestrator | **F-20 closed** (DECISION_LOG 57). Evidence at `a6142ae`, from the orchestrator's re-run in the macOS venv: T-33 oracle `cd code && python -m pytest -q tests/unit/test_units.py` printed `69 passed in 0.20s`, and the full suite `cd code && python -m pytest -q` printed `462 passed in 47.96s`. ROLE5's independent re-run got 69 and 462. CI on `a6142ae`: five of five jobs green, owner-reported, not read in the sandbox. Run 48318416607 on `2b77660`: dev never ran (no runner, infra failure). dev now runs on x86_64, so CI does not cover arm64. M05 handed to ROLE2 |
| 10 | 2026-12-09 | ROLE2; orchestrator | **M05 handed back at `9ee9a94`, not yet PASS.** Commit writes only `code/src/swarmsim/core/`, three new `test_core_*` files and the ROLE2 seat row. Orchestrator re-run in the macOS venv: `cd code && .venv/bin/python -m pytest -q tests/unit/test_core_invariants.py tests/integration/test_core_acceptance.py tests/integration/test_core_c0.py` printed `33 passed in 2.30s`, and the full suite `cd code && .venv/bin/python -m pytest -q` printed `495 passed in 47.91s` (462 before M05). Still open in the definition of done: five CI jobs on the pushed commit. Raised by ROLE2 and reproduced by the orchestrator: `copy.deepcopy` and `pickle` of a `Quantity` both raise `AttributeError: Quantity is immutable` (proposed IF-8, severity for the owner) |
| 11 | 2026-12-09 | owner (CI report); ROLE5; orchestrator | **M05 closed** (DECISION_LOG 60). ROLE5's independent review at `b24a439` gave PASS on every row ([review](docs/qa/P2_M05_INDEPENDENT_REVIEW_2026-12-09.md)): 33 passed, 24 of 27 mutants killed. CI on `b6b2fc2`: five of five jobs green, owner-reported, not read in the sandbox. `git merge-base --is-ancestor 9ee9a94 b6b2fc2` succeeds, and `git diff --stat b6b2fc2 HEAD -- code/` lists only `units.py` and `test_units_copy.py`. Orchestrator re-run at `dc84f04`: `cd code && .venv/bin/python -m pytest -q` printed `510 passed in 48.43s`. IF-8: ROLE5 PASS, but CI not yet run on a commit that contains it, so it stays open. F-15 with IF-5 handed to ROLE6 |
| 12 | 2026-12-10 | owner (CI report); orchestrator | **IF-8 closed** (DECISION_LOG 65). CI run 48370350902: every job green including `t18-container`, owner-reported, not read in the sandbox. `git merge-base --is-ancestor b24a439 origin/main` succeeds; `origin/main` = `0947a67`, assumed to be the run's head. ROLE5's IF-8 PASS is at `b24a439` (15 passed, 15 of 15 mutants caught). **F-15 and IF-5 not closed:** the container verdict needs the `t18-container` job log (DECISION_LOG 63), which has not been pasted. **P2 not complete.** |
| 13 | 2026-12-10 | owner (CI log); ROLE5; orchestrator | **F-15 and IF-5 closed** (DECISION_LOG 66), with R5-6 and R5-8. The run's head is `0947a6746a539c81ea2b4e7492dd5ba566d95778`, from the owner's paste. The t18-container log shows `nproc = 1`, `nproc without OMP vars = 2`, `sched_getaffinity = 2`. The live pool is openblas with `num_threads` 1 (`Haswell`; main `SkylakeX`). The T-18 file gives `8 passed in 12.53s` with no skip, including `PASSED tests/unit/test_blas_pools.py::test_refuses_a_real_multithreaded_live_pool`. The full suite gives `518 passed`. The main seed 1 digest is `131524bd…8130` twice, and the digest gate passed. ROLE5 container verdict PASS (F-15 review §12). R5-15 closed by DECISION_LOG 67. **Phase 2 COMPLETE with carried items** (DECISION_LOG 68; [close report](reports/PHASE_P2_CLOSE_REPORT.md)) |
| 14 | 2026-12-10 | ROLE3; ROLE5; orchestrator | **D-8 closed** (DECISION_LOG 83) after three ROLE5 reviews (FAIL 73, FAIL 79, PASS 82). The R5-44 formula was checked by the orchestrator against central-difference Jacobians. IMapProvider 1.1 with `deployment_plan` (89); ISimulator 1.1 recorded (83), 1.2 returned (90) |
| 15 | 2026-12-10 | ROLE2; ROLE5; orchestrator | **M22 PASS locally** (DECISION_LOG 91). Export of `ea6c16f`: CL-17 tests `24 passed`; ROLE5 mutation M3 `1 failed, 20 passed` (caught by u9c). ROLE5 review PASS at `25b8203`. CI OPEN (owner) |
| 16 | 2026-12-10 | ROLE3; ROLE5; orchestrator | **M02 PASS locally** (DECISION_LOG 94). First review FAIL on R5-61 (shallow copy of m, 92); fix `f6b5fa8` verified on an export (600 passed, 3 skipped; reverted fix caught, 93); re-review PASS at `2c0fb83`. CI OPEN (owner) |
| 17 | 2026-12-10 | owner (push); ROLE4; orchestrator | **First P3 CI.** Run 48555078512 red (no-skip rule, ros-floor hypothesis; 100); fix `65e26c3`, Linux 1.0 digest captured by run 48557059081 and recorded `9bb0b65`; run 48558856971 green on every job (101). Rows 2 and 6 PASS. T1-3 option A (99) |
| 18 | 2026-12-10 | ROLE3; ROLE5; orchestrator | **All P3 module rows PASS.** M23 and M04 (104), CL-18 after a FAIL on R5-86 (102, 103), M03 after review and fix round (105, 106); CI green on `c6ec784`. Row 7 blocked on the owner's class R values |
| 19 | 2026-12-10 | owner; orchestrator | **Class R set; row 7 unblocked.** ε_free 0.01, ε_occ 0.05, D_round 20, count (3) tolerance 0.05 (one-sided 95 % Clopper–Pearson), k_r every 20 steps from 0 (107 (a)). Spacing = D_round leaves no stale entry: round tags, test u6, harness at spacings 20/21/40 (107 (b)). T1-3 A marked provisional (107 (c)); M03 closure rule stated (107 (d)). Row 7a to ROLE4 |
| 20 | 2026-12-11 | ROLE4; ROLE5; orchestrator | **Row 7a PASS.** B2/B3 through `run_episode` at `c2593ad`; ROLE5 PASS `9398c75` (R5-103..114); export `655 passed, 1 skipped`; CI 48655020847 green. 0–1 of 29 rounds converge under rule 8 on the ENG-0 channel: D_round basis withdrawn for that channel (108) |
| 21 | 2026-12-11 | ROLE2; ROLE5; orchestrator | **CL-17 rule 8 amended** (109): agreement of live replicas judged by M25; two review rounds PASS (`e175b62`, `3d1143d`), fixes `69b0db4`, `e90db7a`. R5-119 corrects 108 (a). D_round re-decision with the owner |
| 22 | 2026-12-11 | ROLE3; ROLE4; ROLE5; ROLE6; orchestrator | **Row 7 items recorded (110, 111).** Class R set corrected to team-proposed, provisional (110). R5-125 option A at `3921eb6`, re-check PASS `2bb7365`. CAL-MAPC-1 at `6bba419`/`d68e50a`, review PASS `c523758`. Register `87e485e`. Clean export of `d68e50a`: `684 passed, 1 skipped`; doccheck 10/10. No CI read |
| 23 | 2026-12-11 | owner (CI report); orchestrator | **Rows 7 and 8 closed** (112). CI run 48788333133 on `2aaa958`: doc 4 s, security 11 s, ros-floor 44 s, reference-platform 6 min 11 s (first real run), dev 19 min 56 s, t18-container 7 min 23 s. The repository is public since 2026-12-11. R5-142 carried |
