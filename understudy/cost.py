"""W5: what each piece of writing cost, measured from the plan-usage snapshot the status line writes.

  us cost start <book> "<what>"    remember the usage now
  us cost stop <book>              append the difference to books/<book>/COST.md
  us cost report <book>            totals

If the 5-hour window resets in between, the entry is marked as a lower bound (≥).
Numbers are percentage points of the owner's plan windows; the model in use is recorded as given.
"""
import datetime as dt, json, os, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAP = Path(os.path.expanduser("~/satyameva-recon/usage.json"))


def snapshot():
    d = json.loads(SNAP.read_text(encoding="utf-8-sig"))
    # written_at is local time as epoch (PowerShell 5.1); a reading older than 5 minutes is not a measurement
    off = dt.datetime.now().astimezone().utcoffset().total_seconds()
    age = time.time() - (d.get("written_at", 0) - off)
    if age > 300:
        raise SystemExit(f"cost: the usage snapshot is {int(age)} s old (the status line only refreshes while the session is active); "
                         "say anything in the session, then run this again")
    raw = d.get("_raw") or {}   # trust the raw values (the status-line script turns a raw 1 into 100)
    return {"five": (raw.get("five_hour") or {}).get("used_percentage", d.get("five_hour_pct")) or 0, "five_reset": d.get("five_hour_resets_at"),
            "week": (raw.get("seven_day") or {}).get("used_percentage", d.get("seven_day_pct")) or 0, "week_reset": d.get("seven_day_resets_at"), "t": time.time()}


def source_bytes(book):
    return sum(p.stat().st_size for p in (ROOT / "books" / book).glob("ch*.md"))


def main():
    cmd, book = sys.argv[1], sys.argv[2]
    open_file = ROOT / "books" / book / ".cost-open.json"
    log = ROOT / "books" / book / "COST.md"
    if cmd == "start":
        s = snapshot(); s["what"] = sys.argv[3] if len(sys.argv) > 3 else "work"; s["bytes"] = source_bytes(book)
        s["model"] = os.environ.get("UNDERSTUDY_MODEL", "unrecorded")
        open_file.write_text(json.dumps(s), encoding="utf-8")
        print(f"cost: started '{s['what']}' at 5h {s['five']}%, week {s['week']}%")
    elif cmd == "stop":
        a, b = json.loads(open_file.read_text(encoding="utf-8")), snapshot()
        if b["five_reset"] == a["five_reset"]:
            five = b["five"] - a["five"]
        else:   # the window reset in between: what was used before the reset is unknown, so this is a lower bound
            five = f"≥{b['five']}"
        week = b["week"] - a["week"] if b["week_reset"] == a["week_reset"] else b["week"]
        mins = round((b["t"] - a["t"]) / 60)
        kb = round((source_bytes(book) - a["bytes"]) / 1024, 1)
        if not log.exists():
            log.write_text("# What writing this book cost\n\n| date | what | model | 5-hour window (points) | week (points) | minutes | source KB added |\n|---|---|---|---|---|---|---|\n", encoding="utf-8")
        with log.open("a", encoding="utf-8") as f:
            f.write(f"| {dt.date.today()} | {a['what']} | {a['model']} | {five} | {week} | {mins} | {kb} |\n")
        open_file.unlink()
        print(f"cost: '{a['what']}' used {five} points of the 5-hour window, {week} of the week, {mins} min, +{kb} KB source")
    elif cmd == "report":
        rows = [l for l in log.read_text(encoding="utf-8").splitlines() if l.startswith("| 20")] if log.exists() else []
        tot = [sum(float(r.split("|")[i].strip().lstrip("≥") or 0) for r in rows) for i in (4, 5)]
        print(f"cost {book}: {len(rows)} entries, {tot[0]:g} window points, {tot[1]:g} week points")


if __name__ == "__main__":
    main()
