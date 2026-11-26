# Spec 02 — Edit protocol (diffs and appends only)

User scope rule: **all edits to existing files happen only as diffs or appends.**
This spec defines the formats, when each applies, failure modes, and recovery.

## Rules

1. **New files**: create freely (`op=add`), still journaled.
2. **Existing files — default: targeted replace.** Unique anchor replace
   (`old_string`/`new_string` semantics) or unified diff (`apply_patch`). Anchor must
   match exactly one location; ambiguous match = failed edit, expand context and retry.
3. **Existing files — appends** for journals, logs, changelogs, and any file designed
   as append-only. Never insert into or rewrite an append-only file.
4. **Whole-file rewrite** allowed only when the file is new OR under ~300 tokens, and
   only via a diff-log entry (`op=replace`). Rationale: anchor overhead exceeds content
   for tiny files; large rewrites risk truncation corruption (Aider evidence: whole-file
   applies always but cost scales with size and tail truncation is silent).
5. **No bash/sed/heredoc editing** of workspace files. Edits go through the harness file
   tools (`edit_file`, `multi_edit`, `apply_patch`), which enforce matching and report
   failure instead of corrupting.
6. **Every mutation gets a diff-log entry** (see [03-diff-log-and-rebuild.md](03-diff-log-and-rebuild.md))
   in the same change, appended to `.agent/logs/diff-log.jsonl`.

## Format guidance (evidence)

- Unique-anchor replace (search/replace) is the default: strongest on larger models;
  fails loudly on non-unique anchors (OpenHands `str_replace_editor`, Claude Code Edit).
- Unified diff is the alternative for multi-file or many-hunk changes; harness should
  apply hunks flexibly (ignore `@@` line numbers, tolerate indentation drift, split
  hunks) — Aider measured 9x fewer edit errors with flexible application.
- A lint/sanity check immediately after edit + re-view of the edited region is the
  SWE-agent lesson (range-edit + immediate feedback = 18.0% vs 10.3% SWE-bench Lite).

## Failure handling

| Failure | Response |
|---|---|
| Anchor not found | Re-read file; fix anchor (whitespace/indentation drift); retry once with expanded context. |
| Anchor matches multiple | Expand context until unique; never use replace-all blindly. |
| Patch hunk fails to apply | Re-read current file; rebuild the diff against current content; never re-run unchanged. |
| Edit tool unavailable/read-only workspace | Stop and report; never work around via shell, run-as, or another tool. |
| Post-edit sanity check fails | Revert via diff-log rebuild (03 §Rebuild), then re-apply corrected diff. |

## Enforcement

Markdown rules are advisory; enforcement lands at the tool boundary (P6 hooks/scripts
that verify each mutation produced a diff-log entry). Until then: stage 04 verify step
checks that every file touched this session has a journal entry.

## Metrics to collect (benchmarks/)

- apply success rate (successful edits / edit attempts)
- lazy-edit rate (edits that silently no-op)
- retries per successful edit
- token cost per edit operation
