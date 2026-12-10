"""Built pages (no model tokens): print-book.html, deck-chN.html (full flashcard deck with memory hooks, cut-out
cards when printed) and cheat-chN.html (the chapter's cheat sheet, A4). The book cheat sheet gets a print bar."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
B = ROOT / "understudy" / "build.py"
s = B.read_text(encoding="utf-8")


def rep(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit(f"{s.count(old)} matches for {old[:70]!r}")
    s = s.replace(old, new)


# collect memory hooks with the other gathered blocks
rep('''            if name in ("cheat", "fast"):''', '''            if name in ("cheat", "fast", "hook"):''')

rep('''        (out / f"print-{ch.slug}.html").write_text(page(book, f"Print · {ch.meta.get('title')}", head + note + body + foot, data=common, cls="chapter print-edition"), encoding="utf-8")''',
'''        (out / f"print-{ch.slug}.html").write_text(page(book, f"Print · {ch.meta.get('title')}", head + note + body + foot, data=common, cls="chapter print-edition"), encoding="utf-8")
        book_parts.append(f'<div class="book-part">{head}{body}<section class="print-only print-answers"><h2>Answers to "Your turn", chapter {ch.num}</h2><ol class="ans-list">{answers}</ol></section></div>')
        # the chapter's full flashcard deck (every card, every memory hook): cut-out cards when printed
        cards = [c for c in book.cards if c["chapter"] == ch.slug]
        hooks = [h for c, _, _, h in book.collect.get("hook", []) if c == ch.slug]
        deck = "".join(f'<li class="fc"><div class="fc-f"><span class="fc-n">{k}</span>{c["f"]}</div><div class="fc-b">{c["b"]}</div></li>' for k, c in enumerate(cards, 1))
        bar = (f'<div class="sheet-bar"><a class="btn ghost small" href="{ch.slug}.html">← Chapter {ch.num}</a>'
               f'<button type="button" class="btn small" data-print>Print</button><a class="btn ghost small" href="review.html">Review on a schedule</a></div>')
        (out / f"deck-{ch.slug}.html").write_text(page(book, f"Flashcards · chapter {ch.num}", bar +
            f'<h1>Flashcards: chapter {ch.num}</h1><p class="small">{len(cards)} cards: the whole chapter, front and back. On screen, tap a card to turn it. '
            f'Printed, each card is a strip: fold along the dashed line, question outside, answer inside.</p>'
            + (f'<section class="hooks"><h2>Memory hooks</h2>{"".join(hooks)}</section>' if hooks else "")
            + f'<ol class="fc-deck">{deck}</ol>', data=common, cls="chapter deckpage"), encoding="utf-8")
        cheat_html = "".join(h for c, _, _, h in book.collect.get("cheat", []) if c == ch.slug)
        (out / f"cheat-{ch.slug}.html").write_text(page(book, f"Cheat sheet · chapter {ch.num}", bar.replace("Review on a schedule", "Flashcard deck").replace('href="review.html"', f'href="deck-{ch.slug}.html"') +
            f'<h1>Cheat sheet: chapter {ch.num}</h1>{cheat_html or "<p>This chapter has no cheat sheet yet.</p>"}', data=common, cls="chapter sheetpage"), encoding="utf-8")''')

rep('''    for ch, body, toc in rendered:
        nav = ''', '''    book_parts = []
    for ch, body, toc in rendered:
        nav = ''')

rep('''    (out / "review.html").write_text(''', '''    (out / "print-book.html").write_text(page(book, f"Print · {book.meta['title']}",
        f'<div class="book-print-bar"><span>The whole book: {len(rendered)} chapters, laid out for paper. Widgets print with their default values.</span>'
        f'<button type="button" class="btn small" data-print>Print book</button></div>' + "".join(book_parts), data=common, cls="chapter print-edition bookprint"), encoding="utf-8")
    (out / "review.html").write_text(''')

# a print bar on the book cheat sheet too
rep('''collected("cheat", "Book cheat sheet", "Every chapter's cheat sheet on one page; print it for revision (two columns, black and white).")''',
    '''collected("cheat", "Book cheat sheet", "Every chapter's cheat sheet on one page; print it for revision (two columns, black and white). <button type=\\"button\\" class=\\"btn small\\" data-print>Print</button>")''')
B.write_text(s, encoding="utf-8", newline="\n")
print("build.py: print-book, decks and chapter cheat sheets")

(ROOT / "runtime" / "us-print.css").write_text((ROOT / "runtime" / "us-print.css").read_text(encoding="utf-8") + """
/* flashcard decks and cheat sheets */
.sheet-bar { display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0; }
.hooks .part-hook { margin: 10px 0; }
.fc-deck { list-style: none; padding: 0; display: grid; gap: 12px; grid-template-columns: repeat(auto-fill, minmax(min(100%, 300px), 1fr)); }
.fc { border: var(--bw) solid var(--line); border-radius: var(--r); background: var(--card); box-shadow: var(--sh) var(--sh) 0 var(--shadow);
  display: grid; grid-template-rows: auto auto; cursor: pointer; overflow: hidden; }
.fc-f { padding: 12px 14px; font-weight: 700; } .fc-f p, .fc-b p { margin: 0; }
.fc-n { display: inline-block; font: 700 .78rem var(--mono); padding: 1px 6px; margin-right: 8px; border: 2px solid var(--line); border-radius: 4px; background: var(--c-question); color: #141414; }
.fc-b { padding: 12px 14px; border-top: 2px dashed var(--line); background: var(--soft); }
.fc:not(.show) .fc-b { display: none; }
@media print {
  .sheet-bar, .deckpage .small { display: none !important; }
  .deckpage main { columns: 1 !important; }
  .fc-deck { display: block; }
  .fc { display: grid !important; grid-template-columns: 1fr 1fr; grid-template-rows: none; break-inside: avoid; box-shadow: none !important;
    border: 1pt solid #000 !important; border-radius: 0; margin: 0 0 -1pt; min-height: 22mm; }
  .fc .fc-b { display: block !important; border-top: 0; border-left: 1pt dashed #000; background: #fff !important; }
  .fc-f, .fc-b { padding: 4pt 6pt; font-size: 9pt; }
  .sheetpage main { columns: 2; column-gap: 6mm; }
  .sheetpage .part-cheat { border: 1pt solid #000 !important; box-shadow: none !important; }
}
""", encoding="utf-8", newline="\n")
print("us-print.css: decks and sheets")

J = ROOT / "runtime" / "us.js"
j = J.read_text(encoding="utf-8")
old = '''    const mb = $("#menu-btn"); if (mb) mb.onclick = menu;'''
if j.count(old) != 1:
    raise SystemExit("menu hook not found")
j = j.replace(old, old + '''
    $$(".fc").forEach(c => c.addEventListener("click", () => c.classList.toggle("show")));''')
J.write_text(j, encoding="utf-8", newline="\n")
print("us.js: flashcards turn on tap")
