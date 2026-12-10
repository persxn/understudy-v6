"""Screenshots of parts of a page: python tools/shot.py <book>/<page> <width> <light|dark> <outdir> <selector> [selector...]
Each selector is scrolled to the top of the viewport and captured (viewport height 800)."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent
page_path, width, scheme, outdir, *sels = sys.argv[1:]
out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    ctx = b.new_context(viewport={"width": int(width), "height": 800}, color_scheme=scheme, has_touch=int(width) < 700, is_mobile=int(width) < 700)
    pg = ctx.new_page()
    pg.goto((ROOT / "site" / page_path).as_uri()); pg.wait_for_timeout(400)
    for i, s in enumerate(sels):
        if s.startswith("click:"):
            pg.click(s[6:]); pg.wait_for_timeout(700); continue
        if s.startswith("type:"):
            sel, txt = s[5:].rsplit("=", 1); pg.fill(sel, txt); pg.wait_for_timeout(200); continue
        el = pg.locator(s).first
        el.scroll_into_view_if_needed(); pg.evaluate("(s) => document.querySelector(s).scrollIntoView({block:'start'})", s); pg.wait_for_timeout(300)
        name = f"{Path(page_path).stem}-{width}-{scheme}-{i}.png"
        pg.screenshot(path=str(out / name)); print(out / name)
    b.close()
