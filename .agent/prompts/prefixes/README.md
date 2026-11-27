# prompts/prefixes/ — role prefixes

Short, invariant system prefixes per role — the always-loaded part of each prompt
(constitution + profile are loaded separately via the reading protocol; the prefix
carries only the role's non-negotiable framing).

| File | Role | Content |
|---|---|---|
| `conceptualizer.prefix.md` | conceptualizer | human-facing framing, scope-lock authority |
| `taskmaster.prefix.md` | taskmaster | execution framing, scope-lock obedience |
| `integrator.prefix.md` | integrator | verification framing, evidence-only gating |

Rules: each prefix ≤40 lines; no duplication of constitution rules (references
only); prefix content is part of the prompt graph via `content_ref`.
