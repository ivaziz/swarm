# Independent Review: CL-17 Rule 8 Amendment (draft)

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-11. **Commit reviewed:** `1814730` (ROLE2, "Rule 8 amendment (draft)" in [CL17_M22_CHECK](../handoffs/CL17_M22_CHECK.md)), reviewed at HEAD `1814730`.

**Contracts checked against.** [DECISION_LOG](../../DECISION_LOG.md) 107 (a) and (b), 108 (a) and (b); findings R5-103 and R5-104 in the [row 7a review](P3_ROW7A_INDEPENDENT_REVIEW_2026-12-10.md) §3 to §5; CL-17 rules 2, 3, 5, 7, 8 and 9 and H-CL17 in [CL17_M22_CHECK](../handoffs/CL17_M22_CHECK.md) §2; the M22 code (`code/src/swarmsim/allocation.py`), B3 and `RoundMonitor` (`code/src/swarmsim/baselines/b3.py`), and the CL-17 harness (`code/tests/integration/test_allocation_cl17_counts.py`).

The reviewer did not write the draft. Nothing found here was fixed by the reviewer. Every probe ran from scratch scripts in the session scratch directory (`$SCRATCH/r8/`) against the unmodified `code/src`. The probes only read controller and replica state. The B3 digests of the probed runs at spacing 20 equal the row 7a digests (§4.2), so the probes do not perturb the runs.

**Overall verdict: PASS.** No Critical or Major finding. Findings: R5-115 Minor, R5-116 Minor, R5-117 Low, R5-118 Low, R5-119 Low, R5-120 Low, R5-121 Low.

**Can the amendment be recorded?** Yes, after two wording fixes (R5-115, R5-116), which ROLE2 can make without new measurements. The ENG-0 distribution that the owner needs for D_round is in §3. It is reported without a recommendation.

## 1. Verdicts

| Item | Verdict | Evidence |
|---|---|---|
| **1. Well defined, computable on the M25 side, no robot-side or master mechanism** | **PASS**, with R5-118 | §2.1 |
| **2a. Agreement is absorbing within a round (C.2), measured** | **PASS on every fault-free round measured. The claim as written is false for a rule 7 DECIDE after the convergence exchange** (R5-115) | §2.2, §4.2 to §4.5 |
| **2b. One-exchange shift on lossless next-step test doubles (C.3), measured** | **PASS**: shift exactly 1 in 12,000 of 12,000 rounds. One edge case outside the harness (R5-117) | §2.3, §4.3 |
| **3. H-CL17 (i) and (ii), logging point of counts (2) to (5), the (1a)/(1b) split** | **PASS** for (i), (ii) and the logging point, with R5-120. **The (1a) bound claim does not hold in general** (R5-116) | §2.4 |
| **4. ENG-0 distribution of the new convergence exchange** | Reported | §3 |
| **5. Hard rules** | **PASS**, with R5-121 | §2.5 |

## 2. Detail

### 2.1 Item 1: definition, computability, decentralisation

- *Well defined.* The criterion is a predicate on the replicas of the live robots at step k_r + x. The predicate is read after the merges of that step and before `set_tasks` of round r + 1. The live set (alive in ground truth and in round r), the comparison key set and the entry tuples are all stated. A key present in one live replica and absent in another counts as a difference, because the predicate compares the replicas "entry by entry" over the comparison key set. This review read it that way, and so did the probe. ROLE2 may want to say this in one clause. The smallest x is unique. A round that never agrees is logged at D_round, as today.
- *Computable.* The criterion is not computable from today's log. The `cbba_round` payload holds awards only, and no record holds table contents. G adds a per-robot, per-exchange digest of the restricted table, and with that digest the criterion is computable offline. Ground-truth `alive` is already in the `pose` records. The probe computed the criterion in process, from the replicas, as a read-only monitor (§4.2). One gap remains in the delivery graph of E (R5-118).
- *No robot-side or master mechanism.* Robots neither read nor compute the label. Rule 8 already has them act on their current awards until k_{r+1}. The monitor writes nothing back. No message, field or coordinator is added. This holds [PROPOSED].

### 2.2 Item 2a: absorbing property, measured

- *B3 on ENG-0, fault-free.* Seeds 1 to 3 were run at spacing = D_round = 20, the configured values, and at 40. Over 129 complete rounds there were 53 agreeing rounds. After the first agreement, no live replica changed at any later step of its round, in either the restricted or the full table (§4.2). No robot died in ground truth in these runs (`GT dead pose records 0`). B3 has no content tasks, no DECIDE and no heartbeat: `on_failed` and `on_alive` have no caller outside `allocation.py` (§4.6).
- *CL-17 harness, lossy and delayed.* Each directed message was delivered with probability 0.2 or 0.5 and a delay of 1 to 3 exchanges. The runs covered 2,000 seeds × 3 rounds × 2 gates, with up to 3 content tasks per instance, so content awards and outbidding were exercised. There were 0 changes after agreement in 24,000 rounds at a 60-exchange horizon and 0 in 12,000 rounds at a 300-exchange horizon (§4.4).
- *Robot failure, B3.* Robot 2 was killed at steps 3, 5, …, 41 on seeds 1 and 2, in 40 runs with 1,200 rounds. There was 0 change on the comparison keys after agreement, including deaths before agreement and deaths after it. In one round (seed 1, death at step 5, agreement at exchange 6), the full tables of the live robots changed after agreement: in-transit tables from the dead robot updated its own keys. These keys are outside the comparison set (§4.5). This is the case that E flags.
- *Counterexample: a "failed" DECIDE after the convergence exchange (R5-115).* Three replicas agree at exchange 2. Robot 0 holds a frontier that blocks robot 1. Robot 0 then dies, and the live replicas {1, 2} still agree. When the quorum DECIDE "0 failed" reaches robot 1, `on_failed` deletes robot 0's entries, and robot 1's `_bundle` takes its own frontier (1, b). The live replicas then differ on a comparison key (§4.5). Monotonicity, which C.2 rests on, fails because `on_failed` deletes entries. E flags failure events only "between k_r and the convergence exchange". C.2 calls a self-check violation "an implementation finding". A correct implementation would therefore be reported as defective, and the awards logged for robot 1 at the convergence exchange ("no award", which feeds count (4)) do not stand to the end of the round. A heartbeat that lifts a filter after the convergence exchange (`on_alive`, then a relayed entry) is the same kind of event. P3 B3 cannot reach this case, because it has no DECIDE path. That is why it is rated Minor, not Major.

