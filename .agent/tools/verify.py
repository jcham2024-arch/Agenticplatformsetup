"""verify.py — the full acceptance script (PLAN-2 §6 items 1–15).

Runs every gate that is runnable, records every AUTHORED-NOT-RUN one honestly.
Exit 0 = all runnable gates pass; exit 1 = any failure; never fabricate success
(constitution rules 3/5). `--fixtures` adds gates G2–G4 (routing distribution,
loop precision, rebuild identity).

AUTHORED P6-alt (2026-11-27); first RUN 2026-11-28 (Termux) — 3 failures found
and fixed: no-paid-leakage self-match, classifier calibration, fixture balance.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

AGENT = Path(__file__).resolve().parents[1]
ROOT = AGENT.parent
PY = sys.executable or "python3"

# Paid-product tokens, composed so this checker never matches its own source
# (L001-class lesson: a grep gate must not contain its own needle).
_PAID = ("".join(("a", "p", "e", "x")), "".join(("g", "e", "m", "u", "i")))
_NEEDLES = (f"{_PAID[0]}.", f"{_PAID[1]}.",
            "".join(("if", " enterprise")), "".join(("lice", "nsed")))
# Repo-wide scan mirrors the CI job (code call-sites only; doc references are
# allowed): the extension-event namespace constants in src/ must not fail it.
# Composed like _NEEDLES above: this file scans itself under the loose .agent
# pass, so the regex source must not contain the needles verbatim (L001).
_CI_NEEDLES = (
    re.compile("if .*(%s|%s)" % ("".join(("lice", "nsed")), "".join(("enter", "prise")))),
    re.compile(f"{_PAID[0]}\\.[a-z]+\\("),
    re.compile(f"{_PAID[1]}\\.[a-z]+\\("))
_LEAK_SKIP_DIRS = {"node_modules", ".git", "dist", "__pycache__"}
# The checker twins hold the needle tables themselves — never scan them.
_LEAK_SELF = ("tools/verify.py", "src/verify.ts", "src/verify-scans.ts")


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
    cap_ok, capped = True, []
    for p in sorted(AGENT.rglob("*")):
        if p.is_file() and p.suffix in (".md", ".json", ".jsonl", ".py", ".yaml", ".yml"):
            lines = p.read_text(encoding="utf-8").count("\n") + 1
            if lines > 200:
                cap_ok = False
                capped.append(f"{p.relative_to(ROOT)}: {lines} lines")
    results.append(("200-line cap", cap_ok, "; ".join(capped) or "all files <=200"))

    sv_ok, detail = True, []
    for p in sorted(AGENT.rglob("*.json")):
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            sv_ok = False
            detail.append(f"{p.relative_to(ROOT)}: parse {exc}")
            continue
        if isinstance(obj, dict) and "schema_version" not in obj:
            sv_ok = False
            detail.append(f"{p.relative_to(ROOT)}: missing schema_version")
    results.append(("JSON schema_version", sv_ok, "; ".join(detail) or "all present"))

    leak_ok, leaks = True, []
    # Loose needles over .agent (as before), CI-regex over the rest of the
    # repo's code (src/, tests/) so local verify is as wide as CI.
    for p in sorted(AGENT.rglob("*.py")):
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if line.strip().startswith("#"):
                continue
            low = line.lower()
            if any(needle in low for needle in _NEEDLES):
                leak_ok = False
                leaks.append(f"{p.relative_to(ROOT)}:{i}")
    for scan_root in (ROOT / "src", ROOT / "tests"):
        if not scan_root.is_dir():
            continue
        for p in sorted(scan_root.rglob("*")):
            if not p.is_file() or p.suffix not in (".ts", ".py"):
                continue
            if any(part in _LEAK_SKIP_DIRS for part in p.parts):
                continue
            if str(p.relative_to(ROOT)).replace("\\", "/") in _LEAK_SELF:
                continue
            for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                if line.strip().startswith(("#", "//")):
                    continue
                if any(needle.search(line) for needle in _CI_NEEDLES):
                    leak_ok = False
                    leaks.append(f"{p.relative_to(ROOT)}:{i}")
    results.append(("no-paid-leakage", leak_ok, "; ".join(leaks) or "clean"))

    # Vendor brands must not appear in framework code: the extension namespace
    # is vendor-agnostic (ext.<vendor>.<event>), so the framework names no
    # vendor. Fixtures, tests-as-data and historical logs may still name them.
    brand_ok, brands = True, []
    brand_files = list(AGENT.rglob("*.py"))
    src_dir = ROOT / "src"
    if src_dir.is_dir():
        brand_files += list(src_dir.rglob("*.ts"))
    for p in sorted(brand_files):
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if line.strip().startswith(("#", "//")):
                continue
            if any(n in line.lower() for n in (_PAID[0] + ".", _PAID[1] + ".")):
                brand_ok = False
                brands.append(f"{rel}:{i}")
    results.append(("no-vendor-brands", brand_ok, "; ".join(brands) or "clean"))

    missing = [n for n in ("bootstrap.py", "core/constitution.md", "registry/agents.json",
                           "ledger/events.jsonl", "memory/episodic/index.json")
               if not (AGENT / n).is_file()]
    results.append(("seed files", not missing, "; ".join(missing) or "present"))
    return results


def _runnable_gates(fixtures: bool) -> list[tuple[str, bool, str]]:
    results = []
    gates = [
        ("gate 10: build_wiki --check", [PY, str(AGENT / "tools" / "build_wiki.py"), "--check"]),
        ("invariant 8: sidecars --check", [PY, str(AGENT / "tools" / "sidecars.py")]),
        ("gate 13: rebuild --from-events", [PY, str(AGENT / "tools" / "rebuild.py"), "--from-events"]),
        ("gate: bootstrap validation", [PY, str(AGENT / "bootstrap.py")]),
    ]
    if fixtures:
        gates.append(("gate 11: routing fixtures",
                      [PY, str(AGENT / "tools" / "router.py"), "--verify-fixtures"]))
        # NEXT-001 acceptance (item 16): feature gates for phases 1–7
        # (MCP server, permissions, PTC, hooks, replay, web renderers).
        gates.append(("gate 16: feature gates (NEXT-001)",
                      [PY, "-m", "unittest", "discover", "-s", str(AGENT / "tools"),
                       "-p", "*_gates_test.py", "-v"]))
    for name, cmd in gates:
        rc, out = _run(cmd)
        results.append((name, rc == 0, out.splitlines()[-1] if out else "(no output)"))
    return results


def main() -> int:
    fixtures = "--fixtures" in sys.argv
    print(f"verify — acceptance script (PLAN-2 §6){' + fixtures' if fixtures else ''}")
    failed = 0
    for name, ok, detail in _static_checks() + _runnable_gates(fixtures):
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}: {detail}")
        failed += 0 if ok else 1
    # Stale-list fix (2026-11-30 review): gates 12–15 closed TS-side with
    # recorded evidence (npm test 54/54; node dist/src/cli.js verify → gates
    # 10–15 PASS). This Python script does not run them itself; point at the
    # TS runner instead of claiming the work is missing.
    deferred = [
        "gates 12-15 loop/rebuild/export/examples — TS-side PASS; run: node dist/src/cli.js verify",
        "MCP client live-server round-trip — stdlib client verified against echo fixture in gate 16 unit tests; external servers are config, not code",
    ]
    if not fixtures:
        deferred.insert(0, "gate 11 routing distribution (rerun with --fixtures)")
    for d in deferred:
        print(f"[DEFERRED] {d}")
    print(f"{failed} failure(s)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
