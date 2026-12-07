/**
 * Shared types (spec 09; APS-P6-001 P6.2).
 * Mirrors the Python contract: RouteDecision (tools/router.py), ledger event
 * (ledger/events.jsonl), agent descriptor (registry/agents.json). Zero runtime
 * deps — hand-rolled validators per ADR-0003 (no Zod).
 */

// ---------- RouteDecision (spec 10) ----------

export type Route = "DIRECT" | "STAIR" | "GRAPH" | "FUZZY";
export type RouteTier = "rule" | "classifier" | "fuzzy";

export interface RouteDecision {
  query: string;
  tier: RouteTier;
  ruleId: string | null;
  route: Route;
  confidence: number;
  tokens: number;
  ambiguous: boolean;
  meta: Record<string, unknown>;
}

// ---------- Ledger event (spec 13) ----------

export type LedgerEventType =
  | "session_start" | "user_input" | "route_decision" | "thinking"
  | "text" | "tool_call" | "tool_result" | "error" | "spec_gap"
  | "turn_end" | "session_end"
  | `ext.${string}`;   // extension events: ext.<vendor>.<event> (vendor-chosen)

export interface LedgerEvent {
  schema_version: number;
  id: string;                 // uuid4
  run_id: string;
  turn: number;
  seq: number;                // monotonic per file
  ts: string;                 // ISO 8601
  type: LedgerEventType;
  payload: Record<string, unknown>;
}

// ---------- Agent descriptor (spec 09; registry/agents.json) ----------

export type MemoryScope = "project" | "task";

export interface AgentDescriptor {
  id: string;
  name: string;
  instructions: string;        // relative path to profile .md — never inline prompts
  model: string;               // tier id resolved via registry/models.json
  stage: string;
  tools: string[];
  disallowedTools: string[];   // hard denies — live outside the callback (spec 09)
  mcp: string[];
  maxTurns: number;
  memory: MemoryScope;
  receives?: string[];
  sends?: string[];
  status?: "template" | "specialist";
  notes?: string;
}

// ---------- Observation contract (spec 06) ----------

export interface Observation {
  status: "success" | "warning" | "error";
  summary: string;
  next_actions: string[];      // 1–3; output without these is a bug
  artifacts: string[];
}

// ---------- Loop detector (spec 15) ----------

export type LoopKind = "warning" | "halt";
export type LoopSignal = "stagnation" | "failure_persistence" | "repetition" | "intent_gap";

export interface LoopTurn {
  tree_sha: string | null;
  status: string | null;
  failure_signature: string | null;
  tool: string | null;
  tool_args: string | null;
  text: string;
}

export interface LoopFinding {
  kind: LoopKind;
  signal: LoopSignal;
  detail: string;
}
