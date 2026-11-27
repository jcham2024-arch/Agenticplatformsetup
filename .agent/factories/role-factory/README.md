# role-factory — instantiate agent instances from registry descriptors

The Registry pattern (Fowler): `registry/agents.json` holds well-known descriptors;
this factory binds them to behavior at load time. Manual until P6
(`src/services` loader + Zod validation in `src/domain/`).

## Instantiation (per descriptor)

1. Load `registry/agents.json`; validate `schema_version` (additive-only, spec 01
   invariant 6). Unknown fields ignored; missing required fields = error.
2. Resolve `instructions` → load the profile markdown (never inline prompts).
3. Resolve `model` → tier from the model registry (provider-agnostic; swap by
   config, not code).
4. Bind `tools` by allowlist; enforce `disallowedTools` as hard denies (outside the
   callback — they survive a buggy core, spec 09).
5. Attach `mcp` servers only if declared; `maxTurns` sets the loop cap;
   `memory` scopes what session history the instance sees (inputFilter, protocol).

## Rules

- Descriptors with `status: "template"` are never instantiated — TEMPLATE is a
  contract, not a role.
- One instance per `id` per session; the instance's context isolation follows the
  profile (specialists see only their SCOPE-LOCK + own log).
