"""Turns CASE_STUDY.md into a formatted one-page PDF using Microsoft Edge.

Usage: python make_case_study_pdf.py
Edit CASE_STUDY.md, then run this again. It handles only the formatting that file uses.
"""
import html, os, re, subprocess, tempfile
from pathlib import Path

HERE = Path(__file__).parent
SOURCE, TARGET = HERE / "CASE_STUDY.md", HERE / "Case Study - Release Review Agent.pdf"

STYLE = """
@page { size: A4; margin: 13mm 15mm; }
body { font: 10.2pt/1.38 "Segoe UI", Arial, sans-serif; color: #1f2933; margin: 0; }
h1 { font-size: 19pt; color: #12355b; margin: 0 0 2px; }
h2 { font-size: 11.5pt; color: #12355b; border-bottom: 1px solid #c9d3df; margin: 10px 0 4px; }
p { margin: 4px 0; } ul, ol { margin: 4px 0; padding-left: 18px; }
table { border-collapse: collapse; width: 100%; margin: 4px 0; font-size: 9.4pt; }
th { background: #12355b; color: white; text-align: left; }
th, td { border: 1px solid #c9d3df; padding: 4px 7px; }
"""


def inline(text):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(text, quote=False))


def to_html(markdown):
    out = []
    for block in re.split(r"\n\s*\n", markdown.strip()):
        lines = block.splitlines()
        if lines[0].startswith("#"):
            level = len(lines[0]) - len(lines[0].lstrip("#"))
            out.append(f"<h{level}>{inline(lines[0].lstrip('# '))}</h{level}>")
        elif lines[0].startswith("|"):
            rows = [[c.strip() for c in x.strip().strip("|").split("|")] for x in lines
                    if not re.match(r"^\|[\s\-|:]+\|$", x)]
            out.append("<table>" + "".join(
                "<tr>" + "".join(f"<{tag}>{inline(c)}</{tag}>" for c in row) + "</tr>"
                for row, tag in zip(rows, ["th"] + ["td"] * len(rows))) + "</table>")
        elif re.match(r"^(- |\d+\. )", lines[0]):
            tag = "ul" if lines[0].startswith("- ") else "ol"
            items = "".join(f"<li>{inline(re.sub(r'^(- |\d+\. )', '', x))}</li>" for x in lines)
            out.append(f"<{tag}>{items}</{tag}>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return f'<!DOCTYPE html><meta charset="utf-8"><style>{STYLE}</style>' + "".join(out)


def find_edge():
    for root in ("PROGRAMFILES(X86)", "PROGRAMFILES"):
        edge = Path(os.environ.get(root, "")) / "Microsoft/Edge/Application/msedge.exe"
        if edge.is_file():
            return edge
    raise SystemExit("Microsoft Edge was not found.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        page = Path(tmp) / "case.html"
        page.write_text(to_html(SOURCE.read_text(encoding="utf-8")), encoding="utf-8")
        TARGET.unlink(missing_ok=True)
        subprocess.run([str(find_edge()), "--headless", "--disable-gpu", f"--user-data-dir={tmp}/profile",
                        "--no-pdf-header-footer", f"--print-to-pdf={TARGET}", page.as_uri()],
                       check=True, capture_output=True, timeout=90)
    if not TARGET.exists():
        raise SystemExit("The PDF was not created. Close it if it is open, then try again.")
    pages = len(re.findall(rb"/Type\s*/Page\b", TARGET.read_bytes()))
    print(f"Created: {TARGET.name} ({pages} page{'s' if pages != 1 else ''})")
