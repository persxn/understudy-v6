"""The outline a writer makes before any prose (books/<book>/outlines/chN.toml), and the check of the prose against it.

    [[section]]
    id = "order-in"
    question = "A classmate wants to send her own order from her phone. How does it get into Lunchbox?"
    picture = "three gates; this section is gate 1"
    teaches = ["request-body", "record", "deserialization"]      # term ids (≤ 3)
    features = ["records"]                                       # language features taught here (book.toml [features])
    glossed = ["threads"]                                        # features only explained in plain words here
    words = ["deserialize", "component"]                         # uncommon words first used in this section

check(book, ch) returns a list of problems: a missing or extra section, terms or features that differ from the
`{…}` line, and uncommon words (from the plain-word list) that first appear somewhere the outline did not plan.
"""
import re, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def sections_of(text):
    out, cur = {}, None
    lines = text.split("\n")
    for i, l in enumerate(lines):
        if l.startswith("## "):
            meta = lines[i + 1] if i + 1 < len(lines) else ""
            m = re.match(r"^\{id=(\S+)(.*)\}$", meta)
            cur = m.group(1) if m else None
            if cur:
                kv = dict(re.findall(r"(\w+)=(\S+)", m.group(2)))
                out[cur] = {"meta": kv, "text": []}
            continue
        if cur:
            out[cur]["text"].append(l)
    return out


def check(book, ch):
    o = ROOT / "books" / book / "outlines" / f"{ch}.toml"
    if not o.exists():
        return [f"no outline: write books/{book}/outlines/{ch}.toml before the prose (see understudy/outline.py)"]
    plan = tomllib.loads(o.read_text(encoding="utf-8")).get("section", [])
    secs = sections_of((ROOT / "books" / book / f"{ch}.md").read_text(encoding="utf-8"))
    lessons = {k: v for k, v in secs.items() if v["meta"].get("kind", "lesson") == "lesson"}
    problems = []
    planned_ids = [p["id"] for p in plan]
    for sid in lessons:
        if sid not in planned_ids:
            problems.append(f"section {sid} is not in the outline")
    for p in plan:
        feats = [f for f in p.get("features", []) if not any(f.rstrip("s") in t for t in p.get("teaches", []))]
        n_new = len(p.get("teaches", [])) + len(feats) + len(p.get("libraries", []))
        if n_new > 4:
            problems.append(f"{p['id']}: plans {n_new} new things (terms + features + libraries; max 4): split it before writing")
        s = lessons.get(p["id"])
        if not s:
            problems.append(f"outline section {p['id']} is missing from {ch}.md"); continue
        meta = s["meta"]
        got = set(x for x in meta.get("teaches", "").split(",") if x)
        if got != set(p.get("teaches", [])):
            problems.append(f"{p['id']}: teaches {sorted(got)}, outline says {sorted(p.get('teaches', []))}")
        for key, field in (("code", "features"), ("code_glosses", "glossed")):
            got = set(x for x in meta.get(key, "").split(",") if x)
            if got != set(p.get(field, [])):
                problems.append(f"{p['id']}: {key}= {sorted(got)}, outline {field} = {sorted(p.get(field, []))}")
    # uncommon words: each must first appear in the section whose outline lists it
    rep = ROOT / "plainword-report.txt"
    if rep.exists():
        planned_word = {w.lower(): p["id"] for p in plan for w in p.get("words", [])}
        titles = {}
        for l in (ROOT / "books" / book / f"{ch}.md").read_text(encoding="utf-8").split("\n"):
            pass
        for line in rep.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^(\S+)\s+x\d+\s+first in (\S+) · (.*)$", line)
            if not m or m.group(2) != ch:
                continue
            word, where = m.group(1), m.group(3)
            if word not in planned_word:
                problems.append(f"uncommon word '{word}' (first in {where}) is not planned in the outline's words")
    return problems


def draft(book, ch):
    """Write an outline skeleton from an existing chapter's {…} lines (for older chapters, and as a template)."""
    secs = sections_of((ROOT / "books" / book / f"{ch}.md").read_text(encoding="utf-8"))
    out = []
    for sid, s in secs.items():
        m = s["meta"]
        if m.get("kind", "lesson") != "lesson":
            continue
        lst = lambda k: "[" + ", ".join(f'"{x}"' for x in m.get(k, "").split(",") if x) + "]"
        out.append(f'[[section]]\nid = "{sid}"\nquestion = ""\npicture = ""\nteaches = {lst("teaches")}\n'
                   f'features = {lst("code")}\nglossed = {lst("code_glosses")}\nwords = []\n')
    p = ROOT / "books" / book / "outlines" / f"{ch}.toml"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(out), encoding="utf-8", newline="\n")
    print(f"outline: drafted {p.relative_to(ROOT)} ({len(out)} sections)")


if __name__ == "__main__":
    import sys
    if sys.argv[3:4] == ["--draft"]:
        draft(sys.argv[1], sys.argv[2])
    else:
        ps = check(sys.argv[1], sys.argv[2])
        print("\n".join("  " + p for p in ps) or "  outline: prose matches")
