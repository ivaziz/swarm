# Evaluation Metrics

All metrics are computed by M25 from logs, with simulator ground truth where noted (GT). Episode-level values are aggregated per run, then across seeds.

| ID | Metric | Definition | Unit |
|---|---|---|---|
| M-COV | Exploration coverage | Cov(t) = \|{reachable cells known free in the team's map}\| / \|{reachable cells}\| (GT). Correctness of occupied cells is measured by M-MAPC part (a), not here (owner decision D7, [DECISION_LOG](../DECISION_LOG.md) entry 27). Report Cov(T_end) and AUC of Cov(t)/T. | fraction |
| M-TTD | Time to detection | For each true target: time of first Confirmed team status (or censored at T_end). Report median with Kaplan–Meier handling of censoring. | s |
| M-DACC | Detection accuracy | (TP + TN) / (all resolved hypotheses), where TN = decoy hypotheses Rejected (GT) | fraction |
| M-PR | Precision and recall | Precision = TP / (TP + FP) over Confirmed. Recall = TP / (true targets). Unverified counts as neither TP nor FP and is reported separately. | fraction |
| M-FPR | False positive rate | X / n: placed decoy objects ever team-Confirmed, divided by placed decoys (MAV-8). Undetected and Unverified decoys count as 0. P8 acceptance rule: MULTI_AGENT_VERIFICATION §13.1. | fraction |
| M-FRR | False rejection rate | Real targets ever team-Rejected / real targets placed. Same acceptance rule, against β_W. | fraction |
| M-PATH | Path length | Σ_i distance travelled | m |
| M-ENERGY | Energy consumption | Σ_i energy (simulator energy model) | J |
| M-COMM | Communication overhead | Total bytes (knowledge + control; map channel separately); bytes per % coverage; messages per minute | bytes |
| M-TAE | Task allocation efficiency | (a) duplicate-pursuit rate: fraction of time two robots pursue the same task; (b) idle fraction; (c) allocation latency; (d) redundancy ρ^red (GT) | fraction, s |
| M-FRT | Failure recovery time | Time from fault onset (GT) to (i) correct classification and (ii) reallocation of all orphaned tasks. Also classification accuracy (failure vs. comm-loss). | s |
| M-MAPC | Map consistency | (a) cell-wise agreement of the fused map with GT; (b) mean pairwise disagreement between robots' fused maps on commonly observed cells; (c) time-to-consistency after reconnection | fraction, s |
| M-DIV | Behavioural diversity | D_k (BD-2) time series and mean. M-DIV-2: pairwise trajectory dispersion (mean distance between robots' visitation distributions) | nats; m |
| M-KTE | Knowledge transfer effectiveness | For adopted items: receiver reward-rate change over a window after adoption, minus the change for matched non-adoption windows (difference-in-differences). Plus adoption and rejection rates, and the rejection rate of faulty-peer items. | reward rate |
| M-CREL | Communication reliability | Delivery ratio; decode-error rate (GT); echo overhead fraction | fraction |
| M-SEM | Semantic alignment | Exact Δ^sem (SC-1, GT over all lexicons); fraction of meanings with a shared convention; time to re-alignment after partition | fraction, s |
| M-COLL | Collective performance | Episode team return Γ_e computed from GT events with the RW-1 weights; plus task-completion score (# Confirmed TP − # FP) / # targets at T_end | reward; fraction |

## Secondary and Diagnostic Metrics

- Learning curves: M-COLL vs. episode.
- Trust trajectory of a faulty peer: mean T_{ij}^{target-evidence} over time.
- Meeting count and meeting duration.
- Negotiation abort rate and rounds per decision.
- Lexicon size, compression ratio, promotions/retirements.
- Compute time per macro-step (profiling).
- Loop diagnostics (variance or oscillation of η, D, α_i, q̂).

## Metric Isolation

Decision modules never read M25 outputs. Ground-truth quantities are available only to M25 (REQ: no leakage).
