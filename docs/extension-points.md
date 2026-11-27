# Extension points — the open/paid seam

Canonical reference for EP-1…EP-8 (build-side contract: `specs/14-extension-points.md`).
Every extension point ships five artifacts: interface definition (Python ABC in the
stdlib runtime), wire-format JSON schema, reference implementation (open source),
stub (`NotImplementedError`) where the point is paid-only, and a conformance test.
Paid implementations (Apex/GemUi) must pass the open-source conformance tests.

| EP | Interface | Purpose | Open-source reference | Paid implementation |
|---|---|---|---|---|
| EP-1 | `ModelProvider` | LLM dispatch | none (deterministic paths run without an LLM) | Gemini / OpenRouter / NVIDIA / OpenAI-compatible (GemUi) |
| EP-2 | `StoreBackend` | sessions, memory, ledger persistence | JSONL files (`logs/`, `ledger/`) | Postgres + SQLite w/ audit chain (Apex) |
| EP-3 | `AuthBackend` | identity + authorization | none (single-user, local) | JWT + multi-tenant (Apex) |
| EP-4 | `AuditSink` | downstream audit of ledger events | JSONL passthrough | HMAC HashChain (Apex) |
| EP-5 | `WikiRenderer` | HTML wiki production | `tools/build_wiki.py` (stdlib template) | Java/TS template engine |
| EP-6 | `BridgeTransport` | cross-runtime transport | none (single-runtime) | HTTP/JSON (TS bridge) |
| EP-7 | `Router` | next-action selection | cascade: rules → classifier → FUZZY (`tools/router.py`) | Java deterministic router + council |
| EP-8 | `Executor` | tool-call execution | Python subprocess w/ allowlist | Java sandbox |

## Boundary rules

- Paid may not modify open-source core, fork, require network from open source,
  require a model provider, or write paid data into the open ledger schema — paid
  events are namespaced (`apex.*`, `gemui.*`) and open source preserves-then-ignores
  them. A core change needed by paid = a NEW extension point = framework MAJOR bump.
- Open source may not ship license flags, degrade without paid, or depend on
  non-stdlib libraries.
- Consumer surface for GemUi: the wiki (EP-5 output), `llms.txt`, and the
  session/ledger records (EP-2 schema). UI work lives in the GemUi repo.

## Data portability (release gates)

Sessions JSONL; ledger + diff log JSONL append-only; memory markdown+YAML; wiki
static HTML (viewable without JS). `wa export --format=open-source` (paid side)
is lossless — the upgrade/downgrade fixtures (`specs/15-runtime-stdlib.md` §gates,
`COMMERCIAL-ARCHITECTURE.md` §5.3) block release on both sides if they fail.

## Versioning

Semver per `PLAN-2.md` §5. Compatibility matrix: `docs/compatibility.md` (ships
P5′). Breaking an EP interface or a wire schema = MAJOR; paid has a 90-day
migration window on MAJOR.
