/**
 * ledger.ts — append-only JSONL event writer with a gapless seq.
 * Sidecar: ledger.md.
 *
 * Cross-process safety: a `<path>.lock` sentinel (O_EXCL) guards the
 * read-last-seq + append pair — the same algorithm as core/ledger.py's
 * lockfile fallback. A lock older than LOCK_TIMEOUT_MS is stale (crashed
 * writer) and removed; a live lock past the deadline fails loudly.
 */
import {
  closeSync, existsSync, openSync, readFileSync, rmSync, statSync, writeSync,
} from "node:fs";
import { randomUUID } from "node:crypto";
import { canonicalLine } from "./shared/canonical.js";

const LOCK_TIMEOUT_MS = 5000;
const LOCK_POLL_MS = 50;

function readLastSeq(path: string): number {
  if (!existsSync(path)) return 0;
  const lines = readFileSync(path, "utf8").split("\n").filter((line) => line.trim());
  for (let index = lines.length - 1; index >= 0; index -= 1) {
    try {
      const event = JSON.parse(lines[index]) as { seq?: unknown };
      return typeof event.seq === "number" ? event.seq : 0;
    } catch {
      continue;
    }
  }
  return 0;
}

/** Block the event loop for `ms` without a worker or busy wait. */
function sleepSync(ms: number): void {
  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
}

function acquireLockfile(path: string): number {
  const lockPath = `${path}.lock`;
  const deadline = Date.now() + LOCK_TIMEOUT_MS;
  for (;;) {
    try {
      return openSync(lockPath, "wx");
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== "EEXIST") throw error;
      let stale = false;
      try {
        stale = Date.now() - statSync(lockPath).mtimeMs > LOCK_TIMEOUT_MS;
      } catch {
        stale = false;
      }
      if (stale) {
        rmSync(lockPath, { force: true }); // crashed writer; retry
        continue;
      }
      if (Date.now() > deadline) throw new Error(`ledger lock busy: ${lockPath}`);
      sleepSync(LOCK_POLL_MS);
    }
  }
}

function releaseLockfile(handle: number, path: string): void {
  closeSync(handle);
  rmSync(`${path}.lock`, { force: true });
}

export function appendLedgerEvent(path: string, event: Record<string, unknown>): void {
  const lockHandle = acquireLockfile(path);
  try {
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
    releaseLockfile(lockHandle, path);
  }
}
