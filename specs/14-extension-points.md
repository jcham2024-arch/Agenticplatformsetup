# Spec 14 — Extension points and the open/paid boundary (P1′)

Implements `COMMERCIAL-ARCHITECTURE.md` §2 (extension contract) and §4 (data
portability). Canonical doc: `docs/extension-points.md` (ships at P1′; this spec is
the build-side contract). Every extension point ships FIVE artifacts: interface
definition (Python ABC for the stdlib runtime), wire-format JSON schema, reference
implementation (open source), stub (`NotImplementedError`) for paid-only points,
conformance test.

## EP table

| EP | Interface | Purpose | Open-source reference impl | Paid impl |
|---|---|---|---|---|
| EP-1 | `ModelProvider` | LLM dispatch | none — deterministic paths run without an LLM | Gemini, OpenRouter, NVIDIA, OpenAI-compatible (GemUi) |
| EP-2 | `StoreBackend` | persistence: sessions, memory, ledger | JSONL files (`logs/`, `ledger/`) | Postgres + SQLite w/ audit chain (Apex) |
| EP-3 | `AuthBackend` | identity + authorization | none — single-user, local | JWT + multi-tenant (Apex) |
| EP-4 | `AuditSink` | receives ledger events for downstream audit | JSONL file (`ledger/` passthrough) | HMAC HashChain (Apex) |
| EP-5 | `WikiRenderer` | produces the HTML wiki | stdlib template (`tools/build_wiki.py`) | Java/TS template engine |
| EP-6 | `BridgeTransport` | cross-runtime communication | none — single-runtime | HTTP/JSON (TS bridge) |
| EP-7 | `Router` | selects the next action | cascade: rules → classifier → FUZZY (spec 10) | Java deterministic router + council |
| EP-8 | `Executor` | runs tool calls | Python subprocess with allowlist | Java sandbox |

## Rules (the boundary, enforced by CI)

Paid may NOT: modify open-source core files (a needed core change = new extension
point = framework MAJOR bump); fork (paid is a set of plugins implementing EPs);
require network access from open source; require a specific model provider; put
paid logic in the open ledger schema (namespaced `ext.<vendor>.<event>` events
only — open source preserves and ignores any `ext.*` type).

Open source may NOT: ship paid features behind license flags (a feature needing a
license check lives in the paid repo, full stop); degrade without the paid version;
depend on non-stdlib/non-MIT libraries.

Data portability invariants (release gates, WA-COMMERCIAL §4):

- Session records: JSONL, one object per line, no proprietary fields
  (`schema_version` + namespaced extensions allowed).
- Ledger + diff log: JSONL append-only, no binary encoding.
- Memory: markdown + YAML front matter. Wiki: static HTML, viewable without JS.
- `.agent/.enterprise/` (paid): open source EXCLUDES it from scans, never deletes it.
- `wa export --format=open-source` (paid side) produces a workspace the open-source
  bootstrap reads with zero loss; the upgrade/downgrade fixtures (§5.3 of
  WA-COMMERCIAL) block release on failure.

## Version contract

Semver: MAJOR breaks session record / ledger schema / RouteDecision / any EP
interface; MINOR adds EPs, backwards-compatible fields, profiles, rules; PATCH
otherwise. `docs/compatibility.md` (ships P5′) declares framework↔Apex↔GemUi
compatibility per release; 90-day paid migration policy on MAJOR bumps; upgrade and
downgrade fixtures run on every release on both sides.

## Session record format (the first shared contract)

`events.jsonl` + per-run metadata — schema defined in spec 13; the Python writer
(open source) and any Java/TS reader (paid) MUST round-trip it byte-identically.
Conformance test: write with the reference impl, read with a second parser,
compare. EP-2/EP-4 conformance rides on this.

## Gates (authored P1′, executed CI)

1. `extension-points-conformance`: every EP has interface + schema + ref-impl-or-
   stub + conformance test; the job fails on any missing artifact.
2. `no-paid-leakage`: `grep -rn "enterprise|license|apex|gemui" .agent/ tools/`
   returns documentation references only — no code branches. Doc mentions in
   specs/docs are allowed; `if licensed:`-style code is not.
3. Both jobs live in `.github/workflows/ci.yml` (P1′) and block merge.
