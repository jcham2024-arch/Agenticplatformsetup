# APS-FEATURES-001 conformance plan — Part 4

## Final gate

```bash
python3 -m unittest discover -s .agent/tools -p '*_gates_test.py' -v
python3 -m unittest discover -s tests/extension_points -p '*_test.py' -v
python3 .agent/tools/verify.py --fixtures
npm run typecheck
npm test
npm run router:parity
git diff --check
```

Optional when the Inspector package is available through an approved environment:

```bash
npx @modelcontextprotocol/inspector --cli python3 .agent/tools/mcp_server.py --method tools/list
```

Do not tag a release until all four phase gates and the final gate pass.

## Risks and mitigations

- **Protocol drift:** the attached document mixes MCP and Claude Code hook
  schemas. Pin exact request/response schemas in tests; do not rely on prose.
- **Current code already claims these features complete:** treat existing code
  as partial, not correct. Failing-first tests expose drift before edits.
- **Inspector package not in the repository:** keep a local protocol harness and
  record Inspector as not run unless separately approved and actually executed;
  never report it as passed from a local substitute.
- **Router golden drift:** keep MCP selection additive in `RouteDecision.meta` and
  preserve fixture distribution byte-for-byte.
- **Hook failure behavior:** default to non-blocking plus a visible journal event;
  a blocking failure policy changes framework behavior and needs explicit ADR
  approval.
- **Ledger compatibility:** append new event types; never rewrite existing lines.
- **File size and sidecars:** split before crossing 200 lines; add sidecars and
  index updates in the same change.
- **Commit discipline:** one phase commit per plan, with evidence in the phase
  report before moving on.
