# Phase Status (Phase 0 and Phase 1)

**Last updated:** 2026-12-05, after loop round 2 (owner decisions D1–D12 applied, [DECISION_LOG](DECISION_LOG.md) entries 27–28). **Scope:** Phase 0 (design documentation) and Phase 1 (Python simulation foundation, `code/`) only. No later phase was started.

**Statuses.**

- **PASS**: checked by running a command; the evidence column gives the command and its real output.
- **WAIVED (D1)**: no longer required for the phase, by the owner's decision D1 (a global approval suffices for MS0). The item itself stays open for the owner.
- **OPEN**: not done and not blocked; it waits for the owner's answer or choice (questions in §6).
- **BLOCKED**: needs an action that cannot be done inside this session: a build outside the sandbox, a git repository, a human or a different-model reviewer, the supervisor, or the team's own tool. §5 lists the exact action.

**Abbreviations.** MS0/MS1 = Milestone 0 ("design approved") and Milestone 1 ("deterministic simulator and baseline 1 running"). CI = Continuous Integration (automatic test runs on every change). QA = Quality Assurance (tests written by someone other than the developer). BLAS = Basic Linear Algebra Subprograms (the numeric library under NumPy). POSG = Partially Observable Stochastic Game (the formal model of the system). B1 = Baseline 1 (robots that explore greedily without coordinating). SLAM = Simultaneous Localisation and Mapping. PDF = Portable Document Format. KS = Kolmogorov–Smirnov (a statistical test).

## 1. Summary

| Phase | PASS | WAIVED (D1) | OPEN | BLOCKED | FAIL | Verdict |
|---|---|---|---|---|---|---|
| Phase 0 | 22 | 5 | 3 | 3 | 0 | Complete for everything this session can do. The remaining items are the owner's T1 answers (needed only from Phase 4), the PDFs and the university calendar. |
| Phase 1 | 27 | 1 | 3 | 17 | 0 | The simulator is built and verified, now also on the locked Python 3.14 environment. **MS1 is not achieved**: the container, the CI run and the independent QA review need owner actions. One requirement (QA tests before code) is a recorded deviation. |

## 2. Evidence (round 2, 2026-12-05)

| Command | Output |
|---|---|
| `python3 tools/doccheck.py` | `files=98 reference_keys=67 labels_defined=83 catalogue_labels=83`; 10 of 10 checks PASS |
| `python3 tools/doccheck.py --selftest` | `selftest ok` |
| `python3 -I .claude/hooks/guard.py --selftest` | `Ran 18 tests ... OK` |
| `cd code && .venv/bin/python -m pytest -q -p no:cacheprovider` (CPython 3.14.0, numpy 2.5.5, scipy 1.18.1) | `373 passed` |
| same with `python3.13` / `python3` (3.11) | `373 passed` / `372 passed, 1 skipped` (the skipped test needs threadpoolctl) |
| `.venv/bin/python -m pip check` | `No broken requirements found.` |
| run without the four BLAS thread variables (D6) | `RuntimeError: BLAS/OpenMP pools must be pinned to one thread …`; with them set to 1 the run completes |
| D9 regression test against a copy in which a dead robot never revives (independent tester, scratch copy) | `1 failed`, so the test does detect a broken revival |

## 3. Phase 0 requirements

