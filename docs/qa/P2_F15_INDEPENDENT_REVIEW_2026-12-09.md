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

## 8. Verification of CL-15 and R5-6 at `cd6c7a1` (2026-12-09)

**Commit reviewed:** `cd6c7a1` (ROLE6), against DECISION_LOG 61 (CL-15, full text in [DESIGN_DECISIONS](../../DESIGN_DECISIONS.md) §3) and 62 (R5-6). ROLE6's figures were not taken on trust. The reviewer used the same macOS venv as §2 (Python 3.14.0, NumPy 2.5.5, threadpoolctl 3.8.0, arm64) and new scratch probes in `$TMPDIR/r5b/`, outside the repository.

### 8.1 Verdicts

| Item | Verdict | Evidence |
|---|---|---|
| Scope of the code change | **PASS** | `git diff --stat 4f3c0f7 HEAD -- code/` lists only `monitoring.py` (+7 −2) and `tests/unit/test_blas_pools.py`. `streams.py`, `run.py` and `simulator.py` are byte-identical to `4f3c0f7`. The refusal is still `busy = [p for p in pools or () if p.get("num_threads", 1) > 1]` on the unprojected `threadpool_info()` result |
| R5-6: digest independent of host-only pool fields | **PASS** | §8.3. Same code, configuration and seed, with only `OPENBLAS_CORETYPE` changed, now give one digest, `4f31a749…530b`. The control on `4f3c0f7` source with the same probe still gives `11e8561d…` and `21b66d1e…` |
| R5-8: arm64 `[]` stated | **PASS** | §5.3 sub-item "Empty report" states clause (d) in full. In the venv, `threadpool_info()` returns `[]` with threadpoolctl 3.8.0 on arm64, and the plain seed 1 header holds `"blas_pools":[]` |
| CL-15 conformance, code | **PASS** | (a) the check returns `(report, pools)` and refuses on the full snapshot (REFPROJ-1 and REFPROJ-2 killed). (b) `HEADER_POOL_KEYS` = the four keys, in the reported order, and a missing key stays missing (LEAK-*, DROP-*, NULL-missing and T18-2e killed). (c) `null` without threadpoolctl (ABS-1 killed). (d) `[]` is kept as `[]`. (e) The only `make_header` caller is `run.run_episode`. `pilot_p6.main` calls the check and discards the result (`grep -rn make_header\|require_single_threaded_blas src`) |
| CL-15 conformance, ENVIRONMENT_PLAN §5.3 | **PASS**, with finding R5-9 (Low) | §8.5, clause by clause. The removed sentence and the "Disagreement" item are gone. The first bullet of §5.3 still says "writes the report into the M25 log header" without the projection (R5-9) |
| §5.4 unchanged | **PASS** | `git diff 4f3c0f7 HEAD -- implementation/ENVIRONMENT_PLAN.md` has one hunk (`@@ -165,8 +165,12 @@`) inside §5.3. §5.4 (line 196) is untouched |
| T-18: "live pool identities and their reported thread counts" | **PASS** | §8.6 |
| T-18 file, streams tests, full suite (macOS) | **PASS** | §8.2. 7 passed, 1 skipped; 18 passed; 517 passed, 1 skipped |
| T-18 mutants (frozen kinds 1 to 3), removed check, moved check | **PASS** | §8.4. 24 of 25 killed by the suite. HDR-2 is equivalent (§2.4). MOV-4 and MOV-5 are unchanged (R5-5) |
| Seed 1, `train` 0 | **PASS** | Digest `9e6ca9fd…ad1c`. Metrics equal DECISION_LOG 48 |
| Close condition: T-18 in the reference container | **OPEN (owner)** | Not runnable from the sandbox (§1). The commands are restated in §8.7 |
| Close condition: CI green on all five jobs | **OPEN (owner)** | Not readable from the sandbox |

### 8.2 Commands and real output

```
cd code && .venv/bin/python -m pytest -q -rs -p no:cacheprovider tests/unit/test_blas_pools.py
SKIPPED [1] tests/unit/test_blas_pools.py:187: no live BLAS/OpenMP pool above one thread on this platform: []
7 passed, 1 skipped in 7.56s
cd code && .venv/bin/python -m pytest -q -rs -p no:cacheprovider tests/unit/test_streams.py
18 passed in 0.60s
cd code && .venv/bin/python -m pytest -q -rs -p no:cacheprovider tests
SKIPPED [1] tests/unit/test_blas_pools.py:187: no live BLAS/OpenMP pool above one thread on this platform: []
517 passed, 1 skipped in 54.65s
```

ROLE6's counts are confirmed. The skip is the same real-pool test as in §2.1.

### 8.3 R5-6 re-run: `OPENBLAS_CORETYPE` (read-only OpenBLAS)

The probe `$TMPDIR/r5b/digest_host2.py` preloads the library with `ctypes.CDLL`, prints the live `architecture`, runs `run.main` for seed 1, `train` 0, and prints the header's `blas_pools`. The same command was run for each core type. Only the variable changed:

```
cd code && OPENBLAS_CORETYPE=<NEOVERSEN1|ARMV8> OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src .venv/bin/python $TMPDIR/r5b/digest_host2.py configs/engineering_v0.toml \
  $TMPDIR/r5b/o2_<ct> /opt/miniconda3/lib/libopenblasp-r0.3.31.dylib
NEOVERSEN1  live architecture "neoversen1"  digest 4f31a7494dc95575c471da82a8544af29023314b947a3d6186b57a3ad7ac530b
ARMV8       live architecture "armv8"       digest 4f31a7494dc95575c471da82a8544af29023314b947a3d6186b57a3ad7ac530b
header pools (both): [{"internal_api": "openblas", "num_threads": 1, "prefix": "libopenblas", "user_api": "blas"}]
cmp main.jsonl, ground_truth.jsonl, header.json: identical (all three)
control, same probe, PYTHONPATH=<git archive 4f3c0f7>/code/src:
NEOVERSEN1  digest 11e8561d8d2e09b40cb9fca079c5579fddbc740d6c8b93fb763ec955eb96c0c3
ARMV8       digest 21b66d1ed5951002663796f1ced66548f78122a52cd7854b6782f4777545b65f
```

