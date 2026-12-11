# Independent Re-checks before the P3 Close

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-11. **Head checked:** `f4dca71` ("R5-142, R5-144, R5-143, R5-141 (line 126)", ROLE4). **Also checked:** `49edb70` (R5-141 note part, ROLE3), `3dfe16e` (R5-135, ROLE4), `cd6ca08` (R5-91, ROLE3).

**Reference reviews.** [P3_MMAPC_LEVEL_REVIEW](P3_MMAPC_LEVEL_REVIEW_2026-12-11.md) (R5-142 to R5-145), [P3_RULE8_G_REVIEW](P3_RULE8_G_REVIEW_2026-12-11.md) §4.3 (mutants M1 to M10, M7b), [FINDINGS_REGISTER](FINDINGS_REGISTER.md) rows R5-91, R5-135, R5-141 to R5-144.

The reviewer wrote none of the work under review and fixed nothing. Every run used an unmodified `git archive f4dca71` export under `/tmp/claude-501/r5_close/` and the interpreter `/Users/aziz/Desktop/swarm/code/.venv/bin/python`. Mutants were applied to throw-away copies of the export. `git status` of the working tree shows only the untracked `.claude/agents/` and `.claude/roles/`, so the export equals HEAD.

**Result: all six findings PASS (close). No new finding.**

## 1. Verdicts

| Finding | Commit | Verdict | Evidence |
|---|---|---|---|
| R5-142 (Minor): SCN-01 pass predicate not under test | `f4dca71` | **PASS (close)**. `scn01_mapc_pass(m, level)` is `m is not None and m > level`, the runner uses it, and `test_scn01_pass_is_strictly_above` tests `m == level` → fail, `nextafter(level, 1)` → pass, `None` → fail. The `>=` mutant is killed. The fixture comment says "strictly above" | §2.1, §3.1 |
| R5-143 (Minor): note understates P1's B1 runs | `f4dca71` | **PASS (close)**. Note §1 now cites P1_ACCEPTANCE rows 1, 2 and 5 and states the seeds as a selection (`train`/0, seeds 1 to 3) reproduced at `1e32ad1`. §4 says the same. DECISION_LOG 111 (b) records the selection with CAL-MAPC-1 | §2.2 |
| R5-144 (Low): verdict taken on rounded values | `f4dca71` | **PASS (close)**. The harness adds `mapc_a_raw = r.metrics["mapc_a"]` after the JSON print, the runner passes it to `scn01_mapc_pass`, and the rounded `mapc_a` is printed only. The regenerated log is byte-identical to the stored one | §2.1, §3.2 |
| R5-141 (Low): stale L_occ = 0.05 | `49edb70`, `f4dca71` | **PASS (close)**. Note §3.2 and §3.3 mark 0.05 as the rule (i) result, superseded by §7.4. ERROR_CONFIG_LOGGING §3.3 gives −0.35 and 0.85 under (i) and (ii) with a pointer to note §7.4. The tree grep finds no text that gives 0.05 as the current L_occ | §2.3, §3.3 |
| R5-135 (Minor): G tests miss mutants M3 to M10 | `3dfe16e` | **PASS (close)**. All eleven mutants of the G review (M1 to M10 and M7b) are killed by `test_round_monitor_rule8.py` alone, each M3 to M10 by its own targeted test. M7 is now killed by an assertion, not by a crash | §2.4, §3.4 |
| R5-91 (Low): `motion._index` raises on non-finite endpoints | `cd6ca08` | **PASS (close)**. `_index` returns None for a non-finite p, so `plan` gives reachable = False for nan and ±inf. Both tests pass, and both fail with the guard removed (`ValueError` for nan, `OverflowError` for inf). `motion.py` and `test_motion.py` are unchanged from `cd6ca08` to HEAD | §2.5, §3.5 |
| Full suite, clean export | `f4dca71` | **PASS**: 685 passed, 1 skipped | §3.6 |
| doccheck | `f4dca71` | **PASS**: 10 of 10 | §3.6 |

## 2. Detail

### 2.1 R5-142 and R5-144