| ID | Requirement (source) | Status | Evidence |
|---|---|---|---|
| P0-1, P0-3, P0-4, P0-6, P0-7 | Signed design-review checklist and its ticked sections A, B, D, E (DESIGN_REVIEW_CHECKLIST; IMPLEMENTATION_ROADMAP Phase 0) | WAIVED (D1) | PHASE_READINESS step D-1 amended: a global approval suffices (DECISION_LOG 27) |
| P0-2, P0-5, P0-8 | Answers T1-1 … T1-7, approval of CL-1 … CL-13, values for T1-3 and T1-4 | OPEN (owner) | Not needed for Phase 0 or 1. T1-3 blocks Phase 4; T1-4 blocks Phase 8 (PHASE_READINESS D-1, §6) |
| P0-9 | MS0 recorded | PASS | DECISION_LOG 23, meets the amended step D-1 |
| P0-10 … P0-15 | Consistency audit clean; doccheck; validator self-test; symbol audits; citations; brief and closure report | PASS | doccheck 10/10; `selftest ok`; CONSISTENCY_AUDIT §12–§13 list every defect as fixed |
| P0-16, P0-33 | Regenerate the three outdated PDFs | BLOCKED | No converter of the original workflow (DECISION_LOG 22) |
| P0-17 | Map the timeline to university deadlines | BLOCKED | Needs the university calendar |
| P0-18 … P0-24 | Links, excluded-algorithm terms (CLAUDE.md rule 1), placeholders, citation keys, equation labels, Mermaid, guard self-test | PASS | doccheck 10/10; guard `OK` |
| P0-25 … P0-32 | Stale-document corrections ("Actions, not decisions") | PASS (round 1) | CONSISTENCY_AUDIT §12, E18–E25 |

## 4. Phase 1 requirements

Acceptance rows use the numbering of [P1_ACCEPTANCE](implementation/P1_ACCEPTANCE.md).

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| A1 | Bit-identical logs on the reference container | BLOCKED | No container (§5, item 1) |
| A1a, A11 | Bit-identical logs on the development machine; determinism test | PASS | digest and determinism tests pass on 3.11, 3.13 and 3.14 |
| A2 | Metrics agree across platforms | BLOCKED | Needs the reference container as the comparison platform |
| A3, A4, A6, A7, A9, A10, A12 | POSG mapping; channel statistics; seed sensitivity; validator; MAV-2a; binomial and KS tests; logging schema | PASS | within the 373 passing tests (per-row test names: round-1 report) |
| A5 | B1 runs end to end on all map families | PASS | "family" means the data partition (D11) |
| A8, A13 | CI jobs `ros-floor`, `main`, `dev` green | BLOCKED | No git repository or remote (§5, item 2). The jobs now install from the hash-locked lock |
| A14 | Independent QA | BLOCKED | Review planned (P1_ACCEPTANCE, "Independent review plan"); needs a human or a different model family (§5, item 3) |
| A15 | Python 3.14, hash-locked locks, container | BLOCKED (container only) | Venv and both locks done: `pip check` clean, 373 passed |
| A16 | v_sim recorded | PASS | B1 runs print v_sim |
| A17 | MS1 recorded | BLOCKED | Depends on A1, A2, A8, A13, A14, A15 |
| T1.1 | Environment | BLOCKED (container only) | as A15 |
| T1.2 | CI | BLOCKED | as A13 |
| T1.3 | Random streams; refuse multi-threaded BLAS at start | PASS | D6: `run_episode` refuses; threadpoolctl reads the live pools; 2 new tests |
| T1.4, T1.5, T1.13 | Validator and config hash; map generator; B1 and its coverage metric | PASS | Documents now match the code (D8, D11, D7) |
| T1.6, T1.10, T1.11, T1.12, T1.15 | Kinematics and sensor; ISimulator facade; M25 log; M04 pose; v_sim | PASS | unit and integration tests pass |
| T1.7 | Perception emulator | PASS | B1 inert at the engineering values recorded, no value tuned (D12) |
| T1.8 | Channel model | PASS | `CHANNELS` = map, knowledge, control (D10) |
| T1.9 | Fault injector | PASS | Revival documented, regression test detects a broken revival (D9) |
| T1.14 | Tests and fixtures | PASS | TESTING_STRATEGY §3.1 describes the existing folders; property tests required from Phase 5 (D5) |
| P1-1 | Deliverables, including environment spec and CI | BLOCKED | container and CI |
| P1-2 | Precondition: MS0 and T1-2 confirmation | WAIVED (D1) | Global approval suffices; T1-2 stays open |
| P1-3 | Phase 1 test set | PASS | 373 passed |
| P1-4 | Independent QA in the gating protocol | BLOCKED | as A14 |
| D-1 | Record MS0 | PASS | Amended step (D1), DECISION_LOG 23 and 27 |
| D-2 | Register of supervisor inputs | OPEN (owner) | The open inputs and the phases they block are listed in PHASE_READINESS §6; the register is filled when the owner answers |
| D-3 | Status files updated; doccheck exits 0 | PASS | this round |
| D-4, D-5 | Re-verify versions, install locks, container by digest | BLOCKED (container only) | Locks and interpreter done (DECISION_LOG 28); image digest missing |
| D-6, D-7 | Code repository and CI on it | BLOCKED | git outside the sandbox |
| D-8 | Freeze IMapProvider with the SLAM sub-team | BLOCKED | SLAM sub-team (needed before Phase 3) |
| D-9 | QA tests before code | Deviation recorded (D4) | Cannot be met after the fact (DECISION_LOG 27). Counted under BLOCKED in §1, together with A14 |
| D-10 | P1 task list per agent | OPEN | question Q1 |
| D-11 | Pilot P-6 started | OPEN | question Q2 |

