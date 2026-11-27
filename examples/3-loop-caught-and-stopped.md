# Example 3 — loop caught and stopped

A run where the same action repeats; the loop detector (or its manual equivalent)
forces a stop instead of a doom loop (WA-APS-001 Addition 2).

```text
1. SCOPE-LOCK: fix a failing check in specs/_selfcheck-seed.md
2. Turn 1: edit_file(seeds file, anchor X) -> check fails, same signature
3. Turn 2: edit_file(same file, same anchor) -> check fails, same signature
   -> failure_persistence warning (2x same signature)
4. Turn 3: agent says 'wait, let me try the same anchor again'
   -> edit_file(same, same) -> intent_gap warning (strong phrase + same action)
5. Integrator: log both signals to the ledger; second intent_gap = HALT
6. Session stops. Human reads the ledger, sees the loop, fixes the SPEC
   (the anchor was stale after an earlier edit)
7. Retry on the next turn: updated spec -> check passes
```

Validates: loop detection signals (spec 15), integrator response (spec 04,
`handling-a-loop.md`), invariant 7 (no loop without detection), spec-gap-ish
resolution via the human. Evidence: the two signals in the ledger + the halt
entry + the human's spec diff.
