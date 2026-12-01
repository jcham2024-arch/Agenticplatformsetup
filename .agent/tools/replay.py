"""wa replay (NEXT-001 Phase 6) — render ledger events for a run.

Append-only events.jsonl is the truth source; replay only reads it
(DeepSeek-Harness precedent: trajectory derives from the event stream).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

LEDGER = Path(__file__).resolve().parents[1] / "ledger" / "events.jsonl"


def load_events() -> list[dict[str, Any]]:
    """All ledger events in file order; [] when missing."""
    if not LEDGER.is_file():
        return []
    events: list[dict[str, Any]] = []
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return events


def _summary(ev: dict[str, Any]) -> str:
    """One-line summary per event type (80-char cap)."""
    kind = ev.get("type", "?")
    payload = ev.get("payload") or {}
    if kind in ("user_input", "route_decision", "thinking", "text"):
        text = payload.get("text") or payload.get("q") or json.dumps(payload)
        return str(text)[:80] + ("…" if len(str(text)) > 80 else "")
    if kind == "tool_call":
        return f"{payload.get('tool', '?')}({json.dumps(payload.get('args', {}))[:60]})"
    if kind == "tool_result":
        out = str(payload.get("stdout", "")).splitlines()
        first = out[0][:60] if out else ""
        return f"exit={payload.get('exit_code', payload.get('ok', '?'))} {first}"
    if kind == "error":
        return str(payload.get("msg", payload.get("error", "")))[:80]
    if kind == "script_generated":
        return f"[script, {len(json.dumps(payload))} chars] use --expand"
    if kind == "script_completed":
        return f"exit={payload.get('exit_code', '?')} {payload.get('duration_ms', '')}ms"
    return json.dumps(payload)[:80]


def render_event(ev: dict[str, Any], expand: bool = False) -> str:
    """One rendered block for ``ev`` (line + optional expanded payload)."""
    head = f"{ev.get('seq', 0):>4} {ev.get('ts', '?')} {ev.get('type', '?'):<16} {_summary(ev)}"
    if not expand:
        return head
    kind = ev.get("type", "?")
    if kind in ("thinking", "text", "script_generated"):
        body = json.dumps(ev.get("payload", {}), indent=2)
        return f"{head}\n    " + body.replace("\n", "\n    ")
    return head


def run_id_events(events: list[dict[str, Any]], run_id: str) -> list[dict[str, Any]]:
    """Events for ``run_id``, sorted by seq."""
    return sorted((e for e in events if e.get("run_id") == run_id),
                  key=lambda e: e.get("seq", 0))


def main() -> int:
    ap = argparse.ArgumentParser(description="replay a ledger run")
    ap.add_argument("run_id")
    ap.add_argument("--step", type=int, help="print only the event with this seq (JSON)")
    ap.add_argument("--json", action="store_true", help="JSONL output")
    ap.add_argument("--expand", action="store_true", help="full payload for text/script events")
    args = ap.parse_args()

    if not LEDGER.is_file():
        print(f"error: ledger missing: {LEDGER}", file=sys.stderr)
        return 2
    events = run_id_events(load_events(), args.run_id)
    if args.step is not None:
        for ev in events:
            if ev.get("seq") == args.step:
                print(json.dumps(ev, indent=2))
                return 0
        print(f"error: no event with seq {args.step}", file=sys.stderr)
        return 1
    for ev in events:
        if args.json:
            print(json.dumps(ev))
        else:
            print(render_event(ev, expand=args.expand))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
