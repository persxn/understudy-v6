"""`us brief <book> <chN> <section-id|all> beginner|expert`: the review prompt, filled in the same way every time.

Writes nothing; prints the prompt to give a reviewer sub-agent. The reader is built from book.toml (`reader`,
`assumed`) and the titles of the chapters before this one (from `chapters` and each chapter's title), so two
reviews of the same section always get the same reader. Expert briefs take the chapter's list from coverage.toml.
"""
import re, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "plugin" / "skills" / "review"


def reader(book, ch):
    bdir = ROOT / "books" / book
    meta = tomllib.loads((bdir / "book.toml").read_text(encoding="utf-8"))
    base = meta.get("reader") or ("a 15-year-old who knows " + ", ".join(meta.get("assumed", [])) +
                                  ", reading on a phone, with English not their first language")
    titles = []
    for c in meta.get("chapters", []):
        if c == ch:
            break
        p = bdir / f"{c}.md"
        if p.exists():
            m = re.search(r'^title = "(.*)"', p.read_text(encoding="utf-8"), re.M)
            titles.append(f"{c[2:]}. {m.group(1) if m else c}")
    return base + (". They have read the earlier chapters of this book: " + "; ".join(titles) if titles else "")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 5:
        print(__doc__); return 2
    book, ch, sec, kind = sys.argv[1:5]
    if kind == "beginner":
        f = ROOT / "build-text" / book / f"{ch}-{sec}.txt"
        t = (SKILL / "brief-beginner.md").read_text(encoding="utf-8")
        t = t.replace("{FILE}", str(f)).replace("{READER}", reader(book, ch)).replace("{SEC}", sec)
    else:
        f = ROOT / "build-text" / book / f"{ch}.txt"
        cov = ROOT / "books" / book / "coverage.toml"
        items = tomllib.loads(cov.read_text(encoding="utf-8")).get(ch, []) if cov.exists() else []
        meta = tomllib.loads((ROOT / "books" / book / "book.toml").read_text(encoding="utf-8"))
        t = (SKILL / "brief-expert.md").read_text(encoding="utf-8")
        t = (t.replace("{FILE}", str(f)).replace("{SUBJECT}", meta.get("subject", meta.get("title", book)))
             .replace("{COVERAGE}", "\n".join(f"- {i}" for i in items) or "- (no coverage.toml entry: list what a good course must cover, then rate)")
             .replace("{CH}", ch))
    print(t)
    return 0


if __name__ == "__main__":
    sys.exit(main())