### 2.3 Item 2b: one-exchange shift, measured

- The harness loop was reproduced with the same random-number order, so the instances are the same: 60 seeds give maximum 11, as in DECISION_LOG 107 (a). The probe recorded x_old, the harness `converged_at`, and x_new, the first x ≥ 1 at which all tables are identical. It also kept exchanging 10 exchanges past x_old.
- Result: x_old − x_new = 1 in 180 of 180 rounds per gate on seeds 0 to 59, and in 6,000 of 6,000 per gate on seeds 0 to 1999. The maximum moves from 11 to 10, and from 13 to 12 on 2,000 seeds. Nothing changed after agreement (§4.3).
- *Edge case (R5-117).* If the replicas are identical at x = 0, the old clause fires at x = 1 and the new criterion, which requires x ≥ 1, also gives 1, so the shift is 0. This happens when every robot has an empty frozen frontier set and no content bid. It follows from `set_tasks`, which then leaves every table with the same content keys at (None, None), or empty. The harness generator never produced this case (0 of 12,000 rounds), so the claim holds on the harness. As a general statement it needs this one exception.

### 2.4 Item 3: H-CL17, logging point, count (1) split

- *(ii).* Suppose two live robots i and j hold awards on conflicting frontier tasks while their replicas agree. Each replica holds the other's latest entry, so neither is outbid. Rule 6 makes exactly one of the two outbid, which is a contradiction. The argument needs only the live originators' entries, so restricting the comparison to live originators does not weaken (ii). C.1 holds [PROPOSED].
- *(i).* On lossless next-step doubles the new exchange is the old exchange minus 1, measured in §2.3. The meaning of (i) is therefore kept, and the 107 (a) figure restates as at most 10 exchanges.
- *Logging point of counts (2) to (5).* In fault-free rounds the tables do not change after agreement (§2.2). The awards logged at the convergence exchange are therefore the awards of the rest of the round, and counts (2), (4) and (5) do not depend on where in the agreed interval they are logged. The exception is R5-115. Under the criterion, count (5) = 0 is implied by agreement: two holders of one content task name different winners for that key, so the replicas differ there. Count (2) = 0 is implied by agreement given a correct rule 3 release. These two pass criteria therefore check the implementation. The empirical content of H-CL17 (i) moves to count (1). The same held before, under the old clause, on connected lossless graphs (R5-120).
- *The (1a)/(1b) split (R5-116).* The draft calls (1a) "an upper bound on non-convergence that the channel does not explain". That requires strong connectivity of the delivery graph to be necessary for agreement. It is not, when a live robot has nothing to publish: an empty frozen own set and no content claim. Such a robot must receive, but it need not reach anyone. The lossy harness gave 21 (P = 0.2) and 16 (P = 0.5) agreeing rounds whose delivery graph was not strongly connected, and each had at least one robot with an empty own set (§4.4). A round whose protocol fails to settle under that condition goes to (1b) and is attributed to the channel. The other direction is conceded by the draft and measured: (1a) also holds rounds that are slow only because of the channel. At P = 0.2, 20 and 22 rounds had a strongly connected graph and had not agreed by exchange 60; all of them agreed by exchange 300 (§4.4). On ENG-0, seeds 1 to 3, no live robot froze an empty own set. All 53 agreeing rounds had strongly connected graphs, so the figures in §3 are unaffected. The necessary condition is: every live robot that wrote an entry in round r (a non-empty own frontier set, or a content claim) reaches every live robot in the delivery graph. Using that condition in place of strong connectivity makes the bound statement true.

### 2.5 Item 5: hard rules

- No new number: the draft sets no value and cites R5-104 figures. One of those figures is wrong at source, which is ROLE5's own error (R5-119).
- D1 to D29 are not reopened: D4 is untouched, and only the observer-side definition changes.
- No master robot.
- No forbidden allocation term.
- Claims are tagged. Three tags read "[ESTABLISHED: R5-10x]" for in-project measurements (R5-121).

## 3. ENG-0 distribution of the convergence exchange (item 4)

These are measured figures only. No D_round value is recommended.

**Setup.**
- B3 on `configs/engineering_v0.toml`, scenario `train`/0, seeds 1, 2 and 3. Only complete rounds are counted: the last round of each episode (steps 581 to 599) is cut by the episode end and dropped.
- The criterion is draft B, computed in process, with the live set always {0, 1, 2}.
- "SC" means the round's delivery graph is strongly connected. The graph has an edge j → i if a round-r table from j was delivered to i in (k_r, k_r + D_round]. It was taken from the delivered payloads, not from the ground-truth stream (R5-118).
- Percentiles use the nearest rank, rank = ⌈p · n / 100⌉.

**Censoring.** "All-n" columns count rounds that never agreed as right-censored at the round length L and sort them last. A percentile that falls on a censored round is printed ">L". "Agreed only" columns use only the rounds that agreed.

**Spacing.** At the configured spacing (k_spacing = D_round = 20) a round ends at exchange 20, so "by 30" and "by 40" cannot be observed. The second block sets k_spacing = D_round = 40 and changes nothing else. These are different episodes, with older frozen sets and half as many rounds, so their "by 20" figure is not the same quantity as the first block's.

**Spacing = D_round = 20 (as configured).**

| Set | Rounds | Agreed | All-n min / median / p90 / max | Agreed-only min / median / p90 / max | By 20 | By 30 | By 40 |
|---|---|---|---|---|---|---|---|
| Seed 1, all | 29 | 6 | 6 / >20 / >20 / >20 | 6 / 8 / 17 / 17 | 6 | n/a | n/a |
| Seed 1, SC | 11 | 6 | 6 / 17 / >20 / >20 | 6 / 8 / 17 / 17 | 6 | n/a | n/a |
| Seed 2, all | 29 | 11 | 5 / >20 / >20 / >20 | 5 / 8 / 17 / 20 | 11 | n/a | n/a |
| Seed 2, SC | 16 | 11 | 5 / 10 / >20 / >20 | 5 / 8 / 17 / 20 | 11 | n/a | n/a |
| Seed 3, all | 29 | 14 | 6 / >20 / >20 / >20 | 6 / 10 / 19 / 20 | 14 | n/a | n/a |
| Seed 3, SC | 19 | 14 | 6 / 17 / >20 / >20 | 6 / 10 / 19 / 20 | 14 | n/a | n/a |
| **Pooled, all** | **87** | **31** | 5 / >20 / >20 / >20 | 5 / 9 / 18 / 20 | **31** | n/a | n/a |
| **Pooled, SC** | **46** | **31** | 5 / 17 / >20 / >20 | 5 / 9 / 18 / 20 | **31** | n/a | n/a |

