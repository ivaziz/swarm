# Hybrid Communication Reliability Mechanism (HCRM)

**Decision:** D21 · **Status:** [PROPOSED] composition of standard reliability techniques.

## 1. Purpose

Ensure that messages are (a) delivered, (b) interpreted correctly, and (c) used with an appropriate confidence. The approved combination is acknowledgement, confidence estimation, contextual interpretation and adaptive semantic verification.

## 2. Acknowledgement

- Message types requiring ACK: collective-protocol messages, DECIDE, EMERGENCY, FAILURE, word introductions, and anti-entropy batches.
- Retransmission: up to n_retx attempts with exponential back-off, base T_ack. After that, the message is moved to the offline outbox (PRIVATE_SHARED_KNOWLEDGE §4).
- **Link-quality estimate** (used by AKS, MOAC and failure detection):

  q̂_{ij,t+1} = (1 − β_q) q̂_{ij,t} + β_q · 𝟙[ACK received within T_ack]           (CR-1)

- ACKs carry **usefulness feedback** (used, decision-changed) for AKS learning (KS-2).

## 3. Interpretation Confidence

For a received symbolic content with decoded meaning ẑ (EC-2):

c^int_j(μ) = P_j(ẑ | w, ctx) · 𝟙[version known] · plaus_j(ẑ)                 (CR-2)

- P_j(ẑ | w, ctx) is the normalised posterior from EC-2, so c ∈ [0,1].
- plaus_j(ẑ) ∈ [0,1] is a contextual plausibility check. For example, a place reference farther than the sender could have observed given its reported pose and time gives low plausibility.
- For verbose-only content, c^int = 1 (unambiguous core encoding).
- If decoding fails (EC-2 normaliser Z_j(w) = 0), c^int = 0 and the hearer requests a verbose resend instead of an echo (§5) [PROPOSED].

The *information* confidence used by trust is conf(μ)·c^int(μ). That product enters TR-5 in place of conf(μ).

## 4. Contextual Interpretation

Contextual interpretation is the use of the prior P_j(z | ctx) in EC-2. It is a Bayesian combination of lexical association and situational plausibility.

## 5. Adaptive Semantic Verification (echo)

The hearer replies with a short **echo**, a hash of (ẑ, version), with probability

p^ver(μ) = 1 if type(μ) is critical; otherwise [κ_v · (1 − c^int(μ))]_0^1 · 𝟙[q̂ ≥ q_min]        (CR-3)

The speaker compares the echo with its intended z. A mismatch triggers repair: verbose resend plus EC-3 failure update. Low link quality suppresses non-critical echoes, because they would cost more than they protect.

## 6. Relationship to Other Equations

Uses EC-2 and EC-3. Feeds TR-5 (confidence), KS-2 (usefulness), SC-2 (decode-failure rate) and the failure detector (q̂ and heartbeat timing).

## 7. Computational Cost

O(1) per message plus echo bytes.

## 8. Parameters

n_retx, T_ack, β_q, κ_v, q_min: calibrated against the channel model (loss and delay distributions) in Phase 1.

## 9. Validation

M-CREL: delivery ratio, decode-error rate (simulation ground truth), and echo overhead. AB6-b disables echo verification.
