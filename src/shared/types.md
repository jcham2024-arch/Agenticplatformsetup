# types.md — sidecar for src/shared/types.ts

## Purpose

Shared TS types mirroring the Python contract (spec 09): RouteDecision,
LedgerEvent, AgentDescriptor, Observation, LoopTurn/Finding.

## Design rationale

- ADR-0003: zero runtime deps — plain TS interfaces, no Zod; validators are
  hand-rolled where needed.
- LedgerEventType includes the namespaced `ext.${string}` template literal —
  the compiler enforces the extension rule (spec 13: preserve-then-ignore).
  The vendor segment is the emitting product's choice; the framework names no
  vendor, so a new product needs no core change.
- AgentDescriptor.disallowedTools is the hard-deny surface (spec 09: lives
  outside the callback so it survives a buggy core).

## Invariants enforced

- Type-level: a LedgerEvent without schema_version is a compile error at
  construction sites using the type.
- Route tier/route unions match the Python enums exactly — parity gate G8
  compares these values.

## Edge cases

- `satisfies`/`as unknown` casting in tests is confined to the test suite.
- MemoryScope is deliberately a two-value union — project memory persists
  across runs, task memory dies with the run.

## Related

- `registry/agents.json` — the descriptors these types describe.
- `src/router.ts` — RouteDecision producer.
- Python twin: message DTOs in `core/protocol.md` + `specs/13` event schema.
