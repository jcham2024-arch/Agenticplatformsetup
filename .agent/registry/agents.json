# agent.md — Agent Runtime for This Workspace

This folder (`.agent/`) is the agent runtime for the workspace at the parent root.
It holds ALL agent resources. Read order: this file → `constitution.md` → your
profile → the runbook for your task.

## Environment facts

- Runs inside AndroidHarness (Android 17, API 37, arm64-v8a). Normal access =
  app UID with a Termux-derived Linux userspace. Shizuku/root usually unavailable;
  never invoke `su`/`sudo` and never route around permission failures.
- Primary interface: harness file tools (read/edit/patch/search). Phases P1–P5 of
  the build assume file-tools-only; shell arrives with P6.
- Languages (PLAN §11): TypeScript for framework logic (P6; node/tsc availability
  must be verified on device first — if absent, stop and ask, no silent fallback).
  Python allowed only under `skills/`. Everything else: markdown + JSON.
- Offline-first: no network, no pip, no PyPI in any documented path. A step whose
  runtime is not verified present stops and reports (constitution rules 3–4).
- Workspace root = parent of `.agent/`. All paths in docs are relative to it.

## Directory map

| Path | Role |
|---|---|
| `core/` | Layer Supertype: this file, constitution, protocol. Inherited verbatim by profiles and child workspaces. |
| `registry/` | `agents.json` + `models.json` — the only agent/model registries. |
| `profiles/` | Role subclasses of core/. |
| `contracts/` | Segregated interfaces: edit-protocol, observation, recovery, verification, context-budget. |
| `behaviors/` | `stages/` (the loop) + `workflows/` (runbooks). |
| `factories/` | `workspace-factory/` (child workspaces) + `role-factory/` (agent instances). |
| `src/` | TypeScript core (P6). Not built yet. |
| `skills/` | Local skill library. Python allowed here. |
| `state/` | Regenerable: snapshots, generated graph/manifest. Wipeable. |
| `runs/` | Durable per-task gate state (`gate.json` / `resume.json`). |
| `logs/` | Append-only: diff-log.jsonl, journal, sessions, builds, ci-runs, INCIDENTS. |
| `benchmarks/` | Metric definitions + `metrics.jsonl`. |
| `config/` | Composition root: `routing.json`, `FRAMEWORK.json`, `.env.example`, `local/`. |

## Stage loop

1. **navigate** — read constitution, profile, journal (`logs/journal.md`), CONTEXT.md
   index; state what you know before acting. Ask the context router (P6:
   `src/services/ContextRouter`; until then, load only the files your stage needs).
2. **plan** — lock scope (SCOPE-LOCK), produce the plan, collect approvals the gates
   require. No execution before the lock.
3. **execute** — make changes as diffs or appends; journal every mutation to
   `logs/diff-log.jsonl` (schema: specs/03) and work/errors to `logs/journal.md`.
4. **verify** — run the checks, report exact evidence (command + exit code/output or
   file path), write the session summary to `logs/sessions/`, append lessons and
   decisions to the journal.

Compact at stage boundaries: archive the stage's log tail to `logs/sessions/`, write
a summary, load the next stage's summary — never the raw log
(`contracts/context-budget.md`).

## Commands today vs P6

- Today (file tools only): read; edit via diffs/appends; journal by appending to
  `logs/`; rebuild a file by replaying `logs/diff-log.jsonl` (spec 03 procedure).
- P6 (needs shell + node): `src/cli/` — journal.ts, rebuild.ts, check-lines.ts,
  build-graph.ts, build-wiki.ts, framework-sync.ts, stamp.ts; gate watcher; hook
  enforcement of the edit protocol.

## Rules that never bend

1. `core/` is inherited verbatim; profiles and children never edit it — overrides
   live in marked `> @override <reason>` sections elsewhere (spec 12 layering).
2. Edits to existing files are diffs or appends only; every mutation gets a
   diff-log entry (`contracts/edit-protocol.md`).
3. `logs/` is append-only; `state/`, `runs/` cleanliness and `wiki/` are regenerable
   surfaces — never hand-edited (constitution rule 12).
4. Secrets live in `.agent/.env` (gitignored); never in the tree.
5. Claims need evidence: the exact output or file path behind every "done"
   (constitution rule 5).