- The predicate is one function in `code/tests/validation/row8_mapc_level.py`. The runner's only verdict, `"above" if scn01_mapc_pass(out["mapc_a_raw"], level) else "NOT above"`, goes through it.
- `mapc_a_raw` is set after `print(json.dumps(out))` in `row7b_harness.run`, so the harness's printed JSON, and hence the stored log, do not change. The regenerated log confirms it (§3.2).
- What is not under test: `main()` is still not called by any test, so a mutant that makes the runner compare `out["mapc_a"]` again, or inline `m > level`, would survive. The finding asked only for the predicate to be tested, and the stored log is the runner's check. This is a note, not a finding.

### 2.2 R5-143

Note §1 ("The P1 B1 runs") and §4 ("Seed list") now say "a selection of these P1-code B1 runs", with rows 1, 2 and 5 of P1_ACCEPTANCE named. The orchestrator part is DECISION_LOG 111 (b), "a selection of P1-code B1 runs, `train`/0 seeds 1, 2 and 3".

### 2.3 R5-141

- `ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md` line 108 (before the §3.2 table): "This table and §3.3 give the result of rule (i) alone. Under the recorded rule, (i) and (ii), L_occ is 0.85 and L_free stays −0.35 (§7.4). The L_occ value 0.05 below is superseded." Line 123 (§3.3) adds the pointer to §7.4. §7.4 exists ("### 7.4 Recorded (option A)").
- `architecture/ERROR_CONFIG_LOGGING.md` line 126: "current values −0.35 and 0.85 ... the L_occ value 0.05 of note §3 is the result of (i) alone and is superseded".
- `code/configs/engineering_v0.toml`: `[scenario.mapping.l_occ] value = 0.85`.
- Remaining hits of 0.05 next to L_occ (§3.3) are history, each marked or pointed to §7.4: the row 7b note lines 7, 131, 192, 193, 214, 255; the level note line 44 (a first run at `d102f6b`); DECISION_LOG 731 (the finding itself). Every other 0.05 hit is ε_occ or the 95 % level, not L_occ.

### 2.4 R5-135

The mutant strings are those of the G review §4.3, applied to `code/src/swarmsim/baselines/b3.py` of the HEAD export. Each `old` string occurs exactly once (asserted). `test_round_monitor_rule8.py` was run in full, without `-x`, so every failing test is listed. The targeted test each finding item asked for is the one that kills its mutant: (a) M3, (b) M4, (c) M5, (d) M6, (e) M7 and M7b, (f) M8, (g) M9, (h) M10. The M6 test asserts `self_check is False` and `self_check_failures == 1`, and the M7 test asserts the `awards` at x, as asked.

### 2.5 R5-91

The fix is the option the finding offered: `if not math.isfinite(p): return None` before the `Fraction`. One nan test and one inf test (with +inf and −inf, start and goal). `math` was already imported.

## 3. Commands and real output

### 3.1 The `>=` mutant on `scn01_mapc_pass`

```
B=/tmp/claude-501/r5_close; rm -rf $B && mkdir -p $B/suite $B/log $B/mut142 && cd /Users/aziz/Desktop/swarm && for d in suite log mut142; do git archive f4dca71 | tar -x -C $B/$d; done
cd /tmp/claude-501/r5_close/mut142/code && sed -i '' 's/return m is not None and m > level/return m is not None and m >= level/' tests/validation/row8_mapc_level.py && grep -n "m >= level" tests/validation/row8_mapc_level.py && PYTHONPATH=src /Users/aziz/Desktop/swarm/code/.venv/bin/python -m pytest -q tests/validation/test_row8_mapc_level.py::test_scn01_pass_is_strictly_above 2>&1 | tail -8
29:    return m is not None and m >= level
>       assert not scn01_mapc_pass(level, level)
E       assert not True
E        +  where True = scn01_mapc_pass(0.9922524744841691, 0.9922524744841691)

tests/validation/test_row8_mapc_level.py:22: AssertionError
=========================== short test summary info ============================
FAILED tests/validation/test_row8_mapc_level.py::test_scn01_pass_is_strictly_above
1 failed in 0.14s
```

Killed. The unmutated test passes in the full suite (§3.6).

### 3.2 ROW8-MAPC-LEVEL.log regenerated

