"""Print a page to PDF with the browser's print engine (the same one a reader's Print button uses).

  us pdf <book>/<page.html> <out.pdf> [--illustrated]

--illustrated: every interactive part (widgets, step-through animations, slider charts) is first photographed as
it looks on screen with its default values (animations at their last step), and the photograph is printed in its
place, captioned "Interactive on the web page: shown here with its default values". Without it, the print edition
leaves widgets out (they need a screen) and prints animations as numbered lists.
"""
import base64, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOT_W = 430          # a phone-width rendering reads well in one print column

PREP = """() => {
  // step every animation to its last frame, so the picture shows the whole exchange
  for (const box of document.querySelectorAll('.seq, .frames')) {
    const next = box.querySelector('.next');
    for (let i = 0; next && !next.disabled && i < 80; i++) next.click();
  }
  return document.querySelectorAll('.widget, .seq.live, .explore').length;
}"""


def main():
    src, dst = sys.argv[1], Path(sys.argv[2])
    illustrated = "--illustrated" in sys.argv
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        pg = b.new_page(viewport={"width": SHOT_W, "height": 1000}, device_scale_factor=2, reduced_motion="reduce")
        pg.goto((ROOT / "site" / src).as_uri()); pg.wait_for_timeout(600)
        shots = 0
        if illustrated:
            n = pg.evaluate(PREP); pg.wait_for_timeout(300)
            pg.add_style_tag(content=".seq-ctl, .frames-ctl, .ex-btns, .ex-check { display: none !important; }")
            for _ in range(n):
                el = pg.locator(".widget, .seq.live, .explore").first     # replaced ones no longer match
                if el.count() == 0:
                    break
                try:
                    el.scroll_into_view_if_needed(); pg.wait_for_timeout(80)
                    png = base64.b64encode(el.screenshot()).decode()
                except Exception:
                    el.evaluate("e => e.classList.remove('widget', 'live', 'explore')")   # skip it, keep going
                    continue
                el.evaluate("""(e, png) => {
                  const f = document.createElement('figure'); f.className = 'widget-shot';
                  f.innerHTML = '<img alt="" src="data:image/png;base64,' + png + '"><figcaption>Interactive on the web page: shown here with its default values.</figcaption>';
                  if (e.classList.contains('seq')) {            // keep the step list as text, after the picture
                    const list = e.querySelector('.seq-fallback'); e.before(f); if (list) { list.classList.add('seq-steps-print'); f.after(list); } e.remove();
                  } else {
                    if (e.classList.contains('explore')) { const fig = e.previousElementSibling; if (fig && fig.matches('figure.has-explore')) fig.remove(); }
                    e.replaceWith(f);
                  }
                }""", png)
                shots += 1
            pg.add_style_tag(content="""
              figure.widget-shot { break-inside: avoid; margin: 6pt 0; border: 1pt solid #000; padding: 3pt; }
              figure.widget-shot img { width: 100%; height: auto; display: block; }
              figure.widget-shot figcaption { font-size: 7pt; font-style: italic; padding-top: 2pt; }
              @media print { ol.seq-steps-print { display: block !important; font-size: 8.4pt; margin: 2pt 0 6pt; } }""")
        pg.emulate_media(media="print")
        pg.set_viewport_size({"width": 794, "height": 1123}); pg.wait_for_timeout(200)   # A4 at 96 dpi
        wide = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        if wide > 2:   # the browser would silently shrink every page to fit; that once made a chapter unreadably small
            print(f"WARNING: something is {wide}px wider than the paper; the PDF would be scaled down")
        dst.parent.mkdir(parents=True, exist_ok=True)
        pg.pdf(path=str(dst), format="A4", print_background=False, prefer_css_page_size=True)
        b.close()
    print(f"pdf: {dst} ({dst.stat().st_size // 1024} KB{f', {shots} interactive parts pictured' if illustrated else ''})")


if __name__ == "__main__":
    main()
