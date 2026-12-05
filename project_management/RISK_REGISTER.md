# Risk Register

Likelihood (L) and impact (I) are rated 1–3. Score = L × I.

| ID | Risk | L | I | Score | Mitigation | Owner | Trigger to watch |
|---|---|---|---|---|---|---|---|
| R1 | Scope too large for a graduation timeline | 3 | 3 | 9 | Minimal-viable realisations first; walking skeleton by Phase 5; extensions optional | Team lead | Phase 5 slips > 2 weeks |
| R2 | Learning yields no measurable improvement over B3 | 2 | 3 | 6 | Report honestly as a finding; check reward/feature scaling; ablations show which parts matter | Swarm team | Flat learning curves in Phase 4 pilots |
| R3 | Coupled learners oscillate or are unstable | 2 | 2 | 4 | Clipping, small gains, discounting, loop diagnostics | Swarm team | Diagnostics L1–L6 |
| R4 | Emergent vocabulary gives no benefit (bandwidth not a bottleneck) | 2 | 2 | 4 | Constrained-bandwidth condition; report null result | Swarm team | AB6 pilots |
| R5 | Perception likelihood miscalibration ⇒ high FPR | 2 | 3 | 6 | Calibration runs; c_LLR; reliability diagrams | Swarm team | Calibration error |
| R6 | SLAM interface changes late | 2 | 3 | 6 | Freeze `IMapProvider` in Phase 3 jointly with the SLAM sub-team | Both | Interface change requests |
| R7 | Compute time for ≥30 seeds × variants | 2 | 2 | 4 | Efficient simulator; parallel runs; prioritised main design | Swarm team | Runtime per episode |
| R8 | Protocol bugs (deadlock, contradictory decisions) | 2 | 3 | 6 | Property-based tests with random partitions | Swarm team | Test failures |
| R9 | Supervisor rejects a key clarification (e.g., CL-1, CL-4) | 1 | 3 | 3 | Alternatives documented in each file | Team lead | Review feedback |
| R10 | Literature gap claim weakened by wider search | 2 | 2 | 4 | Cautious novelty claims; R-LIT-1 | Research lead | New related work |
| R11 | ROS 2 / Gazebo migration too costly | 2 | 2 | 4 | Phase 11 is a reduced replication; simulator results stand alone | Both | Phase 10 end date |
| R12 | Unbounded growth of shared repository | 1 | 2 | 2 | Compaction rule; soak tests | Swarm team | Memory growth in soak tests |
| R13 | Hidden reintroduction of pheromone-like mechanisms | 1 | 3 | 3 | Audit checklist item; code review | Team lead | Design reviews |
