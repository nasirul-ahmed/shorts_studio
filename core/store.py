"""Small JSON files that survive a crash half-way through writing."""
import json
import os
import time
from contextlib import contextmanager


def load(path, default=None):
    return json.loads(path.read_text("utf-8")) if path.exists() else default


def save(path, data):
    tmp = path.with_suffix(".tmp"); tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8"); os.replace(tmp, path)


def _hold(f, on):
    """Windows drops this hold by itself when a program closes or crashes, so nothing stays locked by mistake."""
    if os.name == "nt":
        import msvcrt
        f.seek(1 << 30); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK if on else msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB if on else fcntl.LOCK_UN)


@contextmanager
def lock(path, wait=0, busy="Another film is still being made."):
    """One at a time: a second program waits up to `wait` seconds for the first to finish."""
    end, told = time.time() + wait, False
    while True:
        f = None
        try: f = open(path, "a"); _hold(f, True); break
        except (PermissionError, BlockingIOError):
            if f: f.close()
            if time.time() >= end: raise RuntimeError(busy) from None
            if not told: print(f"{busy} Waiting for it to finish.", flush=True); told = True
            time.sleep(min(5, max(.1, end - time.time())))
    try: yield
    finally:
        _hold(f, False); f.close()
        if os.name == "nt":
            try: path.unlink(missing_ok=True)
            except PermissionError: pass                    # the next program already has it
