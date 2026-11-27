# Contract — error recovery

Every error path in framework code and runbooks defines:

1. **root cause hint** — the 1–2 most likely causes, checked in order;
2. **safe retry** — the one corrected retry that is allowed (and what input changes);
3. **stop condition** — when to stop retrying and escalate.

Example (edit protocol failure):

```
root cause hint: anchor drifted (whitespace/indentation) or file changed since last read
safe retry: re-read the file, rebuild the diff against current content, retry once
stop condition: second failure → stage 04 reports; rebuild from diff log if tree corrupted
```

This shape is mandatory in: runbooks (`behaviors/workflows/`), validator outputs, and
recovery columns of spec tables. An error message without next_actions is a bug.
