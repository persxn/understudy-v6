"""W9: book-level pages assembled from the chapters: one cheat sheet, every shortcut, and mixed practice."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
B = ROOT / "understudy" / "build.py"
JS = ROOT / "runtime" / "us.js"
CSS = ROOT / "runtime" / "us.css"

build_edits = [
# collect cheat sheets and shortcuts as they render
("            return self.part(name, a, self.render_blocks(inner))",
 "            out = self.part(name, a, self.render_blocks(inner))\n"
 "            if name in (\"cheat\", \"fast\"):\n"
 "                self.book.collect.setdefault(name, []).append((self.slug, self.cur_section, getattr(self, \"cur_title\", \"\"), out))\n"
 "            return out"),
# remember each question's HTML (plain questions)
("        return (f'<div class=\"q\" id=\"{qid}\" data-q=\"{data}\"><div class=\"q-text\"><span class=\"qnum\">{qlabel}</span>{self.md(qtext)}</div>{field}'",
 "        qhtml = (f'<div class=\"q\" id=\"{qid}\" data-q=\"{data}\"><div class=\"q-text\"><span class=\"qnum\">{qlabel}</span>{self.md(qtext)}</div>{field}'"),
("        self.book.cards = []", "        self.book.cards = []\n        self.collect = {}"),
]

JS_EDITS = [
("    const r = $(\"#review\"); if (r) initReview(r);",
 "    const r = $(\"#review\"); if (r) initReview(r);\n"
 "    const mx = $(\"#mixed\"); if (mx) initMixed(mx);"),
("  /* ---------- seen sections, lost-me-here, menu ---------- */",
 r'''  /* ---------- mixed practice: questions from every section reached, shuffled, a few at a time ---------- */
  function initMixed(root) {
    const all = $$(".q", root), reached = new Set(Object.keys(P.seen));
    D.questions.forEach(q => { if (P.q[q.id] && P.q[q.id].tries) reached.add(q.section); });
    const pool = all.filter(q => reached.has((D.questions.find(x => x.id === q.id) || {}).section));
    for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]]; }
    const pick = new Set(pool.slice(0, 8));
    all.forEach(q => { q.hidden = !pick.has(q); });
    pick.forEach(q => root.appendChild(q));
    $("#mixed-note").textContent = pool.length
      ? `${Math.min(8, pool.length)} questions, mixed from ${reached.size} section${reached.size === 1 ? "" : "s"} you have reached. Reload for a new mix. Each is checked exactly as in its chapter.`
      : "Read a section (or try one of its questions) and its questions will join the mix.";
  }

  /* ---------- seen sections, lost-me-here, menu ---------- */'''),
]


def edit(path, pairs):
    s = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if s.count(old) != 1:
            raise SystemExit(f"{path.name}: {s.count(old)} matches for {old[:70]!r}")
        s = s.replace(old, new)
    path.write_text(s, encoding="utf-8", newline="\n")
    print(f"{path.name}: {len(pairs)} edits")


edit(B, build_edits[:2])
s = B.read_text(encoding="utf-8")
# after qhtml is built, store and return it (the statement continues to the end of the return expression)
i = s.index("        qhtml = (f'<div class=\"q\" id=\"{qid}\"")
j = s.index("\n\n", i)
block = s[i:j]
s = s[:i] + block + "\n        self.book.qhtml.append(qhtml)\n        return qhtml" + s[j:]
# generated questions too
i = s.index("        return (f'<div class=\"q gen\"")
s = s[:i] + "        qhtml = (f'<div class=\"q gen\"" + s[i + len("        return (f'<div class=\"q gen\""):]
j = s.index("\n\n", i)
s = s[:j] + "\n        self.book.qhtml.append(qhtml)\n        return qhtml" + s[j:]
s = s.replace("        self.cards = []\n        self.glossed", "        self.cards = []\n        self.collect = {}\n        self.qhtml = []\n        self.glossed", 1)
# section titles for the collected blocks
s = s.replace("            self.cur_section = sid\n", "            self.cur_section = sid\n            self.cur_title = title\n", 1)
# the three book pages and links from the book's home page
s = s.replace('''    (out / "review.html").write_text(''', '''    def collected(name, heading, intro):
        items = "".join(f'<section class="sheet-item"><p class="small"><a href="{c}.html#{sid}">{html.escape(t)}</a></p>{h}</section>'
                        for c, sid, t, h in book.collect.get(name, []))
        return f'<h1>{heading}</h1><p>{intro}</p>{items or "<p>None yet.</p>"}'
    (out / "cheatsheet.html").write_text(page(book, "Book cheat sheet", collected("cheat", "Book cheat sheet", "Every chapter's cheat sheet on one page; print it for revision (two columns, black and white)."), data=common, cls="chapter sheetpage"), encoding="utf-8")
    (out / "shortcuts.html").write_text(page(book, "Shortcuts", collected("fast", "Every shortcut, with why it works and when it fails", "Each one is checked against the main method in its section: follow the link to see it worked."), data=common, cls="chapter"), encoding="utf-8")
    (out / "mixed.html").write_text(page(book, "Mixed practice", '<h1>Mixed practice</h1><p id="mixed-note" class="small"></p><div id="mixed">' + "".join(book.qhtml) + '</div>', data=common, cls="chapter mixedpage"), encoding="utf-8")
    (out / "review.html").write_text(''', 1)
s = s.replace('''<a class="btn ghost big" href="plan.html">The plan</a></p></div>\'''',
              '''<a class="btn ghost big" href="plan.html">The plan</a></p>'
            f'<p class="booklinks"><a href="mixed.html">Mixed practice</a> · <a href="review.html">Flashcards</a> · <a href="cheatsheet.html">Book cheat sheet</a> · <a href="shortcuts.html">Shortcuts</a> · <a href="glossary.html">Glossary</a></p></div>\'''', 1)
B.write_text(s, encoding="utf-8", newline="\n")
print("build.py: book pages added")
edit(JS, JS_EDITS)
CSS.write_text(CSS.read_text(encoding="utf-8") + '''
/* W9 book pages */
.booklinks a { display: inline-block; padding: 10px 2px; font-weight: 800; }
.sheet-item { margin: 18px 0; }
.sheetpage .sheet-item .part-cheat { break-inside: avoid; }
@media print { .sheetpage main { columns: 2; } }
''', encoding="utf-8", newline="\n")
print("us.css: book page styles")
