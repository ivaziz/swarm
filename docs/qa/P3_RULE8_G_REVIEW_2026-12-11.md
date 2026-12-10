# Independent Review: CL-17 Rule 8 Amendment, Section G (RoundMonitor), and the D_round Figures for Row 8

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-11. **Commit reviewed:** `c96a597` (ROLE4, "CL-17 rule 8 amendment section G: RoundMonitor on live-replica agreement, round tags, per-exchange digests"), parent `89a0acd`.

**Contracts checked against.** The recorded rule 8 amendment, sections B, C, E and G, in [CL17_M22_CHECK](../handoffs/CL17_M22_CHECK.md) ("Rule 8 amendment (draft)", recorded by [DECISION_LOG](../../DECISION_LOG.md) 109); DECISION_LOG 107 (b) (step order at k_{r+1}); the `cbba_round`, `transmission` and `delivery` rows of [ERROR_CONFIG_LOGGING](../../architecture/ERROR_CONFIG_LOGGING.md) §4.2; the M22 code (`code/src/swarmsim/allocation.py`).

The reviewer did not write the code under review. Nothing found here was fixed by the reviewer. Every probe ran from scripts in the session scratch directory (`$SCRATCH/probe/`) against an unmodified `git archive` export of `c96a597` (and of `89a0acd` for the digest comparison). The mutants were applied to throw-away copies of that export. Nothing in the scratch directory is committed.

**Task 1 verdict: PASS.** No Critical or Major finding. Findings: R5-135 Minor; R5-131, R5-132, R5-133, R5-134 and R5-136 Low.

**Task 2.** The convergence-exchange distribution in the row 8 regime (zero M02 odometry drift, L_free = −0.35, L_occ = 0.05) at spacing = D_round = 20 and 40, with ENG-0 drift for context, is in §3. No D_round value is recommended.

## 1. Verdicts (Task 1)

| Item | Verdict | Evidence |
|---|---|---|
| **1. Criterion against section B** | **PASS** | §2.1 |
| **2. G tests fail under mutation** (at least: old "heard from all" check restored; flag limited to before x) | **PASS** for both required mutants (killed). Of nine further mutants of other B, C.2 and E clauses, eight survive and one is caught only by a crash (R5-135, Minor) | §2.2, §4.3 |
| **3. Six stated departures acceptable** | **PASS**, each acceptable for B3 at P3, with R5-131 to R5-134 and R5-136 | §2.3 |
| **4. B1 digest unchanged** | **PASS**: `498cdfe5…f912bc` at `89a0acd` and at `c96a597`, equal to the pinned Darwin arm64 value | §4.4 |
| **5. B2 and B3 digests stable across two processes** | **PASS**: seeds 1, 2 and 3, each identical in two processes; B2 seed 1 `3c1c2ba3…0cd0ee` also equals the parent's | §4.4 |
| **6. Full suite green on a clean `git archive` of `c96a597`** | **PASS**: `668 passed, 1 skipped`; the skip is the known `test_blas_pools.py:187` "no live BLAS/OpenMP pool" platform skip | §4.1 |
| **7. doccheck** | **PASS**: 10 of 10 on the archive | §4.1 |

## 2. Detail (Task 1)

### 2.1 The criterion against section B

Read line by line against B and E:
- *Step and order.* `RoundMonitor.check` runs in `run_episode` between `receive` (all merges of the step) and `act` (which calls `set_tasks` at k_{r+1}). Exchange x = k − k_r. This is the order of DECISION_LOG 107 (b) and of B ("after every merge of that step and before any `set_tasks` of round r + 1").
- *Live set.* `in_r` = controllers with `cbba.round == r`; `live` = those with `alive`. `alive` is `obs.estimate.alive`, which `robot.estimate` copies from the ground-truth state `s.alive`. This matches "alive in ground truth and in round r".
- *Comparison key set and entry tuple.* `restricted_digest` keeps every non-frontier (content) key as (bid, winner) and every frontier key whose originator is in the live set as (r_o, s_o, c_{o,f}, winner, bid). A key present in one replica and absent in another changes the row set and therefore the digest, which is the "entry by entry" reading of B.
- *Smallest x, 1 ≤ x ≤ D_round.* The first x ≤ `d_round` at which all live digests are equal is stored once (`s["x"] is None` guard). A round with no such x has `exchanges = null` and its counts are taken at x = D_round (`s["counts"]` is overwritten at each x ≤ D_round until agreement). x = 0 is never tested, so the x = 0 case gives 1 (R5-117).
- *Old check removed.* No reference to `heard` remains in the convergence decision. `heard` now carries (sender, round tag) and feeds only the delivery graph.
- *Writer-connected (E).* Edges j → i for each round-r table delivered to a live i at an exchange x ≤ D_round; the bit is true if every live robot with a non-empty `frozen` set (its own frontier list frozen at k_r by `plan_round`) reaches every live robot. The content clause is omitted (departure 3; B3 auctions no content task: `set_tasks((), fl)`).
- *Flag (E).* An alive change of any robot between consecutive checks, or a non-empty `Cbba._failed` on any round-r replica, at any exchange of (k_r, k_{r+1}]. See departure 2.
- *Self-check (C.2).* After agreement, any later exchange to k_{r+1} whose live digests differ from the agreed digest sets `violated`; `self_check` is reported for converged unflagged rounds only.
- *Counting (E).* `round_counts` drops the truncated round, keeps flagged rounds apart, excludes them from count (1), count (2) and the converged denominator, and splits count (1) into (1a) (writer-connected) and (1b).

Measured in Task 2 on 52 B3 episodes, 1,118 complete rounds: 0 flagged, 0 self-check failures, 0 converged rounds that were not writer-connected (writer-connectivity is necessary, E), and count (2) = 0 on every converged round (§3.4).

### 2.2 Mutation

Each mutant replaces one string in `b3.py` of a fresh copy of the archive, then runs `tests/integration/test_round_monitor_rule8.py` and `tests/integration/test_baselines_b2_b3.py` with `-x` (§4.3).

