# Decisions Needed

**For:** the project owner. **Prepared:** 2026-11-29, from section 5.2 of [PROJECT-OVERVIEW.md](PROJECT-OVERVIEW.md) and from the files each row names (passages and code re-read for this sheet).

**What this is.** Section 5.2 of the overview lists 13 conflicts that need the project owner. Twelve are real choices and are written up below as **D1 … D12**. These are numbers of this sheet only, a project label, not an acronym. They are **not** the approved design decisions 1–29 of `DESIGN_DECISIONS.md`, which this sheet always writes in words ("design decision 29"). The thirteenth (the outdated Portable Document Format (PDF) files) is work, not a choice, and is listed under [Actions, not decisions](#actions-not-decisions) with the stale documents.

**What blocks other work.**
- D1 blocks Phase 4 and Phase 8: the reward ordering and the error-rate costs are among the supervisor answers it asks for.
- D2, D3 and D4 block milestone 1 ("deterministic simulator and baseline 1 running", MS1) and therefore every phase after Phase 1.
- The other eight block no phase, but four of them (D6, D7, D8, D10) change code or a reported number and are cheaper to settle now than later.

**Reading time.** About 25 minutes.

## Order to answer in, and why

1. **D1** first. It fixes which supervisor answers exist, and every later choice is made under that scope.
2. **D2 → D3 → D4.** The environment decision (D2) decides whether the continuous-integration jobs (D3) can use locked packages. The quality-assurance decision (D4) is the last milestone-1 item and only makes sense once D2 and D3 are known.
3. **D5** after D2: property tests need the Hypothesis package, which can only be installed once D2 restores package access.
4. **D6** after D2: its full fix uses the threadpoolctl package from the same locked environment.
5. **D7, D8, D9, D10, D11** are independent of each other. Answer them before more results are reported. D7 changes a reported number, and D11 renames a term used in reported results.
6. **D12** last. It depends on perception data from Phase 8 and does not change anything now.

---

## D1. Milestone 0 was recorded without the signed checklist and the Tier-1 answers

- **Where it is:** `implementation/PHASE_READINESS.md` line 434 (day-one step D-1, a project label, not an acronym) against `DECISION_LOG.md` line 29 (entry 23).
- **The conflict in one paragraph:** The readiness plan says milestone 0 ("design approved", MS0) is recorded together with the signed design-review checklist and the outcome of each Tier-1 supervisor question (T1-1 … T1-7, a project label, not an acronym). Decision-log entry 23 records milestone 0 on the user's confirmation alone and states that neither the signed checklist nor the individual outcomes were provided. Both cannot stand: either the step is complete or the record is.
- **What depends on it:** the approval status of clarifications CL-1 … CL-13 (a project label, not an acronym), which the Phase 1 code already relies on (for example CL-13, the error-rate design). The reward ordering (T1-3) is needed by Phase 4. The cost ratios and decoy budget (T1-4) are needed by Phase 8.
- **Option A, change the code to match the document:** No code changes. Obtain the signed `reports/DESIGN_REVIEW_CHECKLIST.md` and the seven answers, and add a new `DECISION_LOG.md` entry. The work is a supervisor meeting and one log entry. If the supervisor rejects a clarification, the affected code (for example the threshold rule in `code/src/swarmsim/config.py`) must change.
- **Option B, change the document to match the code:** Amend step D-1 to say that a global approval suffices, and leave T1-1 … T1-7 open. This is one paragraph, but Phase 4 and Phase 8 stay blocked anyway.
- **If one side is simply wrong:** B is not really viable. T1-3 and T1-4 must be answered before Phase 4 and Phase 8 regardless, so B only postpones the same request.
- **Does this change a result already reported, or a claim made to the supervisor?** No, unless the supervisor rejects a clarification.
- **Recommendation:** A, because the Tier-1 answers are needed anyway and the record should show what was approved.
- **Decision:** B (project owner, 2026-12-05; DECISION_LOG entry 27)
- **Notes:** ______

## D2. Development environment: Python 3.14 with locks and a container, or what exists now

- **Where it is:** `implementation/ENVIRONMENT_PLAN.md` line 114 (§3) and §4 from line 125; `implementation/TECHNOLOGY_STACK.md` line 9; against `code/README.md` line 89 and `implementation/P1_ACCEPTANCE.md` rows 1 and 15.
- **The conflict in one paragraph:** The plan requires CPython (the reference Python implementation) 3.14, two hash-locked package lists and a reference container that is the only platform on which bit-identical logs are promised. The code runs on Python 3.13.9 with unpinned packages, no lock file and no container. The package index is unreachable from the sandbox, Python 3.14 has no NumPy (Numerical Python), and the security hook blocks a `Dockerfile` (container build recipe) inside `code/`.
- **What depends on it:** milestone 1 (acceptance rows 1 and 15), D3, D5 and D6.
- **Option A, change the code to match the document:** Give the environment network access. Run `pip-compile --generate-hashes` on `code/requirements/runtime.in` and `research.in`, and create the 3.14 virtual environment. Decide whether the hook in `.claude/hooks/guard.py` may allow `code/Dockerfile`, then build and record the image digest. This is about one day of work. The risk: NumPy versions change and the stored calibration must be re-checked, because its reproducibility test compares exact numbers.
- **Option B, change the document to match the code:** Declare Python 3.13 without locks or a container as the reference. This is a few lines in two documents.
- **If one side is simply wrong:** B is not viable. Without pinned packages and a fixed platform, the reproducibility claim (identical seed gives identical logs) has no reference to hold on, so code and documents would agree while both are wrong.
- **Does this change a result already reported, or a claim made to the supervisor?** No.
- **Recommendation:** A, because milestone 1 is defined by reproducibility on a reference platform.
- **Decision:** A (project owner, 2026-12-05; DECISION_LOG entry 27)
- **Notes:** ______

## D3. Continuous-integration jobs

- **Where it is:** `implementation/ENVIRONMENT_PLAN.md` §6 (line 168 onward) against `.github/workflows/ci.yml` lines 3, 13–44.
- **The conflict in one paragraph:** The plan lists the continuous-integration (CI) jobs doc, main, dev, ros-lyrical and ros-floor, installing from the hash-locked lists. Here ros-lyrical tests the Lyrical release of the Robot Operating System 2 (ROS 2), and ros-floor tests the oldest supported Python and NumPy. `ci.yml` has doc, security, main, dev and ros-floor, with no ros-lyrical. It installs from unpinned input lists (its own header comment admits this), and it has never run, because the folder is not a git repository.
- **What depends on it:** milestone 1 (acceptance rows 8 and 13).
- **Option A, change the code to match the document:** After D2, run `git init` outside the sandbox, add a remote, switch the main and dev jobs to `--require-hashes -r requirements/research.lock`, and add ros-lyrical before Phase 11. This is about half a day of work. The risk: the first run may expose platform differences.
- **Option B, change the document to match the code:** Document the current five jobs, including the extra security job, and accept unpinned installs.
- **If one side is simply wrong:** The workflow is incomplete, not the plan. The missing ros-lyrical job is acceptable until Phase 11. The security job is a sensible addition that the plan should list.
- **Does this change a result already reported, or a claim made to the supervisor?** No.
- **Recommendation:** A, and also add the security job to `ENVIRONMENT_PLAN.md` §6.
- **Decision:** A (project owner, 2026-12-05; DECISION_LOG entry 27)
- **Notes:** ______

## D4. Quality assurance written by a separate agent after the code

- **Where it is:** `implementation/PHASE_READINESS.md` line 442 (step D-9, a project label, not an acronym); `PROJECT_ROADMAP.md` lines 37, 51 and 79; against `code/tests/qa_independent/QA_REPORT.md` and `implementation/P1_ACCEPTANCE.md` row 14.
- **The conflict in one paragraph:** The plan requires quality assurance (QA) tests written from the interface specifications before the code, by a tester who never tests its own code. In practice the developer agent wrote the code and 203 tests. Afterwards a separate artificial-intelligence (AI) agent of the same model family designed 53 cases from the specifications and wrote 167 tests, and it disclosed three deviations. The report itself calls this provisional, not human QA.
- **What depends on it:** milestone 1 (row 14).
- **Option A, change the code to match the document:** No code changes. A human tester or a different model family reviews and extends the suite, covering the gaps the report lists (vehicle occlusion of beams and camera, the fault parser, the event tie rule). This is about two to four days of work. "Tests before code" cannot be met after the fact, so record that deviation in `DECISION_LOG.md`.
- **Option B, change the document to match the code:** Amend the roadmap to accept same-family AI QA for Phase 1.
- **If one side is simply wrong:** No. This is a genuine quality-versus-time choice. Note, though, that every line of code and every test so far comes from one model family.
- **Does this change a result already reported, or a claim made to the supervisor?** No.
- **Recommendation:** A, because the shared blind spots of one model family are exactly what independent QA exists to catch.
- **Decision:** A (project owner, 2026-12-05; DECISION_LOG entry 27)
- **Notes:** ______

## D5. Test layout and property-based tests

- **Where it is:** `implementation/TESTING_STRATEGY.md` §3.1 (lines 38–49) and `implementation/ENVIRONMENT_PLAN.md` §2.3 against the folders under `code/tests/`.
- **The conflict in one paragraph:** The strategy describes test areas named unit, property, sanity, integration, scenario, regression, statistical and fixtures, with property tests written using the Hypothesis package. The code has unit, regression, validation, integration and qa_independent (independent quality-assurance tests), and no test imports Hypothesis. Hypothesis is not installed.
- **What depends on it:** the Phase 5 and Phase 7 gates, which require property tests (collective-decision safety under random network partitions, convergence of the replicated knowledge store).
- **Option A, change the code to match the document:** After D2, install Hypothesis and add the property, sanity, scenario and fixtures areas, moving the current validation tests into the matching areas. This is about one day of work plus the property tests themselves. The risk: test identifiers cited in `P1_ACCEPTANCE.md` would change.
- **Option B, change the document to match the code:** Rewrite §3.1 to the current folders, and add the property area as required from Phase 5.
- **If one side is simply wrong:** No. Folder names are a choice, but property tests themselves are not optional from Phase 5.
- **Does this change a result already reported, or a claim made to the supervisor?** No.
- **Recommendation:** B, because renaming Phase 1 folders gains nothing, as long as §3.1 keeps the Phase 5 property-test requirement.
- **Decision:** B (project owner, 2026-12-05; DECISION_LOG entry 27)
- **Notes:** ______

## D6. Runs do not refuse multi-threaded numeric libraries

- **Where it is:** `implementation/ENVIRONMENT_PLAN.md` line 155 (§5.3) against `code/src/swarmsim/run.py` lines 24 and 82, and `code/src/swarmsim/streams.py` line 83.
- **The conflict in one paragraph:** The plan says each run checks the Basic Linear Algebra Subprograms (BLAS) thread pools and refuses to start if any uses more than one thread, because multi-threaded reductions can break bit-identical logs. The code only writes the thread environment variables into the log header. The refusing function `require_single_threaded_blas` exists but is never called by a run. Only the test configuration (`code/tests/conftest.py` line 4) sets the variables, so a command-line run without them proceeds silently.
- **What depends on it:** the determinism claim for runs started from the command line, and the experiment results in `code/results/` (not affected on this machine, which ran single-threaded, but not guaranteed).
- **Option A, change the code to match the document:** Call `require_single_threaded_blas()` at the start of `run_episode` in `run.py` (one line plus a test). After D2, switch to threadpoolctl. This is under an hour of work. The risk: scripts that forget the variables fail loudly, which is the intent.
- **Option B, change the document to match the code:** Weaken §5.3 to "the header records the setting".
- **If one side is simply wrong:** Yes, the code: the safeguard was written and never wired in. B would leave the determinism guarantee unprotected.
- **Does this change a result already reported, or a claim made to the supervisor?** No.
- **Recommendation:** A, because it is one line and protects the main Phase 1 claim.
- **Decision:** A (project owner, 2026-12-05; DECISION_LOG entry 27)
- **Notes:** ______

## D7. Definition of the coverage metric

- **Where it is:** `experiments/EVALUATION_METRICS.md` line 7 (metric "exploration coverage", M-COV, a project label) against `code/src/swarmsim/run.py` lines 47–67 (`episode_metrics`).
- **The conflict in one paragraph:** The document defines coverage as the cells correctly classified free *or occupied* in the fused map, divided by the reachable cells. The code counts reachable cells that are FREE in the union of the three robots' planning grids, divided by the reachable cells. Taken literally, the document's numerator includes occupied cells, which are never reachable, so the ratio can exceed 1. Correctness of occupied cells is already measured separately as metric "map consistency" (M-MAPC), part (a), on line 18. The code's version is the sensible reading: all reachable cells are truly free, so it counts correctly known free cells.
- **What depends on it:** the coverage values already reported, and every hypothesis that uses coverage (research question 1, ablation group 1).
- **Option A, change the code to match the document:** Implement the definition as written in `run.py`. About an hour of work. It makes the metric able to exceed 1 and would change the reported 0.97–1.00.
- **Option B, change the document to match the code:** Rewrite line 7 as "reachable cells known free in the team's map ÷ reachable cells", and note that occupied-cell correctness is part (a) of map consistency. One line.
- **If one side is simply wrong:** Yes, the document. As written it is not a fraction of reachable cells.
- **Does this change a result already reported, or a claim made to the supervisor?** Under B, no: the reported 0.97–1.00 (`code/README.md` line 75, `implementation/P1_ACCEPTANCE.md` line 36) stands. Under A, yes: those values change.
- **Recommendation:** B, because the document's formula is malformed and the code matches its evident intent.
- **Decision:** B (project owner, 2026-12-05; DECISION_LOG entry 27)
- **Notes:** ______

## D8. What the configuration hash is computed over

- **Where it is:** `implementation/ENVIRONMENT_PLAN.md` line 30 against `code/src/swarmsim/config.py` lines 132–133.
- **The conflict in one paragraph:** The plan says the configuration hash is the Secure Hash Algorithm 256-bit (SHA-256) digest of the file bytes. The code hashes the canonical JavaScript Object Notation (JSON) form of the parsed configuration, so comments and layout do not change it. The experiment code builds configurations in memory, with no file at all (`code/src/swarmsim/experiments.py` lines 71, 77 and 177), so a file-byte hash cannot exist for those runs.
- **What depends on it:** the run identifier and the log header of every run.
- **Option A, change the code to match the document:** Hash the file bytes in `Config.load`, and invent a second rule for in-memory configurations. About two hours of work. It also breaks every stored digest and makes two semantically identical files hash differently.
- **Option B, change the document to match the code:** Change line 30 to "SHA-256 of the canonical JSON of the parsed configuration". One line.
- **If one side is simply wrong:** Yes, the document. It cannot cover the in-memory configurations that the experiments already use.
- **Does this change a result already reported, or a claim made to the supervisor?** No under B. Under A, all log digests change.
- **Recommendation:** B, because the code's rule is the only one that works for every configuration the project creates.
- **Decision:** B (project owner, 2026-12-05; DECISION_LOG entry 27)
- **Notes:** ______

## D9. A "dead" fault with an end time brings the robot back

- **Where it is:** `code/src/swarmsim/faults.py` lines 5–10 (docstring) and `code/src/swarmsim/simulator.py` lines 239–254, against `mathematical_model/FAILURE_RECOVERY.md` lines 63 and 86 and `experiments/ABLATION_STUDIES.md` line 17.
- **The conflict in one paragraph:** The fault format allows an end time on every fault and says an absent end time means permanent. The simulator recomputes "alive" every step from the battery and the *active* faults, so when a "dead" fault ends, the robot moves and communicates again. Its controller resumes with its old map and path. No document states this. The design does need it: the failure study includes "intermittent failure", and robot recovery is described.
- **What depends on it:** the Phase 8 fault-injection study, and the meaning of "dead" in every fault schedule.
- **Option A, change the code to match the document:** Read "dead" as permanent: reject an end time for mode "dead" in `parse_fault`, and add a separate "intermittent" mode later. About an hour plus tests. The risk: intermittent failures then need new code.
- **Option B, change the document to match the code:** Document revival in the `faults.py` docstring and in `implementation/TESTING_STRATEGY.md` §4, and add a regression test that a robot revives at the end time.
- **If one side is simply wrong:** No. This is undocumented behaviour, not an error.
- **Does this change a result already reported, or a claim made to the supervisor?** No. No reported run uses a dead fault with an end time; all of them in the tests are permanent.
- **Recommendation:** B, because the design's intermittent-failure study needs exactly this behaviour.
- **Decision:** B (project owner, 2026-12-05; DECISION_LOG entry 27)
- **Notes:** ______

## D10. A fourth channel name, "safety", in the code

- **Where it is:** `code/src/swarmsim/messages.py` line 17 against `architecture/COMMUNICATION_ARCHITECTURE.md` §1 (lines 5–11) and `reports/SUPERVISOR_PROPOSAL.md` line 212.
- **The conflict in one paragraph:** The architecture has three channels: map, knowledge and control. Emergency and failure messages travel on the control channel and bypass the budget. The code's channel list has four names (map, knowledge, control, safety). No code reads the list, and only "map" is used. The Robot Operating System 2 contract (`implementation/ROS2_INTERFACE_CONTRACTS.md` §3) also allows only knowledge and control in its message envelope.
- **What depends on it:** the message schemas of Phase 5 and the Phase 11 interface contract.
- **Option A, change the code to match the document:** Remove "safety" from `CHANNELS`, and fix the docstring wording. Ten minutes; nothing reads the list.
- **Option B, change the document to match the code:** Add a fourth channel to the architecture, the proposal and the robotics contract. This is a design change with its own budget and quality-of-service rules.
- **If one side is simply wrong:** Yes, the code: a stray name contradicting three documents.
- **Does this change a result already reported, or a claim made to the supervisor?** No.
- **Recommendation:** A, because it is a one-word fix that keeps the approved three-channel design.
- **Decision:** A (project owner, 2026-12-05; DECISION_LOG entry 27)
- **Notes:** ______

## D11. "Map family" means two different things

- **Where it is:** `experiments/EXPERIMENTAL_DESIGN.md` line 24 (§2); `experiments/PILOT_PROTOCOLS.md` lines 13 and 52; `implementation/ROS2_GAZEBO_MIGRATION.md` line 115; against `code/src/swarmsim/maps.py` line 20.
- **The conflict in one paragraph:** In the experiment design, "map family" is a layout factor (grid-like urban, irregular urban, dense occlusion). In the code, the command line, the results files and the Phase 1 documents, "family" is the data partition (train, validation, test, pilot), all made by one layout generator. The two other layouts do not exist yet.
- **What depends on it:** reported results ("validation family", "pilot family" in `implementation/P1_EXPERIMENTS.md` and `code/results/*.json`), the pilot protocols, and the Phase 10 design.
- **Option A, change the code to match the document:** Rename the partition key (for example to "partition") in `maps.py`, `simulator.py` (`Scenario.family`), the `--family` option of `run.py`, the experiments, the tests and the result files. Then add a layout parameter. About a day of work. The risk: stored results and test names change.
- **Option B, change the document to match the code:** Rename the layout factor to "map layout" in the three documents. The missing layout generators remain a task before Phase 10.
- **If one side is simply wrong:** No. Both uses are valid; only the shared word is the problem.
- **Does this change a result already reported, or a claim made to the supervisor?** Under A, the wording of reported results changes. Under B, no.
- **Recommendation:** B, because "family" as partition is already in code, results and Phase 1 reports.
- **Decision:** B (project owner, 2026-12-05; DECISION_LOG entry 27)
- **Notes:** ______

## D12. Baseline 1 confirms no target with the engineering values

- **Where it is:** `experiments/BASELINE_COMPARISONS.md` line 7 against `code/configs/engineering_v0.toml` and `implementation/P1_EXPERIMENTS.md` (experiment Q3-E1, a project label, not an acronym).
- **The conflict in one paragraph:** Baseline 1 (B1) is meant to show the value of any coordination or learning, so it should confirm some targets. With the engineering stage-score values, the separation of real targets from decoys is 2.64, below twice the sequential-test threshold (2 × 4.06). Most detections are also seen at low view quality, so baseline 1 confirmed 0 of 100 targets. The rule itself matches the document exactly. Only the parameter values make it inert, and decision-log entry 26 already forbids tuning them to make the baseline work.
- **What depends on it:** every comparison against baseline 1 on confirmations (hypothesis 6), and the Phase 8 calibration.
- **Option A, change the code to match the document:** Adopt a realistic separation now, without perception data. This invents a constant, which project rule 4 forbids.
- **Option B, change the document to match the code:** Record in `BASELINE_COMPARISONS.md` that baseline 1 is inert at the engineering values until Phase 8 perception data exist, and report detection power as the curve from experiment Q3-E1.
- **If one side is simply wrong:** Neither. A is not viable without data, because it would fabricate a parameter.
- **Does this change a result already reported, or a claim made to the supervisor?** No. "0 confirmations" is already reported in `code/README.md` line 75.
- **Recommendation:** B, because only real perception data can justify a different value.
- **Decision:** B (project owner, 2026-12-05; DECISION_LOG entry 27)
- **Notes:** ______

---

## Actions, not decisions

These items need no choice, only work. None was done in this task. *Update 2026-12-05:* all were done except the PDF regeneration, which needs the team's own converter (DECISION_LOG 22); see CONSISTENCY_AUDIT §12.

| Item | What has to be done, from what |
|---|---|
| Outdated PDF files (row 13 of the overview's table) | Regenerate `reports/SUPERVISOR_PROPOSAL.pdf` (dated 2026-11-18: it still lists CL-1 … CL-9 and the old thresholds) and `reports/EXECUTIVE_SUMMARY.pdf` from their current Markdown files. Regenerate `PROJECT_OVERVIEW_AND_ROADMAP_AR.pdf` (dated 2026-11-25: it says implementation is "0 %") from the current Markdown, with a new status section. `DECISION_LOG.md` entry 22 records that the original converter is undocumented, so the team must use its own tool. |
| `README.md` | Rewrite the line-3 banner ("No implementation code exists yet") to the Phase 1 status. Add `code/`, `docs/` and `.github/` to the repository map. |
| `implementation/IMPLEMENTATION_ROADMAP.md`, `PHASE_READINESS.md`, `TESTING_STRATEGY.md`, `TEST_PLAN.md`, `ENVIRONMENT_PLAN.md` | Replace each line-3 status line that says no implementation or no tests exist. In `PHASE_READINESS.md` line 18, note that the code lives in `code/` (`DECISION_LOG.md` entry 24). |
| `implementation/SOFTWARE_INTERFACES.md` line 100 | State that `reset` returns a full step result, not only initial observations. |
| `reports/MATH_DESIGN_PACKAGE.md` line 3, `SUPERVISOR_HANDOFF.md` line 4, `PHASE_0A_CLOSURE_REPORT.md` line 3 | Add a dated "superseded by decision-log entry 23" note. |
| `reports/SUPERVISOR_PROPOSAL.md` | Update the status (line 4), the thresholds (line 163, add the division by the number of robots), and the formulas on lines 89, 124 and 176 to the current mechanism files. |
| `PROJECT_STATUS.md` | Refresh the checker numbers (line 39), the quality-assurance row (line 76) and §6 "Next Execution Steps" (lines 78–81). |
| `project_management/OPEN_RESEARCH_QUESTIONS.md` line 35 | Correct α_W (the team false-confirmation bound) to α_err/(1 − β_err/N), where α_err and β_err are the team error requirements and N is the number of robots. |
| `RESEARCH_PROGRESS_LOG.md` line 33 | Change "Before Phase 1" to "Before Phase 3". |
