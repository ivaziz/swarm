# Python Environment Plan (Phases 1–10, with the Phase 11 constraint)

> **Status:** recommendation [PROPOSED]. *Update 2026-12-05:* MS0 is recorded (DECISION_LOG 23). `code/pyproject.toml` and the input lists `code/requirements/runtime.in` and `research.in` exist. Since 2026-12-05 (owner decision D2, DECISION_LOG 27–28) the two hash-locked locks `runtime.lock` and `research.lock` exist, and a CPython 3.14.0 virtual environment `code/.venv` is installed from `research.lock` with `--require-hashes`. Since DECISION_LOG 32 the reference container is defined in `code/Dockerfile` (official `python:3.14.10-slim`, pinned by digest `sha256:f57c4c23…a604`, linux/amd64) and is built and tested by the CI `main` job; its first run is pending ([P1_ACCEPTANCE](P1_ACCEPTANCE.md) rows 1 and 15). This document describes those artefacts so that they can be created in Phase 1 without new design work.
>
> **Verification:** every version, date and compatibility statement below was checked on **2026-11-22** against the source listed in §8 (S1–S12). Versions move. Re-check them at the start of Phase 1 and record the result in the Phase 1 environment spec ([REPRODUCIBILITY §3](../experiments/REPRODUCIBILITY.md#3-artefacts-released-per-experiment)).

Companion files: [TECHNOLOGY_STACK](TECHNOLOGY_STACK.md) (kinds of tools), [ROS2_GAZEBO_MIGRATION](ROS2_GAZEBO_MIGRATION.md) (Phase 11, owned by the ROS 2 work package), [STATISTICAL_ANALYSIS](../experiments/STATISTICAL_ANALYSIS.md), [REPRODUCIBILITY](../experiments/REPRODUCIBILITY.md), [TESTING_STRATEGY](TESTING_STRATEGY.md).

## 1. Principle: the Smallest Dependency Set

[PROPOSED] A dependency is admitted only if the Python standard library, NumPy or SciPy cannot do the job in a few readable lines. Fewer dependencies mean a smaller lock file, fewer upgrade conflicts, and a simpler bit-identity argument (§5). Every learner is linear or tabular (GC-6), so no deep-learning framework is needed.

## 2. Dependency Inventory

Columns: latest stable release on PyPI (S1), its upload date, its declared `Requires-Python`, the Python 3.x versions named in its classifiers, and its licence as declared on PyPI.

### 2.1 Core simulation and robot stack (M01–M25, Phases 1–9)

| Package | Version (upload date) | Requires-Python / classifiers | Licence | Needed by | Why it cannot be avoided |
|---|---|---|---|---|---|
| numpy | 2.5.5 (2026-11-15) | ≥3.12 / 3.12–3.15 | BSD-3-Clause AND 0BSD AND MIT AND Zlib (bundled parts) | LinUCB matrices A, b and the CB-1 confidence width (M08); linear SARSA weights (M09); vectorised ray casting for information-gain features (M03, M23); grid maps and fusion (CS-2); seeded random streams (§5) | Array maths and `numpy.random.Generator` are the base of every numeric module |
| scipy | 1.18.1 (2026-08-21) | ≥3.12 / 3.12–3.15 | BSD (classifier) | `scipy.special.log_ndtr` for the log-domain survival function in FR-1 (M24); `scipy.linalg.cho_factor`/`cho_solve` for the refactorised A in CB-4 (M08) | Stable log-tail of the normal distribution. Hand-written log-erfc asymptotics are error-prone. |
| msgpack | 1.2.4 (2026-10-26) | ≥3.10 / none listed | Apache-2.0 | Message serialisation (M19, D17) so that M-COMM counts realistic bytes | The standard library has no compact binary schema-less format. `json` overstates byte counts. |

Covered by the standard library or NumPy, so **no package**:

| Need | Stdlib or NumPy/SciPy route | Module / equation |
|---|---|---|
| Typed message schemas | `dataclasses` (frozen) with explicit range checks in `__post_init__` | M19, D17 |
| Configuration | TOML read with `tomllib` (stdlib since 3.11). Config hash = SHA-256 (`hashlib`) of the canonical JSON of the parsed configuration (sorted keys, compact separators, UTF-8), so comments and layout do not change it and in-memory configurations have a hash too (owner decision D8, [DECISION_LOG](../DECISION_LOG.md) entry 27; `Config` in the `swarmsim.config` module). | REPRODUCIBILITY §2 |
| CRDT replicas (G-Set, LWW register, OR-Set as designed) | `dict`, `frozenset`, `hashlib` content identifiers | M16 |
| CBBA bundles and consensus | Plain Python plus NumPy for bid vectors. Graph connectivity by breadth-first search (`collections.deque`). | M22 |
| Grid A* with risk cost | `heapq` | M23 |
| Jensen–Shannon diversity BD-2 | `scipy.special.rel_entr`, or `scipy.spatial.distance.jensenshannon` **squared** (it returns the distance, the square root of the divergence, S6) | M07 |
| Page–Hinkley test SE-2 | A few lines of arithmetic | M15, M20 |
| Logging (M25) | JSON Lines compressed with `gzip`, or msgpack | M25 |
| Parallel seed runs | `concurrent.futures.ProcessPoolExecutor`, one run per process | Phase 10 |

**Optional, admitted only on profiling evidence:**

| Package | Version (upload date) | Requires-Python / classifiers | Licence | Condition |
|---|---|---|---|---|
| numba | 0.68.1 (2026-10-27) | ≥3.10 / 3.10–3.15 | BSD | Only if Phase 1 profiling shows that vectorised NumPy ray casting misses the INTEGRATED_MODEL §6 compute budget. A JIT changes floating-point code paths, so the determinism test (§5.4) must be re-run after adoption. |

### 2.2 Analysis and statistics (Phase 10, offline only)

| Package | Version (upload date) | Requires-Python / classifiers | Licence | Needed by |
|---|---|---|---|---|
| scipy (as above) | 1.18.1 | — | — | Welch (`ttest_ind`, `equal_var=False`), Mann–Whitney U, Wilcoxon signed-rank, Kruskal–Wallis, Shapiro–Wilk; `scipy.stats.bootstrap` with `method='BCa'` [Efron1993]; Kaplan–Meier via `scipy.stats.ecdf` on right-censored `CensoredData`, and `scipy.stats.logrank` (S5); Clopper–Pearson upper bound U_CP via `scipy.stats.beta.ppf(1 − a, x + 1, m − x)` [ClopperPearson1934] |
| statsmodels | 0.15.0 (2026-08-27) | ≥3.10 / 3.10–3.14 | BSD-3-Clause | Holm correction (`multipletests(method='holm')`, S7) [Holm1979]; OLS/ANOVA tables for the factorial interactions (two-way ANOVA, and the aligned-rank-transform ANOVA after the alignment step) |
| pandas | 3.1.1 (2026-11-04) | ≥3.11 / 3.11–3.15 | BSD-3-Clause | Per-run metric tables (CSV) and the formula interface of statsmodels |
| matplotlib | 3.11.2 (2026-09-11) | ≥3.11 / 3.11–3.14 | PSF-based matplotlib licence (classifier: Python Software Foundation License) | Figures, including the seed-level strip and violin plots [Henderson2018] |

Notes [PROPOSED]:

- **Clopper–Pearson through `beta.ppf`, not `binomtest`.** The MAV P8 rule ([MULTI_AGENT_VERIFICATION §13.1](../mathematical_model/MULTI_AGENT_VERIFICATION.md#131-p8-acceptance-criterion-for-the-error-rates-resolves-g-2-proposed-supervisor)) evaluates U_CP at the design-effect-adjusted counts X/D_eff and n_dec/D_eff, which are not integers. `binomtest` needs integers. The Beta quantile accepts real arguments.
- **Cliff's δ** [Cliff1993] needs no package: δ = 2U/(n₁n₂) − 1, with U the Mann–Whitney statistic of the first sample. Hedges' g is likewise a closed formula.
- **Aligned-rank-transform ANOVA:** no mature implementation was found in the packages above. The alignment step is written in the analysis scripts and checked against a published worked example before use. This is an [OPEN] validation item for Phase 10.
- **Not adopted:** lifelines (replaced by `scipy.stats.ecdf` and `logrank`), seaborn (its PyPI classifiers stop at Python 3.12 and matplotlib suffices), joblib and Ray (replaced by `concurrent.futures`), pydantic (replaced by dataclasses), PyYAML (replaced by TOML and `tomllib`), cbor2 (one serialisation format is enough).

### 2.3 Testing

| Package | Version (upload date) | Requires-Python / classifiers | Licence | Needed by |
|---|---|---|---|---|
| pytest | 9.2.0 (2026-10-27) | ≥3.10 / 3.10–3.15 | MIT | All test levels of [TESTING_STRATEGY §1](TESTING_STRATEGY.md#1-test-levels) |
| hypothesis | 6.170.17 (2026-11-20) | ≥3.11 / 3.11–3.15 | MPL-2.0 | Property tests: CRDT merge commutative, associative and idempotent (M16); replica equality after anti-entropy under random partitions; quorum safety (M13); CBBA conflict-free on connected graphs (M22); bounds of ω and the other domain invariants |
| threadpoolctl | 3.8.0 (2026-11-05) | ≥3.10 / 3.10–3.15 | BSD-3-Clause | Runtime check and record of the BLAS thread count (§5.3) |

Hypothesis note [PROPOSED]: property tests take their randomness from Hypothesis, not from the simulator streams. Run them with a fixed Hypothesis seed in CI and with the Hypothesis example database disabled in the determinism job, so that test runs are repeatable. Optional: pytest-cov 7.1.0 (2026-03-21, MIT) for a coverage report, which is not an acceptance gate.

### 2.4 Documentation tooling

`tools/doccheck.py` needs Python ≥ 3.8 and the standard library only ([tools/README](../tools/README.md)). No package is added for documentation. Markdown is rendered by the repository host.

### 2.5 Environment management (development machine only, not shipped)

| Tool | Version (upload date) | Requires-Python | Licence | Role |
|---|---|---|---|---|
| venv | stdlib | — | — | One virtual environment per checkout |
| pip-tools | 7.7.0 (2026-11-16) | ≥3.10 | BSD-3-Clause | Compiles the loose input list into a fully pinned, hash-locked list (§4) |

uv 0.13.9 (2026-11-17, MIT OR Apache-2.0) can do the same job. [PROPOSED] Use pip-tools because it builds on plain pip and has a stable major version. uv is still at major version 0. One tool is enough.

### 2.6 Phase 11 (ROS 2): constrained by the distribution, not chosen here

Under ROS 2 the Python interpreter and the NumPy/SciPy builds come from the operating-system packages that the ROS 2 binaries are built against. The ROS 2 work package decides the distribution in [ROS2_GAZEBO_MIGRATION](ROS2_GAZEBO_MIGRATION.md). The verified facts that this plan must respect are:

| ROS 2 distribution | Support window | Tier 1 Ubuntu | System Python | System NumPy | System SciPy (Ubuntu archive) | Sources |
|---|---|---|---|---|---|---|
| Jazzy Jalisco (LTS) | May 2024 – May 2029 | 24.04 Noble | 3.12.3 | 1.26.4 | 1.11.4 | S8, S10 |
| Kilted Kaiju (non-LTS) | May 2025 – December 2026 (S13, the current ROS 2 Distributions table). REP 2000 (S8, last changed July 2025) still says November 2026. | 24.04 Noble | 3.12.3 | — | — | S8, S13 |
| Lyrical Luth (LTS) | May 2026 – May 2031 | 26.04 Resolute | 3.14.3 (supported range 3.12–3.14) | 2.3.4 in the ROS table; 2.3.5 in the Ubuntu archive | 1.16.3 | S9, S10 |

[ROS2_GAZEBO_MIGRATION §2](ROS2_GAZEBO_MIGRATION.md#2-toolchain-verified-2026-11-22-re-confirm-at-phase-11-start) selects **Lyrical Luth** with Jazzy as the fallback.

Consequences [PROPOSED]:

- The robot-side package (M01–M25) must import cleanly on **Python 3.12** and on **NumPy 1.26 / SciPy 1.11** so that either LTS distribution stays open. It must therefore avoid language and library features newer than those. The functions named in §2.1 (`log_ndtr`, `cho_factor`, `rel_entr`, `Generator`, `SeedSequence`) all predate those releases.
- The analysis stack (§2.2) never runs inside ROS 2. It reads the rosbag-derived metric tables in the Phase 1–10 environment.
- Bit-identity of full runs is not required in Phase 11 ([ROS2_GAZEBO_MIGRATION §5.5](ROS2_GAZEBO_MIGRATION.md#55-determinism-limits-versus-the-python-simulator) accepts non-determinism), so a different NumPy build there is acceptable. The one exception is the **lockstep replay test** of that section, which requires bit-identical decisions. Its reference decisions are therefore produced by running the Python stack inside the Phase 11 image with the distribution's system Python and NumPy/SciPy (the `ros-lyrical` CI job, §6), not taken from the Phase 1–10 container, whose NumPy build differs.

## 3. Python Version Choice

| Branch | Status on 2026-11-22 | First release | End of life (scheduled) | Latest patch (date) |
|---|---|---|---|---|
| 3.15 | bugfix | 2026-10-09 | 2031-10 | 3.15.2 (2026-10-25) |
| 3.14 | bugfix | 2025-10-07 | 2030-10 | 3.14.10 (2026-10-25) |
| 3.13 | security | 2024-10-07 | 2029-10 | 3.13.18 (2026-10-25) |
| 3.12 | security | 2023-10-02 | 2028-10 | 3.12.16 (2026-10-25) |
| 3.11 | security | 2022-10-24 | 2027-10 | — |

Sources: S2 (status and end-of-life), S3 (patch releases).

**Decision [PROPOSED]: CPython 3.14 for Phases 1–10, with 3.12 as the tested compatibility floor of the robot-side package.**

Justification:

1. **Full dependency coverage.** 3.14 is the newest branch that every adopted package lists in its classifiers (§2). On 3.15, statsmodels and matplotlib do not yet list support.
2. **Support window.** 3.14 receives bug fixes now and security fixes until 2030-10, beyond the project timeline ([MASTER_TIMELINE](../project_management/MASTER_TIMELINE.md)). 3.12 and 3.13 are already security-only.
3. **Alignment with ROS 2.** 3.14 is the system Python of Lyrical Luth on its Tier 1 platform (S9). 3.12 is the system Python of Jazzy (S8) and the lower end of Lyrical's supported range. The ROS 2 plan selects Lyrical with Jazzy as the fallback. Testing both (§6) covers either.
4. **Floor for NumPy.** NumPy 2.5 and SciPy 1.18 require Python ≥ 3.12, so 3.12 is also the lowest branch the locked stack can run on.

Use the standard (GIL) build. The free-threaded build is not needed, because runs are parallelised by processes.

## 4. Installation Plan (described, not scripted)

1. **Interpreter.** Install CPython 3.14.x from python.org on macOS, or from the OS on Linux. Record the exact patch version in the environment spec. Do not use the macOS system Python.
2. **Virtual environment.** One `venv` per checkout, created from that interpreter. Nothing is installed into the user's global site-packages.
3. **Two input lists, two locks.**
   - *Runtime input:* numpy, scipy, msgpack, with lower bounds only (`numpy>=1.26`, `scipy>=1.11`), because the robot-side package must also accept the ROS 2 system builds (§2.6).
   - *Research input:* runtime plus statsmodels, pandas, matplotlib, pytest, hypothesis, threadpoolctl.
   - pip-tools compiles each input into a lock that pins **every** package, including transitive ones, to an exact version with `--generate-hashes`. Installation uses `pip install --require-hashes` from the lock only.
4. **Pinning strategy.** Exact pins (`==`) in the locks. Upgrades are deliberate: recompile the lock, run the full test suite and the determinism job, and commit lock and results together. No upgrade during Phase 10 main runs after configs are frozen (EXPERIMENTAL_DESIGN §5.6). An unavoidable upgrade gets a decision-log entry.
5. **Container for the re-run check.** A Linux image built from the official CPython image of the pinned patch version, referenced by digest, not by a moving tag. The research lock is installed inside it. The image digest is part of the run identifier (§5.5). This image is the **reference platform** for bit-identity.
6. **Environment spec per experiment** (REPRODUCIBILITY §3): OS and kernel, CPU model, Python patch version, the lock file, the image digest, and the `threadpoolctl` report of the BLAS library and thread count.

## 5. Determinism (Phase 1 acceptance: identical seed ⇒ bit-identical logs)

### 5.1 Random streams [PROPOSED]

- One master seed per run. Each named stream (map generation, target placement, sensor noise, channel loss, failure injection, robot seed ζ_i per robot, learner exploration per robot, CB-2 tie-breaks) gets a **fixed integer index** from a versioned table in the code. Python's `hash()` is never used, because string hashing is randomised per process.
- Stream i is `Generator(PCG64(SeedSequence(master_seed, spawn_key=(i,))))`. New streams get new indices. Existing indices never change meaning, so adding a stream does not shift the others.
- Use `PCG64` explicitly, not `default_rng`. NumPy reserves the right to change the default BitGenerator, and allows stream changes in `Generator` methods on feature releases (X.Y) (S4). Hence the exact NumPy pin in the lock.
- NumPy's guarantee covers the same build, environment and machine only (S4). It also states that calling `rng.random()` five times is not guaranteed to equal `rng.random(5)`. Therefore draw sizes must be a deterministic function of the state, and code must not switch between scalar and batched draws for the same quantity.
- No global state: no `numpy.random.seed`, no `random` module in simulation code. Each module receives its Generator through its constructor (one-way, per robot), which also supports independence invariant (I1).

### 5.2 Ordering

- Iterate over sorted keys wherever the order can affect results, for example over peers, set members or CRDT elements. Dicts keep insertion order, but sets of strings do not have a stable order across processes.
- Event-queue ties are broken by a fixed rule (time, then robot index, then event-type index), as REPRODUCIBILITY §1 requires.
- **Event-type index (QA finding F-3) [APPROVED] (owner, DECISION_LOG 38).** The event-type index is the position of the type in one explicit ordered list, and the ordering is part of the contract. The list in Phase 1 is `delivery` = 0, `fault_start` = 1, `fault_end` = 2 (`events.EVENT_TYPES`). An index is never reused, renumbered or reordered. A new event type is appended at the end, so its index is greater than every existing index. A test compares the live list with a recorded canonical copy, so any accidental reordering fails. Events that are still tied after time, robot index and event-type index are ordered by the order in which they were pushed (a per-queue sequence number), which is deterministic because pushes happen in a fixed order (§5.2 first item).
- Set `PYTHONHASHSEED=0` in the run environment as a second line of defence, not as the main mechanism.

### 5.3 Floating point and BLAS threads

- Multi-threaded BLAS can change reduction order between runs. Pin every BLAS/OpenMP pool to one thread **before NumPy is imported**: `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1` (Accelerate on macOS). At start-up, each run reads `threadpoolctl.threadpool_info()`, refuses to start if any pool reports more than one thread, and writes the report into the M25 log header (S11).
- **BLAS thread report schema (QA finding F-7) [APPROVED] (owner, DECISION_LOG 44).** This item specifies the schema only. Proving the live pool state is QA finding F-15, which stays open.
  - **Keys.** `streams.blas_thread_report` returns exactly four keys, in this order. Each value is the variable's string exactly as found in the environment, or `null` (Python `None`) if the variable is unset. Values are not parsed, so `"01"` or `" 1"` is not `"1"`.

    | Key | Pool it controls |
    |---|---|
    | `OMP_NUM_THREADS` | OpenMP runtimes, used by OpenMP builds of the BLAS and other native libraries |
    | `OPENBLAS_NUM_THREADS` | OpenBLAS, linked by the Linux NumPy and SciPy wheels (reference platform) |
    | `MKL_NUM_THREADS` | Intel MKL, linked by MKL-based NumPy builds |
    | `VECLIB_MAXIMUM_THREADS` | Apple Accelerate, linked by the macOS NumPy wheels (development machine) |

  - **Recorded, not asserted.** The report itself asserts nothing. The run header stores it unchanged as `environment.blas_threads`.
  - **Asserted and recorded (CL-15) [SUPERVISOR] (owner decision, DECISION_LOG 61, 62; supervisor approval pending).** At the start of a run, `require_single_threaded_blas` refuses (`RuntimeError`) unless all four values equal `"1"`. An unset variable fails. It returns the four-variable report and the `threadpool_info()` snapshot it checked.
    - **Refusal.** The refusal uses the full snapshot: start-up is refused if any pool reports `num_threads` > 1, and a pool without that key counts as one thread.
    - **Header.** The run header stores `environment.blas_pools`. For each pool in the snapshot, in the order `threadpool_info()` returns them, it holds only `user_api`, `internal_api`, `prefix` and `num_threads`, which are the pool identity and the reported thread count. `filepath`, `architecture`, `version` and every other key are not recorded, because they vary with the host and would make the log digest host-dependent (R5-6, §5.4).
    - **No threadpoolctl.** Where `threadpoolctl` cannot be imported (it is absent from the runtime lock, robot side), `blas_pools` is `null` and only the four variables are checked.
    - **Empty report.** An empty list `[]` is a real report, not a missing one. On macOS arm64 with Apple Accelerate, `threadpoolctl` (3.8.0) does not see the Accelerate pool and returns `[]`. There, the four environment variables are the only guard against a multi-threaded pool (R5-8).
    - **Writers.** Only `swarmsim.run` writes a header; other entry points only run the check.
- Parallelism comes only from running independent seeds in separate processes, never from threads inside a run.
- **Cross-platform bit-identity is not claimed.** NumPy wheels for macOS ≥ 14 link Apple Accelerate, while Linux wheels use OpenBLAS (S12), and different CPUs can differ in edge cases (S4). Bit-identity is required and tested **on the reference platform** (§4 step 5). On the macOS development machine, the same seed must reproduce itself, and metrics must agree with the reference platform within a stated tolerance.
- **Calibrated entries and the stated tolerance (DECISION_LOG 33).** A class P entry (ERROR_CONFIG_LOGGING §3.2) is frozen from the output of its calibration procedure **on the reference platform**, printed by `python -m swarmsim.calibration <config>` inside the container. On the reference platform a re-run must equal the frozen entry bit for bit. On any other platform:
  - the procedure must reproduce itself bit for bit;
  - bins and sample counts must be equal;
  - values must agree with the frozen entries within a **relative tolerance of 10⁻¹²**.

  The tolerance sits far above the observed platform differences: one unit in the last place, about 1.6 · 10⁻¹⁶ relative, between macOS arm64 and the reference, and about 10⁻¹⁴ relative between NumPy versions (P1_ACCEPTANCE row 2). It also sits far below any meaningful hand edit, and the exact check on the reference platform catches every edit. The probable source of the difference is the platform's `exp`/`log` inside NumPy's normal generator (ziggurat rejection steps). It is not removable without replacing NumPy internals, so cross-platform identity is not pursued.
- **Metric agreement tolerances (QA finding F-5; P1_ACCEPTANCE row 2) [APPROVED] (owner, DECISION_LOG 38).** Every metric that one episode emits (`swarmsim.run`) is in exactly one class below. Two values a and b agree within a relative tolerance τ when |a − b| / max(|a|, |b|, 10⁻¹²) ≤ τ; the absolute floor 10⁻¹² keeps a value near zero from failing spuriously. The rule is symmetric. Across platforms the reference-platform run supplies the reference value and the other platform is the candidate; between two runs on one platform the first run is the reference.

  | Class | Metrics | Same platform, same build | Across platforms |
  |---|---|---|---|
  | Exact equality | `n_confirmed`, `n_confirmed_real`, `n_confirmed_decoy`, `n_real`, `n_decoy`, `msgs_sent`, `msgs_delivered`, `msgs_dropped_receiver_dead`; the configuration content hash | equal | equal |
  | Exact equality, one platform only | log digests | equal | excluded: cross-platform bit-identity is not claimed (above) |
  | Relative tolerance | `coverage`, `distance_total`, `energy_total` | τ = 10⁻⁹ | τ = 10⁻⁶ |
  | Excluded from agreement | `v_sim` (simulated seconds per wall-clock second) | excluded | excluded |

  - `v_sim` is a throughput measurement that depends on the machine and its load. It is recorded and reported, and never used as a determinism or agreement criterion.
  - On one platform the governing requirement stays the bit-identity of the logs (reference platform) or self-reproduction (development machine), §5.4. Equal digests imply exactly equal metrics. The same-platform τ = 10⁻⁹ is a diagnostic used only after a digest check has failed, to tell a rounding-level difference from a behavioural one; it never turns a digest failure into a pass.
  - These tolerances apply to episode metrics only. Calibrated entries keep their own rule (previous item, relative 10⁻¹²).
- Avoid explicit matrix inverses. Solve with Cholesky factors (CB-1 and CB-4). This is both more stable and less sensitive to the library build.

### 5.4 Determinism test (Phase 1 deliverable)

Run each scenario family twice with the same (commit, config hash, master seed, image digest) and compare the SHA-256 of the raw logs byte for byte. Run it once more with a different master seed and require different hashes, to catch a seed that is silently ignored.

### 5.5 Run identifier

REPRODUCIBILITY §1 defines a run by (code commit, config hash, master seed). [PROPOSED] Add the lock-file hash and the container image digest, because NumPy's stream guarantee depends on the build (S4).

## 6. CI Matrix Suggestion [PROPOSED]

| Job | Platform | Python | Dependencies | Purpose |
|---|---|---|---|---|
| doc | any | system Python ≥ 3.8 | none | `python3 tools/doccheck.py` must exit 0 |
| security | any | system Python | none | The Claude Code guard self-test passes and the guard equals its known-good copy (`.github/workflows/ci.yml`; added 2026-12-05, owner decision D3, [DECISION_LOG](../DECISION_LOG.md) entry 27) |
| main | Linux x86-64 (reference container) | 3.14 | research lock | Full test suite, Hypothesis properties, determinism test (§5.4) |
| dev | macOS arm64 | 3.14 | research lock | Same tests except cross-platform bit-identity, which is replaced by self-reproduction plus metric tolerance |
| ros-lyrical (primary) | Linux x86-64, Phase 11 image (Ubuntu 26.04) | 3.14 (system) | system numpy 2.3.x, scipy 1.16.x | The robot-side package imports and passes unit tests on the Lyrical system versions selected in [ROS2_GAZEBO_MIGRATION §2](ROS2_GAZEBO_MIGRATION.md#2-toolchain-verified-2026-11-22-re-confirm-at-phase-11-start). It also produces the reference decisions for the lockstep replay test (§2.6). |
| ros-floor (fallback) | Linux x86-64 | 3.12 | runtime input at numpy 1.26.4, scipy 1.11.4 | Same on the Jazzy system versions, which keeps the fallback pair of ROS2_GAZEBO_MIGRATION §2 usable |

The research analysis tests run only in `main` and `dev`.

## 7. Platform Notes

- **macOS (development).** Use a python.org or Homebrew CPython 3.14, never the system interpreter. NumPy from PyPI uses Accelerate on macOS ≥ 14 (S12). Set `VECLIB_MAXIMUM_THREADS=1` with the other thread variables. ROS 2 is Tier 3 on macOS for both Jazzy and Lyrical (S8, S9), so Phase 11 work uses Linux.
- **Linux (reference and Phase 11).** The research container is the bit-identity reference. Phase 11 uses the Tier 1 Ubuntu of the selected distribution (Noble for Jazzy, Resolute for Lyrical) with the system Python. Do not mix a pip-installed NumPy 2.x into a Jazzy system environment, because the Jazzy binaries are built against NumPy 1.26.4.
- **Apple Silicon and containers.** A linux/arm64 container on Apple Silicon and the linux/amd64 reference are different platforms for bit-identity purposes. Declare one architecture as the reference (x86-64 above, matching common CI and cluster nodes).

## 8. Sources (checked 2026-11-22)

| ID | Source | Used for |
|---|---|---|
| S1 | PyPI JSON API, `https://pypi.org/pypi/<package>/json`, for every package in §2 | Versions, upload dates, Requires-Python, classifiers, licences |
| S2 | Python Developer's Guide, Status of Python versions, <https://devguide.python.org/versions/> | Branch status and end-of-life dates |
| S3 | python.org release API, <https://www.python.org/api/v2/downloads/release/> | Latest patch release per branch |
| S4 | NumPy, random compatibility policy, source of the stable docs: <https://github.com/numpy/numpy/blob/main/doc/source/reference/random/compatibility.rst> | Stream guarantees, default BitGenerator caveat, scalar versus batched draws |
| S5 | SciPy 1.18.0 reference, `scipy.stats.logrank`, `scipy.stats.ecdf`, `scipy.stats.bootstrap`, `scipy.stats.binomtest`, `scipy.special.log_ndtr`: <https://docs.scipy.org/doc/scipy/reference/> | Availability and arguments of the statistical functions |
| S6 | SciPy reference, `scipy.spatial.distance.jensenshannon`: <https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.jensenshannon.html> | Returns the square root of the divergence |
| S7 | statsmodels, `multipletests`: <https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html> | Holm method |
| S8 | REP 2000, ROS 2 Releases and Target Platforms: <https://github.com/ros-infrastructure/rep/blob/master/rep-2000.rst> | Jazzy and Kilted windows, platforms, Python and NumPy |
| S9 | ROS 2 documentation source, Lyrical Luth release page and supported platforms: <https://github.com/ros2/ros2_documentation/blob/rolling/source/Releases/Release-Lyrical-Luth.rst>, <https://github.com/ros2/ros2_documentation/blob/rolling/source/Releases/lyrical/supported-platforms.rst> | Lyrical LTS window, platforms, Python range, NumPy |
| S10 | Launchpad API, published sources of `numpy`, `scipy`, `python3-defaults` in Ubuntu Noble and Resolute: <https://api.launchpad.net/1.0/ubuntu/+archive/primary> | System NumPy, SciPy, Python versions |
| S11 | threadpoolctl README: <https://github.com/joblib/threadpoolctl> | Thread-pool inspection and limits |
| S12 | NumPy 2.0.0 release notes, source: <https://github.com/numpy/numpy/blob/main/doc/source/release/2.0.0-notes.rst> | Accelerate-linked wheels for macOS ≥ 14 |
| S13 | ROS 2 documentation, Distributions table, source: <https://github.com/ros2/ros2_documentation/blob/rolling/source/Releases.rst> | Kilted end of life |

docs.ros.org and numpy.org blocked automated reads on the check date, so S4, S8, S9, S12 and S13 were read from the official source repositories that build those pages.
