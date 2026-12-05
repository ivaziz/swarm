# Master Timeline

> University deadlines were not provided, so the timeline is expressed in **weeks after supervisor approval (W0)**. It must be mapped to the academic calendar once deadlines are known (Tier-2 action). Durations follow the roadmap complexity estimates, assuming the Swarm sub-team (2 engineers) and the SLAM sub-team (2 engineers) work in parallel.

```mermaid
gantt
  dateFormat  X
  axisFormat  W%s
  section Design
  P0 Scientific design (done) + approval     :done, p0, 0, 1
  section Foundation
  P1 Simulation foundation                    :p1, 1, 5
  P2 Independent robot intelligence           :p2, 5, 7
  P3 Navigation + C-SLAM emulator (SLAM team) :p3, 5, 10
  section Intelligence
  P4 Adaptive decision-making                 :p4, 10, 14
  P5 Intelligent communication                :p5, 14, 20
  P6 Emergent communication                   :p6, 20, 23
  P7 Memory + strategy evolution              :p7, 20, 26
  P8 Verification + fault tolerance           :p8, 23, 27
  section Integration & Science
  P9 Full integration                         :p9, 27, 30
  P10 Experiments                             :p10, 30, 36
  P11 ROS 2 + Gazebo (reduced replication)    :p11, 32, 38
  Thesis writing                              :w, 34, 40
```

## Critical Path

P1 → P2 → P4 → P5 → P7 → P9 → P10. The SLAM sub-team's P3 runs in parallel with P2 and must deliver `IMapProvider` before P4 starts. P3 ends exactly when P4 starts, so it has **zero slack** and is effectively on the critical path. The `IMapProvider` interface is frozen at the start of P2 ∥ P3 (PHASE_READINESS day-one checklist).

## Buffers and Cut Lines

- If P5 ends after W22: drop learned meeting triggers (keep fixed + threshold), drop KS-2 learning (fixed κ), and simplify P6 to place-reference words only.
- If P9 ends after W32: Phase 11 becomes a demonstration only (no replication statistics).
- The minimal publishable core consists of H1, H3 and H6 with their ablations.
