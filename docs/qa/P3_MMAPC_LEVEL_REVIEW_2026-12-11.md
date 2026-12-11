# Independent Review: Row 8 M-MAPC (a) Level of SCN-01 (CAL-MAPC-1)

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-11. **Commits reviewed:** `6bba419` ("Row 8 M-MAPC (a) level: SCN-01 fixture, CAL-MAPC-1 runner and log, B2/B3 scored") and `d68e50a` ("B2/B3 re-scored at l_occ 0.85"), both by ROLE4.

**Files reviewed.** [P3_MMAPC_LEVEL_NOTE](../handoffs/P3_MMAPC_LEVEL_NOTE.md), `code/configs/scenarios/SCN-01.toml`, `code/tests/validation/row8_mapc_level.py`, `code/tests/validation/test_row8_mapc_level.py`, `code/results/ROW8-MAPC-LEVEL.log`.

**Rule under review, CAL-MAPC-1 [PROPOSED].** The level is the minimum of B1's M-MAPC (a) over `train`/0, seeds 1, 2 and 3 (0.9922524744841691). SCN-01 passes when M-MAPC (a) is strictly above it.

**Contracts checked against.** [PHASE_READINESS](../../implementation/PHASE_READINESS.md) P3 ("fixed before the P3 gate from the B1 runs of P1 and written into the scenario fixture of SCN-01"); [P3_BRIEFS](../../implementation/P3_BRIEFS.md) line 9 and row 8; [TEST_PLAN](../../implementation/TEST_PLAN.md) §4, SCN-01 ("M-MAPC (a) above its P3 level"); [P1_ACCEPTANCE](../../implementation/P1_ACCEPTANCE.md) rows 1 and 5; `run.map_metrics` in `code/src/swarmsim/run.py`.

The reviewer did not write the work under review and fixed nothing. Every run used an unmodified `git archive` export of `d68e50a` (or of `1e32ad1` for the P1 check), with the interpreter `/Users/aziz/Desktop/swarm/code/.venv/bin/python`. Probe scripts were kept in the session scratch directory (`$SCRATCH`). Mutants were applied to throw-away copies of the export. `git diff d68e50a HEAD --stat` is empty, so HEAD carries the same tracked files.

**Verdict: PASS.** CAL-MAPC-1 is followed as written, the level reproduces exactly, and the stored log reproduces byte for byte. No Critical or Major finding. Findings: R5-142 and R5-143 Minor; R5-144 and R5-145 Low.

## 1. Verdicts