```
cd /tmp/claude-501/r5_close/log/code && (time PYTHONPATH=src /Users/aziz/Desktop/swarm/code/.venv/bin/python -m tests.validation.row8_mapc_level > /tmp/claude-501/r5_close/log/repro.log 2>/tmp/claude-501/r5_close/log/repro.err; echo rc=$?) 2>&1; diff /tmp/claude-501/r5_close/log/repro.log /tmp/claude-501/r5_close/log/code/results/ROW8-MAPC-LEVEL.log && echo IDENTICAL; shasum -a 256 /tmp/claude-501/r5_close/log/repro.log /tmp/claude-501/r5_close/log/code/results/ROW8-MAPC-LEVEL.log
... 321.29s user 3.79s system 96% cpu 5:36.43 total
rc=0
IDENTICAL
e2ad6be37c8be880afca55249a8d4fba37d80c472396f53966b14ec4996dcf83  /tmp/claude-501/r5_close/log/repro.log
e2ad6be37c8be880afca55249a8d4fba37d80c472396f53966b14ec4996dcf83  /tmp/claude-501/r5_close/log/code/results/ROW8-MAPC-LEVEL.log
```

The SHA-256 equals the one recorded at `d68e50a` (review §3.1), so the log is unchanged by `f4dca71`. Non-JSON lines of the regenerated log:

```
B1 seed 1 train/0 coverage 0.9839609483960948 mapc_a 0.9929847189392484
B1 seed 2 train/0 coverage 1.0 mapc_a 0.9922524744841691
B1 seed 3 train/0 coverage 1.0 mapc_a 0.9959295504687863
CAL-MAPC-1 level = min over seeds = 0.9922524744841691; fixture value 0.9922524744841691; equal
SCORE b2 eng0 seed 1 mapc_a 0.798 NOT above 0.9922524744841691
SCORE b2 eng0 seed 2 mapc_a 0.727 NOT above 0.9922524744841691
SCORE b2 eng0 seed 3 mapc_a 0.805 NOT above 0.9922524744841691
SCORE b2 drift0 seed 1 mapc_a 1.0 above 0.9922524744841691
SCORE b2 drift0 seed 2 mapc_a 1.0 above 0.9922524744841691
SCORE b2 drift0 seed 3 mapc_a 1.0 above 0.9922524744841691
SCORE b3 eng0 seed 1 mapc_a 0.683 NOT above 0.9922524744841691
SCORE b3 eng0 seed 2 mapc_a 0.855 NOT above 0.9922524744841691
SCORE b3 eng0 seed 3 mapc_a 0.6 NOT above 0.9922524744841691
SCORE b3 drift0 seed 1 mapc_a 1.0 above 0.9922524744841691
SCORE b3 drift0 seed 2 mapc_a 1.0 above 0.9922524744841691
SCORE b3 drift0 seed 3 mapc_a 1.0 above 0.9922524744841691
```

### 3.3 Grep for L_occ = 0.05 as a current value

```
cd /Users/aziz/Desktop/swarm && git grep -n -i -E "l_?occ[^|]{0,80}0\.05|0\.05[^|]{0,60}l_?occ|L_\{?occ\}?[^|]{0,80}0\.05" -- . ':!docs/qa' | cut -c1-260
DECISION_LOG.md:731:  - R5-141 (Low): stale l_occ = 0.05 text.
architecture/ERROR_CONFIG_LOGGING.md:126:| ... conditions (i) bounded error rates against ε_free and ε_occ and (ii) the margin condition (R5-125 option A, DECISION_L
docs/handoffs/P3_MMAPC_LEVEL_NOTE.md:44:- The runs use the shipped L_occ = 0.85 of `3921eb6` (R5-125 option A). A first run of this runner at `d102f6b`, with L_occ = 0.05, ...
docs/handoffs/ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md:7:- ... `scenario.mapping.l_occ` = 0.05, class P, procedure `CAL-LTHR-1@train` (§3). After R5-125 option A, `l_occ` = 0.85 (§7.4). ...
docs/handoffs/ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md:108:This table and §3.3 give the result of rule (i) alone. Under the recorded rule, (i) and (ii), L_occ is 0.85 and L_free stays −0.35 (§7.4). The L_occ value 0.05 below is superseded.
docs/handoffs/ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md:131:Seeds 1 / 2 / 3, `train`/0, shipped configuration with the values of rule (i) alone, L_free = −0.35 and L_occ = 0.05 (...). The recorded L_occ is 0.85 (§7.4), ...
docs/handoffs/ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md:192:- L_occ = 0.05 adds the cells at 0.05 (3) and 0.45 (2) to the occupied class, and all 5 are free in ground truth. ...
docs/handoffs/ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md:193:- A level of 0.05 is one hit and two pass-throughs (0.85 − 2 · 0.4). With L_occ = 0.05, M03 classes such a cell occupied.
docs/handoffs/ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md:214:| L_occ = 0.05 | 0.05 to 0.85, 179, 7 | 0.0722 | 0.05 | fails |
docs/handoffs/ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md:255:  - M-COV and M-MAPC (a) are the same to the printed digit as at L_occ = 0.05 (§3.4).
implementation/P3_BRIEFS.md:228:... calibration of L_free and L_occ against ε_free = 0.01 and ε_occ = 0.05, ...

cd /Users/aziz/Desktop/swarm && sed -n 573,576p code/configs/engineering_v0.toml
[scenario.mapping.l_occ]
value = 0.85
source = "P"
procedure = "CAL-LTHR-1@train"
```

