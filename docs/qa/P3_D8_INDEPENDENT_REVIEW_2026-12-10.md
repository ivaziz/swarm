# P3 Independent Review: D-8 Freeze of IMapProvider 1.0 and CL-16

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-10. **Commit reviewed:** `2d60874` (ROLE3: [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §1 and §10, and the [D-8 change note](../handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md)), as recorded at `d5e0bb5` (DECISION_LOG 71 and 72). **Mode:** B (design audit), with reviewer checks run against the M05 code.

**Contracts checked against.** [COLLABORATIVE_SLAM](../../mathematical_model/COLLABORATIVE_SLAM.md) CS-1, CS-2, CS-3 and §9; D15 and CL-16 in [DESIGN_DECISIONS](../../DESIGN_DECISIONS.md); `code/src/swarmsim/core/` (M05: `StubMap`, the operator form, ξ, `SF3_ORDER`, the II-1 hash); `code/src/swarmsim/simulator.py` (ISimulator 1.0, E2); `code/src/swarmsim/units.py` (F-20 tags); [ROS2_INTERFACE_CONTRACTS](../../implementation/ROS2_INTERFACE_CONTRACTS.md) §7.1; the D-8 brief in [P3_BRIEFS](../../implementation/P3_BRIEFS.md) §2; the M02, M03, M04, M22 and M23 rows of [MODULE_SPECIFICATIONS](../../architecture/MODULE_SPECIFICATIONS.md); [TASK_ALLOCATION](../../algorithm/TASK_ALLOCATION.md); REINFORCEMENT_LEARNING §3; CONTEXTUAL_BANDITS.

The reviewer did not write any of the reviewed text. Nothing found here was fixed by the reviewer.

## 1. Verdicts on the D-8 definition of done

| D-8 item (P3_BRIEFS §2) | Verdict | Evidence |
|---|---|---|
| §1 is headed "IMapProvider 1.0" and gives, for every operation, inputs, outputs with unit tags, pre-conditions and post-conditions | **FAIL** | Every one of the nine rows has all four columns, and every tag exists in `units.py` (`METRES**2` is a valid `Unit` power). The content is not complete: three post-conditions cannot be implemented or tested as written (R5-16 classification of free, occupied and unobserved cells; R5-18 `graph_updates`; R5-19 `accessibility`), and one is false as stated (R5-17 frontier ids) |
| §10 records IMapProvider 1.0 and ISimulator 1.0 and the rule for a breaking change | **PASS**, with R5-28 | §10 table and the MAJOR / MINOR rule are present. `ISIMULATOR_VERSION = "1.0"` is in `simulator.py`. `IMAPPROVIDER_VERSION` is not yet in `code/` (`grep -rn IMAPPROVIDER_VERSION code/`: no output, exit 1), as expected before M02 |
| The change note lists every difference from the earlier §1 table, from `StubMap` and from ISimulator 1.0, each with its reason | **PASS**, with R5-28 | Each of A1–A19, S1–S8 and I1–I5 was checked against the removed lines of `git show 2d60874`, against `stubs.py` and against `simulator.py`. Every listed difference is correct. Small omissions are R5-28. The I-list misses one consequence for ISimulator 1.1 (R5-20) |
| No number is invented; unknown parameters get a calibration method | **PASS**, with R5-16 and R5-21 | A scan of every numeral in §1 lines 5–54 finds only section numbers, module ids, versions, the bounds 0 and 1, matrix sizes and the exponent 2. No parameter value is fixed. Some parameters the operations need are not listed at all (R5-16, R5-21): that is an omission, not an invented number |
| doccheck 10 of 10 | **PASS** | `python3 tools/doccheck.py` at `d5e0bb5`: 10 PASS lines, exit 0 (§7) |

**Overall verdict: FAIL.** The freeze is well structured and its reasoning is mostly sound, but five Major findings (R5-16 to R5-20) leave post-conditions that M02, M03, M04, M22 and M23 cannot implement without guessing. No module implements IMapProvider yet, so the correction is cheap now. Two of the fixes are breaking under §10 (R5-17 weakens a post-condition, R5-18 changes an output type), so they belong in a revised freeze before the M02 brief, not in a later 1.x.

**Can D-8 stay closed?** Not as recorded in DECISION_LOG 71. The smallest step that unblocks it: ROLE3 revises §1 for R5-16 to R5-19, and ROLE1 decides R5-20 inside ISimulator 1.1 (row 1a, in flight). The Minor and Low findings do not block. Row 1a and the abstract CBBA core of M22 (row 6) do not depend on these findings and can continue.

## 2. Answers to the review questions

**Is every operation complete?** Formally yes: all nine rows have inputs, tagged outputs, pre-conditions and post-conditions. In substance no, see R5-16 to R5-19, R5-21 to R5-23 and R5-26.

**Is any number invented?** No (§1, row 4).

**Is any of D1–D29 reopened?** No. D15 [APPROVED] specifies "ground-truth-noised odometry + occupancy fusion behind an `ISLAMProvider`-style interface", and §1 with CL-16 realises that. CS-1, CS-2 and CS-3 are used unchanged. The equation in `derive_position` (p_W = T^{Wj}(x_node) ⊕ o_rel) is CS-3 with the anchor robot named j. Hard rule 2 holds: one provider per robot, a read-only view of m_{i,t} ∈ ξ_i, written only by 𝕌^map, which is first in `SF3_ORDER` and the only owner of `m` and `x` in `state.OWNER`. One labelling point is R5-29 (Low).

**Is the change note's difference list correct and complete?** Correct in every row checked. Complete except for the small omissions in R5-28 and the ISimulator consequence in R5-20.

**Is the claim right that replacing `on_graph_update` with `graph_updates(since)` breaks nothing?** Yes for code: `grep -rn on_graph_update code/` gives no output (exit 1). The pull form carries at least the information of the callback (version, changed node ids) plus a completeness flag, and it fits M05, where an operator may not call another module's code or keep state outside ξ. Two documents still name the old form: ROS2_INTERFACE_CONTRACTS §7.1 line 193 (already E66) and `.claude/roles/slam-navigation-owner.md` line 91 (not in E66, R5-28). The replacement did not create R5-18. That gap was already in the callback's wording, and 1.0 carries it over.

**Is the CL-16 reasoning sound?** Yes on its central claim. If est_k = g_k + e_k with independent e_k, then Σ_{k=1..K}(est_k − est_{k−1}) = est_K − est_0, so dead reckoning from differences returns the last estimate and its error stays at the noise level. It never becomes the random walk that COLLABORATIVE_SLAM §9 requires. The reviewer checked this numerically (§7, command 2): the dead-reckoned error has standard deviation 0.1017, 0.1008 and 0.1005 at k = 10, 100 and 1999 for σ = 0.1, against 0.331, 1.03 and 4.454 for a random walk with the same step noise. There is a second reason that the note does not give: the differenced noise is MA(1), with lag-1 correlation −0.499 (theory −0.5), so the increments would also break the independent odometry factors of CS-1. Two gaps remain in CL-16 as recorded: R5-20 (Major) and R5-27 (Minor).

**Can M02, M03, M04, M22 and M23 be built against this interface?**

| Module | Buildable against 1.0? | Blocking findings |
|---|---|---|
| M02 C-SLAM emulator | After ISimulator 1.1, yes, with choices left to the builder | R5-20, R5-21, R5-24, R5-25, R5-27 |
| M03 Global mapping | Not without inventing a classification rule | R5-16, R5-22, R5-23 |
| M04 State estimation and anchoring | Yes for `derive_position`. A consumer that relies on `graph_updates` as specified can keep stale positions | R5-18, R5-26 |
| M22 Allocation (CBBA) | The abstract CBBA core of row 6, yes. Frontier tasks, no: robots do not get the same task id for the same frontier | R5-17, R5-19 |
| M23 Motion | `accessibility` cannot be "equal to the M23 planner's path" while z^risk is not an input | R5-19, R5-23, R5-26 |

## 3. Findings

Register shape: ID | raised | stage | severity | finding | what remains | status. These rows are for ROLE6 to copy into [FINDINGS_REGISTER](FINDINGS_REGISTER.md). The reviewer does not write the register.

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-16 | 2026-12-10 | P3 D-8 review | Major | `get_frontiers` needs "free" and "unobserved" cells, and `accessibility` needs "occupied" cells. §1 never says how a log-odds cell L_W(c) is classified, and §1.4 has no such parameter and no calibration method. A8 even gives "occupied if L > 0" as an example, which invites a builder to pick that number. Without the rule, the two post-conditions cannot be implemented or tested, and two implementations disagree | ROLE3: add to §1.1 the classification rule (for example two thresholds on L_W, compared as `NATS`, plus count = 0 for unobserved), and add each threshold to §1.4 with its owner (M03) and a calibration method, such as the thresholds that minimise the cell classification error against the ground-truth tap on training-seed pilot runs. Not a version change if done before any implementation | open |
| R5-17 | 2026-12-10 | P3 D-8 review | Major | The `get_frontiers` post-condition says "the same cluster gets the same id on every robot and in every run". The id is a hash of the cluster's cell set, and the cell set depends on L_W. CS-2 itself says fused views "may differ slightly between robots", and deliveries lag, so one cell more or less gives a different id. The post-condition is false as stated, and CBBA (M22) would then treat one frontier as several tasks and award it twice. The hash function is not fixed either, so even identical cell sets can give different ids across implementations. TASK_ALLOCATION line 14 proposes another content rule ("centroid cell plus map version"), which also differs between robots | ROLE3 with ROLE2: weaken the post-condition to "equal cell sets give equal ids" and name the hash (for example SHA-256 over the canonical encoding of the sorted (row, column) indices). Then state how M22 matches frontier tasks across robots whose maps differ, for example by association on centroid distance with a gate that has a calibration method. Weakening a post-condition is breaking under §10, so do it before the M02 brief | open |
| R5-18 | 2026-12-10 | P3 D-8 review | Major | `graph_updates` returns "the ids of nodes whose estimates changed" as bare labels. `derive_position` needs (robot j, node id) and has the pre-condition "each node id was issued by robot j", so node ids are per robot and a bare id is ambiguous. Also, a loop closure that refines only T^{Wj} moves the world position of every anchor on j's nodes without changing their estimates in F_j. Under one reading of "estimates", those nodes are not listed, and the post-condition "re-deriving the anchors on those nodes is enough" is false | ROLE3: return (robot j, node id) pairs, and define "changed" as "p_W of the node changed", so that a transform change lists every affected node, or else return the changed transforms separately. The output type changes, so this is breaking under §10: fold it into the revised freeze | open |
| R5-19 | 2026-12-10 | P3 D-8 review | Major | `accessibility(a, b)` must equal "the path that planner would execute", but the M23 planner's cost is a risk cost scaled by z^risk (CONTEXTUAL_BANDITS "Penalty on path risk"; ROS2_INTERFACE_CONTRACTS §7.2 sets the risk-layer weight from z^risk). z^risk lives in ξ_i's z, not in m, and is not an input, so the path is undetermined. Reading z would also contradict "pure functions of m_{i,t}". P3 row 5's test "`accessibility` matches the planner" has no fixed reference | ROLE3: add the risk weight (or the z^risk level) as an input of `accessibility`. With a default this is additive (1.1), but the default needs a stated value rule, not a number. State that the planner is called with the same weight | open |
| R5-20 | 2026-12-10 | P3 D-8 review (CL-16) | Major | CL-16 adds drifting odometry but keeps `Observation.estimate`, ground truth plus independent noise, in every step's observation. Any robot-side module can read it as an absolute world position with bounded error, which bypasses the drift and the T^{ij} uncertainty that COLLABORATIVE_SLAM §9 asks for ("Every intelligence-layer quantity that depends on SLAM uncertainty … receives realistic, nonzero uncertainty"). §1 says only that the provider reads `estimate` at k = 0. Nothing stops M22, M23 or M21 from reading x and y later, and `get_pose` and `estimate` would then disagree. The change note's §3 does not list this | ROLE1 decides, while row 1a is in flight: either ISimulator 1.1 stops publishing `estimate.x, y, theta` after k = 0 (B1 still needs them, so this is breaking for B1 and would change its digest), or a rule plus a test (an import or attribute audit like the M05 write audit) forbids robot-side code other than 𝕌^map to read them after k = 0. Record the choice as a note to CL-16 | open |
| R5-21 | 2026-12-10 | P3 D-8 review | Minor | §1.4 omits parameters that the operations need: the inverse sensor model increments for the own submap update (B1 has l_hit and l_miss for its own grid, which NOTATION keeps distinct from the CS-2 values); the size of the "bounded change history" behind `graph_updates` (S1); and the definition of the per-cell observation count in `get_fused_map` (rays through the cell, or hits, summed over which submaps) | ROLE3: add each to §1.4 with its owner and calibration method. Not a version change | open |
| R5-22 | 2026-12-10 | P3 D-8 review | Minor | CS-2 evaluation details are not fixed: (a) "a never-observed cell equals L_0" needs L_0 ∈ [L_min, L_max], which is not a stated condition; (b) the value of L_j^sub(T^{jW}c) when c maps outside j's grid; (c) how a non-integer cell position is resampled (nearest cell or interpolation); (d) under §1.2 the P5 weights enter only `get_fused_map`, so `get_frontiers` and `accessibility`, which also read L_W, would keep fusing with ω ≡ 1. Also, MODULE_SPECIFICATIONS M03 keeps ω as M03 internal state, while §1.2 makes it a call input | ROLE3: state (a)–(c) in the `get_fused_map` row, and in §1.2 say that the same ω input applies to every operation that reads L_W | open |
| R5-23 | 2026-12-10 | P3 D-8 review | Minor | Path risk is ambiguous. §1.3 says "the RL §3 sum along the path of three fractions, each in [0, 1]". RL §3 says "Σ risk along planned path (unknown-space proportion, narrow passages, low comms)", and ROS2_INTERFACE_CONTRACTS §7.2 says "sum of the risk-layer cost along the path". A per-cell sum is not a sum of three path fractions. The two readings differ in range and in the meaning of risk_max. MODULE_SPECIFICATIONS M03 owns the "risk/accessibility layer", while §1.3 says M23 defines the components | ROLE3: write the formula once (per-cell or per-path), give its range, and name one owner, consistent with M03 and M23 in MODULE_SPECIFICATIONS. The ROS 2 realisation must return the components too, or §7.1 must say it does not (P11) | open |
| R5-24 | 2026-12-10 | P3 D-8 review | Minor | The write path does not match the M05 operator form exactly. (a) Its inputs include `MapGeometry` and the scenario parameters, but `init()` takes no arguments and `update` has no geometry argument. The only route is the operator factory (`Core(operators=...)`), which §1.1 does not name. (b) §1.1 writes `init() → {m, x}`, but `Core.__init__` keeps the start pose through `init.setdefault`, so an `x` returned by `init()` is silently discarded. (c) After the first update, 𝕌^map writes the `get_pose` result, a pose in F_i, to `x`, while ξ_{i,0}'s `x` is the start pose in the world frame. One field changes frame at k = 1 | ROLE3: say that geometry and parameters enter through the operator factory (identical for every robot, so II-1 holds), write `init() → {m}`, and state the frame of `x` before and after the first update, or keep `x` in one frame | open |
| R5-25 | 2026-12-10 | P3 D-8 review | Minor | m now holds a pose graph, several submaps and a change history. M05 accepts in ξ only the types of `state.fresh` and `state._canon`: a custom graph class raises `TypeError: no canonical form for PoseGraph` (§7, command 1). M05 also copies m eleven times per primitive step (§7, command 1: a 200 × 200 array in m was copied 11 times in one steady-state step). §1.1 states neither constraint | ROLE3: add to §1.1 that m is built from the M05 value types (mappings, tuples, arrays, `Quantity`, dataclasses), and record the copy count as a cost item for the M02 brief. A cheaper copy rule would be an M05 change, outside this interface | open |
| R5-26 | 2026-12-10 | P3 D-8 review | Minor | No operation returns the robot's own heading in F_W or its covariance. `get_pose` is in F_i, `get_transform` takes j ∈ 𝒩 (not W), and `derive_position` returns only p_W. M23 needs the world heading to steer to an F_W goal. It can be recovered only by a workaround (two anchors on the own node, o_rel = 0 and o_rel = a unit step), which gives no heading covariance | ROLE3: add an F_W pose output (for example `derive_position` with a heading flag, or `get_transform(i, W)`). This is additive (1.1) | open |
| R5-27 | 2026-12-10 | P3 D-8 review (CL-16) | Minor | The CL-16 closures are indexed by simulator steps (k_i, k_j), but the estimator creates nodes only at keyframes, which the simulator does not know. The rule that attaches a closure to nodes is not stated. Two more points are open: which pairs (k_i, k_j) are generated, and how many per step (the closure rate drives M-MAPC and has no calibration method), and whether j also receives the closure, or learns it only through i's graph on the map channel | ROLE3 in the M02 brief, ROLE4 in 1.1: state the closure-to-node rule, the pair-selection rule with a calibration method, and the delivery rule (one side or both) | open |
| R5-28 | 2026-12-10 | P3 D-8 review | Low | Stale or missing text. (a) The §10 "Recorded" column still says the orchestrator "records it … once it accepts", but DECISION_LOG 71 has recorded it. (b) `.claude/roles/slam-navigation-owner.md` line 91 still lists `on_graph_update`, and E66 does not name it. (c) Change note A14 does not mention that the frontier centroid is now in F_W, and S3 does not mention that an `x` from `init()` is discarded (R5-24) | ROLE3 for (a) and (c); ROLE1 for (b), which is a role file | open |
| R5-29 | 2026-12-10 | P3 D-8 review | Low | D15 lists "Full decentralised pose-graph optimisation" as the extension of the minimal variant. §1 (`get_pose` "is the pose-graph (CS-1) estimate") and CL-16 ("the CS-1 solve" robot-side) do not say whether the 1.0 emulator uses a per-robot solve over replicated graphs, which is within P3 row 2, or a distributed solver, which is the D15 extension. No decision is reopened, but the traceability is unclear | ROLE3: one sentence in §1.1 naming the variant | open |
| R5-30 | 2026-12-10 | P3 D-8 review | Low | `is_healthy` requires that "the last update ingested the current step", but a pure function of m has no notion of the current step. The range-sensor state has no type. `derive_position` uses "first-order propagation of the node, transform and o_rel covariances" without saying whether the node–transform cross-covariance from the joint solve is included | ROLE3: take the current step as an input of `is_healthy`, type the sensor state, and state the cross-covariance rule | open |

## 4. Points checked and found correct

- **Unit tags (F-20).** Every tag in §1.1 exists in `units.py`: `METRES`, `METRES**2` (the `Unit.__pow__` exponent rule), `DIMENSIONLESS`, `NATS`, `COUNT`, `STEP`. Splitting the covariance into Σ_pp, Σ_pθ and Σ_θθ is necessary, because `Quantity` holds one unit (A6). Tagging log-odds `NATS` makes `L > 0` raise `UnitError` against a plain number, which is the intended guard (A8).
- **M05 fit.** 𝕌^map is first in `SF3_ORDER` and the only owner of `m` and `x`. Later operators (verify, trust, recon) receive the map output through `earlier`, so the "same SF-3 pass" read path exists. `II1_EXCLUDED = ("identity", "x", "seed")`, and `init()` with v = 0 and an empty map keeps ξ_{i,0} identical across robots. Taking the T^{Wi} prior from `x` at the first update is the only II-1-safe route, as A9 and S3 say.
- **E2.** The provider reads only `observations[i]`, `deliveries[i]` and `MapGeometry`, which matches the `simulator.py` docstring. CL-16 places every ground-truth-dependent draw on the simulator side.
- **CS-2, CS-3 and frames.** "Computed from submaps only, never from a peer's fused view", the [L_min, L_max] bounds, T^{ij} = T^{iW}·T^{Wj} for prior-only transforms, and the identity for j = i all agree with COLLABORATIVE_SLAM §3 to §6.
- **§10 change rule.** It covers removal, renaming, type, frame and unit changes, and stronger pre-conditions or weaker post-conditions. The 0.x-to-1.0 argument for A17 is accepted: no earlier version and no code consumer existed.

## 5. What this review did not cover

The ISimulator 1.1 code (row 1a) is not written yet and was not reviewed. ROS2_INTERFACE_CONTRACTS §7.1 was read for consistency only, because it is a P11 document. No test suite was run, because the reviewed commit changes no code.

## 6. Consistency audit entry

E67 in [CONSISTENCY_AUDIT](../../reports/CONSISTENCY_AUDIT.md).

## 7. Commands and real output

All commands ran at `d5e0bb5` (working tree clean apart from untracked `.claude/agents/` and `.claude/roles/`).

```
$ grep -rn IMAPPROVIDER_VERSION code/ ; echo "exit $?"
exit 1
$ grep -rn on_graph_update code/ ; echo "exit $?"
exit 1
```

Command 1 (M05 representability and copy count) and command 2 (CL-16 drift), from a reviewer script in `$TMPDIR` run with `PYTHONPATH=src .venv/bin/python` in `code/`. The script puts a class instance in m and hashes it. It then counts the `fresh` copies of a 200 × 200 array held in m over one steady-state `act` and `update` of a `Core` with stub operators. Finally it simulates 4000 paths of 2000 steps, with est = g + N(0, 0.1²) independent per step, dead reckons from the differences, and compares the result with a random walk of the same step noise:

```
canon: no canonical form for PoseGraph
copies of m in one steady-state step: 11
std of dead-reckoned error at k=10, 100, 1999: [0.1017, 0.1008, 0.1005] (sigma = 0.1 )
random-walk drift std at k=10, 100, 1999: [0.331, 1.03, 4.454]
lag-1 correlation of increment noise: -0.499
```

doccheck at `d5e0bb5`, before this review's edits:

```
$ python3 tools/doccheck.py
files=129 reference_keys=67 labels_defined=83 catalogue_labels=83
PASS  broken_link: 0
PASS  broken_anchor: 0
PASS  placeholder: 0
PASS  (forbidden-term check, line 4 of the output; its name is not quoted here because it would trip that same check): 0
PASS  unknown_citation: 0
PASS  mermaid_semicolon: 0
PASS  label_defined_twice: 0
PASS  label_missing_from_report: 0
PASS  catalogue_label_undefined: 0
PASS  undefined_label_reference: 0
```
