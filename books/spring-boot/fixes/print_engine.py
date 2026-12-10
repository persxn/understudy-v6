"""Print engine in the browser: Print chapter / Print book; widgets and animations print with default values."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def edit(path, pairs):
    p = ROOT / path
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        if s.count(old) != 1:
            raise SystemExit(f"{path}: {s.count(old)} matches for {old[:70]!r}")
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")
    print(f"{path}: {len(pairs)} edits")


edit("runtime/us.js", [
    # each stepper can jump to its last frame (for print)
    ("    const go = d => { i = Math.max(0, Math.min(n - 1, i + d)); draw(d > 0); };",
     "    const go = d => { i = Math.max(0, Math.min(n - 1, i + d)); draw(d > 0); };\n"
     "    box._toEnd = () => { i = n - 1; draw(false); };"),
    # before printing: open folds, animations to their last step, then the browser lays it out
    ("    const openAll = () => $$(\"details\").forEach(d => { if (!d.open) { d.dataset.wasClosed = \"1\"; d.open = true; } });",
     "    const openAll = () => {\n"
     "      $$(\"details\").forEach(d => { if (!d.open && !d.classList.contains(\"own\")) { d.dataset.wasClosed = \"1\"; d.open = true; } });\n"
     "      $$(\".seq\").forEach(s => s._toEnd && s._toEnd());\n"
     "    };\n"
     "    US.printNow = () => { openAll(); setTimeout(() => window.print(), 120); };\n"
     "    document.addEventListener(\"click\", e => { if (e.target.closest(\"[data-print]\")) { e.preventDefault(); US.printNow(); } });"),
])

edit("understudy/build.py", [
    ("· <a href=\"print-{ch.slug}.html\">Print edition</a></p></div>'",
     "</p><p class=\"printrow\"><button type=\"button\" class=\"btn ghost small\" data-print>Print chapter</button> <a class=\"btn ghost small\" href=\"print-book.html\">Print book</a> <a class=\"btn ghost small\" href=\"deck-{ch.slug}.html\">Flashcard deck</a> <a class=\"btn ghost small\" href=\"cheat-{ch.slug}.html\">Cheat sheet</a></p></div>'"),
])

css = ROOT / "runtime" / "us-print.css"
css.write_text("""/* Print engine: what the browser prints when a reader presses Print chapter / Print book (or Ctrl+P).
   Widgets and step animations print as they look with their default values; controls never print. */
.printrow { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 0; }
.book-print-bar { position: sticky; top: 0; z-index: 25; display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between;
  padding: 10px 16px; background: var(--c-question); color: #141414; border-bottom: 3px solid var(--line); font-weight: 700; }
.book-print-bar .btn { background: var(--card); color: var(--ink); }
.book-part { break-before: page; }
@media print {
  .printrow, .book-print-bar, .toc-fab, .progress { display: none !important; }
  .widget { display: block !important; break-inside: avoid; box-shadow: none !important; border: 1pt solid #000 !important; padding: 4pt 6pt; margin: 6pt 0; }
  .widget::after, .seq.live .seq-stage::after { content: "Interactive on the web page: shown here with its default values."; display: block;
    font: italic 7pt var(--font); color: #333; padding-top: 2pt; }
  .widget input, .widget select, .widget textarea { border: 1pt solid #000 !important; min-height: 0 !important; padding: 1pt 3pt !important; font-size: 8pt !important; }
  .widget .switch button, .widget button { display: none !important; }
  .seq.live .seq-stage { display: block !important; break-inside: avoid; }
  .seq.live .seq-stage svg { width: 100% !important; height: auto !important; }
  .seq-cap, .seq-ctl { display: none !important; }
  .seq.live .seq-fallback { display: block !important; font-size: 8pt; margin: 2pt 0 6pt; }
  .book-part { break-before: page; }
  .bar32 span { height: 14pt; font-size: 7pt; }
}
""", encoding="utf-8", newline="\n")
print("us-print.css written")

edit("understudy/build.py", [
    ('<link rel="stylesheet" href="{rel}../assets/us-dark.css">', '<link rel="stylesheet" href="{rel}../assets/us-dark.css"><link rel="stylesheet" href="{rel}../assets/us-print.css">'),
])
