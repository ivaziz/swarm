# Phase Close Report Template

**Who writes it:** ROLE1 ORCHESTRATOR only, in the same commit that writes the phase COMPLETE row in
PHASE-STATUS.md. **Where it goes:** `reports/PHASE_<Pn>_CLOSE_REPORT.md`, the same convention as
`reports/PHASE_0A_CLOSURE_REPORT.md`. **Check:** `python3 tools/doccheck.py` must exit 0 on it.

**What it is:** the honest account of one phase. Not a victory list. A FAIL row stays in the table
with its owner and its carry-over ID. Every claim carries a command and its real output, or a file
and its line. No number appears here that does not appear in PHASE-STATUS.md or in a stored run log.

**Language:** professional academic English, as CLAUDE.md requires for repository documentation.

---

# Phase <Pn> Close Report - <phase name>

Phase: <Pn> | Gate: <the exit gate, from PROJECT_ROADMAP.md section 1>
Window: <YYYY-MM-DD> to <YYYY-MM-DD> | Commits: <first sha>..<last sha>
CI: run <id> on <sha> - doc <p>, security <p>, reference-platform (main) <p>, dev <p>, ros-floor <p>
Seats active: <ROLE1 ...>, <ROLE2 ...>, <ROLE5 ...>
Status: <COMPLETE | COMPLETE WITH CARRIED ITEMS | NOT CLOSED>

## 1. What the phase promised

The acceptance criteria, quoted verbatim from implementation/IMPLEMENTATION_ROADMAP.md and from this
phase's acceptance matrix, one row each.

| ID | Criterion (verbatim) | Source |
|---|---|---|

## 2. What shipped, against those criteria

| ID | Verdict | Evidence |
|---|---|---|

Verdicts, and nothing else: PASS, FAIL, WAIVED, CARRIED. PASS requires the command and its real
output, or the file and the line. "Done", "implemented", "working" are not verdicts.

## 3. What went wrong

Every finding raised during the phase, from docs/qa/FINDINGS_REGISTER.md and from the phase's own
review, including the ones the team raised against itself: a wrong assumption, rework, a red CI run,
a number that had to be recalibrated.

| Finding | Severity | Raised by | Owner | How it was resolved | Evidence | Status |
|---|---|---|---|---|---|---|

If the phase raised no finding at all, this section says what was audited, by which seat, against
which specification, and on what evidence, so that the zero is credible rather than empty.

## 4. What blocked, and what it cost

| Blocker | Owner | Days lost | What unblocked it |
|---|---|---|---|

## 5. Decisions taken

| DECISION_LOG # | Type | What changed | File it changed |
|---|---|---|---|

## 6. What changed in the repository

One line per file or folder: what changed and why. Not a diff, and not a file count.

## 7. Carried into the next phase

| Item | Kind (finding / blocker / decision) | ID | Owner | Why it could not close here |
|---|---|---|---|---|

## 8. Visual evidence

| Figure or recording | File | Produced by (script) | Command | Input log |
|---|---|---|---|---|

If the phase has no meaningful visual, write "none, because <reason>" and say what would have been
visualised. A figure that cannot be regenerated from a stored log by the command listed here is not
evidence and does not belong in this table.

## 9. Honest accounting

- Claimed and not independently verified: <...>
- Waived, and on whose decision: <...>
- Cut, and what the cut costs later: <...>
- Known to be fragile, and what would expose it: <...>

## 10. Pointers

PHASE-STATUS rows: <...>
Findings register rows: <IDs>
DECISION_LOG entries: <numbers>
CI runs: <ids>
Figures: reports/figures/P<Pn>/