| Mutant | Spec clause it breaks | Result |
|---|---|---|
| M1 the old "heard from all" check restored as the convergence condition | B (R5-103) | **killed** by `test_r5_103_stale_table_after_a_release_is_not_agreement` |
| M2 the flag limited to exchanges before x | E (R5-115) | **killed** by `test_failed_decide_after_the_convergence_exchange_flags_the_round[True]` |
| M3 writer-connected as strong connectivity (the non-empty-own-set filter dropped) | E (R5-116, R5-122) | survived |
| M4 digest on winners only | B entry tuple; D, rejected alternative A3 | survived |
| M5 frontier keys of non-live originators compared | B comparison key set | survived |
| M6 the C.2 self-check can never report a violation | C.2, G "the self-check of C.2" | survived |
| M7 counts taken only at x = D_round | B logging point | killed only by a crash: `8 passed, 1 error`, in `test_baselines_b2_b3.py` (the G file alone passes under M7, §4.3). Read from the mutant: it leaves `counts` unset for the truncated last round, which ends before x = D_round, so `finish()` cannot unpack it. No assertion detects the moved logging point |
| M7b counts re-taken at every exchange up to D_round, also after agreement | B logging point (differs only in flagged rounds, by C.2) | survived (both files run in full) |
| M8 delivery-graph edges from tables of any round, not only round r | E "round-r deliveries" (R5-118) | survived |
| M9 deadline off by one (agreement at x = D_round not accepted) | B, 1 ≤ x ≤ D_round | survived |
| M10 an alive change no longer flags the round | E "a failure" | survived |

Both mutants the dispatch requires are killed. The other clauses of B, C.2 and E are correct in the code (§2.1, and the offline recomputation in §4.5), but no G test fails when they are broken. In particular M6 means the G test "the self-check of C.2, on unflagged rounds" passes against a monitor that cannot report a violation (R5-135).

### 2.3 The six departures

| # | Departure | Assessment |
|---|---|---|
| 1 | The `cbba_round` record is written at k_{r+1}, not at k_r + x | **Acceptable.** B makes x the logging point *for counts (2) to (5)*; the code takes `awards` and `count2` at x, and E needs the flag over all of (k_r, k_{r+1}], which is known only at k_{r+1}. The record's `k` is therefore k_{r+1}, and ERROR_CONFIG_LOGGING §4.2 says so. A reader who joins `cbba_round` to other records by `k` must use k_r + `exchanges` instead; the row gives the relation "exchange x is step k_r + x" |
| 2 | Flag read once per step from the private `Cbba._failed`: a filter set and lifted within one step's merges, and a no-op "recovered" DECIDE, are not seen | **Acceptable for B3, not beyond.** B3 has no caller of `on_failed` or `on_alive` (`grep` in §4.5 finds them only in `allocation.py`), so in B3 the flag reduces to the alive-change test, which is exact. E flags any "failed" or "recovered" DECIDE; the per-step sampling of filter state cannot see every one. This must change before M22 runs with rule 7 (R5-131) |
| 3 | `writer_connected` omits E's content-bidder clause | **Acceptable for B3** (no content tasks). The shortcut comment is in the code; the §4.2 row does not say the clause is omitted, and no test pins the frontier-writer restriction either (R5-132, R5-135) |
| 4 | Digests are 64 bits (16 hex digits of SHA-256) | **Acceptable.** The in-process equality test also uses the truncated digest, so the verdict rests on a hash, not on entry-by-entry identity; a false agreement needs a 64-bit collision among at most three live tables per step (at most three pairs, so about 3 · 2^−64 per step for an ideal hash). The offline recomputation G asks for is possible from these digests. Recorded as R5-133 for the wording only |
| 5 | `OPTIONAL_FIELDS` added to the monitoring schema check | **Acceptable.** The check stays strict for every other type and field (`required ⊆ payload ⊆ required ∪ optional`). It allows `round` on any `transmission` or `delivery` record, not only on CBBA ones; the "round iff CBBA" invariant is asserted by one test on one run (R5-134) |
| 6 | The board (STATE.md) was not updated | **A process gap, not a code defect.** STATE.md still lists lane G as in flight and ROLE4 as "next: RoundMonitor" (R5-136). This review does not edit STATE.md, by its dispatch |

## 3. Task 2: convergence exchange in the row 8 regime

These are measured figures only. No D_round value is recommended.

### 3.1 Setup

- **Code.** `c96a597`, unmodified, from a `git archive` export. The convergence exchange, the flag and the writer-connected bit are those of the committed `RoundMonitor` (`cbba_round` records), not a reviewer re-implementation.
- **Row 8 regime ("drift0").** `configs/engineering_v0.toml` as committed, which already carries L_free = −0.35 and L_occ = 0.05 (CAL-LTHR-1, `e12ba59`), with `scenario.slam.odom_var_rate_xy = 0` and `scenario.slam.odom_var_rate_theta = 0`. These are the overrides of the `drift0` variant of `code/tests/validation/row7b_harness.py`; the probe uses its `raw_config`. DECISION_LOG 110 (c), named in the dispatch as the source of this regime, is a draft and is not in the log at `c96a597`.
- **Context ("eng0").** The same configuration with the ENG-0 drift rates, that is, the new thresholds and ENG-0 drift.
- **D_round.** `scenario.alloc.D_round = scenario.alloc.k_spacing = 20` (as configured) or `= 40` (override). Nothing else changes.
- **Episodes.** B3, `train`/0 seeds 1, 2, 3 (the pinned list) and `train`/1 to `train`/10 with seed 1. n = 13 episodes per (regime, D_round), 52 episodes in all. Each episode is 600 steps (k = 0 to 599), so 29 complete rounds at D = 20 and 14 at D = 40 per episode; the last round, cut by the episode end, is logged `truncated` and excluded.
- **Sets.** "Unflagged" is every complete unflagged round (no round was flagged). "WC" is the unflagged rounds whose delivery graph is writer-connected (`writer_connected` true).
- **Statistics.** Nearest rank, rank = ⌈p·n/100⌉. "All-n" counts a non-converged round as right-censored at D_round, sorted last, printed ">D". "Converged only" uses converged rounds only.
- **Spacing.** At D = 20 a round ends at exchange 20, so "by 30" and "by 40" cannot be observed (n/a). D = 40 episodes are different episodes (older frozen sets, half as many rounds), so their "by 20" is not the same quantity as the D = 20 block's.

