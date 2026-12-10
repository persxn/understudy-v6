"""`us printcheck <book> [page…]`: what the browser would print, checked like a viewport (W-print).

For each chapter page (and print-book.html): open it, run the print preparation (folds open, animations at their last
step), switch to print media at A4 width, and report
  CLIPPED  an element whose content is cut off (overflow hidden or scrolling) - code or output lost on paper;
  NOBREAK  an element told never to break that is taller than a page - it is pushed whole or cut;
  WIDE     anything wider than the paper.
Exit 1 if any problem. Found the long-section bug of 2026-12-11 (code cut at the column edge).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JS = r"""() => {
  const out = [], pageH = 1123 * 0.85, W = document.documentElement.clientWidth;
  for (const el of document.querySelectorAll('main *')) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const name = el.tagName.toLowerCase() + (el.classList.length ? '.' + [...el.classList].join('.') : '');
    const ov = [cs.overflowX, cs.overflowY];
    if (el.tagName !== 'TEXTAREA' && ov.some(o => o !== 'visible') && (el.scrollHeight > el.clientHeight + 4 || el.scrollWidth > el.clientWidth + 4))
      out.push('CLIPPED ' + name + ' content ' + el.scrollWidth + 'x' + el.scrollHeight + ' in ' + el.clientWidth + 'x' + el.clientHeight);
    if ((cs.breakInside === 'avoid' || cs.breakInside === 'avoid-page') && el.getBoundingClientRect().height > pageH)
      out.push('NOBREAK ' + name + ' ' + Math.round(el.getBoundingClientRect().height) + 'px tall');
  }
  if (document.documentElement.scrollWidth > W + 2) out.push('WIDE page ' + document.documentElement.scrollWidth + 'px on ' + W + 'px paper');
  return [...new Set(out)];
}"""


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        print(__doc__); return 2
    import tomllib
    from playwright.sync_api import sync_playwright
    from understudy.lock import Lock
    book = sys.argv[1]
    site = ROOT / "site" / book
    pages = sys.argv[2:] or [c for c in tomllib.loads((ROOT / "books" / book / "book.toml").read_text(encoding="utf-8"))["chapters"]
                             if (site / f"{c}.html").exists()] + ["print-book", "cheatsheet"] + sorted(f.stem for f in site.glob("deck-*.html")) + sorted(f.stem for f in site.glob("cheat-*.html"))
    bad = 0
    with Lock("site"), sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        for name in pages:
            pg = b.new_page(viewport={"width": 1280, "height": 900})
            pg.goto((site / f"{name}.html").as_uri()); pg.wait_for_timeout(700)
            pg.evaluate("window.dispatchEvent(new Event('beforeprint'))")
            pg.emulate_media(media="print"); pg.set_viewport_size({"width": 794, "height": 1123}); pg.wait_for_timeout(250)
            probs = pg.evaluate(JS)
            bad += len(probs)
            for x in probs[:8]:
                print(f"  {name}: {x}")
            pg.close()
        b.close()
    print(f"printcheck {book}: {len(pages)} pages -> {bad} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
