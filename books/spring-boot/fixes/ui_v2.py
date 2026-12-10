"""UI v2: load us-v2.css everywhere; progress bar, current-section highlight, phone Contents button."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def edit(path, pairs):
    p = ROOT / path
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        if s.count(old) != 1:
            raise SystemExit(f"{path}: {s.count(old)} matches for {old[:60]!r}")
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")
    print(f"{path}: {len(pairs)} edits")


edit("understudy/build.py", [
    ('<link rel="stylesheet" href="{rel}../assets/us.css">',
     '<link rel="stylesheet" href="{rel}../assets/us.css"><link rel="stylesheet" href="{rel}../assets/us-v2.css">'),
    ('<link rel="stylesheet" href="assets/us.css"><link rel="manifest"',
     '<link rel="stylesheet" href="assets/us.css"><link rel="stylesheet" href="assets/us-v2.css"><link rel="manifest"'),
])

edit("runtime/us.js", [
    ("    wrapTables(); codeWrap(); trackSeen();",
     r'''    wrapTables(); codeWrap(); trackSeen(); readingAids();'''),
    ("  /* ---------- seen sections, lost-me-here, menu ---------- */",
     r'''  /* ---------- reading aids: progress bar, where am I, phone contents button ---------- */
  function readingAids() {
    if (!document.body.classList.contains("chapter") || document.body.classList.contains("print-edition")) return;
    const bar = el("div", { class: "progress", "aria-hidden": "true" }); document.body.appendChild(bar);
    const toc = $(".toc"), links = toc ? $$("a", toc) : [], secs = $$(".sec");
    let ticking = false;
    const update = () => {
      ticking = false;
      const h = document.documentElement, max = h.scrollHeight - h.clientHeight;
      bar.style.width = (max > 0 ? Math.min(100, 100 * h.scrollTop / max) : 0) + "%";
      let cur = null; for (const s of secs) { if (s.getBoundingClientRect().top < 140) cur = s.id; }
      links.forEach(a => a.classList.toggle("here", a.getAttribute("href") === "#" + cur));
    };
    window.addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    update();
    if (toc) {
      const fab = el("button", { class: "toc-fab", type: "button", "aria-label": "Contents of this chapter" }, "☰ Contents");
      fab.onclick = () => {
        const list = $("ol", toc).cloneNode(true);
        sheet('<h3>In this chapter</h3><nav class="toc-sheet"></nav>', b => {
          $(".toc-sheet", b).appendChild(list);
          $$("a", b).forEach(a => a.addEventListener("click", () => closeSheet()));
        });
      };
      document.body.appendChild(fab);
    }
  }

  /* ---------- seen sections, lost-me-here, menu ---------- */'''),
])