**Spacing = D_round = 40 (override).**

| Set | Rounds | Agreed | All-n min / median / p90 / max | Agreed-only min / median / p90 / max | By 20 | By 30 | By 40 |
|---|---|---|---|---|---|---|---|
| Seed 1, all | 14 | 8 | 5 / 29 / >40 / >40 | 5 / 18 / 40 / 40 | 4 | 7 | 8 |
| Seed 1, SC | 10 | 8 | 5 / 21 / >40 / >40 | 5 / 18 / 40 / 40 | 4 | 7 | 8 |
| Seed 2, all | 14 | 11 | 4 / 8 / >40 / >40 | 4 / 7 / 19 / 24 | 10 | 11 | 11 |
| Seed 2, SC | 12 | 11 | 4 / 7 / 24 / >40 | 4 / 7 / 19 / 24 | 10 | 11 | 11 |
| Seed 3, all | 14 | 3 | 6 / >40 / >40 / >40 | 6 / 7 / 14 / 14 | 3 | 3 | 3 |
| Seed 3, SC | 4 | 3 | 6 / 7 / >40 / >40 | 6 / 7 / 14 / 14 | 3 | 3 | 3 |
| **Pooled, all** | **42** | **22** | 4 / 29 / >40 / >40 | 4 / 8 / 24 / 40 | **17** | **21** | **22** |
| **Pooled, SC** | **26** | **22** | 4 / 9 / >40 / >40 | 4 / 8 / 24 / 40 | **17** | **21** | **22** |

Pooled sorted convergence exchanges:
- Spacing 20: 5, 6, 6, 6, 7, 7, 8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 10, 10, 10, 10, 13, 16, 17, 17, 17, 17, 17, 18, 19, 20, 20.
- Spacing 40: 4, 4, 5, 5, 5, 5, 6, 7, 7, 7, 8, 8, 9, 11, 14, 18, 19, 21, 24, 24, 29, 40.

Every agreeing round in both blocks has a strongly connected delivery graph. No round that is not strongly connected agreed.

Comparison with the old `RoundMonitor` verdicts, at spacing 20, as (round, x_old, x_new):
- seed 1: (1, 15, 7);
- seed 2: (1, 9, 8);
- seed 3: none.

## 4. Commands and real output

Environment: from `code/`, `PYTHONPATH=src`, `.venv/bin/python`. The B3 probes ran with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1`, which `run_episode` requires. Scripts:
- `$SCRATCH/r8/r8eng.py`: B3 with a read-only monitor of draft B, the absorbing check, and the delivery graph;
- `$SCRATCH/r8/summ.py` and `$SCRATCH/r8/dist.py`: summaries;
- `$SCRATCH/r8/r8cl17.py`: CL-17 harness, lossless and lossy;
- `$SCRATCH/r8/r8decide.py`: the DECIDE counterexample.

`$SCRATCH` is the session scratch directory. Nothing in the scratch directory is committed.

### 4.1 Existing tests

```
$ .venv/bin/python -m pytest -q tests/integration/test_allocation_cl17_counts.py tests/integration/test_baselines_b2_b3.py -s 2>&1 | grep -v "^$" | tail -8
.
b3 seed 1: cap_exit_steps 0 map_bytes_mean 5873.7 map_bytes_max 101642 mapc_a 0.6956178965864196 coverage 0.207 rounds 29 converged 1 count2 0 max_exchanges 15
b3 seed 2: cap_exit_steps 0 map_bytes_mean 6155.4 map_bytes_max 111278 mapc_a 0.8436140795160677 coverage 0.303 rounds 29 converged 1 count2 0 max_exchanges 9
b3 seed 3: cap_exit_steps 0 map_bytes_mean 7149.7 map_bytes_max 115998 mapc_a 0.8449848616398405 coverage 0.328 rounds 29 converged 0 count2 0 max_exchanges None
.
R5-63 B3 seed 1: M-MAPC (a) without plan 0.6956178965864196 with plan 0.6956178965864196
......
13 passed in 284.14s (0:04:44)
```

The old `RoundMonitor` verdicts in this output (1, 1 and 0 converged; 15 and 9 exchanges) match the x_old values that the probe records in §4.2.

### 4.2 B3 on ENG-0, draft B (`r8eng.py SEED SPACING`, then `summ.py`)

The probe compares the restricted tables of the live robots entry by entry after `receive` and before `act` (DECISION_LOG 107 (b)). After the first agreement it records any later change of a live replica, in the restricted table and in the full table.

```
$ for s in 1 2 3; do for sp in 20 40; do .venv/bin/python $SCRATCH/r8/r8eng.py $s $sp > $SCRATCH/r8/eng_${s}_${sp}.json & done; done; wait
$ python summ.py eng_1_20.json eng_2_20.json eng_3_20.json eng_1_40.json eng_2_40.json eng_3_40.json   (abridged to the check lines)
seed 1 spacing=D_round=20 faults=0 digest 83ab1c9d677aa803 GT dead pose records 0; complete rounds 29 (incomplete dropped 1)
  absorbing violations (restricted): []  (full table): []  live set changed after agreement: []
  non-SC rounds: [(5, None, False), (6, None, False), (7, None, False), (8, None, False), (10, None, False), (11, None, False), (12, None, False), (13, None, False), (14, None, False), (16, None, False), (17, None, False), (19, None, False), (20, None, False), (21, None, False), (22, None, False), (26, None, False), (27, None, False), (29, None, False)]  rounds with an empty own set: []
  old verdicts (r, x_old, x_new): [(1, 15, 7)]
seed 2 spacing=D_round=20 faults=0 digest d52573dc22645445 GT dead pose records 0; complete rounds 29 (incomplete dropped 1)
  absorbing violations (restricted): []  (full table): []  live set changed after agreement: []
  non-SC rounds: [(9, None, False), (11, None, False), (12, None, False), (13, None, False), (14, None, False), (16, None, False), (18, None, False), (21, None, False), (22, None, False), (23, None, False), (25, None, False), (27, None, False), (28, None, False)]  rounds with an empty own set: []
  old verdicts (r, x_old, x_new): [(1, 9, 8)]
