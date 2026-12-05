# Related-Work Comparison

Legend: ● = addressed as a primary contribution · ◐ = partially / as a component · ○ = not addressed. Entries describe what each work **states it addresses** according to its abstract and main contribution (see [LITERATURE_REVIEW](LITERATURE_REVIEW.md)). "This project" lists **design targets, not results**.

## 1. Capability Matrix

| Work | Decentral. decision | Online learning | Experience / policy sharing | Trust in peers | Negotiation / consensus | Emergent language | Memory hierarchy / continual | Knowledge reconciliation | C-SLAM | Target verification | Fault tolerance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Tan 1993 [Tan1993] | ● | ● | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Torrey & Taylor 2013 [Torrey2013] | ◐ | ● | ● (advice) | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| da Silva et al. 2017 [DaSilva2017] | ● | ● | ● (advice) | ◐ (advisor confidence) | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Foerster et al. 2016 [Foerster2016] | ◐ (decentral. execution) | ● | ○ | ○ | ○ | ● | ○ | ○ | ○ | ○ | ○ |
| Steels 1995/2003 [Steels1995; Steels2003] | ● | ◐ (lexicon) | ○ | ○ | ○ | ● | ○ | ○ | ○ | ○ | ○ |
| QMIX / MADDPG [Rashid2018; Lowe2017] | ◐ (CTDE) | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Bettini et al. (SND) [Bettini2025] | ◐ | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ◐ (resilience) |
| Jøsang & Ismail 2002 [Josang2002] | — | ○ | ○ | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| CBBA [Choi2009] | ● | ○ | ○ | ○ | ● | ○ | ○ | ○ | ○ | ○ | ◐ (re-planning) |
| ALLIANCE [Parker1998] | ● | ◐ | ○ | ○ | ◐ | ○ | ○ | ○ | ○ | ○ | ● |
| Burgard et al. 2005 [Burgard2005] | ◐ | ○ | ○ | ○ | ◐ | ○ | ○ | ○ | ◐ | ○ | ○ |
| DOOR-SLAM [Lajoie2020] | ● | ○ | ○ | ◐ (outlier rejection) | ○ | ○ | ○ | ◐ (map) | ● | ○ | ◐ |
| Kimera-Multi [Tian2022] | ● | ○ | ○ | ◐ (robust outliers) | ○ | ○ | ○ | ◐ (map) | ● | ◐ (semantics) | ◐ |
| Swarm-SLAM [Lajoie2024] | ● | ○ | ○ | ○ | ○ | ○ | ○ | ◐ (map) | ● | ○ | ◐ (intermittent comms) |
| Cully et al. 2015 [Cully2015] | — (single robot) | ● | ○ | ○ | ○ | ○ | ● (repertoire) | ○ | ○ | ○ | ● (damage recovery) |
| CRDT [Shapiro2011] | ● | ○ | ○ | ○ | ○ | ○ | ○ | ● (data) | ○ | ○ | ◐ |
| Predecessor (ACO) project | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ◐ (mock) | ◐ | ◐ |
| **This project (design target)** | ● | ● | ● | ● | ● | ◐ (naming game) | ◐ (library + rehearsal) | ● | ◐ (integration, not new SLAM) | ● | ● |

## 2. Closest Existing Systems and What They Already Achieve

| Closest work | What it already achieves | What it does **not** address (relative to our goals) |
|---|---|---|
| Tan 1993 | Shows that sharing sensations, episodes and policies among Q-learners can beat independence | Sharing is unconditional (no trust, no VoI, no cost); toy domain; no communication failures |
| da Silva et al. 2017 | Simultaneously learning agents advise each other, with advice decisions based on confidence | No reconciliation of persistent knowledge, no language, no mapping/verification mission |
| Swarm-SLAM / DOOR-SLAM / Kimera-Multi | Robust decentralised mapping with intermittent comms on real robots | No learning of cooperation strategies, no trust in non-map knowledge, no negotiation |
| CBBA | Decentralised, conflict-free task allocation | Static bidding functions; no learning; no trust weighting |
| Bettini et al. (SND) | Measuring and controlling behavioural diversity in MARL | Uses a training regime with neural policies; not combined with knowledge sharing or trust |
| Steels | Self-organised shared vocabularies in robot populations | Language is the task itself; not coupled to a mission reward or safety constraints |

## 3. Interpretation

No reviewed work combines **online independent learning + trust-gated knowledge/strategy transfer + negotiation/consensus + replicated knowledge reconciliation + evolving vocabulary + multi-agent verification** in one decentralised mission system. Absence of evidence in our review is not evidence of absence. A broader systematic search is listed as Tier-2 work in [OPEN_RESEARCH_QUESTIONS](../project_management/OPEN_RESEARCH_QUESTIONS.md). The claim is therefore stated cautiously in [RESEARCH_GAP](RESEARCH_GAP.md) and [NOVELTY_ANALYSIS](NOVELTY_ANALYSIS.md).
