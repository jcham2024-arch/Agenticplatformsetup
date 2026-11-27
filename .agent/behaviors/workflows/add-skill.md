# Workflow — add a skill

For: adding an entry to the local skill library (`skills/`).

1. Check `skills/index.md` first — duplicates forbidden (spec 01 invariant 2).
2. Write the skill file: purpose, when to use, steps, expected evidence. ≤200 lines.
   Python scripts allowed under `skills/`; framework logic stays TypeScript (PLAN §11).
3. Add one index line: name → path → one-line purpose → trigger words.
4. Journal: `decision:` entry — why this skill exists, what it replaces.
5. If the skill automates a repeated workflow, link it from the relevant runbook in
   `behaviors/workflows/` instead of duplicating the steps.

Risk-flagged skills (offensive/security-critical) require conceptualizer approval
before registration (Alpha rule, kept).
