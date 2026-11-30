"""Startup hook for the HEE v3 rebuild driver (scripts/rebuild_v3_v2.py) only.

Python imports `sitecustomize` at startup when its folder is on PYTHONPATH; the driver adds this folder for the
Python steps it runs, so builders run by hand are unaffected. On this Windows machine a file that has just been
written is sometimes briefly locked by another process (virus scanner / editor file watcher): opening it for
writing fails with OSError errno 22 or 13, or WinError 32 / 1224. This wraps open() so that write-mode opens
retry for up to ~30 s before giving up. Read-mode opens are untouched.
"""
import builtins
import io
import time

_open = io.open
_LOCK_WINERRORS = (32, 33, 1224)


def _retrying_open(file, mode="r", *args, **kwargs):
    if not any(c in mode for c in "wax+"):
        return _open(file, mode, *args, **kwargs)
    for attempt in range(20):
        try:
            return _open(file, mode, *args, **kwargs)
        except OSError as exc:
            locked = exc.errno in (13, 22) or getattr(exc, "winerror", None) in _LOCK_WINERRORS
            if not locked or attempt == 19:
                raise
            time.sleep(1.5)


builtins.open = _retrying_open
io.open = _retrying_open
