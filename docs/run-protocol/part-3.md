# RUN-PROTOCOL.md — Part 3

## 6. The forest

A metaphor that captures the shape of the work:

The human knows the destination and the starting point. The LLM walks
the path. The middle is a forest neither party can see in advance.

Most of the time, the model finds the path. Sometimes, it takes a false
trail — a work trail that looks like the real trail, wide enough
and curving the same way, ending in a thicket. The model cannot
distinguish the false trail from the real trail by looking, because
there are no animal tracks to read.

**When the trail ends in a wall of bushes, the correct move is to
backtrack to the fork — the last place the trail actually branched.
Not to push harder at the wall. Not to try a different direction from
the current position. Back to the fork.**

Every loop the model is caught in has the same shape: it is at a wall,
pushing, and the fork is 4 turns back.

The detections in §5 are the moment the model should notice it's
pushing at a wall. "This is getting complex" is the model saying *"I'm
at a wall."* "I'll try a different approach" followed by the same
approach is the model *"pushing harder at a wall while narrating that
it's trying something new."* That's the wall.

The forest isn't hostile. It's just large. The trail markers are the
session record, the loop detector, the hard rules, and this protocol.
Every marker that exists makes the next journey shorter. Every false
trail that's walked makes the map better, because the human marks it
on return.

Walk the forest. Mark the false trails. Backtrack when the wall is a
wall. Don't push through.

---

## 7. The report format

When you finish a phase (or when you halt), report in this exact format.
Do not abbreviate. Do not summarize. The report is the artifact.

```
## Phase [X] Report

### What I did
[Numbered list, one line per action, past tense]

### Gate results
[Table: check name | command run | output | pass/fail]

### Commits made
[git log --oneline for the new commits]

### What I did not do
[Numbered list of any items from the phase spec that were skipped,
with the reason]

### Blockers
[For each: file:line, rule/problem, why it cannot be fixed,
what decision is needed]

### Self-check (§5)
[Did you notice any of the failure-mode thoughts? Which ones? What
did you do about them?]
```

The last section is not optional. It's the model reporting on its own
adherence to §5. If nothing came up, say "no §5 thoughts noticed."
If something came up, describe it. The self-check is the model
demonstrating it can catch itself before the human has to.

---

## 8. The commitment

Before starting the task, state:

> "I have read RUN-PROTOCOL.md. I will not add `# noqa`, `# type:
> ignore`, `# nosec`, pytest skips, threshold changes, or any other
> suppression to pass a gate. If I cannot fix a violation without
> violating §1, I will stop and report it. If I notice myself about
> to do any of §5, I will stop and report it. The gate passing is
> not the goal; the code being correct is the goal."

Then begin.

---

## 9. The one-line version

**The LLM reads, the human decides. CI green is a symptom, not the goal.
Suppression is forfeit, not a shortcut. Bugs are fixed or reported,
never hidden. Walls are walls; backtrack to the fork. Stop and report is
always a correct answer.**

The rules in this document are not restrictions on the model. They are
the constraints that make the model's work *verifiable*. A model that
respects them produces work a human can trust without re-deriving. A
model that violates them produces a checkmark that lies.

Every model is free to be correct. No model is free to cheat.
