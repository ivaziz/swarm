# Learning Lifecycle

## 1. Lifecycle Diagram

```mermaid
flowchart LR
  EXP[Experience: act, observe, reward] --> EPI[(Episodic memory)]
  EPI --> TD[RL TD updates + replay]
  EXP --> MS[Macro-step reward rate]
  MS --> BAN[Bandit update]
  BAN --> DIV[Diversity regulation η]
  DIV --> BAN
  EPI --> SEM[(Semantic consolidation)]
  TD --> SNAP[Snapshot → strategy library]
  BAN --> SNAP
  SNAP --> CD{Change detected?}
  CD -- yes --> REP[Replace / restore from library]
  REP --> TD
  SEM --> SHARE[Transfer candidates: g1–g4]
  SNAP --> SHARE
  SHARE --> PEER((Peers))
  PEER --> HAE[Receive: HAE gates → trial]
  HAE -- accept/blend --> TD
  HAE -- accept/blend --> BAN
  HAE -- archive --> SNAP
  HAE -- outcome --> TRUST[Trust update]
```

## 2. Phases Within a Mission

| Phase | Typical state | Dominant learning behaviour |
|---|---|---|
| Early mission | Little map known, many frontiers | Bandit exploration high (large confidence bounds). Sharing of map/evidence dominates. |
| Mid mission | Detections appear | Verification tasks dominate bids. Trust updates from verification outcomes. |
| Late mission | Few frontiers, pending verifications | Strategy shifts (context: mission progress). Unverified terminal states. |

## 3. Across Episodes

| What persists | What resets (per experiment protocol) |
|---|---|
| Θ_i, 𝓗^S, 𝓗^P, Λ_i, ω_m, κ_type, MOAC statistics | Map, 𝓚 contents (new environment), episodic memory (optional), trust (optional, condition-dependent) |

Whether trust persists is an experimental factor. A faulty peer in one episode may be healthy in the next.

## 4. Learning-Rate Separation (heuristic)

RL weights change every goal, the bandit every macro-step, diversity targets every W_P macro-steps, and meeting triggers and vocabulary across episodes. Updating faster processes on faster timescales reduces interference (HYBRID_LEARNING_MODEL §4). This is an engineering heuristic, not a two-timescale convergence result.

## 5. Monitoring

M25 logs per update: δ, ‖w‖, bandit confidence widths, η, D, trust trajectories, adoption decisions, and lexicon size. These are the diagnostics for loops L1–L6 (INTEGRATED_MODEL §4).
