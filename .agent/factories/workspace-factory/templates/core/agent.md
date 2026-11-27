# agent.md — Agent Runtime for This Workspace

This folder (`.agent/`) is the agent runtime for the workspace at the parent root.
It holds ALL agent resources. Read order: this file → `constitution.md` → your
profile → the runbook for your task.

## Environment facts

<!-- ADAPT: replace this section per child workspace; everything else in core/ is
     inherited verbatim and must not be edited (spec 08 inheritance rules). -->

- Harness/platform: <ADAPT — e.g. AndroidHarness Android 17 API 37 arm64-v8a>
- Access mode: <ADAPT — app UID / normal access; shell availability>
- Interface: harness file tools; languages per project policy
  <ADAPT — default: TypeScript logic (verify runtime first), Python only under skills/>
- Network: offline-first; a step whose runtime is not verified present stops and asks.
- Workspace root = parent of `.agent/`. All paths in docs are relative to it.

## Directory map

| Path | Role |
|---|---|
| `core/` | Layer Supertype: this file, constitution, protocol. Inherited verbatim by profiles and child workspaces. |
| `registry/` | `agents.json` — the only agent registry. |
| `profiles/` | Role subclasses of core/. |
| `contracts/` | Segregated interfaces: edit-protocol, observation (+ more as adopted). |
| `behaviors/` | `stages/` (the loop) + `workflows/` (runbooks). |
| `logs/` | Append-only: diff-log.jsonl, journal, sessions. |
| `state/` | Regenerable: snapshots. Wipeable. |
| `runs/` | Durable per-task gate state (`gate.json` / `resume.json`). |
| `config/` | Composition root (added as the child adopts modules). |

## Stage loop

1. **navigate** — read constitution, profile, journal, index; state what you know.
2. **plan** — SCOPE-LOCK, plan, approvals. No execution before the lock.
3. **execute** — diffs/appends only; journal every mutation (`logs/diff-log.jsonl`).
4. **verify** — run checks, report exact evidence, write the session summary,
   append lessons/decisions to the journal.

Compact at stage boundaries: archive the log tail, load the summary — never the raw log.

## Rules that never bend

1. `core/` is inherited verbatim; overrides live in marked `> @override <reason>`
   sections elsewhere.
2. Edits to existing files are diffs or appends only; every mutation gets a
   diff-log entry (`contracts/edit-protocol.md`).
3. `logs/` is append-only; `state/` is regenerable — never hand-edited.
4. Secrets live in `.env` (gitignored); never in the tree.
5. Claims need evidence: the exact output or file path behind every "done".
