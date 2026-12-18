#!/usr/bin/env python3
"""Build bookmarklet.txt from fix-order.js and inject it into index.html."""

import html
import pathlib
import re
import sys
import urllib.parse

root = pathlib.Path(__file__).parent
source = (root / "fix-order.js").read_text(encoding="utf-8")

# Safe because fix-order.js has no // comments and ends every statement with a semicolon
code = " ".join(line.strip() for line in source.splitlines() if line.strip())
bookmarklet = "javascript:" + urllib.parse.quote(code, safe="")

(root / "bookmarklet.txt").write_text(bookmarklet + "\n", encoding="utf-8")

page_path = root / "index.html"
page = page_path.read_text(encoding="utf-8")
page, count = re.subn(
    r'href="javascript:[^"]*"',
    lambda _: f'href="{html.escape(bookmarklet)}"',
    page,
)
if count != 1:
    sys.exit(f'Expected exactly one href="javascript:…" link in index.html, found {count}')
page_path.write_text(page, encoding="utf-8")

print(f"Wrote bookmarklet.txt and updated index.html ({len(bookmarklet)} characters)")
