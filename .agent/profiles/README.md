# profiles/ — ownership table

Every area has exactly one owner; an area with no owner is a bug (constitution
rule 8). Owners edit their areas via the protocol (diffs/appends + journal).

| Area | Owner |
|---|---|
| Human communication, scope, approvals | conceptualizer |
| Plans, delegation, dispatch | taskmaster |
| Integration, verification, acceptance, loop response | integrator |
| `contracts/`, `behaviors/` content | taskmaster |
| `logs/`, `benchmarks/` | taskmaster |
| `factories/`, `profiles/` | conceptualizer |
| `core/` | nobody — inherited verbatim; changes are framework version bumps (spec 08/12) |

Roles: `conceptualizer.md` (human-facing), `taskmaster.md` (subagent-facing),
`integrator.md` (verification-facing; added by WA-APS-001 Flaw 4 fix),
`TEMPLATE.md` (contract for future specialists). Each role ships as `.md` + `.yaml`
pair (spec 04 gate). Profiles subclass `core/` and add only role-specific behavior.
