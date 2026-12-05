/**
 * ledger.ts — append-only JSONL event writer with a gapless seq.
 * Sidecar: ledger.md.
 */
import { closeSync, existsSync, openSync, readFileSync, writeSync } from "node:fs";
import { randomUUID } from "node:crypto";
import { canonicalLine } from "./shared/canonical.js";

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

export function appendLedgerEvent(path: string, event: Record<string, unknown>): void {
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
}
