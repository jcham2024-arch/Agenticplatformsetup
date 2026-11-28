# ADR-0003 — TypeScript runtime: zero runtime dependencies (no Zod)

- Status: accepted (2026-11-28)
- Context: spec 09 originally specified Zod for TS tool schemas. Zod is MIT but not
  a Node built-in; WA-COMMERCIAL §2.3 says open source may not depend on
  non-stdlib/non-MIT libraries — and the stronger reading (PLAN-2 §8, P6-alt
  precedent) is stdlib/BUILT-IN only. E6 in APS-P6-001 forced an explicit decision.
- Decision: **zero runtime dependencies**. Tool/schema validation is hand-rolled
  (narrow type guards + an assertAll-style constraint check mirroring
  prompts/constraints.py). TypeScript itself is a devDependency (pinned), used
  only for typecheck/build; `node --test` is the test runner (no vitest/jest).
- Consequences: slightly more validation code (~60 lines across src/); no install
  step beyond `npm ci` for the typecheck toolchain; the open-source boundary stays
  clean for third parties. Cost if wrong: a hand-rolled validator misses an edge a
  library would catch — mitigated by the fixture gates (50 routing, EP conformance).
- Supersedes: the Zod mention in specs/09 §Agent descriptor.
