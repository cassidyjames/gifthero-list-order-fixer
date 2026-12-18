#!/usr/bin/env python3
"""Build bookmarklet.txt from fix-order.js and inject it into index.md."""

import pathlib
import re
import sys
import urllib.parse

root = pathlib.Path(__file__).parent
source = (root / "fix-order.js").read_text(encoding="utf-8")

# Safe because fix-order.js has no // comments and ends every statement with a semicolon
code = " ".join(line.strip() for line in source.splitlines() if line.strip())
# Encoding everything also keeps ( ) { } out of the URL, so it can't break Markdown or Liquid
bookmarklet = "javascript:" + urllib.parse.quote(code, safe="")

(root / "bookmarklet.txt").write_text(bookmarklet + "\n", encoding="utf-8")

page_path = root / "index.md"
page = page_path.read_text(encoding="utf-8")
page, count = re.subn(
    r"\]\(javascript:[^)\s]*\)",
    lambda _: f"]({bookmarklet})",
    page,
)
if count != 1:
    sys.exit(f"Expected exactly one [text](javascript:…) link in index.md, found {count}")
page_path.write_text(page, encoding="utf-8")

print(f"Wrote bookmarklet.txt and updated index.md ({len(bookmarklet)} characters)")
