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


def _acquire_lockfile(path: Path, timeout_s: float = LOCK_TIMEOUT_S) -> int:
    """Cross-process lock for filesystems without flock (Android FUSE).

    Returns an open fd to the held ``<path>.lock`` file. A lock older than
    the timeout is stale (crashed writer) and removed; a live lock past the
    deadline fails the append loudly — never write without the lock.
    """
    lock = path.parent / (path.name + ".lock")
    deadline = time.monotonic() + timeout_s
    while True:
        try:
            return os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            try:
                stale = time.time() - lock.stat().st_mtime > timeout_s
            except OSError:
                stale = False
            if stale:
                lock.unlink(missing_ok=True)  # crashed writer; retry
                continue
            if time.monotonic() > deadline:
                raise RuntimeError(f"ledger lock busy: {lock}") from None
            time.sleep(0.05)


def read_last_seq(path: Path) -> int:
    """Seq of the last journal line; 0 when the file is empty."""
    if not path.exists():
        return 0
    last: dict[str, Any] | None = None
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                try:
                    last = json.loads(line)
                except json.JSONDecodeError:
                    continue
    if isinstance(last, dict):
        try:
            return int(last.get("seq", 0))
        except (TypeError, ValueError):
            return 0
    return 0


@contextmanager
def journal_lock(path: Path) -> Iterator[None]:
    """Hold an exclusive lock on the journal file for the append.

    The ``<path>.lock`` sentinel is the ONE mechanism, shared with
    src/ledger.ts (O_EXCL acquire, 5 s stale timeout, loud failure) —
    cross-runtime writers must exclude each other too.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = _acquire_lockfile(path)
    try:
        yield
    finally:
        os.close(fd)
        path.parent.joinpath(path.name + ".lock").unlink(missing_ok=True)


def append_event(event: dict[str, Any], path: Path) -> dict[str, Any]:
    """Append ``event`` to the JSONL journal, filling seq/ts/id.

    Returns the stored event so the caller can journal the outcome it just
    recorded.
    """
    with journal_lock(path):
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
