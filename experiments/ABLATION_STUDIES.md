# Ablation Studies

The 29 mechanisms are grouped into 8 subsystem ablations (CL-7). Each group removes or simplifies one subsystem while keeping everything else identical to the full system.

| ID | Subsystem | Variants | Decisions covered | Primary metrics | Hypothesis |
|---|---|---|---|---|---|
| AB1 | Learning and reward | (a) fixed strategy (no bandit); (b) RL with γ = 0 (no sequential credit); (c) **reward-hacking probe**: α_i learned by the policy vs. RW-4 rule; (d) α_i = 0, α_i = 1, fixed α_i, RW-4 | D1, D6, D7 | M-COLL, M-COV, M-TTD, redundancy | H1 |
| AB2 | Sharing and transfer | (a) no sharing; (b) broadcast within budget; (c) fixed MOAC profile; (d) experience-only; (e) strategy-only; (f) full AKS+AKT+HAE | D2, D8, D24, D27–D29 | M-KTE, M-COMM, M-COLL | H3 |
| AB3 | Trust | (a) accept-all (ω ≡ 1); (b) source-reliability only; (c) geometric-mean ω; (d) full TR-5 | D3, D29 | M-FPR, M-KTE, faulty-peer trust trajectory | H3 |
| AB4 | Negotiation and meetings | (a) CBBA only, no collective protocol; (b) never meet (except ℱ^safe); (c) always meet (periodic T_per); (d) fixed-threshold trigger; (e) full HAMP | D4, D18 | M-TAE, M-COMM, decision latency | H4 |
| AB5 | Diversity regulation | (a) ADR on; (b) fixed η; (c) suppressed diversity (η_min, forced adoption); (d) maximal exploration (η_max) | D5 | M-COLL, M-DIV | H2 |
| AB6 | Language | (a) core language only (verbose); (b) EC without echo verification; (c) EC without promotion (private only); (d) full HLE/HAV/HSC | D19–D23, D25 | M-COMM, M-SEM, M-CREL | H5 |
| AB7 | Memory and knowledge | (a) FIFO episodic only; (b) LWW on all keys instead of ADKR; (c) no strategy library (no restore); (d) full | D9–D13 | M-FPR, M-MAPC, forgetting retention, M-KTE | — (supporting) |
| AB8 | Verification | (a) single detection = Confirmed; (b) nearest robot verifies, fixed rounds; (c) full AMAV | D14 | M-PR, M-FPR, M-TTD, energy | H6 |

**Focused studies (not ablations):**
- **Fault-injection study (D16, D26):** comm dropout length sweep, permanent failure at random times, intermittent failure. Metrics: M-FRT, M-MAPC (c), M-COLL ratio. Hypothesis H7.
- **Forgetting study (D9):** map layout A → B → A (STRATEGY_EVOLUTION §11).
- **Symmetry control C0 (D1).**

**Interpretation rules**
- An ablation that *improves* performance is reported as such. It signals either an unnecessary mechanism or a bug, and both are investigated before conclusions are drawn.
- Interaction effects: AB2 × AB3 (sharing × trust) and AB2 × AB5 (sharing × diversity) are run as 2×2 factorials, because the design predicts interactions (G2 in RESEARCH_GAP).
