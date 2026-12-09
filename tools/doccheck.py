#!/usr/bin/env python3
"""Documentation validator for the Phase-0 design repository (documentation tooling, not system code; see CL-10).

Usage:  python3 tools/doccheck.py [repo_root]      (default root: the parent of this file's folder)
        python3 tools/doccheck.py --selftest
Exit code 0 = all checks pass, 1 = at least one failure. Standard library only.
"""
import collections
import pathlib
import re
import sys

# Files where ACO/pheromone terms are known prohibitions, negative checks or predecessor context (reviewed 2026-11-22).
# A NEW file mentioning these terms fails until a reviewer confirms it and adds it here.
ACO_ALLOWED_DIRS = ("research/", ".claude/roles/")  # roles/: staff briefs that restate hard rule 1 verbatim (DECISION_LOG 52)
ACO_ALLOWED_FILES = {
    "experiments/BASELINE_COMPARISONS.md", "CLAUDE.md", "README.md", "DESIGN_DECISIONS.md", "DECISION_LOG.md",
    "PROJECT_REQUIREMENTS.md", "RESEARCH_PROGRESS_LOG.md", "implementation/TESTING_STRATEGY.md",
    "mathematical_model/INTEGRATED_MODEL.md", "project_management/RISK_REGISTER.md", "reports/CONSISTENCY_AUDIT.md",
    "reports/SUPERVISOR_PROPOSAL.md", "PROJECT_STATUS.md", "tools/README.md", "reports/PHASE_0A_CLOSURE_REPORT.md",
}
PLACEHOLDER_ALLOWED = {"CLAUDE.md"}  # the rule text itself names the forbidden tokens
KEY = r"[A-Z][A-Za-z\-]+\d{4}[a-z]?"
LABEL_DEF = re.compile(r"\s{2,}\(([A-Z]{2,4}-\d+[a-z]?)\)\s*$", re.M)
ACO = re.compile(r"\b(ACO|pheromone|stigmerg)", re.I)
PLACEHOLDER = re.compile(r"\b(TO" r"DO|TB" r"D)\b")  # split so this file does not match itself
MERMAID_MSG_SEMI = re.compile(r"(->>|-->>|->|-x|--x|-\))[^:]*:.*;")


def slug(heading):
    """GitHub-style anchor slug."""
    s = re.sub(r"[^\w\- ]", "", heading.strip().lower())
    return s.replace(" ", "-")


def anchors(text):
    seen, out = collections.Counter(), set()
    for h in re.findall(r"^#{1,6}\s+(.+?)\s*#*\s*$", text, re.M):
        s = slug(h)
        out.add(s if seen[s] == 0 else f"{s}-{seen[s]}")
        seen[s] += 1
    return out


def expand_catalogue(cell):
    """'RW-2/3' -> {RW-2, RW-3}; 'MAV-2a/b' -> {MAV-2a, MAV-2b}; 'TR-1' -> {TR-1}."""
    m = re.fullmatch(r"([A-Z]{2,4})-(\d+)([a-z]?)((?:/[0-9a-z]+)*)", cell.strip())
    if not m:
        return set()
    pre, num, suf, rest = m.groups()
    out = {f"{pre}-{num}{suf}"}
    for part in rest.split("/")[1:]:
        out.add(f"{pre}-{num}{part}" if part.isalpha() else f"{pre}-{part}")
    return out