seed 3 spacing=D_round=20 faults=0 digest cfdc9fa9e5a234f3 GT dead pose records 0; complete rounds 29 (incomplete dropped 1)
  absorbing violations (restricted): []  (full table): []  live set changed after agreement: []
  non-SC rounds: [(6, None, False), (7, None, False), (8, None, False), (9, None, False), (10, None, False), (16, None, False), (19, None, False), (23, None, False), (25, None, False), (29, None, False)]  rounds with an empty own set: []
  old verdicts (r, x_old, x_new): []
seed 1 spacing=D_round=40 faults=0 digest 0b69438444e3b170 GT dead pose records 0; complete rounds 14 (incomplete dropped 1)
  absorbing violations (restricted): []  (full table): []  live set changed after agreement: []
  non-SC rounds: [(6, None, False), (9, None, False), (10, None, False), (11, None, False)]  rounds with an empty own set: []
seed 2 spacing=D_round=40 faults=0 digest 30c788919dd3b01d GT dead pose records 0; complete rounds 14 (incomplete dropped 1)
  absorbing violations (restricted): []  (full table): []  live set changed after agreement: []
  non-SC rounds: [(12, None, False), (13, None, False)]  rounds with an empty own set: []
seed 3 spacing=D_round=40 faults=0 digest 9c0a22553ad46e5e GT dead pose records 0; complete rounds 14 (incomplete dropped 1)
  absorbing violations (restricted): []  (full table): []  live set changed after agreement: []
  non-SC rounds: [(3, None, False), (5, None, False), (7, None, False), (8, None, False), (9, None, False), (10, None, False), (11, None, False), (12, None, False), (13, None, False), (14, None, False)]  rounds with an empty own set: []
```

The spacing 20 digests `83ab1c9d677aa803`, `d52573dc22645445` and `cfdc9fa9e5a234f3` equal the row 7a digests, so the probe does not perturb the run. The distribution in §3 comes from:

```
$ python dist.py 20 eng_1_20.json eng_2_20.json eng_3_20.json
seed 1 all : n=29 agreed=6 | all-n: min 6 median >20 p90 >20 max >20 | agreed-only: min 6 median 8 p90 17 max 17 | by 20: 6  by 30: n/a  by 40: n/a
seed 1 SC  : n=11 agreed=6 | all-n: min 6 median 17 p90 >20 max >20 | agreed-only: min 6 median 8 p90 17 max 17 | by 20: 6  by 30: n/a  by 40: n/a
seed 2 all : n=29 agreed=11 | all-n: min 5 median >20 p90 >20 max >20 | agreed-only: min 5 median 8 p90 17 max 20 | by 20: 11  by 30: n/a  by 40: n/a
seed 2 SC  : n=16 agreed=11 | all-n: min 5 median 10 p90 >20 max >20 | agreed-only: min 5 median 8 p90 17 max 20 | by 20: 11  by 30: n/a  by 40: n/a
seed 3 all : n=29 agreed=14 | all-n: min 6 median >20 p90 >20 max >20 | agreed-only: min 6 median 10 p90 19 max 20 | by 20: 14  by 30: n/a  by 40: n/a
seed 3 SC  : n=19 agreed=14 | all-n: min 6 median 17 p90 >20 max >20 | agreed-only: min 6 median 10 p90 19 max 20 | by 20: 14  by 30: n/a  by 40: n/a
pooled all : n=87 agreed=31 | all-n: min 5 median >20 p90 >20 max >20 | agreed-only: min 5 median 9 p90 18 max 20 | by 20: 31  by 30: n/a  by 40: n/a
pooled SC  : n=46 agreed=31 | all-n: min 5 median 17 p90 >20 max >20 | agreed-only: min 5 median 9 p90 18 max 20 | by 20: 31  by 30: n/a  by 40: n/a
$ python dist.py 40 eng_1_40.json eng_2_40.json eng_3_40.json
seed 1 all : n=14 agreed=8 | all-n: min 5 median 29 p90 >40 max >40 | agreed-only: min 5 median 18 p90 40 max 40 | by 20: 4  by 30: 7  by 40: 8
seed 1 SC  : n=10 agreed=8 | all-n: min 5 median 21 p90 >40 max >40 | agreed-only: min 5 median 18 p90 40 max 40 | by 20: 4  by 30: 7  by 40: 8
seed 2 all : n=14 agreed=11 | all-n: min 4 median 8 p90 >40 max >40 | agreed-only: min 4 median 7 p90 19 max 24 | by 20: 10  by 30: 11  by 40: 11
seed 2 SC  : n=12 agreed=11 | all-n: min 4 median 7 p90 24 max >40 | agreed-only: min 4 median 7 p90 19 max 24 | by 20: 10  by 30: 11  by 40: 11
seed 3 all : n=14 agreed=3 | all-n: min 6 median >40 p90 >40 max >40 | agreed-only: min 6 median 7 p90 14 max 14 | by 20: 3  by 30: 3  by 40: 3
seed 3 SC  : n=4 agreed=3 | all-n: min 6 median 7 p90 >40 max >40 | agreed-only: min 6 median 7 p90 14 max 14 | by 20: 3  by 30: 3  by 40: 3
pooled all : n=42 agreed=22 | all-n: min 4 median 29 p90 >40 max >40 | agreed-only: min 4 median 8 p90 24 max 40 | by 20: 17  by 30: 21  by 40: 22
pooled SC  : n=26 agreed=22 | all-n: min 4 median 9 p90 >40 max >40 | agreed-only: min 4 median 8 p90 24 max 40 | by 20: 17  by 30: 21  by 40: 22
```

The truncated last round at spacing 20 (R5-119):

```
$ python3 -c "...print(seed, r, x_new, x_last, sc) for the last round of each eng_<s>_20.json"
1 30 None 19 True
2 30 None 19 True
3 30 11 19 True
```

### 4.3 CL-17 harness, lossless next-step (`r8cl17.py lossless`)

```
$ .venv/bin/python $SCRATCH/r8/r8cl17.py lossless 0 60
mode lossless P 1.0 d_f 1.5 seeds 0..59: rounds 180
  absorbing violations: 0 []
  rounds agreed at x = 0: [] count 0
  rounds never agreeing within 60: 0
  x_old - x_new: {1: 180}
  exceptions to x_new = x_old - 1: []
  max x_old 11 max x_new 10
