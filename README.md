# Adaptive Autonomous Swarm Intelligence System — Scientific Design Repository

> **Phase 1 — Simulation foundation (in progress).** This repository contains the research, mathematical model, architecture, algorithm, experimental methodology and implementation roadmap of a decentralised three-robot learning system. Since MS0 (2026-11-28, [DECISION_LOG](DECISION_LOG.md) entry 23) it also contains the Phase 1 Python code in `code/` (entry 24). MS1 is not yet recorded; live status: [PROJECT_STATUS.md](PROJECT_STATUS.md).

## What the system is (one paragraph)

Three robots with identical initial intelligence explore an unknown urban environment, build a shared map, and search for vehicles and predefined targets. Each robot learns online and independently (contextual bandit for strategy choice, lightweight reinforcement learning for sequential goal choice), keeps its own hierarchical memory, and decides for itself when to share or adopt knowledge, whom to trust, and when a collective negotiation is worth its cost. There is no master robot. The research question is whether such independently learning robots develop **useful** behavioural diversity and adaptive cooperation that improve team performance over non-learning and non-sharing baselines. The project explicitly replaces the team's previous Ant-Colony-Optimisation design ([research/PREDECESSOR_ACO_ASSESSMENT.md](research/PREDECESSOR_ACO_ASSESSMENT.md)).

## Reading order

| If you are… | Start with |
|---|---|
| The supervisor | [reports/SUPERVISOR_PROPOSAL.md](reports/SUPERVISOR_PROPOSAL.md) → [reports/DESIGN_REVIEW_CHECKLIST.md](reports/DESIGN_REVIEW_CHECKLIST.md) |
| A new team member | [reports/EXECUTIVE_SUMMARY.md](reports/EXECUTIVE_SUMMARY.md) → [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) → [GLOSSARY.md](GLOSSARY.md) |
| Working on the math | [mathematical_model/NOTATION.md](mathematical_model/NOTATION.md) → [mathematical_model/MATHEMATICAL_MODEL_OVERVIEW.md](mathematical_model/MATHEMATICAL_MODEL_OVERVIEW.md) → [mathematical_model/INTEGRATED_MODEL.md](mathematical_model/INTEGRATED_MODEL.md) |
| Planning implementation | [implementation/IMPLEMENTATION_ROADMAP.md](implementation/IMPLEMENTATION_ROADMAP.md) |
| Checking what is unresolved | [project_management/OPEN_RESEARCH_QUESTIONS.md](project_management/OPEN_RESEARCH_QUESTIONS.md) |

## Repository map

```
swarm/
├── README.md                     ← this file
├── PROJECT_OVERVIEW.md           vision, scope, research questions
├── PROJECT_REQUIREMENTS.md       functional / non-functional requirements (REQ-IDs)
├── DESIGN_DECISIONS.md           29 approved decisions, clarifications, traceability matrix
├── DECISION_LOG.md               chronological decision log
├── RESEARCH_PROGRESS_LOG.md      research progress log
├── PROJECT_ROADMAP.md            execution layer: phase gates, agent team, parallel lanes
├── PROJECT_STATUS.md             live status, test results, next steps
├── GLOSSARY.md                   terminology
├── research/                     literature review, comparison, gap, novelty, references
├── mathematical_model/           notation + one file per mechanism + integrated model
├── architecture/                 25 modules, data flow, communication, interaction diagrams
├── algorithm/                    main algorithm, decision making, allocation, learning lifecycle, pseudocode
├── implementation/               roadmap (Phases 0–11), stack, interfaces, testing, ROS 2 migration
├── experiments/                  design, metrics, baselines, ablations, statistics, reproducibility
├── reports/                      supervisor report, math report, executive summary, checklist, audit
├── project_management/           timeline, milestones, risks, open research questions
├── code/                         Phase 1 Python package swarmsim: simulator, configs, tests (DECISION_LOG 24)
├── docs/                         automation and security notes for the Claude Code guard
├── .github/                      CI workflow definition (defined, not yet run)
└── tools/                        documentation validator only (CL-10), not system code
```

## Status tags

Every substantive statement in this repository carries one of these tags (or inherits it from its section heading):

| Tag | Meaning |
|---|---|
| **[APPROVED]** | A project decision already approved by the team (see [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md)) |
| **[ESTABLISHED]** | An established scientific method, with a verified citation in [research/REFERENCES.md](research/REFERENCES.md) |
| **[PROPOSED]** | A mechanism or equation proposed by this project; not yet validated |
| **[HYPOTHESIS]** | A claim to be tested experimentally |
| **[OPEN]** | An unresolved question (tracked in OPEN_RESEARCH_QUESTIONS) |
| **[SUPERVISOR]** | Requires explicit supervisor approval |

## Ground rules

1. No ACO, pheromone or stigmergic-field mechanism appears anywhere in the proposed design.
2. No master robot.
3. No numbers are invented: every parameter has a stated calibration procedure ([experiments/EXPERIMENTAL_DESIGN.md](experiments/EXPERIMENTAL_DESIGN.md) §5).
4. All symbols come from [mathematical_model/NOTATION.md](mathematical_model/NOTATION.md).
5. All citations are verified ([research/REFERENCES.md](research/REFERENCES.md) states the verification status of each).
