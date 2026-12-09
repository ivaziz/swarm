# P2 Independent Review: F-15 (Critical) with IF-5 (Major)

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-09. **Commit reviewed:** `4f3c0f7`. **Mode:** A (code), with a reading of the code against the specification.

**Contracts.** [P2_BRIEFS](../../implementation/P2_BRIEFS.md) §4 and ownership row 2. Acceptance criterion: frozen design row T-18 ([MS1_STAGE_A_FROZEN_DESIGN_v2](MS1_STAGE_A_FROZEN_DESIGN_v2.md), line 40) and its three named mutants. Specification: [ENVIRONMENT_PLAN](../../implementation/ENVIRONMENT_PLAN.md) §5.3 and §5.4; [ERROR_CONFIG_LOGGING](../../architecture/ERROR_CONFIG_LOGGING.md) §4.4; D6.

The hand-back figures were not taken on trust. Every figure below was produced by the reviewer with the command shown. The reviewer did not use ROLE6's import hook. Mutants were textual edits to fresh scratch copies of `code/` outside the repository.

## 1. Verdicts

| Item (P2_BRIEFS §4 definition of done) | Verdict | Evidence |
|---|---|---|
| M25 header carries the live `threadpool_info()` report (pool identities and reported counts), not only the four variables (closes IF-5) | **PASS** | `run.run_episode` passes the snapshot that the check returned to `make_header`, and the header stores it as `environment.blas_pools`. With a real OpenBLAS loaded (one thread), the written `header.json` equals an independent `threadpool_info()` read (`True`) and names `openblas`, `/opt/miniconda3/lib/libopenblasp-r0.3.31.dylib`, version `0.3.31` and `num_threads` 1. On the plain macOS venv the report is `[]`, see R5-8. Mutants HDR-1, T18-2c and T18-3a are killed |
| A test drives a multi-threaded live pool and shows that start-up refuses it | **PASS** on this machine; the container re-run is OPEN (owner) | The mock test (one pool at 4 threads) passes. The in-suite real-pool test skips on this Mac because `threadpool_info()` returns `[]` here. The reviewer reproduced the real case by hand (§2.3): OpenBLAS at `num_threads` 8 was refused, and the error names exactly that pool |
| A test shows the refusal comes before any numerical-library call | **PASS**, with finding R5-5 | The profiler recorded `['CHECK'] total 1` before the refusal (§2.3). From interpreter start, swarmsim's own code makes 0 NumPy or SciPy calls before the check. All 1,425 such calls before the check come from NumPy and SciPy's own import (§2.4). The oracle does not observe import time: MOV-5 survives (R5-5) |
| The three T-18 mutants, a removed check and a check moved after the first numerical call are each caught | **PASS**, with finding R5-5 | 19 mutants (§3). Every non-equivalent mutant of the three frozen kinds is killed by the suite. So are all three removed-check mutants and the three checks moved inside `run_episode`. MOV-4 (a numerical call in `run.main`) is killed only by the real-pool test, so only in the container. MOV-5 (a numerical call at import time) survives everything |
| Behaviour without threadpoolctl (runtime lock, robot side) is stated and tested, or recorded as a CL-n | **PASS** (code and test); the §5.3 wording is OPEN (ROLE1, CL-15) | `test_without_threadpoolctl_...` hides the module. It shows that `live_pool_report()` is `None`, that only the variables are checked, and that the header records `blas_pools: null`. ABS-1 (`[]` instead of `None`) is killed. §5.3 still says the pool list is "neither returned nor recorded" and still carries the IF-5 "Disagreement" item. Both are now false, so CL-15 must be recorded (§4) |
| Full suite green | **PASS** (macOS venv); container OPEN (owner) | 515 passed, 1 skipped. The skip is the real-pool test (§2.1) |
| doccheck 10 of 10 | **PASS** | `python3 tools/doccheck.py`: 10 PASS lines, exit 0, before and after this review's edits |
| Register rows F-15 and IF-5 updated with the command and its output | **PASS** | Both rows carry the oracle command and "5 passed, 1 skipped". The reviewer reproduced that figure |
| Close condition: ROLE5 re-runs T-18 on the reference container | **OPEN (owner)** | `docker version` gives `permission denied while trying to connect to the docker API at unix:///Users/aziz/.docker/run/docker.sock`. Commands for the owner are in §6 |
| Close condition: CI green on all five jobs | **OPEN (owner)** | Not readable from the sandbox (`gh` fails TLS, as for F-20 and M05) |
| Skip in the real-pool test cannot hide a failure on the reference platform | **PASS** | §2.5 |
| ROLE6's claim for seed 1, `train` 0: digest moved, metrics unchanged | **PASS**, with finding R5-6 | §2.6 |