The control reproduces the two §2.6 digests exactly, so the probe is sensitive to the defect, and `cd6c7a1` removes it. `/opt/miniconda3/lib/libopenblasp-r0.3.31.dylib` was only loaded. Its SHA-256 was `07c452800c36252488bfef7a0a40e2c59cdd75c19b8356c3a0205eccd823fec4` before the first run, between runs, and after the last mutant run.

Seed 1, `train` 0 on the plain venv, with the four variables set to `"1"`: `python -m swarmsim.run --config configs/engineering_v0.toml --seed 1 --family train --index 0` gives digest `9e6ca9fdd4e0b553335ef8c9a691d53f4a087a06f63914d3485d0d3897acad1c`, coverage 0.9839609483960948, distance_total 704.5, energy_total 8642.684562921257, msgs_sent 350, msgs_delivered 76, n_real 4, n_decoy 4, n_confirmed 0. These are the DECISION_LOG 48 metrics. Without the variables the run is refused (`RuntimeError ... pinned to one thread`), as specified.

### 8.4 Mutation checks

The driver is `$TMPDIR/r5b/mutate2.py`, the same method as §3. Each mutant gets a fresh copy of `code/`. The driver applies one textual edit, asserts that it matched exactly once, and asserts that `swarmsim` is imported from the copy (`pyproject.toml` sets `pythonpath = ["src"]`). It then runs `pytest -q tests/unit/test_blas_pools.py tests/unit/test_streams.py` and the §2.3 real-pool probe against that copy. The baseline result is 25 passed, 1 skipped, and the real-pool probe is refused with `['CHECK']` only.

| ID | Mutation | Suite (macOS) | Real pool |
|---|---|---|---|
| T18-1a | live report forces `num_threads` 1 | **killed**, 3 failed | **killed** |
| T18-1b | header writes every pool at 1 | **killed**, 1 failed (the pool without `num_threads` gains the key) | refused (header-only) |
| T18-1c | check ignores counts up to 8 | **killed**, 2 failed | **killed** |
| T18-2a | live report drops the first pool | **killed**, 4 failed | **killed** |
| T18-2b | live report drops the last pool | **killed**, 4 failed | **killed** |
| T18-2c | header drops the last pool | **killed**, 2 failed | refused (header-only) |
| T18-2d | check skips `blas` pools | **killed**, 1 failed | **killed** |
| T18-2e | header reverses the pool order | **killed**, 2 failed | refused (header-only) |
| T18-3a | header count +1 on the last pool | **killed**, 1 failed | refused (header-only) |
| T18-3b | report count +1 on every pool | **killed**, 4 failed | **killed** |
| LEAK-fp | `filepath` added to `HEADER_POOL_KEYS` | **killed**, 3 failed (including the digest test) | refused |
| LEAK-arch | `architecture` added | **killed**, 3 failed (including the digest test) | refused |
| LEAK-ver | `version` added | **killed**, 3 failed | refused |
| LEAK-all | header keeps the whole pool dict | **killed**, 3 failed | refused |
| DROP-prefix | `prefix` not kept | **killed**, 3 failed | refused |
| DROP-num | `num_threads` not kept | **killed**, 2 failed | refused |
| NULL-missing | a missing key is written as `null` | **killed**, 1 failed | refused |
| REFPROJ-1 | the refusal decides on the projected list | **killed**, 1 failed | **killed** |
| REFPROJ-2 | the snapshot is projected before the check and returned projected | **killed**, 1 failed | **killed** |
| REM-1 | live refusal removed | **killed**, 2 failed | **killed** |
| REM-2 | whole start-up call removed | **killed**, 3 failed | **killed** |
| MOV-3 | NumPy call in `run_episode` before the check | **killed**, 2 failed | **killed** |
| HDR-1 | header gets `None` | **killed**, 4 failed | refused |
| HDR-2 | header takes a second, fresh snapshot | survives | refused (equivalent, §2.4) |
| ABS-1 | threadpoolctl absent reported as `[]` | **killed**, 1 failed | refused |

**Score.** 24 of 25 are killed by the macOS suite. The survivor, HDR-2, is equivalent today (§2.4). MOV-4 and MOV-5 were not re-run: `run.py`, `streams.py` and `simulator.py` are unchanged since `4f3c0f7`, so R5-5 stands as raised. ROLE6's "26 mutants, 24 killed" is consistent with this.

Two kills rest on narrower ground than their names suggest:

- **REFPROJ-1 and REFPROJ-2.** The projection keeps `num_threads`, so a refusal on the projected list gives the same refuse-or-start decision. Only the error text differs: it no longer names the pool exactly as `threadpool_info()` reports it. The test that kills both asserts `repr([busy[2]]) in str(err)`. CL-15 (a) is therefore enforced through the error message. Today that is the only observable difference.
- **T18-1b.** This mutant is killed only by the extra pool without `num_threads` in `test_header_drops_the_host_dependent_pool_keys`. For pools that report a count, it stays equivalent, as in §3.

Neither is a defect.

### 8.5 ENVIRONMENT_PLAN §5.3 against CL-15, clause by clause

| CL-15 clause | §5.3 text at `cd6c7a1` | Match |
|---|---|---|
| (a) returns the four-variable report and the checked snapshot. The refusal uses the full snapshot. Refused if any `num_threads` > 1, and a missing key counts as one thread | "Asserted and recorded": "It returns the four-variable report and the `threadpool_info()` snapshot it checked." "Refusal": same words as CL-15 | yes |
| (b) `environment.blas_pools` keeps only the four keys. `filepath`, `architecture`, `version` and every other key are dropped because they are host-dependent (R5-6) | "Header": same keys, same exclusions, same reason, plus "in the order `threadpool_info()` returns them" and a reference to §5.4 | yes. The added order clause matches the code and the T18-2e kill, and narrows nothing in CL-15 |
| (c) `null` without threadpoolctl, and only the variables are checked | "No threadpoolctl" | yes |
| (d) `[]` is a real report. On macOS arm64 with Apple Accelerate, threadpoolctl (3.8.0) returns `[]`, and the four variables are the only guard (R5-8) | "Empty report": same statement, with version 3.8.0 | yes. Reproduced: threadpoolctl 3.8.0, arm64, `[]` |
| (e) only `swarmsim.run` writes a header | "Writers" | yes (§8.1) |
| Removals: "neither returned nor recorded" and the IF-5 "Disagreement" item | Both are absent | yes |
| Tag | `[SUPERVISOR]`, with "supervisor approval pending" | yes, the same tag as the CL-15 row |

