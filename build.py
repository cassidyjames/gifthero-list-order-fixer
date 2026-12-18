#!/usr/bin/env python3
"""Build bookmarklet.txt and index.html from fix-order.js."""

import html
import pathlib
import urllib.parse

root = pathlib.Path(__file__).parent
source = (root / "fix-order.js").read_text(encoding="utf-8")

# Safe because fix-order.js has no // comments and ends every statement with a semicolon
code = " ".join(line.strip() for line in source.splitlines() if line.strip())
bookmarklet = "javascript:" + urllib.parse.quote(code, safe="")

(root / "bookmarklet.txt").write_text(bookmarklet + "\n", encoding="utf-8")
(root / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Fix GiftHero list order</title>
<style>
  body {{ font: 1.1rem/1.5 system-ui, sans-serif; max-width: 40rem; margin: 3rem auto; padding: 0 1rem; }}
  a.bookmarklet {{ display: inline-block; padding: 0.5rem 1rem; border-radius: 0.5rem; background: #e01b24; color: white; text-decoration: none; font-weight: bold; }}
</style>
</head>
<body>
<h1>Fix GiftHero list order</h1>
<p>Drag this button to your bookmarks bar:</p>
<p><a class="bookmarklet" href="{html.escape(bookmarklet)}">Fix GiftHero order</a></p>
<p>Then open one of your GiftHero wish lists and click the bookmark. It renumbers every item so the order you see now sticks, and drag-and-drop reordering works properly again.</p>
<p>This uses GiftHero's private API, which isn't documented and could change at any time.</p>
</body>
</html>
""", encoding="utf-8")

print(f"Wrote bookmarklet.txt and index.html ({len(bookmarklet)} characters)")
