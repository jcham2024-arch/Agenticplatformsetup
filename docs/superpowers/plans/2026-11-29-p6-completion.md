# P6 Completion Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close the four DEFERRED acceptance items and finish the TypeScript CLI — loop fixtures (gate 12), full byte-identical rebuild x5 (gate 13), export fixtures, examples end-to-end — with all seven P6 subcommands live and parity-verified.

**Architecture:** Every P6 task is a TS port of an existing Python twin in `.agent/tools/` (spec 15), byte-identical on fixtures. Shell steps run in Termux by the operator (`npm test` = `tsc && node --test dist/tests/ts/*.js`); the harness session is file-tools-only. Each landed task appends to `.agent/logs/diff-log.jsonl` per the edit protocol.

**Tech Stack:** TypeScript (ES2022, NodeNext, strict, zero runtime deps — ADR-0003), node:test, Python stdlib twins for parity.

**Spec:** specs/09-ts-runtime.md, specs/15-stdlib-runtime.md, specs/13-memory-ledger.md, specs/14-extension-points.md, PLAN-2.md §6; acceptance evidence: `.agent/logs/builds/2026-11-28-verify2.txt`.

## Global Constraints

- Edits are diffs/appends only; every change journals to `.agent/logs/diff-log.jsonl` (edit-protocol, constitution rule 3).
- 200-line cap per file (AGENT_RULES §2.13); sidecar `.md` required for any src file >40 lines (invariant 8).
- Zero runtime npm dependencies (ADR-0003); `@types/node` is the only dev dep.
- Byte-identical output vs Python twins on all fixtures (PLAN-2 §8); no wall-clock timestamps in deterministic output.
- Never claim a gate passes without a recorded run in `.agent/logs/builds/` (verification contract).
- CI/routing invariants: rules ≥60%, classifier ≥30% of remainder, FUZZY <10%; loop precision ≥0.8.
- Commercial boundary: no paid-repo code leaks into this repo (spec 14 no-paid-leakage gate).

## Review Focus

1. **Empty/missing fixture files** — a tool given an empty fixture must fail with a clear `error:` line and exit 1, not crash (pin: T2 zero-session test, T3 empty-events test).
2. **Float rendering drift** — any percentage or score emitted must use `pyFloat` so Python `json.dumps` bytes match (pin: each parity test asserts golden byte equality).
3. **cwd-dependence** — every file read by a tool resolves from `import.meta`/`fileURLToPath`, never bare relative paths (pin: T1 golden-path fix proves the class of bug).
4. **Rebuild nondeterminism** — rebuild x5 must be byte-identical across runs AND across event-order shuffles only when the ledger marks them equivalent; any wall-clock field must come from the ledger event, not `Date.now()` (pin: T3 five-run check).
5. **Loop precision gaming** — the 10 fixture sessions must include ≥3 true-negative (healthy) sessions so the ≥0.8 precision gate cannot pass on a one-sided set (pin: T2 healthy-session test).

---

### Task 1: Fix golden-path bug + re-run parity gate

**Files:**
- Modify: `tests/ts/router.test.ts:69-71`
- Log: `.agent/logs/builds/2026-11-30-ts-test.txt`

**Interfaces:**
- Consumes: existing `distributionJson` (src/router.ts), golden at `tests/golden/routing/distribution.json`.
- Produces: `npm test` fully green — the baseline every later task depends on.

- [ ] **Step 1: Fix the golden resolution** — `path.resolve(import.meta.dirname ?? ".", "..", "..", "..", "golden", "routing", "distribution.json")` (compiled test lives in `dist/tests/ts/`; three levels up reaches repo root).

- [ ] **Step 2: Run tests to verify they pass** (operator, Termux): `npm test`
  Expected: 15 tests (11 existing + 3 added in commit a00737df + this one), 0 fail.

- [ ] **Step 3: Append run record** to `.agent/logs/builds/2026-11-30-ts-test.txt` and a diff-log line; commit `fix(p6.3): resolve golden fixture from compiled test dir`.