**Residual (R5-9, Low).** The first bullet of §5.3 (unchanged text, S11) still says each run "writes the report into the M25 log header". After CL-15 the header holds the projection, not the report. The "Asserted and recorded" item further down says this correctly, so the two bullets do not contradict each other outright. A reader of the first bullet alone would expect `filepath` and `version`. CL-15 did not ask for this bullet to change, so it is not a conformance failure.

### 8.6 T-18 is still met by the four kept keys

T-18 asks for "the live pool identities and their reported thread counts". The kept keys are `user_api` (the API class), `internal_api` (the implementation: `openblas`, `mkl`, `openmp` and so on) and `prefix` (the library name), which together name the pool, and `num_threads`, which is the reported count. The keys are kept per pool, in the reported order, with nothing omitted. The frozen mutant kinds 2 and 3 are killed in the header (T18-2c, T18-2e, T18-3a). In the test on a real run, the header equals the projection of an independent `threadpool_info()` read. On this machine that read is `[]`. With real OpenBLAS (§8.3), the header pool names `blas`, `openblas`, `libopenblas` and 1.

One limit follows from (b) and is accepted by DECISION_LOG 62: two pools with the same three identity keys, such as two copies of one library at different paths, can no longer be told apart in the header. The refusal still checks both pools. When it refuses a busy pool, its error message prints that pool's full report, including `filepath`.

### 8.7 Commands for the owner (changed: expected counts)

Run these from the repository root at a commit that contains `cd6c7a1`, on a Docker host with at least two CPUs. The commands are the same as in §6. The pass criteria have changed:

```
docker build --platform linux/amd64 -t swarm-ref code
docker run --rm --platform linux/amd64 swarm-ref nproc
docker run --rm --platform linux/amd64 swarm-ref python -c "import json, threadpoolctl; print(json.dumps(threadpoolctl.threadpool_info()))"
docker run --rm --platform linux/amd64 swarm-ref python -m pytest -q -rs -p no:cacheprovider tests/unit/test_blas_pools.py
docker run --rm --platform linux/amd64 swarm-ref python -m pytest -q -rs -p no:cacheprovider tests | tail -n 3
docker run --rm --platform linux/amd64 swarm-ref python -m swarmsim.run --config configs/engineering_v0.toml --seed 1 --family train --index 0
```

**PASS** requires all of the following:

- `nproc` is at least 2.
- The pool list is non-empty, and every `num_threads` is 1.
- The T-18 file reports **`8 passed`**, with no `skipped`.
- The last line of the full suite is `N passed`, with nothing skipped.

The §6 note on the R5-6 digest no longer applies. The last command's digest should now be the same on any runner CPU of the same image. If it differs from the CI digest of the same commit, report it as a finding.

CI: report the five job results for a pushed commit that contains `cd6c7a1`.

**Can F-15 with IF-5 close?** Everything that can be checked outside the container passes. The remaining items are the owner's container run (§8.7) and CI on all five jobs. R5-9 (Low) does not block closure.

## 9. Review of the CI job `t18-container` at `1a82a2a` (2026-12-09)

**Commit reviewed:** `1a82a2a` (ROLE4), `.github/workflows/ci.yml`, against DECISION_LOG 63 and the §8.7 PASS criteria. This is a design and code review. Docker and CI cannot be reached from the sandbox. The shell, YAML and threadpoolctl behaviour below was run locally. Scratch files are in `$TMPDIR/r5c/`, outside the repository.

**Verdict: FAIL.** As written, the job cannot go green: the live-pool step fails on every runner (R5-11). The commit also removes the failure exit from the `main` job's determinism check (R5-10). Once both are fixed, the design of the job is valid evidence for the T-18 container items of F-15 and IF-5. R5-12 (Low) does not block.

### 9.1 Verdicts

| Item | Verdict | Evidence |
|---|---|---|
| 1. Every §8.7 command present, each gating its criterion | **FAIL** (R5-11) | All six commands are present as steps. The `nproc` ≥ 2, T-18 no-skip, suite no-skip and digest gates are correct (§9.2). The live-pool step cannot pass, because it reports `[]` (§9.3). The defect is in §8.7's own command 3, which ROLE4 copied correctly |
| 2. The real-pool test meets a multi-threaded pool in the container | **PASS** (by reading, not run on Linux) | §9.4 |
| 3. "N passed" not pinned to 8 | **PASS**, with finding R5-12 (Low) | §9.5 |
| 4. Cross-runner digest check | **PASS** as a gate, with a stated limit | §9.6 |
| 5. `needs: main` and ROLE4's claim about the calibration test | `needs: main` is correct. ROLE4's claim is stale | The re-freeze was done in DECISION_LOG 34, and the owner reported `main` green on `a6142ae` (DECISION_LOG 57) and `b6b2fc2` (DECISION_LOG 60). `needs: main` is still required, to read `needs.main.outputs.seed1`. If `main` fails, `t18-container` shows as skipped, not green. That is a fail-safe outcome |
| 6. `main` behaviour unchanged apart from the output | **FAIL** (R5-10, Major) | §9.2 |
| 7. YAML and shell | **PASS** | Ruby Psych parses the file. It finds the jobs `doc, security, main, t18-container, dev, ros-floor`, `needs: "main"`, `outputs: {seed1: ${{ steps.det.outputs.seed1 }}}` and `env MAIN_SEED1`. All 19 `run:` blocks pass `bash -n`. actionlint and shellcheck are not installed. `swarmsim.run` prints exactly one `^digest` line (`grep -c` gives 1), so `seed1=$a` is a valid one-line `GITHUB_OUTPUT` entry |

