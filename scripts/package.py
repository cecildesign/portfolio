#!/usr/bin/env python3
"""Build the site, then copy only what the live site needs into dist/ for Netlify.

Run from the project root:  python3 scripts/package.py
Then drag the dist folder onto https://app.netlify.com/drop
"""
import html, os, re, shutil, subprocess, sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py")], check=True)

pages = ["index.html", "about.html", "404.html"] + [f"work/{f}" for f in sorted(os.listdir(ROOT / "work")) if f.endswith(".html")]
files = set(pages) | {"_headers", "css/tokens.css", "css/styles.css", "js/main.js"}
missing = []
for p in pages:
    base = os.path.dirname(p)
    for ref in re.findall(r'(?:href|src|poster)="([^"]+)"', (ROOT / p).read_text()):
        ref = html.unescape(ref)
        if ref.startswith(("http", "mailto:", "#", "data:")):
            continue
        path = unquote(ref.split("#")[0].split("?")[0])
        if not path or path == "/":
            continue
        rel = path.lstrip("/") if path.startswith("/") else os.path.normpath(os.path.join(base, path))
        (files.add(rel) if (ROOT / rel).is_file() else missing.append(f"{p} -> {ref}"))

if missing:
    sys.exit("Broken links, not packaging:\n  " + "\n  ".join(missing))

shutil.rmtree(DIST, ignore_errors=True)
for f in sorted(files):
    dest = DIST / f
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / f, dest)

size = sum(p.stat().st_size for p in DIST.rglob("*") if p.is_file())
print(f"Packaged {len(files)} files ({size / 1e6:.1f} MB) into dist/")