## 2. Commands and real output

All runs used the macOS venv: Python 3.14.0, NumPy 2.5.5, threadpoolctl 3.8.0, arm64.

### 2.1 Oracle, streams tests, full suite

```
cd code && .venv/bin/python -m pytest -q -rs tests/unit/test_blas_pools.py
SKIPPED [1] tests/unit/test_blas_pools.py:154: no live BLAS/OpenMP pool above one thread on this platform: []
5 passed, 1 skipped in 4.64s
cd code && .venv/bin/python -m pytest -q -rs tests/unit/test_streams.py
18 passed in 0.60s
cd code && .venv/bin/python -m pytest -q -rs -p no:cacheprovider tests
SKIPPED [1] tests/unit/test_blas_pools.py:154: no live BLAS/OpenMP pool above one thread on this platform: []
515 passed, 1 skipped in 52.09s
```

### 2.2 Live report on this machine

`threadpoolctl.threadpool_info()` in the venv returns `[]`: threadpoolctl 3.8.0 lists no pool for Apple Accelerate.

### 2.3 Real multi-threaded pool refused (reproduced by hand, read-only)

Scratch probe `realpool.py`, started with the four variables unset. It loads `/opt/miniconda3/lib/libopenblasp-r0.3.31.dylib` with `ctypes.CDLL`, then sets the variables to `"1"`, then runs `run.main` under the reviewer's own `sys.setprofile` hook. The hook records NumPy and SciPy C calls and Python frames, and the entry into `require_single_threaded_blas`.

```
env -u OMP_NUM_THREADS -u OPENBLAS_NUM_THREADS -u MKL_NUM_THREADS -u VECLIB_MAXIMUM_THREADS PYTHONPATH=src \
  .venv/bin/python $TMPDIR/r5/realpool.py configs/engineering_v0.toml /opt/miniconda3/lib/libopenblasp-r0.3.31.dylib
independent threadpool_info(): [{"internal_api": "openblas", "filepath": "/opt/miniconda3/lib/libopenblasp-r0.3.31.dylib", "num_threads": 8}]
outcome: RuntimeError: thread pools use more than one thread: [{'user_api': 'blas', 'internal_api': 'openblas', 'num_threads': 8, ... 'architecture': 'neoversen1'}]
error names exactly the busy pools: True
events before refusal: ['CHECK'] total 1
```

The library was only loaded, never written. Its SHA-256 was `07c45280…3fec4` both before and after.

### 2.4 Numerical calls before the check, from interpreter start

Scratch probe `importprobe.py`. A profiler is installed before `import swarmsim.run` and records every NumPy or SciPy C call until the check is entered.

```
total numpy/scipy C calls before check: 1425
of which called from swarmsim source: 0
by phase: Counter({'import': 1425})
BLAS-like names: ['numpy.dot']
```

Every call happens while NumPy, SciPy and their submodules are imported. A library's own import cannot come after the check, because threadpoolctl sees only loaded libraries. A second probe (`lateload.py`) shows that no native extension module is loaded after the check during a seed 1 run (`native modules at check: 122 loaded after check: 0`). So the checked snapshot covers every pool the run can use, and mutant HDR-2 is equivalent today.

### 2.5 The skip cannot hide a failure on the reference platform

- `.github/workflows/ci.yml` job `main` (reference-platform) builds `code/Dockerfile`. That file has `COPY . .` of `code/`, and `.dockerignore` excludes no tests. The job then runs `python -m pytest -q -rs -p no:cacheprovider tests` in `/work`, so `tests/unit/test_blas_pools.py` is collected.
- Lines 47–55 fail the step when the last summary line contains `skipped`, `xfailed`, `xpassed`, `deselected`, `error`, `failed` or `no tests ran`, or does not start with `N passed`.
- threadpoolctl 3.8.0 is in `code/requirements/research.lock` (line 927), so the `importorskip` calls cannot skip in the container.
- The test unsets the four variables only in its subprocess. The OpenBLAS of the Linux NumPy and SciPy wheels then starts at the CPU count. If a container ever saw one CPU, the test would skip and the job would fail. The failure mode is safe.
- The other jobs tolerate skips. `dev` (macos-15-intel) and `ros-floor` (no threadpoolctl installed) can skip this test, which is why the T-18 evidence must come from `main`.

