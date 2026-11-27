# Stage 04 — verify

Goal: prove the work, log the session, bank the lessons.

Steps:

1. Run every check the plan named. Report exact evidence: command + exit code, or
   (file-tools mode) the exact check performed and what it read. A check not run is
   a check that failed.
2. Reconciliation check: every file touched this session has a diff-log entry.
3. Compact: write the session summary to `logs/sessions/YYYY-MM-DD-<slug>.md`.
4. Journal: append `lesson:` and `decision:` entries — one line each.
5. Send FINAL-REPORT with evidence (or write it to the session log in single-agent
   mode). Gate files for this task are removed only after FINAL-REPORT.

Outputs: session summary, journal updates, FINAL-REPORT.

Exit criteria: all checks green with evidence, diff-log complete, summary written.
Failures here go back to stage 03 under the same SCOPE-LOCK, or ESCALATION.