### 9.2 Shell semantics (items 1 and 6)

GitHub runs `shell: bash` as `bash --noprofile --norc -eo pipefail {0}`. Under `-e`, a failing command in an `&&` list does not stop the shell unless it is the last command in the list. In the parent commit, the list `test -n "$a" && test "$a" = "$b" && test "$a" != "$c"` was the last line of the step, so its status was the step's status. `1a82a2a` appends `echo "seed1=$a" >> "$GITHUB_OUTPUT"` after it. Reproduced with the same flags (bash 3.2 here; the rule is POSIX and the same in bash 5):

```
a=[digest x] b=[digest y] c=[digest z]: parent-shape exit 1, 1a82a2a-shape exit 0
a=[digest x] b=[digest x] c=[digest x]: parent-shape exit 1, 1a82a2a-shape exit 1
a=[digest x] b=[digest x] c=[digest z]: parent-shape exit 0, 1a82a2a-shape exit 0
```

Two seed-1 runs that disagree (row 1) now pass the `main` step and export the first digest. Only a seed-1 equal to seed-2 (the last `test`) still fails it. This is the ENVIRONMENT_PLAN §5.4 gate of the reference-platform job, and "CI green on all jobs" is an F-15 close condition. An empty `$a` is still caught, because `a=$(d 1)` takes the status of `grep` under `pipefail`.

The `t18-container` steps are correct in this respect. Each gate ends in `|| { echo "::error::…"; exit 1; }` or is a single command, and `docker run … | tee` keeps pytest's exit status under `pipefail`. The suite and T-18 steps use the same summary-line check as `main`, which the owner has seen work (DECISION_LOG 57, 60).

### 9.3 The live-pool step reports `[]` (R5-11)

`threadpoolctl.threadpool_info()` lists only libraries that are already loaded in the process (threadpoolctl 3.8.0 docstring: "Return a list with all the supported libraries that have been found"; it walks the loaded shared objects). The step imports only `json, sys, threadpoolctl`, and threadpoolctl does not import NumPy. Run locally with read-only OpenBLAS:

```
venv:   import json, sys, threadpoolctl -> threadpool_info() = []   'numpy' in sys.modules = False
miniconda python, threadpoolctl 3.8.0 copied to $TMPDIR/r5c/tp:
  before ctypes.CDLL(libopenblasp-r0.3.31.dylib): []
  after:                                          [('openblas', 8)]
```

In the container, the step will print `[]` and `sys.exit(1)` on `p` being empty. The job stops there, before T-18 runs. The same mistake is in the reviewer's own §6 and §8.7 command 3, so the §8.7 criterion "the pool list is non-empty" was not achievable with the §8.7 command. **Corrected command 3:** `python -c "import json, numpy, scipy, threadpoolctl; print(json.dumps(threadpoolctl.threadpool_info()))"`, which is the order the `main` job's "Record the platform" step already uses. A run loads both libraries, so this is also the pool set that a run's check sees. The OpenBLAS library was only loaded. Its SHA-256 stayed `07c45280…fec4`.

### 9.4 The real-pool test in the container (item 2)

- `code/Dockerfile` sets `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` and `VECLIB_MAXIMUM_THREADS` to `"1"`. `streams.BLAS_THREAD_VARS` is exactly these four. The test builds the subprocess environment as `{k: v for k, v in os.environ.items() if k not in streams.BLAS_THREAD_VARS}`, so the subprocess imports NumPy and SciPy with none of them set. It then sets them to `"1"` only after BLAS is loaded. The workflow `env:` block does not reach `docker run`, because no `-e` is passed. ROLE4's reasoning holds.
- Default size. With no variable set, OpenBLAS (pthreads) took 8 threads on this machine. Setting each variable to `1` on its own gave 1 thread: `OPENBLAS_NUM_THREADS`, `GOTO_NUM_THREADS`, `OPENBLAS_DEFAULT_NUM_THREADS` and `OMP_NUM_THREADS` all did. On Linux, OpenBLAS sizes its default pool from the CPUs available to the process. That claim comes from reading the OpenBLAS source (`get_num_procs`, which uses the affinity mask); it was not run on Linux here. The NumPy 2.5.5 and SciPy 1.18.1 manylinux wheels bundle their own pthreads OpenBLAS (`scipy_openblas`), so with `nproc` ≥ 2 at least one pool starts above one thread.
- Other variables. `GOTO_NUM_THREADS` and `OPENBLAS_DEFAULT_NUM_THREADS` are not in `BLAS_THREAD_VARS`, and either one would hold the pool at 1. The Dockerfile sets neither. The official `python:*-slim` base image is not known to set them, but its ENV could not be inspected offline. This is fail-safe: if either is present, the real-pool test skips, and the job's no-skip gate fails. It cannot produce a false PASS.
- The `nproc` ≥ 2 gate is necessary but not sufficient. The binding gate is "no `skipped`" on the T-18 step, and that gate is in place.

### 9.5 Pinning the T-18 count (item 3)

The no-skip gate already catches the case that matters, a skipped real-pool test. An unpinned `N passed` still lets the job go green if the real-pool test is deleted, renamed out of collection or marked to deselect by name inside the file. The file would then report `7 passed`. §8.7 asks for `8 passed`, and DECISION_LOG 63 says only "passes with no skip", so the job enforces less than §8.7. Pinning the count to 8 would break on every legitimate new T-18 test. The robust gate is to name the test: run with `-rA` and require the line `PASSED tests/unit/test_blas_pools.py::test_refuses_a_real_multithreaded_live_pool`. This does not invalidate the evidence, because ROLE5 gives the verdict on the pasted log, where the count is visible (DECISION_LOG 63). Raised as R5-12 (Low).

### 9.6 What the cross-runner digest shows (item 4)

