"""ledger.py — append-only JSONL event journal (spec 13).

The journal is shared state: the executor writes tool events, the hook bridge
writes hook events, and the replay/Web UI read them back. It lives in its own
module so the ledger path is decided by the caller and the seq counter stays
consistent across writers.

Seq is a monotonic counter per file (specs/03). Every append re-reads the last
seq under the lock — no per-process cache, which went stale the moment
cross-process appends became real. The lock is a ``<path>.lock`` sentinel:
the one mechanism shared by both runtimes (a flock-locked Python writer and a
lockfile-guarded TS writer would not exclude each other).
"""

from __future__ import annotations

import json
import os
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

LOCK_TIMEOUT_S = 5.0


def _acquire_lockfile(path: Path, timeout_s: float = LOCK_TIMEOUT_S) -> tuple[int, str]:
    """Cross-process lock for filesystems without flock (Android FUSE).

    Returns (fd, nonce). The nonce is written INTO the lock file so a stale
    break can never delete somebody else's live lock: a lock is only broken
    when its owner PID is gone AND it is older than the timeout. The release
    path removes the lock only when the nonce still matches.

    A live lock past the deadline fails the append loudly — never write
    without the lock.
    """
    lock = path.parent / (path.name + ".lock")
    deadline = time.monotonic() + timeout_s
    nonce = uuid.uuid4().hex
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"{os.getpid()} {nonce}".encode("utf-8"))
            return fd, nonce
        except FileExistsError:
            owner, held_nonce = _read_lock_owner(lock)
            try:
                age = time.time() - lock.stat().st_mtime
            except OSError:
                age = 0.0
            if age > timeout_s and not _pid_alive(owner):
                # The owner is gone and the lock aged out: safe to break.
                lock.unlink(missing_ok=True)
                continue
            if time.monotonic() > deadline:
                raise RuntimeError(f"ledger lock busy: {lock}") from None
            time.sleep(0.05)
            _ = held_nonce


def _read_lock_owner(lock: Path) -> tuple[int | None, str]:
    """(pid, nonce) recorded in the lock file; (None, "") when unreadable."""
    try:
        text = lock.read_text(encoding="utf-8").strip()
        pid_text, _, nonce = text.partition(" ")
        return int(pid_text), nonce
    except (OSError, ValueError):
        return None, ""


def _pid_alive(pid: int | None) -> bool:
    """True when the recorded owner PID is still running (unknown => alive)."""
    if pid is None:
        return True
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return True
    return True


def read_last_seq(path: Path) -> int:
    """Seq of the last journal line with a numeric seq; 0 when none exists.

    A parseable line without a numeric seq is NOT the last seq: falling back
    to 0 there would make the next append reuse seq 1. Only a file with no
    numeric seq at all yields 0.
    """
    if not path.exists():
        return 0
    last = 0
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(event, dict):
                raw = event.get("seq")
                if isinstance(raw, bool) or not isinstance(raw, (int, float)):
                    continue  # no numeric seq: keep the last known seq
                last = int(raw)
    return last


def _has_truncated_tail(path: Path) -> bool:
    """True when the file's last line was never terminated (a crashed write)."""
    try:
        with path.open("rb") as handle:
            if handle.seek(0, os.SEEK_END) == 0:
                return False
            handle.seek(-1, os.SEEK_END)
            return handle.read(1) != b"\n"
    except OSError:
        return False


@contextmanager
def journal_lock(path: Path) -> Iterator[None]:
    """Hold an exclusive lock on the journal file for the append.

    The ``<path>.lock`` sentinel is the ONE mechanism, shared with
    src/ledger.ts (O_EXCL acquire, nonce + owner PID, 5 s stale timeout,
    loud failure) — cross-runtime writers must exclude each other too.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, nonce = _acquire_lockfile(path)
    try:
        yield
    finally:
        os.close(fd)
        lock = path.parent / (path.name + ".lock")
        # Only remove the lock if it is still ours: a stale break by another
        # writer must never make us delete their live lock.
        if _read_lock_owner(lock)[1] == nonce:
            lock.unlink(missing_ok=True)


def append_event(event: dict[str, Any], path: Path) -> dict[str, Any]:
    """Append ``event`` to the JSONL journal, filling seq/ts/id.

    Returns the stored event so the caller can journal the outcome it just
    recorded.
    """
    with journal_lock(path):
        if _has_truncated_tail(path):
            raise RuntimeError(
                f"ledger has an unterminated final line: {path} "
                "(a crashed write) — repair it before appending")
        # Always read under the lock: a per-process cache went stale the
        # moment cross-process appends became real (audit 2, finding 1).
        seq = read_last_seq(path)
        event.setdefault("id", uuid.uuid4().hex)
        event.setdefault("schema_version", 1)
        event["seq"] = seq + 1
        event["ts"] = datetime.now(timezone.utc).isoformat()
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event) + "\n")
    return event
