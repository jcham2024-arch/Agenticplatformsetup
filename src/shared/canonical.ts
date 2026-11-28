/**
 * Canonical JSON (ADR-0004) — the ONE serializer both runtimes share.
 *
 * Byte-identical contract (APS-P6-001 §3): sorted keys, no whitespace, UTF-8,
 * no BOM, one trailing \n per JSONL line, no wall-clock timestamps. JSON.stringify
 * with sorted keys + no separators matches Python's json.dumps(obj, sort_keys=True,
 * separators=(',', ':')).
 */
export function canonicalJson(value: unknown): string {
  return JSON.stringify(sortValue(value));
}

function sortValue(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(sortValue);
  if (value !== null && typeof value === "object") {
    const out: Record<string, unknown> = {};
    for (const k of Object.keys(value as Record<string, unknown>).sort()) {
      out[k] = sortValue((value as Record<string, unknown>)[k]);
    }
    return out;
  }
  return value;
}

/** JSONL line: canonical JSON + exactly one trailing \n. */
export function canonicalLine(value: unknown): string {
  return canonicalJson(value) + "\n";
}
