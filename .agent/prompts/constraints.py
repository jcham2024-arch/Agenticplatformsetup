"""ConstraintKey registry (P2' skeleton; consumed by tools/hydrator.py P4')."""
from __future__ import annotations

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
    """Fail loudly if any required constraint key is unresolved (not in the registry).

    Note: `known` holds plain strings, `keys` may hold ConstraintKey members.
    This works because ConstraintKey mixes in str, so member hash/equality fall
    through to str in the MRO — do not "simplify" this away.
    """
    known = {k.value for k in ConstraintKey}
    missing = set(keys) - known
    if missing:
        raise ValueError(f"unresolved constraint keys: {sorted(missing)}")
