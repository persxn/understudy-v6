"""Print a compact view of run results: python tools/showrun.py <book> [ids...]"""
import json, sys
from pathlib import Path
book = Path(__file__).resolve().parent.parent / "books" / sys.argv[1] / "runs"
ids = sys.argv[2:] or sorted(p.stem for p in book.glob("*.json"))
for i in ids:
    r = json.loads((book / f"{i}.json").read_text(encoding="utf-8"))
    print(f"== {i}")
    for s in r["steps"]:
        print(f"$ {s['cmd'][:70]}  [exit {s['exit']}]\n{s['out'][:900]}")
    if "server" in r:
        sv = r["server"]
        print(f"[server, stopped_by_runner={sv['stopped_by_runner']} exit={sv['exit']}]\n{sv['out'][:900]}")