### Task 2: Loop detector + gate 12 fixtures

**Files:**
- Create: `src/loop-detector.ts` (+ `src/loop-detector.md`), port of `.agent/tools/loop_detector.py` (4 signals: stagnation, failure_persistence, repetition, intent_gap; kinds warning/halt).
- Create: `src/loop-detector.test.ts`
- Create: `tests/fixtures/loops/` — 10 session files (7 with loops, 3 healthy), JSONL `LoopTurn` records per `src/shared/types.ts:84-91`.

**Interfaces:**
- Consumes: `LoopTurn`, `LoopFinding`, `LoopKind`, `LoopSignal` (already defined in src/shared/types.ts).
- Produces: `detectLoops(turns: LoopTurn[]): LoopFinding[]`; `runLoopFixtures(dir: string): { json: string; pass: boolean }` — `pass` true iff precision ≥ 0.8 over the 10 sessions. CLI subcommand `loop-detector` gains a real implementation (currently stub, src/cli.ts:73).

- [ ] **Step 1: Write the failing tests** — one per signal, one healthy-session test (expect `[]`), one empty-input test (expect `error:` line, pass=false), one precision test asserting the 10-fixture gate verdict is PASS.

- [ ] **Step 2: Run** `npm test` — new tests FAIL (module missing).

- [ ] **Step 3: Implement** `src/loop-detector.ts` porting the Python signal logic verbatim; wire the `loop-detector` case in `src/cli.ts` to `runLoopFixtures(fileURLToPath(...))`.

- [ ] **Step 4: Run** `npm test` — PASS. Operator cross-check in Termux: `python3 .agent/tools/loop_detector.py` vs `node dist/cli.js loop-detector --verify-fixtures` — identical gate line.

- [ ] **Step 5: Record** gate-12 log + diff-log lines; commit `feat(p6.4): loop detector TS port + gate 12 fixtures (precision >=0.8)`.

### Task 3: Rebuild x5 byte-identical (gate 13 full)

**Files:**
- Modify: `src/rebuild.ts` (port of `.agent/tools/rebuild.py`; currently verify.py calls the Python twin — TS version replaces it under `rebuild` subcommand).
- Create: `src/rebuild.test.ts`, `tests/fixtures/rebuild/` — 5 event streams, each with its expected output snapshot.

**Interfaces:**
- Consumes: `LedgerEvent` (src/shared/types.ts:34-43); ledger at `.agent/ledger/events.jsonl`.
- Produces: `rebuildFromEvents(events: LedgerEvent[]): string` (canonical text, per-file from `--from-events`); `runRebuildFixtures(): { json: string; pass: boolean }` — 5 fixtures byte-identical, run 5 times.

- [ ] **Step 1: Write failing tests** — one fixture round-trip (events → rebuilt file → byte-equal snapshot), one determinism test (two calls, identical output), one empty-events test (error line, pass=false).

- [ ] **Step 2: Run** `npm test` — new tests FAIL.

- [ ] **Step 3: Implement** port; timestamps only from ledger `ts` fields (Review Focus 4); wire `rebuild` subcommand in cli.ts.

- [ ] **Step 4: Run** `npm test` — PASS; operator runs the 5× loop and pastes output into `.agent/logs/builds/2026-11-30-rebuild-x5.txt`.

- [ ] **Step 5: Commit** `feat(p6.4): rebuild TS port, gate 13 full byte-identical x5`.

### Task 4: Hydrator TS port

**Files:**
- Create: `src/hydrator.ts` (+ sidecar), port of `.agent/tools/hydrator.py` (deterministic assembly, 0 tokens).
- Create: `src/hydrator.test.ts`

**Interfaces:**
- Consumes: `RouteDecision` (src/shared/types.ts) — must reject assembly requests carrying none.
- Produces: `hydrate(decision: RouteDecision, paths: string[]): { text: string; tokens: number }`; CLI `hydrator` case live.