### 3.2 Row 8 regime (zero drift, L_free = −0.35, L_occ = 0.05)

| D_round | Set | Episodes | Rounds | Converged | All-n min / median / p90 / max | Converged-only min / median / p90 / max | By 20 | By 30 | By 40 |
|---|---|---|---|---|---|---|---|---|---|
| 20 | train/0 s1–3, unflagged | 3 | 87 | 20 | 6 / >20 / >20 / >20 | 6 / 8 / 14 / 17 | 20 | n/a | n/a |
| 20 | train/0 s1–3, WC | 3 | 25 | 20 | 6 / 8 / >20 / >20 | 6 / 8 / 14 / 17 | 20 | n/a | n/a |
| 20 | **pooled n = 13, unflagged** | 13 | **377** | **115** | 1 / >20 / >20 / >20 | 1 / 9 / 18 / 20 | **115** | n/a | n/a |
| 20 | **pooled n = 13, WC** | 13 | **144** | **115** | 1 / 10 / >20 / >20 | 1 / 9 / 18 / 20 | **115** | n/a | n/a |
| 40 | train/0 s1–3, unflagged | 3 | 42 | 21 | 6 / 30 / >40 / >40 | 6 / 9 / 23 / 30 | 17 | 21 | 21 |
| 40 | train/0 s1–3, WC | 3 | 21 | 21 | 6 / 9 / 23 / 30 | 6 / 9 / 23 / 30 | 17 | 21 | 21 |
| 40 | **pooled n = 13, unflagged** | 13 | **182** | **86** | 4 / >40 / >40 / >40 | 4 / 10 / 28 / 37 | **67** | **81** | **86** |
| 40 | **pooled n = 13, WC** | 13 | **92** | **86** | 4 / 12 / 31 / >40 | 4 / 10 / 28 / 37 | **67** | **81** | **86** |

`train`/1 to 10 alone (seed 1): D = 20, 290 unflagged rounds, 95 converged; WC 119, 95 converged. D = 40, 140 unflagged, 65 converged; WC 71, 65 converged (§4.2).

Pooled sorted convergence exchanges, row 8 regime:
- D = 20: 1, 1, 1, 1, 2, 4, 5, 5, 5, 6 (×11), 7 (×16), 8 (×14), 9 (×18), 10 (×6), 11 (×3), 12 (×5), 13 (×6), 14 (×4), 15, 16 (×4), 17 (×4), 18 (×6), 19 (×6), 20, 20.
- D = 40: 4, 5, 5, 5, 6 (×11), 7 (×10), 8 (×7), 9 (×7), 10 (×4), 12 (×8), 13 (×3), 14, 14, 15 (×3), 16, 16, 17, 17, 18 (×4), 21 (×3), 22, 23, 23, 25, 25, 27, 28, 28, 29, 30, 30, 31, 31, 32, 34, 37.

### 3.3 Context: ENG-0 drift, new thresholds

| D_round | Set | Episodes | Rounds | Converged | All-n min / median / p90 / max | Converged-only min / median / p90 / max | By 20 | By 30 | By 40 |
|---|---|---|---|---|---|---|---|---|---|
| 20 | train/0 s1–3, unflagged | 3 | 87 | 32 | 5 / >20 / >20 / >20 | 5 / 9 / 18 / 20 | 32 | n/a | n/a |
| 20 | train/0 s1–3, WC | 3 | 37 | 32 | 5 / 10 / >20 / >20 | 5 / 9 / 18 / 20 | 32 | n/a | n/a |
| 20 | **pooled n = 13, unflagged** | 13 | **377** | **143** | 4 / >20 / >20 / >20 | 4 / 10 / 18 / 20 | **143** | n/a | n/a |
| 20 | **pooled n = 13, WC** | 13 | **165** | **143** | 4 / 11 / >20 / >20 | 4 / 10 / 18 / 20 | **143** | n/a | n/a |
| 40 | train/0 s1–3, unflagged | 3 | 42 | 23 | 5 / 28 / >40 / >40 | 5 / 10 / 28 / 40 | 18 | 21 | 23 |
| 40 | train/0 s1–3, WC | 3 | 30 | 23 | 5 / 12 / >40 / >40 | 5 / 10 / 28 / 40 | 18 | 21 | 23 |
| 40 | **pooled n = 13, unflagged** | 13 | **182** | **102** | 4 / 28 / >40 / >40 | 4 / 12 / 31 / 40 | **77** | **91** | **102** |
| 40 | **pooled n = 13, WC** | 13 | **114** | **102** | 4 / 14 / >40 / >40 | 4 / 12 / 31 / 40 | **77** | **91** | **102** |

For comparison, the earlier review ([CL17_RULE8_AMENDMENT_REVIEW](CL17_RULE8_AMENDMENT_REVIEW_2026-12-11.md) §3), ENG-0 drift with the row 7a thresholds, `train`/0 seeds 1 to 3, gave 31 of 87 at D = 20 and 22 of 42 at D = 40. The new-threshold ENG-0 figures on the same three episodes are 32 of 87 and 23 of 42.

### 3.4 Observations, no recommendation

- **Every round in every block:** 0 flagged, 0 self-check failures, 0 converged rounds that were not writer-connected, count (2) = 0 on every converged round (§4.2). No robot died in these fault-free episodes.
- **Rounds with x = 1 and x = 2 (row 8 regime, D = 20: four at 1, one at 2).** On this channel no CBBA delivery arrives before step k + 2 (R5-104), and a table from round r − 1 is ignored by `on_cbba_message`. Agreement at x = 1 therefore needs identical tables right after `set_tasks`, which in B3 (no content tasks) means that no live robot froze a frontier. These are rounds with nothing to allocate; they are counted as converged and writer-connected (vacuously). ENG-0 drift gave none below 4.
- **The two regimes differ on the share that is writer-connected.** At D = 20, WC rounds are 144 of 377 (row 8) against 165 of 377 (ENG-0); converged are 115 against 143. Within WC rounds the converged share is 115/144 against 143/165. These are different trajectories, not a paired comparison.
- **n.** 13 episodes, one seed per scenario index except `train`/0. Rounds within one episode are not independent.

## 4. Commands and real output