`main` and `t18-container` run on separate VMs. Each builds the image itself from the digest-pinned base and the hash-locked research lock. Equal digests show that two independent builds of the reference image, on two machines, give the same seed 1, `train` 0 log. That is ENVIRONMENT_PLAN §5.4 across runners.

The comparison is evidence for R5-6 only if the two runners' OpenBLAS `architecture` values differ. `filepath` and `version` are fixed by the image, so the CPU is the only host field R5-6 concerns. Hosted runners often share one CPU model. In that case an equal digest shows nothing about R5-6, whose evidence stays the mock test and the reviewer's `OPENBLAS_CORETYPE` probe (§8.3). Both logs print the live `architecture`: `main` in "Record the platform", and `t18-container` in "Live pools" once R5-11 is fixed. Whether the comparison was informative can therefore be read from the pasted logs, and ROLE5 will state it in the verdict.

A difference across CPU models would not by itself prove that R5-6 has returned. OpenBLAS and NumPy choose kernels by CPU, and a different kernel can change rounding. Either way, a differing digest is a §5.4 finding, as §8.7 already says, and the job correctly fails on it.

### 9.7 Findings

| ID | Severity | Owner | Finding | Fix the owner can start from |
|---|---|---|---|---|
| R5-10 | Major | ROLE4 | `1a82a2a` appends the `GITHUB_OUTPUT` line after the `&&` list in `main`'s determinism step, so two disagreeing seed-1 runs no longer fail the step (§9.2) | End the list with `\|\| { echo "::error::determinism check failed"; exit 1; }`, or write the output line before the list so that the list is last again |
| R5-11 | Major | ROLE4 (job); ROLE5 (§8.7 text, corrected in §9.3) | The live-pool step imports no NumPy or SciPy, so `threadpool_info()` returns `[]` and the step fails on every runner. The job cannot go green (§9.3) | Change the step's import to `import json, sys, numpy, scipy, threadpoolctl` |
| R5-12 | Low | ROLE4 | The T-18 step accepts any `N passed`, so a deleted or deselected real-pool test leaves the job green with 7 (§9.5) | Add `-rA` and require the `PASSED …::test_refuses_a_real_multithreaded_live_pool` line |

**Can the job be pushed as evidence?** Not yet. The smallest unblock is two one-line edits by ROLE4: R5-10 and R5-11. ROLE5 then re-reads the diff, and the owner pushes and pastes the `main` and `t18-container` logs. In the meantime, the owner should use the corrected §9.3 command 3 instead of §8.7's if running by hand.

## 10. Re-review of the fixes at `80d6616` (2026-12-09)

**Commit reviewed:** `80d6616` (ROLE4), `.github/workflows/ci.yml`, the fixes for R5-10, R5-11 and R5-12. Docker and CI cannot be reached from the sandbox. Everything below was run locally. Scratch files are in the session scratchpad, outside the repository.

**Verdict: PASS** on all three findings, with one new Low finding (R5-13) in the reviewer's own §9.3 text. It does not block. **[PROPOSED]** Once `main` and `t18-container` are green on a pushed commit that contains `80d6616`, the two jobs are valid evidence for the T-18 container items of F-15 and IF-5. The limits are stated in §10.2.

### 10.1 Verdicts

| Item | Verdict | Command and real output |
|---|---|---|
| R5-10 | **PASS** | The step's tail ran under `bash -eo pipefail -c` with `d()` replaced by fixed values: a≠b gives `exit=1 output=[]`. a=b≠c gives `exit=0 output=[seed1=digest x]`. a=b=c gives `exit=1 output=[]`. An empty a gives `exit=1 output=[]`. A `d()` whose `grep '^digest'` finds nothing stops the step at `a=$(d 1)` with `exit=1`. The `GITHUB_OUTPUT` line is written only when the gate passes |
| R5-11 | **PASS** | The step imports `json, sys, numpy, scipy, threadpoolctl`, which matches `main`'s "Record the platform" step. Importing NumPy loads NumPy's OpenBLAS, so the list is not empty on the Linux wheels. This was not run on Linux. On this macOS arm64 venv the list is `[]` with or without the imports (Accelerate, R5-8), so the step cannot be tested here. It fails closed if the list is empty. See R5-13 for the SciPy pool |
| R5-12 | **PASS** | `.venv/bin/python -m pytest -q -rs -rA -p no:cacheprovider tests/unit/test_blas_pools.py` in `code/` prints `PASSED tests/unit/test_blas_pools.py::test_refuses_a_real_multithreaded_live_pool`-shaped lines in the short summary, for example `PASSED tests/unit/test_blas_pools.py::test_header_drops_the_host_dependent_pool_keys`. On this machine the real-pool test itself skips (`SKIPPED [1] tests/unit/test_blas_pools.py:187: no live BLAS/OpenMP pool above one thread on this platform: []`). The last line is still the count line: `7 passed, 1 skipped in 8.39s`. That line is what the `tail -n 1` gate needs. Node IDs are relative to the rootdir, which is the directory that holds `pyproject.toml` (`[tool.pytest.ini_options]`). The image has `WORKDIR /work` and `COPY . .` from the `code/` context, and `.dockerignore` does not exclude `tests/` or `pyproject.toml`. So the container prints the same `tests/unit/…` path. No other test name in the file has the grep string as a prefix (`grep -n 'def test_'`) |
| Whole file | **PASS** | Ruby Psych parses the file and finds the jobs `doc, security, main, t18-container, dev, ros-floor`, with `main.outputs = {seed1: ${{ steps.det.outputs.seed1 }}}` and `t18-container.needs = main`. All 19 `run:` blocks pass `bash -n` (19 ok, 0 failures). `git diff c04ea83 80d6616 -- .github/workflows/ci.yml` changes four things in `main`: `outputs: seed1`, `id: det`, the `\|\| { …; exit 1; }` clause, and the `GITHUB_OUTPUT` line. Nothing else in `main` changed |

### 10.2 Is the green pair valid evidence (question b)

Yes, for the T-18 container items, which are §8.7 commands 1 to 5: `nproc` ≥ 2, live pools listed with every `num_threads` 1, T-18 with no skip and the real-pool test named as `PASSED`, the full suite with no skip, and the cross-runner digest. Each step is a gate that fails closed, and §9.2 and §10.1 show this. Three limits must be stated with the verdict:

