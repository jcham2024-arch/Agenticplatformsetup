{
  "schema_version": 1,
  "registry": "models",
  "tiers": [
    {
      "id": "tier-1",
      "purpose": "human-facing reasoning: scope, plans, approvals",
      "provider": "unassigned",
      "model": "unassigned",
      "status": "unassigned"
    },
    {
      "id": "tier-2",
      "purpose": "orchestration + implementation: delegation, diffs, verification",
      "provider": "unassigned",
      "model": "unassigned",
      "status": "unassigned"
    },
    {
      "id": "tier-3",
      "purpose": "specialists + bulk work: narrow, cheap, parallel",
      "provider": "unassigned",
      "model": "unassigned",
      "status": "unassigned"
    }
  ],
  "note": "model is a tier string in agents.json, resolved here; provider-agnostic (swap by config, not code). Fill before P6 runtime work."
}
