"""Pack one built book as a zip that works from a folder, offline: us zip <book>  ->  site/<book>.zip
Unzip anywhere and open index.html (no server, no network, no AI)."""
import sys, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
book = sys.argv[1]
site = ROOT / "site"
out = site / f"{book}.zip"
files = [site / "manifest.webmanifest"] + sorted((site / "assets").glob("*")) + sorted((site / book).rglob("*"))
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("understudy/index.html", f'<!DOCTYPE html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url={book}/index.html"><title>Understudy</title><a href="{book}/index.html">Open the book</a>')
    for f in files:
        if f.is_file() and f.suffix != ".zip":
            z.write(f, Path("understudy") / f.relative_to(site))
print(f"zip: {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB, {len(files)} files) - unzip, open understudy/index.html")
