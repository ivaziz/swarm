# ROS 2 / Gazebo Migration Plan (Phase 11)

> Design specification for Phase 11. **No code.** Packages, nodes and interfaces are described here and in [ROS2_INTERFACE_CONTRACTS](ROS2_INTERFACE_CONTRACTS.md). They are implemented only after supervisor approval of the mathematical model (CLAUDE.md rule 3). New content is **[PROPOSED]** unless tagged otherwise.

**Linked decisions:** D1 (identical robots), D15 (C-SLAM), D17 (structured communication), D21, D24–D26, CL-1, CL-5. **Roadmap:** [IMPLEMENTATION_ROADMAP](IMPLEMENTATION_ROADMAP.md) Phase 11.

## 1. Goal

Run the same intelligence architecture on a realistic robotics stack, and replicate a reduced set of key experiments (selected after Phase 10) to assess the sim-to-sim gap. [APPROVED scope, roadmap P11]

## 2. Toolchain (verified 2026-11-22, re-confirm at Phase 11 start)

| Component | Choice | Verified facts | Source |
|---|---|---|---|
| ROS 2 distribution | **Lyrical Luth** (LTS) | Released May 22, 2026. EOL May 2031. Tier 1: Ubuntu 26.04 (Resolute) amd64 and arm64. Python 3.12–3.14. | S1, S2 |
| Gazebo | **Jetty** (LTS) | Gazebo's table lists Jetty as the recommended release for Lyrical. Jetty: released September 2025, EOL May 2031, LTS. The Lyrical platform table lists Gazebo Jetty for Ubuntu Resolute. | S2, S3 |
| Navigation | Nav2, `lyrical` branch | The repository has a `lyrical` branch and lists Lyrical source and Debian builds. `NavigateToPose` and `ComputePathToPose` exist on that branch. | S4 |
| Middleware | `rmw_fastrtps_cpp` (default in Lyrical, Tier 1) with one ROS domain per robot | Lyrical's default RMW is `rmw_fastrtps_cpp`. Fast DDS, Cyclone DDS, Connext and Zenoh RMWs are all Tier 1 in Lyrical. | S2 |
| C-SLAM | Swarm-SLAM (preferred candidate [Lajoie2024]), conditional | See §2.2. | S7, S8 |

**Fallback pair:** ROS 2 Jazzy Jalisco (LTS, released May 23, 2024, EOL May 2029) with Gazebo Harmonic (LTS, EOL May 2029). Gazebo lists Harmonic as the recommended release for Jazzy [S1, S3]. The fallback is used if the C-SLAM port (§2.2) proves materially easier on Jazzy. Both choices satisfy [TECHNOLOGY_STACK](TECHNOLOGY_STACK.md) §2 ("Jazzy Jalisco or newer LTS").

**Rejected:** Kilted Kaiju (EOL November 2026 in REP 2000 [S11], December 2026 in the ROS 2 documentation table [S1]. Either way it ends before Phase 11). Humble (EOL May 2027 [S1], and the Gazebo table pairs it with Fortress, EOL May 2027 [S3]).

### 2.1 Middleware choice

| Option | Assessment |
|---|---|
| Fast DDS, one domain per robot, emulator between domains (**chosen**) | Default RMW, no extra infrastructure. Domain separation removes middleware discovery between robots, so the channel model is the only path ([ROS2_INTERFACE_CONTRACTS](ROS2_INTERFACE_CONTRACTS.md) §1, §6). |
| Shared domain with discovery limited by `ROS_AUTOMATIC_DISCOVERY_RANGE` / `ROS_STATIC_PEERS` | On a single host, all robots would still discover each other. These variables are not supported by `rmw_zenoh` [S10]. Rejected for simulation. |
| `rmw_zenoh_cpp` | Tier 1 in Lyrical [S2]. By default, sessions discover each other through a Zenoh router, and multicast scouting is disabled [S5]. A single shared router would be a central infrastructure point. Peer mode with multicast scouting avoids the router [S5]. Kept as an option for a physical deployment, which is not planned. |

### 2.2 C-SLAM framework status (input to COLLABORATIVE_SLAM §8)

