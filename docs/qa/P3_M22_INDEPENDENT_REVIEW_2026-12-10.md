# P3 Independent Review: M22 Allocation (CBBA) with CL-17 (P3_BRIEFS row 6)

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-10. **Commit reviewed:** `d608e14` (M22 with CL-17, by ROLE2), on top of `a767baa` (M22 first hand-back), reviewed at HEAD `6059d99` and re-run at HEAD `49902bf`. `git diff --stat d608e14 HEAD` over `allocation.py`, the four test files and NOTATION is empty at `49902bf`. SOFTWARE_INTERFACES changed after `6059d99` (IMapProvider 1.1 in §1, §9 and §10), but §8 is byte-identical at `6059d99` and `49902bf`. **Mode:** A (code), with reviewer probes and mutations written from the CL-17 text, not from the implementation.

**Contracts checked against.** CL-17 rules 1 to 9, H-CL17, the no-duplicate-award test and u1 to u12 in [CL17_M22_CHECK](../handoffs/CL17_M22_CHECK.md) §2 at `cc4886e`; DECISION_LOG 75, 85 and 87; the M22 definition of done in [P3_BRIEFS](../../implementation/P3_BRIEFS.md) row 6 and §4; [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §8; the CL-17 row of [NOTATION](../../mathematical_model/NOTATION.md); [FAILURE_RECOVERY](../../mathematical_model/FAILURE_RECOVERY.md) §3 and §4.

The reviewer did not write any of the reviewed code or text. Nothing found here was fixed by the reviewer. Every mutation was applied to a scratch copy exported with `git archive HEAD code`, never to the working tree, and the copy was compared byte for byte with the tree afterwards.

**Overall verdict: PASS.** No Critical or Major finding. Findings: R5-56 Minor, R5-57 Minor, R5-58 Low, R5-59 Low, R5-60 Low.

## 1. Verdicts

| Item | Verdict | Evidence (§4 gives the commands and output) |
|---|---|---|
| Rule 1: common index (o, f); entries carry (r_o, s_o, c_{o,f}, winner, bid); whole table sent; relays forward unchanged | **PASS** | `FrontierKey` is its own class, so it never equals a content id. `Entry` carries `r`, `s`, `c`. `message()` returns every table entry; received entries are stored as received. u3 asserts the relayed entry equals the originator's |
| Rule 2: single writer; merge by (r_o, s_o), never by bid; foreign winners rejected; s_o restarts each round | **PASS** | `on_cbba_message` skips own keys, winners outside {o, none}, other rounds and filtered originators, then keeps the larger `(e.r, e.s)`. `set_tasks` sets `_seq = 0`. Mutations M4 (foreign winner accepted), M7 (max-bid merge) and M8 (own entry accepted from a peer) are killed (§3) |
| Rule 3: gate ‖c_i − c_o‖ ≤ d_f; outbid by a higher bid, or an equal bid with a lower id; release after every merge with s_i incremented, then the bundle phase | **PASS** | `in_gate` uses `<=`; `_outbid` uses `_beats` with the robot id; `on_cbba_message` calls `_release_if_outbid` then `_bundle`; `_set_own` increments `_seq`. M2 (no release), M6 (strict gate), M11 (release without s increment) and M12 (ties ignored) are killed. Reviewer probe P1: 600 random instances with lossy, delayed and reordered delivery, then a lossless tail: count (2) = 0, count (5) = 0, no foreign winner; with M2 applied, count (2) = 368 |
| Rule 4: relayed awards evaluated on the carried centroid | **PASS** | `_outbid` reads `e.c` of the stored peer entry, which is the originator's. u3 |
| Rule 5: round clear; frontier set and bids frozen at `set_tasks`; other-round entries ignored | **PASS** | `set_tasks` rebuilds the table, copies the centroids, swaps in the pending bids and clears the filter. Message and entry round checks. u5, u6, A18 #42 |
| Rule 6: ties to the lower robot id; own-task ties by the frozen list order (sorted by id) | **PASS** | `_beats`; `set_tasks` sorts by `f.id`; `_bundle` keeps the earlier task on equal bids. M5 (tie to the higher id) is killed by u4 and the disconnected-graph test |
| Rule 7, failed originator: delete, then filter on receipt (direct or relayed) until a "recovered" DECIDE, a heartbeat, or k_{r+1} | **PASS**, with R5-56 | `on_failed` deletes o's frontier entries and adds o to `_failed`; receipt skips `k.robot in self._failed`; `on_alive` discards; `set_tasks` clears. M1 (one-shot delete, no filter) and M9, M10 are killed by u9 (a). M3 (filter not lifted at k_{r+1}) survives all 32 tests; probe P2 catches it (R5-56) |
| Rule 7, CommLoss: the started award is kept until k_{r+1}; T_hold does not drop it | **PASS**, with R5-60 | IAllocator has no CommLoss or T_hold input (§8), so nothing can drop the entry before `set_tasks`. u9 (b) shows the award blocks i through ten silent exchanges and is gone at k_{r+1} |
| Rule 8 and rule 9 as stated in the module | **PASS** | The integration harness asserts k_{r+1} − k_r ≥ D_round and logs at the first exchange that changes no replica. The module docstring limits [ESTABLISHED] [Choi2009] to content tasks and puts frontier conflict-freedom and mixed-round convergence under H-CL17 |
| Entry 85 point: u12 (mixed bundle) | **PASS** | The case follows the text step by step: i (0) holds fa, is outbid by robot 2's fb, releases, takes content t from j (1) at 4 against 3; j releases t and takes fj. The test asserts the initial and final awards, count (5) = 0 and count (2) = 0. M2, M7, M11 and M13 (content max-bid merge removed) fail it |
| Entry 85 point: count (5) | **PASS**, with R5-60 | Computed by the harness from the logged awards, not by M22. Non-vacuous: with M13 the harness gives count (5) = 79, 79 and 16 in the three settings. The harness counts surplus holders, the text counts tasks (R5-60) |
| Entry 85 point: rule 7 filter wording | **PASS**, with R5-57 and R5-58 | The filter is stated as a filter on receipt with three lift events and "whichever comes first", which closes R5-52. It covers frontier entries only; a failed originator's content claims have the same relay problem (R5-57). Two wording defects (R5-58) |
| u1 to u12 test what they claim | **PASS**, with R5-56 and R5-60 | Read against the text case by case. u1 and u2 assert exactly one award, which implies "at most one". u7 checks the withdrawn entry's s equals o's. u8 asserts at most one award per conflicting pair and that the outbid robot's s grew. u10 uses `math.nextafter`. u11 checks a rejected foreign winner with a newer s. Every mutation except M3 is killed by at least one u-case |
| Integration counts (1), (2), (4), (5) | **PASS** | Reproduced: d_f = 1.5 m and 4.0 m with D_round = 40: 180 rounds, count (1) = 0, count (2) = 0, count (4) = 29 and 37, count (5) = 0; D_round = 2: 133 not converged, count (2) = 0, count (5) = 0. Matches DECISION_LOG 87. Count (2) is computed from the frozen records with its own distance, not with `in_gate` |
| d_f, D_round, k_r are test inputs, not model values | **PASS** | `D_F = Quantity(1.5, METRES)  # test input`; the integration docstring says d_f, D_round and (k_r) "have no values (class R and calibrated); the values below are test inputs"; W_MAX, D_Q, EPS_B are labelled "Test inputs only". allocation.py has no default for d_f and refuses frontiers without it |
| IF-10 (risk weight passed to `accessibility`) | **PASS** | `analytic_bids` passes `lambda_path`; the test asserts every call received it and the double asserts `DIMENSIONLESS ≥ 0` |
| IF-11 (outgoing operations in §8) | **PASS** | §8 lists `message()`, `winners()`, `on_failed`, `on_alive`, `frontier_conflicts()` with the CL-17 inputs |
| F-20 unit tags | **PASS**, with R5-59 | Bids `REWARD` (refused otherwise), centroids and d_f `METRES`, metrics `COUNT`. `in_gate` does not check the tag of the y components (probe P3, R5-59) |
| No ground truth (E2) | **PASS** | allocation.py imports only `math`, `dataclasses`, `types` and `.units`. The `MapDouble` fails on any attribute outside `get_pose`, `get_frontiers`, `accessibility`, and the test asserts the call set |
| No master robot (hard rule 2) | **PASS** | A replica writes only its own frontier entries and its own content claims; the round starts by the caller's common schedule; no operation sets another robot's state |
| Hypothesis property "random bids, connected graphs ⇒ no duplicate winners" | **PASS** | 300 examples pass, with replica agreement and the CBAA iteration bound. Scoped to content tasks, which agrees with rule 9. M13 fails it |
| Regression A18 #42 | **PASS** | Passes; M13 fails it |
| Full suite; doccheck 10 of 10 | **PASS** | `588 passed, 1 skipped` at `6059d99`; `591 passed, 1 skipped` at `49902bf` (the three added tests belong to M02, ROLE3); doccheck 10 PASS lines after this file was added |

**Overall verdict (repeated): PASS.** No Critical or Major finding. Two Minor (R5-56, R5-57) and three Low (R5-58 to R5-60). None of them makes the P3 acceptance criterion untrue on the code as it stands.

**Can row 6 close?** From the reviewer's side yes, once R5-56 has its test case (one assertion in u9 (a) or a new u9 (c)). R5-57 needs a decision before the M24 brief in P5, not before row 6 closes. The open orchestrator items are unchanged: CL-17 supervisor confirmation, the class R values for D_round, (k_r) and the count (3) tolerance, and M02-1 for the full suite in a `code/`-only export.

## 2. Findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-56 | 2026-12-10 | P3 M22 review | Minor | The k_{r+1} lift of the rule 7 filter is untested. Mutation M3 (`set_tasks` no longer clears `_failed`) passes all 32 M22 tests. Under M3, an originator that recovers without a heartbeat or "recovered" DECIDE reaching i (a multi-hop case) stays filtered in every later round, so its awards never block i and two robots can pursue one frontier. Probe P2 catches it: o's round r + 1 entry is dropped and i takes its conflicting task | ROLE2 adds the case to u9 (a) or as u9 (c): "failed" DECIDE in round r, no `on_alive`, both robots start round r + 1, o's round r + 1 entry is accepted and blocks i. M3 must then fail | Open |
| R5-57 | 2026-12-10 | P3 M22 review | Minor | Rule 7 and `on_failed` cover only o's frontier entries. FAILURE_RECOVERY §4 (Failed, item 3) re-auctions all of a failed robot's tasks via CBBA, but under the [Choi2009] max-bid merge o's content claim (verify, assist, relay) stays in i's table and blocks lower bids until k_{r+1}. A one-shot reset would be undone by a relay, the R5-52 defect for content tasks. No P3 consequence: M24 calls `on_failed` from P5 | ROLE1 decides, before the M24 brief, how a failed originator's content claims are handled within the round. Options: (a) extend the rule 7 filter to content entries whose winner is o (reset to none, ignore on receipt while the filter holds), recorded as a CL because it departs from plain [Choi2009] merging; (b) state that content tasks of a failed robot are re-auctioned only at k_{r+1}, and count the wait in M-TAE (b). ROLE2 implements the choice | Open |
| R5-58 | 2026-12-10 | P3 M22 review | Low | Rule 7 wording. (a) The CL-17 row of DESIGN_DECISIONS says "A failed originator is filtered until it recovers"; rule 7 also lifts the filter at k_{r+1}, whichever comes first. (b) Rule 7 states "its held frontier award is a started task" as a fact, while FAILURE_RECOVERY §4 separates started from unstarted tasks; an award taken in the current round can be unstarted | ROLE1 adds "or until the next round" to the CL-17 row. ROLE2 rewords (b) in CL17_M22_CHECK §2 as a convention with its reason ("is treated as started: the round is frozen and robots act on their current awards, rule 8"). Text only; no code change | Open |
| R5-59 | 2026-12-10 | P3 M22 review | Low | `in_gate` checks the unit tag of the x difference and of d_f, not of the y difference. Probe P3: `in_gate((M(0), R(0)), (M(1), R(0)), M(1.5))` returns `True` with no `UnitError`. Centroids come from `get_frontiers` in `METRES`, so no current caller is affected | ROLE2 checks `dy.unit` as well, and extends `test_u10_gate_refuses_untagged_centroids` with a case where only the y components are mistagged | Open |
| R5-60 | 2026-12-10 | P3 M22 review | Low | Two test texts differ from CL-17. (a) The harness computes count (5) as `len(held_c) − len(set(held_c))`, the surplus holders; the text defines it as the number of content tasks held by two or more robots. Both are 0 together, so the pass criterion is unaffected, but a reported non-zero value differs with three or more holders. (b) u9 (b) in the text says the T_hold event is injected by the test; IAllocator has no T_hold input, and the test lets silent exchanges stand for it, as its docstring says | ROLE2 counts distinct tasks for count (5) (`len({t for t in held_c if held_c.count(t) > 1})`). For (b), ROLE2 or ROLE1 aligns the u9 (b) text with the interface: "no T_hold input exists; silent exchanges stand for T_hold" | Open |

## 3. Mutations

Applied one at a time to `allocation.py` in a scratch copy exported from HEAD, running the four M22 test files (32 tests) from the copy, whose `pyproject.toml` puts the copy's `src` first. The runner restores the file in a `finally` block and prints `restored: True`; `cmp` against the tree confirms it.

| ID | Mutation (from the CL-17 text) | Result | Killed by |
|---|---|---|---|
| M1 | Rule 7 as a one-shot delete: no filter on receipt | 1 failed, 31 passed | u9 (a) |
| M2 | No rule 3 release after a merge | 18 failed, 14 passed | u1, u2, u3, u4, u7, u8, u9 (a), u9 (b), u10, u12, all three integration settings |
| M3 | Rule 7 filter not cleared at k_{r+1} | **32 passed (survives)** | none; probe P2 (R5-56) |
| M4 | Entry naming a foreign winner accepted | 1 failed, 31 passed | u11 |
| M5 | Ties to the higher robot id | 2 failed, 30 passed | u4, disconnected-graph test |
| M6 | Gate strict `<` | 2 failed, 30 passed | u10, u7 |
| M7 | Max-bid merge for frontier entries | 10 failed, 22 passed | u1 (4), u4, u7, u8, u12, integration d_f = 1.5 and 4.0 |
| M8 | Own entry accepted from a peer | 1 failed, 31 passed | u11 |
| M9 | `on_failed` deletes nothing (filter on receipt only) | 1 failed, 31 passed | u9 (a) |
| M10 | Heartbeat does not lift the filter | 1 failed, 31 passed | u9 (a) |
| M11 | Release without incrementing s_i | 10 failed, 22 passed | same set as M7 |
| M12 | Rule 3 ignores ties | 4 failed, 28 passed | u1 (2), u2 (1), u4 |
| M13 | Content merge never overwrites (no [Choi2009] max-bid rule) | 8 failed | Hypothesis property, RL-4, disconnected-graph test, u12, A18 #42, all three integration settings (count (5) = 79, 79, 16) |

The rule 7 target asked for in the brief is M1: replacing the filter with a one-shot delete is caught by u9 (a), whose relay j keeps sending o's entries for three exchanges after i's DECIDE.

## 4. Commands and output

All from `code/` unless stated, items 1 to 3 and 6 re-run at HEAD `49902bf`, on Darwin arm64, Python 3.14.0, Hypothesis 6.170.29, with `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` and `NUMEXPR_NUM_THREADS` set to 1.

1. Scope: `git diff --stat d608e14 HEAD -- code/src/swarmsim/allocation.py code/tests/unit/test_allocation.py code/tests/unit/test_allocation_cl17.py code/tests/integration/test_allocation_cl17_counts.py code/tests/regression/test_a18_42_bid_freezing.py mathematical_model/NOTATION.md` gives no output, exit 0.
2. M22 tests: `.venv/bin/python -m pytest tests/unit/test_allocation.py tests/unit/test_allocation_cl17.py tests/integration/test_allocation_cl17_counts.py tests/regression/test_a18_42_bid_freezing.py -q -s`

   ```
   d_f=1.5 m D_round=40 rounds=180 converged=180 | count(1)=0 count(2)=0 count(4)=29 count(5)=0 | max exchanges to converge=11
   d_f=4.0 m D_round=40 rounds=180 converged=180 | count(1)=0 count(2)=0 count(4)=37 count(5)=0 | max exchanges to converge=11
   d_f=1.5 m D_round=2 rounds=180 converged=47 | count(1)=133 count(2)=0 count(4)=0 count(5)=0 | max exchanges to converge=2
   32 passed in 2.08s
   ```

3. Full suite: `.venv/bin/python -m pytest -q` gives `588 passed, 1 skipped in 65.18s` at `6059d99` and `591 passed, 1 skipped in 71.99s` at `49902bf`. The working tree held another role's uncommitted changes, so the run was repeated on `git archive 49902bf` in the scratchpad: `591 passed, 1 skipped in 73.81s`, and the M22 files `32 passed in 2.09s`. SOFTWARE_INTERFACES §8: the `## 8.` section extracted with `awk` from `git show 6059d99:` and from the tree at `49902bf` has the same MD5, `79b33ced31c6f308652eb5ed0c282ec7`.
4. Mutations M1 to M12 (run at `6059d99`; the module and its tests are unchanged since): a reviewer script in the session scratchpad, run as `.venv/bin/python mut.py <scratch>/code`. Output lines are summarised in §3, for example `== M1 rule7 one-shot delete (no filter on receipt): 1 failed, 31 passed in 1.72s` / `tests/unit/test_allocation_cl17.py::test_u9a_failed_originator_filter`, and `== M3 filter not cleared at k_r+1: 32 passed in 1.76s`, ending `restored: True`. M13 was applied with `sed` on the copy and run with the integration counts: `8 failed, 58 passed in 6.11s` (the 58 include the other regression tests); `cmp` against the tree printed `restored`.
5. Reviewer probes at `6059d99`, written from CL-17 §2 (`PYTHONPATH=src .venv/bin/python probe.py`):

   ```
   module: /Users/aziz/Desktop/swarm/code/src/swarmsim/allocation.py
   P1 runs 600 noconv 0 sum c2 0 sum c5 0 foreign winners 0
   P2 o's round r+1 entry accepted: True | i blocked: True
   P3 in_gate with REWARD y components: True (no UnitError)
   ```

   On the scratch copy with M2: `P1 runs 600 noconv 0 sum c2 368 sum c5 0 foreign winners 0`. With M3: `P2 o's round r+1 entry accepted: False | i blocked: False`.
6. doccheck from the repository root: `python3 tools/doccheck.py` gives 10 PASS lines (§1, last row).
