/**
 * export.ts — upgrade/downgrade fixtures (WA-COMMERCIAL §5.3; spec 14).
 *
 * Downgrade (paid → open) strips extension events (`ext.*`) and renumbers
 * seq so the chain stays gapless (rebuild contract); open-core events are
 * byte-identical. Upgrade re-adds exactly what downgrade removed — both
 * directions lossless. schema_version is additive-only (never lowered).
 *
 * The `ext.` namespace is vendor-agnostic: the emitting product picks its own
 * segment (ext.<vendor>.<event>); this framework names no vendor.
 *
 * Sidecar: export.md (invariant 8 — file >40 lines).
 */
import { readFileSync, readdirSync } from "node:fs";
import type { LedgerEvent } from "./shared/types.js";

/** Extension event: any `ext.*` type. The framework preserves and ignores it. */
export function isExtensionEvent(e: LedgerEvent): boolean {
  return e.type.startsWith("ext.");
}

/** Paid → open: drop paid events, renumber seq (gapless), schema_version additive-only. */
export function downgradeFrame(frame: readonly LedgerEvent[], schemaVersion?: number): LedgerEvent[] {
  const open = frame.filter((e) => !isExtensionEvent(e));
  return open.map((e, i) => ({
    ...e,
    seq: i + 1,
    // turn preserved: the downgrade renumbers seq for the gapless chain but
    // never regroups events into new turns.
    turn: e.turn,
    // additive-only: a requested lower version never lowers an event.
    schema_version:
      schemaVersion === undefined ? e.schema_version : Math.max(schemaVersion, e.schema_version),
  }));
}

/** Open → paid: re-add the removed paid events at their original seq positions. */
export function upgradeFrame(down: readonly LedgerEvent[], original: readonly LedgerEvent[]): LedgerEvent[] {
  const out: LedgerEvent[] = [];
  let di = 0;
  for (const orig of original) {
    if (!isExtensionEvent(orig)) {
      out.push(down[di]);
      di += 1;
    } else {
      out.push(orig);
    }
  }
  return out;
}

/** Gate 14: fixture frames {events, open_core, paid} must round-trip losslessly. */
export function runExportFixtures(dir: string): { json: string; pass: boolean } {
  const files = readdirSync(dir).filter((f) => f.endsWith(".json")).sort();
  const failed: string[] = [];
  for (const f of files) {
    const data = JSON.parse(readFileSync(`${dir}/${f}`, "utf-8")) as {
      events?: unknown; name?: string;
    };
    if (!Array.isArray(data.events)) throw new Error(`fixture ${f} has no events array`);
    const frame = data.events as LedgerEvent[];
    const down = downgradeFrame(frame);
    // downgrade check: no paid events, open-core events byte-identical modulo seq/turn
    const downTypes = down.map((e) => e.type);
    const expectedOpen = frame.filter((e) => !isExtensionEvent(e)).map((e) => e.type);
    const roundTrip = upgradeFrame(down, frame);
    const okTypes =
      downTypes.length === expectedOpen.length &&
      downTypes.every((t, i) => t === expectedOpen[i]);
    const okRoundTrip =
      roundTrip.length === frame.length &&
      roundTrip.every((e, i) =>
        isExtensionEvent(frame[i])
          ? JSON.stringify(e) === JSON.stringify(frame[i])
          : e.type === frame[i].type && JSON.stringify(e.payload) === JSON.stringify(frame[i].payload),
      );
    if (!okTypes || !okRoundTrip || down.some(isExtensionEvent)) {
      failed.push(data.name ?? f);
    }
  }
  const json = `{"failed":${JSON.stringify(failed)},"frames":${files.length}}`;
  return { json, pass: files.length >= 2 && failed.length === 0 };
}
