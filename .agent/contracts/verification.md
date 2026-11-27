# Contract — verification

Never claim a check passed from memory (constitution rules 3 and 5).

- Report the exact command and exit code — or, when no shell exists, the exact file
  check performed and what it read (e.g., `file_info line_count`).
- Every claim of done/green carries: command or check, result, log path.
- A check not run is a check that failed.
- Stage 04 writes the evidence into the session summary (`logs/sessions/`) and the
  FINAL-REPORT.

Apex lineage: CI green on main is the only acceptance evidence once git/CI exist (P6);
until then the session log is the evidence surface.
