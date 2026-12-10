"""The whole pipeline, one line per stage: python tools/all.py <book>
real runs (cached) -> build + checks -> print PDFs -> viewport checks -> interactive click-through."""
import subprocess, sys, tomllib
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
book = sys.argv[1]
py = sys.executable
def stage(args):
    r = subprocess.run([py] + args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    last = (r.stdout.strip().splitlines() or ["(no output)"])[-1]
    print(("ok   " if r.returncode == 0 else "FAIL ") + last)
    return r.returncode
bad = stage(["tools/run.py", book])
bad |= stage(["tools/build.py", book])
for ch in tomllib.loads((ROOT / "books" / book / "book.toml").read_text(encoding="utf-8"))["chapters"]:
    if (ROOT / "books" / book / f"{ch}.md").exists():
        bad |= stage(["tools/pdf.py", f"{book}/print-{ch}.html", f"site/{book}/print/{ch}.pdf"])
bad |= stage(["tools/check_view.py", book])
bad |= stage(["tools/smoke.py", book])
sys.exit(1 if bad else 0)
