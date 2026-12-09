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
