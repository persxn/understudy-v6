"""`us text <book> <chN> [section-id]`: the chapter as the reader sees it, in plain text, for reviewers.

A reviewer that reads the Markdown source cannot see code files, real program output or computed numbers, and pays
for SVG source it cannot picture. This renders the built page (every fold open, every animation as its step list,
every widget at its default values) and writes `build-text/<book>/<chN>[-<section>].txt`. About a third of the tokens
of the source, and it is what the reader sees. Prints the path and the word count.
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

JS = r"""(only) => {
  document.querySelectorAll('details').forEach(d => d.open = true);
  const main = document.querySelector('main').cloneNode(true);
  const kill = 'nav, .toc, .printrow, .ch-nav, button, .wrap-btn, .seq-stage, .seq-ctl, .seq-cap, script, style, .print-only, input[type=range]';
  main.querySelectorAll(kill).forEach(e => e.remove());
  const mark = (el, head, tail) => { el.insertAdjacentText('beforebegin', '\n' + head + '\n'); if (tail) el.insertAdjacentText('afterend', '\n' + tail + '\n'); };
  main.querySelectorAll('svg').forEach(s => { const t = s.getAttribute('aria-label') || (s.querySelector('title') || {}).textContent || 'a picture';
    const r = document.createElement('p'); r.textContent = '[PICTURE: ' + t.trim() + ']'; s.replaceWith(r); });
  main.querySelectorAll('figure.code').forEach(f => { const t = (f.querySelector('.code-title') || {}).textContent || ''; mark(f, '[CODE ' + t.trim() + ']', '[END CODE]'); });
  main.querySelectorAll('figure.term').forEach(f => { const t = (f.querySelector('figcaption') || {}).textContent || ''; mark(f, '[REAL OUTPUT ' + t.trim() + ']', '[END OUTPUT]'); });
  main.querySelectorAll('.widget').forEach(w => mark(w, '[INTERACTIVE WIDGET, shown at its default values]', '[END WIDGET]'));
  main.querySelectorAll('.seq-fallback').forEach(w => mark(w, '[ANIMATION, as its list of steps]', '[END ANIMATION]'));
  main.querySelectorAll('summary').forEach(s => s.insertAdjacentText('afterbegin', '[FOLD] '));
  main.querySelectorAll('.tag').forEach(t => { t.insertAdjacentText('afterbegin', '['); t.insertAdjacentText('beforeend', ']'); });
  main.querySelectorAll('h1, h2, h3, h4').forEach(h => h.insertAdjacentText('afterbegin', '#'.repeat(+h.tagName[1]) + ' '));
  main.querySelectorAll('li').forEach(li => { const ol = li.parentElement && li.parentElement.tagName === 'OL';
    li.insertAdjacentText('afterbegin', ol ? ([...li.parentElement.children].indexOf(li) + (+li.parentElement.getAttribute('start') || 1)) + '. ' : '- '); });
  main.querySelectorAll('code').forEach(c => { if (!c.closest('pre')) { c.insertAdjacentText('afterbegin', '`'); c.insertAdjacentText('beforeend', '`'); } });
  let root = main;
  if (only) { const s = main.querySelector('#' + CSS.escape(only)); if (!s) return null; root = s; }
  document.body.appendChild(root); root.style.whiteSpace = 'normal';
  return root.innerText;
}"""


def render(book, ch, only=None):
    from playwright.sync_api import sync_playwright
    from understudy.lock import Lock
    page = ROOT / "site" / book / f"{ch}.html"
    with Lock("site"), sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        pg = b.new_page(viewport={"width": 390, "height": 900})
        pg.goto(page.as_uri()); pg.wait_for_timeout(600)
        t = pg.evaluate(JS, only)
        ids = pg.evaluate("() => [...document.querySelectorAll('section.sec')].map(s => s.id)")
        b.close()
    if t is None:
        raise SystemExit(f"no section '{only}' in {ch}; sections: {', '.join(ids)}")
    t = re.sub(r"\n{3,}", "\n\n", t).strip() + "\n"
    return t


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        print(__doc__); return 2
    book, ch = sys.argv[1], sys.argv[2]
    only = sys.argv[3] if len(sys.argv) > 3 else None
    t = render(book, ch, only)
    out = ROOT / "build-text" / book / (f"{ch}-{only}.txt" if only else f"{ch}.txt")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(t, encoding="utf-8")
    print(f"{out.relative_to(ROOT)}: {len(t.split())} words")
    return 0


if __name__ == "__main__":
    sys.exit(main())
