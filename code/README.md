# swarmsim: Phase 1 Simulation Foundation

Python package for Phase 1 of [IMPLEMENTATION_ROADMAP](../implementation/IMPLEMENTATION_ROADMAP.md): a deterministic 2-D urban simulator with its configuration, calibration, logging and baseline B1. It was started after MS0 ([DECISION_LOG](../DECISION_LOG.md) 23) and corrected after a self-audit (DECISION_LOG 25). Engineering decisions are in [P1_ENGINEERING_DECISIONS](../implementation/P1_ENGINEERING_DECISIONS.md).

**Status: P1 in progress, MS1 not recorded** (§5).

## 1. Running

The development environment is Python 3.13.9 with numpy 2.2.6, scipy 1.16.2, msgpack 1.1.1 and pytest 9.0.3, all preinstalled. Since 2026-12-05 the locked development environment is a CPython 3.14.0 virtual environment `code/.venv` (macOS arm64), installed from the hash-locked `requirements/research.lock` (numpy 2.5.5, scipy 1.18.1; DECISION_LOG 28, 32). The **reference platform** for bit-identical logs (ENVIRONMENT_PLAN §4 step 5, P1_ACCEPTANCE row 1) is the container `Dockerfile`: CPython 3.14.10 on linux/amd64, base image pinned by digest (DECISION_LOG 32). Its first build is pending (§5).

**Running the reference container on your Mac** (Docker Desktop; the Claude Code sandbox cannot reach Docker). From `code/`:

```bash
docker build --platform linux/amd64 -t swarm-ref .                    # 1. build (slow on Apple silicon: amd64 is emulated)
docker run --rm --platform linux/amd64 swarm-ref                      # 2. full test suite inside the container
for s in 1 1 2; do docker run --rm --platform linux/amd64 swarm-ref \
  python -m swarmsim.run --config configs/engineering_v0.toml --seed $s --family train --index 0 | grep '^digest'; done
                                                                      # 3. determinism: lines 1 and 2 equal, line 3 different
grep '^FROM' Dockerfile                                               # 4. base image digest (pinned)
docker image inspect swarm-ref --format '{{.Id}}'                     # 5. id of the image you built
```

Send back the last line of step 2, the three lines of step 3, and the outputs of steps 4 and 5. The CI `main` job runs the same steps on GitHub after a push.

```bash
cd code
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -m pytest -q tests                                                    # all tests
PYTHONPATH=src python3 -m swarmsim.run --config configs/engineering_v0.toml --seed 1 --family train --index 0
PYTHONPATH=src python3 -m swarmsim.config configs/engineering_v0.toml        # recompute the D entries
PYTHONPATH=src python3 -m swarmsim.calibration configs/engineering_v0.toml   # re-run CAL-PSTAGE-1 / CAL-CLLR-1
```

D entries and calibrated P entries are written by these tools, never by hand. Tests check both.

## 2. Traceability: Task → Specification → Code → Tests

| Task | Specification | Code | Tests |
|---|---|---|---|
| 1.3 random streams | ENVIRONMENT_PLAN §5.1, §5.3 | `streams.py` | `unit/test_streams.py` |
| 1.4 configuration, validator checks 1–4 (unknown entries rejected), MAV-3 | ERROR_CONFIG_LOGGING §3; MAV §4 | `config.py`, `configs/engineering_v0.toml` | `unit/test_config.py`, `regression` E5 |
| 1.5 map generator (exact band bounds), placement (vehicles as obstacles) | EXPERIMENTAL_DESIGN §3; decision P8 | `maps.py` | `unit/test_maps.py`, `regression` E4, `validation` (P8) |
| 1.6 kinematics (stable sinc form), energy (P1), range sensor (refined hits) | IMPLEMENTATION_ROADMAP P1 | `robot.py`, `sensors.py` | `unit/test_robot.py`, `regression` E6/E7, `validation` (exact geometry) |
| 1.7 perception emulator (P3), MAV-2a | MAV §3; TEST_PLAN §2.8 | `perception.py` | `unit/test_sensors_perception.py`, `validation` (rational MAV-2a, view quality) |
| 1.7 calibration of p_stage and c_LLR (P4) | MAV §3 | `calibration.py` | `validation` (bin means, reliability, reproducibility) |
| 1.8 channel (P2), typed messages (D17), event queue | SYSTEM_FORMALIZATION §3, §5; COMMUNICATION_ARCHITECTURE | `channel.py`, `messages.py`, `events.py` | `unit/test_channel_faults_events.py` |
| 1.9 faults, validated injection | TESTING_STRATEGY §4 | `faults.py` | `unit/test_channel_faults_events.py`, `regression` E3 |
| 1.10 ISimulator 1.0, ground-truth tap, MapGeometry | SOFTWARE_INTERFACES §9 | `simulator.py` | `integration/test_p1_acceptance.py`, `regression` E1/E2 |
| 1.11 M25 (delivery outcomes, bytes per channel/type) | ERROR_CONFIG_LOGGING §4 | `monitoring.py` | `unit/test_monitoring_b1.py`, `regression` E1 |
| 1.12 M04 minimal | MODULE_SPECIFICATIONS M04; D15 | `robot.py` (`estimate`) | `unit/test_robot.py` |
| 1.13 B1 with evidence-based map adapter (P5, P7, E13) | BASELINE_COMPARISONS B1 | `baselines/b1.py`, `run.py` | `unit/test_monitoring_b1.py`, `regression` E13, `validation`, `integration` |
| 1.15 v_sim | PILOT_PROTOCOLS §0 | `run.py` | printed by the B1 end-to-end test |