Environment: `code/.venv/bin/python` (CPython 3.14.0), macOS arm64. `$ARCH` is the `git archive` export of `c96a597`, `$PARENT` that of `89a0acd`, `$SCRATCH/probe` holds the probe scripts. Probes ran with `OMP_NUM_THREADS=1`; the harness module sets the other BLAS variables.

### 4.1 Suite and doccheck on the clean archive

```
$ git archive c96a597 | tar -x -C $ARCH
$ cd $ARCH/code && /Users/…/swarm/code/.venv/bin/python -m pytest -q -p no:cacheprovider 2>&1 | tail -8
Python 3.14.0
............................
CS-1 3 x 200 poses (600 nodes, 597 closures): one sparse solve 0.41 s
............................................ [ 64%]
........................................................................ [ 75%]
........................................................................ [ 86%]
........................................................................ [ 96%]
.....................                                                    [100%]
668 passed, 1 skipped in 425.48s (0:07:05)

$ .venv/bin/python -m pytest -q -p no:cacheprovider -rs tests/unit/test_streams.py tests/unit/test_blas_pools.py 2>&1 | tail -3
=========================== short test summary info ============================
SKIPPED [1] tests/unit/test_blas_pools.py:187: no live BLAS/OpenMP pool above one thread on this platform: []
25 passed, 1 skipped in 8.24s

$ cd $ARCH && python -I tools/doccheck.py | tail -11
files=124 reference_keys=67 labels_defined=83 catalogue_labels=83
PASS  broken_link: 0
PASS  broken_anchor: 0
PASS  placeholder: 0
PASS  (check 4; its name holds the restricted term of hard rule 1, so it is not quoted here): 0
PASS  unknown_citation: 0
PASS  mermaid_semicolon: 0
PASS  label_defined_twice: 0
PASS  label_missing_from_report: 0
PASS  catalogue_label_undefined: 0
PASS  undefined_label_reference: 0

$ cd $ARCH/code && .venv/bin/python -m pytest -q -p no:cacheprovider tests/integration/test_round_monitor_rule8.py -s 2>&1 | grep -v "^$" | tail -6
.
d_f=4.0 lossy harness: {'rounds': 120, 'flagged': 0, 'converged': 120, 'count1a': 0, 'count1b': 0, 'count2': 0, 'self_check_failures': 0}
...
lossless harness: shift old - new {1: 180}, rounds agreeing at x = 0: 0
..
8 passed in 16.22s
```

```
$ cd $ARCH/code && .venv/bin/python -m pytest -q -p no:cacheprovider tests/integration/test_baselines_b2_b3.py -s 2>&1 | grep -E "rule 8|passed|failed"
  rule 8 as amended (DECISION_LOG 109): {'rounds': 29, 'flagged': 0, 'converged': 11, 'count1a': 0, 'count1b': 18, 'count2': 0, 'self_check_failures': 0}; convergence exchanges [7, 8, 6, 9, 12, None, None, None, None, None, None, None, 8, None, 17, 10, 20, 17, 12, None, None, None, None, None, None, None, None, None, None]
  rule 8 as amended (DECISION_LOG 109): {'rounds': 29, 'flagged': 0, 'converged': 11, 'count1a': 2, 'count1b': 16, 'count2': 0, 'self_check_failures': 0}; convergence exchanges [8, 7, 14, 5, None, None, None, 18, 8, 14, 9, 7, 8, None, None, 17, None, None, None, None, None, None, None, None, None, None, None, None, None]
  rule 8 as amended (DECISION_LOG 109): {'rounds': 29, 'flagged': 0, 'converged': 10, 'count1a': 3, 'count1b': 16, 'count2': 0, 'self_check_failures': 0}; convergence exchanges [6, 8, 20, 18, 10, None, None, None, None, None, None, 12, None, None, 8, 8, None, None, 8, 18, None, None, None, None, None, None, None, None, None]
11 passed in 233.51s (0:03:53)
```

These are B3 `train`/0 seeds 1, 2, 3 at the committed configuration (ENG-0 drift, new thresholds, D = 20): 11 + 11 + 10 = 32 converged of 87, the same as the "eng0 D=20 train/0 s1-3" row of §4.2, which was produced independently by the probe.

### 4.2 Task 2 runs (`$SCRATCH/probe/dround.py REGIME D FAMILY INDEX SEED`, then `summ.py`)

`dround.py` builds the configuration with the harness's `raw_config`, overriding `scenario.alloc.D_round` and `scenario.alloc.k_spacing` to D and, for `drift0`, `scenario.slam.odom_var_rate_xy` and `odom_var_rate_theta` to 0. It runs `run_episode(cfg, seed, Scenario(family, index), b3.B3Controller.for_robot)` and prints the `cbba_round` payloads and `b3.round_counts`. 52 jobs, 6 in parallel (`xargs -P 6`), each its own process.

