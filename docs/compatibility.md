# Compatibility matrix — framework ↔ Apex ↔ GemUi

Per WA-COMMERCIAL §3. Version contract (spec 14): semver; MAJOR breaks the session
record, ledger schema, RouteDecision, or an EP interface; MINOR adds EPs,
backwards-compatible fields, profiles, rules; PATCH otherwise. Paid has a **90-day
migration window** on every framework MAJOR; after it, the old paid version is
deprecated (works, unsupported).

| Framework | Apex | GemUi | Notes |
|---|---|---|---|
| 1.0.x | 0.5.x | 0.3.x | Initial commercial release (pending) |
| 1.1.x | 0.6.x | 0.4.x | Adds EP-9 (council) when it ships |
| 2.0.x | 1.0.x | 1.0.x | Reserved for session-record v2 (breaking) |

Current framework state: **pre-1.0** (`0.1.0`, P5 + P1′–P4′ landed; P5′/P6-alt
pending). No paid release exists; the 1.0 row activates when `VERSION` reaches 1.0
and Apex/GemUi stamp against it.

## Release gates (both sides, every release)

1. **Upgrade fixture** (WA-COMMERCIAL §5.3): open source → paid → open source; all
   sessions readable, wiki renders, memory loads, ledger reconstructs identically.
2. **Downgrade fixture** (§4): `wa export --format=open-source` from a paid
   workspace bootstraps cleanly in open source with zero data loss.
3. **Cross-repo gate**: on a framework MAJOR bump, paid CI runs this matrix
   manually; failure blocks both releases until both sides update.

## Honesty rule

The matrix states exactly what works with what — no "should be fine". A paid
version not listed here is unsupported, full stop.