Equation labels implemented: **MAV-2a** (emulator side and binned calibration) and **MAV-3** (as a D rule). No other label belongs to P1.

## 3. Test Evidence (2026-11-28, development machine)

`python3 -m pytest -q tests` reports **370 passed** (2026-11-28, after DECISION_LOG 26). *Update 2026-12-05 (DECISION_LOG 27–29):* 386 passed on the Python 3.14 environment and on 3.13; 385 passed and 1 skipped on 3.11 (the skipped test needs threadpoolctl). The counts below are those of 2026-11-28:

| Area | Tests |
|---|---|
| unit | 107 |
| regression | 28 |
| validation | 55 |
| integration | 13 |
| qa_independent (written by a separate QA agent) | 167 |

Before the corrections, the regression tests E1–E7 were run on the unfixed code, and 16 of 19 failed. E13 also failed on all four families before its fix. E14, E15 and E16 failed before their fixes too.

**Independence.** The 203 developer tests are not independent QA. The 167 tests in `tests/qa_independent/` were designed from the specifications by a separate agent before it saw the API (`QA_DESIGN.md`), then bound to a signatures-only API listing (`QA_REPORT.md`). That agent is an AI of the same model family, so the QA is **provisional**, not human QA. The developer tests fall into three groups:

| Group | Examples |
|---|---|
| Independent oracle (does not restate the implementation) | exact geometry of the range sensor; exact rational arithmetic for MAV-2a and for the E7 unicycle integral; TEST_PLAN fixture values for MAV-3; analytic per-bin expectations of the calibration; reliability on fresh data with a negative control; Ville-type bound for B1 false confirmations; invariants over 12 runs (no robot inside an obstacle, dead robots do not move, delivery accounting, no delivery across a partition); delivery-order independence of the map merge; hand values of the view quality and of B1's Λ |
| Spec-formula oracle (confirms the code equals the documented formula, not that the formula is right) | channel q in the binomial tests (marked in the test file), energy coefficients |
| Self-referential by nature | determinism (a run compared with itself) and the POSG mapping table |

| P1 acceptance item | Result |
|---|---|
| Identical seed ⇒ identical logs; different seed or scenario ⇒ different digest | PASS (development machine) |
| Self-reproduction in a fresh interpreter with a random hash seed | PASS |
| Bit-identity on the reference container | **NOT TESTED**: no container (§5) |
| Metric agreement across platforms within floating-point tolerance | **Informational only.** Python 3.11 with numpy 2.4.4 and Python 3.13 with numpy 2.2.6 give identical metrics except energy_total, which differs at about 1e-14 relative. The logs differ, as expected. Neither environment is the reference platform, and 3.11 is outside the supported range. |
| Each POSG element maps to a simulator component | PASS (R_i and γ belong to the learner, P4) |
| Channel statistics match the configuration | PASS |
| MAV-2a emulator rows | PASS |
| Logging schema; A19 #17 | PASS |
| Validator rejects a missing or hand-edited D entry, ENG-0 values in an evaluation config, and unknown entries | PASS |
| B1 end to end on all map families | PASS: coverage 0.97–1.00 at T_end = 300 s; 0 confirmations (see Q-SIM3) |
| `ros-floor` (Python 3.12 with NumPy 1.26) | **NOT TESTED**: no such interpreter is installed |

**v_sim:** about 155–230 simulated seconds per wall-clock second (B1, 3 robots, 48×48 cells). This is slower than before, because the range hits are now refined by bisection. It was measured on single runs and not profiled beyond that.

## 4. Known Results that Change Earlier Statements

- The earlier B1 coverage (0.66) was an artifact of the defect E13 in the first map adapter. The corrected value is 0.97–1.00.
- With the view-quality emulator (P3) and the ENG-0 stage-score means, the largest single-detection LLR is about 1.75, below A^SPRT = 4.06. B1 therefore confirms no target. This is a consequence of the parameter values, not a defect, and it is open as Q-SIM3.

## 5. Not Done in P1, and Why

| Item | State | What is missing |
|---|---|---|
| 1.1 Python 3.14 venv, hash-locked locks, reference container | PARTLY DONE | Python 3.14 venv and both hash-locked locks done (DECISION_LOG 28, 32). Container recipe `Dockerfile` written (DECISION_LOG 32); its first build runs in the CI `main` job or on the owner's Mac. |
| 1.2 CI | REPOSITORY PUSHED, RESULT NOT READ (2026-12-05, DECISION_LOG 31) | `.github/workflows/ci.yml` defines doc, security, main, dev and ros-floor. The repository `github.com/ivaziz/swarm` was created and pushed by the owner (DECISION_LOG 31). The main job builds the reference container and runs the suite and the determinism check inside it; dev installs from `research.lock` with `--require-hashes` (DECISION_LOG 27, 32). Missing: a push of the current work and the first CI result. |
| Independent QA | PROVISIONAL | Separate-agent QA done (167 tests, finding F-1 fixed). A human or other-family tester is still needed, plus coverage of beam/camera occlusion by vehicles, the fault parser and the event tie rule. |
| Reference container | RECIPE DONE, NOT YET BUILT | `Dockerfile` written after the owner's approval of the guard change (DECISION_LOG 32). The sandbox cannot reach Docker, so the first build is the CI `main` job or the owner's Mac (commands in §1) |
| Experiments | DONE (engineering) | [P1_EXPERIMENTS](../implementation/P1_EXPERIMENTS.md): Q3-E1, Q4-E1, and pilot P-6 (`swarmsim.pilot_p6`, results `results/P6.json`). Acceptance: [P1_ACCEPTANCE](../implementation/P1_ACCEPTANCE.md) |
| MS1 | NOT RECORDED | Needs the items above |
