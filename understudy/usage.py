"""One line: Claude plan usage, read from the status-line snapshot (~/satyameva-recon/usage.json).

Exit code: 0 = keep working, 1 = 5-hour window >= 95% (save state, schedule resume),
2 = weekly >= 98% (stop the build), 3 = snapshot missing or stale (> 15 min).
"""
import json, os, sys, time, datetime as dt

p = os.path.expanduser("~/satyameva-recon/usage.json")
try:
    d = json.load(open(p, encoding="utf-8-sig"))
except Exception as e:
    print(f"usage: no snapshot ({e})"); sys.exit(3)
now = time.time()
# The status-line script computes written_at with PowerShell 5.1 Get-Date -UFormat %s,
# which returns LOCAL time as epoch; correct by the local UTC offset.
off = dt.datetime.now().astimezone().utcoffset().total_seconds()
age = now - (d.get("written_at", 0) - off)
loc = lambda e: dt.datetime.fromtimestamp(e).strftime("%a %d %b %H:%M") if e else "?"
raw = d.get("_raw") or {}   # the status-line script turns a raw 1 into 100 (fraction guess): trust the raw value
f = (raw.get("five_hour") or {}).get("used_percentage", d.get("five_hour_pct")) or 0
w = (raw.get("seven_day") or {}).get("used_percentage", d.get("seven_day_pct")) or 0
fr, wr = d.get("five_hour_resets_at"), d.get("seven_day_resets_at")
resume = loc(fr + 300) if fr else "?"
print(f"5h {f}% (resets {loc(fr)}, resume {resume}) | week {w}% (resets {loc(wr)}) | snapshot {int(age)}s old")
sys.exit(2 if w >= 98 else 1 if f >= 95 else 3 if age > 900 else 0)
