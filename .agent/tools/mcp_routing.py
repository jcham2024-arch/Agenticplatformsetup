"""Deterministic MCP tool selection for the cascade router."""
from __future__ import annotations

from typing import Any

STOPWORDS = {"a", "an", "and", "for", "get", "in", "of", "the", "to"}


def match_tool(query: str, tools: list[dict[str, Any]]) -> dict[str, str] | None:
    """Choose an MCP tool by description-token overlap."""
    query_tokens = set(query.casefold().split()) - STOPWORDS
    best: tuple[float, dict[str, str]] | None = None
    for tool in tools:
        description = str(tool.get("description", ""))
        tokens = set(description.casefold().split()) - STOPWORDS
        overlap = len(query_tokens & tokens)
        score = overlap / max(len(tokens), 1)
        if overlap < 2 or score < 0.5:
            continue
        candidate = {
            "server": str(tool.get("_server", "local")),
            "tool": str(tool.get("name", "")),
        }
        if best is None or score > best[0]:
            best = (score, candidate)
    return best[1] if best else None
