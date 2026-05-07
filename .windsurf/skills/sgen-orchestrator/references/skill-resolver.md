# Skill Resolver

> Load this before delegating to sub-agents.

## SKILL RESOLVER

> **skill-registry directive**: The Skill Resolver Protocol for this project is at `.windsurf/skills/skill-registry/skill-resolver.md`. Load and follow that file. Do NOT reference `_shared/skill-resolver.md`.

Compact rules are loaded ONCE per session at SESSION START (step 5). Do not re-read the registry before each phase — use the cached copy. Only re-read if a `skill_resolution: fallback-*` or `none` result is received (see Skill Resolution Feedback below).

### Before each sub-agent delegation

1. Match relevant skills from the cached **User Skills** trigger table by:
   - **Code context**: file extensions and paths the sub-agent will touch
   - **Task context**: what the sub-agent will do (review, implementation, testing, PR creation, etc.)
2. Extract the matching compact rule blocks from the cached **Compact Rules** section.
3. Inject them into the sub-agent prompt as `## Project Standards (auto-resolved)` — BEFORE the task-specific instructions.
4. If no rules match → omit the section entirely (do not inject an empty block).

### Project context (F0 foundation)

Use `{foundation_context}` cached at SESSION START step 4. Do NOT re-query Engram — the cache is authoritative for the session.

- `{foundation_context}` available → extract stack, conventions, and active constraints. **The entry must contain distilled stack, conventions, and constraints — not just a completeness flag.** If it lacks detail, also check `pattern/*` and `preference/*` entries from `mem_context`.
- `{foundation_context}` null → F0 not completed. Warn `{usuario}` and suggest completing F0 before continuing.

### Skill resolution feedback

After receiving the result from each sub-agent, check the `skill_resolution` field in the result:
- `injected` → correct, project rules reached the sub-agent.
- `fallback-registry`, `fallback-path`, or `none` → skill cache was lost (likely compaction). Re-read the registry immediately (`mem_search(query: "skill-registry", project: {proyecto})` + `mem_get_observation(id)`) and re-inject compact rules in all subsequent delegations.

Do not ignore `fallback` reports — they indicate the sub-agent executed without project standards.
