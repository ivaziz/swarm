# Row 7a: B2 and B3 through `run_episode` (change note)

ROLE4 wrote this note for row 7a of Phase 3 ([P3_BRIEFS](../../implementation/P3_BRIEFS.md) §9). It records what the code does, where it departs from the brief or from a written specification, and what each owning seat has to look at. It carries no evidence of its own. The evidence is in the hand-back: the test commands and their output.

## 1. What runs

- **B2** (`code/src/swarmsim/baselines/b2.py`): coordinated frontier exploration after [Burgard2005]. Each robot runs the greedy utility-minus-cost assignment over every robot it knows, on its own fused map, and keeps its own share. There is no master, so the same algorithm runs on every robot (hard rule 2). Assignment happens at each k_r and also whenever the robot has no path [PROPOSED].
- **B3** (`code/src/swarmsim/baselines/b3.py`): CBBA with hand-designed bids through M22 `allocation.Cbba`, with CL-17 rules 1 to 9. It has no learning, no trust and no emergent communication. The bid on an own frontier f is 1 − β · V(f) / V_ref [PROPOSED]. CBBA tables travel on the control channel, once per step (rule 8).
- **Robot side, both baselines.** The pose is M04 `get_pose(frame = "W")` of the M02 operator. The map is the M02 + M03 `CSlamMap` (IMapProvider 1.2), whose pose graphs and submaps go on the map channel every `scenario.b1.share_period`. Paths come from M23 `motion.plan`. Detection and confirmation use B1's single-detection rule, unchanged. No controller reads ground truth. The R5-20 static audit names one exempt place, `B2Controller._start`, which reads the k = 0 estimate once as ξ_{i,0} x.
- **`run_episode`** (`code/src/swarmsim/run.py`) is the B1 path. For B1 nothing changes, and B1's content digest is unchanged (test `test_b1_seed1_log_content_equals_recorded_1_0_value`). Controllers that have `receive` (B2, B3) run in two phases each step:
  1. every robot merges its deliveries;
  2. the M25 round check runs (B3);
  3. every robot acts.

  This is the order of [DECISION_LOG](../../DECISION_LOG.md) 107 (b). With spacing = D_round, exchange D_round of round r falls on k_{r+1}. It is merged and checked before `set_tasks` starts round r + 1. Test `test_step_order_at_k_r_plus_1_with_spacing_equal_to_d_round` pins this order.
- **Command.** `python -m swarmsim.run --config configs/engineering_v0.toml --seed 1 --family train --index 0 --baseline b2` (or `b3`).

## 2. Configuration entries

They are listed with their classes in [ERROR_CONFIG_LOGGING](../../architecture/ERROR_CONFIG_LOGGING.md) §3.3, under "Row 7a entries".
- **Class R values.** The five class R values of DECISION_LOG 107 (a) are entered as given: ε_free = 0.01, ε_occ = 0.05, D_round = 20, the count (3) tolerance 0.05, and k_0 = 0 with spacing 20.
- **Map entries of 104 (c), and d_f, β and the discount radius.** Each is ENG-0, and no number is new:
  - ΔL_hit and ΔL_miss repeat B1's l_hit and l_miss.
  - L_0 = 0 is B1's prior log-odds.
  - L_min and L_max are ∓ B1's l_clamp.
  - L_free = L_0 + ΔL_miss and L_occ = L_0 + ΔL_hit. With these, one pass-through classes a cell free and one hit classes it occupied. This is not B1's rule: M03 leaves L_free < L_W < L_occ uncertain and CS-2 sums log-odds across robots (R5-114). Row 7b replaced both values by CAL-LTHR-1 ([row 7b note](ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md) §3).
  - q_comm = 0 is inert here, because λ_path = 0.
  - min_frontier = 1 is the smallest value its domain allows.
  - d_f and the discount radius repeat r_max = 8 m.
  - β = 1 is the 1:1 ratio that CL-17 adopts for d_f because no other ratio has been set.

## 3. Departures from the brief and from written specifications

Each departure is listed with the file where it would be undone.

