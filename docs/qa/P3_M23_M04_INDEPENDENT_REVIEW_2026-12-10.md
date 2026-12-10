# P3 Independent Review: M23 Motion Planner, M04 Anchoring and CL-18 (P3_BRIEFS rows 4 and 5, R5-45)

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-10. **Commits reviewed:** `29732bd` (M23, by ROLE3) and `2d91225` (M04 tests, gap table and the CL-18 text, by ROLE3), reviewed at HEAD `de912ad`.

**Contracts checked against.** [P3_BRIEFS](../../implementation/P3_BRIEFS.md) §6 and §7; [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §1.1 ("Risk layer and path risk", "Planner"), §1.3 (`accessibility`, `derive_position`) and §1.4 (d_nar row and CL-18); the TEST_PLAN CS-3 row ([TEST_PLAN](../../implementation/TEST_PLAN.md)); the [D-8 change note](../handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) §10; DECISION_LOG 48 and 99; the R5-45 row of the [findings register](FINDINGS_REGISTER.md).

The reviewer did not write any of the reviewed code or text. Nothing found here was fixed by the reviewer. Every mutation was applied to a scratch copy of `code/` in the session scratch directory, never to the working tree; afterwards `diff -r -q` of the copy's `src/` against the tree was empty and `git status` showed no tracked change.

**Overall verdict: FAIL.** One Major finding, R5-86, against the CL-18 restoring rule. M23 and M04 each pass. Findings: R5-80 Minor, R5-81 Minor, R5-82 Low, R5-83 Low, R5-84 Low, R5-85 Low, R5-86 Major, R5-87 Low.

**Smallest unblock.** ROLE3 rewrites the one-sentence P11 restoring rule of CL-18, in §1.4 and in change note §10.3, and aligns the tail of the §1.4 d_nar row with it (R5-86). ROLE5 then re-checks that sentence only. Scope, reason and the [0, 2 d(P)] bound pass as written.

## 1. Verdicts

| Item | Verdict | Evidence (§4 gives the commands and output) |
|---|---|---|
| **1. M23 motion planner (`29732bd`)** | **PASS**, with R5-80 to R5-83 | |
| 4-connected moves; every non-occupied cell traversable | PASS | `_MOVES` holds the four axis moves; `nbrs` filters bounds and `occ` only |
| Move into c′ costs ℓ (1 + λ_path ρ(c′)); compared as N(P) + λ_path R(P) | PASS | `cost(c) = 1 + lam * rho[c]` in units of ℓ, with `lam = Fraction(λ_path)`, so the comparison is exact for the given float λ_path. Brute force agrees on 4000 reviewer grids (§4.3). The property is not pinned by a test: a float-cost mutant survives (R5-81) |
| A* with the Manhattan heuristic | PASS, with R5-82, R5-83 | Backward A* from the goal with h = Manhattan distance to the start; costs are at least 1 per move, so h is consistent. The early stop at f > C* keeps every cell with f ≤ C*, which contains every cell of every minimum-cost path. §1.1 describes a forward search (R5-83) |
| Canonical, lexicographically smallest minimum-cost path, from a backward cost-to-go search | PASS | The forward walk takes the smallest neighbour n with `cost(n) + D(n) == D(c)` among settled cells. Positive move costs make every minimum-cost path simple and end once at the goal, so the greedy choice yields the lexicographic minimum. Brute force agrees on 4000 grids; the neighbour-order permutation test passes |
| Boundary point to the lower index | PASS, with R5-80 | `ceil(p/ℓ) − 1` gives the lower index whenever the float ratio p/ℓ is an exact integer at the boundary, which holds for every dyadic ℓ (ENG-0 uses ℓ = 1.0). For non-dyadic ℓ the result depends on the rounding of p/ℓ: 0.3 with ℓ = 0.1 gives index 2 (lower, because 0.3/0.1 = 2.9999999999999996), but 3 × 0.1 = 0.30000000000000004 gives index 3, 2.1 with ℓ = 0.3 gives 7, and a point on the outer edge either is refused or raises `IndexError` (R5-80) |
| a = b gives length 0 and risk 0 | PASS | `test_same_cell_and_boundary_lower_index` |
| Outputs and F-20 units; risk(P) ∈ [0, 3 d(P)]; components sum to risk(P) | PASS | `PlanResult` fields are `METRES`; λ_path is checked `DIMENSIONLESS`, ℓ `METRES`; the brute-force test asserts the bounds and the sum. Mutant M5 (start cell counted) is killed |
| Required tests present (brute force, permutation, admissible heuristic, unreachable, occupied endpoint, bounds, unit tags) | PASS, with R5-82 | All present and green. The admissibility test cannot fail (R5-82) |
| R5-20 read audit stays green; no M03 dependency | PASS | `motion.py` imports only `numpy`, `fractions`, `heapq`, `math` and `.units`; the full suite, which contains `tests/regression/test_r5_20_read_audit.py`, passes |
| **2. M04 (`2d91225`)** | **PASS**, with R5-84, R5-85 | |
| Gap table covers every CS-3 test row and every M04 duty, with test names or "missing" (§7 (a)) | PASS | The table lists the CS-3 formula, the node-unknown precondition, both TEST_PLAN relations, O(updated nodes), the P3 acceptance, own pose, battery and health, ΔE, ev_2, the M16 status record and the extended filters. Every cited test exists (§4.4) |
| Missing items implemented and tested (§7 (b)) | PASS | Both TEST_PLAN CS-3 relations were missing and are now tests. The M16 status record stays missing, which is correct: M16 and the heartbeat payload are P5 and outside the brief's files |
| The two new CS-3 tests fail on a broken `derive_position` | PASS, with R5-84 | Six reviewer mutants (§4.2): D1 (offset not rotated) fails both new tests. D2 and D6 (Σ_rel left unrotated) survive them because the test Σ_rel is isotropic (R5-84). D3, D4 and D5 are equivariant faults that no metamorphic relation can see; the existing oracle and SCN-11 tests kill all six |
| E2 and R5-20 claims for ΔE and ev_2 | PASS, with R5-85 | `robot.estimate` copies `battery`, `alive`, `mobile`, `range_ok`, `camera_ok` from the state; `FLAGS` in the static audit allows exactly those; no robot-side reader of ΔE or ev_2 exists yet (M06 is P4, M11 is P5). The cited approval for the noise-free values is not what the cited row says (R5-85) |
| **3. CL-18 (R5-45)** | **FAIL**, R5-86 Major; R5-87 Low | |
| Scope P3 to P10, ending at the first P11 run | PASS | COLLABORATIVE_SLAM §9 puts Phases 1 to 10 on the emulator; the risk layer first exists in P3 |
| Reason: a point robot has no footprint | PASS, with R5-87 | The mover is a point that refuses occupied cells and diagonal gaps (DECISION_LOG 48, confirmed). The reason does not address pose error near walls (R5-87) |
| r(c) ≡ 0 under d_nar = 0 | PASS | r(c) = 1 needs a centre distance strictly below d_nar, which is impossible for d_nar = 0 |
| risk(P) ∈ [0, 2 d(P)] under the clarification | PASS | With r ≡ 0, risk(P) = Σ ℓ u + Σ ℓ l, each in [0, d(P)] |
| P11 restoring rule d_nar = r_fp + d_infl | **FAIL** | Counts the footprint twice and disagrees with the §1.4 row (R5-86) |
| Tag and numbering | PASS | [PROPOSED]; CL-17 is the highest recorded number, so CL-18 is the next free one |

## 2. Findings

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-80 | 2026-12-10 | P3 M23 review | Minor | `motion._index` decides the cell from the float `ceil(p/ℓ) − 1` and the bound `p ≤ n·ℓ`, so for a non-dyadic ℓ the lower-index rule holds only up to the rounding of p/ℓ, and on the outer edge `plan` can raise `IndexError` instead of returning a result: 7 columns, ℓ = 0.3, endpoint x = 2.1 raises `IndexError: index 7 is out of bounds`, and 6 columns with x = 1.8 return reachable = false for a point on the grid edge. Interior examples: x = 3 × 0.1 (0.30000000000000004) with ℓ = 0.1 gives index 3, x = 2.1 with ℓ = 0.3 gives 7. Not reachable at ENG-0 (ℓ = 1.0, exact) | ROLE3: never return index n (clamp to n − 1 after the inside test, or compute the index and the inside test from the exact ratio `Fraction(p) / Fraction(ℓ)`), and add a test with ℓ = 0.3, 7 columns, x = 2.1. ROLE1: §1.1 "Endpoints" to say how a boundary is decided in floating point, so that the M03 CS-2 resampling uses the same rule | open |
| R5-81 | 2026-12-10 | P3 M23 review | Minor | The exact-cost comparison and the f > C* stop are not pinned by any test: mutant M3 (`lam` as `float` instead of `Fraction`) and mutant M2 (stop at f ≥ C*) pass `test_motion.py` on 15 runs, 8 of them with fixed Hypothesis seeds 1 to 8. A reviewer probe on 4000 random grids finds one wrong path for each | ROLE3: add the two counterexamples of §4.3 as `@example` cases of `test_matches_brute_force_and_risk_bounds` and show both mutants fail | open |
| R5-82 | 2026-12-10 | P3 M23 review | Low | `test_heuristic_admissible` asserts ℓ · Manhattan(c, g) ≤ d(P) + λ_path risk(P) on the returned path, which holds for every 4-connected path, so it cannot fail and does not read the planner's heuristic. Mutant M1 (3 × Manhattan) is killed only by the brute-force test | ROLE3: test the heuristic itself, for example h(c) ≤ the brute-force cost from c for every free cell, or drop the test and name the brute-force test as the admissibility evidence | open |
| R5-83 | 2026-12-10 | P3 M23 review | Low | §1.1 "Search and heuristic" specifies h(c) = ℓ · Manhattan distance to the goal cell (a forward A*); `motion.py` runs a backward A* with h to the start cell and stops at f > C*. The brief asked for any §1.1 wording in an M23 change note, and none is in the repository. The module docstring also cites `UrbanMap.to_cell` for the cell convention, whose `floor` puts a boundary point in the upper cell | ROLE3: an M23 change note with §1.1 wording for the backward search and its stop rule, and a docstring line that only the (row, column) order follows `to_cell`. ROLE1 places the wording when the M04 lane releases §1 | open |
| R5-84 | 2026-12-10 | P3 M04 review | Low | The covariance check of `test_cs3_global_rigid_transform_moves_all_positions_identically` cannot detect a Σ_rel that is not rotated into F_W, because the test anchors use Σ_rel = 0.01 I, which every rotation leaves unchanged. Mutants D2 and D6 pass both new tests; only `test_derive_position_rotates_sigma_rel_into_world` kills them. Change note §10.1 says relation 2 is met "for the covariance R(G) Σ R(G)ᵀ" | ROLE3: give the anchors of `test_m04_cs3.py` an anisotropic Σ_rel and show D2 fails relation 2 | open |
| R5-85 | 2026-12-10 | P3 M04 review | Low | Change note §10.1 tags exact battery and flags as "[APPROVED: MODULE_IMPLEMENTATION_PLAN row M04, "GT + noise"]", but that row says ground truth plus noise; that the battery and flags carry no noise is the P1 implementation (`robot.estimate`), not what the row states | ROLE3: tag the noise-free battery and flags [PROPOSED] as the P1 implementation choice, or cite the record that approved it | open |
| R5-86 | 2026-12-10 | P3 CL-18 review | Major | The CL-18 restoring rule d_nar = r_fp + d_infl counts the footprint twice. Nav2 defines `inflation_radius` as the "radius to inflate costmap around lethal obstacles", measured from the obstacle to the robot centre, and places the lethal inscribed (footprint) band inside it, so d_infl already contains r_fp. The §1.4 d_nar row says "footprint radius plus the Nav2 inflation margin", a different quantity, so §1.4 states two rules. The Nav2 tuning guide also recommends a large inflation radius for a smooth potential over the whole map, so d_infl is a planner tuning value and r(c) = 1 would cover most corridors | ROLE3: one rule, measured once from the obstacle, and the same words in the §1.4 row, CL-18 and change note §10.3. Either d_nar = r_fp + d_m, with d_m a clearance margin that has its own estimation method, or d_nar = d_infl alone, with a reason why the platform's tuning value is a narrow-passage threshold. No number. ROLE1: define the symbols in NOTATION and, if the Nav2 page is cited, add it to REFERENCES with a status. ROLE5 re-checks the sentence | open |
| R5-87 | 2026-12-10 | P3 CL-18 review | Low | The CL-18 reason covers the footprint only. From P3 the robot plans from its estimated pose, which drifts, so a path along a wall can hit it through pose error even for a point robot. The text does not say whether that risk is out of the narrow-passage term or carried elsewhere | ROLE3: one sentence saying where pose-error risk near obstacles sits in P3 to P10 (the mover's collision path, u(c), or [OPEN]) | open |

## 3. Review of item 3: what the clarification gets right

The scope, the reason and the consequence for calibration are correct and match R5-45. d_nar = 0 makes r(c) ≡ 0 because the narrow-passage test is a strict inequality. The bound risk(P) ∈ [0, 2 d(P)] follows. Repeating the λ_path order from step 3 at P11 is correct: λ_path = λ_r / λ_d does not depend on d_nar, while risk_max and w_0 do. Only the definition of d_nar at P11 is wrong (R5-86). Under DECISION_LOG 99 (c) this review is the gate for recording CL-18. Because of R5-86 it does not open that gate yet.

Nav2 evidence for R5-86 (documentation, fetched 2026-12-10): the inflation layer page, https://docs.nav2.org/rolling/configuration_and_development/configuration_guide/core_servers/costmap_2d/costmap_plugins/inflation/, gives `inflation_radius`: "Radius to inflate costmap around lethal obstacles", and says the layer "places a lethal cost around obstacles within the robot's fully inscribed radius". The tuning guide, https://docs.nav2.org/rolling/configuration_and_development/tuning_guide/, recommends increasing the inflation radius "to adequately produce a smooth potential across the entire map".

## 4. Commands and output

All commands were run on macOS with `code/.venv` (Python 3.14.0, arm64).

### 4.1 Suites

```
$ cd code && .venv/bin/python -m pytest -q tests/unit/test_motion.py tests/unit/test_m04_cs3.py tests/unit/test_cslam_anchoring.py
12 passed in 1.86s
$ cd code && .venv/bin/python -m pytest -q
623 passed, 1 skipped in 74.66s (0:01:14)
$ python3 tools/doccheck.py      # before the review files were added
files=135 reference_keys=67 labels_defined=83 catalogue_labels=83
PASS  broken_link: 0   (all ten checks PASS)
```

### 4.2 Mutants

A scratch copy of `code/` was mutated one change at a time; `PYTHONPATH` pointed at the copy's `src/`. The `derive_position` mutants were run against `test_m04_cs3.py` alone, then against `test_cslam_anchoring.py`, `test_cslam_oracles.py` and `test_cslam.py`.

| Mutant | Change | `test_m04_cs3.py` | existing cslam tests |
|---|---|---|---|
| D1 | offset added without rotation, q = y + o | 2 failed | 2 failed, 26 passed |
| D2 | Σ_rel not rotated into F_W | 2 passed | 1 failed (`test_derive_position_rotates_sigma_rel_into_world`) |
| D3 | every anchor read on node 0 | 2 passed | 2 failed, 26 passed |
| D4 | node covariance term dropped | 2 passed | 1 failed, 27 passed |
| D5 | offset negated | 2 passed | 2 failed, 26 passed |
| D6 | whole covariance left unrotated, s = Σ_node + Σ_rel | 2 passed | 1 failed (`test_derive_position_rotates_sigma_rel_into_world`) |

D3, D4 and D5 commute with every rigid transform and with a rigid chain, so a metamorphic relation cannot see them; they are not findings against the new tests. D2 and D6 would be visible with an anisotropic Σ_rel (R5-84).

| Mutant | Change in `motion.py` | `test_motion.py` |
|---|---|---|
| M1 | heuristic 3 × Manhattan (inadmissible) | 1 failed (`test_matches_brute_force_and_risk_bounds`) |
| M2 | early stop at f ≥ C* | 8 passed, on 7 unseeded runs and Hypothesis seeds 1 to 8 (R5-81) |
| M3 | λ_path as `float`, not `Fraction` | 8 passed, on the same 15 runs (R5-81) |
| M4 | boundary to the upper index, `floor` | 1 failed (`test_same_cell_and_boundary_lower_index`) |
| M5 | risk and length count the start cell | 2 failed |

The first run of M2 and M3 reported "1 failed": it replayed a Hypothesis database example saved by the preceding M1 run. With a fresh database neither mutant fails.

### 4.3 Probes

Exact brute force (`brute` of `test_motion.py`) against the planner on 4000 random grids of at most 4 × 4, λ_path in {0, 0.1, 0.2, 0.3, 1/3, 0.5, 0.7, 1}, ℓ = 0.5:

```
orig: 4000 grids, wrong 0, exceptions 0
M2 f >= best: 4000 grids, wrong 1, first: start (0, 0), goal (3, 0), λ_path 1.0,
  occupied [[0,0,0],[0,0,1],[0,0,0],[0,0,1]], ρ [[2,0,2],[2,0,2],[2,1,2],[3,1,2]],
  got [(0,0),(1,0),(2,0),(3,0)], expected [(0,0),(0,1),(1,1),(2,1),(3,1),(3,0)]
M3 float cost: 4000 grids, wrong 1, first: start (0, 0), goal (3, 3), λ_path 1/3 (float),
  occupied [[0,0,0,0],[1,0,0,0],[0,0,0,0],[1,1,0,0]], ρ [[2,3,2,1],[1,1,2,1],[3,2,1,0],[1,1,2,1]],
  got [(0,0),(0,1),(1,1),(1,2),(1,3),(2,3),(3,3)], expected [(0,0),(0,1),(0,2),(0,3),(1,3),(2,3),(3,3)]
```

Boundary rule, k = 1 to 1999, index ≠ k − 1 for the point k·ℓ:

```
ell=0.1: typed decimal k*ell not lower: 0/1999; float product k*ell not lower: 200/1999
ell=0.2: typed decimal k*ell not lower: 0/1999; float product k*ell not lower: 200/1999
ell=0.3: typed decimal k*ell not lower: 524/1999; float product k*ell not lower: 129/1999
ell=0.7: typed decimal k*ell not lower: 790/1999; float product k*ell not lower: 117/1999
ell=0.25: 0/1999 and 0/1999;  ell=0.5: 0/1999 and 0/1999
p=0.3,l=0.1 -> 2 ; p=3*0.1 = 0.30000000000000004 -> 3 ; p=2.1,l=0.3 -> 7  (2.1/0.3 = 7.000000000000001 )
outer edge -> index n (out of grid): 55 [(0.3, 7, 2.1, 7), (0.3, 14, 4.2, 14), ...]
outer edge -> None (rejected): 362 [(0.3, 3, 0.9, None), (0.3, 6, 1.8, None), ...]
plan(1 x 7 grid, ℓ = 0.3, b = (2.1, 0.15)) -> IndexError index 7 is out of bounds for axis 1 with size 7
plan(1 x 6 grid, ℓ = 0.3, b = (1.8, 0.15)) -> reachable False
```

`configs/engineering_v0.toml` sets `scenario.map.cell_size` to 1.0, so none of these cases arises at ENG-0. A 60 × 60 grid with 20 % occupancy plans in 0.052 s.

### 4.4 Gap-table references

Every test the gap table names exists: `test_derive_position_rotates_sigma_rel_into_world` and `test_get_pose_covariances_match_numeric_propagation` in `test_cslam_oracles.py`; `test_scn11_scripted_closure_moves_derived_positions_consistently` (parts (a) to (d) marked in the code) and `test_anchor_on_a_node_not_yet_received_is_node_unknown` in `test_cslam_anchoring.py`; `test_graph_updates_lists_exactly_the_moved_nodes` and `test_get_pose_world_frame_and_covariance_follow_section_1_3` in `test_cslam.py`; `test_command_limits_and_energy_formula` and `test_battery_death_and_failure_modes` in `test_robot.py`. `test_r5_20_read_audit.py` is in `tests/regression/`, and its `FLAGS` set is {battery, alive, mobile, range_ok, camera_ok}.