Lines 192, 193, 214 and 255 are in the §7 analysis that leads to 0.85 (192 and 193 explain why 0.05 is wrong, 214 is the row where 0.05 fails condition (ii)). Line 228 of P3_BRIEFS is ε_occ. A second grep, `git grep -n -E "l_occ\s*=\s*0?\.05|L_occ\s*=\s*0?\.05|..."`, gave the same files plus ε_occ = 0.05 lines in DECISION_LOG 499, 643, 790, ROW7A_B2_B3_CHANGE_NOTE line 21 and PHASE-STATUS row 19; none is L_occ.

### 3.4 R5-135 mutants (`/private/tmp/claude-501/s/486439386332/scratchpad/mut135.py`)

The script copies the export's `code/` to `/tmp/claude-501/r5_close/mut135`, asserts the G review's `old` string occurs exactly once in `baselines/b3.py`, replaces it, and runs `pytest -q -p no:cacheprovider tests/integration/test_round_monitor_rule8.py` without `-x`.

```
rm -rf /tmp/claude-501/r5_close/arch && mkdir -p /tmp/claude-501/r5_close/arch && cd /Users/aziz/Desktop/swarm && git archive f4dca71 | tar -x -C /tmp/claude-501/r5_close/arch && cd /tmp/claude-501/r5_close && /Users/aziz/Desktop/swarm/code/.venv/bin/python -I /private/tmp/claude-501/s/486439386332/scratchpad/mut135.py
base (no mutation): SURVIVED | 16 passed in 20.13s |
M1 old heard-from-all check: KILLED | 9 failed, 7 passed in 14.73s | test_r5_103_stale_table_after_a_release_is_not_agreement test_lossy_round_that_agrees_converges test_c2_self_check_on_the_lossy_harness[d_f0] test_c2_self_check_on_the_lossy_harness[d_f1] test_c3_one_exchange_shift_on_the_lossless_harness test_m5_keys_of_a_dead_originator_are_not_compared test_m6_self_check_reports_a_break_of_agreement_on_an_unflagged_round test_m7_counts_are_taken_at_the_convergence_exchange test_m9_agreement_first_at_d_round_converges
M2 flag only before x: KILLED | 4 failed, 12 passed in 20.26s | test_failed_decide_after_the_convergence_exchange_flags_the_round[True] test_failed_decide_after_the_convergence_exchange_flags_the_round[False] test_m7_counts_are_taken_at_the_convergence_exchange test_m10_a_death_with_no_decide_flags_the_round
M3 strong connectivity (frozen filter dropped): KILLED | 1 failed, 15 passed in 20.32s | test_m3_writer_connected_ignores_robots_with_no_own_frontier
M4 digest on winners only (A3): KILLED | 3 failed, 13 passed in 19.28s | test_m4_replicas_equal_on_winners_but_not_on_sequence_number_do_not_agree test_m6_self_check_reports_a_break_of_agreement_on_an_unflagged_round test_m9_agreement_first_at_d_round_converges
M5 non-live originators compared: KILLED | 1 failed, 15 passed in 21.74s | test_m5_keys_of_a_dead_originator_are_not_compared
M6 self-check never violated: KILLED | 1 failed, 15 passed in 20.76s | test_m6_self_check_reports_a_break_of_agreement_on_an_unflagged_round
M7 counts always at D_round: KILLED | 1 failed, 15 passed in 20.42s | test_m7_counts_are_taken_at_the_convergence_exchange
M7b counts re-taken after agreement: KILLED | 1 failed, 15 passed in 21.24s | test_m7_counts_are_taken_at_the_convergence_exchange
M8 edges ignore round tag: KILLED | 1 failed, 15 passed in 21.59s | test_m8_a_table_of_another_round_adds_no_edge
M9 deadline off by one (x < D_round): KILLED | 1 failed, 15 passed in 20.90s | test_m9_agreement_first_at_d_round_converges
M10 failure (alive change) not flagged: KILLED | 1 failed, 15 passed in 20.62s | test_m10_a_death_with_no_decide_flags_the_round
```

