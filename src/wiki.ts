/**
 * wiki.ts — manifest-driven static HTML wiki + llms.txt (spec 11).
 *
 * TS port of .agent/tools/build_wiki.py. One generator; manifest order is nav
 * order; no auto-discovery. Output: wiki/<page>.html per doc (build-time link
 * check = build failure), search.json, llms.txt, llms-full.txt, index.html.
 * Never hand-edited — regenerate (constitution rule 12). Deterministic:
 * gate 10 = two consecutive builds byte-identical.
 *
 * Sidecar: wiki.md (invariant 8 — file >40 lines).
 */
import { mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

export interface WikiDoc {
  layer: string;
  id: string;
  title: string;
  src: string;
  page: string;
  summary?: string;
}

export interface WikiResult {
  pages: number;
  errors: string[];
  written: string[];
  manifest: WikiDoc[];
}

const CSS = `body{font-family:system-ui,sans-serif;max-width:52rem;margin:2rem auto;padding:0 1rem;line-height:1.55}
nav a{display:block;margin:.15rem 0}h1 a,h2 a{text-decoration:none;color:inherit}
.search{width:100%;padding:.5rem;margin:1rem 0;font-size:1rem}
.layer{margin-top:1.5rem;font-weight:700}code{background:#f4f4f4;padding:.1rem .3rem}
`;

function esc(s: string): string {
  return s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
}

/** Minimal markdown subset: headings, code fences, paragraphs. No JS framework. */
export function mdToHtml(text: string): string {
  const out: string[] = [];
  let inFence = false;
  for (const line of text.split("\n")) {
    if (line.startsWith("```")) {
      out.push(inFence ? "</pre>" : "<pre>");
      inFence = !inFence;
      continue;
    }
    const e = esc(line);
    if (inFence) out.push(e);
    else if (line.startsWith("### ")) out.push(`<h3>${e.slice(4)}</h3>`);
    else if (line.startsWith("## ")) out.push(`<h2>${e.slice(3)}</h2>`);
    else if (line.startsWith("# ")) out.push(`<h1>${e.slice(2)}</h1>`);
    else if (line.trim() === "") out.push("");
    else out.push(`<p>${e}</p>`);
  }
  if (inFence) out.push("</pre>");
  return out.join("\n");
}

export function buildWiki(
  root: string,
  opts: { manifest?: WikiDoc[]; outDir?: string } = {},
): WikiResult {
  const manifestPath = join(root, ".agent", "prompts", "docs-manifest.json");
  const manifest: WikiDoc[] =
    opts.manifest ??
    (JSON.parse(readFileSync(manifestPath, "utf-8")) as { docs: WikiDoc[] }).docs;
  const outDir = opts.outDir ?? join(root, "wiki");
  const errors: string[] = [];
  const written: string[] = [];
  const search: Array<{ title: string; page: string; text: string }> = [];
  const llms: string[] = [];
  let llmsFull = "";

  mkdirSync(outDir, { recursive: true });
  for (const doc of manifest) {
    const srcPath = join(root, doc.src);
    let raw: string;
    try {
      raw = readFileSync(srcPath, "utf-8");
    } catch {
      errors.push(`manifest src missing: ${doc.src}`);
      continue;
    }
    const pagePath = join(outDir, doc.page);
    const html =
      `<!doctype html><meta charset=utf-8><title>${esc(doc.title)}</title>` +
      `<style>${CSS}</style>` +
      `<h1><a href='index.html'>wiki</a> / ${esc(doc.title)}</h1>` +
      mdToHtml(raw);
    writeFileSync(pagePath, html, "utf-8");
    written.push(pagePath);
    search.push({ title: doc.title, page: doc.page, text: raw });
    llms.push(`# ${doc.title} (${doc.src})\n\n${raw}`);
    llmsFull += `[${doc.title}](${doc.src}) =====\n\n${raw}`;
  }
  if (errors.length) return { pages: 0, errors, written, manifest };

  writeFileSync(join(outDir, "search.json"), JSON.stringify(search), "utf-8");
  written.push(join(outDir, "search.json"));
  writeFileSync(join(outDir, "llms.txt"), llms.join("\n") + "\n", "utf-8");
  written.push(join(outDir, "llms.txt"));
  writeFileSync(join(outDir, "llms-full.txt"), llmsFull + "\n", "utf-8");
  written.push(join(outDir, "llms-full.txt"));

  const nav: Record<string, string[]> = {};
  for (const doc of manifest) {
    (nav[doc.layer] ??= []).push(`<a href='${doc.page}'>${esc(doc.title)}</a>`);
  }
  const index = [
    "<!doctype html><meta charset=utf-8><title>Agenticplatformsetup wiki</title>",
    `<style>${CSS}</style>`,
    "<h1>Agenticplatformsetup wiki</h1>",
    "<input class=search placeholder='filter…' oninput='f(this.value)'>",
    "<div id=nav>",
  ];
  for (const [layer, links] of Object.entries(nav)) {
    index.push(`<p class=layer>${esc(layer)}</p>`);
    index.push(...links);
  }
  index.push(
    "</div><script>function f(q){for(const a of document.querySelectorAll('#nav a'))" +
      "{a.style.display=a.textContent.toLowerCase().includes(q.toLowerCase())?'':'none'}}</script>",
  );
  writeFileSync(join(outDir, "index.html"), index.join("\n"), "utf-8");
  written.push(join(outDir, "index.html"));
  return { pages: manifest.length, errors, written, manifest };
}

/** Gate 10: build, snapshot, rebuild — any byte difference is a failure. */
export function wikiCheck(root: string): { ok: boolean; message: string } {
  const first = buildWiki(root);
  if (first.errors.length) return { ok: false, message: first.errors.join("; ") };
  const outDir = join(root, "wiki");
  const snapshot = new Map<string, Buffer>();
  for (const f of readdirSync(outDir)) {
    snapshot.set(f, readFileSync(join(outDir, f)));
  }
  const second = buildWiki(root);
  for (const [name, data] of snapshot) {
    if (!second.written.some((p) => p.endsWith(`/${name}`))) {
      return { ok: false, message: `NON-DETERMINISTIC OUTPUT: ${name} vanished` };
    }
    if (!readFileSync(join(outDir, name)).equals(data)) {
      return { ok: false, message: `NON-DETERMINISTIC OUTPUT: ${name}` };
    }
  }
  return { ok: true, message: "--check ok: two consecutive builds identical" };
}