- [ ] **Step 1: Write failing tests** — rejects decision-less request (throws typed error), deterministic (same inputs → identical text), token count 0.

- [ ] **Step 2: Run** `npm test` — FAIL; **Step 3: Implement**; **Step 4: Run** — PASS; **Step 5: Commit** `feat(p6.4): hydrator TS port (0 tokens, RouteDecision-gated)`.

### Task 5: Wiki/sidecars/bootstrap/verify TS ports

**Files:**
- Create: `src/build-wiki.ts`, `src/sidecars.ts`, `src/bootstrap.ts`, `src/verify.ts` (+ one sidecar per >40-line file) — ports of `.agent/tools/{build_wiki,sidecars}.py` and `.agent/bootstrap.py`.
- Create: matching `tests/ts/*.test.ts`

**Interfaces:**
- Consumes: Tasks 2–4 subcommands; manifest at `docs/` (spec 11 contract); wiki determinism gate (`--check`: two consecutive builds identical).
- Produces: `verify.ts` running the full acceptance list (PLAN-2 §6 items 1–15) with TS tools; all eight CLI subcommands live — no stubs remain.

- [ ] **Step 1: Write failing tests** — wiki determinism (two builds byte-equal), sidecars `--check` flags a missing sidecar, bootstrap prints the readiness line exactly as logged in `.agent/logs/builds/2026-11-28-verify2.txt:9`.

- [ ] **Step 2: Run** `npm test` — FAIL; **Step 3: Implement** the four ports; **Step 4: Run** — PASS; **Step 5: Commit** `feat(p6.5): wiki/sidecars/bootstrap/verify TS ports — all subcommands live`.

### Task 6: Export fixtures (upgrade/downgrade)

**Files:**
- Create: `tests/fixtures/export/` — upgrade and downgrade fixtures per WA-COMMERCIAL §5.3 (framework-only downgrade must be lossless; paid keys stripped, `schema_version` additive-only).
- Modify: `src/verify.ts` — replaces the DEFERRED line with a real gate.

**Interfaces:**
- Produces: `runExportFixtures(): { json: string; pass: boolean }`; gate 14 in verify output.

- [ ] **Step 1: Write failing test** — downgrade of a frame containing an `apex.*` event drops it and keeps everything else byte-identical; **Step 2: FAIL**; **Step 3: Implement** fixtures + gate; **Step 4: PASS**; **Step 5: Commit** `feat(p6.5): export fixtures — upgrade/downgrade gate 14`.

### Task 7: Examples end-to-end

**Files:**
- Create: `examples/` — 3 worked examples (router-only query; full stage loop with ledger events; rebuild-from-events), each `README.md` + fixture data + expected output.
- Modify: `src/verify.ts` — gate 15 runs each example via `bootstrap.ts`.

**Interfaces:**
- Consumes: Tasks 1–6 outputs; bootstrap entry.
- Produces: three examples that pass `node dist/cli.js verify` end-to-end.

- [ ] **Step 1: Write failing verify test** (examples gate lists 3 and each exits 0); **Step 2: FAIL**; **Step 3: Author examples**; **Step 4: PASS**; **Step 5: Commit** `feat(p6.5): 3 worked examples end-to-end via bootstrap`.

### Task 8: Final acceptance + docs refresh + push

**Files:**
- Modify: `CONTEXT.md`, `HANDOFF.md`, `CHANGELOG.md` — index every new file, state = P6 complete, remaining = P7 (paid, out of scope).
- Log: `.agent/logs/sessions/2026-11-30-p6-completion.md`

- [ ] **Step 1: Operator runs** `node dist/cli.js verify` — expected: 0 failure(s), 0 DEFERRED lines.
- [ ] **Step 2: Update** CONTEXT/HANDOFF/CHANGELOG (diffs/appends); write session summary; append diff-log lines.
- [ ] **Step 3: Commit** `docs(p6): acceptance green, 0 deferred — index + handoff refresh` and push (`git pull` first — device clone is behind main @ a00737df).