mode lossless P 1.0 d_f 4.0 seeds 0..59: rounds 180
  absorbing violations: 0 []
  rounds agreed at x = 0: [] count 0
  rounds never agreeing within 60: 0
  x_old - x_new: {1: 180}
  exceptions to x_new = x_old - 1: []
  max x_old 11 max x_new 10
$ .venv/bin/python $SCRATCH/r8/r8cl17.py lossless 0 2000
mode lossless P 1.0 d_f 1.5 seeds 0..1999: rounds 6000
  absorbing violations: 0 []
  rounds agreed at x = 0: [] count 0
  rounds never agreeing within 60: 0
  x_old - x_new: {1: 6000}
  exceptions to x_new = x_old - 1: []
  max x_old 12 max x_new 11
mode lossless P 1.0 d_f 4.0 seeds 0..1999: rounds 6000
  absorbing violations: 0 []
  rounds agreed at x = 0: [] count 0
  rounds never agreeing within 60: 0
  x_old - x_new: {1: 6000}
  exceptions to x_new = x_old - 1: []
  max x_old 13 max x_new 12
```

### 4.4 CL-17 harness, lossy and delayed (`r8cl17.py lossy`)

Each directed message is delivered with probability P, after a delay of 1 to 3 exchanges. The delivery graph is accumulated up to the agreement exchange, or up to the horizon for rounds that do not agree. In the 300-exchange run, the line "never agreeing within 60" is a fixed label; the horizon there is 300.

```
$ for p in 0.2 0.5; do .venv/bin/python $SCRATCH/r8/r8cl17.py lossy 0 2000 $p; done
mode lossy P 0.2 d_f 1.5 seeds 0..1999: rounds 6000
  absorbing violations: 0 []
  rounds agreed at x = 0: [] count 0
  rounds never agreeing within 60: 20
  agreed rounds: 5980  agreed with a non-SC delivery graph: [(59, 2, 3, 1), (310, 0, 2, 1), (310, 1, 2, 1), (362, 2, 4, 1), (738, 0, 3, 2), (752, 0, 2, 1), (752, 2, 2, 1), (767, 1, 2, 1), (839, 1, 2, 1), (968, 0, 2, 1)] count 21
  not agreed, SC: 20  not agreed, non-SC: 0
mode lossy P 0.2 d_f 4.0 seeds 0..1999: rounds 6000
  absorbing violations: 0 []
  rounds agreed at x = 0: [] count 0
  rounds never agreeing within 60: 22
  agreed rounds: 5978  agreed with a non-SC delivery graph: [(59, 2, 3, 1), (310, 0, 2, 1), (310, 1, 2, 1), (362, 2, 4, 1), (738, 0, 3, 2), (752, 0, 2, 1), (752, 2, 2, 1), (767, 1, 2, 1), (839, 1, 2, 1), (968, 0, 2, 1)] count 21
  not agreed, SC: 22  not agreed, non-SC: 0
mode lossy P 0.5 d_f 1.5 seeds 0..1999: rounds 6000
  absorbing violations: 0 []
  rounds agreed at x = 0: [] count 0
  rounds never agreeing within 60: 0
  agreed rounds: 6000  agreed with a non-SC delivery graph: [(364, 2, 2, 1), (752, 0, 2, 1), (767, 1, 2, 1), (839, 0, 2, 1), (968, 1, 2, 1), (968, 2, 2, 1), (1208, 0, 2, 1), (1216, 0, 2, 1), (1496, 0, 2, 1), (1496, 1, 2, 1)] count 16
  not agreed, SC: 0  not agreed, non-SC: 0
mode lossy P 0.5 d_f 4.0 seeds 0..1999: rounds 6000
  absorbing violations: 0 []
  rounds agreed at x = 0: [] count 0
  rounds never agreeing within 60: 0
  agreed rounds: 6000  agreed with a non-SC delivery graph: [(364, 2, 2, 1), (752, 0, 2, 1), (767, 1, 2, 1), (839, 0, 2, 1), (968, 1, 2, 1), (968, 2, 2, 1), (1208, 0, 2, 1), (1216, 0, 2, 1), (1496, 0, 2, 1), (1496, 1, 2, 1)] count 16
  not agreed, SC: 0  not agreed, non-SC: 0
$ .venv/bin/python $SCRATCH/r8/r8cl17.py lossy 0 2000 0.2 300
mode lossy P 0.2 d_f 1.5 seeds 0..1999: rounds 6000
  absorbing violations: 0 []
  rounds agreed at x = 0: [] count 0
  rounds never agreeing within 60: 0
  agreed rounds: 6000  agreed with a non-SC delivery graph: [(59, 2, 3, 1), (310, 0, 2, 1), (310, 1, 2, 1), (362, 2, 4, 1), (738, 0, 3, 2), (752, 0, 2, 1), (752, 2, 2, 1), (767, 1, 2, 1), (839, 1, 2, 1), (968, 0, 2, 1)] count 21
  not agreed, SC: 0  not agreed, non-SC: 0
mode lossy P 0.2 d_f 4.0 seeds 0..1999: rounds 6000
  absorbing violations: 0 []
  rounds agreed at x = 0: [] count 0
  rounds never agreeing within 60: 0
  agreed rounds: 6000  agreed with a non-SC delivery graph: [(59, 2, 3, 1), (310, 0, 2, 1), (310, 1, 2, 1), (362, 2, 4, 1), (738, 0, 3, 2), (752, 0, 2, 1), (752, 2, 2, 1), (767, 1, 2, 1), (839, 1, 2, 1), (968, 0, 2, 1)] count 21
  not agreed, SC: 0  not agreed, non-SC: 0
