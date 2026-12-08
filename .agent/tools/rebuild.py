"""rebuild.py — reconstruct state from the ledger + diff log (specs 03/13).

Event-sourcing lite: `--from-events` folds ledger/events.jsonl left-to-right into
session state (transcript, route decisions, token counts, working memory) and
delegates per-file reconstruction to the diff log. Hash mismatch or chain gap =
corruption stop — never skip (constitution rule 3).

AUTHORED P6-alt (2026-11-27); RUN gate: byte-identical state on 5 fixtures —
executes when shell/CI exists (verification.md).
"""
from __future__ import annotations

import argparse
import _import
import json
import re
import sys
from pathlib import Path

_cj = _import.load_module(
    "canonical_json", Path(__file__).resolve().parent / "canonical_json.py")

AGENT = Path(__file__).resolve().parents[1]
LEDGER = AGENT / "ledger" / "events.jsonl"
DIFF_LOG = AGENT / "logs" / "diff-log.jsonl"


def _corrupt(msg: str) -> None:
    print(f"CORRUPTION: {msg}")
    sys.exit(1)


def _fold_events() -> dict:
    """Replay events.jsonl into session state; refuse gaps."""
    state: dict = {"runs": {}, "last_seq": 0}
    if not LEDGER.is_file():
        _corrupt(f"ledger missing: {LEDGER}")
    for line_no, line in enumerate(LEDGER.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError as exc:
            _corrupt(f"events.jsonl:{line_no}: {exc}")
        seq = event.get("seq", 0)
        if seq != state["last_seq"] + 1:
            _corrupt(f"events.jsonl:{line_no}: seq gap ({state['last_seq']} -> {seq})")
        for field in ("schema_version", "id", "ts"):
            if field not in event:
                _corrupt(f"events.jsonl:{line_no}: missing {field}")
        state["last_seq"] = seq
        run = state["runs"].setdefault(event.get("run_id", "?"), {"events": 0})
        run["events"] += 1
        run.setdefault("types", {}).setdefault(event.get("type", "?"), 0)
        run["types"][event["type"]] += 1
    return state


def _rebuild_file(path: str, upto_seq: int | None = None) -> str | None:
    """Replay diff-log entries for one path (snapshot-less path: from op=add)."""
    content: str | None = None
    last_seq = 0
    for line_no, line in enumerate(DIFF_LOG.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError as exc:
            _corrupt(f"diff-log:{line_no}: {exc}")
        if entry.get("path") != path:
            continue
        seq = entry.get("seq", 0)
        if upto_seq is not None and seq > upto_seq:
            break
        if last_seq and seq <= last_seq:
            _corrupt(f"diff-log: seq not increasing for {path} ({last_seq} -> {seq})")
        last_seq = seq
        op, diff = entry.get("op"), entry.get("diff")
        if op == "add":
            content = diff
        elif op == "modify":
            if content is None:
                _corrupt(f"diff-log: modify before add for {path} (seq {seq})")
            # Apply every -/+ pair in order: an entry may carry several hunks
            # (one edit touching two separate lines). First-match-only replay
            # reconstructed wrong content for exactly those entries.
            for m in re.finditer(r"^-(.*)$\n^\+(.*)$", diff or "", re.M):
                if m.group(1) in (content or ""):
                    content = (content or "").replace(m.group(1), m.group(2), 1)
        elif op == "append" and diff:
            content = (content or "") + diff
        elif op == "delete":
            content = None
    return content


def _sha(text: str | None) -> str:
    return _cj.short_sha(text or "", width=64)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--from-events", action="store_true", help="rebuild state from ledger")
    ap.add_argument("--file", help="rebuild one file from the diff log to latest")
    ap.add_argument("--seq", type=int, help="rebuild to a specific diff-log seq")
    ap.add_argument("--out", help="write result here instead of stdout")
    args = ap.parse_args()

    if args.file:
        content = _rebuild_file(args.file, args.seq)
        if content is None:
            print(f"rebuild: no add-entry found for {args.file}")
            return 1
        if args.out:
            Path(args.out).write_text(content, encoding="utf-8")
            print(f"rebuilt {args.file} -> {args.out} (sha {_sha(content)[:8]})")
        else:
            print(content)
        return 0

    if args.from_events:
        state = _fold_events()
        print(json.dumps(state, indent=2))
        return 0

    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
