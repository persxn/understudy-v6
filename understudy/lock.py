"""A cross-process lock, so parallel writers can share one machine: one server on port 8080 at a time, and no build
wiping site/ while another process reads it. A lock older than `stale` seconds is taken over (its owner died)."""
import os, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Lock:
    def __init__(self, name, stale=900, wait=1800):
        self.path = ROOT / ".locks" / f"{name}.lock"
        self.stale, self.wait = stale, wait

    def __enter__(self):
        self.path.parent.mkdir(exist_ok=True)
        t0 = time.time()
        while True:
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, str(os.getpid()).encode()); os.close(fd)
                return self
            except FileExistsError:
                try:
                    if time.time() - self.path.stat().st_mtime > self.stale:
                        self.path.unlink(missing_ok=True); continue
                except FileNotFoundError:
                    continue
                if time.time() - t0 > self.wait:
                    raise TimeoutError(f"waited {self.wait}s for {self.path.name}")
                time.sleep(0.5)

    def __exit__(self, *exc):
        self.path.unlink(missing_ok=True)
