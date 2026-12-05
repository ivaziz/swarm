#!/usr/bin/env python3
"""Regenerate the supervisor PDFs from their Markdown with headless Chrome (documentation tooling, CL-10).

The 2026-11-18 PDFs record their producer as HeadlessChrome 157 (Skia/PDF), so the PDF engine is the original
one; the original Markdown-to-HTML step and its style were not recorded, so the layout may differ (DECISION_LOG 30).
Chrome cannot run inside the Claude Code sandbox; run this in your own terminal:

    python3 tools/make_pdfs.py            # writes reports/SUPERVISOR_PROPOSAL.pdf and reports/EXECUTIVE_SUMMARY.pdf
    python3 tools/make_pdfs.py --selftest

Only the Markdown these two files use is supported: headings, paragraphs, flat lists, tables, block quotes,
horizontal rules, and inline bold, italic (asterisks only, since underscores are subscripts), code and links.
"""
from __future__ import annotations

import argparse
import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGETS = ("reports/SUPERVISOR_PROPOSAL.md", "reports/EXECUTIVE_SUMMARY.md")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CSS = """@page { size: A4; margin: 18mm 16mm; }
body { font: 10.5pt/1.45 "Times New Roman", Times, serif; color: #000; }
h1 { font-size: 17pt; margin: 0 0 8pt; } h2 { font-size: 13pt; margin: 14pt 0 4pt; break-after: avoid; }
h3, h4 { font-size: 11pt; margin: 10pt 0 3pt; break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0; font-size: 9.5pt; break-inside: auto; }
th, td { border: 0.5pt solid #555; padding: 2pt 4pt; vertical-align: top; text-align: left; }
th { background: #eee; } tr { break-inside: avoid; }
blockquote { margin: 6pt 0; padding: 2pt 8pt; border-left: 2pt solid #888; }
code { font: 9pt Menlo, Consolas, monospace; } a { color: inherit; text-decoration: none; }
hr { border: 0; border-top: 0.5pt solid #888; } ul, ol { margin: 3pt 0; padding-left: 18pt; }"""


def inline(text: str) -> str:
    codes: list[str] = []

    def keep(m: re.Match) -> str:
        codes.append(f"<code>{m.group(1)}</code>")
        return f"\x00{len(codes) - 1}\x00"

    s = re.sub(r"`([^`]+)`", keep, html.escape(text, quote=False))
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)


def cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def md_to_html(md: str) -> str:
    out: list[str] = []
    lines = md.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif m := re.match(r"(#{1,6})\s+(.*)", line):
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
            i += 1
        elif re.fullmatch(r"\s*(-{3,}|\*{3,})\s*", line):
            out.append("<hr>")
            i += 1
        elif line.lstrip().startswith("|") and i + 1 < len(lines) and re.fullmatch(r"\s*\|[\s:|-]+\|?\s*", lines[i + 1]):
            head = "".join(f"<th>{inline(c)}</th>" for c in cells(line))
            i += 2
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells(lines[i])) + "</tr>")
                i += 1
            out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>")
        elif line.startswith(">"):
            quote = []
            while i < len(lines) and lines[i].startswith(">"):
                quote.append(lines[i][1:].strip())
                i += 1
            out.append(f"<blockquote><p>{inline(' '.join(quote))}</p></blockquote>")
        elif m := re.match(r"\s*([-*]|\d+\.)\s+", line):
            tag = "ol" if m.group(1)[0].isdigit() else "ul"
            items = []
            while i < len(lines) and (m := re.match(r"\s*([-*]|\d+\.)\s+(.*)", lines[i])):
                item = [m.group(2)]
                i += 1
                while i < len(lines) and lines[i].startswith("  ") and lines[i].strip() \
                        and not re.match(r"\s*([-*]|\d+\.)\s+", lines[i]):
                    item.append(lines[i].strip())  # continuation line of the same item
                    i += 1
                items.append(f"<li>{inline(' '.join(item))}</li>")
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#{1,6}\s|>|\s*\||\s*([-*]|\d+\.)\s)", lines[i]):
                para.append(lines[i].strip())
                i += 1
            if not para:  # a line no rule claims: keep it as its own paragraph
                para, i = [line.strip()], i + 1
            out.append(f"<p>{'<br>'.join(inline(p) for p in para)}</p>")
    return "\n".join(out)


def page(md: str) -> str:
    title = next((l[2:].strip() for l in md.split("\n") if l.startswith("# ")), "Document")
    return (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>'
            f"<style>{CSS}</style></head><body>\n{md_to_html(md)}\n</body></html>\n")


def selftest() -> None:
    h = md_to_html("# T\n\nA **b** *c* `x_1<y` [l](u.md) α_err/N, i<j\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n"
                   "- one\n- two\n\n> q\n\n---\n\n1. x\n2. y")
    for want in ("<h1>T</h1>", "<strong>b</strong>", "<em>c</em>", "<code>x_1&lt;y</code>", '<a href="u.md">l</a>',
                 "α_err/N, i&lt;j", "<th>a</th>", "<td>2</td>", "<ul><li>one</li><li>two</li></ul>",
                 "<blockquote><p>q</p></blockquote>", "<hr>", "<ol><li>x</li><li>y</li></ol>"):
        assert want in h, (want, h)
    assert "<em>" not in md_to_html("a_b_c and 2 * 3 * 4")  # underscores and spaced asterisks are not emphasis
    print("selftest ok")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--chrome", default=CHROME)
    ap.add_argument("--html-only", metavar="DIR", help="write the HTML files to DIR and stop (no Chrome needed)")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    work = Path(a.html_only) if a.html_only else Path(tempfile.mkdtemp(prefix="mkpdf"))
    work.mkdir(parents=True, exist_ok=True)
    for rel in TARGETS:
        src = ROOT / rel
        page_path = work / (src.stem + ".html")
        page_path.write_text(page(src.read_text(encoding="utf-8")), encoding="utf-8")
        if a.html_only:
            print(page_path)
            continue
        pdf = src.with_suffix(".pdf")
        subprocess.run([a.chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={work / 'profile'}", f"--print-to-pdf={pdf}", page_path.as_uri()],
                       check=True, capture_output=True)
        print(f"wrote {pdf.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