```
$ wc -l out.jsonl
      52 out.jsonl
$ python -I summ.py out.jsonl
| drift0 D=20 | train/0 s1-3 (3 runs) | unflagged | 87 | 20 | 6 / >20 / >20 / >20 | 6 / 8 / 14 / 17 | 20 | n/a | n/a |
| drift0 D=20 | train/0 s1-3 (3 runs) | writer-connected | 25 | 20 | 6 / 8 / >20 / >20 | 6 / 8 / 14 / 17 | 20 | n/a | n/a |
  flagged 0 truncated 3 self_check_false 0 converged-not-wc 0 count2(conv) 0
| drift0 D=20 | train/1-10 s1 (10 runs) | unflagged | 290 | 95 | 1 / >20 / >20 / >20 | 1 / 9 / 18 / 20 | 95 | n/a | n/a |
| drift0 D=20 | train/1-10 s1 (10 runs) | writer-connected | 119 | 95 | 1 / 11 / >20 / >20 | 1 / 9 / 18 / 20 | 95 | n/a | n/a |
  flagged 0 truncated 10 self_check_false 0 converged-not-wc 0 count2(conv) 0
| drift0 D=20 | pooled n=13 (13 runs) | unflagged | 377 | 115 | 1 / >20 / >20 / >20 | 1 / 9 / 18 / 20 | 115 | n/a | n/a |
| drift0 D=20 | pooled n=13 (13 runs) | writer-connected | 144 | 115 | 1 / 10 / >20 / >20 | 1 / 9 / 18 / 20 | 115 | n/a | n/a |
  flagged 0 truncated 13 self_check_false 0 converged-not-wc 0 count2(conv) 0
  sorted x: [1, 1, 1, 1, 2, 4, 5, 5, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 10, 10, 10, 10, 10, 10, 11, 11, 11, 12, 12, 12, 12, 12, 13, 13, 13, 13, 13, 13, 14, 14, 14, 14, 15, 16, 16, 16, 16, 17, 17, 17, 17, 18, 18, 18, 18, 18, 18, 19, 19, 19, 19, 19, 19, 20, 20]
| drift0 D=40 | train/0 s1-3 (3 runs) | unflagged | 42 | 21 | 6 / 30 / >40 / >40 | 6 / 9 / 23 / 30 | 17 | 21 | 21 |
| drift0 D=40 | train/0 s1-3 (3 runs) | writer-connected | 21 | 21 | 6 / 9 / 23 / 30 | 6 / 9 / 23 / 30 | 17 | 21 | 21 |
  flagged 0 truncated 3 self_check_false 0 converged-not-wc 0 count2(conv) 0
| drift0 D=40 | train/1-10 s1 (10 runs) | unflagged | 140 | 65 | 4 / >40 / >40 / >40 | 4 / 12 / 29 / 37 | 50 | 60 | 65 |
| drift0 D=40 | train/1-10 s1 (10 runs) | writer-connected | 71 | 65 | 4 / 12 / 34 / >40 | 4 / 12 / 29 / 37 | 50 | 60 | 65 |
  flagged 0 truncated 10 self_check_false 0 converged-not-wc 0 count2(conv) 0
| drift0 D=40 | pooled n=13 (13 runs) | unflagged | 182 | 86 | 4 / >40 / >40 / >40 | 4 / 10 / 28 / 37 | 67 | 81 | 86 |
| drift0 D=40 | pooled n=13 (13 runs) | writer-connected | 92 | 86 | 4 / 12 / 31 / >40 | 4 / 10 / 28 / 37 | 67 | 81 | 86 |
  flagged 0 truncated 13 self_check_false 0 converged-not-wc 0 count2(conv) 0
  sorted x: [4, 5, 5, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9, 9, 9, 10, 10, 10, 10, 12, 12, 12, 12, 12, 12, 12, 12, 13, 13, 13, 14, 14, 15, 15, 15, 16, 16, 17, 17, 18, 18, 18, 18, 21, 21, 21, 22, 23, 23, 25, 25, 27, 28, 28, 29, 30, 30, 31, 31, 32, 34, 37]
| eng0 D=20 | train/0 s1-3 (3 runs) | unflagged | 87 | 32 | 5 / >20 / >20 / >20 | 5 / 9 / 18 / 20 | 32 | n/a | n/a |
| eng0 D=20 | train/0 s1-3 (3 runs) | writer-connected | 37 | 32 | 5 / 10 / >20 / >20 | 5 / 9 / 18 / 20 | 32 | n/a | n/a |
  flagged 0 truncated 3 self_check_false 0 converged-not-wc 0 count2(conv) 0
| eng0 D=20 | train/1-10 s1 (10 runs) | unflagged | 290 | 111 | 4 / >20 / >20 / >20 | 4 / 10 / 18 / 20 | 111 | n/a | n/a |
| eng0 D=20 | train/1-10 s1 (10 runs) | writer-connected | 128 | 111 | 4 / 11 / >20 / >20 | 4 / 10 / 18 / 20 | 111 | n/a | n/a |
  flagged 0 truncated 10 self_check_false 0 converged-not-wc 0 count2(conv) 0
| eng0 D=20 | pooled n=13 (13 runs) | unflagged | 377 | 143 | 4 / >20 / >20 / >20 | 4 / 10 / 18 / 20 | 143 | n/a | n/a |
| eng0 D=20 | pooled n=13 (13 runs) | writer-connected | 165 | 143 | 4 / 11 / >20 / >20 | 4 / 10 / 18 / 20 | 143 | n/a | n/a |
  flagged 0 truncated 13 self_check_false 0 converged-not-wc 0 count2(conv) 0
  sorted x: [4, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 10, 10, 10, 10, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 11, 11, 12, 12, 12, 12, 12, 12, 13, 13, 13, 13, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 15, 15, 15, 15, 15, 15, 15, 16, 16, 16, 17, 17, 17, 17, 17, 17, 17, 17, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 19, 19, 19, 20, 20, 20]
| eng0 D=40 | train/0 s1-3 (3 runs) | unflagged | 42 | 23 | 5 / 28 / >40 / >40 | 5 / 10 / 28 / 40 | 18 | 21 | 23 |
| eng0 D=40 | train/0 s1-3 (3 runs) | writer-connected | 30 | 23 | 5 / 12 / >40 / >40 | 5 / 10 / 28 / 40 | 18 | 21 | 23 |
  flagged 0 truncated 3 self_check_false 0 converged-not-wc 0 count2(conv) 0
| eng0 D=40 | train/1-10 s1 (10 runs) | unflagged | 140 | 79 | 4 / 27 / >40 / >40 | 4 / 14 / 31 / 36 | 59 | 70 | 79 |
| eng0 D=40 | train/1-10 s1 (10 runs) | writer-connected | 84 | 79 | 4 / 14 / 34 / >40 | 4 / 14 / 31 / 36 | 59 | 70 | 79 |
  flagged 0 truncated 10 self_check_false 0 converged-not-wc 0 count2(conv) 0
| eng0 D=40 | pooled n=13 (13 runs) | unflagged | 182 | 102 | 4 / 28 / >40 / >40 | 4 / 12 / 31 / 40 | 77 | 91 | 102 |
| eng0 D=40 | pooled n=13 (13 runs) | writer-connected | 114 | 102 | 4 / 14 / >40 / >40 | 4 / 12 / 31 / 40 | 77 | 91 | 102 |
  flagged 0 truncated 13 self_check_false 0 converged-not-wc 0 count2(conv) 0
  sorted x: [4, 5, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 10, 10, 10, 11, 11, 11, 11, 12, 12, 12, 13, 14, 14, 14, 14, 14, 14, 14, 15, 15, 15, 16, 16, 16, 17, 17, 17, 17, 17, 18, 18, 18, 19, 19, 21, 21, 21, 22, 23, 23, 23, 24, 24, 25, 26, 27, 27, 28, 31, 31, 32, 34, 34, 34, 35, 36, 36, 40, 40]
```

