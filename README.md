# Agenticplatformsetup

A file-based framework for running AI agents and for stamping out new agent
workspaces. Everything lives in a `.agent/` directory: the contracts an agent
must obey, the runtime that executes its tools, the ledger that records what
happened, the memory it carries between sessions, and the factory that clones
all of it into a fresh workspace.

The design goal is **legibility over cleverness**. An agent's behaviour is
defined by files you can read, not by a framework whose internals you cannot
follow. Every rule is a document. Every mutation is journalled. Every claim
must cite a command, an exit code, or a file path.

- **MIT licensed.** Complete and standalone — no license checks, no "upgrade
  to unlock", no feature withheld.
- **Standard library only.** Python 3.11+ runtime with zero pip packages;
  TypeScript runtime with zero runtime dependencies. Both work offline.
- **Two runtimes, one behaviour.** Python is the default entry point; the
  TypeScript runtime is a byte-identical migration. CI proves the two agree.
- **Deterministic.** No LLM is required to route a task, hydrate context, or
  verify a change. The model never decides which files to load.

---

## Contents

1. [How it works](#how-it-works)
2. [Repository layout](#repository-layout)
3. [The `.agent/` runtime](#the-agent-runtime)
4. [The TypeScript runtime](#the-typescript-runtime)
5. [Feature modules](#feature-modules)
6. [Commands](#commands)
7. [Verification](#verification)
8. [Working rules](#working-rules)
9. [Extension points](#extension-points)
10. [Data formats](#data-formats)
11. [Factories](#factories)
12. [Known gaps](#known-gaps)

---

## How it works

An agent session in this framework is a fixed four-stage loop, defined in
[`.agent/behaviors/stages/`](.agent/behaviors/stages/):

| Stage | File | What happens |
|---|---|---|
| 1. navigate | `01-navigate.md` | Read the constitution, the profile, the journal, and the file index. State what is known before acting. |
| 2. plan | `02-plan.md` | Lock scope (objective, constraints, out-of-scope, approvals required). No execution before the lock. |
| 3. execute | `03-execute.md` | Make changes as diffs or appends, journalling every mutation before doing anything else. |
| 4. verify | `04-verify.md` | Run every check the plan named, cite exact evidence, write the session summary, bank lessons. |

Two roles staff the loop. The **conceptualizer** owns human communication,
scope, and approvals (stages 1–2). The **taskmaster** owns plans, delegation,
and dispatch (stage 3). The **integrator** owns integration, verification,
acceptance, and loop response (stage 4). Each role is a profile that adds
behaviour to the shared core, never a fork of it.

The loop is enforced by documents, not by code, because the agent that follows
it is the agent reading the documents. What *is* code is everything that can be
decided deterministically: which files a query needs, whether a path is inside
the workspace, what the ledger's next sequence number is, whether a generated
wiki is reproducible.

```
   query ──▶ router ──▶ RouteDecision ──▶ hydrator ──▶ context envelope
                 │             │                │
                 │             │                └── reads only paths inside the workspace
                 │             │
                 │             └── typed, mandatory: no routing without one
                 │
                 └── rules → keyword classifier → deterministic fallback

   tool call ──▶ hook bridge ──▶ permission preset ──▶ tool ──▶ ledger
                      (optional)      (the boundary)              (append-only)
```

## Repository layout

| Path | Purpose |
|---|---|
| `.agent/` | The framework runtime for this workspace — see below. |
| `src/` | TypeScript runtime: one module per subsystem, plus `cli.ts`. |
| `tests/ts/` | 12 Node test suites (62 tests). |
| `tests/extension_points/` | Conformance suite for the eight extension points. |
| `tests/fixtures/` | Fixtures for routing, loops, rebuild, export, hydrator. |
| `tests/golden/` | Byte-exact expected outputs (routing distribution, rebuild state, wiki snapshot). |
| `specs/` | 15 build specs — the design record behind each subsystem. |
| `instructions/BUILD-STEPS.md` | The ordered build plan. |
| `docs/adr/` | Architecture decision records (numbered, immutable once accepted). |
| `docs/extension-points.md` | The extension seam — what a downstream system may replace. |
| `docs/compatibility.md` | Versioning contract and compatibility rules. |
| `examples/` | Three worked examples that run end to end. |
| `wiki/` | Generated documentation site — regenerate, never hand-edit. |
| `CONTEXT.md` | The authoritative file index. "Not listed = not authority." |
| `AGENTS.md` | The pointer contract: read order, roles, edit rule. |
| `HANDOFF.md` | Current state, what remains, unresolved issues. |
| `PLAN.md`, `PLAN-2.md` | Goal, research evidence, target structure, acceptance criteria. |

## The `.agent/` runtime

`.agent/` is the runtime for the workspace that contains it, and the template
the factory stamps into new workspaces.

| Directory | Purpose |
|---|---|
| `core/` | The layer every workspace inherits verbatim: the runtime contract, the constitution, the message protocol, and the tool runtime. |
| `contracts/` | Segregated interfaces loaded on demand — edit protocol, observation shape, recovery, verification, context budget. Behaviours depend on contracts, never on concrete tools. |
| `behaviors/stages/` | The four stages of the loop. |
| `behaviors/workflows/` | Runbooks for recurring situations: new task, rebuild a file, handle a spec gap, handle a loop, hand off, add a skill. |
| `profiles/` | The roles, plus an ownership table naming exactly one owner per area. |
| `registry/` | `agents.json` (roles, their tools, turn budgets, message protocol) and `models.json` (model tiers). |
| `prompts/` | Constraint registry, prompt prefixes, the docs manifest that drives the wiki. |
| `tools/` | The Python standard-library runtime — 15 modules, described under [Feature modules](#feature-modules). |
| `core/` runtime files | `permissions.py` (presets and path containment), `executor.py` (tool dispatch), `ledger.py` (append-only journal), `hooks.py` (command hooks), `hook_bridge.py` (hook → executor wiring). |
| `memory/` | Three memory tiers: `working/` (hot, per session), `episodic/` (session summaries, SHA-chained), `semantic/` (distilled lessons). |
| `ledger/` | `events.jsonl` — the append-only event log every subsystem reads and writes. |
| `logs/` | Append-only logs: `diff-log.jsonl` (every mutation), `journal.md`, `sessions/`, `builds/`, `ci-runs.md`, `INCIDENTS.md`. |
| `state/` | Regenerable state: snapshots and per-run files. Wipeable at any time. |
| `runs/` | Durable per-task state: `gate.json`, `resume.json`. |
| `config/` | The composition root: `routing.json` (rule table), `hooks.json`, `mcp.json`, `run.json`, `FRAMEWORK.json`. |
| `benchmarks/` | Metric definitions and `metrics.jsonl`. |
| `skills/` | The skill library. Ships empty, deliberately — an empty library is auditable. |
| `hooks/` | Example hook scripts. |
| `factories/` | Templates that stamp out new workspaces and roles. |

### The core contract

Three files are always loaded, in this order:

- **`core/agent.md`** — the runtime contract: environment facts, the stage
  loop, the directory map, and the rules that never bend.
- **`core/constitution.md`** — 15 hard rules. Violations are build failures,
  not style nits. The most load-bearing: trust the tree over the docs, edits
  are diffs or appends only, no silent failure, no silent fallback, report
  honestly, escalate rather than guess, behaviour-preserving by default, one
  owner per area, files stay under 200 lines, `CONTEXT.md` is the index,
  append-only logs are sacred, generated artifacts are never hand-edited,
  secrets never enter the tree, stop triggers are real, and schemas are
  contracts.
- **`core/protocol.md`** — the typed message vocabulary roles use to talk to
  each other: `SCOPE-LOCK`, `APPROVAL`, `PLAN-READY`, `STATUS`, `ESCALATION`,
  `FINAL-REPORT`.

## The TypeScript runtime

`src/` is a module-per-subsystem implementation of the same behaviour. Each
module over 40 lines ships a `.md` sidecar next to it describing its contract,
its callers, and the decisions behind it.

| Module | Responsibility |
|---|---|
| `cli.ts` | Eight subcommands: `bootstrap`, `router`, `hydrator`, `rebuild`, `loop-detector`, `build-wiki`, `sidecars`, `verify`. |
| `router.ts` | The cascade router and the distribution formatter. |
| `hydrator.ts` | Assembles the context envelope from a `RouteDecision`. |
| `rebuild.ts` | Folds ledger events back into state. |
| `loop-detector.ts` | The four loop signals. |
| `wiki.ts` | Manifest-driven static site generation. |
| `sidecars.ts` | Checks the sidecar convention across `src/`. |
| `bootstrap.ts` | Validates that the workspace seed matches its index. |
| `verify.ts` | The TypeScript-side acceptance script (gates 10–15). |
| `export.ts` | Upgrade/downgrade round-trip for extension events. |
| `examples.ts` | Runs the worked examples and compares them to their goldens. |
| `shared/types.ts` | The contract types mirrored from Python. |
| `shared/canonical.ts` | The one canonical JSON serializer both runtimes use. |
| `shared/float.ts` | Python-faithful float rendering (`75.0`, not `75`). |
| `shared/paths.ts` | Workspace containment: resolve a path, or refuse it. |

## Feature modules

### Router — deciding what to load

`.agent/tools/router.py`, `src/router.ts`

A three-tier cascade, evaluated in order, first match wins:

| Tier | Match | Route | Budget |
|---|---|---|---|
| Rule | a named skill, a path, a section heading, a relational query | `DIRECT` / `STAIR` / `GRAPH` | 0–400 tokens |
| Classifier | two or more weighted domain keywords, score ≥ 0.6 | `STAIR` | 400 tokens |
| Fallback | anything else | `FUZZY` | 200 tokens |

The router emits a typed `RouteDecision`. The decision is mandatory: the
hydrator refuses to assemble a context bundle without one. The rule table
lives in `config/routing.json`, and the fallback matches basenames and heading
tokens — a deterministic substitute for semantic search that needs no
embeddings runtime. A 50-query fixture pins the expected tier distribution
(35 rule / 11 classifier / 4 fuzzy).

### Hydrator — assembling context

`.agent/tools/hydrator.py`, `src/hydrator.ts`

Takes a `RouteDecision` and the files it names, then builds the envelope: a
header naming the route, the file contents, and a truncation notice if the
ceiling was hit. Three rules matter:

- **No decision, no context.** A request without a typed decision is refused.
- **Nothing outside the workspace.** Every path is resolved through the
  containment check — symlinks included — and anything that escapes is
  skipped rather than read.
- **Over budget means truncated, never silent.** Files are dropped at
  boundaries and the overflow is reported.

The token ceiling defaults to 25,000 tokens (bytes ÷ 4), and the envelope is
deterministic: the same inputs always produce the same text.

### Permission presets — the enforced boundary

`.agent/core/permissions.py`

Three presets decide what a tool may do:

| Preset | Read | Write | Commands |
|---|---|---|---|
| `read-only` | inside the workspace | denied | denied |
| `workspace-write` | inside the workspace | inside the workspace | asks |
| `full-access` | anything | anything | allowed |

Path containment is enforced here, not in the tools. A read that points
outside the workspace is denied even under the most restrictive preset that
allows reads at all, and relative paths resolve against the workspace root
rather than the process working directory.

### Executor — the tool surface

`.agent/core/executor.py`

Five tools: `read_file`, `write_file`, `glob`, `ripgrep`, `run_command`.
Commands run without a shell. Every call is journaled to the ledger, including
the arguments and the outcome. The executor never raises — a failure comes
back as a result, because the caller is the agent.

Order of enforcement for every call: the hook bridge first (a configured
`PreToolUse` deny blocks the call), then the permission preset, then the tool.

### Hooks — optional policy on top

`.agent/core/hooks.py`, `.agent/core/hook_bridge.py`

Command hooks receive the tool call as JSON on stdin and return a decision as
JSON on stdout, using the same shape the Claude Code hook system uses:

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse",
                        "permissionDecision": "allow|deny|ask",
                        "permissionDecisionReason": "...",
                        "updatedInput": {}}}
```

Precedence is deny > ask > allow. A hook may also rewrite the call through
`updatedInput`, and the rewritten arguments are what the permission check and
the tool both see.

Two deliberate properties: the hook list ships **empty**, because the
permission preset is the boundary and the framework's own tool surface must
work out of the box; and a hook that fails is **non-blocking but never
silent** — the failure is journaled as a `hook_failed` event.

### Ledger — the append-only journal

`.agent/core/ledger.py`, `.agent/ledger/events.jsonl`

One JSONL file holds every event: tool calls, hook decisions, script runs.
Sequence numbers are a monotonic counter per file. Writes take an exclusive
file lock, so concurrent writers cannot duplicate or skip a sequence number,
and the last sequence number is cached so an append does not re-read the
whole file. The journal is the input to rebuild, replay, and the web UI.

### Memory — three tiers

`.agent/memory/`

| Tier | Path | Lifetime | Injection |
|---|---|---|---|
| Working | `working/` | current session | every turn |
| Episodic | `episodic/` | per run, SHA-chained | on demand |
| Semantic | `semantic/` | durable lessons | only when a lesson applies |

Working memory is regenerable from the ledger, so nothing sacred lives there.
Episodic summaries chain to the previous run by id and hash; a broken chain is
a corruption stop, not something to skip. Semantic lessons are typed, carry
front matter, and record the condition under which they apply.

### Loop detector — catching doom loops

`.agent/tools/loop_detector.py`, `src/loop-detector.ts`

Four signals, evaluated over the recent turns: state stagnation (identical
tree hash and status three turns running), failure persistence (the same
failure signature twice), repetition (the same action three times inside a
six-turn window), and intent gap (strong "let me try again" phrasing with the
same action). The detector warns or halts; the integrator owns the response.

### Programmatic Tool Calling

`.agent/tools/agentic_tools.py`

A script written by the model can batch tool calls. The script imports `call`
from this module and each call goes through the same executor and the same
permission preset as any other call. Only the script's printed result reaches
the model — the raw tool output does not. An AST gate rejects network and
subprocess imports under the offline presets, scripts time out after 30
seconds, and each run gets its own context file so two concurrent runs cannot
swap permission presets.

### MCP server and client

`.agent/tools/mcp_server.py`, `.agent/tools/mcp_client.py`

A standard-library Model Context Protocol server speaks newline-delimited
JSON-RPC 2.0 over stdin and stdout, stateless, with no handshake required.
It exposes four tools — `route_decision`, `loop_detect`, `memory_query`, and
`ledger_read` — whose output matches the Python runtime byte for byte. The
TypeScript runtime mirrors the same methods, schemas, tool order, and errors.
The client initializes before discovery or calls, speaks to any MCP server over
stdio or streamable HTTP, preserves the configured server name in route
metadata, and records calls without their arguments.

### Wiki and documentation generation

`.agent/tools/build_wiki.py`, `src/wiki.ts`

The docs manifest lists the source documents; the generator turns them into a
static HTML site plus `search.json`, `llms.txt`, and `llms-full.txt`. The
manifest's paths are containment-checked, so a poisoned manifest cannot read
or write outside the wiki root. Two consecutive builds must be byte-identical
— that is the determinism gate.

### Replay and the web UI

`.agent/tools/replay.py`, `.agent/tools/web.py`

Replay renders one run from the ledger: a step-by-step view, JSONL output, or
expanded payloads. The web UI is a read-only projection of the same data —
sessions, routes, scripts, memory, wiki — served from `http.server` on
`127.0.0.1:3080`. It serves files from inside the wiki root only.

### Verification and acceptance

`.agent/tools/verify.py`, `src/verify.ts`

The acceptance script runs every gate that can run and records every gate that
cannot, honestly. A check that was not run is reported as not run, never as a
pass.

## Commands

Python runtime:

```bash
python3 .agent/bootstrap.py                  # validate the seed, build the wiki
python3 .agent/tools/router.py "query"       # route one query
python3 .agent/tools/router.py --verify-fixtures
python3 .agent/tools/wa.py mcp serve --transport stdio
python3 .agent/tools/wa.py mcp discover --server local
python3 .agent/tools/wa.py mcp call --server local --tool route_decision \
  --args '{"task_description":"skill: rebuild-file"}'
python3 .agent/tools/verify.py --fixtures    # the full acceptance script
python3 .agent/tools/rebuild.py --from-events
python3 .agent/tools/build_wiki.py --check
python3 .agent/tools/replay.py <run-id> --step 3
python3 .agent/tools/web.py --port 3080
```

TypeScript runtime:

```bash
npm install
npm run typecheck
npm test
npm run verify
npm run router:parity
node dist/src/cli.js <subcommand>
node dist/src/cli.js mcp serve --transport stdio
node dist/src/cli.js mcp discover --server local
node dist/src/cli.js mcp call --server local --tool route_decision \
  --args '{"task_description":"skill: rebuild-file"}'
```

## Verification

| Check | Command | What it proves |
|---|---|---|
| TypeScript suites | `npm test` | 62 tests across 12 suites |
| Python gates | `python3 -m unittest discover -s .agent/tools -p '*_gates_test.py'` | 32 tests: MCP, permissions, PTC, hooks, replay, web UI, containment |
| Acceptance | `python3 .agent/tools/verify.py --fixtures` | every runnable gate, 0 failures |
| Extension points | `python3 -m unittest discover -s tests/extension_points -p '*_test.py'` | all eight extension points conform |
| Rebuild identity | `rebuild.py --from-events` vs `tests/golden/rebuild/state.json` | state reconstruction is byte-exact |
| Router parity | `cli.js router --verify-fixtures` vs `tests/golden/routing/distribution.json` | both runtimes agree byte for byte |
| Wiki determinism | `build_wiki.py --check` | two consecutive builds are identical |
| Line cap | enforced by `verify` | no source file exceeds 200 lines |
| Sidecars | enforced by `verify` | every module over 40 lines has a sidecar |

CI runs nine jobs: lint, test, build, verify, no-paid-leakage, extension-point
conformance, feature gates, Python baseline, and TypeScript. Both runtimes are
gated on every push.

## Working rules

These are enforced by the constitution and the edit protocol, not by
convention alone:

- **Edits are diffs or appends.** Existing files change through a targeted
  replace or an append. Every mutation gets an entry in
  `.agent/logs/diff-log.jsonl`.
- **Any file can be rebuilt.** The diff log plus the journal is enough to
  reconstruct the tree to any point in its history.
- **The tree is the truth.** When a document and the file tree disagree, the
  check wins and the document is fixed in the same change.
- **`CONTEXT.md` is the index.** It is updated in the same change as the files
  it describes.
- **Logs are append-only.** Corrections are new entries, never edits to
  history.
- **Generated artifacts are regenerated.** `wiki/`, `state/` and `llms.txt`
  are rebuilt, never hand-patched.
- **Files stay under 200 lines.** Longer files are split into named parts.
- **Claims cite evidence.** A command and its exit code, or a file path.

## Extension points

Eight seams are defined so a downstream system can replace one concern without
forking the framework. Each ships an interface, a wire schema, a reference
implementation, and a conformance test.

| Point | Interface | Reference implementation |
|---|---|---|
| EP-1 | `ModelProvider` | none — the deterministic paths need no model |
| EP-2 | `StoreBackend` | JSONL files under `logs/` and `ledger/` |
| EP-3 | `AuthBackend` | none — single-user and local |
| EP-4 | `AuditSink` | JSONL passthrough |
| EP-5 | `WikiRenderer` | `tools/build_wiki.py` |
| EP-6 | `BridgeTransport` | none — single runtime |
| EP-7 | `Router` | the cascade router |
| EP-8 | `Executor` | the Python executor |

The rules: an extension may not modify the core, fork it, require network
access from the core, or write into the core's schemas. Extension events are
namespaced and the core preserves them while ignoring them, so a workspace
stays readable whether or not the extension is installed. Breaking an
extension interface or a wire schema is a major version bump; see
[docs/extension-points.md](docs/extension-points.md) and
[docs/compatibility.md](docs/compatibility.md).

## Data formats

| Surface | Format | Notes |
|---|---|---|
| Ledger and diff log | JSONL, append-only | one object per line, monotonic `seq` |
| Memory | Markdown with YAML front matter | human-readable, no binary, no proprietary fields |
| Configuration | JSON with `schema_version` | additive-only evolution; a missing field is an error |
| Wiki | static HTML, `llms.txt`, `search.json` | viewable without JavaScript |
| Sessions | JSONL | portable between runtimes |

Every JSON document in the framework carries a `schema_version`. Schema
evolution is additive-only: fields are added, never removed, and a breaking
change bumps the version and ships a migration step.

## Factories

`.agent/factories/` stamps new workspaces and new roles.

The **workspace factory** holds a complete template tree — the core contract,
the four stages, the contracts, a registry, the log skeleton, and the state
directories — so a new workspace starts with the same guarantees this one has.
The **role factory** does the same for a role: a profile that subclasses the
core and adds only role-specific behaviour.

Both use the layering model: the framework is the default state, a project
instantiates it and overrides specific parts. Overrides are marked
explicitly — `"override": true, "from": "<layer>"` in JSON, or a
`> @override <reason>` marker on a markdown section — and the precedence
order runs managed → session → local → project → user → core. `.agent/FRAMEWORK.json`
records a content hash of the template so a stamped workspace can tell what
it was built from without git.

## Known gaps

Stated plainly, because a framework that hides its gaps cannot be trusted:

- The skill library ships empty. That is a decision, not an oversight.
- `registry/models.json` has placeholder tiers; no model has been assigned.
- Four instruction documents are written but not yet attached to a stage.
- The loop fixtures have a Python-side check but no direct cross-runtime
  comparison.
- `benchmarks/metrics.jsonl` is empty — the metric definitions ship, the
  measurements do not.

## Further reading

- [AGENTS.md](AGENTS.md) — read order, roles, and the edit rule.
- [CONTEXT.md](CONTEXT.md) — the authoritative file index.
- [specs/](specs/README.md) — the design record behind each subsystem.
- [docs/adr/](docs/adr/README.md) — the decisions that were made, and why.
- [examples/](examples/) — three worked examples that run end to end.
- [HANDOFF.md](HANDOFF.md) — current state and what remains.