### 2.6 Seed 1, `train` 0

The HEAD source was run against the parent `a3d7f58`, whose `code/src` was exported with `git archive` to scratch. Both runs used the same venv and the same configuration.

```
HEAD 4f3c0f7   digest 808d701d18661728c13d4441eea4ef67f6349e202be8027354777be756f049d1
parent a3d7f58 digest 37320f083da1d6b8fcd7999be22d20590f2ae60004796a89bb7c1fa4b23edfaf
both: coverage 0.9839609483960948, distance_total 704.5, energy_total 8642.684562921257, msgs_sent 350,
      msgs_delivered 76, n_real 4, n_decoy 4, n_confirmed 0, msgs_dropped_receiver_dead 0
HEAD repeated: digest 808d701d…49d1
main.jsonl identical modulo run_id (2026 lines); ground_truth.jsonl identical modulo run_id (2984 lines)
```

ROLE6's figures are confirmed. The digest moves because the header gains `environment.blas_pools` and because `code_version` (the source hash) changes `run_id`.

**Host dependence (R5-6).** `Monitor.digest()` hashes the canonical header, and the header now holds `threadpool_info()` unchanged. That includes `filepath` (the install location) and OpenBLAS's `architecture` (the CPU kernel detected on the host). To show this, the reviewer ran the same code, configuration and seed twice with the one-thread OpenBLAS preloaded, changing only `OPENBLAS_CORETYPE`:

```
OPENBLAS_CORETYPE=NEOVERSEN1  digest 11e8561d8d2e09b40cb9fca079c5579fddbc740d6c8b93fb763ec955eb96c0c3  architecture 'neoversen1'
OPENBLAS_CORETYPE=ARMV8       digest 21b66d1ed5951002663796f1ced66548f78122a52cd7854b6782f4777545b65f  architecture 'armv8'
cmp main.jsonl: identical; cmp ground_truth.jsonl: identical (raw, run_id included)
```

ENVIRONMENT_PLAN §5.4 requires that runs with the same (commit, config hash, master seed, image digest) give byte-identical log hashes. DECISION_LOG 49 records digests as build identities. The same reference image, run on two runner CPUs that OpenBLAS classifies differently, now gives two digests even when every record is identical. GitHub-hosted runners do not guarantee one CPU model. The CI determinism step stays green, because its three runs share one host. ERROR_CONFIG_LOGGING §4.4 item 6 ("same header, same log hash") still holds, since the header itself differs. This breaks a recorded rule, §5.4, so it is raised as a finding and not as a note.

## 3. Mutation checks

The driver is `$TMPDIR/r5/mutate.py`. For each mutant it makes a fresh copy of `code/` without `.venv` and `results`, applies one textual edit (asserted to match exactly once), and runs `pytest -q tests/unit/test_blas_pools.py tests/unit/test_streams.py` in that copy. The driver confirmed that `swarmsim` was imported from the copy. The column "Real pool" re-runs the §2.3 probe against the same copy. This is what the in-suite real-pool test does in the container.

