# Row 8: the M-MAPC (a) level of SCN-01 (change note)

ROLE4 wrote this note for the M-MAPC (a) part of row 8 of Phase 3 ([P3_BRIEFS](../../implementation/P3_BRIEFS.md), line 9 and row 8). It records what was run, the rule that turns the runs into one level, and how B2 and B3 score against it. The evidence is the stored log `code/results/ROW8-MAPC-LEVEL.log` and the command below.

## 1. What was run

- **The P1 B1 runs.** P1 ran B1 more widely than one command: [P1_ACCEPTANCE](../../implementation/P1_ACCEPTANCE.md) cites the B1 command `python -m swarmsim.run --config configs/engineering_v0.toml --seed 1 --family train --index 0` (row 2), a container determinism run of seed 2 (row 1), and B1 on four families with 12 invariant runs and 150 + 80 experiment runs (row 5). The level uses a selection of these P1-code B1 runs: `train`/0, seeds 1, 2 and 3, which is the row 7a pinned list on which B2 and B3 are scored. The three values are reproduced at the P1 commit `1e32ad1` (below, "P1 check") (R5-143).
- **Command.** From `code/`:

  ```
  PYTHONPATH=src .venv/bin/python -m tests.validation.row8_mapc_level > results/ROW8-MAPC-LEVEL.log
  ```

  The runner is `code/tests/validation/row8_mapc_level.py`. It reads the scenario, the seeds and the level from the SCN-01 fixture, `code/configs/scenarios/SCN-01.toml`.
- **The metric.** `run_episode` computes `mapc_a` only for controllers with a fused map (B2, B3). The runner applies the same function, `run.map_metrics`, to B1. B1's classes are the cells of its combined grid (own and peers) that are occupied or free. Ground-truth occupancy comes from a fresh `Simulator.reset` with the same seed, offline, as in the row 7b harness. No code under `code/src` was changed.
- **P1 check.** The same B1 computation on `git archive 1e32ad1` (the P1 A2 commit) gives the same three values, bit for bit. The log digests differ between the two commits; the maps and the metric do not.

## 2. The level and its rule

| Seed (`train`/0) | B1 M-COV | B1 M-MAPC (a) |
|---|---|---|
| 1 | 0.98396 | 0.9929847189392484 |
| 2 | 1.0 | 0.9922524744841691 |
| 3 | 1.0 | 0.9959295504687863 |

**Rule CAL-MAPC-1 [PROPOSED].** The level is the minimum of B1's M-MAPC (a) over the fixture's seeds: **0.9922524744841691**. SCN-01 passes when a run's M-MAPC (a) is strictly above it.
- Reason: the minimum is the value B1, which does not coordinate, reached on every nominal run, so it needs no margin and no new constant.
- A Clopper–Pearson bound was not used, because its n would count cells, which share scans and so are not independent trials (row 7b note §3.3).

The fixture carries the level as `scenario.eval.mapc_a_level`, class P, procedure `CAL-MAPC-1@train`, in the style of `code/configs/engineering_v0.toml`. The test `code/tests/validation/test_row8_mapc_level.py` re-runs the procedure and checks that the fixture value equals the result.

## 3. B2 and B3 against the level

Same seeds and scenario. ENG-0 drift is the shipped configuration (harness variant `eng0`). Zero drift is `scenario.slam.odom_var_rate_xy = odom_var_rate_theta = 0` (variant `drift0`, [row 7b note](ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md) §3.4). The harness rounds `mapc_a` to three decimals for display. The verdict is taken on the unrounded value with `scn01_mapc_pass` (strictly above; a missing value fails), which `test_row8_mapc_level.py` tests (R5-142, R5-144).

| Baseline | Regime | M-MAPC (a), seeds 1 / 2 / 3 | Above 0.99225 |
|---|---|---|---|
| B2 | ENG-0 drift | 0.798 / 0.727 / 0.805 | no, on every seed |
| B3 | ENG-0 drift | 0.683 / 0.855 / 0.600 | no, on every seed |
| B2 | zero drift | 1.000 / 1.000 / 1.000 | yes, on every seed |
| B3 | zero drift | 1.000 / 1.000 / 1.000 | yes, on every seed |

- **At the ENG-0 drift rates, B2 and B3 fail SCN-01's M-MAPC (a) level on all three seeds.** This is a finding. Nothing was tuned in response.
- The runs use the shipped L_occ = 0.85 of `3921eb6` (R5-125 option A). A first run of this runner at `d102f6b`, with L_occ = 0.05, gave ENG-0 values B2 0.614 / 0.728 / 0.811 and B3 0.840 / 0.810 / 0.697, equal to row 7b note §3.4, and the same zero-drift values. The verdict is the same under both thresholds. The stored log is the `3921eb6` run.

## 4. Limits and departures

- **Unequal pose sources.** B1 reads the 0.05 m `Observation.estimate` and has no accumulating drift. B2 and B3 use the M02 pose. The level therefore sets a standard that only a drift-free pose currently meets (row 7b note §2, the B1–B2/B3 gap) [OPEN: the comparison route is the orchestrator's call, row 7b note §2].
- **Unequal class rules.** B1 classes every seen cell by the sign of its log-odds and has no uncertain class. M03 leaves L_free < L_W < L_occ uncertain. The metric counts only classed cells, so the two are scored on different cell sets.
- **Three seeds, one scenario.** The minimum of three runs is a small-sample statistic. It must be re-run whenever B1, the map generator or the sensor model changes.
- **Seed list.** The seeds are a selection from P1's B1 runs, not P1's whole set: `train`/0, seeds 1 to 3 (the row 7a pinned list), with the values reproduced on P1 code at `1e32ad1`. The orchestrator records the selection with CAL-MAPC-1 (R5-143).
- **L_occ.** Section 3 must be re-run whenever L_occ or L_free change. The level is not affected, because B1 does not read the M03 thresholds.
- **Fixture location.** No scenario fixtures existed. `code/configs/scenarios/` is new, and SCN-01 is its only file. `run_episode` does not read it.
- **Logs and board not updated.** The row 8 brief excludes DECISION_LOG, PHASE-STATUS, STATE and the findings register. CAL-MAPC-1 needs a DECISION_LOG entry from the orchestrator before it counts as recorded.
