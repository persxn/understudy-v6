"""Real-output runner. Every program output shown in a book comes from here.

A book keeps its runs in books/<book>/runs.toml, one table per run id:

  [ch1-p2]
  cwd = "code/ch1/p2"            # folder, relative to the book
  start = "java Server.java"     # optional: a server started in the background
  ready = "waiting at port"      # text the server prints when it is ready (case-insensitive)
  steps = ["curl -sS -i http://localhost:8080/"]   # commands run in order (the reader's terminal)
  pause = 0.5                    # seconds to let the server finish printing before it is stopped

Results go to books/<book>/runs/<id>.json with a hash of the spec and the files in cwd, so nothing is run
twice. `python tools/run.py <book> [ids...] [--force]` runs what is missing or stale and prints one line.
"""
import hashlib, json, os, subprocess, sys, threading, time, tomllib, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JAVA_HOME = Path(os.environ.get("UNDERSTUDY_JDK", r"C:\Users\Calamity\understudy-tools\jdk-25.0.5.1+2"))
BASH = os.environ.get("UNDERSTUDY_BASH", r"C:\Program Files\Git\usr\bin\bash.exe")
SKIP = {"target", "build", ".mvn", ".git", "node_modules"}


def env():
    e = dict(os.environ)
    e["JAVA_HOME"] = str(JAVA_HOME)
    e["PATH"] = str(JAVA_HOME / "bin") + os.pathsep + e["PATH"]
    e["MSYS_NO_PATHCONV"] = "1"
    return e


def digest(book: Path, spec: dict) -> str:
    h = hashlib.sha256(json.dumps(spec, sort_keys=True).encode())
    cwd = book / spec["cwd"]
    for p in sorted(cwd.rglob("*")):
        if p.is_file() and not (SKIP & set(p.relative_to(cwd).parts)) and p.name != "mvnw.cmd" and p.suffix != ".jar":
            h.update(str(p.relative_to(cwd)).encode()); h.update(p.read_bytes())
    return h.hexdigest()[:16]


def clean(s: str) -> str:
    return s.replace("\r\n", "\n").replace("\r", "\n").rstrip()


def bash(cmd, cwd, **kw):
    return subprocess.Popen([BASH, "-c", cmd], cwd=cwd, env=env(), stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, **kw)


def kill(p):
    if p.poll() is None:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
    p.wait(timeout=20)


def scrub(text: str, spec: dict) -> str:
    """Remove private data before anything is saved: redact = header names whose value is hidden,
    drop = regexes for lines removed (counted, so the reader knows)."""
    import re
    out, dropped = [], 0
    for line in text.split("\n"):
        if any(re.search(d, line, re.I) for d in spec.get("drop", [])):
            dropped += 1; continue
        for name in spec.get("redact", []):
            if line.lower().startswith(name.lower() + ":"):
                line = line[:len(name) + 1] + " (hidden: personal data of the machine that ran this)"
        out.append(line)
    if dropped:
        out.append(f"({dropped} long or private lines removed by the author)")
    text = "\n".join(out)
    home = os.path.expanduser("~")  # never publish the author's user name or folders
    user = os.path.basename(home)
    for h, rep in ((home, "C:\\Users\\you"), (home.replace("\\", "/"), "C:/Users/you"), ("/c/Users/" + user, "/home/you")):
        text = text.replace(h, rep)
    text = text.replace("started by " + user + " ", "started by you ")
    return text


def run_one(book: Path, rid: str, spec: dict) -> dict:
    cwd = book / spec["cwd"]
    res = {"id": rid, "when": dt.date.today().isoformat(), "steps": []}
    server, lines = None, []
    for cmd in spec.get("setup", []):          # not shown to the reader: cleaning up before a run
        subprocess.run([BASH, "-c", cmd], cwd=cwd, env=env(), capture_output=True)
    if "start" in spec:
        server = bash(spec["start"], cwd)
        def pump():
            for raw in iter(server.stdout.readline, b""):
                lines.append(raw.decode("utf-8", "replace"))
        threading.Thread(target=pump, daemon=True).start()
        ready, t0 = spec.get("ready", "").lower(), time.time()
        while time.time() - t0 < spec.get("timeout", 120):
            if ready and ready in "".join(lines).lower():
                break
            if server.poll() is not None:
                time.sleep(0.3); break
            time.sleep(0.1)
        else:
            res["timeout"] = True
    for cmd in spec.get("steps", []):
        p = bash(cmd, cwd)
        try:
            out, _ = p.communicate(timeout=spec.get("step_timeout", 120))
        except subprocess.TimeoutExpired:
            kill(p); out = b"(stopped: no answer after the time limit)"
        res["steps"].append({"cmd": cmd, "out": scrub(clean(out.decode("utf-8", "replace")), spec), "exit": p.returncode})
        time.sleep(spec.get("gap", 0.2))
    if server:
        time.sleep(spec.get("pause", 0.6))
        alive = server.poll() is None
        kill(server)
        time.sleep(0.2)
        res["server"] = {"cmd": spec["start"], "out": scrub(clean("".join(lines)), spec), "stopped_by_runner": alive,
                         "exit": None if alive else server.returncode}
    return res


def load_specs(book):
    """runs.toml plus every runs.d/*.toml (one per chapter, so parallel writers never edit the same file)."""
    main_file = book / "runs.toml"
    specs = tomllib.loads(main_file.read_text(encoding="utf-8")) if main_file.exists() else {}
    for f in sorted((book / "runs.d").glob("*.toml")) if (book / "runs.d").exists() else []:
        specs.update(tomllib.loads(f.read_text(encoding="utf-8")))
    return specs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    book = ROOT / "books" / args[0]
    specs = load_specs(book)
    want = args[1:] or list(specs)
    outdir = book / "runs"; outdir.mkdir(exist_ok=True)
    done, kept, failed = [], 0, []
    for rid in want:
        spec = specs[rid]
        h = digest(book, spec)
        f = outdir / f"{rid}.json"
        if not force and f.exists() and json.loads(f.read_text(encoding="utf-8")).get("hash") == h:
            kept += 1; continue
        try:
            if "start" in spec:          # one server on port 8080 at a time, across parallel writers
                from understudy.lock import Lock
                with Lock("port-8080"):
                    r = run_one(book, rid, spec)
            else:
                r = run_one(book, rid, spec)
            r["hash"] = h
            f.write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8"); done.append(rid)
        except Exception as e:
            failed.append(f"{rid} ({e})")
    print(f"run: {len(done)} ran, {kept} cached, {len(failed)} failed" + (": " + "; ".join(failed) if failed else ""))


if __name__ == "__main__":
    main()
