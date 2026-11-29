# Example 2 — stage loop with loop detection

Feeds a session's turns to the loop detector (src/loop-detector.ts) — the
detector the INTEGRATOR consults every turn (spec 15 Addition 2).

Run (programmatic):

    import { detectLoops } from "src/loop-detector.js";
    detectLoops(session.turns)

`session.json` holds a 4-turn stagnation session; `expected.json` holds the
findings — one stagnation warning. Halt findings stop the session
(invariant 7); this example stays at warning level.
