# export.md — sidecar for src/export.ts

## Purpose

Upgrade/downgrade ledger fixtures (WA-COMMERCIAL §5.3; spec 14, gate 14):
downgrade (paid → open) strips `apex.*`/`gemui.*` events and stays lossless
in the other direction. Blocks release if either direction fails.

## Design rationale

- Downgrade renumbers `seq` (and `turn`) so the event chain stays gapless —
  rebuild.ts would otherwise raise a seq-gap CORRUPTION error on the
  downgraded ledger.
- Upgrade replays the original frame's slots, restoring paid events at
  their exact positions; open-core events must match the downgraded ones
  type-for-type and payload-for-payload.
- schema_version is additive-only: `downgradeFrame` never lowers it
  ( callers may raise, never drop — framework contract).

## Invariants enforced

- Spec 14: every byte a paid product produces stays readable by the open
  core; downgrade is lossless (downgrade → upgrade == original for open
  events, paid events restored verbatim).
- Gate 14: ≥2 fixture frames, zero failures.

## Edge cases

- Open-only frames: downgrade is an identity modulo renumbering.
- Frames with consecutive paid events keep their relative order on upgrade.

## Related

- `tests/ts/export.test.ts` — strip/restore/additive-version tests.
- `tests/fixtures/export/` — mixed and open-only frames.
- Spec: specs/14-extension-points.md, WA-COMMERCIAL §5.3.
