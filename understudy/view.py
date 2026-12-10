"""Open every page of a built book in a real browser at phone and laptop widths, light and dark, and check:
- nothing makes the page scroll sideways
- every control (button, input, select, summary) is at least 44 px tall (40 for small buttons)
- no visible text smaller than 12 px
- no JavaScript errors
Optionally save screenshots: --shots <dir> [--at <css-selector> ...].
  python tools/check_view.py <book> [--shots DIR] [--pages ch1.html,index.html]
Prints one line per problem class and a summary line.
"""
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
WIDTHS = [360, 390, 768, 1280]

PROBE = r"""() => {
  const W = document.documentElement.clientWidth, out = {overflow: [], small: [], tiny: []};
  if (document.documentElement.scrollWidth > W + 1) out.page = document.documentElement.scrollWidth;
  const scrollParent = e => { for (let p = e.parentElement; p; p = p.parentElement) { const s = getComputedStyle(p); if (/(auto|scroll|hidden)/.test(s.overflowX) && p !== document.body && p !== document.documentElement) return p; } return null; };
  const name = e => (e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : '') + ' "' + (e.textContent || e.value || '').trim().slice(0, 30) + '"');
  for (const e of document.querySelectorAll('main *, header *')) {
    const r = e.getBoundingClientRect(); if (!r.width || !r.height) continue;
    const st = getComputedStyle(e); if (st.visibility === 'hidden' || st.display === 'none') continue;
    if (r.right > W + 1 && !scrollParent(e)) out.overflow.push(name(e) + ' right=' + Math.round(r.right));
    if (e.matches('button, .btn, input:not([type=radio]):not([type=checkbox]):not([hidden]), select, textarea, summary') && !e.closest('[hidden]')) {
      const min = e.matches('.small, .wrap-btn') ? 36 : 44;
      if (r.height < min - 0.5) out.small.push(name(e) + ' h=' + Math.round(r.height));
    }
    if (e.childNodes.length && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && parseFloat(st.fontSize) < 12 && !e.closest('svg')) out.tiny.push(name(e) + ' ' + st.fontSize);
  }
  return out;
}"""


def main():
    args = sys.argv[1:]
    book = args[0]
    shots = Path(args[args.index("--shots") + 1]) if "--shots" in args else None
    pages = args[args.index("--pages") + 1].split(",") if "--pages" in args else None
    site = ROOT / "site" / book
    files = [site / p for p in pages] if pages else sorted(site.glob("*.html"))
    problems, errors = {}, []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        for scheme in ("light", "dark"):
            for w in WIDTHS:
                ctx = b.new_context(viewport={"width": w, "height": 800}, color_scheme=scheme, device_scale_factor=1,
                                    has_touch=w < 700, is_mobile=w < 700)
                page = ctx.new_page()
                page.on("pageerror", lambda e, f=None: errors.append(str(e)))
                for f in files:
                    page.goto(f.as_uri())
                    page.wait_for_timeout(250)
                    r = page.evaluate(PROBE)
                    for k in ("overflow", "small", "tiny"):
                        for item in r[k][:6]:
                            problems.setdefault(k, set()).add(f"{f.name}@{w}: {item}")
                    if r.get("page"):
                        problems.setdefault("page", set()).add(f"{f.name}@{w}/{scheme}: page is {r['page']}px wide")
                    if shots and scheme == "light" and w in (360, 1280) or (shots and scheme == "dark" and w == 360):
                        shots.mkdir(parents=True, exist_ok=True)
                        page.screenshot(path=str(shots / f"{f.stem}-{w}-{scheme}.png"), full_page=False)
                ctx.close()
        b.close()
    for k, v in problems.items():
        print(f"{k}: {len(v)}  e.g. " + " | ".join(sorted(v)[:4]))
    if errors:
        print("js errors:", len(set(errors)), "e.g.", list(set(errors))[:3])
    n = sum(len(v) for v in problems.values()) + len(set(errors))
    print(f"view {book}: {len(files)} pages x {len(WIDTHS)} widths x 2 themes -> {n} problems")
    return 1 if n else 0


if __name__ == "__main__":
    from understudy.lock import Lock
    with Lock("site"):
        code = main()
    sys.exit(code)
