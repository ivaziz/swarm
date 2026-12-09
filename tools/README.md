# Documentation Tooling

> **Status:** documentation tooling only, under clarification **CL-10** ([DESIGN_DECISIONS §3](../DESIGN_DECISIONS.md#3-clarifications-requiring-supervisor-approval)), pending supervisor confirmation. Nothing here belongs to the swarm system. The no-code gate of CLAUDE.md rule 3 still applies in full to Python, ROS 2 and Gazebo **system** code. If the supervisor rejects CL-10, delete this folder and use the check specification below by hand.

## `doccheck.py`: automated documentation checks

**Requirements:** Python ≥ 3.8, standard library only. No installation step.

```bash
python3 tools/doccheck.py              # validate the repository this file lives in
python3 tools/doccheck.py /path/to/repo
python3 tools/doccheck.py --selftest   # check the checker's own parsers
```

It can be run from any working directory. Exit code `0` means every check passed and `1` means at least one failed. Each failure is printed with its file and, where possible, its line.

| Check | What fails | Source rule |
|---|---|---|
| `broken_link` | A relative Markdown link to a file that does not exist | CLAUDE.md, before finishing an edit |
| `broken_anchor` | A link `file.md#anchor` whose anchor matches no heading (GitHub slug rules) | same |
| `placeholder` | Unfinished-work markers anywhere except the rule text in CLAUDE.md | same |
| `aco_term_new_file` | ACO / pheromone / stigmergy terms in a file outside the reviewed allow-list | Hard rule 1 |
| `unknown_citation` | A citation key, single or in a `[A; B]` group, that is not listed in `research/REFERENCES.md` | Hard rule 4 |
| `mermaid_semicolon` | A semicolon inside a sequence-diagram message | Mermaid convention |
| `label_defined_twice` | An equation label (`  (XX-n)` at line end) defined in more than one mechanism file | Equation-label convention |
| `label_missing_from_report` / `catalogue_label_undefined` | A label and the catalogue in `reports/MATHEMATICAL_MODEL_REPORT.md` do not match (grouped rows such as `RW-2/3` are expanded) | same |
| `undefined_label_reference` | A reference to a label that does not exist. Labels in inline code are skipped, so that audit records can quote old defects. | same |

## `make_pdfs.py`: regenerate the supervisor PDFs

**Requirements:** Python ≥ 3.8, standard library only, and Google Chrome. Chrome cannot start inside the Claude Code sandbox, so run it in your own terminal:

```bash
python3 tools/make_pdfs.py                 # rewrites reports/SUPERVISOR_PROPOSAL.pdf and reports/EXECUTIVE_SUMMARY.pdf
python3 tools/make_pdfs.py --selftest      # check the Markdown converter
python3 tools/make_pdfs.py --html-only DIR # write the intermediate HTML only (no Chrome)
```

The 2026-11-18 PDFs were printed by headless Chrome 157 (their PDF metadata), the same engine this tool uses. The original Markdown-to-HTML step and its style were not recorded, so the layout can differ (DECISION_LOG 30). Read the result before sending it.

## Known Limits

- **ACO allow-list:** the allow-list is per file, plus two directories: `research/` and `.claude/roles/` (role briefs, DECISION_LOG 52). A new pheromone-like mechanism added to an allowed file, for example `INTEGRATED_MODEL.md`, would not be flagged. The manual review of invariant 9 in `implementation/TESTING_STRATEGY.md` remains the real control.
- **Notation:** symbols are not checked automatically, because the pattern matching is too noisy for reliable pass or fail. The symbol cross-check is a manual audit, recorded in [CONSISTENCY_AUDIT](../reports/CONSISTENCY_AUDIT.md) §7 and §8.
- **Citations:** the check proves that a key *exists* in REFERENCES. It cannot prove that the reference is real. That is what the verification status column records.

## Evidence That the Checker Works (2026-11-22)

- The self-test passes.
- On the repository, all ten checks pass (exit 0).
- A mutation test ran on a throw-away copy with these defects injected: a missing file link, a missing anchor, an unfinished-work marker, an unknown key `Fake2099`, a duplicate `(CB-3)` definition and a "pheromone" line in `algorithm/`. All six were reported, with exit 1.