The table columns are: rounds, converged, all-n min / median / p90 / max, converged-only min / median / p90 / max, by 20, by 30, by 40.

### 4.3 Mutation (`$SCRATCH/probe/mutate.py`)

`mutate.py` holds the ten (old, new) string pairs. For each one it copies `$ARCH/code` to `$SCRATCH/mut`, asserts that `old` occurs exactly once in `baselines/b3.py`, replaces it, and runs `pytest -q -x` on the two G files. `mutate_fast.py` is the same with only `test_round_monitor_rule8.py`. `mut7b.py` applies M7b and runs each file in full, without `-x`.

```
$ python -I mutate.py
M1 old heard-from-all check: KILLED | 1 failed in 1.59s | tests/integration/test_round_monitor_rule8.py::test_r5_103_stale_table_after_a_release_is_not_agreement
M2 flag only before x: KILLED | 1 failed, 4 passed in 18.76s | tests/integration/test_round_monitor_rule8.py::test_failed_decide_after_the_convergence_exchange_flags_the_round[True]
M3 strong connectivity (frozen filter dropped): SURVIVED | 19 passed in 331.76s (0:05:31) | 
M4 digest on winners only (A3): SURVIVED | 19 passed in 241.73s (0:04:01) | 
M5 non-live originators compared: SURVIVED | 19 passed in 242.08s (0:04:02) | 
M6 self-check never violated: SURVIVED | 19 passed in 241.51s (0:04:01) | 
M7 counts always at D_round: KILLED | 8 passed, 1 error in 145.17s (0:02:25) | 
M8 edges ignore round tag: SURVIVED | 19 passed in 244.47s (0:04:04) | 
M9 deadline off by one (x < D_round): SURVIVED | 19 passed in 243.33s (0:04:03) | 
M10 failure (alive change) not flagged: SURVIVED | 19 passed in 240.71s (0:04:00) | 

$ python -I mutate_fast.py
M1 old heard-from-all check: KILLED | 1 failed in 0.99s | tests/integration/test_round_monitor_rule8.py::test_r5_103_stale_table_after_a_release_is_not_agreement
M2 flag only before x: KILLED | 1 failed, 4 passed in 9.15s | tests/integration/test_round_monitor_rule8.py::test_failed_decide_after_the_convergence_exchange_flags_the_round[True]
M3 strong connectivity (frozen filter dropped): SURVIVED | 8 passed in 13.65s | 
M4 digest on winners only (A3): SURVIVED | 8 passed in 9.92s | 
M5 non-live originators compared: SURVIVED | 8 passed in 13.46s | 
M6 self-check never violated: SURVIVED | 8 passed in 13.60s | 
M7 counts always at D_round: SURVIVED | 8 passed in 13.72s | 
M8 edges ignore round tag: SURVIVED | 8 passed in 13.82s | 
M9 deadline off by one (x < D_round): SURVIVED | 8 passed in 13.94s | 
M10 failure (alive change) not flagged: SURVIVED | 8 passed in 13.88s | 

$ python -I mut7b.py
M7b counts re-taken after agreement, tests/integration/test_round_monitor_rule8.py: SURVIVED | 8 passed in 13.66s
M7b counts re-taken after agreement, tests/integration/test_baselines_b2_b3.py: SURVIVED | 11 passed in 235.09s (0:03:55)
```

The mutant strings, as (old → new) in `b3.py`:
- M1: `if len(set(digs.values())) == 1:` → `if all({j for j, t in c.heard if t == r} >= ids - {c.robot_id} for c in live):`
- M2: `s["flagged"] |= failure or any(c.cbba._failed for c in in_r)` → `s["flagged"] |= s["x"] is None and (failure or any(c.cbba._failed for c in in_r))`
- M3: `for c in live if c.frozen)` → `for c in live)`
- M4: `[e.r, e.s, c, e.winner, v(e.bid)]` → `[e.winner]`
- M5: `elif k.robot in live:` → `else:`
- M6: the `s["violated"] |= …` line → `pass`
- M7: the `s["counts"] = …` line in the `x <= d_round` branch → `pass`, plus `if x == c0.d_round: s["counts"] = …` after the branch
- M7b: `if x <= c0.d_round: s["counts"] = …` added in the after-agreement branch
- M8: `for j, tag in c.heard if tag == r}` → `for j, tag in c.heard}`
- M9: `elif x <= c0.d_round:` → `elif x < c0.d_round:`
- M10: `s["flagged"] |= failure or` → `s["flagged"] |= False or`

### 4.4 Digests (`$SCRATCH/probe/digest.py NAME SEED`: `content_digest` of the test module on `train`/0, configuration as committed)

```
$ for tree in arch parent; do cd $SCRATCH/$tree/code && for n in b1 b2 b3; do echo "$tree $(python -I digest.py $n 1)"; done; done
arch b1 1 498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc
arch b2 1 3c1c2ba3f255dda3ab319c31999d5a0810203a7761b8d2ad2c0d8f4d350cd0ee
arch b3 1 513ed4133238cacddf129eb260b77739f565f8e1937a746a6e5bd9bda0b4f99f
parent b1 1 498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc
parent b2 1 3c1c2ba3f255dda3ab319c31999d5a0810203a7761b8d2ad2c0d8f4d350cd0ee
parent b3 1 31334d62a7d00a98d4bc0304df8560907a89de4afd8105fcd487dc5e33321468

$ cd $SCRATCH/arch/code && for n in b2 b3; do echo "arch(2nd process) $(python -I digest.py $n 1)"; done
arch(2nd process) b2 1 3c1c2ba3f255dda3ab319c31999d5a0810203a7761b8d2ad2c0d8f4d350cd0ee
arch(2nd process) b3 1 513ed4133238cacddf129eb260b77739f565f8e1937a746a6e5bd9bda0b4f99f

$ cd $SCRATCH/arch/code && for n in b3 b2; do for rep in 1 2; do for s in 2 3; do echo "proc$rep $(python -I digest.py $n $s)"; done; done; done
proc1 b3 2 349794c36e2206b7f88f7ce0653ceafe432140afe86e423e60fc449d5d8465aa
proc1 b3 3 52cf59ed5f1a74205bea0295809c0dc58bac39f51b18c06dad19c4a0aa8fdd55
proc2 b3 2 349794c36e2206b7f88f7ce0653ceafe432140afe86e423e60fc449d5d8465aa
proc2 b3 3 52cf59ed5f1a74205bea0295809c0dc58bac39f51b18c06dad19c4a0aa8fdd55
proc1 b2 2 984bce98c7efadeac699dc6762a71d65455667ed52439415d3ffff91434dbd54
proc1 b2 3 94f6eda9e3fc40b97bc5eb024d6e14d4b2f3d616111dff86ad2a5c0471438111
proc2 b2 2 984bce98c7efadeac699dc6762a71d65455667ed52439415d3ffff91434dbd54
proc2 b2 3 94f6eda9e3fc40b97bc5eb024d6e14d4b2f3d616111dff86ad2a5c0471438111
```