- **R5-6 across runners.** The digest comparison is informative for R5-6 only if the OpenBLAS `architecture` values printed by the two jobs differ. If they are equal, it shows only that §5.4 holds across two builds (§9.6). ROLE5 reads this from the pasted logs.
- **The SciPy pool (R5-13, Low).** `import scipy` does not import `scipy.linalg` (local check: `'scipy.linalg' in sys.modules` is `False` after `import scipy`). On manylinux, SciPy's own OpenBLAS is therefore probably not loaded by the live-pool step, and the step lists only NumPy's pool. This was not run on Linux. A run imports `scipy.stats` and `scipy.special` (`src/swarmsim/perception.py`, `calibration.py`, `experiments.py`), so its own pool check and the T-18 real-run header test do see SciPy's pool. The §9.3 sentence "this is also the pool set that a run's check sees" is therefore too strong. The step remains a valid non-empty and single-thread check of the pools it lists.
- **CI only.** These jobs are not the macOS arm64 development platform (R5-8, and the open owner decision on the dev job).

### 10.3 Findings

| ID | Severity | Owner | Finding | Fix the owner can start from |
|---|---|---|---|---|
| R5-13 | Low | ROLE5 (§9.3 text); ROLE4 (optional step change) | §9.3 says the corrected command 3 lists the pool set a run sees. `import scipy` does not load `scipy.linalg`, so SciPy's own OpenBLAS is probably missing from the live-pool step's list on Linux. A run does load it | Read the pasted "Live pools" log. If it shows one `openblas` entry where the "Record the platform" step or a run header shows two, change the import to `scipy.linalg`. This does not block the evidence |

### 10.4 Commands for the owner after the push

```
git push origin main
id=$(gh run list --workflow ci.yml --branch main --limit 1 --json databaseId -q '.[0].databaseId')
gh run watch "$id" --exit-status
gh run view "$id" --json jobs -q '.jobs[] | "\(.name): \(.conclusion)"'
gh run view "$id" --log | grep -E 'seed 1|seed 2|this runner|main job|nproc =|num_threads|architecture|passed|PASSED|SKIPPED|::error'
```

Paste the output of the last two commands. The pair is evidence only if every job, including `doc`, `security`, `dev` and `ros-floor`, is `success`.

## 11. Review of the CPU gate change at `0e2adaf` (2026-12-09)

**Commit reviewed:** `0e2adaf` (ROLE4), the CPU gate of the CI job `t18-container`, against the diagnosis in DECISION_LOG 64. Docker cannot be reached from the sandbox (`docker info`: `permission denied while trying to connect to the docker API`), so nothing here ran inside the image. The project guard refuses any command that names a remote `.c` URL, so the gnulib and OpenBLAS C sources were not read. Primary sources reached: the GNU coreutils 9.12 manual, section "nproc invocation", the coreutils `NEWS` file, and the OpenBLAS documentation (`docs/faq.md`, `docs/runtime_variables.md`, `README.md`, branch `develop`).

**Verdict: (a) diagnosis PASS, (b) gate PASS.** Two Low findings, R5-14 and R5-15. Neither blocks the push.

### 11.1 Verdicts

| Item | Verdict | Evidence |
|---|---|---|
| (a) Diagnosis | **PASS**, to be confirmed by the next run's diagnostic lines | The manual says: "If the OMP_NUM_THREADS or OMP_THREAD_LIMIT environment variables are set, then they will determine the minimum and maximum returned value respectively." For `--all` it says: "The OMP_NUM_THREADS or OMP_THREAD_LIMIT environment variables, or cgroup CPU quotas, are not honored in this case." `code/Dockerfile` sets `OMP_NUM_THREADS=1` and nothing else that `nproc` reads. Read literally, "minimum" does not explain an output of 1. The output of 1 follows only if `nproc` returns `OMP_NUM_THREADS` itself when the variable is set. This reviewer believes that is how gnulib's `num_processors` behaves, but did not read that source in this session (R5-15). The diagnosis is still the only explanation consistent with the evidence: the same 1 appeared on a GitHub runner, under emulation, on native arm64 and with `--cpus=4`, and only the image is common to all four. The step now prints `nproc without OMP vars`, which settles the point. If that line also shows 1, the diagnosis is wrong |
| (a) Other sources of 1 | None found | `NEWS` for coreutils 9.8 says "nproc now honors any cgroup v2 configured CPU quotas". The job passes no `--cpus` and no cpuset to `docker run`, so no quota or affinity mask is set. Which coreutils version the image ships was not checked (no Docker). `PYTHON_CPU_COUNT` is not set by the image and does not affect `os.sched_getaffinity` |
| (b) Gate | **PASS** | `len(os.sched_getaffinity(0))` is the CPU set the container process may run on. The OpenBLAS documentation says only that at runtime OpenBLAS "will scale down the maximum number of threads it uses to match the number of cores physically available". It does not say whether that count comes from the affinity mask, and it says nothing about cgroup quotas. **Not verified at source.** This does not affect validity, because the gate cannot make the job pass wrongly. If affinity ≥ 2 but OpenBLAS starts with one thread (a quota, for example), the real-pool test skips, and the T-18 step fails on the skip and on the missing `PASSED …::test_refuses_a_real_multithreaded_live_pool` line (§10.1). The worst case is a false fail at the gate, which only happens if OpenBLAS counted more CPUs than the affinity mask allows. The gate is an early, readable precondition. The T-18 step is the decisive check |
| Diagnostic line | **PASS** | `FROM python:3.14.10-slim@sha256:f57c…0a604` is the Debian-based official image (not `-alpine`). Coreutils `nproc` and GNU `env -u` are expected there, but this was not checked inside the image. The step was run under `bash --noprofile --norc -eo pipefail -c` with `docker` stubbed. Affinity 4 with diagnostics working: exit 0. Affinity 4 with `nproc` and `env` missing (`sh: nproc: command not found`, empty values): exit 0, so a missing tool cannot fail the step. Affinity 1: exit 1 with `::error::`. Python failing: exit 1. Affinity `abc` or empty: exit 1 (`test: integer expression expected`, then `::error::`). The `sh -c` exit status is that of its last `echo`, so it is 0. The only way the diagnostic line fails the step is if `docker run` itself fails (stub exit 125), and then the gate's own `docker run` would fail too. Nothing masks or replaces the gate |
| Whole file | **PASS** | `git diff 80d6616 HEAD -- .github` holds only this one hunk: the step name, the comment, the diagnostic line, the `sched_getaffinity` command and its `echo`. Ruby Psych parses `ci.yml`, and all 19 `run:` blocks pass `bash -n` |