| ID | Mutation | Suite (macOS) | Real pool |
|---|---|---|---|
| base | none | 23 passed, 1 skipped | refused, `['CHECK']` only |
| T18-1a | live report forces `num_threads` 1 (check and header see 1) | **killed**, 2 failed | **killed** (not refused) |
| T18-1b | header writes every pool at 1, check sees the truth | survives | refused (equivalent: a header exists only when every live count is already 1) |
| T18-1c | check ignores counts up to 8 | **killed**, 2 failed | **killed** |
| T18-2a | live report drops the first pool | **killed**, 2 failed | **killed** |
| T18-2b | live report drops the last pool | **killed**, 3 failed | **killed** |
| T18-2c | header drops the last pool only | **killed**, 1 failed | refused (header-only) |
| T18-2d | check skips `blas` pools | **killed**, 1 failed | **killed** |
| T18-3a | header count +1 on the last pool | **killed**, 1 failed | refused (header-only) |
| T18-3b | report count +1 on every pool | **killed**, 2 failed | **killed** (error names other counts) |
| REM-1 | live refusal removed | **killed**, 2 failed | **killed** |
| REM-2 | whole start-up call removed from `run_episode` | **killed**, 3 failed | **killed** |
| REM-3 | variable refusal removed | **killed**, 3 failed | refused (live check) |
| MOV-1 | check after `Simulator(config)` | **killed**, 2 failed | **killed** (3 `numpy.array` first) |
| MOV-2 | check after `sim.reset` | **killed**, 2 failed | **killed** |
| MOV-3 | `np.linalg.inv(np.eye(3))` before the check in `run_episode` | **killed**, 2 failed | **killed** |
| MOV-4 | the same call in `run.main` before `run_episode` | **survives** | **killed** (`eye`, `zeros` first) |
| MOV-5 | the same call at module level in `simulator.py` (import time) | **survives** | **survives** (R5-5) |
| HDR-1 | header gets `None` for the pools | **killed**, 2 failed | refused (header-only) |
| HDR-2 | header takes a second, fresh snapshot | survives | refused (equivalent today, §2.4) |
| ABS-1 | threadpoolctl absent reported as `[]`, not `None` | **killed**, 1 failed | refused |

**Score.** On the macOS suite, 15 of 19 mutants are killed. T18-1b and HDR-2 are equivalent under the current code. The real-pool path, which runs in the container, also kills MOV-4. MOV-5 is the one non-equivalent survivor, and it is raised as R5-5. ROLE6's "10 of 10" is consistent with this, but their mutant set contains no import-time or `run.main` placement.

## 4. Reading against the specification, and CL-15

- **T-18 wording.** "Before numerical-library use" is read here as before any numerical call made by swarmsim code. The library's own import cannot be placed after the check, because threadpoolctl inspects loaded libraries only. The oracle's docstring states the same scope. It begins observing at the entry point, which leaves the import-time gap in R5-5.
- **Snapshot identity.** The header records the very list the check judged: `environment_info` makes shallow `dict` copies of scalar-valued entries. A missing `num_threads` counts as 1 in the check, and the header keeps the dict as reported.
- **Callers.** `pilot_p6.main` calls the check and discards the result. Its output has no M25 header, so §5.3 "writes the report into the M25 log header" does not apply there.
- **CL-15.** The exact proposed text is not in the repository; it went to ROLE1 in ROLE6's hand-back. The reviewer judged the behaviour that the F-15 register row says CL-15 will state. Every statement there matches the code: one snapshot is checked and returned, the header records it as `environment.blas_pools`, the value is `null` where threadpoolctl cannot be imported, and the variables are always checked. Wording that matches the code exactly must also state four points that the row does not cover:
  1. `[]` is a real report and means that threadpoolctl saw no supported pool. On macOS arm64 with threadpoolctl 3.8.0, Accelerate is not listed, so on the development machine the refusal rests on the four variables alone (R5-8).
  2. The entries are `threadpool_info()` dicts unchanged, including the host-dependent `filepath`, `version` and `architecture`. The decision on R5-6 must be written into the same item.
  3. A pool without `num_threads` counts as 1. The current item says this and it must stay.
  4. Only `swarmsim.run` writes a header. `pilot_p6` checks and records nothing.

  The "Disagreement (IF-5)" item must be removed or marked resolved, and the sentence "neither returned nor recorded" must go. ENVIRONMENT_PLAN was not edited by the reviewer.
- **API_SIGNATURES.md.** `code/tests/qa_independent/API_SIGNATURES.md` still lists the old return type of `require_single_threaded_blas`, the old `environment_info` and `make_header` signatures, and no `live_pool_report`. The file is generated mechanically as a QA input and is not among the files this brief lets ROLE5 write, so it is raised as R5-7 and not changed.

## 5. Findings