(The two loops were run separately, B3 first; the output is shown in that order.)

```
$ cd $SCRATCH/arch/code && python -I digest.py b1 2
b1 2 77839b024ab0a1f985200904910905ea550f14a43f27a891140ad58d3af842bc
$ cd $SCRATCH/parent/code && python -I digest.py b1 2
b1 2 77839b024ab0a1f985200904910905ea550f14a43f27a891140ad58d3af842bc
$ for t in arch parent; do cd $SCRATCH/$t/code && echo "$t $(python -I digest.py b1 3)"; done
arch b1 3 063081c580ea7e578ce7f308b9a0acd64d1e93b5d13d0d1cb65ad4b288a4e59f
parent b1 3 063081c580ea7e578ce7f308b9a0acd64d1e93b5d13d0d1cb65ad4b288a4e59f
$ cd $SCRATCH/parent/code && for s in 2 3; do echo "parent $(python -I digest.py b2 $s)"; done
parent b2 2 984bce98c7efadeac699dc6762a71d65455667ed52439415d3ffff91434dbd54
parent b2 3 94f6eda9e3fc40b97bc5eb024d6e14d4b2f3d616111dff86ad2a5c0471438111
```

B1 seeds 1 to 3 and B2 seeds 1 to 3 are identical at `89a0acd` and `c96a597`.

- B1 at `c96a597` equals B1 at `89a0acd` and the pinned `B1_SEED1_CONTENT_1_0[("Darwin", "arm64", "3.14.0", "2.5.5")]` in `tests/unit/test_isimulator_1_1.py`.
- B2 is unchanged by the commit (B2 sends no CBBA message, so no record gains a `round` field).
- B3 changes, as expected: new `cbba_round` fields and `round` on CBBA transmission and delivery records. It is identical across two processes.

### 4.5 Other checks

```
$ grep -n "on_failed\|on_alive" code/src/swarmsim/baselines/*.py code/src/swarmsim/run.py
(no output)
$ grep -n "\.alive" code/src/swarmsim/run.py code/src/swarmsim/baselines/*.py | head -3
code/src/swarmsim/baselines/b2.py:157:        self.k, self.alive = obs.k, bool(obs.estimate.alive)
...
$ grep -rn "def estimate" -A12 code/src/swarmsim/*.py | grep -n "alive"
5:code/src/swarmsim/robot.py-132-                         wrap(s.theta + p["pose_sigma_theta"] * e[2]), s.battery, s.alive, s.mobile,
```

Offline recomputation from the log (G: "so that the criterion can be recomputed offline"). `$SCRATCH/probe/offline.py D FAMILY INDEX SEED` runs B3 in the row 8 regime, then, from the log only, takes the first x ≤ D whose logged digests are all equal and compares it with the logged `exchanges`; it also rebuilds each round's delivery graph from the `round`-tagged ground-truth `delivery` records and checks that a strongly connected graph is logged writer-connected (the direction the log can decide, as in ROLE4's test). Truncated records are included.

```
$ cd $ARCH/code && for a in "20 train 0 1" "40 train 0 2" "20 train 3 1"; do python -I offline.py ${=a}; done
D=20 train/0 seed 1: records 30, offline x == logged x in 30, strongly connected => writer_connected in 30
D=40 train/0 seed 2: records 15, offline x == logged x in 15, strongly connected => writer_connected in 15
D=20 train/3 seed 1: records 30, offline x == logged x in 30, strongly connected => writer_connected in 30

$ for i in 1 2 4 5 6 7 8 9 10; do python -I offline.py 40 train $i 1; done
D=40 train/1 seed 1: records 15, offline x == logged x in 15, strongly connected => writer_connected in 15
D=40 train/2 seed 1: records 15, offline x == logged x in 15, strongly connected => writer_connected in 15
D=40 train/4 seed 1: records 15, offline x == logged x in 15, strongly connected => writer_connected in 15
D=40 train/5 seed 1: records 15, offline x == logged x in 15, strongly connected => writer_connected in 15
D=40 train/6 seed 1: records 15, offline x == logged x in 15, strongly connected => writer_connected in 15
D=40 train/7 seed 1: records 15, offline x == logged x in 15, strongly connected => writer_connected in 15
D=40 train/8 seed 1: records 15, offline x == logged x in 15, strongly connected => writer_connected in 15
D=40 train/9 seed 1: records 15, offline x == logged x in 15, strongly connected => writer_connected in 15
D=40 train/10 seed 1: records 15, offline x == logged x in 15, strongly connected => writer_connected in 15

$ for i in 1 2 4 5 6 7 8 9 10; do python -I offline.py 20 train $i 1; done
D=20 train/1 seed 1: records 30, offline x == logged x in 30, strongly connected => writer_connected in 30
D=20 train/2 seed 1: records 30, offline x == logged x in 30, strongly connected => writer_connected in 30
D=20 train/4 seed 1: records 30, offline x == logged x in 30, strongly connected => writer_connected in 30
D=20 train/5 seed 1: records 30, offline x == logged x in 30, strongly connected => writer_connected in 30
D=20 train/6 seed 1: records 30, offline x == logged x in 30, strongly connected => writer_connected in 30
D=20 train/7 seed 1: records 30, offline x == logged x in 30, strongly connected => writer_connected in 30
D=20 train/8 seed 1: records 30, offline x == logged x in 30, strongly connected => writer_connected in 30
D=20 train/9 seed 1: records 30, offline x == logged x in 30, strongly connected => writer_connected in 30
D=20 train/10 seed 1: records 30, offline x == logged x in 30, strongly connected => writer_connected in 30

$ for s in 2 3; do python -I offline.py 20 train 0 $s; done
D=20 train/0 seed 2: records 30, offline x == logged x in 30, strongly connected => writer_connected in 30
D=20 train/0 seed 3: records 30, offline x == logged x in 30, strongly connected => writer_connected in 30

$ for a in "0 1" "0 3" "3 1"; do python -I offline.py 40 train ${=a}; done
D=40 train/0 seed 1: records 15, offline x == logged x in 15, strongly connected => writer_connected in 15
D=40 train/0 seed 3: records 15, offline x == logged x in 15, strongly connected => writer_connected in 15
D=40 train/3 seed 1: records 15, offline x == logged x in 15, strongly connected => writer_connected in 15
```