### 11.2 Findings

| ID | Severity | Owner | Finding | Fix the owner can start from |
|---|---|---|---|---|
| R5-14 | Low | ROLE4 | The gate's `::error::nproc $n < 2` still says `nproc`, but `$n` is now the `sched_getaffinity` count. A failing log would point the reader back at the measure this commit removed | Change the message to `::error::sched_getaffinity $n < 2: no multi-threaded pool to refuse`. Does not block the push |
| R5-15 | Low | ROLE1 | DECISION_LOG 64 makes two claims that the cited sources do not carry. First, the quoted manual sentence says `OMP_NUM_THREADS` sets the *minimum*, which does not by itself yield 1. Second, "which is what OpenBLAS sizes its pool from" is not supported by the OpenBLAS documentation, and the source was not read | After the next run, cite its `nproc without OMP vars` line as the evidence for the cause, in a new entry (entry 64 is not edited). Tag the OpenBLAS sizing as **[HYPOTHESIS]** unless someone reads `driver/others` of the OpenBLAS version the wheels bundle |

### 11.3 Commands for the owner (replaces the last grep in §10.4)

The §10.4 filter would miss the new lines. Use:

```
gh run view "$id" --log | grep -E 'seed 1|seed 2|this runner|main job|nproc|sched_getaffinity|num_threads|architecture|passed|PASSED|SKIPPED|::error'
```

**The owner may push now.** The expected lines are `nproc = 1`, `nproc --all = N`, `nproc without OMP vars = N` and `sched_getaffinity = N`, with N ≥ 2.

## 12. Container verdict on CI run 48370350902 (2026-12-10)

**Evidence reviewed:** the owner's paste of run 48370350902, filtered by the owner with `grep -E "nproc|affinity|threads|architecture|passed|PASSED|SKIPPED|seed 1|seed 2"`, together with the owner's statement that every job was green, including `t18-container`, in 6m6s. The job conclusion list was not printed. The reviewer cannot reach the GitHub API from the sandbox, so the log was not read first-hand. The lines quoted below are from the paste. Everything else was checked locally against the commit.

**Verdict: PASS** on the container items of F-15 and IF-5 (DECISION_LOG 63). **F-15 and IF-5 meet their full definition of done** (P2_BRIEFS §4, amended by DECISION_LOG 63), on the same owner-reported basis for the job conclusions as DECISION_LOG 57, 60 and 65. Closing them is ROLE1's decision.

### 12.1 What the run covers

- Head SHA: the paste gives `0947a6746a539c81ea2b4e7492dd5ba566d95778`, and `git cat-file -t` gives `commit`. This replaces the assumption in DECISION_LOG 65.
- Code under test: `git diff --stat cd6c7a1 0947a67 -- code/` prints nothing. The code in the run is the code verified in §8, byte for byte.
- Workflow: `git show 0947a67:.github/workflows/ci.yml` is identical to HEAD (`cmp`: same). That is the `0e2adaf` version reviewed in §11. The paste's `nproc without OMP vars` line exists only in that version.
- No step of `ci.yml` has `if:` or `continue-on-error` (`grep -nE "continue-on-error|^\s+if:"`: no match). A green job therefore means that every step ran and exited 0.

### 12.2 Verdicts

| Item | Verdict | Log lines relied on |
|---|---|---|
| CPUs available to the container (gate) | **PASS** | `sched_getaffinity = 2`, with `nproc = 1`, `nproc --all = 2` and `nproc without OMP vars = 2` |
| Live pools non-empty, every `num_threads` 1 | **PASS** | `[{"user_api": "blas", "internal_api": "openblas", "num_threads": 1, "prefix": "libscipy_openblas", "filepath": "/usr/local/lib/python3.14/site-packages/numpy.libs/libscipy_openblas64_-4b78795a.so", "version": "0.3.34.237.2", "threading_layer": "pthreads", "architecture": "Haswell"}]` |
| T-18 file, no skip, real-pool test run | **PASS** | Eight `PASSED tests/unit/test_blas_pools.py::…` lines, including `PASSED tests/unit/test_blas_pools.py::test_refuses_a_real_multithreaded_live_pool`. The last line is `8 passed in 12.53s`, and there is no `SKIPPED` line. This is the §8.7 criterion (`8 passed`, no skip). The test reaches its asserts only if at least one live pool, loaded with the four variables unset, reports more than one thread (`test_blas_pools.py` lines 185 to 187). Otherwise it skips. So a real multi-threaded OpenBLAS pool was refused, the error named it exactly, and the start-up check was the only numerical call profiled |
| Full suite in the container, no skip | **PASS** | `t18-container … 518 passed in 119.50s (0:01:59)`; `reference-platform (main) … 518 passed in 57.54s` |
| Seed 1, `train` 0 digest equal across runners | **PASS** (see §12.3) | `main` printed `seed 1: digest 131524bd3c81fd53404fc804ba8f90dad1caa94cb75f40ff735807faf5ec8130`, then the same value for `seed 1 again:`, then `seed 2: digest e31a1ec0738995bcda04d93d2d662c96f4fda4d412b34c8d2ad44d43c4ba3754`. `t18-container`'s own line is not in the paste |
| CI green on all jobs (DECISION_LOG 62, 63) | **PASS, owner-reported** | Owner statement: every job green. The paste also shows `dev … 517 passed, 1 skipped` and `ros-floor … 257 passed, 7 skipped`. Neither job forbids skips. `doc` and `security` print no lines that the owner's filter matches |

