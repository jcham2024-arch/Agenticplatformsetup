"""wa web (NEXT-001 Phase 7) — stdlib-only read-only Web UI over the ledger.

A projection of events.jsonl, not a new state store. http.server only.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

LEDGER = Path(__file__).resolve().parents[1] / "ledger" / "events.jsonl"
AGENT = Path(__file__).resolve().parents[1]
ROOT = AGENT.parent

_CSS = ("body{font-family:ui-monospace,monospace;margin:1rem;background:#111;"
        "color:#ddd}a{color:#8cf}table{border-collapse:collapse}td,th{border:1px "
        "solid #444;padding:.2rem .5rem}.seq{color:#888}.type{color:#fc6}"
        "details pre{background:#1c1c1c;padding:.5rem;overflow-x:auto}")


def load_events() -> list[dict[str, Any]]:
    """All ledger events; [] when missing."""
    if not LEDGER.is_file():
        return []
    out: list[dict[str, Any]] = []
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return out


def sessions(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """One row per run_id, newest first by max ts."""
    grouped: dict[str, dict[str, Any]] = {}
    for ev in events:
        rid = str(ev.get("run_id", "?"))
        row = grouped.setdefault(rid, {"run_id": rid, "count": 0, "last_ts": ""})
        row["count"] += 1
        row["last_ts"] = max(row["last_ts"], str(ev.get("ts", "")))
    return sorted(grouped.values(), key=lambda r: r["last_ts"], reverse=True)


def _page(title: str, body: str) -> str:
    return (f"<!doctype html><meta charset=utf-8><title>{html.escape(title)}</title>"
            f"<style>{_CSS}</style><h1>{html.escape(title)}</h1>{body}")


def page_index() -> str:
    """Session list."""
    rows = "".join(
        f"<tr><td><a href='/session/{html.escape(s['run_id'])}'>"
        f"{html.escape(s['run_id'])}</a></td><td>{s['count']}</td>"
        f"<td>{html.escape(s['last_ts'])}</td></tr>"
        for s in sessions(load_events()))
    body = f"<table><tr><th>run_id</th><th>events</th><th>last ts</th></tr>{rows}</table>"
    return _page("Sessions", body)


def _event_rows(events: list[dict[str, Any]]) -> str:
    rows: list[str] = []
    for ev in events:
        kind = html.escape(str(ev.get("type", "?")))
        payload = ev.get("payload") or {}
        detail = (f"<details><summary>{html.escape(json.dumps(payload)[:100])}</summary>"
                  f"<pre>{html.escape(json.dumps(payload, indent=2))}</pre></details>")
        rows.append(f"<div class='ev'><span class=seq>{html.escape(str(ev.get('seq', 0)))}</span> "
                    f"<span class=type>{kind}</span> {detail}</div>")
    return "\n".join(rows)


def page_session(run_id: str) -> str:
    """Transcript outline for one run."""
    events = [e for e in load_events() if e.get("run_id") == run_id]
    events.sort(key=lambda e: e.get("seq", 0))
    body = _event_rows(events) or "<p>no events</p>"
    body += (f"<p><a href='/session/{html.escape(run_id)}/raw'>raw JSONL</a> | "
             f"<a href='/route/{html.escape(run_id)}'>routes</a> | "
             f"<a href='/scripts/{html.escape(run_id)}'>scripts</a></p>")
    return _page(f"Session {run_id}", body)


def page_routes(run_id: str) -> str:
    """RouteDecision payloads for one run."""
    events = [e for e in load_events()
              if e.get("run_id") == run_id and e.get("type") == "route_decision"]
    return _page(f"Routes {run_id}", _event_rows(events))


def page_scripts(run_id: str) -> str:
    """PTC script events for one run."""
    kinds = ("script_generated", "script_started", "script_completed", "script_failed")
    events = [e for e in load_events()
              if e.get("run_id") == run_id and e.get("type") in kinds]
    return _page(f"Scripts {run_id}", _event_rows(events))


def page_memory() -> str:
    """Three memory tiers: file names only."""
    parts: list[str] = []
    for tier in ("working", "episodic", "semantic"):
        d = AGENT / "memory" / tier
        names = sorted(p.name for p in d.iterdir()) if d.is_dir() else []
        items = "".join(f"<li>{html.escape(n)}</li>" for n in names)
        parts.append(f"<h2>{tier}</h2><ul>{items}</ul>")
    return _page("Memory tiers", "\n".join(parts))


def page_wiki_index() -> str:
    """Wiki file index (files served under /wiki/<name>)."""
    d = ROOT / "wiki"
    names = sorted(p.name for p in d.iterdir()) if d.is_dir() else []
    items = "".join(f"<li><a href='/wiki/{html.escape(n)}'>{html.escape(n)}</a></li>"
                    for n in names)
    return _page("Wiki", f"<ul>{items}</ul>")


class Handler(BaseHTTPRequestHandler):
    """Read-only GET routes; everything else 404/405."""

    def _send(self, body: str, content_type: str = "text/html; charset=utf-8") -> None:
        data = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802 (http.server API)
        try:
            self._route_get()
        except Exception:  # a handler fault answers 500, not a dead socket
            import traceback
            traceback.print_exc(file=sys.stderr)
            self.send_error(500, "internal error")

    def _route_get(self) -> None:
        path = self.path.rstrip("/") or "/"
        if path == "/":
            self._send(page_index())
        elif path == "/memory":
            self._send(page_memory())
        elif path == "/wiki":
            self._send(page_wiki_index())
        elif path.startswith("/session/") and path.endswith("/raw"):
            rid = path[len("/session/"):-len("/raw")]
            lines = [json.dumps(e) for e in load_events() if e.get("run_id") == rid]
            self._send("\n".join(lines) + "\n", "text/plain; charset=utf-8")
        elif path.startswith("/session/"):
            self._send(page_session(path[len("/session/"):]))
        elif path.startswith("/route/"):
            self._send(page_routes(path[len("/route/"):]))
        elif path.startswith("/scripts/"):
            self._send(page_scripts(path[len("/scripts/"):]))
        elif path.startswith("/wiki/"):
            wiki_root = (ROOT / "wiki").resolve()
            target = (wiki_root / path[len("/wiki/"):]).resolve()
            if os.path.commonpath([str(target), str(wiki_root)]) != str(wiki_root) \
                    or not target.is_file():
                self.send_error(404)
                return
            ctype = "text/html; charset=utf-8" if target.suffix == ".html" else "text/plain; charset=utf-8"
            self._send(target.read_text(encoding="utf-8"), ctype)
        else:
            self.send_error(404)

    def log_message(self, fmt: str, *args: Any) -> None:  # silence stderr
        pass


def main() -> int:
    ap = argparse.ArgumentParser(description="stdlib-only read-only Web UI")
    ap.add_argument("--port", type=int, default=3080)
    ap.add_argument("--host", default="127.0.0.1")
    args = ap.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"web ui: http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