```

The tuples are (seed, round, robots, robots with an empty own set). Every non-SC agreeing round has at least one robot with an empty own set.

### 4.5 Failures and DECIDE

The probe kills robot 2 (`Fault("robot_failure", t, robots=(2,), mode="dead")`) at steps 3, 5, …, 41 on seeds 1 and 2, at spacing 20. After agreement, it compares the restricted tables restricted to the current live set on both sides, and it compares the full tables.

```
$ for s in 1 2; do for kd in $(seq 3 2 41); do echo "$s $(python3 -c "print($kd*0.5)") $kd"; done; done | xargs -P 8 -n 3 sh -c '.venv/bin/python $SCRATCH/r8/r8eng.py $0 20 $1 > $SCRATCH/r8/fail/f_$0_$2.json'
$ python3 -c "...list every round with a restricted or full change after agreement..."
f_1_5.json round 1 x_new 6 restricted changes at [] full changes at [7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20] live [0, 1]
runs 40 rounds 1200
```

The first version of this probe compared against a snapshot of the restricted tables taken while robot 2 was still live. It reported 24 false "violations" whenever the live set shrank after agreement. The fix above restricts both sides to the current live set.

```
$ .venv/bin/python $SCRATCH/r8/r8decide.py
all replicas agree at exchange 2 awards [FrontierKey(robot=0, id='a'), None, FrontierKey(robot=2, id='c')]
after 0 dies, live {1,2} agree: True
after DECIDE at robot 1: live {1,2} agree: False awards [FrontierKey(robot=1, id='b'), FrontierKey(robot=2, id='c')]
```

### 4.6 Other checks

```
$ grep -rn "on_failed\|on_alive\|heartbeat\|HEARTBEAT" src/swarmsim --include=*.py | grep -v "^src/swarmsim/allocation.py"
src/swarmsim/messages.py:6:D17 (HEARTBEAT, INFORM, EVIDENCE, PROPOSE, ...) belong to M19 and are implemented in P5. There is no separate
$ grep -n "def _tr_record" -A4 src/swarmsim/simulator.py
426:    def _tr_record(tr: Transmission) -> dict[str, Any]:
427-        m = tr.msg
428-        return {"msg_type": m.mtype, "sender": m.sender, "receiver": tr.receiver, "seq": m.seq, "size": m.size,
429-                "t_send": m.t_send, "channel_ok": tr.channel_ok, "reason": tr.reason,
430-                "t_arrival": tr.t_arrival, "q": tr.q}
$ sed -n 95,156p docs/handoffs/CL17_M22_CHECK.md | grep -o "\[ESTABLISHED[^]]*\]" | sort | uniq -c
   1 [ESTABLISHED: R5-103]
   2 [ESTABLISHED: R5-104, probe P1]
