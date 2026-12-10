"""Fix the friction the chapter-6 writer reported in us chapter, the runner label and the needs= error."""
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


edit("understudy/chapter.py", [
# 1. a derived project is refreshed from its base every time (target/ kept), so upstream changes are never stale
("""        if m:
            proj = code / ch / m.group(1)
            if not proj.exists():
                shutil.copytree(code / m.group(2), proj, ignore=shutil.ignore_patterns("target", "HELP.md"))
            path = None""",
 """        if m:
            proj = code / ch / m.group(1)
            base = code / m.group(2)
            if proj.exists():            # refresh from the base every time, keeping the build cache in target/
                for item in proj.iterdir():
                    if item.name != "target":
                        shutil.rmtree(item) if item.is_dir() else item.unlink()
            for item in base.iterdir():
                if item.name in ("target", "HELP.md"):
                    continue
                dst = proj / item.name
                shutil.copytree(item, dst) if item.is_dir() else (proj.mkdir(parents=True, exist_ok=True), shutil.copy2(item, dst))
            path = None"""),
# 2. no crash before the chapter file exists
("""    b = sh(["understudy.build", book]); print(b.stdout.strip())""",
 """    if not (ROOT / "books" / book / f"{ch}.md").exists():
        print(f"{ch}.md does not exist yet: programs and runs are ready; write the outline, then the chapter"); return
    b = sh(["understudy.build", book]); print(b.stdout.strip())"""),
])

edit("understudy/build.py", [
# 3. honest label for how the runner stops a server
("""            tail = "\\n<span class=\\"meta\\">(stopped with Ctrl+C)</span>" if sv.get("stopped_by_runner") else \"\"""",
 """            tail = "\\n<span class=\\"meta\\">(server stopped here; on your computer, press Ctrl+C)</span>" if sv.get("stopped_by_runner") else \"\""""),
# 4. needs= hint
("""                problem(f"{s['id']}: needs '{n}', which no section teaches and the book does not assume")""",
 """                close = difflib.get_close_matches(n, list(taught) + list(book.meta.get("assumed", [])), n=3)
                problem(f"{s['id']}: needs '{n}', which no section teaches and book.toml `assumed` does not list"
                        + (f" (did you mean {', '.join(close)}?)" if close else " (needs= takes term ids, as in teaches=)"))"""),
])

edit("plugin/skills/learn/SKILL.md", [
("""   glosses (scan the code: rule 12), and the uncommon words it will introduce.""",
 """   glosses (scan the code: rule 12), and the uncommon words it will introduce (the check only tests that each word
   flagged by `us words` is listed; explaining it at first use is still your job)."""),
])
