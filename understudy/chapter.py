"""W13: one call per chapter iteration, so a writer spends tokens on teaching, not on round trips.

  us chapter <book> <chN> [--view]

1. If books/<book>/code/<chN>/programs.txt exists, write every program in it (see below).
2. Run what is new or changed (runs are cached by hash), then print a one-line summary of each run of this chapter:
   exit codes and the first line of output, so the writer rarely needs `us showrun`.
3. Build the book and print this chapter's errors and warnings, and the uncommon words that first appear in it.
4. With --view, the phone/laptop viewport check too.

programs.txt holds a chapter's code in one file:
    === project s1 from ch3/s1        copy a project folder (relative to code/), without target/
    --- src/main/java/com/example/lunchbox/OrderController.java
    (the whole file)
    --- pom.xml
    (the whole file)
    === file e1/Exceptions.java       a single file (relative to code/<chN>/)
    (the whole file)
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def materialize(book, ch):
    src = ROOT / "books" / book / "code" / ch / "programs.txt"
    if not src.exists():
        return 0
    code = ROOT / "books" / book / "code"
    proj, path, buf, n = None, None, [], 0

    def flush():
        nonlocal n
        if path is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
            text = "\n".join(buf).strip("\n") + "\n"
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                path.write_text(text, encoding="utf-8", newline="\n"); n += 1

    for line in src.read_text(encoding="utf-8").split("\n"):
        m = re.match(r"^=== project (\S+) from (\S+)\s*$", line)
        f = re.match(r"^=== file (\S+)\s*$", line)
        g = re.match(r"^--- (\S+)\s*$", line)
        if m or f or g:
            flush(); buf = []
        if m:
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
            path = None
        elif f:
            proj, path = None, code / ch / f.group(1)
        elif g:
            if proj is None:
                raise SystemExit(f"programs.txt: '--- {g.group(1)}' outside a project")
            path = proj / g.group(1)
        else:
            buf.append(line)
    flush()
    return n


def sh(args):
    return subprocess.run([sys.executable, "-m"] + args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")


def main():
    book, ch = sys.argv[1], sys.argv[2]
    n = materialize(book, ch)
    print(f"programs: {n} files written" if n else "programs: none to write")
    r = sh(["understudy.run", book]); print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip()[-300:])
    for f in sorted((ROOT / "books" / book / "runs").glob(f"{ch}-*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        parts = []
        if "server" in d:
            sv = d["server"]
            parts.append("server: ran, stopped" if sv["stopped_by_runner"] else f"server: exited {sv['exit']} (see us showrun)")
        for s in d["steps"]:
            first = (s["out"].splitlines() or [""])[0]
            parts.append(f"exit {s['exit']} «{first[:90]}»")
        print(f"  {f.stem}: " + " | ".join(parts))
    if not (ROOT / "books" / book / f"{ch}.md").exists():
        print(f"{ch}.md does not exist yet: programs and runs are ready; write the outline, then the chapter"); return
    b = sh(["understudy.build", book]); print(b.stdout.strip())
    rep = (ROOT / "build-report.txt").read_text(encoding="utf-8")
    mine = [l for l in rep.splitlines() if f"{ch}/" in l or f"{ch}:" in l or f"{ch}-" in l]
    for l in mine: print("  " + l)
    if (ROOT / "books" / book / "book.toml").exists():
        sh(["understudy.plainword", book])
        words = [l for l in (ROOT / "plainword-report.txt").read_text(encoding="utf-8").splitlines() if f" {ch} · " in l]
        print(f"plain words first used in {ch}: {len(words)}" + ("".join("\n  " + w for w in words[:25])))
    from understudy import outline
    ops = outline.check(book, ch)
    print(f"outline: {len(ops)} problem(s)" + "".join("\n  " + p for p in ops[:20]))
    from understudy import lint
    its = sorted(lint.lint(book, ch).get(ch, []))
    counts = {}
    for _, code, _ in its:
        counts[code] = counts.get(code, 0) + 1
    print(f"lint: {len(its)} item(s) " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items()))
          + "  (`us lint " + book + " " + ch + "` lists them; ABSOLUTE: soften or give the reason)")
    if "--view" in sys.argv:
        v = sh(["understudy.view", book, "--pages", f"{ch}.html,index.html"]); print(v.stdout.strip())


if __name__ == "__main__":
    main()
