"""loop_detector.py — 4 signals, every turn (spec 15 Addition 2).

Stateless detector: feed it the recent session-log turns; it returns warnings or
halt. The INTEGRATOR owns the response (spec 04; handling-a-loop.md). Deterministic
testable — 10-fixture gate, precision >= 0.8 (P6-alt/CI).

AUTHORED P6-alt (2026-11-27); RUN when shell/CI exists.
"""
from __future__ import annotations

from dataclasses import dataclass

STAGNATION_N = 3
FAILURE_N = 2
REPETITION_N = 3
REPETITION_WINDOW = 6

STRONG_PHRASES = (
    "wait", "let me try differently", "this is getting complex",
    "i think i see the issue", "let me simplify",
)


@dataclass
class Turn:
    """One turn's observable footprint (from the session log)."""

    tree_sha: str | None = None
    status: str | None = None
    failure_signature: str | None = None
    tool: str | None = None
    tool_args: str | None = None
    text: str = ""


@dataclass
class Signal:
    kind: str      # warning | halt
    signal: str    # stagnation | failure_persistence | repetition | intent_gap
    detail: str


def _turns_same(a: Turn, b: Turn) -> bool:
    return (a.tree_sha, a.status) == (b.tree_sha, b.status)


def detect(turns: list[Turn]) -> list[Signal]:
    """Evaluate the recent window (oldest first). Returns signals in order."""
    signals: list[Signal] = []
    if len(turns) < 2:
        return signals

    # 1. state stagnation: same tree sha + status for N >= 3
    tail = turns[-STAGNATION_N:]
    if len(tail) == STAGNATION_N and all(_turns_same(t, tail[0]) for t in tail):
        signals.append(Signal("warning", "stagnation",
                              f"identical tree sha + status for {STAGNATION_N} turns"))

    # 2. failure persistence: same failure signature N >= 2
    fails = [t for t in turns[-2:] if t.failure_signature]
    if len(fails) == 2 and fails[0].failure_signature == fails[1].failure_signature:
        signals.append(Signal("warning", "failure_persistence",
                              f"same failure signature {FAILURE_N}x: {fails[-1].failure_signature}"))

    # 3. action repetition: same tool+args x3 in a 6-turn window
    window = turns[-REPETITION_WINDOW:]
    seen: dict[tuple[str, str], int] = {}
    for t in window:
        if t.tool:
            key = (t.tool, t.tool_args or "")
            seen[key] = seen.get(key, 0) + 1
    for (tool, args), count in seen.items():
        if count >= REPETITION_N:
            signals.append(Signal("warning", "repetition",
                                  f"{tool}({args[:40]}) x{count} in {REPETITION_WINDOW} turns"))
            break

    # 4. intent-action gap: strong phrase then same action; 2 in a row -> halt
    gaps = 0
    prev_same_action = False
    for prev, cur in zip(turns, turns[1:]):
        strong = any(p in prev.text.lower() for p in STRONG_PHRASES)
        same = (prev.tool, prev.tool_args) == (cur.tool, cur.tool_args) and prev.tool
        if strong and same:
            gaps += 1
            prev_same_action = True
        else:
            prev_same_action = False
    if gaps >= 1:
        kind = "halt" if gaps >= 2 or prev_same_action else "warning"
        signals.append(Signal(kind, "intent_gap",
                              f"metacognitive phrase followed by same action x{gaps}"))
    return signals


def worst(signals: list[Signal]) -> str:
    return "halt" if any(s.kind == "halt" for s in signals) else (
        "warning" if signals else "clear")


SCRIPT_RUNTIME_WARNING_S = 25.0


def detect_script(events: list[dict]) -> list[Signal]:
    """Script-loop surface (NEXT-001 Phase 4): one execute_script call replaces
    N tool calls, so the classic per-turn signals cannot see inside. Instead:
    runtime threshold, repeated identical errors, and no-progress repeats.
    Duration is read from the terminal events (run_script journals it after
    the child returns — the started event cannot know it yet)."""
    signals: list[Signal] = []
    started = [e for e in events if e.get("type") == "script_started"]
    completed = any(e.get("type") == "script_completed" for e in events)
    fails = [e for e in events if e.get("type") == "script_failed"]
    for ev in (started + fails):
        payload = ev.get("payload") or {}
        try:
            runtime = float(payload.get("duration_s", 0))
        except (TypeError, ValueError):
            runtime = 0.0
        if runtime >= SCRIPT_RUNTIME_WARNING_S:
            signals.append(Signal("warning", "stagnation",
                                  f"script runtime {runtime}s >= {SCRIPT_RUNTIME_WARNING_S}s"))
    reasons = [str(f.get("payload", {}).get("reason", "")) for f in fails]
    repeated = {r for r in reasons if r and reasons.count(r) >= 2}
    for reason in sorted(repeated)[:1]:
        signals.append(Signal("halt", "failure_persistence",
                              f"same script error repeated: {reason[:60]}"))
    if len(fails) >= 3 and not completed:
        signals.append(Signal("halt", "repetition",
                              f"{len(fails)} failed scripts with no completion"))
    return signals


def load_script_events(run_id: str, ledger_path) -> list[dict]:
    """A run's script lifecycle events from the ledger (best effort)."""
    import json
    from pathlib import Path

    events: list[dict] = []
    if not Path(ledger_path).is_file():
        return events
    for line in Path(ledger_path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("run_id") == run_id and event.get("type") in (
                "script_started", "script_completed", "script_failed"):
            events.append(event)
    return events


def persist_signal(run_id: str, events: list[dict], append) -> dict | None:
    """Journal a loop_signal for ``run_id`` when ``events`` trip detect_script.

    The caller supplies the ledger appender so the detector stays free of
    storage concerns; run_script wires this after each terminal event.
    Returns the appended event, or None when no signal fired.
    """
    signals = detect_script(events)
    if not signals:
        return None
    return append({"schema_version": 1, "run_id": run_id, "type": "loop_signal",
                   "payload": {"signals": [vars(s) for s in signals]}})
