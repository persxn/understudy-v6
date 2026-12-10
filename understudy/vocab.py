"""`us vocab <book> <word> [word…]`: has the reader met this word yet, where, and was it explained there?

The writer's answer to "can I use `reflection` / `Git` / `dispatch` here without saying what it is?". Reads the
chapters in book order (prose only) and reports, for each word: its definition card (if any), its first use, whether
that first use explains it (bold, a bracket, "means", "is a", "called"), and how often it is used before the card.
`us vocab <book> --assumed` prints what book.toml says the reader knows before chapter 1.
"""
import re, sys
from understudy.lint import load, walk, explained, strip_code, NOT_PROSE


def scan(book, words):
    bdir, meta = load(book)
    res = {w: {"first": None, "card": None, "before_card": 0, "explained_at": None} for w in words}
    for ch in meta.get("chapters", []):
        p = bdir / f"{ch}.md"
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        for m in re.finditer(r"^::: define (\S+)\s*\nterm: (.+)", text, re.M):
            for w in words:
                if m.group(2).strip().lower() == w.lower() or m.group(1).replace("-", " ") == w.lower():
                    if not res[w]["card"]:
                        res[w]["card"] = f"{ch} L{text[:m.start()].count(chr(10)) + 1}"
        for n, line, stack, sec, head, fence in walk(text):
            if fence or set(stack) & NOT_PROSE:
                continue
            body = line if any(w.startswith("`") for w in words) else strip_code(line)
            for w in words:
                key = w.strip("`")
                if re.search(rf"(?<![\w-]){re.escape(key)}s?(?![\w-])", body, re.I):
                    r = res[w]
                    where = f"{ch} L{n} ({head[:40]})"
                    if not r["first"]:
                        r["first"] = where
                    if not r["card"]:
                        r["before_card"] += 1
                    if not r["explained_at"] and explained(body, key):
                        r["explained_at"] = where
    return res, meta


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        print(__doc__); return 2
    book = sys.argv[1]
    if sys.argv[2] == "--assumed":
        _, meta = load(book)
        print(meta.get("assumed", meta.get("assumed_features", "(none listed)"))); return 0
    res, _ = scan(book, sys.argv[2:])
    for w, r in res.items():
        if not r["first"] and not r["card"]:
            print(f"{w}: never used in this book. If you use it, explain it at first use.")
            continue
        state = ("card " + r["card"]) if r["card"] else ("explained " + r["explained_at"]) if r["explained_at"] else "NEVER EXPLAINED"
        print(f"{w}: first {r['first']} · {state}" + (f" · used {r['before_card']}x before its card" if r["card"] and r["before_card"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
