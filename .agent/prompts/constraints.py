# prompts/constraints.py — compile-time ConstraintKey registry

Python 3.11+ stdlib only (spec 15). Compile-time keys every agent-facing prompt
carries; the hydrator asserts all keys resolve before assembly — a missing key is a
stop, never a silent default (constitution rule 3).

```python
"""ConstraintKey registry (P2' skeleton; consumed by tools/hydrator.py P4')."""
from enum import Enum


class ConstraintKey(str, Enum):
    # always-loaded contract references
    CONSTITUTION = "constitution"          # core/constitution.md
    AGENT_CONTRACT = "agent_contract"      # core/agent.md
    PROFILE = "profile"                    # active profiles/<role>.md
    # protocol + routing
    ROUTE_DECISION = "route_decision"      # typed RouteDecision (invariant 3)
    TOKEN_CEILING = "token_ceiling"        # per-protocol budget (spec 10)
    OBSERVATION_CONTRACT = "observation"   # status/summary/next_actions/artifacts
    # memory tiers (spec 13)
    WORKING_MEMORY = "working_memory"      # hot tier injection
    EPISODIC_ON_DEMAND = "episodic"        # only when router requests
    SEMANTIC_LESSON = "semantic_lesson"    # only when router selects


def assert_all(keys) -> None:
    """Fail loudly if any required constraint key is unresolved."""
    required = {k for k in ConstraintKey}
    missing = required - set(keys)
    if missing:
        raise ValueError(f"unresolved constraint keys: {sorted(missing)}")
```

Note: this file is AUTHORED-NOT-RUN until P4' wires the hydrator (verification.md
contract); it ships now so the prompt graph has a stable key surface.