```

The forbidden-term scan of the draft section matched only "no master and no coordinator" in C.4, which is a negation.

## 5. Findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-115 | 2026-12-11 | CL-17 rule 8 amendment review | Minor | C.2 ("agreement is absorbing within a round") fails when a rule 7 "failed" DECIDE, or a heartbeat that lifts a filter, arrives after the convergence exchange. `on_failed` deletes entries, so the per-key monotonicity that C.2 rests on fails. In `r8decide.py`, live replicas {1, 2} agree, then robot 1's DECIDE frees its frontier and they differ. E flags failure events only "between k_r and the convergence exchange", and C.2 calls any self-check violation an implementation finding. A correct implementation would therefore be reported as defective, and the logged awards (count (4)) do not stand. Fault-free rounds and B3 deaths without a DECIDE showed no violation (§2.2) | ROLE2: (a) flag a round for any failure, DECIDE or heartbeat event in (k_r, k_{r+1}], not only up to the convergence exchange; (b) state that C.2 holds in unflagged rounds; (c) exempt flagged rounds from the self-check; (d) say whether the awards logged for a flagged round are those at the convergence exchange or at k_{r+1}. Add a G test: a DECIDE after the convergence exchange is flagged, not reported as an implementation finding | open (ROLE2) |
| R5-116 | 2026-12-11 | CL-17 rule 8 amendment review | Minor | E calls count (1a) "an upper bound on non-convergence that the channel does not explain". That needs strong connectivity of the delivery graph to be necessary for agreement. It is not, when a live robot has nothing to publish (an empty frozen own set and no content claim). The lossy harness gave 21 and 16 agreeing rounds with a non-SC graph, each with such a robot. A protocol failure in such a round is counted in (1b), as a channel failure. On ENG-0 seeds 1 to 3 no robot had an empty set, and all 53 agreeing rounds were SC, so §3 is unaffected | ROLE2: replace "strongly connected" in E by the necessary condition: every live robot that wrote an entry in round r (a non-empty own frontier set or a content claim) reaches every live robot in the delivery graph. Or keep SC and drop the "upper bound" wording | open (ROLE2) |
| R5-117 | 2026-12-11 | CL-17 rule 8 amendment review | Low | C.3 says the new convergence exchange is "exactly one less" than the old one on lossless next-step doubles. That fails when the replicas are identical at x = 0, that is, when no robot has a frozen frontier and no robot bid on a content task. Both criteria then give 1. Measured on the harness: shift 1 in 12,000 of 12,000 rounds, and the harness never generates the case | ROLE2: one clause in C.3 for the x = 0 case. ROLE4's G test should include it | open (ROLE2) |
| R5-118 | 2026-12-11 | CL-17 rule 8 amendment review | Low | E builds the delivery graph from the ground-truth transmission stream, "already logged". The `transmission` and `delivery` records carry no CBBA round, so the round must be inferred from `t_send` and (k_r). That inference is wrong for a robot that missed its k_r while dead and was revived: it keeps sending its old round tag. This review took the round from the delivered payloads in process | ROLE2 or ROLE4: log the payload round with each CBBA delivery (for example in the G digest record), or state the inference and exclude robots that are not in round r | open (ROLE2) |
| R5-119 | 2026-12-11 | CL-17 rule 8 amendment review | Low | ROLE5's own R5-104 figure "replicas agreed within D_round in 6, 11 and 15 of 29 rounds" counted, on seed 3, the truncated round 30 (steps 581 to 599, never logged), which agreed at exchange 11. Over the 29 complete rounds the figures are 6, 11 and 14 (§4.2). The draft (D, A2) and DECISION_LOG 108 (a) repeat 15 | ROLE1: carry the corrected figure at the record. Entry 108 is not edited. ROLE2: correct D, A2 | open (ROLE1, ROLE2) |
| R5-120 | 2026-12-11 | CL-17 rule 8 amendment review | Low | Under B, count (5) = 0 at a convergence exchange is implied by the criterion: two holders of one content task name different winners for its key. Count (2) = 0 is implied by agreement given a correct rule 3 release. Their pass criteria therefore test the implementation, and the empirical content of H-CL17 (i) is in count (1). This was already true of the old clause on connected lossless graphs | ROLE2: one sentence in E so that counts (2) and (5) are not read as protocol evidence | open (ROLE2) |
| R5-121 | 2026-12-11 | CL-17 rule 8 amendment review | Low | Three tags read "[ESTABLISHED: R5-103]" and "[ESTABLISHED: R5-104, probe P1]". CLAUDE.md reserves [ESTABLISHED] for claims with a citation listed in research/REFERENCES.md. These are in-project measurements | ROLE2: retag them as measured evidence with the finding as pointer, for example "(measured, R5-104)", or as the orchestrator directs | open (ROLE2) |

## 6. Board note

The dispatching orchestrator instructed ROLE5 to commit this file only. It also instructed ROLE5 not to edit STATE.md, DECISION_LOG, PHASE-STATUS or the findings register. The board update and the register rows are left to ROLE1 and ROLE6.

## § Re-check of 69b0db4

**Scope.** Only the ROLE2 fix round at `69b0db4` of "Rule 8 amendment (draft)" in [CL17_M22_CHECK](../handoffs/CL17_M22_CHECK.md), against R5-115 to R5-121 above. Reviewed at HEAD `69b0db4`. The reviewer did not write the draft or the fixes, and fixed nothing.

**Verdict: PASS.** No Critical or Major finding. R5-115 to R5-121 are closed. Two of the fixes leave a residual, recorded as new findings: R5-122 Minor (from R5-116) and R5-123 Minor (from R5-115). There is also one Low, R5-124. In both Minor cases the residual partly comes from ROLE5's own "what remains" wording in §5, which ROLE2 followed. The amendment can be recorded after the three wording fixes below. None of them needs a new measurement.

### R.1 Verdict per finding

| Finding | Fix in 69b0db4 | Verdict |
|---|---|---|
| R5-115 (Minor) | E flags events anywhere in (k_r, k_{r+1}]. C.2 is restricted to unflagged rounds. Flagged rounds are exempt from the self-check. Flagged rounds log counts (2) to (5) at the convergence exchange. G adds a test for a DECIDE after the convergence exchange | **Closed.** Points (a) to (d) of "what remains" are all answered. Residual: the heartbeat clause of the flag is too broad (R5-123). ROLE2's logging choice is judged in R.2 |
| R5-116 (Minor) | E, F and H use writer-connectivity, and the upper-bound wording is kept | **Closed, with residual R5-122.** Measured in R.3: the claim holds for frontier writers, but not for "a content claim" read literally |
| R5-117 (Low) | C.3 states the x = 0 case, and G tests it | **Closed.** The stated condition (no frozen frontier and no content bid) is exact. A frozen frontier creates keys that exist only in its owner's table. Any content bid is claimed at `set_tasks` by `_bundle`, because any bid beats no bid. Either one makes the tables differ at x = 0 |
| R5-118 (Low) | E no longer says the round is "already logged". G adds the CBBA round tag to `transmission` and `delivery` records | **Closed** |
| R5-119 (Low) | D, A2 now reads 6, 11 and 14, with the correction cited | **Closed** for the draft. DECISION_LOG 108 (a) still carries 15. That correction belongs to ROLE1 at the record, as §5 says |
| R5-120 (Low) | E states that counts (2) and (5) check the implementation only | **Closed** |
| R5-121 (Low) | The three tags now read "[PROPOSED; in-project measurement, R5-10x …]" | **Closed.** No "[ESTABLISHED: R5-" tag remains in the section (R.4). The CLAUDE.md vocabulary has no "measured" tag. [PROPOSED] with an explicit in-project pointer is acceptable |

### R.2 ROLE2's choice: flagged rounds log counts (2) to (5) at the convergence exchange

**Judgement: sound, with one gap (R5-124).**
- *Why it is sound.* It keeps one logging point for every round. Counts (2) and (5) are meaningful only at an agreement state (R5-120), so logging them at k_{r+1} in a flagged round would record a state that may no longer agree. A count (2) or (5) above 0 there would come from `on_failed` or a lifted filter, not from the protocol, and it would mix the two. The flag tells the reader that the awards may not stand to k_{r+1}. Count (4) is the one count that can actually move after the exchange (the §2.2 counterexample), and the flag covers it.
- *What the reader cannot tell.* "Reported separately" does not say whether a flagged round is also included in the main count (1), in counts (2) to (5), and in the converged-round denominator of the count (3) statistic (F, last bullet). A flagged round can agree and then stop agreeing (§4.5). If it counts as converged in the main figures, that shapes count (1) and the count (3) denominator. If it does not, that changes the n that 107 (a) requires. ROLE4 needs this stated before implementing (R5-124).

### R.3 Writer-connectivity, measured (R5-116 re-check)

The probe `$SCRATCH/r8/r8wc.py` reuses the instances and loss model of the §4.4 lossy probe unchanged: same RNG order, delivery probability P, delay of 1 to 3 exchanges, horizon 60, seeds 0 to 1999, three rounds each. It builds the delivery graph up to the agreement exchange, or up to the horizon, as in §4.4. It then evaluates three conditions:
- *literal*, the 69b0db4 wording: every robot with a non-empty own frontier set, or that held a content claim at any exchange up to agreement, reaches every robot;
- *final winners*: the same, but with content claimants restricted to the winners in the agreed state;
- *necessary form*: every robot with a non-empty own set reaches all robots, and for each content task with at least one bid, some bidder of that task reaches all robots.

```
$ cd code; for p in 0.2 0.5; do PYTHONPATH=src .venv/bin/python $SCRATCH/r8/r8wc.py 0 2000 $p; done
P 0.2 d_f 1.5 seeds 0..1999 horizon 60: rounds 6000 agreed 5980
  agreed but not writer-connected (literal): 6 [(310, 0, 2, 1, 1), (738, 0, 3, 2, 1), (752, 0, 2, 1, 1), (1631, 0, 2, 1, 1), (1971, 0, 3, 2, 1), (1971, 1, 3, 2, 2)]
  agreed but not writer-connected (final content winners): 0
  agreed but failing the necessary form: 0
  not agreed: writer-connected (literal) 20  not 0
P 0.2 d_f 4.0 seeds 0..1999 horizon 60: rounds 6000 agreed 5978
  agreed but not writer-connected (literal): 6 [(310, 0, 2, 1, 1), (738, 0, 3, 2, 1), (752, 0, 2, 1, 1), (1631, 0, 2, 1, 1), (1971, 0, 3, 2, 1), (1971, 1, 3, 2, 2)]
  agreed but not writer-connected (final content winners): 0
  agreed but failing the necessary form: 0
  not agreed: writer-connected (literal) 22  not 0