| ID | Raised | Stage | Severity | Finding | What remains | Owner | Status |
|---|---|---|---|---|---|---|---|
| R5-5 | 2026-12-09 | P2 F-15 review | Minor | The T-18 oracle starts observing at the run entry point. A NumPy call at swarmsim import time (MOV-5) precedes the check and passes all six tests and the real-pool path. A NumPy call in `run.main` before `run_episode` (MOV-4) is caught only by the real-pool test, which runs only in the container. Today swarmsim makes 0 numerical calls before the check (§2.4) | Add one fresh-process test that profiles from before `import swarmsim.run` and asserts that no NumPy or SciPy call whose calling frame is in `swarmsim` source precedes the check. Run the mock refusal test through `run.main`, so MOV-4 is caught on every platform. Optional: assert that no native module loads after the check | ROLE6 | open |
| R5-6 | 2026-12-09 | P2 F-15 review | Major | The digest now depends on the host: `environment.blas_pools` keeps `threadpool_info()` unchanged, including `filepath` and OpenBLAS `architecture`. Two runs with identical code, configuration, seed and records gave digests `11e8561d…c0c3` and `21b66d1e…b65f` when only the detected core type changed. This breaks ENVIRONMENT_PLAN §5.4 (same commit, config hash, seed and image digest give identical hashes) across runner CPUs, and the digest is no longer a build identity (DECISION_LOG 49) | ROLE1 decides through a CL-n. Either keep host-dependent fields out of the hashed header, or out of the digest (for example, hash a copy without `filepath` and `architecture` and log them in full), or amend §5.4 to add the host CPU class to the identity tuple. ROLE6 implements. Decide before F-15 closes, because this fix introduced it | ROLE1, then ROLE6 | open |
| R5-7 | 2026-12-09 | P2 F-15 review | Low | `code/tests/qa_independent/API_SIGNATURES.md` lists the pre-F-15 signatures: `require_single_threaded_blas -> dict`, `environment_info(blas)`, `make_header(..., blas)`, and no `live_pool_report` (CONSISTENCY_AUDIT E58) | Regenerate the file mechanically from HEAD, or record it as frozen at the MS1 baseline with a note naming the commit | ROLE1 (assign) | open |
| R5-8 | 2026-12-09 | P2 F-15 review | Minor | On macOS arm64 (threadpoolctl 3.8.0, NumPy with Accelerate), `threadpool_info()` returns `[]`. The live check therefore checks nothing on the development machine, and the header's `[]` cannot be told apart from "no pools exist". Only the four variables protect Accelerate there | State it in CL-15 (§4 point 1). Alternatively, record in the header which pools threadpoolctl cannot see, by platform. The reference container is not affected | ROLE1 (CL-15 text) | open |

None of these is Critical. R5-6 is a new defect introduced by the fix under review. The reviewer recommends resolving it together with CL-15, before F-15 closes. Whether it blocks closure is the Orchestrator's decision.

## 6. Commands for the owner: T-18 on the reference container

Run these from the repository root at a commit that contains `4f3c0f7`, on a Docker host with at least two CPUs:

```
docker build --platform linux/amd64 -t swarm-ref code
docker run --rm --platform linux/amd64 swarm-ref nproc
docker run --rm --platform linux/amd64 swarm-ref python -c "import json, threadpoolctl; print(json.dumps(threadpoolctl.threadpool_info()))"
docker run --rm --platform linux/amd64 swarm-ref python -m pytest -q -rs -p no:cacheprovider tests/unit/test_blas_pools.py
docker run --rm --platform linux/amd64 swarm-ref python -m pytest -q -rs -p no:cacheprovider tests | tail -n 3
docker run --rm --platform linux/amd64 swarm-ref python -m swarmsim.run --config configs/engineering_v0.toml --seed 1 --family train --index 0
```

- **PASS** requires all of the following: `nproc` is at least 2; the pool list is non-empty, with every `num_threads` equal to 1 (the image pins them); the T-18 file reports `6 passed` with no `skipped`; and the full suite's last line is `N passed` with nothing skipped.
- A `skipped` line in the T-18 run means that the real-pool case did not run. That is not a PASS. Re-run it with more CPUs given to Docker.
- The last command's digest may differ from the CI digest on a different CPU (R5-6). This is expected until R5-6 is decided, and it is not a T-18 failure.

CI: report the five job results for the pushed commit that contains `4f3c0f7`.

## 7. Scope note

The reviewer fixed nothing. `streams.py`, `run.py`, `monitoring.py` and the T-18 tests belong to ROLE6, ENVIRONMENT_PLAN §5.3 changes only through a CL-n recorded by ROLE1, and `API_SIGNATURES.md` is not a ROLE5 file. The scratch probes and the mutant copies are in `$TMPDIR/r5/` and are not part of the repository.

**Can F-15 with IF-5 close?** Not yet. The smallest unblock is for the owner to run the §6 container commands and report CI. ROLE1 then records CL-15 and decides R5-6.
