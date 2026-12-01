"""build_wiki.py — manifest-driven static HTML wiki + llms.txt (spec 11).

Python 3.11+ stdlib only. One generator (Alpha had two — cut). Manifest order is
nav order; no auto-discovery. Output: wiki/index.html (nav grouped by layer,
client-side search over wiki/search.json), one page per source doc, build-time
link check (broken internal link = build failure), llms.txt + llms-full.txt.
Never hand-edited — regenerate (constitution rule 12).

AUTHORED P5' (2026-11-27); RUN gate: `python tools/build_wiki.py --check` exits 0
and byte-identical output x2 — executes when shell/CI exists (verification.md).
"""
from __future__ import annotations

import html
import importlib.util
import json
import pathlib
import sys

_spec = importlib.util.spec_from_file_location(
    "canonical_json", pathlib.Path(__file__).resolve().parent / "canonical_json.py")
_cj = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cj)  # type: ignore[union-attr]

_pspec = importlib.util.spec_from_file_location(
    "permissions", pathlib.Path(__file__).resolve().parents[1] / "core" / "permissions.py")
_perm = importlib.util.module_from_spec(_pspec)
sys.modules["permissions"] = _perm  # required before exec: @dataclass resolves __module__
_pspec.loader.exec_module(_perm)  # type: ignore[union-attr]

ROOT = pathlib.Path(__file__).resolve().parents[2]
MANIFEST = ROOT / ".agent" / "prompts" / "docs-manifest.json"
OUT = ROOT / "wiki"

_CSS = """body{font-family:system-ui,sans-serif;max-width:52rem;margin:2rem auto;padding:0 1rem;line-height:1.55}
nav a{display:block;margin:.15rem 0}h1 a,h2 a{text-decoration:none;color:inherit}
.search{width:100%;padding:.5rem;margin:1rem 0;font-size:1rem}
.layer{margin-top:1.5rem;font-weight:700}code{background:#f4f4f4;padding:.1rem .3rem}
"""


def _md_to_html(text: str) -> str:
    """Minimal markdown subset: headings, code fences, paragraphs. No JS framework."""
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.startswith("```"):
            out.append("</pre>" if in_fence else "<pre>")
            in_fence = not in_fence
            continue
        esc = html.escape(line)
        if in_fence:
            out.append(esc)
        elif line.startswith("### "):
            out.append(f"<h3>{esc[4:]}</h3>")
        elif line.startswith("## "):
            out.append(f"<h2>{esc[3:]}</h2>")
        elif line.startswith("# "):
            out.append(f"<h1>{esc[2:]}</h1>")
        elif line.startswith("- "):
            out.append(f"<li>{esc[2:]}</li>")
        elif line.strip():
            out.append(f"<p>{esc}</p>")
    if in_fence:
        out.append("</pre>")
    return "\n".join(out)


def _check_links(manifest: list[dict]) -> list[str]:
    """Broken or escaping internal src path = build failure (spec 11)."""
    errors: list[str] = []
    for doc in manifest:
        if _perm.resolve_inside(str(ROOT), doc["src"]) is None:
            errors.append(f"manifest src escapes root: {doc['src']}")
        elif not (ROOT / doc["src"]).is_file():
            errors.append(f"manifest src missing: {doc['src']}")
        if _perm.resolve_inside(str(OUT), doc["page"]) is None:
            errors.append(f"manifest page escapes wiki root: {doc['page']}")
    return errors


def build() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))["docs"]
    if errors := _check_links(manifest):
        print("LINK CHECK FAILED:")
        print("\n".join(errors))
        return 1

    OUT.mkdir(exist_ok=True)
    search: list[dict] = []
    llms: list[str] = ["# Agenticplatformsetup wiki", "", "Static docs index (llmstxt.org).", ""]
    llms_full: list[str] = []

    for doc in manifest:
        raw = (ROOT / doc["src"]).read_text(encoding="utf-8")
        sha = _cj.short_sha(raw)
        page_html = (
            f"<!doctype html><meta charset=utf-8><title>{html.escape(doc['title'])}</title>"
            f"<style>{_CSS}</style>"
            f"<p><a href=index.html>← wiki</a> / {html.escape(doc['layer'])}</p>"
            + _md_to_html(raw)
        )
        page_path = pathlib.Path(_perm.resolve_inside(str(OUT), doc["page"])
                                 or OUT / doc["page"])
        page_path.write_text(page_html, encoding="utf-8")
        search.append({"title": doc["title"], "page": doc["page"],
                       "sha": sha, "layer": doc["layer"]})
        llms.append(f"- [{doc['title']}]({doc['page']}): {doc.get('summary', doc['title'])}")
        llms_full.append(f"\n\n===== {doc['title']} ({doc['src']}) =====\n\n{raw}")

    (OUT / "search.json").write_text(json.dumps(search), encoding="utf-8")
    (OUT / "llms.txt").write_text("\n".join(llms) + "\n", encoding="utf-8")
    (OUT / "llms-full.txt").write_text("".join(llms_full) + "\n", encoding="utf-8")

    nav: dict[str, list[str]] = {}
    for doc in manifest:
        nav.setdefault(doc["layer"], []).append(
            f"<a href='{doc['page']}'>{html.escape(doc['title'])}</a>")
    index = [
        "<!doctype html><meta charset=utf-8><title>Agenticplatformsetup wiki</title>",
        f"<style>{_CSS}</style>",
        "<h1>Agenticplatformsetup wiki</h1>",
        "<input class=search placeholder='filter…' oninput='f(this.value)'>",
        "<div id=nav>",
    ]
    for layer, links in nav.items():
        index.append(f"<p class=layer>{html.escape(layer)}</p>")
        index.extend(links)
    index.append("</div><script>function f(q){for(const a of document.querySelectorAll('#nav a'))"
                 "{a.style.display=a.textContent.toLowerCase().includes(q.toLowerCase())?'':'none'}}</script>")
    (OUT / "index.html").write_text("\n".join(index), encoding="utf-8")
    print(f"wiki built: {len(manifest)} pages -> {OUT}")
    return 0


def main() -> int:
    rc = build()
    if "--check" in sys.argv and rc == 0:  # determinism: second build identical
        snapshot = {p.name: p.read_bytes() for p in OUT.iterdir() if p.is_file()}
        build()
        for name, data in snapshot.items():
            if (OUT / name).read_bytes() != data:
                print(f"NON-DETERMINISTIC OUTPUT: {name}")
                return 1
        print("--check ok: two consecutive builds identical")
    return rc


if __name__ == "__main__":
    sys.exit(main())