P 0.5 d_f 1.5 seeds 0..1999 horizon 60: rounds 6000 agreed 6000
  agreed but not writer-connected (literal): 3 [(752, 0, 2, 1, 1), (1216, 0, 2, 1, 1), (1631, 0, 2, 1, 1)]
  agreed but not writer-connected (final content winners): 0
  agreed but failing the necessary form: 0
  not agreed: writer-connected (literal) 0  not 0
P 0.5 d_f 4.0 seeds 0..1999 horizon 60: rounds 6000 agreed 6000
  agreed but not writer-connected (literal): 3 [(752, 0, 2, 1, 1), (1216, 0, 2, 1, 1), (1631, 0, 2, 1, 1)]
  agreed but not writer-connected (final content winners): 0
  agreed but failing the necessary form: 0
  not agreed: writer-connected (literal) 0  not 0
```

The tuples are (seed, round, robots, robots with an empty own set, claimants that lost their content claim).

- *Frontier writers: the claim holds.* An own frontier entry carries the round r_o = r and exists only in its originator's table at `set_tasks`. A robot i ≠ o can therefore obtain it only through a chain of round-r deliveries from o, which is a path o ⇝ i in the delivery graph.
- *Content claimants: the literal reading fails.* A robot that claims a content task at `set_tasks` and is later outbid has written an entry, but no other replica needs that entry. In each listed round, at least one such outbid claimant did not reach every robot, and the replicas still agreed: 6 rounds at P = 0.2 and 3 at P = 0.5. In those rounds, writer-connectivity as worded is not necessary for agreement. A protocol failure in a round of this kind would go to (1b), so the "upper bound" sentence for (1a) is still not true in general (R5-122).
- *The necessary form holds in every round measured.* For each content task, the agreed winner w is one of its bidders, and every other replica holds w's entry, which originates only at w. Some bidder therefore reaches all robots. Unlike "final winner", this form can be computed for rounds that did not agree, which is where the (1a)/(1b) split is used.
- *ENG-0 is unaffected.* B3 has no content tasks, and no live robot froze an empty own set (§4.2). There, writer-connected is the same as strongly connected, and the §3 figures stand.

### R.4 Other checks

```
$ sed -n 95,175p docs/handoffs/CL17_M22_CHECK.md | grep -n -i "strong\|ESTABLISHED: R5\|15 of\|already logged\|heartbeat"
16:2. *Agreement is absorbing within an unflagged round* [...] or heartbeat event anywhere in (k_r, k_{r+1}] [...]
37:  - Call the delivery graph *writer-connected* [...] so strong connectivity is not necessary for agreement; writer-connectivity is (R5-116).
42:- *Rounds with a failure event.* A round is flagged if a failure, a "failed" or "recovered" DECIDE, or a heartbeat (rule 7) occurs anywhere in (k_r, k_{r+1}] [...]
72:| R5-115 (Minor) | [...] heartbeat events [...]
73:| R5-116 (Minor) | E replaces strong connectivity by writer-connectivity [...]
75:| R5-118 (Low) | E no longer says the round is already logged. [...]
$ grep -n -i "heartbeat" mathematical_model/FAILURE_RECOVERY.md | head -2
11:Robot i models the inter-arrival times of j's heartbeats [...]
15:[...] The floor σ_min keeps F defined when heartbeats are perfectly periodic in simulation (σ_h = 0). [...]
$ python3 tools/doccheck.py | grep -c "^PASS"
10
```

- *No strong-connectivity residue.* The only remaining mentions of strong connectivity are the sentence explaining why it is not necessary, and the fix table.
- *Heartbeats.* FAILURE_RECOVERY §1 models heartbeats as periodic, with period T_hb (NOTATION). Every round of at least T_hb steps therefore contains a heartbeat. As written, from P5 on, when heartbeats run, the flag in C.2 and E sets on every such round (R5-123).

### R.5 New findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-122 | 2026-12-11 | CL-17 rule 8 amendment re-check (69b0db4) | Minor | E defines a writer as a robot with "a non-empty own frontier set, or a content claim" and calls writer-connectivity necessary for agreement. A content claimant that is later outbid needs to reach no one. On the lossy harness, 6 (P = 0.2) and 3 (P = 0.5) agreeing rounds were not writer-connected in this sense, each with such a claimant (R.3). The (1a) upper-bound sentence is therefore still not true in general. The residue comes from ROLE5's suggested wording in R5-116. ENG-0 B3 is unaffected, because it has no content tasks | ROLE2: in E, define the condition as "every live robot with a non-empty own frontier set reaches every live robot, and for each content task with at least one bid, some live bidder of it reaches every live robot". This form is necessary (R.3), held in every round measured, and can be computed for rounds that did not agree. F and H keep the term | open (ROLE2) |
| R5-123 | 2026-12-11 | CL-17 rule 8 amendment re-check (69b0db4) | Minor | C.2 and E flag a round for "a heartbeat (rule 7)" anywhere in (k_r, k_{r+1}]. Heartbeats are periodic (FAILURE_RECOVERY §1, T_hb), so from P5 on almost every round would be flagged. The C.2 self-check would then never run, and the flagged/unflagged split would be empty. Only a heartbeat that lifts an active rule 7 filter (`on_alive` for an o in the filter set) can break monotonicity. P3 B3 has no heartbeat path (§4.6), so P3 figures are unaffected. The residue comes from ROLE5's wording "heartbeat event" in R5-115 | ROLE2: in C.2, E and G, replace "a heartbeat" by "a heartbeat from an originator o that lifts an active rule 7 filter at some live robot". ROLE4 then logs the flag from the filter-lift event, not from heartbeat receipt | open (ROLE2) |
| R5-124 | 2026-12-11 | CL-17 rule 8 amendment re-check (69b0db4) | Low | E says that flagged rounds are "reported separately". It does not say whether they are also included in the main count (1), in counts (2) to (5), and in the converged-round denominator of the count (3) statistic (F). A flagged round can agree and then stop agreeing (§4.5) | ROLE2: one sentence in E saying whether flagged rounds are excluded from, or included in, the main counts and the count (3) denominator | open (ROLE2) |

### R.6 Board note

As in §6, the dispatching orchestrator instructed ROLE5 to commit this file only. STATE.md, DECISION_LOG, PHASE-STATUS and the findings register are left to ROLE1 and ROLE6. The register rows to carry over are: R5-115 to R5-121 closed, and R5-122 to R5-124 open (ROLE2).
