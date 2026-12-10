"""The library page (site/index.html): a neobrutalist loading screen that opens into the library's graph view.

Each book's build writes site/<book>/shelf.json (title, promise, chapters with their sections and question ids,
planned chapters); this page reads them all at build time, so it costs no model tokens. The reader's progress is
read from each book's localStorage key in the page.
"""
import html, json
from pathlib import Path


def summary(book, chapters, rendered, graph):
    """What the library needs to know about one book (written next to the book's pages)."""
    secs = {}
    for s in book.sections:
        secs.setdefault(s["chapter"], []).append({"id": s["id"], "num": s["num"], "time": s["time"],
                                                   "q": [q["id"] for q in book.questions if q["section"] == s["id"]]})
    return {"book": book.name, "title": book.meta["title"], "promise": book.meta.get("promise", ""),
            "chapters": [{"slug": ch.slug, "num": ch.num, "title": ch.meta.get("title", ""),
                          "colour": graph["chapters"][i]["colour"], "sections": secs.get(ch.slug, [])}
                         for i, (ch, _, _) in enumerate(rendered)],
            "planned": book.meta.get("planned", [])}


def page(site: Path):
    books = []
    for d in sorted(p for p in site.iterdir() if p.is_dir() and (p / "shelf.json").exists()):
        books.append(json.loads((d / "shelf.json").read_text(encoding="utf-8")))
    n_ch = sum(len(b["chapters"]) for b in books)
    n_sec = sum(len(c["sections"]) for b in books for c in b["chapters"])
    n_q = sum(len(s["q"]) for b in books for c in b["chapters"] for s in c["sections"])
    data = json.dumps(books, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Understudy</title><meta name="claude:search" content="Understudy's library of offline study books: a loading screen opens into a graph of every book and its chapters, with your progress on each section. Neobrutalist look: thick borders, hard shadows, bold type; light and dark (Catppuccin).">
<meta name="color-scheme" content="light dark">
<link rel="stylesheet" href="assets/us.css"><link rel="stylesheet" href="assets/us-v2.css"><link rel="stylesheet" href="assets/us-dark.css"><link rel="stylesheet" href="assets/shelf.css">
<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="assets/icon.svg"></head>
<body class="shelf">
<div class="boot" id="boot" role="status" aria-label="Opening the library">
  <div class="boot-card">
    <p class="boot-kicker">Offline study books</p>
    <p class="boot-word"><span>Under</span><span class="hl">study</span></p>
    <div class="boot-bar" aria-hidden="true">{"<i></i>" * 12}</div>
    <p class="boot-line"><span class="pr">$</span> open library <span class="dim">→</span> {len(books)} book{"s" if len(books) != 1 else ""} · {n_ch} chapters · {n_sec} sections · {n_q} questions</p>
    <button type="button" class="boot-skip">Open now</button>
  </div>
</div>
<header class="lib-top"><a class="brand" href="index.html"><span class="logo">U</span><span class="bt">Understudy</span></a>
  <span class="lib-meta">{n_ch} chapters · {n_q} questions · works offline · no account · no AI</span></header>
<main id="main" class="lib">
  <section class="lib-hero"><p class="kicker">Welcome</p><h1>Your library</h1><p class="promise">Each column is a book; each card a chapter. The squares are its sections: they fill as you solve them. Tap a chapter to open it.</p></section>
  <div class="lib-graph" id="lib-graph"></div>
</main>
<script id="us-shelf" type="application/json">{data}</script>
<script src="assets/us.js"></script><script src="assets/shelf.js"></script>
</body></html>"""
