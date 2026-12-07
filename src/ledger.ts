/**
 * ledger.ts — append-only JSONL event writer with a gapless seq.
 * Sidecar: ledger.md.
 *
 * Cross-process safety: a `<path>.lock` sentinel (O_EXCL) guards the
 * read-last-seq + append pair. The lock file records the owner PID and a
 * nonce, so a stale break can never delete somebody else's live lock: a
 * lock is only broken when its owner is gone AND it is older than the
 * timeout. The release path removes the lock only when the nonce matches.
 * Same algorithm as .agent/core/ledger.py.
 */
import {
  closeSync, existsSync, openSync, readFileSync, readSync, rmSync, statSync, writeSync,
} from "node:fs";
import { randomUUID } from "node:crypto";
import { canonicalLine } from "./shared/canonical.js";

const LOCK_TIMEOUT_MS = 5000;
const LOCK_POLL_MS = 50;

/** Block the event loop for `ms` without a worker or busy wait. */
function sleepSync(ms: number): void {
  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
}

/** Last seq with a numeric value; 0 when the file has none. */
function readLastSeq(path: string): number {
  if (!existsSync(path)) return 0;
  const lines = readFileSync(path, "utf8").split("\n").filter((line) => line.trim());
  let last = 0;
  for (const line of lines) {
    try {
      const event = JSON.parse(line) as { seq?: unknown };
      if (typeof event.seq === "number") last = event.seq;
    } catch {
      continue; // unparseable line: keep the last known seq
    }
  }
  return last;
}

/** True when the file's last line was never terminated (a crashed write). */
function hasTruncatedTail(path: string): boolean {
  try {
    const size = statSync(path).size;
    if (size === 0) return false;
    const handle = openSync(path, "r");
    try {
      const buffer = Buffer.alloc(1);
      readSync(handle, buffer, 0, 1, size - 1);
      return buffer[0] !== 0x0a;
    } finally {
      closeSync(handle);
    }
  } catch {
    return false;
  }
}

/** [pid, nonce] recorded in the lock file; [null, ""] when unreadable. */
function readLockOwner(lockPath: string): [number | null, string] {
  try {
    const text = readFileSync(lockPath, "utf8").trim();
    const [pidText, ...rest] = text.split(" ");
    const pid = Number.parseInt(pidText, 10);
    return [Number.isFinite(pid) ? pid : null, rest.join(" ")];
  } catch {
    return [null, ""];
  }
}

/** True when the recorded owner PID is still running (unknown => alive). */
function pidAlive(pid: number | null): boolean {
  if (pid === null) return true;
  try {
    process.kill(pid, 0);
    return true;
  } catch (error) {
    return (error as NodeJS.ErrnoException).code === "EPERM";
  }
}

function acquireLockfile(path: string): { handle: number; nonce: string } {
  const lockPath = `${path}.lock`;
  const deadline = Date.now() + LOCK_TIMEOUT_MS;
  const nonce = randomUUID().replaceAll("-", "");
  for (;;) {
    try {
      const handle = openSync(lockPath, "wx");
      writeSync(handle, `${process.pid} ${nonce}`);
      return { handle, nonce };
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== "EEXIST") throw error;
      const [owner] = readLockOwner(lockPath);
      let age = 0;
      try {
        age = Date.now() - statSync(lockPath).mtimeMs;
      } catch {
        age = 0;
      }
      if (age > LOCK_TIMEOUT_MS && !pidAlive(owner)) {
        rmSync(lockPath, { force: true }); // owner gone and aged out: break it
        continue;
      }
      if (Date.now() > deadline) throw new Error(`ledger lock busy: ${lockPath}`);
      sleepSync(LOCK_POLL_MS);
    }
  }
}

function releaseLockfile(handle: number, path: string, nonce: string): void {
  closeSync(handle);
  const lockPath = `${path}.lock`;
  // Only remove the lock if it is still ours.
  if (readLockOwner(lockPath)[1] === nonce) rmSync(lockPath, { force: true });
}

export function appendLedgerEvent(path: string, event: Record<string, unknown>): void {
  const { handle: lockHandle, nonce } = acquireLockfile(path);
  try {
    if (hasTruncatedTail(path)) {
      throw new Error(
        `ledger has an unterminated final line: ${path} ` +
        "(a crashed write) — repair it before appending");
    }
    const stored = {
      ...event,
      id: event.id ?? randomUUID().replaceAll("-", ""),
      schema_version: event.schema_version ?? 1,
      seq: readLastSeq(path) + 1,
      ts: event.ts ?? new Date().toISOString(),
    };
    const handle = openSync(path, "a");
    try {
      writeSync(handle, canonicalLine(stored));
    } finally {
      closeSync(handle);
    }
  } finally {
    releaseLockfile(lockHandle, path, nonce);
  }
}
