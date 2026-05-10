#!/usr/bin/env python3
"""Convert a Markdown file to PDF.

Usage: md_to_pdf.py <input.md>
Output: <input>.pdf next to the input file.
Exit code: 0 on success, non-zero on any error (with message on stderr).
"""
import sys
from pathlib import Path

import markdown
from weasyprint import CSS, HTML

CSS_TEMPLATE = """
@page {
    size: A4;
    margin: 1.8cm 1.6cm;
}
body {
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
    font-size: 10.5pt;
    line-height: 1.45;
    color: #222;
}
h1 {
    font-size: 20pt;
    margin: 0 0 0.2em 0;
    border-bottom: 1.5px solid #222;
    padding-bottom: 0.15em;
}
h2 {
    font-size: 13pt;
    margin: 1.1em 0 0.4em 0;
    color: #1a1a1a;
    border-bottom: 0.6px solid #aaa;
    padding-bottom: 0.1em;
}
h3 {
    font-size: 11.5pt;
    margin: 0.9em 0 0.3em 0;
}
p { margin: 0.4em 0; }
ul { margin: 0.3em 0 0.4em 1.2em; padding: 0; }
li { margin: 0.15em 0; }
strong { color: #111; }
a { color: #1a4ea0; text-decoration: none; }
table {
    border-collapse: collapse;
    margin: 0.4em 0;
    font-size: 10pt;
}
th, td {
    border: 0.5px solid #999;
    padding: 0.2em 0.5em;
}
th { background: #f0f0f0; }
code {
    font-family: "SF Mono", Menlo, Consolas, monospace;
    font-size: 9.5pt;
    background: #f4f4f4;
    padding: 0.05em 0.25em;
    border-radius: 3px;
}
pre {
    background: #f4f4f4;
    padding: 0.6em 0.8em;
    border-radius: 4px;
    overflow-x: auto;
}
pre code { background: transparent; padding: 0; }
"""


def fail(msg: str, code: int = 1) -> None:
    print(msg, file=sys.stderr)
    sys.exit(code)


def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: md_to_pdf.py <input.md>", 2)

    src = Path(sys.argv[1])
    if not src.exists():
        fail(f"input not found: {src}")
    if not src.is_file():
        fail(f"input is not a file: {src}")

    md_text = src.read_text(encoding="utf-8")
    if not md_text.strip():
        fail(f"input is empty: {src}")

    html_body = markdown.markdown(
        md_text,
        extensions=["extra", "sane_lists", "smarty"],
    )
    html_doc = (
        "<!DOCTYPE html><html><head><meta charset='utf-8'></head>"
        f"<body>{html_body}</body></html>"
    )

    out = src.with_suffix(".pdf")
    try:
        HTML(string=html_doc).write_pdf(str(out), stylesheets=[CSS(string=CSS_TEMPLATE)])
    except Exception as e:
        fail(f"PDF rendering failed: {e}")

    print(str(out))


if __name__ == "__main__":
    main()