### 12.3 Are the two missing digest lines needed?

No. The job's success is sufficient evidence that the two digests were equal, for three reasons:

1. `main` writes `seed1=$a` to `GITHUB_OUTPUT` only after `test -n "$a" && test "$a" = "$b" && test "$a" != "$c"` succeeds (§10.1, R5-10). `$a` is the text printed after `seed 1: `, so the value passed to `t18-container` is `digest 131524bd…8130`.
2. The last step of `t18-container` compares that value with its own `grep '^digest'` line. The reviewer ran the step under `bash --noprofile --norc -eo pipefail` with `docker` stubbed (a scratch `step.sh` outside the repository). It exits 0 only when the two values are equal and non-empty. Equal values gave `exit=0`. Each of the following gave `exit=1`: different values; an empty main value; both values empty; no `digest` line in the run's output; a failing `docker run`; and a main value with a `seed 1: ` prefix.
3. That step is last, with no `if:` and no `continue-on-error`, so a green job means that it ran and exited 0.

So the `t18-container` digest was `digest 131524bd3c81fd53404fc804ba8f90dad1caa94cb75f40ff735807faf5ec8130`. What remains is a dependence on the owner's statement that the job was green. The verdict does not need the two lines, but they would make the record first-hand. The owner can paste them at any time with `gh run view 48370350902 --log | grep -E 'this runner|main job'`.

### 12.4 R5-6 across CPU classes

This is now direct cross-CPU evidence. The same library file (`numpy.libs/libscipy_openblas64_-4b78795a.so`, version `0.3.34.237.2`) chose `"architecture": "SkylakeX"` on the `main` runner and `"architecture": "Haswell"` on the `t18-container` runner. The fail-closed digest gate (§12.3) held between them. Before CL-15, the header stored `architecture`, so these two runs would have given different digests (§8.3 shows this with `OPENBLAS_CORETYPE`). The equal digest shows two things. First, the projected header removes that dependence on real hardware. Second, for seed 1, `train` 0, the two OpenBLAS kernel classes produced identical records. **[ESTABLISHED by this run, one pair]**

The evidence has limits: one seed, one episode and one pair of CPU classes. It does not show that every kernel pair rounds identically. §9.6 still applies: a future digest difference across CPU models would be a §5.4 finding, not proof that R5-6 had returned. R5-6 stays "fixed and verified", and this run adds the CI evidence.

### 12.5 R5-15

The cause in DECISION_LOG 64 is **confirmed** by a direct difference. The image, the runner and the CI step were the same for all four lines. With the image's variables, `nproc = 1`. Without the OMP variables, `nproc without OMP vars = 2`. The other two counts are also 2: `nproc --all = 2` and `sched_getaffinity = 2`. Only `OMP_NUM_THREADS` and `OMP_THREAD_LIMIT` were removed, and the image sets only `OMP_NUM_THREADS` (§11.1). The result also settles the manual's "minimum" wording in practice: with `OMP_NUM_THREADS=1`, GNU `nproc` returned 1 for a process with 2 CPUs.

**[HYPOTHESIS]**, still open: OpenBLAS sizes its pool from the affinity mask. The real-pool test passed, so at least one pool started above one thread when affinity was 2. On this runner, however, affinity equals the online CPU count (`nproc --all = 2`), so the run cannot tell the two sources apart. The paste does not show the busy pool's thread count either.

**What the Orchestrator should record** in a new DECISION_LOG entry (entry 64 is not edited):

- (a) The cause of `nproc = 1` is `OMP_NUM_THREADS=1` in the image. The evidence is the four lines above from run 48370350902.
- (b) The statement "which is what OpenBLAS sizes its pool from" is downgraded to **[HYPOTHESIS]**. This run is consistent with it but cannot tell it apart from the alternative.
- (c) The gate's validity does not depend on (b), because the T-18 no-skip gate decides (§11.1).

R5-15 closes when that entry exists.

### 12.6 R5-13

**Open, Low. It cannot be decided from this log.** Two steps list the pools: `main`'s "Record the platform" and `t18-container`'s "Live pools". Both import `numpy, scipy` without `scipy.linalg`, and both show the same single pool, NumPy's `numpy.libs/libscipy_openblas64_-4b78795a.so`. Neither step loads a SciPy extension that links BLAS. So one entry is what both cases would produce: a library shared with NumPy, or a separate OpenBLAS in `scipy.libs`.

The run header (`environment.blas_pools`) would show the answer, because a run imports `scipy.stats`, but the job does not print the header. The smallest check needs neither CI nor more than one CPU, so the owner's Docker Desktop is enough:

```
docker run --rm --platform linux/amd64 swarm-ref python -c "import json, numpy, scipy.linalg, threadpoolctl; print(json.dumps(threadpoolctl.threadpool_info()))"
```

If the output has two `openblas` entries, ROLE4 changes the step's import to `scipy.linalg`. If it has one, R5-13 closes. This does not affect the T-18 verdict, because the real-pool test and the run's own check see every pool a run loads.

### 12.7 R5-14

**Open, Low, unchanged.** At HEAD, `ci.yml` line 91 still reads `::error::nproc $n < 2`. The gate passed in this run, so the message was not printed. The finding is cosmetic.

### 12.8 Other observations

The `dev` job (macOS Intel) reports `517 passed, 1 skipped`. The reviewer did not check which test skipped, because `dev` allows skips and is not part of the T-18 evidence. This is not a finding.

**Can F-15 and IF-5 close?** Yes. Every item of the definition of done now has a PASS: the items outside the container (§1, §8) and the container items (§12.2). CI is green on every job, as reported by the owner. The following findings are still open and do not block: R5-5 (Minor, ROLE6), R5-7 (Low), R5-9 (Low, ROLE6), R5-13 (Low: an owner command, then ROLE4), R5-14 (Low, ROLE4) and R5-15 (Low, ROLE1). R5-6 and R5-8 are verified and wait only for ROLE1 to close them.
