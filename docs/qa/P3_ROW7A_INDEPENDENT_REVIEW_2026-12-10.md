# P3 Independent Review: Row 7a, B2 and B3 through `run_episode`

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-10 (runs finished after midnight, 2026-12-11). **Commit reviewed:** `c2593ad` (row 7a, by ROLE4), reviewed at HEAD `c2593ad`.

**Contracts checked against.** [P3_BRIEFS](../../implementation/P3_BRIEFS.md) §9; [DECISION_LOG](../../DECISION_LOG.md) 104 (c), 106, 107 (a) and (b); [CL17_M22_CHECK](../handoffs/CL17_M22_CHECK.md) rules 5 and 8; [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §1.1 (read rule, plan-use rule) and §1.4; [ERROR_CONFIG_LOGGING](../../architecture/ERROR_CONFIG_LOGGING.md) §3.3 and §4.2; [BASELINE_COMPARISONS](../../experiments/BASELINE_COMPARISONS.md) B2 and B3; the [row 7a change note](../handoffs/ROW7A_B2_B3_CHANGE_NOTE.md).

The reviewer did not write any of the reviewed code or text. Nothing found here was fixed by the reviewer. Probes ran from scratch scripts in the session scratch directory against the unmodified `code/src`. Mutants were applied to scratch copies of `code/src`, never to the working tree. `git status` showed no tracked change after the review.

**Overall verdict: PASS.** No Critical or Major finding. Findings: R5-103 Minor, R5-104 Minor, R5-105 Minor, R5-106 Minor, R5-107 Minor, R5-108 Minor, R5-109 Low, R5-110 Low, R5-111 Low, R5-112 Low, R5-113 Low, R5-114 Low.

**Can row 7a close?** Its definition of done is met, so yes, subject to the orchestrator and a green CI run of the recorded commit (DECISION_LOG 107 (d)). **Before row 8 evaluates counts (1) to (3):** ROLE1 settles which convergence criterion the round check implements under a lossy, delayed channel (R5-103, R5-104). ROLE5 would rate R5-103 Major if row 8 started on the current check. **Before B2 or B3 figures enter any comparison:** the causes of their low coverage are separated (R5-108).

## 1. Verdicts

| Item | Verdict | Evidence (§4 gives the commands and output) |
|---|---|---|
| **Full suite** | PASS | `655 passed, 1 skipped` from `code/`. The skip is the known BLAS-pool test (`no live BLAS/OpenMP pool above one thread on this platform`) |
| **doccheck** | PASS | 10 of 10 PASS lines |
| **1. B2 and B3 through `run_episode` as controller factories** | **PASS** | `run.BASELINES` maps b1, b2 and b3 to `for_robot` classmethods. The CLI `--baseline b2` and `--baseline b3` run end to end (§4.6). Step records carry module `B2` and `B3` only (the row 7a test) |
| B1 digest unchanged | PASS | B1 seed 1 content digest `498cdfe5e9890bcb…ff912bc`, equal to the recorded 1.0 value in `test_isimulator_1_1.py` line 36. The full digest is `4be09f2c…6629e`. `test_b1_seed1_log_content_equals_recorded_1_0_value` passes in the suite |
| B2 and B3 digests identical across two runs, all pinned seeds | PASS | Seeds 1, 2 and 3, two fresh processes each, with `PYTHONHASHSEED` 0 and 12345: all six content digests and all six full digests are identical across the two processes (§4.3). The committed test re-runs seed 1 only, in the same process |
| **2. No ground-truth read on the robot side** | **PASS**, with R5-111, R5-113 | §2.1 |
| The ALLOWED entry `baselines/b2.py:B2Controller._start` | PASS | The read rule forbids reads after k = 0 only. The entry is scoped to one function, and that function raises when k ≠ 0 |
| Confined to k = 0 (dynamic probe P4) | PASS | Over a full episode the controllers read `estimate.x`, `.y` and `.theta` 3 times each, all at k = 0 (once per robot). After k = 0 they read only `alive`, `battery` and `range_ok` |
| Departure 2 (plan under another parameter name) | PASS, with R5-111 | §2.2 |
| **3. Step order at k_{r+1} (107 (b))** | **PASS** | Phase 1 runs `receive` on every robot, phase 2 runs `RoundMonitor.check`, phase 3 runs `act`, which calls `set_tasks` at k_r. Two mutants are both killed by `test_step_order_at_k_r_plus_1_with_spacing_equal_to_d_round`: M1, the check moved after `act`; M2, phase 1 removed so that each robot merges inside its own `act` (§4.4) |
| **4. Configuration entries** | **PASS**, with R5-105, R5-106, R5-114 | §2.3 |
| Class R values match 107 (a) | PASS | ε_free = 0.01, ε_occ = 0.05, count (3) tolerance = 0.05, D_round = 20, k_0 = 0, k_spacing = 20. Each has `source = "R"` and `procedure = "DECISION_LOG-107"`. The factories refuse spacing < D_round (`test_schedule_below_d_round_is_refused`) |
| "No new number" for the map entries | PASS for every entry except β (R5-105) | §2.3 |
| Class tags in ERROR_CONFIG_LOGGING §3.3 and §4.2 | PASS | §2.3 |
| **5. Logged counts** | **PASS**, with R5-109, R5-110 | Every value in change note §5 was reproduced (§4.1). B3 seed 1 was recomputed independently from the ground-truth `transmission` stream (§4.2) |
| **6. Departures 3 to 8, and the convergence finding** | **No Critical or Major**; R5-103, R5-104, R5-106, R5-107, R5-108 | §3 |
| **7. Hard rules** | **PASS** | Hard rule 1: a search of the diff for the forbidden allocation terms of CLAUDE.md finds none. B2 assignment and B3 CBBA run identically on every robot, with no leader and no server. [Burgard2005] and [Choi2009] are in `research/REFERENCES.md` with status V. The only value whose source does not hold is β (R5-105) |

## 2. Detail on items 2 and 4

### 2.1 The read rule and the ALLOWED entry

SOFTWARE_INTERFACES §1.1: "No robot-side module reads its position or heading (`estimate.x`, `estimate.y`, `estimate.theta`) after k = 0." 𝕌^map "takes the start pose from ξ_{i,0}'s x, which the Core sets from the `reset` step result". In the Core path the read at k = 0 is done by whoever builds the Core (the R5-20 test harness calls `pose_of(res.observations[i].estimate)`). B2 has no Core, so `_start` plays that role. The read is therefore **permitted**.

It is **confined**:
- statically, the entry names one function and not the file;
- at run time, `_start` raises `ValueError` if `obs.k != 0`, and it is called only while `self.xi is None`, that is, on the first `receive`;
- dynamically, probe P4 shows reads at k = 0 only.

Every other `estimate` access in `b2.py` and `b3.py` is a direct flag read (`obs.estimate.alive`, `obs.estimate.battery`), which the static audit exempts. B2 inherits from B1Controller, and the whole of `baselines/b1.py` is allowed. B2 overrides `act`, the only B1 method that reads `estimate`, and calls `_detection` with its own M04 pose `e`. No allowed B1 code reads a position for B2.

### 2.2 Departure 2, the plan under `extra_map_params`

The `for_robot` parameter passes the plan unnamed into `c.mp` and from there into `cslam.CSlamMap(c.mp)`. Probe P6 shows three things:
- the plan reaches m (`plan` and `plan_cov` keys present);
- `get_transform` is called 0 times in a B3 run;
- the R5-63 pair is therefore equal by construction, as the change note says.

A direct read such as `self.mp["deployment_plan"][...]` in robot code would still be flagged, because a subscript keyed by the constant `"deployment_plan"` is a plan expression in `plan_uses`. The conduit lets only an unnamed pass-through escape, and today only a test uses it. This is not Critical or Major, but it does not follow the audit's own rule "a harness that passes the plan to the factory must be added to PLAN_ALLOWED by name" (R5-111).

### 2.3 Configuration entries

| Entry | Value | Repeats | Verdict |
|---|---|---|---|
| dl_hit, dl_miss | 0.85, −0.4 | `scenario.b1.l_hit`, `l_miss` (0.85, −0.4, ENG-0) | repeat; symbols distinct as §1.4 requires |
| l_0 | 0 | B1 `GridMap` prior (`np.zeros`) | repeat |
| l_min, l_max | ∓3.5 | `scenario.b1.l_clamp` = 3.5 | repeat |
| l_free, l_occ | −0.4, 0.85 | l_0 + dl_miss, l_0 + dl_hit | derived from the above; see R5-114 for the wording "B1's rule" |
| q_comm | 0 | inert value (λ_path = 0) | no number, but depends on R5-106 |
| min_frontier | 1 | smallest value of its domain | no number |
| d_f, discount_radius | 8.0 | `scenario.range_sensor.r_max` = 8.0 | repeat. The link to [Burgard2005] is plausible, because its utility discount is a visibility probability bounded by sensor range |
| β | 1.0 | "the 1:1 ratio CL-17 adopts for d_f" | **not a repeat** (R5-105) |

Class tags. ΔL_hit, ΔL_miss, L_free, L_occ, q_comm, min_frontier and d_f are P, which matches the measurement or pilot methods of SOFTWARE_INTERFACES §1.4 and CL17_M22_CHECK. L_0, L_min and L_max are T, which matches the COLLABORATIVE_SLAM row of the §3.3 table (whose T column lists them). β and the discount radius are T, under the equal tuning budget (EXPERIMENTAL_DESIGN §5.3, BASELINE_COMPARISONS fairness rules). ε_free, ε_occ, the count (3) tolerance, D_round, k_0 and k_spacing are R. The §4.2 rows for `cbba_round` and `episode_map` match the payload keys that `run.py` registers.

## 3. Departures 3 to 8, and the convergence finding (item 6)

- **Departure 3 (λ_path = 0, no MAV-6 term, no verify tasks).** Not Major. It is a disclosed hard-coded value of a class D parameter, and it makes the P3 B3 narrower than BASELINE_COMPARISONS B3. It needs a recorded clarification (R5-106).
- **Departure 4 (B2 not literal [Burgard2005]).** Accepted as a disclosed [PROPOSED] simplification. The indicator discount within r_max is the natural reduction of a visibility probability bounded by sensor range. No finding.
- **Departure 5 (stall rule).** Not Major. The "exact" test is backed by the interface: SOFTWARE_INTERFACES §1.4 odometry row says "On a step without motion the position variance is exactly 0.0". But the closures are permanent, many fall on free cells, and the rule's effect on coverage is large and depends on the seed (R5-107).
- **Departure 6 (own cell never blocks).** Same as B1. No finding.
- **Departure 7 (registry shortcuts).** No registry collision: none of the nine field names or the `CBBA` MTYPE existed before. Both places are marked `shortcut:`. No finding.
- **Departure 8 (approximate convergence).** Minor (R5-103). The check can declare a round converged on tables that are not the senders' latest. On the pinned seeds this happened in 1 of the 2 converged rounds (seed 2, round 1). There the replicas happened to agree already (from exchange 8; logged at 9).
- **Only 0 to 1 of 29 rounds converge within D_round: code or configuration?** **A property of the configuration and of the rule 8 criterion, not a code defect** (R5-104). The evidence from probes P1 and P2:
  - The binding clause is "every live robot received a round-r table from every other live robot at this step". It held at 1, 1 and 0 of 599 steps on seeds 1, 2 and 3. "No replica changed" held at 511, 489 and 481 of 599.
  - Of the 5,734 transmission attempts on B3 seed 1, 1,758 had no link and 3,153 were lost. On linked attempts the delivery probability q has mean 0.207 and median 0.086. That is the ENG-0 channel: (1 − p_loss) × distance factor × 0.8^(occluding cells).
  - B1 on the same seed delivers 76 of 350 (22 %), so the low rate is not caused by B2 or B3.
  - No message is ever delivered at the next step. With delay_min = dt = 0.5 s and an exponential tail strictly above 0, the delivery lag is at least 2 steps: 518 deliveries at lag 2, 187 at 3, 79 at 4 and the rest later. A strict reading of "every message of one exchange delivered at the next step" can therefore never hold.
  - Read directly by M25, all live replicas agreed at some exchange ≤ 20 in 6, 11 and 15 of the 29 rounds.
  - DECISION_LOG 107 (a) justified D_round = 20 by "every round converged within 11 exchanges" on lossless, next-step test doubles. That basis does not carry over to this channel.

## 4. Commands and real output

Environment: CPython 3.14.0, Darwin arm64, numpy 2.5.5, from `code/`, with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1` for the probe scripts (`run_episode` refuses to run without them). The probe scripts are `$SCRATCH/probe1.py` to `probe7.py` and `digests.py`, where `$SCRATCH` is the session scratch directory. They are not committed.

### 4.1 Row 7a tests and full suite

```
$ .venv/bin/python -m pytest tests/integration/test_baselines_b2_b3.py -s -q -p no:cacheprovider
b2 seed 1 content digest run 1 2e744cae884001d2a9db2ac56b3b04b7e44683aef29bfdece6f1a393c3c57900 run 2 2e744cae884001d2a9db2ac56b3b04b7e44683aef29bfdece6f1a393c3c57900; full digests 01a1e7e48c523de9dae73ac58f8a873f0966a8799169f502377e0f12778d628f 01a1e7e48c523de9dae73ac58f8a873f0966a8799169f502377e0f12778d628f
b3 seed 1 content digest run 1 13b14d49344de11f7153a89ba69c77ccc9a6a78e509546afd3a046a3e0f02e19 run 2 13b14d49344de11f7153a89ba69c77ccc9a6a78e509546afd3a046a3e0f02e19; full digests 83ab1c9d677aa8033c252a20367a4822ba24c66d5deaaf372639ed37c2a6eab8 83ab1c9d677aa8033c252a20367a4822ba24c66d5deaaf372639ed37c2a6eab8
b2 seed 1: cap_exit_steps 0 map_bytes_mean 8653.3 map_bytes_max 123673 mapc_a 0.7890217677205564 coverage 0.566 rounds 0 converged 0 count2 0 max_exchanges None
b2 seed 2: cap_exit_steps 0 map_bytes_mean 5314.5 map_bytes_max 91895 mapc_a 0.7373310494173936 coverage 0.371 rounds 0 converged 0 count2 0 max_exchanges None
b2 seed 3: cap_exit_steps 0 map_bytes_mean 7975.0 map_bytes_max 122441 mapc_a 0.8204928590370116 coverage 0.169 rounds 0 converged 0 count2 0 max_exchanges None
b3 seed 1: cap_exit_steps 0 map_bytes_mean 5873.7 map_bytes_max 101642 mapc_a 0.6956178965864196 coverage 0.207 rounds 29 converged 1 count2 0 max_exchanges 15
b3 seed 2: cap_exit_steps 0 map_bytes_mean 6155.4 map_bytes_max 111278 mapc_a 0.8436140795160677 coverage 0.303 rounds 29 converged 1 count2 0 max_exchanges 9
b3 seed 3: cap_exit_steps 0 map_bytes_mean 7149.7 map_bytes_max 115998 mapc_a 0.8449848616398405 coverage 0.328 rounds 29 converged 0 count2 0 max_exchanges None
R5-63 B3 seed 1: M-MAPC (a) without plan 0.6956178965864196 with plan 0.6956178965864196
10 passed in 190.65s (0:03:10)

$ .venv/bin/python -m pytest -q -p no:cacheprovider
655 passed, 1 skipped in 291.87s (0:04:51)

$ .venv/bin/python -m pytest -q -p no:cacheprovider -rs tests/unit tests/regression
SKIPPED [1] tests/unit/test_blas_pools.py:187: no live BLAS/OpenMP pool above one thread on this platform: []
388 passed, 1 skipped in 24.84s

$ python3 -I ../tools/doccheck.py
PASS  broken_link: 0
PASS  broken_anchor: 0
PASS  placeholder: 0
PASS  (hard-rule 1 term check): 0
PASS  unknown_citation: 0
PASS  mermaid_semicolon: 0
PASS  label_defined_twice: 0
PASS  label_missing_from_report: 0
PASS  catalogue_label_undefined: 0
PASS  undefined_label_reference: 0
```

The fourth check's name is paraphrased above, because doccheck itself refuses its literal name in a new file outside the allowed ones.

Every value in change note §5 matches these lines.

### 4.2 Probe P1: B3 seed 1 recomputed from the ground-truth stream

The map bytes are recomputed from the simulator's `transmission` records (one size per (sender, seq), CBBA excluded), not from the robots' `step` records that `map_metrics` uses.

```
$ PYTHONPATH=src .venv/bin/python $SCRATCH/probe1.py b3 1
msg types in transmissions: {'POSEGRAPH': 1068, 'SUBMAP': 1066, 'CBBA': 3600}
b3 seed 1: GT-side non-CBBA bytes/step mean 5873.7 max 101642 over 600 steps
episode_map {'cap_exit_steps': 0, 'map_bytes_max': 101642, 'map_bytes_mean': 5873.715, 'mapc_a': 0.6956178965864196}
episode {'coverage': 0.20711297071129708, 'msgs_sent': 5734, 'msgs_delivered': 822}
transmission reasons {'ok': 823, 'lost': 3153, 'no_link': 1758} delivered share 0.14335542378793165
mean q on linked attempts 0.207  median 0.086
delivery lag in steps (ceil): [(2, 518), (3, 187), (4, 79), (5, 18), (6, 12), (7, 6), (8, 3)]
```

The cap-exit counter responds to a forced failure. Probe P7 wraps `cslam.solve_cs1` to report converged = false, on a 60-step B3 run:

```
forced non-converged solves: 24 cap_exit_steps: 180
```

So 0 on the pinned seeds does mean no non-converged solve. A non-zero value counts robot-steps, not exits (R5-109).

### 4.3 Digests across processes (probe `digests.py`)

```
b1 1 content 498cdfe5e9890bcb6bef5ff02ab2c22e13877d72a5daa06737b812120ff912bc full 4be09f2cf69d649e0d9ed438256e09e624649e6039350a236e31d9c1da66629e
dg_0_b2_1.txt: b2 1 content 2e744cae884001d2a9db2ac56b3b04b7e44683aef29bfdece6f1a393c3c57900 full 01a1e7e48c523de9dae73ac58f8a873f0966a8799169f502377e0f12778d628f
dg_0_b2_2.txt: b2 2 content d727f685a716e46efded474ad6a7d92c6bf8570cc4ba06bd9dda83e6a4bdf7a1 full 441f4867c66aeb3205bb067e201564975f70a6e8edfdae4366edbebb4dd2cbe1
dg_0_b2_3.txt: b2 3 content fdab6186fe410ebe9aa6fd0ca52bc085d16e48ae8e3330d1e95f230d911cfc06 full 33140b80a5e30359451a634027e7ca4cd51a5a63d532e93c295858a4a587cc62
dg_0_b3_1.txt: b3 1 content 13b14d49344de11f7153a89ba69c77ccc9a6a78e509546afd3a046a3e0f02e19 full 83ab1c9d677aa8033c252a20367a4822ba24c66d5deaaf372639ed37c2a6eab8
dg_0_b3_2.txt: b3 2 content febbcd7cd6df84792b87a40158e64225b48ac06ecd391c54142ca8ed66845d3a full d52573dc226454452211fbeaf0dae7cd80c2427b13eecb5d5bf2ed50ff1ec87a
dg_0_b3_3.txt: b3 3 content f77ddecf25e00f5946428bd5e729406cdf5d45d21d6b0f5fb09c8ca0458dfcea full cfdc9fa9e5a234f33a8e72dc2b059d84b0bd91ea41e095920aa642dda2f58ed4
dg_12345_b2_1.txt: b2 1 content 2e744cae884001d2a9db2ac56b3b04b7e44683aef29bfdece6f1a393c3c57900 full 01a1e7e48c523de9dae73ac58f8a873f0966a8799169f502377e0f12778d628f
dg_12345_b2_2.txt: b2 2 content d727f685a716e46efded474ad6a7d92c6bf8570cc4ba06bd9dda83e6a4bdf7a1 full 441f4867c66aeb3205bb067e201564975f70a6e8edfdae4366edbebb4dd2cbe1
dg_12345_b2_3.txt: b2 3 content fdab6186fe410ebe9aa6fd0ca52bc085d16e48ae8e3330d1e95f230d911cfc06 full 33140b80a5e30359451a634027e7ca4cd51a5a63d532e93c295858a4a587cc62
dg_12345_b3_1.txt: b3 1 content 13b14d49344de11f7153a89ba69c77ccc9a6a78e509546afd3a046a3e0f02e19 full 83ab1c9d677aa8033c252a20367a4822ba24c66d5deaaf372639ed37c2a6eab8
dg_12345_b3_2.txt: b3 2 content febbcd7cd6df84792b87a40158e64225b48ac06ecd391c54142ca8ed66845d3a full d52573dc226454452211fbeaf0dae7cd80c2427b13eecb5d5bf2ed50ff1ec87a
dg_12345_b3_3.txt: b3 3 content f77ddecf25e00f5946428bd5e729406cdf5d45d21d6b0f5fb09c8ca0458dfcea full cfdc9fa9e5a234f33a8e72dc2b059d84b0bd91ea41e095920aa642dda2f58ed4
```

The file prefix is the `PYTHONHASHSEED` of the process. The B1 content digest equals the recorded value `498cdfe5…` in `tests/unit/test_isimulator_1_1.py` line 36.

### 4.4 Step-order mutants

M1 is `run.py` with the `team.check` loop moved after the `act` loop. M2 is `run.py` with phase 1 (the `receive` loop) removed, so that `act` merges robot by robot. Both are scratch copies, run with `-o pythonpath=` so that the copy is imported (the path is confirmed in the last line of each block).

```
$ PYTHONPATH=$SCRATCH/mut1/src .venv/bin/python -m pytest -o pythonpath= -q -p no:cacheprovider "tests/integration/test_baselines_b2_b3.py::test_step_order_at_k_r_plus_1_with_spacing_equal_to_d_round"
>       assert [e[1] for e in at20] == ["receive"] * 3 + ["check"] + ["set_tasks"] * 3
E       AssertionError: assert ['receive', '...t_tasks', ...] == ['receive', '...t_tasks', ...]
1 failed in 1.30s
/private/tmp/claude-501/s/676547284370/scratchpad/mut1/src/swarmsim/run.py
$ PYTHONPATH=$SCRATCH/mut2/src ... (same test)
E       AssertionError: assert ['check', 're...receive', ...] == ['receive', '...t_tasks', ...]
1 failed in 1.13s
/private/tmp/claude-501/s/676547284370/scratchpad/mut2/src/swarmsim/run.py
```

Both mutants are killed. The unmutated test passes in §4.1.

### 4.5 Probes P2, P4, P5 and P6

P2 runs the RoundMonitor on B3 seeds 1 to 3. The `digest` field equals the unprobed run, so the probe does not perturb it. "stale tables" lists the (receiver, sender) pairs whose table heard at the logging step differs from the sender's current table.

```
seed 1: rounds logged 29, converged 1, digest 83ab1c9d677aa803
 per-step rates: {'steps': 599, 'heard_all': 1, 'none_changed': 511}
 converged rounds and stale tables heard at the logging step: [(1, 15, [])]
 rounds whose replicas all agreed at some exchange <= 20: 6 of 29 ; first-agreement exchanges: [6, 7, 8, 9, 13, 17]
seed 2: rounds logged 29, converged 1, digest d52573dc22645445
 per-step rates: {'steps': 599, 'heard_all': 1, 'none_changed': 489}
 converged rounds and stale tables heard at the logging step: [(1, 9, [(0, 1), (0, 2), (1, 2)])]
 rounds whose replicas all agreed at some exchange <= 20: 11 of 29 ; first-agreement exchanges: [5, 6, 7, 8, 8, 8, 9, 10, 17, 17, 20]
seed 3: rounds logged 29, converged 0, digest cfdc9fa9e5a234f3
 per-step rates: {'steps': 599, 'heard_all': 0, 'none_changed': 481}
 converged rounds and stale tables heard at the logging step: []
 rounds whose replicas all agreed at some exchange <= 20: 15 of 29 ; first-agreement exchanges: [6, 8, 8, 8, 9, 10, 10, 10, 11, 16, 17, 17, 18, 19, 20]
 first agreement per round (seed 1): {1: 7, 2: 8, 3: 6, 4: 9, 18: 13, 23: 17}
 first agreement per round (seed 2): {1: 8, 2: 7, 4: 5, 5: 10, 8: 9, 10: 17, 19: 8, 20: 17, 24: 20, 26: 8, 29: 6}
```

P4 is the dynamic R5-20 read audit of the B2 and B3 controllers over a full episode, seed 1:

```
b3 position/heading reads: [(('theta', 0), 3), (('x', 0), 3), (('y', 0), 3)]
b3 attributes read after k = 0: ['alive', 'battery', 'range_ok'] digest 83ab1c9d677aa803
b2 position/heading reads: [(('theta', 0), 3), (('x', 0), 3), (('y', 0), 3)]
b2 attributes read after k = 0: ['alive', 'battery', 'range_ok'] digest 01a1e7e48c523de9
```

P5 covers the stall rule, the idle share and the final pose error against the tap. The comparison of a closed cell with ground truth is first order: the cell index is in the robot's believed F_W.

```
b2 seed 1 robot 0: stalls 3 closed cells 3 of which GT-free 0; idle share 0.11; final pose error 1.56 m
b2 seed 1 robot 1: stalls 9 closed cells 9 of which GT-free 5; idle share 0.44; final pose error 0.44 m
b2 seed 1 robot 2: stalls 3 closed cells 3 of which GT-free 1; idle share 0.15; final pose error 4.67 m
b2 1 coverage 0.5655509065550907 digest 01a1e7e48c523de9
b2 seed 3 robot 0: stalls 4 closed cells 4 of which GT-free 0; idle share 0.72; final pose error 0.28 m
b2 seed 3 robot 1: stalls 4 closed cells 4 of which GT-free 0; idle share 0.59; final pose error 0.33 m
b2 seed 3 robot 2: stalls 6 closed cells 6 of which GT-free 4; idle share 0.71; final pose error 2.41 m
b2 3 coverage 0.1694560669456067 digest 33140b80a5e30359
b3 seed 1 robot 0: stalls 3 closed cells 3 of which GT-free 3; idle share 0.82; final pose error 2.22 m
b3 seed 1 robot 1: stalls 4 closed cells 4 of which GT-free 1; idle share 0.67; final pose error 1.30 m
b3 seed 1 robot 2: stalls 4 closed cells 4 of which GT-free 3; idle share 0.47; final pose error 1.66 m
b3 1 coverage 0.20711297071129708 digest 83ab1c9d677aa803
b3 seed 3 robot 0: stalls 3 closed cells 3 of which GT-free 1; idle share 0.57; final pose error 0.11 m
b3 seed 3 robot 1: stalls 1 closed cells 1 of which GT-free 0; idle share 0.54; final pose error 1.44 m
b3 seed 3 robot 2: stalls 4 closed cells 4 of which GT-free 4; idle share 0.73; final pose error 1.57 m
b3 3 coverage 0.3277545327754533 digest cfdc9fa9e5a234f3
```

The same B2 runs with the stall rule disabled (no closure, no forced replan; `probe5_nostall.py`):

```
b2 1 coverage 0.25662482566248257 digest aba587c9f8041028
b2 3 coverage 0.3186889818688982 digest ce7ace98b90b7b1a
```

P6 is a 60-step B3 run with the plan passed through `extra_map_params`, and `cslam.get_transform` wrapped:

```
plan keys in m: ['plan', 'plan_cov'] plan stored: True get_transform calls: 0
```

### 4.6 CLI per baseline (seed 1, `train`/0)

```
$ PYTHONPATH=src .venv/bin/python -m swarmsim.run --config configs/engineering_v0.toml --seed 1 --family train --index 0 --baseline b1
digest 4be09f2cf69d649e0d9ed438256e09e624649e6039350a236e31d9c1da66629e
v_sim 290.5 sim-s per wall-s
coverage 0.9839609483960948
msgs_sent 350
msgs_delivered 76
== b2
digest 01a1e7e48c523de9dae73ac58f8a873f0966a8799169f502377e0f12778d628f
v_sim 11.2 sim-s per wall-s
coverage 0.5655509065550907
msgs_sent 2132
msgs_delivered 363
mapc_a 0.7890217677205564
cap_exit_steps 0
map_bytes_mean 8653.261666666667
map_bytes_max 123673
== b3
digest 83ab1c9d677aa8033c252a20367a4822ba24c66d5deaaf372639ed37c2a6eab8
v_sim 38.6 sim-s per wall-s
coverage 0.20711297071129708
msgs_sent 5734
msgs_delivered 822
mapc_a 0.6956178965864196
cap_exit_steps 0
map_bytes_mean 5873.715
map_bytes_max 101642
```

Lines not quoted (n_confirmed etc.) are as printed by the command. n_confirmed is 0 for all three baselines. The 104 (c) cost item: B2 runs at 11.2 and B3 at 38.6 simulated seconds per wall second, against 290.5 for B1. That is acceptable for P3 engineering runs.

## 5. Findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-103 | 2026-12-10 | P3 row 7a review | Minor | `RoundMonitor.check` declares a round converged when no live replica changed at step k and every live robot heard a round-r table from every other at k. Under the ENG-0 channel every delivered table is at least 2 steps old (§4.2 lag), so the check can accept tables that are not the senders' latest. On seed 2, round 1 it did so for 3 of 6 heard tables (§4.5). The replicas happened to agree there, from exchange 8. It implements neither literal reading of CL-17 rule 8, and no test covers a stale delivered table | ROLE1 picks the criterion. Either (a) track each exchange's messages by (sender, seq) and call it complete when all are delivered and none changed a replica, or (b) M25 reads the replicas: all live replicas identical and unchanged at exchange x. ROLE4 implements it, with a test in which a stale table arrives after a release. Must be done before row 8 evaluates counts (1) to (3); ROLE5 would rate it Major if row 8 starts on the current check | open (ROLE1, ROLE4) |
| R5-104 | 2026-12-10 | P3 row 7a review | Minor | 0 to 1 of 29 rounds per seed converge within D_round. This is a property of the ENG-0 channel and of rule 8, not of the code. "Heard from all at one step" held at 1, 1 and 0 of 599 steps. On linked attempts q has mean 0.207 and median 0.086, and 31 % of attempts have no link. No delivery comes before k + 2. B1 delivers 22 % on the same seed. Replicas agreed within D_round in 6, 11 and 15 of 29 rounds. The D_round basis in DECISION_LOG 107 (a) (lossless next-step test doubles, at most 11 exchanges) does not carry over, and count (3) needs n = 59 converged rounds | ROLE1 decides whether rule 8's criterion, the channel values or D_round moves (ROLE4 changes none of them, rightly). Record the decision before row 8 | open (ROLE1) |
| R5-105 | 2026-12-10 | P3 row 7a review | Minor | `scenario.b2.beta = 1.0` is called a repeat of "the 1:1 ratio CL-17 adopts for d_f". That ratio is the weight of misses against false conflicts in the d_f calibration objective, a different quantity. β is a new ENG-0 start value, so the "no new number" claim fails for this one entry | Either record β = 1 as an ENG-0 start value in a DECISION_LOG entry, or take it from a verified source. Correct the toml comment, ERROR_CONFIG_LOGGING §3.3 row note and change note §2 | open (ROLE1, ROLE4) |
| R5-106 | 2026-12-10 | P3 row 7a review | Minor | λ_path = 0 is hard-coded (`b2.LAMBDA_PATH`) for a class D parameter that is not in the configuration and bypasses the validator condition λ_d > 0. With it, B3 drops the MAV-6 term and auctions no verify tasks. The P3 B3 is therefore narrower than BASELINE_COMPARISONS B3 ("MAV-6 + Burgard utility"), with no DECISION_LOG record | ROLE1 records a clarification: in P3, B3 is frontier-only, and the MAV-6 term and verify tasks return when λ_d and λ_r have values. ROLE4 makes the risk-off setting a declared configuration entry or a named flag, not a module constant | open (ROLE1, ROLE4) |
| R5-107 | 2026-12-10 | P3 row 7a review | Minor | The stall rule (departure 5) closes `last_target` permanently. That cell can be the look-ahead `path[2]`, not the cell that stopped the robot, and its index is in a drifting believed frame. On B3 seed 1, 7 of the 11 closed cells are free in ground truth. Disabling the rule moves B2 coverage from 0.566 to 0.257 (seed 1) and from 0.169 to 0.319 (seed 3). No test pins the rule | ROLE4: let closures expire (for example at k_r, or when the fused map classes the cell free again), and add a test of a stall and its replan | open (ROLE4) |
| R5-108 | 2026-12-10 | P3 row 7a review | Minor | B2 and B3 are far below B1 and the gap is not diagnosed: coverage is 0.566, 0.371 and 0.169 for B2 and 0.207, 0.303 and 0.328 for B3, against 0.984 for B1 on seed 1. B2 idle shares reach 0.72, although B2 reassigns whenever it has no path. Final pose errors reach 4.67 m (B2 seed 1, robot 2), while change note §4 reports "about 0.8 m by step 180". As wired, both are weak comparators | Row 7b or row 8: separate M02 drift, the ENG-0 thresholds, stall closures and empty assignments before any B2 or B3 figure is used in a comparison. Change note §4 should report the full-episode pose error | open (ROLE3, ROLE4) |
| R5-109 | 2026-12-10 | P3 row 7a review | Low | `cap_exit_steps` counts robot-steps at which the persisting `m["converged"]` flag is false, not CS-1 exits. Probe P7 forces 24 non-converged solves and gets 180. The value 0 still means no exit, so the row 7a result stands | Count solves that end not converged (increment at each re-solve), or keep the robot-step count and say in the brief that it is not an exit count | open (ROLE4) |
| R5-110 | 2026-12-10 | P3 row 7a review | Low | The last round of an episode is never logged. Round 30 (k = 580 to 599) cannot reach exchange 20 before T_end, so 29 of 30 rounds have a `cbba_round` record and the truncated round leaves no trace | Log a truncated round record at episode end, or state in §4.2 that the last round is excluded | open (ROLE4) |
| R5-111 | 2026-12-10 | P3 row 7a review | Low | Departure 2. `extra_map_params` passes the plan to `CSlamMap` under a name that the plan audit cannot see (the R5-69 limit). The audit's own rule says a harness that passes the plan must be added to PLAN_ALLOWED by name. Acceptable today: only a test passes it, P6 shows `get_transform` is never called, and a direct read of `self.mp["deployment_plan"]` would still be flagged | When any `code/src` harness passes the plan (P4 on), name it in PLAN_ALLOWED. Alternatively, give `for_robot` an explicit `deployment_plan` parameter so that the audit sees it | open (ROLE4) |
| R5-112 | 2026-12-10 | P3 row 7a review | Low | `run_episode` validates the B2 and B3 required entries only if the factory is a bound classmethod (`controller_factory.__self__`). With a wrapper factory, as in the R5-63 test and the step-order test, the `scenario.alloc.*`, `scenario.mapping.*` and `scenario.b2.*` domains are not checked; only the spacing rule in `for_robot` is | Take the required entries from the controller class after construction, or let `run_episode` take them as an argument | open (ROLE4) |
| R5-113 | 2026-12-10 | P3 row 7a review | Low | The suite has no dynamic read audit over B2 or B3, and no test of the k ≠ 0 refusal in `_start`. The static audit covers the rest of `b2.py`, and probe P4 is clean | Add a P4-shaped test (spy on `estimate` through a full B3 episode: position reads at k = 0 only) and a one-line refusal test | open (ROLE4) |
| R5-114 | 2026-12-10 | P3 row 7a review | Low | The toml comment and change note §2 say L_free = −0.4 and L_occ = 0.85 are "B1's rule". They are not identical. B1 classes every seen cell occupied if L > 0 and free otherwise, while M03 leaves −0.4 < L < 0.85 uncertain (for example, one hit and one miss), and CS-2 sums log-odds across robots where B1 combines classes | Reword to "one pass-through classes a cell free and one hit occupied", without the claim of equality with B1 | open (ROLE4) |

## 6. Board note

The dispatching orchestrator instructed ROLE5 to commit this file only and not to edit STATE.md, so the board update is left to ROLE1.
