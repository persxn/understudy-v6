"""Click through a built book's interactive parts in a real browser (phone size) and report what broke.
  python tools/smoke.py <book>"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
book = sys.argv[1]
site = ROOT / "site" / book
fails, errors = [], []


def check(cond, msg):
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    ctx = b.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True, accept_downloads=True)
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto((site / "ch1.html").as_uri()); pg.wait_for_timeout(300)

    # 1. a numeric question: wrong (known mistake) -> mistake message + hint 1; wrong again -> hint 2; third -> solution
    q = pg.locator("#wait .q.gen").first
    check(q.locator(".reveal").is_disabled(), "solution button should be locked before an attempt")
    q.locator("input.ans").fill("4095"); q.locator(".check").click()
    fb = q.locator(".q-fb").inner_text()
    check("largest" in fb and "Hint 1" in fb, f"mistake message + hint 1 expected, got: {fb[:80]}")
    check(not q.locator(".reveal").is_disabled(), "solution button should unlock after an attempt")
    q.locator("input.ans").fill("100"); q.locator(".check").click()
    check("Hint 2" in q.locator(".q-fb").inner_text(), "hint 2 expected on second wrong try")
    q.locator("input.ans").fill("101"); q.locator(".check").click()
    check("Solution" in q.locator(".q-fb").inner_text(), "solution expected on third wrong try")
    q.locator("input.ans").fill("4096"); q.locator(".check").click()
    check("Correct" in q.locator(".q-fb").inner_text(), "correct answer not accepted")

    # 2. a choice question
    qc = pg.locator("#wait .q").nth(1)
    qc.locator(".opt").nth(1).click(); qc.locator(".check").click()
    check("Correct" in qc.locator(".q-fb").inner_text(), "choice question: right option not accepted")

    # 3. an explain question with key points
    qe = pg.locator("#wait .q").nth(2)
    qe.locator("textarea").fill("A computer runs many programs at once; the operating system must decide which program gets a connection, and the port number is the label that picks it.")
    qe.locator(".check").click()
    check("All the key points" in qe.locator(".q-fb").inner_text(), "explain: a full answer should hit every key point: " + qe.locator(".q-fb").inner_text()[:120])

    # 3b. W3: re-solve the worked example with your own numbers; regenerate the practice question
    ex = pg.locator("#ex-ports")
    ex.locator("details.own summary").click()
    ex.locator("[data-n=bits]").fill("10"); pg.wait_for_timeout(100)
    t = ex.inner_text()
    check("1,024" in t or "1024" in t, "own numbers: 10 bits should give 1024 in the steps")
    check("1023" in t, "own numbers: 10 bits should give largest 1023")
    ex.locator("[data-n=bits]").fill("99"); pg.wait_for_timeout(100)
    check("must be a whole number" in ex.inner_text(), "own numbers: out-of-range input should be refused")
    before = q.locator(".q-text").inner_text()
    q.locator(".newnums").click(); pg.wait_for_timeout(100)
    after = q.locator(".q-text").inner_text()
    check(before != after, "New numbers should change the question")
    import re as _re
    bits = int(_re.search(r"in (\d+) bits", after).group(1))
    q.locator("input.ans").fill(str(2 ** bits)); q.locator(".check").click()
    check("Correct" in q.locator(".q-fb").inner_text(), f"regenerated question: 2^{bits} should be accepted")

    # 4. tapping a term opens its card in a sheet
    pg.locator("a.t").first.click(); pg.wait_for_timeout(200)
    check(pg.locator("#sheet").is_visible(), "term tap should open the sheet")
    pg.locator(".sheet-x").click(); pg.wait_for_timeout(150)
    check(not pg.locator("#sheet").is_visible(), "sheet should close")

    # 5. the sequence stepper moves and the count updates
    sq = pg.locator("#wait .seq")
    sq.locator(".next").click(); pg.wait_for_timeout(100)
    check(sq.locator(".count").inner_text().startswith("2"), "stepper should advance to step 2")

    # 6. widgets compute the book's numbers
    bw = pg.locator("#bytes .widget")
    check("UTF-8 bytes = 22" in bw.inner_text(), "bytes widget should report 22 bytes for the menu")
    bw.locator("[data-m=chars]").click()
    check("never read" in bw.inner_text(), "bug mode should show unread bytes")

    # 7. the map: progress shows, a section opens its detail, a route plans (phone: list view)
    pg.goto((site / "index.html").as_uri()); pg.wait_for_timeout(400)
    check(pg.locator(".ml-row.st-learning, .ml-row.st-solid").count() > 0, "map should show the progress made above")
    pg.locator(".ml-row").nth(3).click(); pg.wait_for_timeout(200)
    check("needs" in pg.locator(".map-detail").inner_text().lower(), "selecting a section should show what it needs")
    pg.locator("[data-route]").click(); pg.wait_for_timeout(300)
    check("stop" in pg.locator(".map-detail").inner_text(), "route summary expected")
    check(pg.locator(".ml-row.is-faint").count() > 0, "route should fade other sections")
    pg.locator("[data-v=graph]").click(); pg.wait_for_timeout(200)
    check(pg.locator(".map-card").count() > 0 and pg.locator(".map-edges path.edge").count() > 0, "graph view should draw cards and connectors")

    # 8. review page offers cards from the sections visited
    pg.goto((site / "review.html").as_uri()); pg.wait_for_timeout(300)
    t = pg.locator("#review").inner_text()
    check("Show answer" in t, "review should offer cards after reading/trying section 1.1: " + t[:80])
    if "Show answer" in t:
        pg.locator(".showb").click(); pg.locator("[data-g='1']").click(); pg.wait_for_timeout(100)

    # 9. export progress downloads a file containing the solved question
    pg.goto((site / "ch1.html").as_uri()); pg.wait_for_timeout(200)
    pg.locator("#menu-btn").click()
    with pg.expect_download() as d:
        pg.locator("#exp").click()
    data = Path(d.value.path()).read_text(encoding="utf-8")
    check('"solved": true' in data, "export should contain solved questions")

    # 10. lost-me-here saves a note
    pg.locator(".sheet-x").click()
    pg.locator(".lost").first.click(); pg.locator(".sheet-body textarea").fill("the word 'socket' confused me")
    pg.locator(".sheet-body .btn").click(); pg.wait_for_timeout(100)
    check("Saved" in pg.locator(".lost").first.inner_text(), "lost-me-here should confirm")
    # 11. mixed practice offers questions from the sections reached, and they check as in their chapter
    pg.goto((site / "mixed.html").as_uri()); pg.wait_for_timeout(300)
    vis = pg.locator("#mixed .q:visible")
    check(vis.count() > 0, "mixed practice should show questions from sections already reached")
    check("mixed from" in pg.locator("#mixed-note").inner_text(), "mixed practice note expected")
    b.close()

for f in fails:
    print("FAIL:", f)
for e in set(errors):
    print("JS ERROR:", e)
print(f"smoke {book}: {11 - len(set(f.split(':')[0] for f in fails))}/11 areas ok, {len(fails)} failures, {len(set(errors))} js errors")
sys.exit(1 if fails or errors else 0)
