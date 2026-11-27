# prompts/envelope/ — prompt envelope

The envelope is the fixed wrapper around every assembled prompt: system prompt
reference + retrieval-protocol block + observation-contract reminder (spec 06).
Content is composed by `tools/hydrator.py` (P4′) from `graph/prompt-graph.json` —
0 LLM tokens (deterministic assembly).

Envelope contract:

1. Header: run-id, turn, route decision summary (one line, typed — invariant 3).
2. System prompt: the `content_ref` of the routed system-prompt node.
3. Context bundle: files/slices the protocol loaded, each with path + byte count
   (context budget contract, `contracts/context-budget.md`).
4. Footer: observation contract reminder — every tool response reports
   status/summary/next_actions/artifacts.

The envelope never inlines long documents (references over inlining) and never
exceeds the routed protocol's token budget — over budget = truncate at slice
boundaries + report (spec 10).
