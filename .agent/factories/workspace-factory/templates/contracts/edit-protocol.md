# Contract — edit protocol (diffs and appends only)

Binding rule (constitution rule 2): existing files change only as diffs or appends.

## Rules

1. **New files**: create freely (`op=add`), still journaled.
2. **Existing files — default: targeted replace.** Unique-anchor replace
   (`old_string`/`new_string`) or unified diff. The anchor must match exactly one
   location; an ambiguous match is a failed edit — expand context and retry.
3. **Appends** for journals, logs, changelogs, and any file marked append-only.
   Never insert into or rewrite an append-only file.
4. **Whole-file rewrite** only when the file is new OR under ~300 tokens, via a
   diff-log entry with `op=replace`.
5. **No shell/sed/heredoc editing** of workspace files. Edits go through the harness
   file tools, which enforce matching and report failure instead of corrupting.
6. **Every mutation gets a diff-log entry** in the same change, appended to
   `.agent/logs/diff-log.jsonl`.

## Failure handling

| Failure | Response |
|---|---|
| Anchor not found | Re-read the file; fix anchor (whitespace/indentation drift); retry once with expanded context. |
| Anchor matches multiple | Expand context until unique; never blind replace-all. |
| Patch hunk fails to apply | Re-read current content; rebuild the diff against it; never re-run unchanged. |
| Edit tool unavailable / read-only workspace | Stop and report; never work around via shell, run-as, or another tool. |
| Post-edit sanity check fails | Revert via diff-log rebuild, then re-apply the corrected diff. |

## Enforcement

Markdown rules are advisory; enforcement lands at the tool boundary (hooks when the
runtime supports them). Until then: the stage 04 verify step checks that every file
touched this session has a diff-log entry.
