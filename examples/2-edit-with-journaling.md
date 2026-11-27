# Example 2 — edit with journaling (diff/append + diff log + rebuild)

A one-file change that exercises the edit protocol end to end.

```text
1. SCOPE-LOCK: modify README.md, add one line under '## The split'
2. Execute: targeted replace (unique anchor) via the edit tool
3. Journal IMMEDIATELY to .agent/logs/diff-log.jsonl:
   {"id":"<uuid4>","ts":"<ts>","agent":"taskmaster","session":"<s>",
    "seq":<next>,"path":"README.md","op":"modify",
    "before_sha":"<sha or uncomputed:offline>","after_sha":"<sha or uncomputed:offline>",
    "diff":"@@ -n,n +n,n @@\n-<old line>\n+<new line>\n","parent":"<prev id or null>",
    "meta":{"tool":"edit_file"}}
4. Verify: read the file back; confirm the line landed once (not twice)
5. Rebuild drill: python3 .agent/tools/rebuild.py --file README.md --seq <prev>
   --out /tmp/rebuilt.md  ->  diff shows only your new line missing
6. Integrator gate: evidence = command + output; lesson if any
```

Validates: edit protocol (spec 02), diff-log write-ahead discipline (spec 03),
rebuild-to-any-state (spec 15). Failure mode to watch: pre-computed fingerprints
(lesson L003) — measure, then journal.
