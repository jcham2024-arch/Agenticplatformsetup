"""verify.py — the full acceptance script (PLAN-2 §6 items 1–15).

Runs every gate that is runnable, records every AUTHORED-NOT-RUN one honestly.
Exit 0 = all runnable gates pass; exit 1 = any failure; never fabricate success
(constitution rules 3/5).

AUTHORED P6-alt (2026-11-27); RUN when shell/CI exists.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

AGENT = Path(__file__).resolve().parents[1]
ROOT = AGENT.parent
PY = sys.executable or "python3"


def _run(cmd: list[str], cwd: Path = ROOT) -> tuple[int, str]:
    try:
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=120)
        return proc.returncode, (proc.stdout + proc.stderr).strip()
    except FileNotFoundError as exc:
        return 127, f"not found: {exc}"
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def _static_checks() -> list[tuple[str, bool, str]]:
    results = []
    # 200-line cap (PLAN-2 acceptance 1)
    cap_ok, capped = True, []
    for p in sorted(AGENT.rglob("*")):
        if p.is_file() and p.suffix in (".md", ".json", ".jsonl", ".py", ".yaml", ".yml"):
            lines = p.read_text(encoding="utf-8").count("\n") + 1
            if lines > 200:
                cap_ok = False
                capped.append(f"{p.relative_to(ROOT)}: {lines} lines")
    results.append(("200-line cap", cap_ok, "; ".join(capped) or "all files <=200"))
    # JSON schema_version presence (acceptance 9)
    sv_ok, detail = True, []
    for p in sorted(AGENT.rglob("*.json")):
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            sv_ok = False
            detail.append(f"{p.relative_to(ROOT)}: parse {exc}")
            continue
        if isinstance(obj, dict) and "schema_version" not in obj:
            sv_ok = False
            detail.append(f"{p.relative_to(ROOT)}: missing schema_version")
    results.append(("JSON schema_version", sv_ok, "; ".join(detail) or "all present"))
    # no-paid-leakage (acceptance 15)
    leak_ok, leaks = True, []
    for p in sorted(AGENT.rglob("*.py")):
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            low = line.lower()
            if ("licensed" in low or "if enterprise" in low
                    or "apex." in low or "gemui." in low) and "#" not in line.split(low)[0]:
                leak_ok = False
                leaks.append(f"{p.relative_to(ROOT)}:{i}")
    results.append(("no-paid-leakage", leak_ok, "; ".join(leaks) or "clean"))
    # seed files present (acceptance 10 precondition)
    missing = [n for n in ("bootstrap.py", "core/constitution.md", "registry/agents.json",
                           "ledger/events.jsonl", "memory/episodic/index.json")
               if not (AGENT / n).is_file()]
    results.append(("seed files", not missing, "; ".join(missing) or "present"))
    return results


def _runnable_gates() -> list[tuple[str, bool, str]]:
    results = []
    for name, cmd in (
        ("gate 10: build_wiki --check", [PY, str(AGENT / "tools" / "build_wiki.py"), "--check"]),
        ("invariant 8: sidecars --check", [PY, str(AGENT / "tools" / "sidecars.py")]),
        ("gate 13: rebuild --from-events", [PY, str(AGENT / "tools" / "rebuild.py"), "--from-events"]),
        ("gate: bootstrap validation", [PY, str(AGENT / "bootstrap.py")]),
    ):
        rc, out = _run(cmd)
        results.append((name, rc == 0, out.splitlines()[-1] if out else "(no output)"))
    return results


def main() -> int:
    print("verify — acceptance script (PLAN-2 §6)")
    failed = 0
    for name, ok, detail in _static_checks() + _runnable_gates():
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}: {detail}")
        failed += 0 if ok else 1
    deferred = [
        "gate 11 routing distribution (needs router run over 50 fixtures)",
        "gate 12 loop precision >=0.8 (needs 10 fixture sessions)",
        "gate 13 full byte-identical rebuild x5 (rebuild.py structural replay only)",
        "upgrade/downgrade export fixtures (paid side)",
        "examples end-to-end",
    ]
    for d in deferred:
        print(f"[DEFERRED] {d}")
    print(f"{failed} failure(s)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
