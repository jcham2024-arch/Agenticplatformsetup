# Example 3 — rebuild from events

Folds a ledger event stream into session state (src/rebuild.ts, port of
rebuild.py --from-events, specs 03/13).

Run (programmatic):

    import { foldEvents } from "src/rebuild.js";
    foldEvents(events.events)

`events.json` holds a 3-event session; `expected.json` holds the folded
state — byte-identical to the fixture used by gate 13. Seq gaps are
corruption stops, never skipped (rule 3).
