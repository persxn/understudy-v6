"""Print a page to PDF with the browser's print engine (the same one a reader's Print button uses).
  python tools/pdf.py <book>/<page.html> <out.pdf>"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent
src, dst = sys.argv[1], Path(sys.argv[2])
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    pg = b.new_page()
    pg.goto((ROOT / "site" / src).as_uri()); pg.wait_for_timeout(500)
    pg.emulate_media(media="print")
    dst.parent.mkdir(parents=True, exist_ok=True)
    pg.pdf(path=str(dst), format="A4", print_background=False, prefer_css_page_size=True)
    b.close()
import subprocess
print(f"pdf: {dst} ({dst.stat().st_size // 1024} KB)")