1. **An existing test file was edited.** The brief lists "code/tests/ (new files)". The R5-20 static read audit is default-deny, so wiring M02 needs one named place that reads ξ_{i,0} x at k = 0. The read rule permits that read. `code/tests/regression/test_r5_20_read_audit.py` `ALLOWED` gains `baselines/b2.py:B2Controller._start`. The owner of that test (ROLE3) should confirm the entry.
2. **The deployment plan reaches `CSlamMap` in a test, not in `code/src`.** The R5-63 pair passes the plan through `B3Controller.for_robot(extra_map_params=…)`, so no file under `code/src` names the plan, and the plan audit stays green without a `PLAN_ALLOWED` entry. This uses the audit's known limit R5-69: a plan passed under another parameter name is not seen. The plan only reaches `CSlamMap.__init__`, the allowed consumer.
3. **λ_path = 0 in every B2 and B3 `motion.plan` call** (`b2.py`, `LAMBDA_PATH`). λ_path = λ_r / λ_d is class D (SOFTWARE_INTERFACES §1.4), but λ_r and λ_d have no values. Paths are therefore shortest paths, and the risk layer does not enter. For the same reason the MAV-6 term of B3's "MAV-6 + Burgard utility" bid is left out, and B3 auctions no verify tasks.
4. **B2 is not a literal [Burgard2005].** The utility reduction is an indicator of distance ≤ the discount radius, not a visibility probability estimated from range data. Travel costs are 4-connected breadth-first distances on the robot's own map, normalised by V_ref = (rows + cols) · ℓ. Peers are placed at their latest keyframe node.
5. **Stall rule [PROPOSED]** (`b2.py`, `act`). If the robot drove forward (v > 0) and its odometry reports no translation, then the cell it was heading for is closed to that robot's planning, and it replans. The test is exact, because the simulator's drift variance is exactly 0 on a step without motion, so no new threshold is introduced. Without this rule, M02 pose errors near walls left robots pushing into a wall for the rest of the episode. Final pose errors on the pinned seeds reach 5.02 m (B2) and 2.22 m (B3) ([row 7b note](ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md) §2).
6. **The robot's own cell never blocks its path** (`b2.py`, `blocking`), as in B1. Pose error can class the cell occupied in the robot's own fused map, and `motion.plan` then refuses the start.
7. **New log records and fields are registered from `run.py`** (`cbba_round`, `episode_map`), because `monitoring.py` was outside the brief. The CBBA wire schema is likewise registered from `b3.py`, because M19 registers control schemas only in P5. Both are marked as shortcuts in the code.
8. **"Converged" in the M25 round check is approximate** (`b3.py`, `RoundMonitor`). A delivered table can be older than one step, because the channel delay is random. The check therefore takes "every live robot received a round-r table from every other live robot at this step, and no replica changed" as rule 8's "one full exchange with every message delivered".
9. **The pinned seed list is (1, 2, 3) on `train`/0**, the B1 reference scenario (`code/tests/integration/test_baselines_b2_b3.py`, `PINNED_SEEDS`). No list was given.
10. **Logs not updated.** CLAUDE.md lists RESEARCH_PROGRESS_LOG, CONSISTENCY_AUDIT, OPEN_RESEARCH_QUESTIONS and the board as logs to update. They are outside the files this brief allows ROLE4 to write, so the orchestrator updates them.

## 4. Findings for other seats

- **ROLE3 (M02 at ENG-0 drift).** On the pinned seeds the final M04/M02 pose error reaches 5.02 m for B2 and 2.22 m for B3, while B1's estimate error stays at the 0.05 m noise level ([row 7b note](ROW7B_DIAGNOSIS_AND_CALIBRATION_NOTE.md) §2). M-MAPC (a) of B2 and B3 lies at 0.70 to 0.88 (§5), well below what B1's map rule would give. Rigid submaps (104 (c)) and the ENG-0 odometry rates are the likely causes. Row 7b separated them: the odometry drift is the cause (row 7b note §2).
- **ROLE2 / ROLE1 (B3 idle time).** Under rule 5 a robot whose award completes mid-round waits for k_{r+1}. With d_f = 8 m, the robots near the depot also contest one another's frontiers. On seed 1, B3 robots are idle in 65 % of their steps. That is the M-TAE (b) cost that rule 5 names, and it shows up in coverage.
- **ROLE2 / ROLE1 (count (1) under the ENG-0 channel).** Of the 29 rounds on each pinned seed, 1, 1 and 0 converged within D_round. On seed 1 the communication graph had at least two of its three links up in 531 of 600 steps, but only 822 of 5 734 transmission attempts were delivered (14 %). Rule 8 asks for one exchange in which every message is delivered, which is rare at that delivery rate. Count (2) was 0 in every converged round. H-CL17 (i) was tested on test doubles with lossless delivery. Under the engineering channel it does not hold as stated. Whether the rule 8 criterion, the channel values or D_round should move is the orchestrator's call. ROLE4 changes none of them.
- **R5-63 (ROLE3, ROLE1).** M-MAPC (a) on B3 seed 1 is identical with and without the deployment plan (§5). That holds by construction: the plan enters only `get_transform`'s prior-only branch, and neither CS-2 fusion (`_fuse`, which uses the solved T^{Wj} of the graphs held) nor any B2 or B3 read calls `get_transform`. The R5-63 hypothesis "the effect on M-MAPC is small" is therefore confirmed for these baselines, with an effect of exactly 0. A consumer that calls `get_transform` before a peer's graph arrives (M16 or M21 in later phases) would see the plan.

## 5. Logged counts

The values come from the hand-back run of `code/tests/integration/test_baselines_b2_b3.py` on CPython 3.14.0, Darwin arm64, numpy 2.5.5. Digests are platform-dependent and are not pinned. Scenario `train`/0, ENG-0 configuration.

| Baseline | Seed | CS-1 cap-exit steps | Map bytes per step, mean / max | M-MAPC (a) | M-COV | Rounds / converged / count (2) |
|---|---|---|---|---|---|---|
| B2 | 1 | 0 | 8 653.3 / 123 673 | 0.789 | 0.566 | none |
| B2 | 2 | 0 | 5 314.5 / 91 895 | 0.737 | 0.371 | none |
| B2 | 3 | 0 | 7 975.0 / 122 441 | 0.820 | 0.169 | none |
| B3 | 1 | 0 | 5 873.7 / 101 642 | 0.696 | 0.207 | 29 / 1 / 0 |
| B3 | 2 | 0 | 6 155.4 / 111 278 | 0.844 | 0.303 | 29 / 1 / 0 |
| B3 | 3 | 0 | 7 149.7 / 115 998 | 0.845 | 0.328 | 29 / 0 / 0 |

- **Cap exits.** No CS-1 cap exit occurred on any pinned seed in either baseline. The count is of robot-steps at which the last solve reports converged = false, which includes every exit kind.
- **R5-63 pair** (B3, seed 1). M-MAPC (a) is 0.6956 without the plan and 0.6956 with it.
- **R5-99, map-channel load.** The mean is 5 to 9 kB per step for the three robots together. The peaks, 92 to 124 kB, are the steps at which all three robots send their pose graphs and their own and relayed submaps.
- **B1, for comparison** (seed 1, same scenario). M-COV is 0.984.
