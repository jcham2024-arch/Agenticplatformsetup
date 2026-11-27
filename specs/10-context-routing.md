# Spec 10 — Context routing (DAG router, token-lean)

Port of WorkspaceAlpha's retrieval DAG, cut to what earns its cost. Sources:
`.context/routing.rules.json`, `prompt-graph.yaml`, `src/workspacealpha/retrieval/`
(router.py, context_budget.py), cognitive modes. Full extraction in session logs.

## Rule table (first match wins, no LLM, deterministic)

Lives in `config/routing.json` (composition root). Rules evaluated in order:

| # | Rule | Match condition | Route | Budget |
|---|---|---|---|---|
| 1 | known-skill | query invokes a skill by name | DIRECT | 0 |
| 2 | named-anchor | query mentions a path | STAIR | ≤400 |
| 3 | section-heading | query mentions a doc heading | STAIR | ≤400 |
| 4 | relational | query has ≥2 entities + asks relationship | GRAPH | ≤400 |
| — | fallback | anything else | FUZZY | ≤200 |

Cut from Alpha (with reasons): PATTERN route (its `gpm_top1_score_gte` gate was silently
assumed true at route time — broken rule), DAG planner (`max_nodes 8, parallel 4` —
over-engineered for this scale), LLM classifier + evidence trails + bounded re-route
portfolio (rag→graph→dag). Cut also (research pass 3): VECTOR — needs an embeddings
runtime, offline-forbidden; Anthropic's evidence is that just-in-time retrieval (paths,
grep, exact anchors) beats precomputed indexes for code agents. Three routes + a
deterministic FUZZY fallback cover the real cases.

## Protocol budgets

- DIRECT: 0 — load the named file, nothing else.
- STAIR: ≤400 tokens — graph ToC, then one leaf section (Alpha model: single leaf
  prediction, not whole docs).
- GRAPH: ≤400 tokens — relational traversal, `max_hops 3`, edges weight ≥0.5.
- FUZZY: ≤200 tokens — deterministic fallback: substring match on basename + heading
  tokens over manifest entries (offline substitute for semantic search, zero runtime).
  Ships with one self-check (known query → expected file); an untested branch is
  unfinished logic.

## Cascade middle tier (added by WA-APS-001 Addition 1)

The 2-tier table above gains a deterministic middle tier — a keyword-weighted
scoring function in `tools/router.py` (NOT an LLM): tier 1 rules (confidence 1.0)
→ tier 2 classifier (confidence = weighted score) → tier 3 FUZZY only when
confidence < 0.6, logging a `router_ambiguous` ledger event with the query and the
chosen fallback. Every route emits a typed `RouteDecision` (invariant 3).

Gate: 50 fixtures in `tests/fixtures/routing/` — rules ≥60%, classifier ≥30% of
the remainder, FUZZY <10%. Executed at P4′/CI (authored-then-run per
verification.md).

## Node model (state/, generated)

`state/graph.json` + `state/manifest.json` are generated from the CONTEXT.md-indexed
markdown (stage-01 build step, P6 `src/cli/build-graph.ts`; until then, manual):
section-level nodes `id="{file}::{slug(heading)}"`, fields `content_ref`, `byte_range`,
`bytes`, `est_tokens` (bytes÷4), `sha256`. Never hand-edited (constitution rule 12);
regenerable. Guardrail: the build warns when manifest exceeds ~1 MB — Alpha's hit
5.9 MB; if we approach that, the node granularity is wrong, fix the source docs.

## Schemas (constant, versioned)

All JSON state/config carries `schema_version` — additive-only evolution: add optional
fields, never rename or remove; unknown fields ignored; missing required fields are
errors, never silently defaulted; breaking change = version bump + a step in
`core/migrations/`; downgrades refused.

```json
routing.json:
{"schema_version":1,
 "routes":[{"when":"skill","route":"DIRECT","tokens":0},
           {"when":"path|heading","route":"STAIR","tokens":400},
           {"when":"relational","route":"GRAPH","tokens":400},
           {"when":"fallback","route":"FUZZY","tokens":200}],
 "default":"FUZZY","ceiling_tokens":25000}

state/graph.json:
{"schema_version":1,"sections":[{"id","file","heading","bundle",
 "edges":[{"to","type"}]}]}

state/manifest.json:
{"schema_version":1,"bundles":[{"id","path","bytes","tokens","ceiling"}],
 "generated_at"}
```

## Token budget enforcement (fixing Alpha's gap)

Alpha only enforced budgets as an offline CI gate — queries could still balloon.
Ours enforces at load time (P6 `src/services/ContextRouter`): every assembled context
bundle is summed (bytes÷4) and checked against the active ceiling before it is handed
to the agent; over-budget = the bundle is truncated at slice boundaries and the
overflow is reported with next_actions (observation contract). Per-tool-result cap:
truncate the tail, keep head + last lines, emit a truncation notice — never silently
drop. Default ceiling: 25,000 tokens; per-role override allowed in config/routing.json.
Manual equivalent until P6: stage 01 states the files loaded and their sizes.

## Where it sits (OOP)

`config/` owns the rule table and modes (composition root). `behaviors/stages/01`
asks the router for a context bundle; the router reads `state/` (generated) and the
tree; `src/services/ContextRouter` is the only code that assembles context — behaviors
never load files ad hoc (dependency inversion, spec 01 invariant 5).
