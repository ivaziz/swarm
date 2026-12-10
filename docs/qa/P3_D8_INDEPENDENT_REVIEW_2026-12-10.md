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

## Re-review of 9a27de4

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-10. **Commit reviewed:** `9a27de4` (ROLE3: [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §1 and the IMapProvider row of §10, and the [D-8 change note](../handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) with its new §7), as held at `599f054` (DECISION_LOG 73 and 77). **Mode:** B (design audit). The ISimulator 1.1 code that ROLE4 is changing in parallel was not reviewed.

**Contracts checked against.** Everything listed at the top of this review, plus REINFORCEMENT_LEARNING §3 (features, w_0, the z-scale convention), CONTEXTUAL_BANDITS §3, [EVALUATION_METRICS](../../experiments/EVALUATION_METRICS.md), [TASK_ALLOCATION](../../algorithm/TASK_ALLOCATION.md) §1, §3 and §5, D4 and D15 in [DESIGN_DECISIONS](../../DESIGN_DECISIONS.md), and rows 1 to 6 of [P3_BRIEFS](../../implementation/P3_BRIEFS.md). The reviewer did not write any of the reviewed text and fixed nothing.

### R.1 Verdict

**FAIL.** Of the fifteen findings, eleven are fixed and four are partly fixed. The revision is a large improvement. Two new Major findings block the freeze. (1) The keyframe rule added for R5-27 makes `get_pose`, and with it x and every new anchor, refer to the newest keyframe node. Between keyframes the robot's pose is up to s_kf − 1 steps old, and no operation gives the offset from that node (R5-31). (2) Proposed CL-17, which now carries the cross-robot part of R5-17, leaves M22 to guess how matchings behave inside a CBBA round and across relayed winner lists. Its one-to-one rule also cannot handle a frontier that is one cluster on one robot and two on another (R5-32). Neither fix needs a parameter value or reopens a decision.

**Smallest step to PASS.** ROLE3 adds the current-pose rule of R5-31 to §1 (`get_pose` and the anchor offset). ROLE3 with ROLE2 amends CL-17 for R5-32 before ROLE1 records it. The Minor and Low findings R5-33 to R5-37 do not block the freeze.

### R.2 Per-finding verdicts (R5-16 to R5-30)

| Finding | Verdict | Evidence |
|---|---|---|
| R5-16 (Major) | **fixed** | §1.1 "Cell classes" defines unobserved (n_W = 0), occupied (L_W ≥ L_occ), free (L_W ≤ L_free) and uncertain, with the order condition L_min ≤ L_free < L_0 < L_occ ≤ L_max, compared as `NATS`. L_free and L_occ are in §1.4 with owner M03 and a method. A8 no longer suggests a value. The method's objective is degenerate (new R5-34, Minor). That does not stop a builder, because the thresholds are inputs |
| R5-17 (Major) | **partly fixed** | Fixed in the interface: the post-condition is now "equal cell sets give equal ids", and the hash is fully named (SHA-256, lowercase hex, sorted (row, column), 32-bit unsigned big-endian; fixed width, so the encoding is unambiguous). The cross-robot part, the reason the finding was Major, moved to proposed CL-17. CL-17 is not recorded and has gaps (new R5-32) |
| R5-18 (Major) | **fixed** | `graph_updates` returns sorted (robot j, node id) pairs and moved transforms. "Moved" is defined on the world pose T^{Wj}(x_node), mean or covariance, so a transform-only refinement lists every node of j. The completeness post-condition now holds by construction, including the node-unknown to ok transition (a new node is listed). Change-note row A17 still shows the old output (R5-37) |
| R5-19 (Major) | **fixed** | `accessibility(a, b, λ_path)` takes the risk weight as a required input. The planner rule is in §1.1 (A*, 4-connected, move cost ℓ(1 + λ_path ρ(c′)), tie rule), and M23 plans with the same λ_path. The operation stays a pure function of m and its inputs. Two gaps remain: the A* heuristic is not named (R5-37), and the λ_path calibration rests on undefined quantities (R5-33) |
| R5-20 (Major) | **fixed** | DECISION_LOG 73 (c) records the orchestrator's choice. §1.1 "Read rule" forbids `estimate.x`, `estimate.y` and `estimate.theta` after k = 0 for every robot-side module, 𝕌^map included. It keeps the flags readable and puts the read audit in the M02 definition of done. P3_BRIEFS row 2 carries the audit |
| R5-21 (Minor) | **fixed** | ΔL_hit and ΔL_miss (owner M02) and H_v (owner M02) are in §1.4 with methods. n_j counts hits and pass-throughs in j's own update. n_W(c) = Σ_j n_j(T^{jW} c) uses the resampling rule, so no ray counts twice |
| R5-22 (Minor) | **fixed** | §1.1 "CS-2 evaluation" states four rules. (a) L_min ≤ L_0 ≤ L_max is a calibration condition, with an escalation path in §1.4. (b) Outside j's grid the value is L_0 with count 0, a zero CS-2 term. (c) Resampling is nearest-cell with the mean transform, with a boundary rule. (d) All three L_W readers take one ω input (§1.2). The MODULE_SPECIFICATIONS M03 wording is a tracked follow-up (change note §7.3, DECISION_LOG 77 (c)) |
| R5-23 (Minor) | **partly fixed** | There is now one formula (ρ = u + r + l, path risk = length-weighted mean of ρ, range [0, 3]) and one owner for each part (M03 the layer, M23 the planner and integration). But the text calls this "the Σ risk along planned path of RL §3, normalised by path length". A mean is not RL §3's sum, so RL §3 and MAV-6 now disagree with the interface, and no follow-up names them (new R5-35) |
| R5-24 (Minor) | **fixed** | (a) Geometry, `scenario.slam` and sensor parameters enter through the operator factory. (b) `init() → {m}`. (c) x stays in F_W. S2 and S3 are updated |
| R5-25 (Minor) | **fixed** | §1.1 "Value types of m" names the M05 types and makes the copy count an M02 cost item |
| R5-26 (Minor) | **partly fixed** | `get_pose(frame = W)` returns the world pose and heading, with covariance from the joint (x_node, T^{Wi}) solve. But it is the pose of the newest keyframe node, not the current pose (new R5-31) |
| R5-27 (Minor) | **fixed** | §1.1 gives the node-id rule: id = keyframe step, never compacted. It gives closure rules 1 to 4: rendezvous pairs at keyframe steps under the gate of §9; at most one closure per pair per keyframe step; one draw, delivered to both robots and deduplicated by factor id (min, max, k); attachment to (i, k) and (j, k), held in m until the peer node arrives. Rule 5 marks past-trajectory closures [OPEN]. The consequences are new findings R5-31 and R5-36 |
| R5-28 (Low) | **partly fixed** | (a) §10 now cites DECISION_LOG 71 and the reopening in 73. (c) A14 states the F_W centroid, and S3 states that the x from `init()` is discarded. (b) is open: `grep -n on_graph_update .claude/roles/*.md` still gives `slam-navigation-owner.md:91`, the owner's file (DECISION_LOG 77 (c)). Change-note rows A10, A16, A17 and A18 now lag the revised signatures (R5-37) |
| R5-29 (Low) | **fixed** | §1.1 "Estimator variant" names a per-robot CS-1 solve over replicated graphs. This is the D15 minimal variant, not the D15 extension |
| R5-30 (Low) | **fixed** | `is_healthy(k)` takes the current step. The range-sensor state is the bool `range_ok` of the last ingested `Observation`. `derive_position` includes the node–transform cross-covariance and states that o_rel has none |

### R.3 Proposed CL-17

**Does it reopen D1–D29?** No. D4 [APPROVED] fixes "CBBA for allocation", and CL-17 keeps CBBA. It changes only a [PROPOSED] sentence of TASK_ALLOCATION §1 ("deterministic ids derived from their content ... so different robots refer to the same task without coordination"). Matching runs on each receiver, so hard rule 2 holds. It is correctly raised as a clarification, not a silent replacement.

**Is it sound?** The core idea is sound. The greedy rule (increasing centroid distance, one-to-one, gate d_f) is deterministic once its tie rule is fixed. As written, though, it is not complete enough to build, and its [HYPOTHESIS] is likely false in one common case (R5-32):

1. *The cited convergence result no longer applies to frontier tasks.* TASK_ALLOCATION §3 rests conflict-freedom on [Choi2009] under connected communication. That argument indexes winning bids y and winners z by one task set common to all robots. Per-robot frontier sets joined by pairwise matching have no common index. This breaks the argument in the same way that changing bids would, which is why TASK_ALLOCATION adds bid freezing. CL-17 rightly tags the outcome [HYPOTHESIS], but it does not say that the [ESTABLISHED] guarantee is lost for frontier tasks.
2. *Matching inside a round is not frozen.* Frontier lists change at every map update, and the matching would change with them. Nothing says that the matching, or the frontier set, is frozen with the bids at the start of a round. Without that, a task can change identity mid-round and CBBA can cycle.
3. *Relayed winner lists.* CBBA consensus forwards every robot's winning bids, not only the sender's own. In a three-robot team, robot 1 receives robot 3's award as robot 2 indexed it. The composition "3 → 2 → 1" of two greedy matchings need not equal the direct matching "3 → 1", so robot 1 can attach one award to two different own tasks, or to none. CL-17 matches only "the sender's frontier tasks".
4. *Split and merge.* One physical frontier is often one cluster on one robot and two on another: one cell of difference in L_W can split an 8-connected component. One-to-one matching then leaves one of the two clusters unmatched. That robot bids on it as its own task while the peer wins the matched one, and the two awarded centroids can lie within d_f. This is exactly the duplicate award that the hypothesis excludes.
5. *Tie rule.* "Ties broken by id" does not say whose id: the sender's, the receiver's, or the ordered pair's. The matching is the same on both sides, when both see the same sets, only under a pair-canonical rule.
6. *d_f calibration.* "Truly matched pairs" through ground truth is not defined. A frontier is a property of a belief, not of the world, so ground truth has no frontier identity. A definition is needed, for example clusters whose cell sets overlap once mapped to ground-truth cells through each robot's true pose error. Also, "largest centroid distance" is the sample maximum, so d_f grows with the number of pilot runs.

**Does "no duplicate awards" have a test path?** Only by name. CL-17 says "The M22 frontier-task test checks this". But P3_BRIEFS row 6 and the M22 row of [MODULE_IMPLEMENTATION_PLAN](../../implementation/MODULE_IMPLEMENTATION_PLAN.md) list only "random bids, connected graphs ⇒ no duplicate winners", on abstract tasks. No acceptance row holds a frontier-task test. The test is cheap to state. On connected simulated runs, at the end of each converged round, log each robot's awarded frontier centroid in F_W and count the robot pairs whose awarded centroids lie within d_f. A unit test forces split and merge cases. The experimental counterpart is M-TAE (a), the duplicate-pursuit rate.

### R.4 Closure rules 1 to 5 against CS-1 and COLLABORATIVE_SLAM §9

- **Consistent.** Rule 1's gate (link up, both robots alive with a working range sensor, true distance ≤ r_max^rng) is §9's "within range and communication is available". Rule 3's single draw with a shared factor id (min(i, j), max(i, j), k) gives CS-1 one factor per scan-matching event. That matches the no-double-counting principle of CS-2 and avoids halving the closure variance. Rule 4's attachment and deferral are sound. Every inter-robot closure enters CS-1 through the robust kernel ϱ, as written.
- **A subset of §9.** Rule 1 generates only rendezvous closures (k_own = k_peer). §9 says "when trajectories overlap within range", which includes a current pose against a peer's past keyframe. Rule 5 records the gap as [OPEN]. That is honest. The node-id rule already allows k_own ≠ k_peer, so the extension is additive.
- **Intra-robot closures are absent.** CS-1 has an intra-LC term, but CL-16 and rules 1 to 5 generate no intra-robot closures. A robot's own drift is therefore corrected only through peers. §9 does not list intra-robot closures, so this is not a contradiction. But neither §1.1 nor CL-16 states that the intra-LC sum is empty in the emulator (R5-36).
- **Is the claim right that past-trajectory closures are needed only before any M-MAPC result of P3 row 2 is reported?** No, on three counts (R5-36). (a) It is §9, not CS-1, that needs them. CS-1 does not care which closures exist, yet change note §7.4 item 4 says "CS-1 needs them". (b) P3 row 2 reports no M-MAPC. P3 row 3 does ("M-MAPC (a) above a stated level"). (c) Rendezvous-only closures change more than M-MAPC. M-COV is computed on the team's fused map. M-MAPC (c), time to consistency after reconnection, depends on closures after a reconnection at a distance. From P5, TR-4 and the KR §3 spatial test consume Σ_{T^{ij}}, which §9 says must be "realistic". The right gate is: before any reported result that depends on map alignment or on T^{ij} uncertainty. In P3 that is row 3, not row 2.

### R.5 New parameters

**Invented numbers.** None. A scan of every numeral in §1 lines 5–83 finds only the following:
- section numbers, module ids and versions;
- the bounds 0, 1 and 3, matrix sizes and the exponent 2;
- the 4- and 8-connected neighbourhoods;
- SHA-256 and the 32-bit field width, which are encoding choices, not parameters;
- the copy count 11, measured in this review and cited from it.

**Owner and method for each.** Every new parameter has an owner and a stated method: L_free and L_occ (M03), ΔL_hit and ΔL_miss (M02), s_kf (M02), H_v (M02), d_nar (M03), q_comm (M03), λ_path (M23), and d_f (M22, in CL-17). Four of the methods are not usable as written:

- **λ_path (R5-33).**
  - "M-COV per unit energy" is not a defined metric. [EVALUATION_METRICS](../../experiments/EVALUATION_METRICS.md) defines M-COV (reported as Cov(T_end) and as the AUC of Cov(t)/T) and M-ENERGY (Σ_i energy, J) separately. No ratio of the two exists anywhere in the repository: `grep -rn -i "per unit energy"` over the Markdown finds only this §1.4 row. Nor does the row say which form of M-COV is divided.
  - **The RL §3 z-scale factors at levels 1 and 3 do not exist.** REINFORCEMENT_LEARNING §3 says only "Scaled by z^risk" for the path-risk feature, and fixes the convention "each z-scale factor ... equals 1 at level 2". No mechanism file, CONTEXTUAL_BANDITS §3 or code module gives a value or a calibration method for levels 1 and 3. The M22 allocation module uses level 2 only. So λ_path at levels 1 and 3 is defined through an undefined quantity.
  - The method is also circular. risk_max, the RL §3 normaliser, is the pilot maximum of risk_i(u) on planned paths, and those paths depend on λ_path. λ_path, in turn, is calibrated under w_0, which contains risk_max.
  - "The planner and the bid weigh path risk in the same ratio" holds only under w_0. After learning, w[risk] moves and the ratio does not.
- **d_nar (R5-33).** The P3 method is "a sensitivity sweep reported in the M03 test log". A sweep reports sensitivity. It does not choose the value that P3 runs use.
- **s_kf (R5-33).** "The largest spacing that leaves M-MAPC unchanged" does not name the reference spacing, presumably s_kf = 1. Rule 2 makes the closure rate a function of s_kf, so this choice also sets the closure rate.
- **L_free, L_occ (R5-34).** The objective counts an uncertain cell as a disagreement. Take any cell in the uncertain band. Moving a threshold so that the cell becomes free or occupied changes its cost from 1 to 0 or 1, never more. The objective therefore never increases as L_free rises toward L_0 and L_occ falls toward L_0, and only the strict order condition stops the thresholds short of L_0. Either the minimiser does not exist, or it is any pair that brackets L_0 tightly between attained values. In both cases:
  - the uncertain class collapses to the cells at exactly L_0, which contradicts the stated purpose ("only evidence beyond the prior moves an observed cell out of the uncertain class");
  - the free/occupied split is fixed at L_0 instead of being calibrated.

### R.6 Buildability

| Module | Buildable from 9a27de4 without guessing? | Blocking or open findings |
|---|---|---|
| M02 C-SLAM emulator | No. The graph, the submaps, the CS-2 counts, the closure attachment and the write path are specified. Two things are not: what `get_pose` and x hold between keyframes, and how per-step odometry is composed into keyframe-to-keyframe factors | R5-31 (Major); R5-36 affects results, not the build |
| M03 Global mapping | Yes, with L_free, L_occ, d_nar, q_comm and the minimum frontier size as configuration inputs. Calibrating L_free and L_occ by the stated method gives a degenerate pair | R5-34, R5-33 (d_nar) |
| M04 State estimation and anchoring | Yes for `derive_position` and `graph_updates`. Creating an anchor at a step that is not a keyframe needs o_rel relative to the newest keyframe node, and no operation returns it | R5-31 (Major) |
| M22 Allocation (CBBA) | The abstract core, yes. Frontier tasks, no: CL-17 is unrecorded and leaves round freezing, relayed awards, split and merge, and the tie rule to the builder | R5-32 (Major) |
| M23 Motion | Yes for the planner and `accessibility`, with λ_path as an input and one A* heuristic chosen. Steering needs the current world pose, which `get_pose` does not give between keyframes | R5-31 (Major); R5-33 (λ_path), R5-37 (heuristic) |

### R.7 New findings

Register shape, for ROLE6 to copy into [FINDINGS_REGISTER](FINDINGS_REGISTER.md).

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-31 | 2026-12-10 | P3 D-8 re-review | Major | The R5-27 keyframe rule creates nodes only at multiples of s_kf. `get_pose` still returns "the CS-1 estimate of the newest own node", 𝕌^map writes that to x, and anchors need o_rel in a node's frame. Between keyframes the returned pose and x are up to s_kf − 1 steps old. A module that observes evidence at a non-keyframe step has no operation that gives its offset from the newest node. M04 anchors and M23 steering therefore cannot be built without guessing. Nor does §1 say how per-step odometry becomes a keyframe-to-keyframe factor | ROLE3, before the freeze. Define the current pose as the newest node composed with the odometry increments since it, with first-order covariance growth. Return it from `get_pose` together with the node id and the relative offset from that node, with its covariance, so that a caller forms o_rel = offset ⊕ observation. State that x holds the current pose, and that odometry between keyframes is composed into one factor with its propagated covariance |
| R5-32 | 2026-12-10 | P3 D-8 re-review (CL-17) | Major | Proposed CL-17 leaves six points open. (1) The [Choi2009] conflict-freedom argument of TASK_ALLOCATION §3 needs a common task index, so it does not carry over to matched frontier tasks. (2) It does not say whether the matching and the frontier set are frozen with the bids for a round. (3) It does not say how a third robot's relayed awards are matched. (4) Under split and merge, one-to-one matching leaves a duplicate award within d_f, the very case its [HYPOTHESIS] excludes. (5) It does not say whose id breaks ties. (6) It does not define "truly matched" for d_f, and frontiers have no ground-truth identity. The hypothesis has a named test but no acceptance row | ROLE3 with ROLE2, before ROLE1 records CL-17. State that the guarantee is not claimed for frontier tasks. Freeze the matching with the bids for each round. Specify how relayed awards are matched, for example by re-matching on the carried centroid at every hop. Handle split and merge, by many-to-one matching within d_f or by suppressing awards within d_f of a peer's award. Use a pair-canonical tie rule. Define the ground-truth pairing for d_f, and use a quantile instead of the maximum. ROLE1: add the frontier-task duplicate test, with forced split and merge cases, to P3_BRIEFS row 6 |
| R5-33 | 2026-12-10 | P3 D-8 re-review | Minor | Three §1.4 methods are not usable as written. λ_path: "M-COV per unit energy" is not a defined metric, and the RL §3 z-scale factors at levels 1 and 3 have no value or method anywhere. risk_max and λ_path also depend on each other, and the "same ratio" claim holds only under w_0. d_nar: a sensitivity sweep does not select the P3 value. s_kf: "unchanged" has no stated reference spacing | ROLE3 (M23, M03 and M02 rows). For λ_path: define the objective from existing metrics, saying which M-COV form and how M-ENERGY enters, and give an order for calibrating risk_max and λ_path. Then either calibrate the path-risk scale factors at levels 1 and 3 in RL §3 (ROLE1 records it there), or give λ_path its own method for each level. Give d_nar a selection rule for P3, and give s_kf its reference spacing |
| R5-34 | 2026-12-10 | P3 D-8 re-review | Minor | The L_free, L_occ calibration counts an uncertain cell as a disagreement, so shrinking the uncertain band never increases the objective. Under the strict order L_free < L_0 < L_occ, the minimiser is either not attained or not unique. The uncertain class collapses to the cells at exactly L_0, and the free/occupied split is pinned to L_0. Separately, the frontier rule ignores uncertain neighbours, so a band of uncertain cells between free and unobserved space has no frontier | ROLE3 (M03). Use an objective in which abstaining costs less than a wrong class, or bound the false-free and false-occupied rates and minimise the uncertain fraction, with a stated tie rule. State whether an uncertain edge neighbour makes a frontier cell |
| R5-35 | 2026-12-10 | P3 D-8 re-review | Minor | §1.1 defines path risk as the length-weighted mean of ρ and calls it "the Σ risk along planned path of REINFORCEMENT_LEARNING §3, normalised by path length". RL §3 and MAV-6 (risk_j(g)) define a sum, which grows with path length; a mean does not. The interface thereby changes an RL feature and the meaning of λ_r and risk_max. Change note §7.3 names no follow-up for RL §3 or MAV-6 | ROLE3 raises it and ROLE1 decides. Either amend RL §3 and MAV-6 to the mean, as a recorded clarification, or have `accessibility` return the sum that RL §3 states |
| R5-36 | 2026-12-10 | P3 D-8 re-review (CL-16) | Minor | Closure rule 5 and change note §7.4 item 4 say that past-trajectory closures are needed "before any M-MAPC result of P3 row 2" and that "CS-1 needs them". CS-1 does not need them; §9 does. P3 row 2 reports no M-MAPC, while row 3 does. M-COV and M-MAPC (c), and from P5 TR-4 and the KR spatial test, also depend on T^{ij} refinement. The emulator also generates no intra-robot closures, so the CS-1 intra-LC term is empty, and this is not stated | ROLE3. Restate the gate as "before any reported result that depends on map alignment or T^{ij} uncertainty (in P3: row 3)", and cite §9, not CS-1. Then either state in §1.1 and CL-16 that the intra-LC sum is empty in the 1.0 emulator, or add intra-robot closures to the generator |
| R5-37 | 2026-12-10 | P3 D-8 re-review | Low | Stale or loose text. (a) Change-note row A17 still gives `graph_updates` as "(v, changed node ids, complete)", and A10, A16 and A18 omit the new inputs frame, λ_path and k. (b) The A* heuristic and the cell of an endpoint that is not a cell centre are not named, so "the path is a function of L_W, ω and λ_path" fails when equal-cost paths differ in length or risk. (c) Closure rule 3 says "j receives the inverse" for an unordered pair, while change note §7.4 says max(i, j). (d) R5-28 (b) remains in the owner's role file | ROLE3 for (a) to (c): update A10, A16, A17 and A18, name the heuristic and the endpoint rule, and write max(i, j) in rule 3. (d) stays with the project owner (DECISION_LOG 77 (c)) |

### R.8 Commands and real output

All commands ran at `599f054`, with the working tree clean apart from the untracked `.claude/agents/` and `.claude/roles/`. Lines shortened with "..." are marked.

```
$ git show --stat 9a27de4 | tail -3
 docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md | 70 ++++++++++++++++++++++--
 implementation/SOFTWARE_INTERFACES.md            | 62 +++++++++++++++------
 2 files changed, 109 insertions(+), 23 deletions(-)
$ grep -n "on_graph_update" .claude/roles/*.md
.claude/roles/slam-navigation-owner.md:91:  accessibility, on_graph_update, is_healthy. Each has a stated post-condition; honour it. If you
$ grep -rn -i "per unit energy" --include=*.md . | grep -v docs/qa
implementation/SOFTWARE_INTERFACES.md:82:| Risk weight λ_path for each z^risk level | M23 | Level 2: pilot grid search ...
$ grep -rn -i "z-scal\|scaled by z" --include=*.md mathematical_model
mathematical_model/REINFORCEMENT_LEARNING.md:26: ... | Scaled by z^exp
mathematical_model/REINFORCEMENT_LEARNING.md:28: ... | Scaled by z^risk
mathematical_model/REINFORCEMENT_LEARNING.md:31: ... | Scaled by z^info
mathematical_model/REINFORCEMENT_LEARNING.md:38: ... whenever the z-scale factors equal 1 ... each z-scale factor in the table equals 1 at level 2 ...
$ grep -n "M22" implementation/MODULE_IMPLEMENTATION_PLAN.md
28:| M22 Allocation | 3 | Swarm | CBBA L_b = 1, analytic bids | Learned bids (P4) | Conflict-freedom property |
```

doccheck after this section and E68 were written: 10 PASS lines, exit 0. The output is in E68 of [CONSISTENCY_AUDIT](../../reports/CONSISTENCY_AUDIT.md).

## Third review of b255c07

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-10. **Commit reviewed:** `b255c07`, held at `cf976a2` (DECISION_LOG 79 and 81). ROLE3 revised:
- [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §1 and §10;
- the [D-8 change note](../handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md) §8, with the amended CL-17 in §8.2.

`git diff --stat b255c07 HEAD` over the two reviewed files is empty. **Mode:** B (design audit), with reviewer scripts for the pose recursion and for CL-17 rule 3. ROLE2's [CL-17 check against M22](../handoffs/CL17_M22_CHECK.md) (`770f652`) was committed before this section was written. Its points enter the verdict in T.7.

**Contracts checked against.** Everything listed in the two earlier sections, plus:
- MULTI_AGENT_VERIFICATION §12 and the MAV-6 equation; FAILURE_RECOVERY FR-3;
- REINFORCEMENT_LEARNING §3 and CONTEXTUAL_BANDITS §3;
- [ERROR_CONFIG_LOGGING](../../architecture/ERROR_CONFIG_LOGGING.md) §3.2, §3.3 and §4.2;
- [STATISTICAL_ANALYSIS](../../experiments/STATISTICAL_ANALYSIS.md) §2 and §3;
- [TASK_ALLOCATION](../../algorithm/TASK_ALLOCATION.md) §1 to §5, and D4;
- ROS2_INTERFACE_CONTRACTS §7.2;
- the 1.1 odometry and closure generator and the motion model in `code/src/swarmsim/`.

The reviewer did not write any of the reviewed text and fixed nothing.

### T.1 Verdict

**PASS.** No Critical or Major finding remains.
- R5-31 and R5-32, the two Major findings of the re-review, are fixed.
- Every remainder of R5-17, R5-23, R5-26 and R5-28 is fixed or lies with the project owner.
- R5-33 to R5-37 are fixed.
- This review raises five Minor findings (R5-42 to R5-46) and four Low findings (R5-47 to R5-50). None changes an operation, a type, a frame or a unit of §1.3. All can be carried with owners.

**What PASS covers.**
- IMapProvider 1.0 (§1 and §10) can be frozen. The orchestrator can record it together with ISimulator 1.1 (DECISION_LOG 80).
- CL-17 is sound in its core and does not reopen D4. It should be recorded only after R5-42 is folded in. R5-42 carries ROLE2's protocol points. It is a condition on recording CL-17, not on freezing the interface.
- R5-44 corrects the wording of a post-condition. If ROLE3 fixes it before the orchestrator records 1.0, it is not a version change.

### T.2 Per-item verdicts

| Item | Verdict | Evidence |
|---|---|---|
| R5-17 remainder (Major) | **fixed** | The interface part was fixed at `9a27de4`. The cross-robot part is the amended CL-17 (§8.2): a common index (o, f), a many-to-many conflict relation under d_f, a pair-canonical tie rule, per-round freezing, and relays judged on the originator's carried centroid. The `get_frontiers` post-condition points to §8.2. The CL-17 remainders are R5-42, R5-43 and R5-49 |
| R5-23 remainder (Minor) | **fixed** | One formula, the sum risk(P) = Σ_m ℓ_m ρ(c_m) in `METRES`. Its three components each lie in [0, d(P)]. Each part has one owner. RL §3's "unknown-space proportion" is the first component divided by d(P) |
| R5-26 remainder (Minor) | **fixed** | `get_pose(frame = W)` returns the current world pose and heading at step k, with covariance blocks. The covariance wording is defective (R5-44) |
| R5-28 remainder (Low) | **fixed for ROLE3; (b) with the project owner** | A10, A16, A17 and A18 show the revised signatures. (b) is still at `.claude/roles/slam-navigation-owner.md` line 91 (T.11), the owner's file (DECISION_LOG 77 (c)). A14 is stale again after R5-34 (R5-50) |
| R5-31 (Major) | **fixed** | §1.1 "Current pose and odometry factors" composes δ_k = δ_{k−1} ⊕ o_k. o_k is the 1.1 increment in the robot frame at k − 1, which is what `_odometry` produces. The covariance grows to first order with J_1 and J_2. There is no cross term, because the draws are independent. One factor joins consecutive keyframes. `get_pose` returns n, δ_k with its covariance, and k. x holds the current world pose. Anchors use o_rel = δ_k ⊕ p_obs. The recursion matches Monte Carlo (T.3). Remainders: R5-44 (Minor), R5-48 (Low) |
| R5-32 (Major) | **fixed** | All six points are answered. (1) Rule 7 limits the [Choi2009] guarantee to verify, assist and relay tasks. (2) Rule 5 freezes the frontier set with the bids. (3) Rule 4 handles relays. (4) Rule 3 handles split and merge (many-to-many). (5) Rule 6 breaks ties by robot id. (6) "Truly matched" is defined, and d_f is an empirical-risk threshold, not a sample maximum. The test is stated for P3_BRIEFS row 6. Remainders: R5-42, R5-43 and R5-49 (Minor and Low) |
| R5-33 (Minor) | **fixed** | λ_path = λ_r/λ_d is class D. It uses no undefined metric and no undefined z-scale factor. The calibration order removes the circularity (T.5). The d_nar rule selects a value, and the s_kf reference is s_kf = 1. Remainders: R5-45 (d_nar needs a CL), R5-46 (the s_kf tolerance), R5-47 (scope of the λ_path derivation) |
| R5-34 (Minor) | **fixed** | The degenerate objective is gone. The thresholds now bound the error rates under the class-R bounds ε_free and ε_occ, then minimise the uncertain cells, taken from attained values. An uncertain neighbour now makes a frontier cell (T.6) |
| R5-35 (Minor) | **fixed** | §1.1 and `accessibility` use the RL §3 and MAV-6 sum. risk_max carries `METRES`, so the RL feature stays `DIMENSIONLESS`. RL §3 and MAV-6 need no change |
| R5-36 (Minor) | **fixed** | Closure rule 5 now cites §9, not CS-1. It gates on "any reported result that depends on map alignment or on T^{ij} uncertainty (in P3: row 3)". Rule 6, CL-16 and §7.4 item 4 state that the intra-LC sum is empty. The matching comment in `simulator.py` still names row 2 (R5-50, ROLE4) |
| R5-37 (Low) | **fixed; (d) with the project owner** | (a) The rows are revised. (b) The heuristic is ℓ times the Manhattan distance. It is admissible and consistent, because every move costs at least ℓ. Endpoints map to the containing cell, with the lower-index rule. The canonical path is the lexicographically smallest minimum-cost path. (c) Rule 3 names min(i, j) and max(i, j). (d) is in the owner's file |

### T.3 Current-pose composition and its covariance recursion

- **The composition is right.**
  - o_k is the increment from k − 1 to k in the robot frame at k − 1: 1.1's `_odometry` passes `prev.theta` to `_relative`. So δ_k = δ_{k−1} ⊕ o_k composes in the correct SE(2) order.
  - J_1 and J_2 are the standard Jacobians of a ⊕ b.
  - The increments come from one stream per robot, each drawn fresh, so no cross term enters.
  - Closures occur only at keyframe steps. Rule 1 fires only there, and rule 5's extension fires at i's keyframes. So the increments after n have not entered CS-1, and δ_k is independent of the solve, as stated.
- **Numerical check (T.11, command 1).** Ten mixed steps use the 1.1 noise shape: σ_xy proportional to distance, σ_θ proportional to |turn|, turns of ±π/2. The recursion gives diag Σ_δ = (0.33826, 0.07919, 0.03084). 40 000 Monte Carlo draws give (0.33017, 0.08105, 0.03093). The largest absolute difference over all entries is 0.00809, which is first-order agreement.
- **The pose covariance is worded wrongly if read literally (R5-44, Minor).**
  - The `get_pose` post-condition says "first-order propagation of the joint covariance of (x_node(n), T^{Wi}) …, plus Σ_δ,k". But Σ_δ,k is expressed in node n's frame. It must enter as J_δ Σ_δ,k J_δᵀ, with J_δ = blockdiag(R(θ), 1) at the composed heading, not be added as it stands.
  - Example: node heading 1 rad, zero node covariance. The correct position block is [[0.0426, 0.0665], [0.0665, 0.3748]]. The literal reading gives [[0.3383, 0.1234], [0.1234, 0.0792]].
  - The two disagree whenever Σ_δ,k is anisotropic or has a cross block, which is the case after any turn.
  - This post-condition is what makes two implementations interchangeable, so it must be exact.

### T.4 Singular covariance as an equality constraint

- **The treatment is sound.**
  - A zero-variance direction means the factor fixes that direction exactly. Imposing it as a linear equality constraint in the Gauss–Newton step, or eliminating that coordinate, is the limit of the CS-1 cost as the variance goes to zero.
  - It avoids inverting a singular matrix.
  - The outputs stay positive semi-definite, which is what `is_healthy` checks.
- **It is the common case, not an edge case (R5-48, Low).**
  - 1.1 draws σ_θ ∝ |turn| and σ_xy ∝ distance. So every keyframe interval without a turn has an exactly zero heading block of Σ_δ,k, and a turn-only interval has an exactly zero position block.
  - Command 1 confirms that the recursion keeps the zero structurally: on a straight-only interval the θ row is exactly 0 and the rank is 2.
  - The singular directions are therefore exact zero blocks, and the text should say that this is the test. A tolerance-based rank test can give different answers in different implementations.
  - This is the R5-39 leak (exact heading on straight runs), seen from the estimator side. If R5-38 or R5-39 changes the noise model, the frequency of the constraint changes too.
  - Related: once δ_k enters CS-1, `derive_position` neglects the o_rel–x_node cross term. The text states this and tags it [PROPOSED], but no test bounds its effect.

### T.5 λ_path = λ_r/λ_d

**The derivation is correct for MAV-6 and FR-3 as written.**
- In MAV-6, κ_EIG ρ^ind EIG depends on the goal, not on the path. In FR-3, P_rec V_rec does not depend on the path either.
- Both subtract λ_d · d + λ_r · risk, with the same two prices. So, for λ_d > 0, the path that maximises either one minimises d + (λ_r/λ_d) · risk.
- The units agree. After R5-35, d and risk are both `METRES`, so the ratio is `DIMENSIONLESS`, as tagged.
- Class D fits ERROR_CONFIG_LOGGING §3.2 ("computed from other entries by a stated rule"). λ_d and λ_r are class T in §3.3.
- The order is: (1) λ_d and λ_r; (2) λ_path; (3) risk_max; (4) w_0. It removes the circularity of R5-33, provided steps 2 to 4 are repeated for every tuning candidate. "A change of λ_d or λ_r repeats steps 2 to 4" covers that.

**The derivation has two limits that the text does not state (R5-47, Low).**
- (a) MAV-6 is "subject to … battery feasibility", and a path's energy depends on the path. So the unconstrained minimiser can be infeasible while a shorter, riskier path is feasible. The text should say that feasibility is judged on the planned path only.
- (b) "One value at every z^risk level" and "the planner keeps this value after learning" are design choices. The derivation holds only at level 2 and before learning.
  - The choice is defensible. CONTEXTUAL_BANDITS lists z^risk as "Penalty on path risk; minimum battery reserve; accessibility threshold", and the scaled RL feature is such a penalty.
  - But it contradicts ROS2_INTERFACE_CONTRACTS §7.2 line 204, which says the costmap weight is "set … when M08 selects a new z^risk".
  - The follow-ups in §8.3 do not list that line.

### T.6 d_nar = 0 until P11, and L_free / L_occ under ε bounds

**d_nar needs a CL (R5-45, Minor).**
- The argument holds for the simulator. The motion model checks a point (`is_free(nx, ny)`, `corner_blocked`). There is no footprint and no robot–robot collision, so clearance has no cost there. The zero is not an invented number.
- But r(c) ≡ 0 removes "narrow passages" from the risk sum of REINFORCEMENT_LEARNING §3 and MAV-6. The approved model has three terms, and every run from P3 to P10 would use two.
- That simplifies an approved formula. CLAUDE.md rule 5 requires such a simplification to be recorded as a clarification for supervisor approval, yet change note §8 says "No new clarification is raised".
- Calling the zero a "selection rule" in §1.4 does not replace a CL, because it changes the model, not just a value.

**L_free and L_occ: fixed.**
- Both rates are precisions. The false-free rate is the fraction of cells with L_W ≤ t that are occupied in ground truth, and the false-occupied rate is the converse. Each matches the stated meaning of its ε.
- The largest attained t below L_0 whose false-free rate is ≤ ε_free is well defined even where that rate is not monotone in t. It minimises the uncertain count among the feasible thresholds, because that count is monotone in t.
- Taking t from attained values makes the threshold unique. The strict order holds by construction, and the infeasible case escalates.
- Making ε_free and ε_occ class R, like α_err and β_err, is the right way to avoid an invented number. The cost is that M03 cannot be calibrated until the owner sets them, which is already an open decision on the board.
- One point is left implicit and is not a finding: the snapshot at which the observed cells are pooled (end of run, or every step). The calibration record can state it.

### T.7 Amended CL-17

**Does it reopen D4?** No.
- D4 [APPROVED] fixes "CBBA for allocation". CL-17 keeps CBBA with L_b = 1, learned bids and bid freezing.
- It adds a coupled-conflict rule for frontier tasks. It narrows the scope of the [ESTABLISHED] [Choi2009] claim (rule 7) instead of extending it silently.
- It changes only the [PROPOSED] content-id sentence of TASK_ALLOCATION §1.
- Every rule runs on each robot, so hard rule 2 holds.
- ROLE2 point 13 sharpens rule 7. Frontier tasks and content tasks share one L_b = 1 bundle. Conflict-freedom of content tasks at convergence still follows from [Choi2009]. Convergence of the mixed round does not, and belongs under H-CL17 (i) (R5-42).

**Is the H-CL17 (ii) argument valid?** Yes, once the convergence state is defined.
- Take two held awards (i, f) and (j, f′) that conflict.
- Both robots evaluate rule 3 on the same pair of frozen, carried centroids, so the relation is symmetric. ROLE2 point 6 adds that float subtraction is exact under negation, so both sides compute the same distance.
- Under rule 6 exactly one of the two awards is outbid: the lower bid, or on a tie the higher id. That robot releases its award.
- So no state with both awards is a fixed point of the bundle phase. Part (ii) is a property of fixed points.
- Command 2 (T.11) checks this on 20 000 random instances: three robots, one to three own tasks each, random centroids, frozen bids and random gates. Synchronous best response under rules 3 and 6 converged every time within 50 iterations, and no fixed point held a conflicting pair. This is full-information best response, not message-passing CBBA.
- The argument needs two conditions that the text does not yet state (both are R5-42):
  - every converged replica holds each originator's latest entry, so stale or phantom awards are retracted (ROLE2 points 2 and 15);
  - "converged round" is defined, which it is not while rounds are per originator (ROLE2 points 9 and 17).

**Are the integration test and u1–u6 sufficient?** Not quite (R5-43, Minor).
- Integration count (3) is a pass criterion: it requires "truly matched awards = 0 in every converged round".
  - But d_f is calibrated to minimise misclassification, not to remove it, and its calibration record reports truly matched pairs farther apart than d_f.
  - So whenever that count is not zero, count (3) can be positive while the implementation is correct, and the acceptance row could fail by design.
  - Count (3) is evidence for H-CL17 (iii), which is empirical. It needs a stated reporting rule or a pre-registered tolerance (class R), not "= 0".
- The unit cases miss five situations:
  - the non-transitive chain A–B–C with a withdrawn phantom award (ROLE2 point 7, case u7);
  - reconnection after a partition, where duplicates must be resolved as in TASK_ALLOCATION §5;
  - a failed or partitioned originator whose entries must stop blocking (ROLE2 point 11);
  - the gate boundary, a distance of exactly d_f;
  - no frontier entry names a winner other than its originator (ROLE2 point 3).
- ROLE2 point 8 (starvation) asks for a count (4): robots without an award, reported as M-TAE idle time.
- ROLE2 point 19 notes that count (3) cannot run in P3 before M02, M03 and the d_f calibration exist.

**Are "truly matched" and the d_f calibration usable?** Yes, with three details to settle (R5-49, Low).
- E_i = (true pose) ∘ (believed pose)⁻¹ maps i's believed F_W to the world. It can be computed offline from the ground-truth tap and the logged `get_pose(frame = W)`. The text honestly labels it first-order.
- The empirical-risk threshold settles as runs are added, unlike the maximum.
- (a) The text says "each misclassification counts once, because a weighting would be a cost ratio that nobody has set". Equal weighting is itself the cost ratio 1:1. It should be tagged [PROPOSED], with what each error costs: a miss means duplicate pursuit, a false conflict means a suppressed frontier.
- (b) It does not say which of j's frozen sets pairs with i's set at i's round start while rounds are per originator (ROLE2 point 9).
- (c) The calibration needs, at each round start, the frozen frontier cell sets and the `get_pose(frame = W)` mean in the M25 record. ERROR_CONFIG_LOGGING §4.2 logs the estimated pose per step and the CBBA award, but no frontier sets.

**ROLE2's points, taken into this verdict.**
- ROLE2's verdict is "implementable with the listed changes". The reviewer accepts points 1 to 20 as stated.
- Points 1, 4, 5 and 20 are M22 code changes, not findings against this text.
- Points 2, 9, 10, 11, 13, 16 and 17 are gaps in the CL-17 text. They become R5-42.
- Points 7, 8, 18 and 19 are part of R5-43.

The reviewer rates R5-42 Minor, not Major, for three reasons:
1. The safety property holds: there are no conflicting awards at convergence (shown above).
2. Each gap has a one-sentence fix, already proposed by the M22 owner.
3. ROLE2's synchronised-round reading fits rule 5 as written, and it is how M22 behaves today, so a builder who follows M22 does not break CL-17. Point 11 is largely covered already by TASK_ALLOCATION §5, under which a failed robot's tasks become unassigned. CL-17 only has to say that this rule also applies to peer frontier entries.

Recording CL-17 before R5-42 is folded in would record a hypothesis whose test is undefined. That is the reason for the condition in T.1.

### T.8 Invented numbers

No parameter value is invented in §1.1 to §1.4 or in §8. The scan of every numeral finds only:
- the categories listed in R.5;
- d_nar = 0, which has a physical reason but needs a CL (R5-45);
- s_kf = 1 as the reference spacing, which is the densest graph, not a tuned value;
- "at least one ground-truth cell", the minimal overlap;
- the cap of 50 iterations in this review's own script, which is not a project parameter.

**One tolerance is invented (R5-46, Minor).**
- s_kf is "the largest spacing whose mean M-MAPC (a) and (b) each lie within one seed-to-seed standard deviation of the reference". The factor 1 has no stated basis.
- A mean within one between-seed standard deviation is a loose criterion when there are few seeds.
- The rule also ignores the seed pairing that the same sentence sets up.
- [STATISTICAL_ANALYSIS](../../experiments/STATISTICAL_ANALYSIS.md) §3 already provides the tool: a paired (Wilcoxon) non-inferiority test against a pre-registered margin −Δ_NI. The margin is either a requirement (class R) or the δ_min of §2.

### T.9 Buildability at b255c07

| Module | Buildable without guessing? | Open findings |
|---|---|---|
| M02 C-SLAM emulator | Yes. The current pose, the odometry factors, closure rules 1 to 6 and the write path are specified | R5-44 (pose covariance wording), R5-46 (s_kf tolerance), R5-48 |
| M03 Global mapping | Yes, with L_free, L_occ, d_nar, q_comm and the minimum frontier size as configuration inputs. The calibration waits for the owner to set ε_free and ε_occ | R5-45 (CL for d_nar) |
| M04 State estimation and anchoring | Yes. o_rel = δ_k ⊕ p_obs on node n | R5-44, R5-48 |
| M22 Allocation (CBBA) | The abstract core, yes. Frontier tasks: after R5-42 is folded into CL-17 and ROLE2's M22 points 1, 4, 5 and 20 are done | R5-42, R5-43, R5-49 |
| M23 Motion | Yes. The planner, heuristic, canonical path and λ_path are fixed | R5-47 |

### T.10 New findings

Register shape, for ROLE6 to copy into [FINDINGS_REGISTER](FINDINGS_REGISTER.md).

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-42 | 2026-12-10 | P3 D-8 third review (CL-17) | Minor | Amended CL-17 leaves seven protocol gaps, found by ROLE2's check against M22 (`770f652`). They are ROLE2 points 2, 9, 10, 11, 13, 16 and 17. (2) The entry "timestamp" is undefined, so a released award can stay in peers' tables as a phantom blocker. (9) With rounds r_o per originator, "converged round", the frozen-bid premise and integration count (1) are undefined. (10) A late entry from an older round is not covered. (11) The entries of a partitioned or failed originator block conflicting frontiers until a newer round arrives, and it never does. (13) Convergence of the mixed frontier and content round does not follow from [Choi2009]. (16) The round deadline has no value class and no owner. (17) The point at which convergence is logged is undefined | ROLE3 with ROLE2 amend §8.2 with ROLE2's proposed fixes. Order entries by (r_o, s_o), written only by o. Choose synchronised rounds, or define convergence per epoch. Ignore an older r_o. Apply TASK_ALLOCATION §5 (DECIDE or T_hold) to peer frontier entries. Put mixed-round convergence under H-CL17 (i). Make the deadline class R. Define convergence as one full exchange that changes no replica. ROLE1 records CL-17 only after this | open |
| R5-43 | 2026-12-10 | P3 D-8 third review (CL-17) | Minor | The CL-17 test is not sufficient. Integration count (3), truly matched awards, must be 0 in every converged round. But d_f is calibrated to minimise misclassification, not to remove it, so count (3) can be positive for a correct implementation, and H-CL17 (iii) has no falsification rule. u1–u6 miss five cases: the non-transitive chain with a withdrawn phantom award (ROLE2 u7), reconnection after a partition, a stale originator, the gate boundary, and a check that the winner is the originator. Count (4), robots left without an award (ROLE2 point 8), is not reported | ROLE3 in §8.2 and ROLE1 in P3_BRIEFS row 6. Make count (2) = 0 the pass criterion. Report count (3) against a pre-registered tolerance (class R) or as evidence only, gated as ROLE2 point 19 says. Add u7 and the four other cases, and report count (4) as M-TAE idle time | open |
| R5-44 | 2026-12-10 | P3 D-8 third review | Minor | The `get_pose` post-condition gives the pose covariance as "first-order propagation of the joint covariance of (x_node(n), T^{Wi}) …, plus Σ_δ,k". Σ_δ,k is in node n's frame and must enter as J_δ Σ_δ,k J_δᵀ, with J_δ = blockdiag(R(θ), 1). Read literally, the text adds the unrotated matrix. At a node heading of 1 rad this gives the position block [[0.338, 0.123], [0.123, 0.079]] instead of [[0.043, 0.066], [0.066, 0.375]] (T.11, command 1) | ROLE3: write the J_δ term in the `get_pose` row, and in §1.1 if it is repeated there. This corrects wording before the record, so it is not a version change | open |
| R5-45 | 2026-12-10 | P3 D-8 third review | Minor | §1.4 fixes d_nar = 0 for P3 to P10, so r(c) ≡ 0. This removes the narrow-passage term from the path-risk sum of REINFORCEMENT_LEARNING §3 and MAV-6 for every run before P11. The physical reason holds (a point robot has no footprint), but it simplifies an approved formula. CLAUDE.md rule 5 requires a clarification for supervisor approval, and change note §8 says no clarification is raised | ROLE3 drafts the CL: scope P3 to P10, the reason, and the rule that restores the term in P11. ROLE1 records it for the supervisor before the M03 brief. The interface is unchanged | open |
| R5-46 | 2026-12-10 | P3 D-8 third review | Minor | The s_kf calibration accepts a spacing whose mean M-MAPC (a) and (b) lie "within one seed-to-seed standard deviation" of the s_kf = 1 reference. The factor 1 is a tolerance with no stated basis, and the rule ignores the seed pairing that it sets up | ROLE3 (M02 row of §1.4): use the paired non-inferiority test of STATISTICAL_ANALYSIS §3 against a pre-registered margin. ROLE1 sets the margin as a requirement (class R), or takes δ_min from §2 | open |
| R5-47 | 2026-12-10 | P3 D-8 third review | Low | λ_path = λ_r/λ_d is derived correctly from MAV-6 and FR-3 at z level 2 before learning, but two limits are not stated. (a) Battery feasibility in MAV-6 depends on the path, so the unconstrained minimiser can be infeasible while another path is feasible. (b) "One value at every z^risk level" is a design choice. It contradicts ROS2_INTERFACE_CONTRACTS §7.2 line 204, where the costmap weight is set when M08 selects z^risk, and change note §8.3 lists no follow-up for that line | ROLE3: state that feasibility is judged on the planned path. ROLE1: align ROS2 §7.2 line 204 with "one λ_path at every level" (a P11 document) | open |
| R5-48 | 2026-12-10 | P3 D-8 third review | Low | Under the 1.1 noise model (σ_θ ∝ \|turn\|, σ_xy ∝ distance), Σ_δ,k has an exactly zero heading block on every keyframe interval without a turn, and an exactly zero position block on a turn-only interval. The equality constraint is therefore the common case. The text does not say that singular directions are detected as exact zero blocks, and a tolerance-based rank test can give different results in different implementations. No test bounds the neglected o_rel–x_node cross term of `derive_position` | ROLE3: state the exact-zero-block test, and link it to R5-38 and R5-39, whose resolution changes how often it applies. Add to the M04 test plan a consistency check (normalised estimation error) of anchored positions after closures | open |
| R5-49 | 2026-12-10 | P3 D-8 third review (CL-17) | Low | The d_f calibration leaves three details open. (a) "Each misclassification counts once" is itself a 1:1 cost ratio, but the text presents it as no ratio. (b) It does not say which of j's frozen sets pairs with i's set while rounds are per originator. (c) The calibration needs the frozen frontier cell sets and the round-start poses, and the M25 record logs neither (ERROR_CONFIG_LOGGING §4.2) | ROLE3: tag the 1:1 weighting [PROPOSED] and state what each error costs (duplicate pursuit or a suppressed frontier). Settle (b) with R5-42. ROLE1: add the frozen frontier sets and the round-start `get_pose(frame = W)` to §4.2 | open |
| R5-50 | 2026-12-10 | P3 D-8 third review | Low | Two pieces of text are stale. (a) Change-note row A14 still defines a frontier cell by "an unobserved edge neighbour", but R5-34 added uncertain neighbours. It also points to "centroid association … (proposed CL-17, §7)", which is now the §8.2 conflict relation. (b) The `_loop_closures` docstring at `simulator.py` line 368 still says "before any M-MAPC result of P3 row 2", but R5-36 moved that gate to row 3 | ROLE3 for (a). ROLE4 for (b), a comment-only change | open |

### T.11 Commands and real output

All commands ran at `cf976a2`, with the working tree clean apart from the untracked `.claude/agents/` and `.claude/roles/`. Lines shortened with "..." are marked.

```
$ git diff --stat b255c07 HEAD -- implementation/SOFTWARE_INTERFACES.md docs/handoffs/D8_IMAPPROVIDER_1_0_CHANGE_NOTE.md
(no output)
$ grep -n "P3 row 2" code/src/swarmsim/simulator.py
368:        not generated (closure rule 5, [OPEN]). Upgrade before any M-MAPC result of P3 row 2 is reported."""
$ grep -n "z^risk" implementation/ROS2_INTERFACE_CONTRACTS.md
204:| Risk-aware cost (z^risk) | Nav2 costmap layer fed by the M03 risk/accessibility layer, its weight set through the layer's parameter interface when M08 selects a new z^risk | ...
$ grep -n "on_graph_update" .claude/roles/slam-navigation-owner.md
91:  accessibility, on_graph_update, is_healthy. Each has a stated post-condition; honour it. If you
```

Commands 1 and 2 come from one reviewer script in `$TMPDIR`, run with `code/.venv/bin/python -I`.

- **Command 1** composes ten SE(2) increments, with turns drawn from {0, 0, ±π/2}, distances from {0, 1, 1}, σ_xy = 0.05 · distance and σ_θ = 0.05 · |turn|. It compares the §1.1 recursion with 40 000 Monte Carlo draws. It then propagates Σ_δ through a node at heading 1 rad, and runs a straight-only interval.
- **Command 2** iterates synchronous best response under CL-17 rules 3 and 6 on 20 000 random instances: three robots, one to three own tasks each, centroids uniform in [0, 10]², bids uniform in [0, 1], and d_f uniform in [0.5, 4].
- The values in the script are test inputs, not project parameters.

```
recursion Sigma_delta diag [0.33826 0.07919 0.03084]  MC diag [0.33017 0.08105 0.03093]
max |recursion-MC| entry 0.00809
pose cov correct (Jb S Jb^T) pp: [[0.04264, 0.06645], [0.06645, 0.37481]]  literal S pp: [[0.33826, 0.12337], [0.12337, 0.07919]]
straight-only Sigma_delta theta row exactly zero: True rank 2
rule-3 fixed points: trials=20000 not converged in 50 synchronous iterations=0 conflicting awards at a fixed point=0
```

doccheck at `cf976a2`, before this section: 10 PASS lines, exit 0. After this section and E70 were written: 10 PASS lines, exit 0. The second output is in E70 of [CONSISTENCY_AUDIT](../../reports/CONSISTENCY_AUDIT.md).

## CL-17 final text review (f04d319)

**Reviewer:** ROLE5 Independent reviewer. **Date:** 2026-12-10. **Commit reviewed:** `f04d319`, held at `4debf1b` (DECISION_LOG 84). The reviewed text is §2 and the §2.1 mapping table of [CL17_M22_CHECK](../handoffs/CL17_M22_CHECK.md), written by ROLE2. **Mode:** B (design audit), with a message-passing reviewer script (C.10). The reviewer did not write any of the reviewed text and fixed nothing.

**Contracts checked against.**
- The T.7 and T.10 sections above (R5-42, R5-43, R5-49);
- [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §1 as frozen at `7f5dbe5` (`git diff --stat 7f5dbe5 HEAD` over the file is empty) and §10;
- [TASK_ALLOCATION](../../algorithm/TASK_ALLOCATION.md) §1 to §5, D4 and D26 in [DESIGN_DECISIONS](../../DESIGN_DECISIONS.md);
- [FAILURE_RECOVERY](../../mathematical_model/FAILURE_RECOVERY.md) §3 and §4;
- [ERROR_CONFIG_LOGGING](../../architecture/ERROR_CONFIG_LOGGING.md) §3.2;
- M22 `allocation.py` at `4debf1b` (read only, for buildability).

### C.1 Verdict

**PASS.** No Critical or Major finding remains.
- R5-42 and R5-43 are fixed, except for one point of R5-42 and two unit cases of R5-43, which are partly fixed. The CL-17 parts of R5-49 are fixed.
- The single-writer (r_o, s_o) merge removes the phantom blocker in a message-passing simulation, lossy links included (C.8).
- The text is consistent with the frozen IMapProvider 1.0, does not reopen D4, and keeps hard rule 2.
- This review raises three Minor findings (R5-51 to R5-53) and two Low findings (R5-54, R5-55).

**What PASS covers.** CL-17 can be recorded. R5-51 and R5-52 both sit in rule 7 and test u9. The reviewer recommends that ROLE2 rewrite rule 7 before the record (C.8 gives the shape). That rewrite needs no further review, because rules 1 to 3, 5, 6 and 8 and the H-CL17 (ii) argument do not depend on rule 7. If the text is recorded as it stands, both findings stay open against CL-17 and M22.

### C.2 Per-point verdicts

| Finding, point | Verdict | Evidence |
|---|---|---|
| R5-42 (2) timestamp, phantom blocker | **fixed** | Rule 1 carries (r_o, s_o). Rule 2 makes o the single writer of (o, f) and merges by the larger (r_o, s_o), never the larger bid. Rule 3 increments s_i on release. This is a last-writer-wins register per key, so the merge does not depend on delivery order. C.8: 0 phantom entries in 80 000 runs, against 7 084 to 10 920 per 20 000 runs with the max-bid merge |
| R5-42 (9) rounds per originator | **fixed** | Rule 5: a common step schedule (k_r) from the run configuration, r_o = r for every o, and tables cleared at k_r. "Converged round" and the frozen premise now have one meaning. The relation between exchanges and steps is still open (R5-53) |
| R5-42 (10) late older-round entry | **fixed** | Rule 5: an entry with r_o ≠ r is ignored; test u6 |
| R5-42 (11) stale originator | **partly fixed** | Rule 7 bounds the blocking to the current round. But the drop on CommLoss T_hold contradicts FAILURE_RECOVERY §4 (R5-51), and a relay that still holds o's entries undoes a one-shot drop (R5-52, C.8) |
| R5-42 (13) mixed-round convergence | **fixed** | Rule 9 limits the [ESTABLISHED] claim to content-task conflict-freedom and puts the mixed round under H-CL17 (i) |
| R5-42 (16) deadline class and owner | **fixed** | Rule 8: D_round in exchanges, class R, set by the orchestrator in a DECISION_LOG entry, no value. Its link to k_r, which is in steps, is undefined (R5-53) |
| R5-42 (17) logging point | **fixed** | Rule 8: one full exchange, with every message delivered, that changes no replica. This is the fixed point the H-CL17 (ii) argument needs (C.5) |
| R5-43 count (3) as pass criterion | **fixed** | Pass is count (2) = 0 only. Count (3) is evidence until a class R tolerance is pre-registered, and it is gated on M02, M03, the M25 labels and d_f |
| R5-43 u7 chain | **fixed** | u7 is stated. C.8 reproduces it: with the max-bid merge i ends idle; with the (r_o, s_o) merge i takes f after 4 exchanges |
| R5-43 reconnection | **partly fixed** | Rule 7 and u8 are added. The u8 assertion "exactly one award per conflicting pair" is wrong with three or more robots (R5-55) |
| R5-43 stale originator | **partly fixed** | u9 is added. As written, it passes or fails depending on the drop semantics and the topology (R5-52) |
| R5-43 gate boundary | **fixed** | Rule 3 and u10. Buildable: centroids (0, 0) and (d_f, 0) give a float64 distance of exactly d_f, and `math.nextafter` gives the next value |
| R5-43 winner is originator | **fixed** | Rule 2 and u11 |
| R5-43 count (4) starvation | **fixed** | Count (4) is reported as M-TAE (b) idle time, with no threshold; the need for one is [OPEN] |
| R5-49 (a) 1:1 cost ratio | **fixed** | Tagged [PROPOSED], with the cost of a miss and of a false conflict |
| R5-49 (b) which frozen sets pair | **fixed** | The sets of the same round r, both frozen at k_r (rule 5 and the d_f paragraph) |
| R5-49 (c) M25 record | **fixed (CL-17 part)** | The need is stated, and the ERROR_CONFIG_LOGGING §4.2 change is listed as a ROLE1 follow-up, which stays open. How the cell sets are obtained is a new point (R5-54) |

### C.3 Consistency with IMapProvider 1.0 (§1 at `7f5dbe5`)

- **Consistent.**
  - Rule 1 names f by its `get_frontiers` id and carries the centroid in F_W as o computed it, which is the §1.3 output.
  - Rule 6 uses the §1.3 post-condition "The list is sorted by id".
  - The d_f paragraph uses the `get_pose(frame = W)` mean, which §1.3 provides.
  - Rule 5 freezes the list "at that step's v", and v is a `get_frontiers` output.
  - No operation, type, frame or unit is changed, so §10 is not triggered.
- **The id rule fits CL-17.** §1.3 gives equal ids for equal cell sets and states that ids are not equal across robots. So the index (o, f), with o in the key, is the right one. Ids are SHA-256 digests, so (o, f) is unique within a round.
- **One gap, not a contradiction (R5-54).**
  - The d_f calibration maps "each cell centre of a cluster", but `get_frontiers` returns only the id, centroid, size and v, not the cluster's cells.
  - The cells can be recomputed offline from `get_fused_map` at the same v by the §1.3 frontier rule, which is deterministic given L_free, L_occ and the minimum size. The text should say so.
  - Otherwise a builder may add a cell-list output, which would be a 1.1 change under §10.
- **Two stale references in SOFTWARE_INTERFACES, for the orchestrator at the record (part of R5-54).**
  - The `get_frontiers` row still points to "proposed CL-17, as amended in change note §8.2".
  - The §10 table row for IMapProvider still says "It counts as frozen again only after ROLE5 gives PASS on the second revision", although DECISION_LOG 83 froze it.
  - Both are reference updates. Whether a reference update in a frozen row needs a version step is for the orchestrator to decide under §10. The reviewer reads it as no change of contract.

### C.4 D4 and hard rule 2

- **D4 is not reopened.**
  - D4 fixes "CBBA for allocation". CL-17 keeps CBBA with L_b = 1, learned bids and bid freezing.
  - For content tasks, the [Choi2009] update, reset and leave rules are unchanged.
  - For frontier tasks, consensus per index becomes trivial (single writer), and all contention passes through rule 3. That is an extension for coupled indices, stated as such. The [ESTABLISHED] claim is narrowed (rule 9), not silently extended.
  - Synchronised rounds change how rounds start, which TASK_ALLOCATION §3 leaves open and D4 does not address.
- **Hard rule 2 holds.**
  - The schedule (k_r) is run configuration, identical on every robot, as the common bid offset of TASK_ALLOCATION §2 is.
  - No robot starts, announces or closes a round for another.
  - A robot cut off from all others keeps running rounds on its own step counter, which fits D26 offline operation.
  - On hardware the schedule needs synchronised clocks. Rule 5 marks how to obtain them without a master as [OPEN] for P11, which is honest. "To within one step" is a plausible sufficient condition, not a derived one. It belongs to that P11 item and is not a finding now.
- **A behavioural consequence the text does not state (R5-53).**
  - Freezing until k_{r+1} means that a robot whose award completes mid-round idles until k_{r+1}.
  - A task created mid-round, such as a verify task from M21 or an assist task from M24 after a failure, waits until k_{r+1}.
  - FAILURE_RECOVERY §4 asks for re-auction "via CBBA" and sets no deadline, so the delay is not a contradiction. But the spacing of (k_r) sets its size, and the text gives no criterion for that spacing.

### C.5 H-CL17 (ii) under rules 2, 3, 6 and 8

**Valid.**
1. *Every converged replica holds each originator's latest entry.*
   - Under rule 2 only o writes (o, f), and every write raises s_o. So o's own replica carries the largest (r, s_o) for its key.
   - Suppose that at a fixed point (rule 8) some replica differs from o's. On a path from o to that replica, some link then joins two replicas that differ. The exchange over that link changes the one with the smaller (r, s_o), which contradicts the fixed point.
   - The argument needs connectivity. It also needs that no receiver rejects o's well-formed entries, and rule 2 rejects only malformed ones.
2. *No held award is outbid at a fixed point.* By rule 3, i checks its held frontier award after every merge and releases it if it is outbid. Whether an award is outbid depends only on the table and the frozen bids. So an outbid held award is released in the next exchange, which changes i's own entry and contradicts the fixed point.
3. *No conflicting pair is held.* Take two conflicting held awards (i, f) and (j, f′). Both sides evaluate rule 3 on the same carried float64 centroids, so the relation is symmetric. By rule 6 exactly one of the two is outbid, which contradicts step 2.

The argument covers fixed points only. Whether a fixed point is reached within D_round is H-CL17 (i), which stays empirical (CL-3). C.8 agrees: in 80 000 message-passing runs, every run reached a fixed point, and no fixed point held a conflicting frontier pair or a duplicated content award. This is evidence on small instances, not a proof.

### C.6 Tests and buildability

- **u1 to u11 are buildable on the existing synchronous harness**, once ROLE2's M22 points 1, 4, 5 and 20 are done, with test doubles for the frontier lists.
  - u9 also needs a way to tell M22 that o's failure has been DECIDEd, or that o's CommLoss T_hold has elapsed. M24 is not built in P3, so the test injects these events.
  - The M22 input that receives these events is not named yet. That is an M22 detail, not a finding.
- **Gaps (R5-55, Low).**
  - **u8 assertion.** "Exactly one award per conflicting pair remains" holds for two robots, but not in general.
    - Example with d_f = 1: k (bid 0.9) at x = 0, i (0.6) at x = 0.9, j (0.3) at x = 0.45. j conflicts with both i and k, and i conflicts with k.
    - After reconnection k keeps its award, and i and j both lose theirs. The pair (i, j) then holds zero awards.
    - The assertion should be "at most one".
  - **Mixed bundle.** No unit case covers it: a robot released from a frontier task outbids a content-task holder, which then bids again. Rule 9 names this round as new ground.
  - **Content-task duplicates.** The integration test does not count them, although rule 9 keeps an [ESTABLISHED] claim for content tasks and the mixed bundle is new. A count (5), content tasks held by two robots in a converged round, must be 0. It would test that claim directly.
  - **u9 topology.** u9 must run on a line i–j–o in which j's drop comes after i's. Otherwise it cannot detect R5-52.
- **The integration test is sufficient for H-CL17 (ii)** (count (2) = 0), apart from the content-task count above. Counts (1), (3) and (4) are reported as evidence, which fits hypotheses (i) and (iii).

### C.7 Invented numbers

- **None.**
  - D_round is class R, set by the orchestrator in a DECISION_LOG entry, with no value (rule 8).
  - The count (3) tolerance is class R, pre-registered before the evaluation, with no value.
  - d_f is calibrated and has no value.
  - The 1:1 weighting is tagged [PROPOSED], with its reason.
- **k_r has no value, but the text does not state its class.** Rule 5 says only "part of the run configuration". Class R appears only in DECISION_LOG 84. ERROR_CONFIG_LOGGING §3.2 allows class R for an "experimental condition", which fits, but the text should say so itself (R5-53).
- **Other numerals:**
  - 0 in "count (2) = 0", which is exact by H-CL17 (ii);
  - "at least one ground-truth cell", the minimal overlap;
  - "within one step", a P11 item marked [OPEN] (C.4);
  - the 1:1 ratio.

  The values in the reviewer's script are test inputs, not project parameters.

### C.8 The phantom blocker under message passing, and rule 7

The reviewer script (C.10) implements rules 1 to 3, 5, 6 and 8 as message passing.
- Each robot keeps its own table.
- Each exchange sends whole tables over the links. Each robot then merges, runs the rule 3 release check, and runs the L_b = 1 bundle over its own frontier tasks and the content tasks (CBAA max-bid merge).
- Two frontier merges are compared: M22's max-bid merge, and CL-17's (r_o, s_o) merge.
- Each run can start with lossy exchanges, in which each directed message is delivered with probability p. It then runs full exchanges until one changes no replica.

- **The (r_o, s_o) merge removes the phantom blocker.** On a triangle and on a line, lossless and lossy, the script finds:
  - no phantom entry and no robot idled by a phantom;
  - no conflicting frontier pair and no duplicated content award at a fixed point.

  With the max-bid merge, the fixed points hold 7 084 to 10 920 phantom entries per 20 000 runs. Between 50 and 81 robots per 20 000 runs end idle although the originators' own entries would not block them.
- **u7 is reproduced.** The max-bid merge leaves i idle. The (r_o, s_o) merge lets i take f after 4 exchanges.
- **Rule 7 as a one-shot drop does not work through a relay (R5-52).**
  - Take a line i–j–o. o holds an award that blocks i's task, and o then fails. i's DECIDE or T_hold fires two exchanges before j's.
  - i drops o's entries. In the next exchange j re-sends them, because a message carries the whole table. i inserts them again, since it holds nothing for (o, f).
  - When j later drops them too, i still holds them, and i stays idle for the rest of the round.
  - With a filter instead (ignore o's entries while o is DECIDEd failed), i takes its task at once.
- **The CommLoss half of rule 7 contradicts FAILURE_RECOVERY §4 (R5-51).**
  - FAILURE_RECOVERY §4 says that under CommLoss, j "is assumed to continue autonomously (D26). Its *unstarted* tasks are re-auctioned after T_hold. Started tasks stay with j to avoid duplicate effort."
  - A held frontier award is the task o is pursuing. Rule 7 drops it at T_hold and cites FAILURE_RECOVERY for the drop. So i may take a conflicting frontier while o is still on its way, which is the duplicate pursuit that §4 is there to prevent.
  - TASK_ALLOCATION §5 ("or after T_hold for CommLoss") is looser than FAILURE_RECOVERY §4. CL-17 inherits that inconsistency and settles it one way without saying so.
  - The reviewer's own R5-42 remediation ("Apply TASK_ALLOCATION §5 (DECIDE or T_hold) to peer frontier entries") caused this, and ROLE2 followed it.
- **Shape of a fix [PROPOSED], for ROLE2.**
  - Within a round, i ignores every frontier entry of o, direct or relayed, from o's "failed" DECIDE until a "recovered" DECIDE or a heartbeat from o (FAILURE_RECOVERY §3 and §4).
  - Under CommLoss, o's held award counts as started and stays until k_{r+1}, where rule 5 clears it.
  - From the next round on, a still-partitioned o is unknown to i's component, which allocates independently (TASK_ALLOCATION §5). Any duplicate pursuit across the partition is counted in M-TAE (a).
  - u9 runs on the line i–j–o, with staggered drops.

### C.9 New findings

Register shape, for ROLE6 to copy into [FINDINGS_REGISTER](FINDINGS_REGISTER.md).

| ID | Raised | Stage | Severity | Finding | What remains | Status |
|---|---|---|---|---|---|---|
| R5-51 | 2026-12-10 | P3 CL-17 final text review (`f04d319`) | Minor | CL-17 rule 7 drops all of o's frontier entries when o's CommLoss T_hold elapses, and cites FAILURE_RECOVERY for it. FAILURE_RECOVERY §4 re-auctions only *unstarted* tasks under CommLoss and keeps started tasks with o "to avoid duplicate effort". A held frontier award is o's started task, so rule 7 allows the duplicate pursuit that §4 forbids. TASK_ALLOCATION §5 is looser than §4, and CL-17 settles the inconsistency without stating it. The reviewer's R5-42 remediation caused it | ROLE2: in rule 7, drop o's entries only on the "failed" DECIDE. Under CommLoss, keep o's held award until k_{r+1}, where rule 5 clears it. State that from the next round on a still-partitioned o is unknown to i's component (TASK_ALLOCATION §5), and that duplicate pursuit across the partition counts in M-TAE (a). Alternatively, state the deviation from FAILURE_RECOVERY §4 as part of CL-17, with its reason | open |
| R5-52 | 2026-12-10 | P3 CL-17 final text review (`f04d319`) | Minor | Rule 7's "i drops every frontier entry of o" reads as a one-shot deletion. A relay j whose DECIDE or T_hold fires later re-sends o's entries in its whole-table message, and i inserts them again. The phantom blocker returns and stays for the rest of the round. The reviewer script reproduces this on a line i–j–o: with a one-shot drop i stays idle after both drops, and with a filter i takes its task (C.8). Test u9 as written does not fix the topology, so it can pass while the defect is present | ROLE2: state the drop as a filter. i ignores o's frontier entries, direct or relayed, from the DECIDE until a "recovered" DECIDE or a heartbeat from o (FAILURE_RECOVERY §3 and §4). ROLE1: in P3_BRIEFS row 6, u9 runs on the line i–j–o with j's drop after i's | open |
| R5-53 | 2026-12-10 | P3 CL-17 final text review (`f04d319`) | Minor | Rules 5 and 8 leave the round timing underdetermined. (a) D_round counts exchanges and k_r counts steps, and no rule says how many exchanges run per step. So "the schedule must leave at least D_round exchanges between k_r and k_{r+1}" cannot be checked. (b) A robot whose award completes mid-round idles until k_{r+1}, and a task created mid-round (verify from M21, assist from M24) waits until k_{r+1}. The text states neither consequence and gives no criterion for the spacing of (k_r). (c) The text does not state the class of (k_r); class R appears only in DECISION_LOG 84 | ROLE2: state the number of exchanges per step, or that D_round is checked in steps. State the mid-round idle time and task wait as consequences, counted in M-TAE (b). State (k_r) as class R, an experimental condition (ERROR_CONFIG_LOGGING §3.2). ROLE1: when setting (k_r), record the trade-off it fixes: idle time and task wait against the share of rounds that converge within D_round. No value is needed now | open |
| R5-54 | 2026-12-10 | P3 CL-17 final text review (`f04d319`) | Low | (a) The d_f calibration maps "each cell centre of a cluster", but IMapProvider 1.0 `get_frontiers` returns no cell lists. The text does not say how M25 obtains them, and a builder could add an output, which is a 1.1 change under §10. (b) At the record, two references in SOFTWARE_INTERFACES go stale. The `get_frontiers` row points to "proposed CL-17, as amended in change note §8.2". The §10 row for IMapProvider still says it counts as frozen only after a ROLE5 PASS, although DECISION_LOG 83 froze it | ROLE2: state in the d_f paragraph that the cell sets are recomputed from `get_fused_map` at the frozen v by the §1.3 frontier rule, so no interface change is needed. ROLE1, at the record: update the two references, and decide under §10 whether a reference-only update needs a version step | open |
| R5-55 | 2026-12-10 | P3 CL-17 final text review (`f04d319`) | Low | Test gaps. (a) u8 asserts "exactly one award per conflicting pair". With three robots, both members of a pair can lose to a third (example in C.6), so the assertion should be "at most one". (b) No unit case covers the mixed bundle, where a robot released from a frontier task outbids a content-task holder. (c) The integration test counts no content-task duplicates, although rule 9 keeps an [ESTABLISHED] claim for them inside the new mixed bundle | ROLE2 with ROLE1 (P3_BRIEFS row 6): change u8 to "at most one". Add u12 for the mixed bundle. Add an integration count (5), content tasks held by two robots in a converged round, with pass = 0 | open |

### C.10 Commands and real output

All commands ran at `4debf1b`, with the working tree clean apart from the untracked `.claude/agents/` and `.claude/roles/`. The line shortened with "..." is marked.

```
$ git show --stat f04d319 | tail -2
 docs/handoffs/CL17_M22_CHECK.md | 57 +++++++++++++++++++++++++++++++++++++++++
 1 file changed, 57 insertions(+)
$ git diff --stat 7f5dbe5 HEAD -- implementation/SOFTWARE_INTERFACES.md
(no output)
$ grep -n "Started tasks" mathematical_model/FAILURE_RECOVERY.md
48:| **CommLoss** | j is assumed to continue autonomously (D26). Its *unstarted* tasks are re-auctioned after T_hold. Started tasks stay with j to avoid duplicate effort. ...
```

The script is one file in `$TMPDIR` (`cl17_mp.py`), run with `code/.venv/bin/python -I`. Its test inputs are:
- three robots, each with one to three own frontier tasks, and zero to two shared content tasks;
- centroids uniform in [0, 10]²;
- bids uniform in [0, 1], or a forced tie at 0.5;
- d_f uniform in [0.5, 4].

"lossy = n" means n exchanges in which each directed message is delivered with probability p, followed by full exchanges up to a fixed point. "idle-due-to-phantom" counts robots with no award that would have an own task to take if judged on the originators' own entries. These values are test inputs, not project parameters.

```
max triangle p=1.0 lossy= 0: trials=20000 not-converged=0 conflicting-frontier-pairs=0 phantom-entries=10374 idle-due-to-phantom=73 content-dups=0 max-exchanges=4
max line     p=1.0 lossy= 0: trials=20000 not-converged=0 conflicting-frontier-pairs=0 phantom-entries=10920 idle-due-to-phantom=81 content-dups=0 max-exchanges=6
max triangle p=0.5 lossy=10: trials=20000 not-converged=0 conflicting-frontier-pairs=0 phantom-entries=9260 idle-due-to-phantom=66 content-dups=0 max-exchanges=3
max line     p=0.3 lossy=20: trials=20000 not-converged=0 conflicting-frontier-pairs=0 phantom-entries=7084 idle-due-to-phantom=50 content-dups=0 max-exchanges=5
seq triangle p=1.0 lossy= 0: trials=20000 not-converged=0 conflicting-frontier-pairs=0 phantom-entries=0 idle-due-to-phantom=0 content-dups=0 max-exchanges=6
seq line     p=1.0 lossy= 0: trials=20000 not-converged=0 conflicting-frontier-pairs=0 phantom-entries=0 idle-due-to-phantom=0 content-dups=0 max-exchanges=8
seq triangle p=0.5 lossy=10: trials=20000 not-converged=0 conflicting-frontier-pairs=0 phantom-entries=0 idle-due-to-phantom=0 content-dups=0 max-exchanges=3
seq line     p=0.3 lossy=20: trials=20000 not-converged=0 conflicting-frontier-pairs=0 phantom-entries=0 idle-due-to-phantom=0 content-dups=0 max-exchanges=5
u7 chain, max-bid merge: i holds, exchanges: (None, 2)
u7 chain, (r,s) merge:   i holds, exchanges: (('F', 0), 4)
rule 7 one-shot drop: i holds after own drop, after j's drop: (None, None)
rule 7 filter drop:   i holds after own drop, after j's drop: (('F', 0), ('F', 0))
```

"max-exchanges" includes the final exchange that changes nothing. After a lossy phase, it counts only the exchanges that follow that phase.

doccheck at `4debf1b`, before this section: 10 PASS lines, exit 0. The output after this section and E71 were written is in E71 of [CONSISTENCY_AUDIT](../../reports/CONSISTENCY_AUDIT.md).
