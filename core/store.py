"""Small JSON files that survive a crash half-way through writing."""
import json
import os
import time
from contextlib import contextmanager


def load(path, default=None):
    return json.loads(path.read_text("utf-8")) if path.exists() else default


def save(path, data):
    tmp = path.with_suffix(".tmp"); tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8"); os.replace(tmp, path)


@contextmanager
def lock(path, wait=0, stale=4 * 3600):
    """One film at a time: a second channel waits for the first to finish."""
    end = time.time() + wait
    while True:
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, str(os.getpid()).encode()); os.close(fd); break
        except FileExistsError:
            if time.time() - path.stat().st_mtime > stale: path.unlink(missing_ok=True); continue
            if time.time() > end: raise RuntimeError("Another film is still being made. If that isn't so, delete " + str(path))
            time.sleep(5)
    try: yield
    finally: path.unlink(missing_ok=True)
