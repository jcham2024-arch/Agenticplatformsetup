# Workflow — handling a loop (invariant 7)

For: `tools/loop_detector.py` (P6-alt) signals during stage 03/04. Detector runs
every turn; the **integrator** owns the response (spec 04).

## Signals (spec 15)

| Signal | Trigger | Result |
|---|---|---|
| state stagnation | same tree sha + same status for N ≥ 3 turns | warning |
| failure persistence | same failure signature N ≥ 2 turns | warning |
| action repetition | same tool + same args × 3 in a 6-turn window | warning |
| intent-action gap | strong metacognitive phrase followed by the same action (weak fillers "hmm/but/however" don't count) | warning; 2 in a row → halt |

Strong lexicon: "wait", "let me try differently", "this is getting complex",
"I think I see the issue", "let me simplify".

## Response

1. **warning** — integrator appends an `error` (or `thinking`) ledger event noting
   the signal, names the loop in the next STATUS, and CHANGES APPROACH before
   repeating the action: re-read the spec section, re-check inputs, or escalate.
   Repeating the same action after a warning is a second hit — treat as halt.
2. **halt** — STOP. Append the signal to the ledger, end the turn, notify the
   human with: the loop signature (which signal, how many turns), the last two
   actions, and ≥2 unblock options (fix the spec / change constraints / take over
   manually). The session does not continue until the human responds.
3. Root cause (research, WA-APS-001 Addition 2): loops usually come from goal
   ambiguity, error misclassification, or a syntax/validation error — check the
   verifier output FIRST before blaming the plan.
4. Manual equivalent (until P6-alt): stage 04 self-check asks the three questions
   — did the tree change? did the failure signature change? did the action change?
   Three identical answers = self-declared halt under this workflow.