## 5. Blocked items and the exact owner action each needs

1. **Reference container (A1, A2, A15, T1.1, D-4, D-5).** (a) Decide whether the guard in `.claude/hooks/guard.py` may allow a container recipe at `code/` (a security choice that only you can make; Claude cannot edit the guard). (b) In your own terminal, outside the sandbox, build the image from the official CPython 3.14 image, install `code/requirements/research.lock` with `--require-hashes`, record the image digest, and run the test suite inside it.
2. **CI (A8, A13, T1.2, D-6, D-7).** In your own terminal: `cd ~/Desktop/swarm && git init`, make the first commit, add a remote (for example GitHub), and push. The workflow `.github/workflows/ci.yml` then runs.
3. **Independent QA (A14, P1-4).** Choose a human tester or a model of a different family and give them the files listed in P1_ACCEPTANCE, "Independent review plan".
4. **SLAM sub-team (D-8).** Agree the IMapProvider 1.0 interface before Phase 3.
5. **PDFs (P0-16, P0-33).** Regenerate the three PDFs with the team's own converter.
6. **University calendar (P0-17).** Provide the deadlines.

## 6. Questions for the owner

- **Q1 (D-10).** A task list per agent in PROJECT_STATUS would now be a record after the fact. Add it as history, or mark the step superseded?
- **Q2 (D-11).** Pilot P-6 has a protocol but was never started. Part of Phase 1, or later?
- **Q3.** "Map family" still means the map layout in places outside the three files of D11: ABLATION_STUDIES line 18, TESTING_STRATEGY line 13, STRATEGY_EVOLUTION line 81, TEST_PLAN SCN-13. Rename them too?
- **Q4.** The research lock pins a pre-release, `wrapt==2.6.0.dev1` (through formulaic, a statsmodels dependency). It is listed as known issue WRAPT in PROJECT_STATUS. Keep it until the next deliberate lock upgrade?
- **Q5.** Small wording left as found: SOFTWARE_INTERFACES §9 writes the `step` return as a tuple; SUPERVISOR_PROPOSAL §34 and line 162 use older notation.

## 7. Round log

| Round | Date | Agents | Result |
|---|---|---|---|
| 1 | 2026-12-05 | Requirements → Planning → Coding → Testing | 8 stale-document defects fixed (E18–E25); 0 FAIL |
| 2 | 2026-12-05 | Owner's answers served as requirements and plan; orchestrator coded; independent Testing agent | D1–D12 applied; environment built (locks, Python 3.14); defects E26–E28 fixed. Testing: 21 PASS, 1 FAIL (two out-of-date files: code/README, PROJECT_STATUS). FAIL fixed and re-checked: doccheck 10/10, 373 passed |
