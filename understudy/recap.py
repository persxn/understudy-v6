"""`us recap <book> <chN>`: what chapter N left the reader with, in about 300 words, built from the source (free).

The next chapter's writer reads this instead of the previous chapter (thousands of tokens saved per chapter):
title and promise, terms taught (with their section), language features taught or glossed, code names the chapter
introduced, the last code piece number, the final project folder, the story state ("Your piece of …"), and the
names the chapter fixed for its ideas (outline `synonyms`). For any other word: `us vocab <book> <word>`.
"""
import re, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def recap(book, ch):
    bdir = ROOT / "books" / book
    meta = tomllib.loads((bdir / "book.toml").read_text(encoding="utf-8"))
    text = (bdir / f"{ch}.md").read_text(encoding="utf-8")
    earlier = ""
    for c in meta.get("chapters", []):
        if c == ch:
            break
        p = bdir / f"{c}.md"
        if p.exists():
            earlier += p.read_text(encoding="utf-8")
    g = lambda k: (re.search(rf'^{k} = "(.*)"', text, re.M) or [None, ""])[1]
    out = [f"# Recap of {ch}: {g('title')}", f"Promise: {g('promise')}"]
    secs = re.findall(r"^## (\d+\.\d+ .*)\n\{id=(\S+)([^}]*)\}", text, re.M)
    for title, sid, rest in secs:
        t = re.search(r"teaches=([\w,-]+)", rest); c = re.search(r"\bcode=([\w,.-]+)", rest); cg = re.search(r"code_glosses=([\w,.-]+)", rest)
        out.append(f"- {title} [{sid}]: terms {t.group(1) if t else '-'}; features {c.group(1) if c else '-'}"
                   + (f"; glossed {cg.group(1)}" if cg else ""))
    defs = re.findall(r"^::: define \S+\s*\nterm: (.+)", text, re.M)
    out.append("Definition cards: " + ", ".join(d.strip() for d in defs))
    names = []
    for n in re.findall(r"`([@A-Za-z_][\w.@]*(?:\(\))?)`", text):
        if len(n) > 2 and n not in names and f"`{n}`" not in earlier and re.search(r"^@|[A-Z].*[a-z]|[.(]", n) and not re.fullmatch(r"[0-9a-f]+", n):
            names.append(n)
    out.append("New code names: " + ", ".join(names[:45]) + (" …" if len(names) > 45 else ""))
    pieces = re.findall(r"^::: piece Piece (\d+)", text, re.M)
    if pieces:
        out.append(f"Last code piece: {pieces[-1]} (the next chapter starts at {int(pieces[-1]) + 1})")
    prog = bdir / "code" / ch / "programs.txt"
    if prog.exists():
        projs = re.findall(r"^=== project (\S+)", prog.read_text(encoding="utf-8"), re.M)
        if projs:
            out.append(f"Projects: {', '.join(projs)} (check which one 'Your piece of' uses before building on it)")
    m = re.search(r"^## Your piece of [^\n]*\n(?:\{[^}]*\}\n)?(.*?)(?=^## |\Z)", text, re.M | re.S)
    if m:
        body = re.sub(r"^:::.*$|\{=.*?=\}", "", m.group(1), flags=re.M)
        words = body.split()
        out.append("Story state: " + " ".join(words[:120]) + (" …" if len(words) > 120 else ""))
    op = bdir / "outlines" / f"{ch}.toml"
    if op.exists():
        syn = tomllib.loads(op.read_text(encoding="utf-8")).get("synonyms", [])
        if syn:
            out.append("Fixed names: " + "; ".join(f"'{s[0]}' (not {', '.join(s[1:])})" for s in syn))
    return "\n".join(out)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        print(__doc__); return 2
    print(recap(sys.argv[1], sys.argv[2]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
