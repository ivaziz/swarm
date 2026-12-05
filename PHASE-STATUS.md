# Phase Status (Phase 0 and Phase 1)

**Last updated:** 2026-12-06, after loop round 4 (owner approvals: guard rule for a container recipe, Docker, network, git; [DECISION_LOG](DECISION_LOG.md) entry 32). **Scope:** Phase 0 (design documentation) and Phase 1 (Python simulation foundation, `code/`) only. No later phase was started.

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
| Phase 1 | 31 | 1 | 0 | 16 | 0 | The simulator is built and verified on the locked Python 3.14 environment. The reference container and the CI are now fully defined. **MS1 cannot be recorded yet**: rows 1, 8, 13 and 15 need the first container build and CI run (your push), row 2 needs the two platforms compared, and row 14 needs the independent QA reviewer (§5). |

## 2. Evidence (round 4, 2026-12-06)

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
| A1 | Bit-identical logs on the reference container | BLOCKED (first build only) | Recipe `code/Dockerfile` done; CI `main` runs the determinism check inside it; needs your push (§5, item 1) |
| A2 | Metrics agree across platforms | BLOCKED | Needs the container run; then the container's and the Mac's metrics are compared |
| A1a, A11 | Bit-identical logs and determinism test on the development machine | PASS | same seed `8024b770…` twice, other seed `eee0cca9…` |
| A3, A4, A6, A7, A9, A10, A12, A5, A16 | POSG mapping; statistics; seed sensitivity; validator; MAV-2a; KS tests; logging schema; B1 on all families; v_sim | PASS | within the 386 passing tests |
| A8, A13 | CI `ros-floor`, `main`, `dev` green | BLOCKED (CI result only) | Workflow complete; needs your push and the first result (§5, item 1) |
| A14 | Independent QA | BLOCKED | Reviewer not chosen (§5, item 2); does not stop anything else |
| A15 | Python 3.14, hash-locked locks, container | BLOCKED (container run only) | Venv and locks done (wrapt 2.5.2); recipe done |
| A17 | MS1 recorded | BLOCKED | See §1 |
| T1.1, T1.2 | Environment; CI | BLOCKED (first build and CI result) | as A15, A13 |
| T1.3 … T1.15 | All other Phase 1 tasks | PASS | tests pass |
| P1-1, P1-4 | Deliverables (container, CI); independent QA | BLOCKED | as A15, A13, A14 |
| P1-2 | Precondition: MS0 and T1-2 | WAIVED (D1) | Global approval suffices |
| P1-3 | Phase 1 test set | PASS | 386 passed |
| D-1, D-2, D-3, D-6, D-10, D-11 | MS0; input register; status files; repository; task owners; pilot P-6 | PASS | DECISION_LOG 23, 27, 29–31 |
| D-4, D-5 | Versions, locks, container by digest | BLOCKED (container run only) | Base digest pinned in `code/Dockerfile` |
| D-7 | CI green on the repository | BLOCKED (CI result only) | §5, item 1 |
| D-8 | Freeze IMapProvider with the SLAM sub-team | BLOCKED | SLAM sub-team, before Phase 3 |
| D-9 | QA tests before code | Deviation recorded (D4) | Counted under BLOCKED with A14 |

Reasoning for D-10 (owner left it to the orchestrator): superseded for completed tasks (a list written now would describe a plan that never existed); the remaining tasks are listed with owners in [PROJECT_STATUS §6](PROJECT_STATUS.md) (DECISION_LOG 29). Pilot P-6: [P1_EXPERIMENTS](implementation/P1_EXPERIMENTS.md), P-6.

## 5. Blocked items: the exact action each needs

0. **First CI result (2026-12-06): `main` red, 385 passed, 1 failed (E36, DECISION_LOG 33). Re-frozen from CI run 47578580887 (DECISION_LOG 34); only the CI re-run after your push is pending.** The calibrated entries were frozen on macOS. The protocol requires them to be the reference platform's output, exact (ENVIRONMENT_PLAN §5.3). The test now follows the protocol; the entries must be re-frozen from the container. Run on your Mac, from `code/`:
   ```bash
   docker build --platform linux/amd64 -t swarm-ref . && \
   docker run --rm --platform linux/amd64 swarm-ref python -m swarmsim.calibration configs/engineering_v0.toml
   ```
   Send back the whole printed block, from `# CAL-PSTAGE-1` to the `c_LLR` lines. The same block appears in the CI log of the job **`reference-platform (main)`**, step **`REFERENCE CALIBRATION BLOCK`**, between the lines `----- BEGIN CALIBRATION BLOCK` and `----- END CALIBRATION BLOCK -----`, after you push. I then replace the two entries in `configs/engineering_v0.toml`, and the CI re-run must be green. The job fails if:
   - the container does not declare the reference platform;
   - the block is incomplete;
   - any test is skipped, deselected or fails.
1. **Container and CI (A1, A2, A8, A13, A15, T1.1, T1.2, D-4, D-5, D-7).** Nothing since your commit `e544c93` is committed. That includes `code/Dockerfile`, which the CI `main` job needs. In your terminal:
   ```bash
   cd ~/Desktop/swarm && git add -A && git status        # check the list: no .venv, no logs
   git commit -m "Rounds 3-4: pilot P-6, container recipe, CI in container, wrapt 2.5.2" && git push
   gh run list -R ivaziz/swarm --limit 5                  # after a few minutes
   ```
   - **GitHub Actions setting:** if no run appears, enable Actions under the repository's Settings → Actions → General. Private repositories have a monthly minutes limit, and the `dev` job on macOS uses minutes ten times faster.
   - **What to send back:** the output of `gh run list`. If a job failed, also send `gh run view <id> --log-failed`.
   - **Alternative:** the container commands of [code/README §1](code/README.md) on your Mac (build, test suite, determinism, digests), with the outputs they name.
2. **Independent QA (A14, P1-4).** Choose a human tester or a model of a different family; hand over the files listed in P1_ACCEPTANCE, "Independent review plan".
3. **SLAM sub-team (D-8).** Agree the IMapProvider 1.0 interface before Phase 3.
4. **University calendar (P0-17).** Provide the deadlines.
5. **PDFs (P0-16, P0-33).** `python3 tools/make_pdfs.py` in your terminal, then read the two PDFs before sending them.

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
