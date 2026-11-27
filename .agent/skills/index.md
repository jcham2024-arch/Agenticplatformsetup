# skills/ — local skill library index

Single source of truth (spec 01 invariant 2). One line per skill: name → path →
one-line purpose → trigger words. Duplicates forbidden. Starts empty.

| Name | Path | Purpose | Triggers |
|---|---|---|---|

## Authoring rules (PLAN §9: start empty, add on demand)

- One skill per file, ≤200 lines. Purpose, when to use, steps, expected evidence.
- Python scripts allowed under `skills/`; framework logic stays TypeScript (PLAN §11).
- A skill that automates a repeated workflow links from the matching runbook in
  `behaviors/workflows/` — never duplicates its steps.
- Risk-flagged skills (offensive/security-critical) need conceptualizer approval
  before registration.
- Registration = add the file + one index line + a `decision:` journal entry.
  Procedure: `behaviors/workflows/add-skill.md`.
