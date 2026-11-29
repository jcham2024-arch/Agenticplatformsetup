# Example 1 — router query (rule tier)

Routes a named-anchor query through the cascade router (src/router.ts).

Run:

    node dist/src/cli.js router ".agent/core/constitution.md"

Expected output: `expected.json` — rule tier, STAIR, ruleId named-anchor,
confidence 1.0, 400 tokens. Runs offline; no LLM involved (invariant 3).