On all 26 row 8 regime episodes of §3 (13 at D = 20 with 30 records each, 13 at D = 40 with 15 each; 585 records, truncated ones included), the logged convergence exchange equals the offline recomputation from the logged digests in every record.

## 5. Findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-131 | 2026-12-11 | P3 rule 8 section G review | Low | `RoundMonitor` flags a round from the per-step state of the private `Cbba._failed`, so a filter set and lifted within one step's merges, and a "recovered" DECIDE about an originator with no active filter, are not flagged, whereas amendment E flags every "failed" or "recovered" DECIDE and every filter-lifting heartbeat. Unreachable in B3: nothing outside `allocation.py` calls `on_failed` or `on_alive` | ROLE4 with ROLE2, before M22 runs with rule 7 (P4): give `Cbba` a read-only per-round record of `on_failed` / `on_alive` events (or a counter) and flag from it, not from `_failed`; add a test with a filter set and lifted in one step and a no-op "recovered" DECIDE | open (ROLE4) |
| R5-132 | 2026-12-11 | P3 rule 8 section G review | Low | The ERROR_CONFIG_LOGGING §4.2 `writer_connected` row defines the bit by the frontier-writer clause only and does not say that E's content-bidder clause is omitted; the omission is stated only in the code's shortcut comment. A P4 log reader would take the field for E's full definition | ROLE4: one clause in the §4.2 row ("content-bidder clause of E not evaluated; B3 has no content tasks; added at P4"), and the clause plus a test when M22 rounds carry content tasks | open (ROLE4) |
| R5-133 | 2026-12-11 | P3 rule 8 section G review | Low | The in-process agreement test compares 64-bit truncated digests, not the restricted tables, so the logged `converged` verdict rests on a hash rather than on B's entry-by-entry identity. The false-agreement probability is about 3 · 2^−64 per step and changes no figure | ROLE4: either compare the sorted canonical rows in process and keep the 16-hex digest for the log only, or state in the §4.2 row that the verdict is digest equality | open (ROLE4) |
| R5-134 | 2026-12-11 | P3 rule 8 section G review | Low | `OPTIONAL_FIELDS` lets `round` appear on any `transmission` or `delivery` record, not only on CBBA messages; the "round iff CBBA" rule of the §4.2 rows is asserted by `test_round_tag_on_cbba_transmission_and_delivery_records` on one B2 and one B3 run only | ROLE4: no change needed at P3. When `monitoring.py` is next edited, enforce the rule in the schema check (field present iff `msg_type == "CBBA"`) or keep it as a documented test-level invariant | open (ROLE4) |
| R5-135 | 2026-12-11 | P3 rule 8 section G review | Minor | The G tests kill the two required mutants but not the others: M3 (strong connectivity), M4 (winners only, the rejected A3), M5 (non-live originators compared), M6 (the self-check can never fail), M7b (counts re-taken after agreement), M8 (edges from other rounds' tables), M9 (deadline off by one) and M10 (deaths not flagged) pass all 19 tests of the two G files; M7 is caught only by a crash. The code is correct on these clauses as read and measured, but no test would catch a regression in them, and the listed C.2 self-check test cannot fail | ROLE4: add one targeted case per surviving mutant in `test_round_monitor_rule8.py`: (a) a live robot with an empty own set and a graph that is writer-connected but not strongly connected (M3); (b) replicas equal on winners, different on (r_o, s_o) or bid, not converged (M4); (c) a dead originator's keys differ while the live replicas agree, converged (M5); (d) an unflagged round whose replicas are made to differ after x, `self_check` false and `self_check_failures` 1 (M6); (e) a flagged round whose awards change after x, `awards` asserted at x (M7, M7b); (f) a round r − 1 table delivered in round r adds no edge (M8); (g) agreement first at x = D_round converges (M9); (h) a death with no DECIDE flags the round (M10). Re-run the mutants | open (ROLE4) |
| R5-136 | 2026-12-11 | P3 rule 8 section G review | Low | ROLE4 did not update STATE.md with the G hand-back (departure 6): the board still shows lane G in flight and ROLE4 as "next: RoundMonitor" | ROLE1: update the ROLE4 seat row, the In-flight table and the last handoff to `c96a597` | open (ROLE1) |

## 6. Can this close, and board note

Section G can be accepted: no Critical or Major finding, both required mutants killed, the full suite green on a clean export, B1 unchanged, B2 and B3 deterministic across processes, and the logged convergence exchange reproducible offline from the logged digests. None of the six findings changes a figure or blocks row 8 from running B3. The smallest useful step before row 8 relies on the `cbba_round` fields is R5-135 (targeted tests for the surviving mutants). R5-131 and R5-132 must be closed before M22 runs with rule 7 or with content tasks (P4). The D_round figures for the owner are in §3, without a recommendation.

The dispatch instructed ROLE5 to commit this file only, and not to edit code, STATE.md, DECISION_LOG, PHASE-STATUS or the findings register. The role brief asks the reviewer to update STATE.md; that step is left to ROLE1, and the register rows above are left to ROLE6.