| Item | Verdict | Evidence |
|---|---|---|
| **1. Follows "fixed from the B1 runs of P1"; seed-list departure** | **PASS**, with R5-143 (the note understates P1's B1 runs) | §2.1 |
| **2. Same metric for B1 and B2/B3; fairness** | **PASS** on "same metric". The comparison is unequal in pose source and class rule, as the note's §4 declares. The measured class-set asymmetry is small (R5-145) | §2.2 |
| **3. Effect of the 3-decimal rounding on the verdict** | **PASS** (no effect on these data): the unrounded zero-drift values are exactly 1.0 and the ENG-0 values are at most 0.855. The comparison is still made on rounded values (R5-144) | §2.3 |
| **4. Log reproduced from a clean export of `d68e50a`** | **PASS**: byte-identical, SHA-256 `e2ad6be3…96dcf83` for both files | §3.1 |
| **5. Mutants: level as the mean, and `>=` instead of `>`** | **PASS** for "level as the mean" (two forms, both killed). **FAIL** for `>=`: the mutant survives, because no test applies the pass predicate (R5-142) | §3.2 |
| doccheck | **PASS**: 10 of 10 | §3.3 |

## 2. Detail

### 2.1 The rule "fixed from the B1 runs of P1", and the seed list

- *Code identity.* The level must come from P1's B1. I ran B1 at the P1 A2 commit `1e32ad1` with the metric written inline from the `run.map_metrics` definition (no `map_metrics` existed at `1e32ad1`): for each robot, the share of cells classed OCC or FREE in `c.map.grid` that agree with ground-truth occupancy from a fresh `Simulator.reset`, then the mean over robots. The three values equal the fixture's derivation bit for bit (§3.1). The level is therefore a property of P1's B1 and not of later code. The note's §1 "P1 check" holds.
- *Seed list.* PHASE_READINESS names no seed list. The note says that P1 "committed one B1 command" and that its seed list is {1}. That understates P1. P1_ACCEPTANCE row 1 also cites a container determinism run of seed 2, and row 5 cites B1 on four families, 12 invariant runs and 150 + 80 experiment runs (R5-143). Choosing `train`/0 with seeds 1, 2 and 3 is a selection from a wider P1 set, not an extension of {1}. The departure is acceptable for three reasons. (a) `train`/0 is the B1 reference scenario of row 7a (`PINNED_SEEDS`, `test_baselines_b2_b3.py` line 30). (b) B2 and B3 are scored on exactly that list, so level and score are paired. (c) The values are reproduced at the P1 commit. The note should say "selected", not "the P1 seed list is {1}".
- *Minimum as the statistic.* It is a stated rule, not an invented constant, and it is tagged [PROPOSED]. The note's §4 already says that it is a three-run, one-scenario statistic. Nothing further.

### 2.2 Same metric, and whether the comparison is fair

- *Same function.* `b1_mapc_a` calls the shipped `run.map_metrics` with one adapter per B1 controller, whose `classes()` returns `(grid == OCC, grid == FREE)` and `cap_exit_steps = 0`. B2 and B3 reach the same function through `run_episode`, where `classes()` returns `seen & (L ≥ l_occ)` and `seen & (L ≤ l_free)` of the fused map. Same numerator, same denominator (classed cells), same mean over robots. The independent inline computation at `1e32ad1` gives the same numbers, so the adapter does not distort the metric.
- *Ground truth.* The runner takes `sim.map.occupied` from a fresh reset with the same seed. `run_episode` uses the end-of-episode simulator. The inline P1 check used a fresh reset too, and the zero-drift B2/B3 values of 1.0 from `run_episode` agree with the harness, so the map is static over an episode and the two sources agree.
- *Fairness.* Two inequalities, both declared in the note's §4: B1 reads the 0.05 m `Observation.estimate`, and B2/B3 the M02 pose; B1 classes every seen cell by sign (with OCC dominance across peers), while M03 leaves an uncertain band. I measured the second on seed 1 (§3.4). B1 classes 100 % of seen cells. B2 at ENG-0 classes 95.6–96.6 % and B3 at ENG-0 93.3–94.2 %. At zero drift both class 100 % (the band is empty) and score exactly 1.0. The class-set asymmetry is therefore a few per cent at most. It does not explain the ENG-0 gap of 0.14 to 0.39, which comes from pose. The level is in effect a drift-free-pose standard, as the note says [OPEN: comparison route, orchestrator]. The remaining gap is that the pass rule has no floor on the classed share, so abstention raises M-MAPC (a) without limit (R5-145, Low).

### 2.3 The 3-decimal rounding

`row7b_harness.run` returns `round(r.metrics["mapc_a"], 3)`, and the runner compares that against the unrounded level. A true value in (0.99225, 0.9925) would round to 0.992 and print "NOT above" although it is above. A true value in [0.9915, 0.99225] rounds to 0.992 and is correctly "NOT above". The unrounded values (§3.4) are 1.0 exactly for all six zero-drift runs. The ENG-0 rounded values are at most 0.855, so rounding error of 0.0005 cannot cross 0.99225. The verdict is unaffected on these data. The comparison should still use the unrounded value (R5-144).

## 3. Commands and real output

### 3.1 Log reproduction (item 4) and the P1 check

```
rm -rf /tmp/claude-501/r5_d68 && mkdir -p /tmp/claude-501/r5_d68 && cd /Users/aziz/Desktop/swarm && git archive d68e50a | tar -x -C /tmp/claude-501/r5_d68
cd /tmp/claude-501/r5_d68/code && PYTHONPATH=src /Users/aziz/Desktop/swarm/code/.venv/bin/python -c "import swarmsim, tests.validation.row7b_harness as h; print(swarmsim.__file__, h.CONFIG)"
/private/tmp/claude-501/r5_d68/code/src/swarmsim/__init__.py /private/tmp/claude-501/r5_d68/code/configs/engineering_v0.toml

cd /tmp/claude-501/r5_d68/code && time PYTHONPATH=src /Users/aziz/Desktop/swarm/code/.venv/bin/python -m tests.validation.row8_mapc_level > /tmp/claude-501/r5_d68/repro.log 2>/tmp/claude-501/r5_d68/repro.err; echo rc=$?; diff /tmp/claude-501/r5_d68/repro.log /tmp/claude-501/r5_d68/code/results/ROW8-MAPC-LEVEL.log && echo IDENTICAL; shasum -a 256 /tmp/claude-501/r5_d68/repro.log /tmp/claude-501/r5_d68/code/results/ROW8-MAPC-LEVEL.log
385.25s user 7.63s system 85% cpu 7:37.98 total
rc=0
IDENTICAL
e2ad6be37c8be880afca55249a8d4fba37d80c472396f53966b14ec4996dcf83  /tmp/claude-501/r5_d68/repro.log
e2ad6be37c8be880afca55249a8d4fba37d80c472396f53966b14ec4996dcf83  /tmp/claude-501/r5_d68/code/results/ROW8-MAPC-LEVEL.log
```

The first four lines of the reproduced log:

```
B1 seed 1 train/0 coverage 0.9839609483960948 mapc_a 0.9929847189392484
B1 seed 2 train/0 coverage 1.0 mapc_a 0.9922524744841691
B1 seed 3 train/0 coverage 1.0 mapc_a 0.9959295504687863
CAL-MAPC-1 level = min over seeds = 0.9922524744841691; fixture value 0.9922524744841691; equal
```

P1 check, export of `1e32ad1` (`git archive 1e32ad1 code | tar -x -C /tmp/claude-501/r5_p1`), script `$SCRATCH/p1_b1.py`:

```
cd /tmp/claude-501/r5_p1/code && PYTHONPATH=src /Users/aziz/Desktop/swarm/code/.venv/bin/python $SCRATCH/p1_b1.py
seed 1 mapc_a 0.9929847189392484
seed 2 mapc_a 0.9922524744841691
seed 3 mapc_a 0.9959295504687863
min 0.9922524744841691 mean 0.9937222479640679
```

### 3.2 Mutants (item 5)

Four throw-away exports of `d68e50a` (`git archive d68e50a code`), one unmodified (`base`):

| Mutant | Change | Result |
|---|---|---|
| mA, level as the mean (artifact) | `SCN-01.toml`: `value = 0.9937222479640679` (mean of the three) | **killed**: `assert 0.9937222479640679 == 0.9922524744841691`, 1 failed |
| mB, level as the mean (procedure) | test: `entry["value"] == sum(vals) / len(vals)` | **killed**: `assert 0.9922524744841691 == (2.981166743892204 / 3)`, 1 failed |
| mC, `>=` instead of `>` | `row8_mapc_level.py` line 61: `if m >= level` | **survives**: 1 passed (R5-142) |
| base | none | 1 passed |

```
cd /tmp/claude-501/r5_<m>/code && PYTHONPATH=src /Users/aziz/Desktop/swarm/code/.venv/bin/python -m pytest -q tests/validation/test_row8_mapc_level.py
base: 1 passed in 15.06s   rc=0
mA:   1 failed in 15.23s   rc=1
mB:   1 failed in 15.41s   rc=1
mC:   1 passed in 15.06s   rc=0
```

mC cannot be killed by any test in the commit. The strict comparison appears only in the runner's `print`, and the test never calls `main()`. Even if it did, no stored value equals the level, so the mutant would survive on these data. Killing it needs a boundary case (`m == level` must fail).

### 3.3 doccheck

```
cd /Users/aziz/Desktop/swarm && python3 tools/doccheck.py
files=145 reference_keys=67 labels_defined=83 catalogue_labels=83
PASS  broken_link: 0  ...  PASS  undefined_label_reference: 0   (10 of 10)
```

### 3.4 Probes for items 2 and 3

Unrounded zero-drift values, `$SCRATCH/unrounded.py` (shipped `B2Controller.for_robot` / `B3Controller.for_robot` through `run_episode`, configuration `row7b_harness.raw_config` with both odometry variance rates 0):

```
cd /tmp/claude-501/r5_base/code && PYTHONPATH=src:. /Users/aziz/Desktop/swarm/code/.venv/bin/python $SCRATCH/unrounded.py
b2 drift0 seed 1 mapc_a 1.0 round3 1.0 above
b2 drift0 seed 2 mapc_a 1.0 round3 1.0 above
b2 drift0 seed 3 mapc_a 1.0 round3 1.0 above
b3 drift0 seed 1 mapc_a 1.0 round3 1.0 above
b3 drift0 seed 2 mapc_a 1.0 round3 1.0 above
b3 drift0 seed 3 mapc_a 1.0 round3 1.0 above
```

Classed against seen cells per robot, `train`/0 seed 1, `$SCRATCH/classed.py`:

```
cd /tmp/claude-501/r5_base/code && PYTHONPATH=src:. /Users/aziz/Desktop/swarm/code/.venv/bin/python $SCRATCH/classed.py
b1 eng0 [(1784, 1784), (1823, 1823), (1698, 1698)] (classed, seen)
b2 eng0 [(1075, 1124), (840, 870), (1110, 1155)] (classed, seen) mapc_a 0.7977467999561023
b3 eng0 [(335, 359), (335, 359), (338, 359)] (classed, seen) mapc_a 0.6825546822102506
b2 drift0 [(1897, 1897), (1897, 1897), (1897, 1897)] (classed, seen) mapc_a 1.0
b3 drift0 [(1888, 1888), (1888, 1888), (1888, 1888)] (classed, seen) mapc_a 1.0
```

## 4. New findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-142 | 2026-12-11 | P3 row 8, CAL-MAPC-1 review | Minor | The SCN-01 pass predicate ("strictly above the level") is not under test. It exists only in a `print` of `row8_mapc_level.main`, so the `>=` mutant survives (§3.2). The fixture comment says "above", not "strictly above" | ROLE4. Put the predicate in one function (for example `scn01_mapc_pass(m, level)`), use it in the runner, and add a test with `m == level` → fail, `nextafter(level, 1)` → pass, `None` → fail. Write "strictly above" in the fixture comment | open (owner ROLE4) |
| R5-143 | 2026-12-11 | P3 row 8, CAL-MAPC-1 review | Minor | Note §1 and §4 say that P1 committed one B1 command with seed list {1}. P1_ACCEPTANCE row 1 also cites a seed 2 container run, and row 5 cites B1 on four families plus 12 + 150 + 80 runs, so `train`/0 seeds 1–3 is a selection from P1's B1 runs, not an extension of {1} | ROLE4. Restate §1 and §4: the level uses a selection (`train`/0, the row 7a pinned list) of P1-code B1 runs, reproduced at `1e32ad1`. The orchestrator records the selection with CAL-MAPC-1 in DECISION_LOG | open (owner ROLE4, then ROLE1) |
| R5-144 | 2026-12-11 | P3 row 8, CAL-MAPC-1 review | Low | The runner compares B2/B3 values that `row7b_harness.run` has rounded to 3 decimals against an unrounded level. A true value in (0.99225, 0.9925) would be reported "NOT above". No effect on the stored verdict: the zero-drift values are exactly 1.0 and the ENG-0 values are at most 0.855 (§3.4) | ROLE4. Compare the unrounded `r.metrics["mapc_a"]`, for example by returning it unrounded from the harness or by scoring through `run_episode` directly, and keep the rounded value for display only | open (owner ROLE4) |
| R5-145 | 2026-12-11 | P3 row 8, CAL-MAPC-1 review | Low | M-MAPC (a) counts classed cells only, and the SCN-01 rule has no floor on the classed share. A controller can raise its score by leaving more cells uncertain, while B1 must class every seen cell. Measured asymmetry on seed 1 is small: B2 at ENG-0 classes 95.6–96.6 % and B3 93.3–94.2 % of seen cells, and both class 100 % at zero drift (§3.4) | ROLE1 decides whether SCN-01 reports the classed share (or M-COV) beside M-MAPC (a), or adds a floor to the pass rule, together with the comparison-route question of note §4 [OPEN] | open (owner ROLE1) |

## 5. Can row 8's M-MAPC (a) part close?

The level is reproducible and follows the recorded rule. The part can close once the orchestrator records CAL-MAPC-1, with the seed selection of R5-143, in DECISION_LOG. The smallest code change that should land first is R5-142, a tested pass predicate. R5-144 and R5-145 do not block.
