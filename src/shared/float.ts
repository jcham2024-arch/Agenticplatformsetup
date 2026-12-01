/**
 * float.ts — Python-faithful float rendering (ADR-0004 parity).
 *
 * JSON.stringify(75.0) emits "75" while Python json.dumps(round(x, 1)) emits
 * "75.0". Percentages and scores must match the Python twin byte-for-byte, so
 * both runtimes render them through this rule.
 *
 * Sidecar: float.md (invariant 8 — file >40 lines).
 */

/** Python-faithful float rendering: json.dumps(round(x, 1)) keeps one decimal. */
export function pyFloat(n: number): string {
  const r = Math.round(n * 10) / 10;
  return Number.isInteger(r) ? r.toFixed(1) : String(r);
}
