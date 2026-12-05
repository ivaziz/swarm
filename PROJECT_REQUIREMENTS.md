# Project Requirements

Requirements are derived from the 29 approved decisions ([DESIGN_DECISIONS.md](DESIGN_DECISIONS.md)). Each one has an ID, a source decision, and a verification method: **A** = analysis/review, **S** = simulation test, **E** = statistical experiment.

## 1. Functional Requirements

### 1.1 Autonomy and Learning
| ID | Requirement | Source | Verify |
|---|---|---|---|
| REQ-F01 | All robots shall be instantiated from the same architecture, parameter values and initial learning state. | D1 | A, S |
| REQ-F02 | Each robot shall keep private learning parameters, memory and decision history that no other robot can write directly. | D1, D12 | A, S |
| REQ-F03 | Each robot shall select a strategy z ∈ 𝒵 at every macro-step using a contextual bandit. | D7 | S |
| REQ-F04 | Each robot shall select navigation/verification goals within the active strategy using an online RL value function. | D7 | S |
| REQ-F05 | Each robot shall compute R_i = α_i R_i^ind + (1−α_i) R^col with α_i ∈ [α_min, α_max]. | D6 | A, S |
| REQ-F06 | The team shall measure behavioural diversity D_k and regulate it toward a performance-dependent target band. | D5 | S, E |
| REQ-F07 | Each robot shall maintain a strategy library supporting modify, replace and restore operations. | D9 | S |

### 1.2 Knowledge, Trust and Memory
| ID | Requirement | Source | Verify |
|---|---|---|---|
| REQ-F10 | Each robot shall decide, per item, whether, what, to whom and how much to share, based on estimated value and cost. | D2, D28 | S |
| REQ-F11 | No received information shall be integrated without a computed acceptance weight ω ≥ θ_acc. | D3 | A, S |
| REQ-F12 | Trust shall be context-conditioned and updated from later verification outcomes. | D3 | S |
| REQ-F13 | Memory shall have episodic, semantic and procedural levels with bounded capacity. | D11 | A, S |
| REQ-F14 | The shared repository shall be replicated per robot and eventually consistent after reconnection. | D12, CL-2 | S |
| REQ-F15 | Conflicts shall be classified into six classes and resolved by class-specific rules; history shall be preserved. | D13 | S |
| REQ-F16 | Each knowledge item shall carry provenance and confidence. | D10 | A |
| REQ-F17 | Transferred strategies/policies shall pass a gated evaluation before adoption; rejection shall be possible. | D27, D29 | S |

### 1.3 Coordination
| ID | Requirement | Source | Verify |
|---|---|---|---|
| REQ-F20 | Task allocation shall be decentralised and conflict-free at convergence under connected communication. | D4 | A, S |
| REQ-F21 | Collective decisions shall follow propose → evidence → counter/objection → negotiate → consensus. | D4 | S |
| REQ-F22 | Collective decisions shall require a quorum of ≥2 robots. | CL-5 | A, S |
| REQ-F23 | Meetings shall trigger on fixed safety events and on learned cost-benefit estimates. | D18 | S |

### 1.4 Communication and Language
| ID | Requirement | Source | Verify |
|---|---|---|---|
| REQ-F30 | All messages shall follow a typed schema with confidence and provenance fields. | D17 | A |
| REQ-F31 | Safety/emergency messages shall use only the frozen core vocabulary. | CL-1 | A, S |
| REQ-F32 | Robots shall be able to create private symbols, learn peers' symbols, and propose promotions. | D19, D20, D22 | S |
| REQ-F33 | Lexicons shall be versioned, and historical meanings shall remain decodable. | D23 | A, S |
| REQ-F34 | Critical or low-confidence messages shall be acknowledged and, adaptively, semantically echoed. | D21 | S |
| REQ-F35 | Communication policy shall trade off efficiency, accuracy, cooperative performance, cost and decision improvement with context-dependent weights. | D24 | S |

### 1.5 Perception, Mapping and Verification
| ID | Requirement | Source | Verify |
|---|---|---|---|
| REQ-F40 | Each robot shall contribute to, and receive, a fused global map, and shall keep local updates during disconnection. | D15 | S |
| REQ-F41 | The map store and the knowledge repository shall be separate data structures with separate sync channels. | D12, D15 | A |
| REQ-F42 | Every target hypothesis shall be in exactly one of {Detected, VerificationPending, Confirmed, Rejected, Unverified}. | D14 | A, S |
| REQ-F43 | "Not verified" shall never be treated as "false" (Unverified ≠ Rejected). | D14 | A, S |
| REQ-F44 | The verifier shall be selected by expected information gain against distance, risk, accessibility and evidence independence. | D14 | S |

### 1.6 Fault Tolerance
| ID | Requirement | Source | Verify |
|---|---|---|---|
| REQ-F50 | Robots shall distinguish communication loss from robot failure probabilistically. | D16 | S, E |
| REQ-F51 | Tasks of a failed or isolated robot shall be reallocated. | D16 | S |
| REQ-F52 | Robots shall continue autonomously during disconnection and synchronise after reconnection. | D26 | S |

## 2. Non-Functional Requirements

| ID | Requirement | Verify |
|---|---|---|
| REQ-N01 | Per-robot decision computation per macro-step shall be bounded by a polynomial in (\|𝒵\|, d_b, d_q, candidate goals). Budgets are fixed in Phase 1. | A |
| REQ-N02 | Per-robot memory shall be bounded by K_E + K_S + K_P plus the map. | A |
| REQ-N03 | Communication per robot shall respect budget B_{i,t}. | S |
| REQ-N04 | All experiments shall be reproducible from configuration + seed. | S |
| REQ-N05 | Mechanisms shall be interpretable: every learned quantity must be inspectable (linear weights, Beta counts, association tables). | A |
| REQ-N06 | The architecture shall not hard-code N = 3 except in the quorum rule, which is defined as ⌊N/2⌋+1. | A |
| REQ-N07 | No ACO/pheromone mechanisms. No master robot. | A |