| Criterion | Swarm-SLAM | Kimera-Multi | DOOR-SLAM |
|---|---|---|---|
| ROS version | ROS 2. The start-up instructions use **ROS 2 Foxy** (EOL June 20, 2023 [S1]). No documented Jazzy or Lyrical support found. | ROS 1 (catkin, Melodic/Noetic in README) | ROS 1 (catkin, Melodic/Noetic in README) |
| Last push to main repository | 2025-04-10 | 2025-01-28 | 2023-03-14 |
| Licence (GitHub metadata) | MIT | not reported by the GitHub API | MIT |
| Notable dependencies | GTSAM (4.1.1 tested), conda Python environment, Teaser++ for lidar, torch not needed for lidar-only use | — | — |

Sources: S7, S8 and the Kimera-Multi and DOOR-SLAM GitHub repositories (https://github.com/MIT-SPARK/Kimera-Multi, https://github.com/MISTLab/DOOR-SLAM), accessed 2026-11-22.

**Consequence.** Swarm-SLAM remains the only ROS 2 candidate, but a port from Foxy to Lyrical (or Jazzy) is required. It is a schedule risk owned by the SLAM sub-team. [PROPOSED] **Mitigation:** Swarm-SLAM runs in its own container per robot, and the intelligence layer only sees `IMapProvider`. If the port is not working by the P11.4 gate, the Phase 1–10 C-SLAM emulator ([COLLABORATIVE_SLAM](../mathematical_model/COLLABORATIVE_SLAM.md) §9) is wrapped as a ROS 2 map adapter fed by Gazebo odometry and lidar. The mission then runs end-to-end, and the real-C-SLAM gap is reported as a limitation. The framework selection itself remains a [SUPERVISOR] / team decision (COLLABORATIVE_SLAM §8).

## 3. Workspace Architecture

### 3.1 Packages

| Package | Kind | Responsibility | Modules |
|---|---|---|---|
| `swarm_interfaces` | Interface definitions | `RadioFrame`, map-adapter topics and services ([ROS2_INTERFACE_CONTRACTS](ROS2_INTERFACE_CONTRACTS.md)) | — |
| `swarm_intelligence` | Per-robot node (Python, reuses the Phase 2–9 stack) | All individual, social and communication intelligence, plus the radio transport | M05–M22, M24 |
| `swarm_perception` | Per-robot node | Detection pipeline, stage scores, calibrated LLR | M01 |
| `swarm_map_adapter` | Per-robot node | `IMapProvider` over the C-SLAM framework. Fused map, frontiers, risk/accessibility layer, anchor re-derivation | M03 (and the M02 adapter) |
| C-SLAM framework (external, Swarm-SLAM or emulator wrapper) | Per-robot nodes | Local SLAM, inter-robot loop closures, pose-graph optimisation | M02 |
| `swarm_state` | Per-robot node | Odometry fusion, battery (Phase 1 energy model for parity), health, status | M04 |
| Nav2 (external) plus `swarm_risk_layer` | Per-robot Nav2 stack plus a costmap layer | Planning, control, risk-aware cost | M23 |
| `swarm_sim` | **Simulation-only** | Gazebo world and robot model, radio emulators, fault and partition scheduler, ground-truth recorder | Environment, M25 ground truth |
| `swarm_eval` | Offline | rosbag2 and log ingestion, metric extraction with the same metric code as Phases 1–10 | M25 |
| `swarm_bringup` | Configuration | Per-robot and per-scenario launch descriptions and parameters | — |

### 3.2 Module-to-node mapping and process layout

| Module | Node (per robot, namespace `/r<i>`) | In-process with | Justification |
|---|---|---|---|
| M01 | `perception` | — | Runs at camera rate and may use a GPU. Failure isolation: a perception crash raises a health flag (M24) instead of killing the intelligence. |
| M02 | C-SLAM framework nodes | — | External framework with its own threading and inter-robot traffic. |
| M03 | `map_adapter` | M02 adapter | Heavy grid computation (CS-2) and frontier extraction. SF-3 applies 𝕌^map first, so a version-stamped snapshot read at the step boundary is sufficient. Coupling to the intelligence is through versions, not per-call latency. |
| M04 | `state` | — | Sensor-rate filtering, independent of decision timing. |
| M05–M18, M20–M22, M24 | `intelligence` | each other | SF-3 imposes a fixed, acyclic update order on one internal state ξ_i (M05 owns it). Splitting these modules into ROS nodes would replace synchronous calls by asynchronous messages with nondeterministic callback order, which breaks SF-3 and the independence invariants (I1)–(I3). It would also serialise shared state. The modules run in one process exactly as in the Python simulator. |
| M19 | `intelligence` | M05–M18, M20–M22, M24 | M10 needs the current budget and profile h from M19 synchronously (MO-1). CR-2's c^int multiplies confidence before trust (M11). The ACK bookkeeping (CR-1) shares state with M10's usefulness learning (KS-6). M19 exposes only `radio/tx` and `radio/rx` to ROS. |
| M23 | Nav2 servers plus `swarm_risk_layer` | — | Standard Nav2 deployment. The intelligence calls it through actions ([ROS2_INTERFACE_CONTRACTS](ROS2_INTERFACE_CONTRACTS.md) §7.2). |
| M25 | Logging tap inside every node, rosbag2 recorders, `swarm_eval` | — | Read-only. Logs are local per robot and collected after runs. |

**Intelligence node execution model.** [PROPOSED] A single-threaded executor and one timer at the simulation step Δt (sim time). Radio frames, observations and map updates received between two ticks are buffered. At the tick they are processed in a deterministic order: sorted by (source class, sender, seq), then the SF-3 update order runs. This reproduces the Python simulator's step semantics and removes callback-order nondeterminism inside the node. Nondeterminism remains between processes (§5.5).

### 3.3 Namespacing and domains

Each robot i has namespace `/r<i>` and its own ROS domain D_base + i. Gazebo, the radio emulators, the partition scheduler and the ground-truth recorder live in the simulation-only domain D_base, plus emulator endpoints in the robot domains. Details and the non-master audit: [ROS2_INTERFACE_CONTRACTS](ROS2_INTERFACE_CONTRACTS.md) §2, §6. All three robots run identical packages and parameters, except robot id, seed ζ_i and initial pose (D1, II-1).

### 3.4 Lifecycle (managed) nodes

[PROPOSED] `perception`, `map_adapter`, `state` and `intelligence` are managed nodes with the standard lifecycle states [S6]. Each robot has its **own** lifecycle manager (as Nav2 does per robot), so there is no team-level manager.

| Transition | `intelligence` behaviour |
|---|---|
| configure | Load ξ_{i,0}, seed ζ_i, parameters. Open local logs. |
| activate | Start the step timer and the radio. |
| deactivate | Stop sending and acting, keep state. Used to inject a **permanent failure** (the robot goes silent, peers must detect it through FR-1). |
| cleanup / reconfigure | Reset to ξ_{i,0} between episodes. |
| shutdown | Flush logs. |

Fault injection never edits a robot's state and never calls into robot nodes from outside. A comm dropout of length L_drop is injected in the emulators (ℓ_{ij} = 0). A faulty peer is configured at launch (corruption at rate p_fault inside its own M01 output). A permanent failure is a launch-time schedule inside the failing robot's **own** lifecycle manager: at the scheduled sim time it deactivates its own nodes and its velocity output stops.

## 4. Inter-Robot Communication

All contracts (envelope, payloads for every D17 type including ACK with ΔR_j^obs, PROPOSE with key, ballot and last-decided ballot, VOTE, DECIDE, RETRACT, MEETING_REQUEST, LEX_INTRO and anti-entropy summaries with contiguous vector clocks), QoS choices and the channel emulator are specified in [ROS2_INTERFACE_CONTRACTS](ROS2_INTERFACE_CONTRACTS.md). Summary:

- One `RadioFrame` envelope per D17 message, with bytes identical to the Python simulator.
- Reliable, lossless intra-host hops. All loss, delay and partitions come from the emulated channel model, seeded per directed link.
- One content-blind emulator per receiving robot. No central relay, and no process that holds team knowledge.
- The C-SLAM map channel is forwarded through the same emulators, type-agnostically.

## 5. Simulation Requirements

### 5.1 World

| Requirement | Minimal variant | Extended variant |
|---|---|---|
| Urban layout | SDF worlds exported from the **same seeded procedural generator** as the Python test maps (block grid, street widths, parking lots, alleys, occluders; [EXPERIMENTAL_DESIGN](../experiments/EXPERIMENTAL_DESIGN.md) §3), so each Gazebo map has a Python twin | Added clutter and textures for visual place recognition |
| Building geometry for the channel model | Static footprint polygons exported alongside the SDF and read by the emulators for line of sight | — |
| Vehicles | Placed by the same region-class distributions. Each target and decoy has a colour and a plate texture. | Several vehicle meshes per class |
| Decoys | Same mesh and colour as a target, different plate, or similar plate prefix | Partial occlusion and parking angle variation |
| Map layouts | Grid-like urban and irregular urban | Dense occlusion |

### 5.2 Robot model and sensors

Three identical differential-drive robots (D1), matching the Phase 1 kinematics and energy model.

| Sensor | Gazebo sensor type (gz-sensors [S9]) | Used by | Note |
|---|---|---|---|
| 3-D lidar | GPU Lidar | M02, M03, Nav2 | Swarm-SLAM's lidar pipeline is documented for lidar generally. Whether 2-D lidar is supported is not stated [S8], so a 3-D lidar is the safe choice. [OPEN] |
| RGB camera | Camera | M01 | Plate and appearance stages |
| IMU | IMU | M04, M02 | — |
| Wheel odometry | Gazebo differential-drive system | M04, M02 | — |
| Detection shortcut (minimal variant only) | Bounding Box Camera or Logical Camera | M01 | Gives ground-truth detections. Stage scores are then drawn from the calibrated MAV-2a model, as in the Python simulator. This removes detector-training risk but does not test real perception. |

**Perception recalibration.** In the extended variant, MAV-2a/b are recalibrated on rendered vehicles (calibration set disjoint from evaluation worlds), using the Phase 1 calibration procedure.

### 5.3 Ground truth and metrics

Gazebo ground-truth poses and target states go only to the simulation domain (emulators, M25 recorder). Metric code is shared with Phases 1–10 (`swarm_eval` reads the same log schema). Metric isolation (M25) is preserved: no robot node subscribes to the simulation domain.

### 5.4 Compute estimates

[HYPOTHESIS] Planning ranges from engineering judgement. They are **not measured** and are replaced by measurements in P11.2 and P11.3.

| Component | Planning range | Method to replace it |
|---|---|---|
| Gazebo server with rendering for 3 cameras and 3 lidars | 2–4 CPU cores plus one GPU | Run the world with 1, 2, 3 robots, record real-time factor (RTF), CPU and GPU load. Fit load as linear in robot count. |
| C-SLAM per robot | 1–2 cores, several GB of RAM | Run one robot on a recorded bag, measure CPU, RAM and optimisation time per loop closure. |
| Nav2 per robot | about 1 core | Measure with the reference planner and controller at the configured rates. |
| Perception per robot | 1 core (shortcut) up to one GPU share (detector) | Profile per frame at the configured camera rate. |
| Intelligence per robot | under 1 core | Profile with the Phase 9 configuration. The step rate is low relative to sensor rates. |
| Total | about 8–16 cores, 16–32 GB RAM, one discrete GPU | Sum of measured components plus 25 % headroom. If RTF drops below the threshold chosen in P11.3, reduce sensor rates first, then distribute robots across machines (each robot's domain on its own host, emulators unchanged). |

Running at RTF < 1 is acceptable because all timing uses sim time. RTF is logged per run.

### 5.5 Determinism limits versus the Python simulator

| Aspect | Python simulator (Phases 1–10) | ROS 2 / Gazebo (Phase 11) |
|---|---|---|
| Repeatability | Bit-identical logs for an identical seed (P1 acceptance) | **Not bit-identical.** Sources: process scheduling across many nodes, DDS delivery timing between processes, sensor rendering, multithreaded C-SLAM optimisation, Nav2 controller timing relative to sim time. |
| Controlled randomness | All streams seeded | Seeded: world generator, emulator per-link RNG, partition and fault schedules, robot seeds ζ_i. Not controlled: inter-process timing. |
| Step semantics | Synchronous step | Approximated by tick-boundary buffering and sorted processing inside the intelligence node (§3.2). |
| Anchor test | — | **Lockstep replay test:** inputs recorded from the Python simulator, fed to the intelligence node through the adapters with the node driven tick by tick, must give bit-identical decisions. Bit identity is required only when the Python reference run is produced inside the Phase 11 image (same Python, NumPy and BLAS builds). A reference produced elsewhere is compared with the tolerances of [TESTING_STRATEGY](TESTING_STRATEGY.md) §5. This proves that differences in full runs come from the robotics stack, not from the port. |

[PROPOSED] Non-determinism is quantified, not hidden: K repeated runs with the same seed estimate the run-to-run variance component, which is reported next to the between-seed variance. Replication is judged statistically ([STATISTICAL_ANALYSIS](../experiments/STATISTICAL_ANALYSIS.md)), never by bit identity.

## 6. Key Migration Issues

| Issue | Plan |
|---|---|
| Timing (asynchronous ROS vs. deterministic simulator) | Sim time, tick-boundary processing, seeded emulator, lockstep replay test, repeated-seed variance (§5.5). More seeds. |
| Real C-SLAM uncertainty and failures | Expose the framework's covariances through `IMapProvider`. Test with injected false loop closures. Emulator fallback (§2.2). |
| C-SLAM ROS 2 version gap | Swarm-SLAM documented for Foxy only. Port in a container, gate at P11.4 (§2.2). |
| Perception likelihoods | Recalibrate MAV-2a in Gazebo (rendered vehicles), or use the minimal detection shortcut (§5.2). |
| Inter-robot comms in simulation | Per-robot domains plus per-receiver content-blind radio emulators ([ROS2_INTERFACE_CONTRACTS](ROS2_INTERFACE_CONTRACTS.md) §6). |
| Compute load (3 robots + Gazebo + SLAM on one machine) | Measure (§5.4). Reduce sensor rates. Distribute robots across machines. |
| Clock offsets of real robots | Optional per-robot offset within ±δ_clk ([ROS2_INTERFACE_CONTRACTS](ROS2_INTERFACE_CONTRACTS.md) §6.3). |

## 7. Integration Plan (P11 steps)

Each step has a gate. A step starts only when the previous gate passes. The roadmap acceptance criterion ("the full mission runs end-to-end in Gazebo with three robots, selected metrics reported side by side with simulation results") is met at P11.7 and P11.9. Testing per the roadmap: launch tests and scenario tests.

| Step | Work | Acceptance criterion |
|---|---|---|
| P11.0 Toolchain freeze | Re-verify §2 against the official sources. Build one container image per role. Record exact package versions. | All chosen releases are still supported for the planned Phase 11 duration. Versions recorded in the reproducibility record ([REPRODUCIBILITY](../experiments/REPRODUCIBILITY.md)). |
| P11.1 Interfaces | Implement `swarm_interfaces` from [ROS2_INTERFACE_CONTRACTS](ROS2_INTERFACE_CONTRACTS.md). | Byte-parity test passes (contracts §9). Interface versions match SOFTWARE_INTERFACES. |
| P11.2 Single robot | World export from the generator, robot model, sensors, `state`, Nav2 with the risk layer, map adapter on the emulator backend. | Launch test: all nodes reach the active state. The robot reaches K random goals in a test world. RTF and per-component load measured (§5.4). |
| P11.3 Three robots and radio | Per-robot domains, three emulators, partition scheduler, ground-truth recorder. | Graph audit passes. Zero hop loss. Channel statistics match the configured model within sampling error (contracts §9). Heartbeat-only run: M24 classifies a scheduled L_drop dropout as CommLoss. |
| P11.4 C-SLAM | Integrate the ported Swarm-SLAM behind `IMapProvider`, or decide the emulator fallback (§2.2). | IMapProvider contract tests pass. An injected false loop closure is rejected or raises covariance. M-MAPC and reconnection time-to-consistent-map computed on a partition scenario. Gate decision recorded in DECISION_LOG. |
| P11.5 Perception | Minimal detection shortcut, then (if adopted) the detector with MAV-2a/b recalibration. | Calibration curves on a held-out world set. LLR reliability within the Phase 1 tolerance. |
| P11.6 Intelligence | Wrap the Phase 2–9 stack in the `intelligence` node and lifecycle. | Lockstep replay test passes: bit-identical against a reference produced in the Phase 11 image, otherwise within TESTING_STRATEGY §5 tolerances (§5.5). Phase 7 protocol property tests pass through the adapters. |
| P11.7 End-to-end mission | Full mission with three robots on the minimal world set. | **Roadmap acceptance:** the full mission runs end-to-end with three robots. No invariant violations logged by M05. All M25 metrics extracted. |
| P11.8 Fault scenarios | L_drop dropout, permanent failure (deactivate), faulty peer at p_fault. | Each scenario completes. FR-1 detection and recovery events appear in logs. No two contradictory DECIDE records for one key (NC-2 check). |
| P11.9 Replication | Selected experiments (§8), K repeated-seed runs. | **Roadmap completion:** replication report with Gazebo and Python results side by side, same statistical methods, power stated. |

## 8. Replication Experiments

A subset is chosen after Phase 10, typically H1 (full vs. B3), H3 (faulty peer), H6 (verification) and H7 (failure). Report Gazebo vs. Python-simulator results side by side, with the same statistical methods and fewer seeds (power stated). Each Gazebo world has a Python twin from the same generator seed (§5.1), so the comparison is paired per map. [PROPOSED]

## 9. Physical Robots (optional, not planned)

Out of scope unless hardware becomes available. If it does, add a safety review and a hardware-specific test plan. The radio QoS would switch to best effort ([ROS2_INTERFACE_CONTRACTS](ROS2_INTERFACE_CONTRACTS.md) §5), and the emulators would be removed.

## 10. Limitations and Open Issues

- Swarm-SLAM support for Lyrical or Jazzy is unverified, because only Foxy instructions were found. [OPEN]
- 2-D lidar support in Swarm-SLAM is not documented. [OPEN]
- The compute ranges in §5.4 are hypotheses until P11.2 and P11.3. [HYPOTHESIS]
- The emulator reproduces the Phase 1 statistical channel, not radio physics. [PROPOSED]
- Version facts in §2 are valid as of 2026-11-22 and are re-checked at P11.0.

## Sources (accessed 2026-11-22)

| Id | Source | What it supports |
|---|---|---|
| S1 | ROS 2 documentation, "Distributions" table (source: https://github.com/ros2/ros2_documentation/blob/rolling/source/Releases.rst, rendered at https://docs.ros.org/en/rolling/Releases.html) | Release and EOL dates of Lyrical, Kilted, Jazzy, Humble, Foxy |
| S2 | ROS 2 documentation, "Lyrical Luth Supported Platforms" and release page (source: https://github.com/ros2/ros2_documentation/tree/rolling/source/Releases/lyrical and Release-Lyrical-Luth.rst) | LTS, support until May 2031, Tier 1 platforms, default RMW, RMW tiers, Gazebo Jetty |
| S3 | Gazebo documentation, "Installing Gazebo with ROS" (https://gazebosim.org/docs/latest/ros_installation/) and "Releases" (https://gazebosim.org/docs/latest/releases/) | ROS–Gazebo pairing, Gazebo release and EOL dates |
| S4 | Nav2 repository (https://github.com/ros-navigation/navigation2): branch list, README build table, `nav2_msgs/action` on `lyrical` | Nav2 Lyrical support, action names |
| S5 | `rmw_zenoh` README (https://github.com/ros2/rmw_zenoh) | Router-based discovery by default, multicast scouting disabled by default, peer configuration |
| S6 | ROS 2 documentation, "Managed nodes" (source: https://github.com/ros2/ros2_documentation/blob/rolling/source/ROS-Framework/nodes/Working-with-nodes/Managed-Nodes.rst) | Lifecycle states |
| S7 | Swarm-SLAM repository (https://github.com/MISTLab/Swarm-SLAM) and GitHub metadata | ROS 2 packages, licence, last push |
| S8 | Swarm-SLAM start-up instructions (https://lajoiepy.github.io/cslam_documentation/html/md_startup-instructions.html) | ROS 2 Foxy, GTSAM 4.1.1, dependencies |
| S9 | gz-sensors README (https://github.com/gazebosim/gz-sensors) | Sensor types (Camera, GPU Lidar, IMU, Bounding Box Camera, Logical Camera) |
| S11 | REP 2000, "ROS 2 Releases and Target Platforms" (source: https://github.com/ros-infrastructure/rep/blob/master/rep-2000.rst, rendered at https://www.ros.org/reps/rep-2000.html), accessed 2026-11-23 | Kilted Kaiju support window May 2025 – November 2026 |
| S10 | ROS 2 documentation, "Improved Dynamic Discovery" (source: https://github.com/ros2/ros2_documentation/blob/rolling/source/Developer-Tools/Launch/Improved-Dynamic-Discovery.rst) | `ROS_AUTOMATIC_DISCOVERY_RANGE`, `ROS_STATIC_PEERS`, not supported by `rmw_zenoh` |

The contracts file cites its own sources C1–C5 (Nav2 actions, QoS, Domain ID, Swarm-SLAM README, `domain_bridge`).
