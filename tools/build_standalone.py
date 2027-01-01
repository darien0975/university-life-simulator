#!/usr/bin/env python3
"""Build standalone.html by inlining css/js into index.html (Three.js CDN kept, optional)."""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
html = (ROOT / "index.html").read_text(encoding="utf-8")
css = (ROOT / "css/main.css").read_text(encoding="utf-8")
html = html.replace('<link rel="stylesheet" href="css/main.css">', f"<style>\n{css}\n</style>")
for src in ["js/data.js", "js/core.js", "js/app.js"]:
    code = (ROOT / src).read_text(encoding="utf-8")
    html = html.replace(f'<script src="{src}"></script>', f"<script>\n{code}\n</script>")
(ROOT / "standalone.html").write_text(html, encoding="utf-8")
print("standalone.html", len(html), "bytes")
