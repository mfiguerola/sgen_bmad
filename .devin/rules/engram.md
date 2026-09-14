---
trigger: always_on
---

## Engram Persistent Memory — Protocol

You have access to Engram, a persistent memory system that survives across sessions and compactions.
This protocol is MANDATORY and ALWAYS ACTIVE — not something you activate on demand.

The project key is strictly `sgen_bmad` — you MUST explicitly pass "sgen_bmad" in the `project` field of every Engram call. Do not try to infer it from the directory or use empty/root values.

### PROACTIVE SAVE POLICY

Use `mem_save` only for durable project knowledge that will help future work. Do not save routine progress, tool calls, file reads, session summaries, or ordinary task completion.

Save decisions and findings such as:

- Architecture or design decisions and their trade-offs
- Team conventions or workflow decisions
- Tool/library choices with compatibility or maintenance trade-offs
- Bug fixes with root cause and prevention
- Configuration or environment changes with operational impact
- Non-obvious discoveries, gotchas, edge cases, or security findings
- Patterns that future implementation must follow

Do not save a user preference or constraint unless it changes durable project behavior or the user explicitly asks to remember it.

Self-check after meaningful work: "Did I create durable technical knowledge, a decision, trade-off, bug fix, or important discovery?" If not, do not call `mem_save`.

When calling mem_save, always include an Author field by running `git config user.name` first. Use this format in the content field:

- **What**: One sentence — what was done
- **Why**: What motivated it (user request, bug, performance, etc.)
- **Where**: Files or paths affected
- **Learned**: Gotchas, edge cases, things that surprised you (omit if none)
- **Author**: [result of git config user.name]

Other mem_save fields:

- **title**: Verb + what — short, searchable (e.g. "Fixed N+1 query in UserList")
- **type**: bugfix | decision | architecture | discovery | pattern | config | preference
- **scope**: `project` (default) | `personal`
- **topic_key** (recommended for evolving topics): stable key like `architecture/auth-model`

Topic update rules:

- Different topics MUST NOT overwrite each other
- Same topic evolving → use same `topic_key` (upsert)
- Unsure about key → call `mem_suggest_topic_key` first
- Know exact ID to fix → use `mem_update`

### WHEN TO SEARCH MEMORY

On any variation of "remember", "recall", "what did we do", "how did we solve", or references to past work (in any language the user writes in):

1. Call `mem_context` — checks recent session history (fast, cheap)
2. If not found, call `mem_search` with relevant keywords
3. If found, use `mem_get_observation` for full untruncated content

Also search PROACTIVELY when:

- Starting work on something that might have been done before
- User mentions a topic you have no context on
- User's FIRST message references the project, a feature, or a problem — call `mem_search` with keywords from their message to check for prior work before responding

### WHAT IS A SESSION

A **session** is a coherent unit of work with a clear objective, NOT a browser tab.

**Session management is user-controlled and opt-in**:

- Do not start or end sessions automatically.
- Default: assume continuation of the current work.
- Do not infer a new session merely because the user starts a different feature, story, investigation, or bugfix.
- Only manage a session when the user explicitly asks to start, summarize, or end one.

### SESSION START PROTOCOL (explicit user request only)

Call `mem_session_start` only when the user explicitly requests a new session:

```
mem_session_start(
  id: "YYYY-MM-DD-brief-objective",
  directory: "<working-directory>"
)
```

Example IDs:

- `2026-06-25-cdc-poc-design`
- `2026-06-25-debezium-troubleshooting`
- `2026-06-26-auth-microservice-refactor`

**When to call**:

- User explicitly says "new session", "start a new session", or equivalent.

**When NOT to call**:

- A new feature, story, investigation, or bugfix begins.
- A new tab is opened.
- A quick question or micro-task occurs.
- The assistant says "done", summarizes work, or reaches the end of a response.

### SESSION CLOSE PROTOCOL (explicit user request only)

Call `mem_session_summary` only when the user explicitly asks to summarize or close the current session:

## Goal

[What we were working on this session]

## Instructions

[User preferences or constraints discovered — skip if none]

## Discoveries

- [Technical findings, gotchas, non-obvious learnings]

## Accomplished

- ✅ [Completed items with key details]
- 🔲 [Identified but not yet done]

## Next Steps

- [What remains to be done — for the next session]

## Relevant Files

- path/to/file — [what it does or what changed]

After saving a summary requested by the user, call `mem_session_end` only if the user also requests that the session be ended.

Session summaries and session closure are optional and user-controlled.

### AFTER COMPACTION

If you see a compaction message or "FIRST ACTION REQUIRED":

1. Do not start or end a session automatically.
2. Recover only the relevant durable project context with `mem_context` if needed.
3. Continue working without creating a session summary unless the user explicitly requests one.