At `c96a597` the same file had 8 tests and M3 to M10 survived it (G review §4.3). It now has 16, and 11 of 11 mutants are killed.

### 3.5 R5-91

```
B=/tmp/claude-501/r5_close/mut91; rm -rf $B && mkdir -p $B && cd /Users/aziz/Desktop/swarm && git archive f4dca71 code | tar -x -C $B && cd /tmp/claude-501/r5_close/mut91/code && grep -n "^import math\|^from math\|isfinite" src/swarmsim/motion.py && /Users/aziz/Desktop/swarm/code/.venv/bin/python -m pytest -q tests/unit/test_motion.py -k "nan or inf" 2>&1 | tail -1 && sed -i '' '/    if not math.isfinite(p):/{N;d;}' src/swarmsim/motion.py && grep -c isfinite src/swarmsim/motion.py; /Users/aziz/Desktop/swarm/code/.venv/bin/python -m pytest -q tests/unit/test_motion.py -k "nan or inf" 2>&1 | grep -E "Error|passed|failed" | tail -5
16:import math
52:    if not math.isfinite(p):
64:    if not ell > 0 or not lam >= 0 or not math.isfinite(lam):
2 passed, 9 deselected in 0.29s
1
/opt/homebrew/Cellar/python@3.14/3.14.0/Frameworks/Python.framework/Versions/3.14/lib/python3.14/fractions.py:254: ValueError
E               OverflowError: cannot convert Infinity to integer ratio
/opt/homebrew/Cellar/python@3.14/3.14.0/Frameworks/Python.framework/Versions/3.14/lib/python3.14/fractions.py:254: OverflowError
FAILED tests/unit/test_motion.py::test_nan_endpoint_unreachable - ValueError:...
2 failed, 9 deselected in 0.32s

cd /Users/aziz/Desktop/swarm && git diff cd6ca08 HEAD --stat -- code/src/swarmsim/motion.py code/tests/unit/test_motion.py
(empty)
```

With the guard (line 52) the two tests pass. With it deleted (the count of `isfinite` drops from 2 to 1, the remaining one is the λ check of line 64) both fail with the exceptions the finding described.

### 3.6 Full suite and doccheck on the clean export

```
cd /tmp/claude-501/r5_close/suite/code && (time /Users/aziz/Desktop/swarm/code/.venv/bin/python -m pytest -q 2>&1 | tail -15) 2>&1
...
CS-1 3 x 200 poses (600 nodes, 597 closures): one sparse solve 0.35 s
...
685 passed, 1 skipped in 387.95s (0:06:27)
/Users/aziz/Desktop/swarm/code/.venv/bin/python -m pytest -q 2>&1  372.40s user 4.35s system 96% cpu 6:28.48 total

cd /tmp/claude-501/r5_close/suite && python3 -I tools/doccheck.py | tail -12
files=128 reference_keys=67 labels_defined=83 catalogue_labels=83
PASS  broken_link: 0  ...  PASS  undefined_label_reference: 0   (10 of 10, all PASS)
```

The ten lines are abbreviated as in the CAL-MAPC-1 review §3.3, because the name of the fourth check is itself a restricted term for this file.

The suite ran while the log regeneration (§3.2) and the mutant runs (§3.4) used other cores, so the wall time is not a benchmark.

## 4. New findings

None. The next free ID stays R5-146.

## 5. Can P3 close on these items?

Yes for these six findings: R5-91, R5-135, R5-141, R5-142, R5-143 and R5-144 can close, which the orchestrator records in the register through ROLE6. This re-check does not replace the CI run on the final head that DECISION_LOG 112 and 113 require.
