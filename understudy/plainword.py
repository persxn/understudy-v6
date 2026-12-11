"""Plain-word check: every word in a book's prose that is neither common English nor taught by the book.

  python tools/plainword.py <book>      -> plainword-report.txt, one summary line

"Common" = Zipf frequency >= 3.0 in the wordfreq English lists (about the 30,000 most used words).
"Taught" = the words of every defined term, plus the book's `plain_ok` list in book.toml (names, food, brands).
Code, commands, URLs, program output and computed numbers are not prose and are skipped.
"""
import re, sys, tomllib
from collections import defaultdict
from pathlib import Path
from wordfreq import zipf_frequency

ROOT = Path(__file__).resolve().parent.parent
NOT_PROSE = {"code", "src", "run", "svg", "widget", "readiness"}


def prose_lines(text):
    """Yield (section, line) for prose only."""
    section, stack, fence = "intro", [], False
    for line in text.split("\n"):
        if line.startswith("```"):
            fence = not fence; continue
        if fence: continue
        m = re.match(r"^\s*:::\s*([\w-]+)", line)
        if m:
            stack.append(m.group(1)); continue
        if re.match(r"^\s*:::\s*$", line):
            if stack: stack.pop()
            continue
        if set(stack) & NOT_PROSE: continue
        if line.startswith("## "):
            section = line[3:].strip(); continue
        if line.startswith(("{id=", "+++", "num =", "title =", "promise =", "time =", "lanes:")): continue
        yield section, line


def words(line):
    if re.match(r"^\s*(keys|accept|answer|choice):", line): return []
    line = line.replace("\\n", " ")                           # figure labels break lines with a literal \n
    line = re.sub(r"\*\*|__", "", line)                          # bold markers split words (**H**yper)
    line = re.sub(r"`[^`]*`", " ", line)                      # inline code
    line = re.sub(r"@\w+|\w*[a-z][A-Z]\w*|[a-z]+\.[a-z.]+", " ", line)   # annotations, camelCase, dotted names
    line = re.sub(r"\{=.*?=\}", " ", line)                     # computed numbers
    line = re.sub(r"https?://\S+|\S+\.(html|java|jar|pdf|md|xml|properties)\b", " ", line)
    line = re.sub(r"<[^>]+>", " ", line)                        # html
    line = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", line)
    line = re.sub(r"^[a-z][\w-]*:\s", " ", line)                # directive keys (plain:, hint:, …)
    return re.findall(r"[A-Za-z][A-Za-z'’-]*[A-Za-z]|[A-Za-z]", line)


def main():
    book = sys.argv[1]
    bdir = ROOT / "books" / book
    meta = tomllib.loads((bdir / "book.toml").read_text(encoding="utf-8"))
    ok = {w.lower() for w in meta.get("plain_ok", [])}
    taught = set()
    for ch in meta["chapters"]:
        f = bdir / f"{ch}.md"
        if not f.exists(): continue
        for m in re.finditer(r"^term:\s*(.+)$", f.read_text(encoding="utf-8"), re.M):
            taught.update(w.lower() for w in re.findall(r"[A-Za-z][\w-]*", m.group(1)))
    found = defaultdict(lambda: [0, None])
    for ch in meta["chapters"]:
        f = bdir / f"{ch}.md"
        if not f.exists(): continue
        for sec, line in prose_lines(f.read_text(encoding="utf-8")):
            for w in words(line):
                lw = w.lower().strip("'’-")
                if len(lw) < 3 or lw in ok or lw in taught: continue
                base = re.sub(r"(ies|es|s|ed|ing|'s|’s)$", "", lw)
                if base in taught or base in ok: continue
                if zipf_frequency(lw, "en") >= 3.0 or zipf_frequency(base, "en") >= 3.0: continue
                rec = found[lw]; rec[0] += 1
                if rec[1] is None: rec[1] = f"{ch} · {sec}"
    rows = sorted(found.items(), key=lambda kv: kv[1][1] or "")
    out = ROOT / "plainword-report.txt"
    out.write_text("\n".join(f"{w:<22} x{n:<3} first in {where}" for w, (n, where) in rows), encoding="utf-8")
    print(f"plainword {book}: {len(rows)} uncommon, untaught words (plainword-report.txt)")


if __name__ == "__main__":
    main()
