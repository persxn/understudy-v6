"""Safe parallel writers: per-chapter run files (runs.d/*.toml), a lock around server runs (one port), and a lock
around build / view / smoke (one site folder)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def edit(path, pairs):
    p = ROOT / path
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        if s.count(old) != 1:
            raise SystemExit(f"{path}: {s.count(old)} matches for {old[:70]!r}")
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")
    print(f"{path}: {len(pairs)} edits")


LOAD = '''def load_specs(book):
    """runs.toml plus every runs.d/*.toml (one per chapter, so parallel writers never edit the same file)."""
    main_file = book / "runs.toml"
    specs = tomllib.loads(main_file.read_text(encoding="utf-8")) if main_file.exists() else {}
    for f in sorted((book / "runs.d").glob("*.toml")) if (book / "runs.d").exists() else []:
        specs.update(tomllib.loads(f.read_text(encoding="utf-8")))
    return specs


def main():'''

edit("understudy/run.py", [
    ("def main():", LOAD),
    ('''    specs = tomllib.loads((book / "runs.toml").read_text(encoding="utf-8"))''', '''    specs = load_specs(book)'''),
    ('''            r = run_one(book, rid, spec); r["hash"] = h''',
     '''            if "start" in spec:          # one server on port 8080 at a time, across parallel writers
                from understudy.lock import Lock
                with Lock("port-8080"):
                    r = run_one(book, rid, spec)
            else:
                r = run_one(book, rid, spec)
            r["hash"] = h'''),
])

edit("understudy/build.py", [
    ('''        self.run_specs = tomllib.loads((self.dir / "runs.toml").read_text(encoding="utf-8")) \\
            if (self.dir / "runs.toml").exists() else {}''',
     '''        from understudy.run import load_specs
        self.run_specs = load_specs(self.dir)'''),
    ('''if __name__ == "__main__":
    sys.exit(build(sys.argv[1]))''',
     '''if __name__ == "__main__":
    from understudy.lock import Lock
    with Lock("site"):               # no build while another process reads or writes site/
        code = build(sys.argv[1])
    sys.exit(code)'''),
])

for mod in ("understudy/view.py", "understudy/smoke.py"):
    p = ROOT / mod
    s = p.read_text(encoding="utf-8")
    if mod.endswith("view.py"):
        old = "    sys.exit(main())"
        assert s.count(old) == 1
        s = s.replace(old, "    from understudy.lock import Lock\n    with Lock(\"site\"):\n        code = main()\n    sys.exit(code)")
    p.write_text(s, encoding="utf-8", newline="\n")
print("view.py: locked")
