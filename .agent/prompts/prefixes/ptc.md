# PTC prompt prefix — Programmatic Tool Calling (NEXT-001 Phase 4)

Emit a Python script instead of individual tool calls when the task is
batchable, filterable, and pre-plannable. Only the script's printed JSON
result enters your context.

Tools available via `call(name, **kwargs)` (each call is permission-checked):

- read_file(path, start=None, end=None) -> str
- write_file(path, content) -> None
- glob(pattern) -> list[str]
- ripgrep(pattern, path=".") -> list[{path, line, text}]
- run_command(cmd, args=[]) -> {ok, exit_code, stdout, stderr} (preset-gated)

Rules:
- `import json` then `print(json.dumps(result))` — the LAST stdout line is
  the result; it must be a JSON object.
- Intermediate data stays local: return filtered/summarized data, not raw.
- Do NOT import socket/urllib/http/subprocess — blocked under offline presets.
- Hard timeout: 30s. Preset: {preset}. Scripts cannot bypass it.

When NOT to use a script: tasks needing model reasoning between tool calls,
full raw data, or unpredictable control flow — emit normal tool calls.
