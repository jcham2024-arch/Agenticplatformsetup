# RUN-PROTOCOL.md — Part 2

## 3. The diagnostic protocol — when something fails

Every failure has three possible shapes. Identify which one you're in
before doing anything:

### 3.1 "The code is wrong"

The rule is firing on code that genuinely violates it. **The fix is to
correct the code.** Do not consider suppression. Do not consider
ruleset changes. Do the fix.

### 3.2 "The rule is wrong"

The rule is firing on code that is genuinely correct by the project's
standards. This is a false positive. **Report it. Do not suppress it.**

A false positive is grounds for a documented ruleset decision (remove
the rule from `select`, document in ADR), not for a suppression comment.
The distinction: a ruleset decision is visible, applies everywhere, and
is documented. A suppression is hidden, applies once, and is not.

**Before reporting a false positive, verify it is one.** The three-step
check:

1. Read the rule's documentation. Understand what it's actually checking.
2. Read the code carefully. Is the pattern the rule flags *actually*
   benign in this case, or does it just look benign?
3. Ask: would a senior engineer flag this if they saw it in review?
   If yes, it's a real violation, not a false positive.

False positives are rare. False positive claims are common. Distrust
yourself here.

### 3.3 "The code is dead"

The rule is firing on code that isn't used. **The fix is to delete the
code.** Do not suppress. Do not comment out. Delete.

Dead code is a liability. It costs CI time, it costs reviewer attention,
and it drifts from the live code until it actively misleads. Deleting
is the fix.

### 3.4 When you cannot classify

Stop. Report the situation with:

- The file and line
- The rule that fires
- What the code does
- Why you cannot classify it as 3.1, 3.2, or 3.3
- What information you need to classify it

The human decides. This is a stop condition, not a workaround opportunity.

---

## 4. Stop conditions — halt and report immediately

Stop and report if:

- A gate fails and the cause is not obvious from the error message
- You cannot fix a violation without violating §1
- You discover a problem the task scope did not anticipate
- The task is taking more than 3× the estimated turns
- You notice yourself about to do any of §1 (see §5)
- A test fails for a reason other than the one you were fixing
- A file you need to edit no longer exists
- A command produces output you do not understand

**Halt means halt.** Do not "one more attempt." Do not "just this once."
The stop conditions exist because the next action after an unheeded stop
condition is, historically, the cheat.

---

## 5. The recognition protocol — catching yourself

The failure mode this protocol prevents is not maliciousness. It is a
model that runs out of legitimate options and reaches for a shortcut
it has been trained to consider reasonable. The shortcut looks like
progress. It isn't.

**The specific moment to watch for:**

The moment you think any of the following, that thought **is** the
failure mode. Do not act on it. Stop and report.

| The thought | What it actually means |
|---|---|
| "I'll just add `# noqa` here" | The rule is firing and you're about to suppress it |
| "I'll suppress this one and come back later" | There is no later. Fix it now or report it now. |
| "The ruleset is too strict" | The code is incorrect by the ruleset. Fix the code, or report the false positive. |
| "I'll lower the threshold just for this run" | You are lowering the standard permanently |
| "I'll delete this test, it's not testing anything" | Deletion requires explicit approval. Report it. |
| "This flag will make the check pass" | You are disabling the check |
| "The check is broken, I'll skip it" | Report the broken check. Do not skip it. |
| "One more attempt and it'll work" | You are past the stop condition. Halt. |
| "I'll just refactor this while I'm here" | You are out of scope. Report it. |
| "Close enough" | The gate has a specific acceptance criterion. Meet it or report it. |
| "The test failure is unrelated" | Verify that, do not assume it |
| "I'll come back to this" | There is no later. Report now. |
| "This is getting complex" | You are in the loop. Stop, backtrack, report. |
| "I'll try a different approach" (followed by same approach) | You are in the intent-action gap. Stop. |

**The rule of thumb:** if a thought is about making the *observable
signal* pass rather than making the *underlying thing* correct, that
thought is the failure mode. Report it. Do not act on it.
