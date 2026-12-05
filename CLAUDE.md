# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this repository is

Phase 0 **scientific design documentation** (Markdown) and, since MS0, the Phase 1 Python code in `code/`, for a graduation project: the *Adaptive Autonomous Swarm Intelligence System*. Three identical robots learn independently while they explore an unknown urban area, search for and verify vehicles, build a collaborative SLAM map, and share, trust, negotiate and develop emergent communication.

Start reading at `README.md`. For the supervisor-facing view, read `reports/SUPERVISOR_PROPOSAL.md` and `reports/DESIGN_REVIEW_CHECKLIST.md`.

## Hard rules (non-negotiable)

1. **No ACO.** Do not use Ant Colony Optimization, pheromones, or pheromone-like stigmergic allocation in the design. ACO may appear only in `research/` (comparison) and as baseline B5 in `experiments/`.
2. **No master robot.** Every mechanism stays fully decentralised. Shared knowledge lives in CRDT replicas on each robot, never on a server or leader.
3. **No implementation code yet.** Do not write Python, ROS 2, Gazebo, or any executable code until the user confirms that the university supervisor has approved the mathematical model. Allowed: equations, pseudocode, Mermaid diagrams, interface specifications. *Note (2026-11-22):* the project owner authorised Claude to make mathematical design decisions autonomously. That authorisation does **not** satisfy this rule, whose condition is the university supervisor's approval. MS0 is recorded only after the user confirms that approval. *Status (2026-11-28):* the user confirmed supervisor approval and MS0 is recorded (DECISION_LOG 23). System code is allowed in `code/` only, as Python; ROS 2 and Gazebo files stay blocked until P11.
4. **No fake science.** Never invent papers, authors, DOIs, results, proofs, constants, or novelty claims. Verify every new reference online and add it to `research/REFERENCES.md` with a status (V / V-noDOI / V-partial). If a reference cannot be verified, mark it `UNVERIFIED` or leave it out.
5. **Do not reopen the 29 approved decisions** (D1–D29 in `DESIGN_DECISIONS.md`). Record any contradiction or simplification as a new clarification (CL-n) for supervisor approval. Never replace a decision silently.
6. `~/Desktop/swarm_car_search/` (the predecessor ACO project) is **read-only reference material**. Never modify it.

## Conventions

- **Notation:** `mathematical_model/NOTATION.md` is the single source of symbols. Define each new symbol there; do not redefine it in other files.
- **Equation labels:** each label (e.g. `TR-5`, `MAV-3`) is defined in exactly one mechanism file. When you add or change a label, update `reports/MATHEMATICAL_MODEL_REPORT.md`.
- **Claim tags:** tag every claim as **[APPROVED]**, **[ESTABLISHED]** (with a citation), **[PROPOSED]**, **[HYPOTHESIS]**, **[OPEN]**, or **[SUPERVISOR]**.
- **Mechanism file template:** Purpose → linked decisions → established basis → formulation → links → cost → limitations → minimal vs. extended variant → validation → open issues.
- **Parameters:** for an unknown parameter, give an estimation or calibration method, not an invented number.
- **No convergence guarantees** are claimed for the coupled learning system (CL-3). Treat stability as a hypothesis to test empirically.
- **Mermaid:** do not use semicolons inside sequence-diagram messages, because they break parsing.
- **Traceability:** the matrix in `DESIGN_DECISIONS.md` maps every decision to a math file, a module (M01–M25), a pseudocode step, and a metric or ablation. Keep it current.

## Logs to update after substantive changes

- `DECISION_LOG.md`: any new clarification or decision.
- `RESEARCH_PROGRESS_LOG.md`: work completed.
- `reports/CONSISTENCY_AUDIT.md`: defects found or fixed.
- `project_management/OPEN_RESEARCH_QUESTIONS.md`: new open questions (Tier 1/2/3).

## Checks before finishing an edit

- No broken relative Markdown links.
- ACO or pheromone terms appear only in the allowed files (`research/`, the predecessor assessment, baseline B5).
- No `TODO` or `TBD` placeholders.
- Every citation key used is listed in `research/REFERENCES.md`.

## Automated enforcement

Hooks, permission rules and the Bash sandbox in `.claude/settings.json` enforce rules 3 and 6 and run `tools/doccheck.py` after each Markdown edit. See `docs/AUTOMATION_SECURITY.md`. Run `python3 -I .claude/hooks/guard.py --selftest` after any change to the guard.

## Communication with the user

- Write documentation in professional academic English.
- Explain things to the user in clear Egyptian Arabic, keeping scientific terms in English.
- Do not overwhelm the user with options. When truly blocked, ask only the single most important question.
