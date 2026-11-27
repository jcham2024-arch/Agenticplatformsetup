{
  "schema_version": 1,
  "registry": "agents",
  "roles": [
    {
      "id": "conceptualizer",
      "name": "Conceptualizer",
      "instructions": "../profiles/conceptualizer.md",
      "model": "tier-1",
      "stage": "01-navigate,02-plan",
      "tools": ["read", "search", "edit", "journal"],
      "disallowedTools": ["delete", "publish"],
      "mcp": [],
      "maxTurns": 20,
      "memory": "project",
      "receives": ["PLAN-READY", "STATUS", "ESCALATION", "FINAL-REPORT"],
      "sends": ["SCOPE-LOCK", "APPROVAL"]
    },
    {
      "id": "taskmaster",
      "name": "Taskmaster",
      "instructions": "../profiles/taskmaster.md",
      "model": "tier-2",
      "stage": "03-execute,04-verify",
      "tools": ["read", "search", "edit", "journal", "rebuild"],
      "disallowedTools": ["publish"],
      "mcp": [],
      "maxTurns": 40,
      "memory": "task",
      "receives": ["SCOPE-LOCK", "APPROVAL"],
      "sends": ["PLAN-READY", "STATUS", "ESCALATION", "FINAL-REPORT"]
    },
    {
      "id": "TEMPLATE",
      "name": "Specialist template",
      "instructions": "../profiles/TEMPLATE.md",
      "model": "tier-3",
      "stage": "03-execute",
      "tools": ["read", "search"],
      "disallowedTools": ["delete", "publish"],
      "mcp": [],
      "maxTurns": 20,
      "memory": "task",
      "receives": ["SCOPE-LOCK"],
      "sends": ["STATUS", "ESCALATION", "FINAL-REPORT"],
      "status": "template"
    }
  ],
  "note": "Stamped from file-agent-framework. Fill conceptualizer/taskmaster profile files before first run (copy profiles/TEMPLATE.md pattern or write from scratch); model tiers resolve via the project's model config."
}