def run(root):
    md = sorted(p for p in root.rglob("*.md") if not {".git", ".venv"} & set(p.parts))  # .venv: third-party docs
    texts = {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8") for p in md}
    fails = collections.defaultdict(list)
    ref_keys = set(re.findall(rf"^\| *({KEY}) *\|", texts["research/REFERENCES.md"], re.M))

    for rel, t in texts.items():
        p = root / rel
        for m in re.finditer(r"\]\(([^)\s]+)\)", t):
            target = m.group(1)
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            path, _, frag = target.partition("#")
            dest = (p.parent / path) if path else p
            if not dest.exists():
                fails["broken_link"].append(f"{rel} -> {target}")
            elif frag and dest.suffix == ".md" and frag not in anchors(dest.read_text(encoding="utf-8")):
                fails["broken_anchor"].append(f"{rel} -> {target}")
        in_code = False
        for i, line in enumerate(t.splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_code = not in_code
            if PLACEHOLDER.search(line) and rel not in PLACEHOLDER_ALLOWED:
                fails["placeholder"].append(f"{rel}:{i}")
            if ACO.search(line) and not rel.startswith(ACO_ALLOWED_DIRS) and rel not in ACO_ALLOWED_FILES:
                fails["aco_term_new_file"].append(f"{rel}:{i}: {line.strip()[:100]}")
        for grp in re.findall(rf"\[({KEY}(?:\s*[;,]\s*{KEY})*)\]", t):
            for k in re.split(r"\s*[;,]\s*", grp):
                if k not in ref_keys:
                    fails["unknown_citation"].append(f"{rel}: {k}")
        for blk in re.findall(r"```mermaid(.*?)```", t, re.S):
            if "sequenceDiagram" in blk:
                fails["mermaid_semicolon"] += [f"{rel}: {l.strip()[:90]}" for l in blk.splitlines() if MERMAID_MSG_SEMI.search(l)]

    defs = collections.defaultdict(set)
    for rel, t in texts.items():
        if rel.startswith("mathematical_model/"):
            for lab in LABEL_DEF.findall(t):
                defs[lab].add(rel)
    catalogue = set()
    for cell in re.findall(r"^\| *([A-Z]{2,4}-\d+[a-z]?(?:/[0-9a-z]+)*) *\|", texts["reports/MATHEMATICAL_MODEL_REPORT.md"], re.M):
        catalogue |= expand_catalogue(cell)
    fails["label_defined_twice"] += [f"{l}: {sorted(f)}" for l, f in defs.items() if len(f) > 1]
    fails["label_missing_from_report"] += sorted(set(defs) - catalogue)
    fails["catalogue_label_undefined"] += sorted(catalogue - set(defs))
    prefixes = {l.split("-")[0] for l in defs}
    for rel, t in texts.items():
        for lab in set(re.findall(r"\b([A-Z]{2,4}-\d+[a-z]?)\b", re.sub(r"`[^`\n]*`", "", t))):  # quoted `X-n` = cited defect
            if lab.split("-")[0] in prefixes and lab not in defs and lab not in catalogue:
                fails["undefined_label_reference"].append(f"{rel}: {lab}")

    print(f"files={len(texts)} reference_keys={len(ref_keys)} labels_defined={len(defs)} catalogue_labels={len(catalogue)}")
    total = 0
    for name in ("broken_link", "broken_anchor", "placeholder", "aco_term_new_file", "unknown_citation", "mermaid_semicolon",
                 "label_defined_twice", "label_missing_from_report", "catalogue_label_undefined", "undefined_label_reference"):
        items = fails.get(name, [])
        total += len(items)
        print(f"{'PASS' if not items else 'FAIL'}  {name}: {len(items)}")
        for x in items:
            print(f"      {x}")
    return 1 if total else 0


def selftest():
    assert slug("7. Re-audit of 2026-11-22 (Phase P0a)") == "7-re-audit-of-2026-11-22-phase-p0a"
    assert expand_catalogue("RW-2/3") == {"RW-2", "RW-3"}
    assert expand_catalogue("MAV-2a/b") == {"MAV-2a", "MAV-2b"}
    assert expand_catalogue("SE-2") == {"SE-2"}
    assert LABEL_DEF.search("x = y      (CB-3)").group(1) == "CB-3"
    assert MERMAID_MSG_SEMI.search("A->>B: send; ack") and not MERMAID_MSG_SEMI.search("A->>B: send")
    print("selftest ok")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        sys.exit(selftest())
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sys.exit(run(pathlib.Path(args[0]) if args else pathlib.Path(__file__).resolve().parent.parent))
