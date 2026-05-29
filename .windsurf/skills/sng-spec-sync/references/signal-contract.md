---
name: signal-contract
description: Formal contract for the upstream signals that Mira consumes — code-review tags in story Review Findings, and retrospective section headings. Producer skills MUST preserve these; consumer capabilities (DD/SS/SE) reference them by name.
---

# Signal Contract

This document is the single source of truth for the **upstream signals** Mira depends on. Two producer skills feed Mira:

- `bmad-code-review` — emits tagged findings inside each story's `### Review Findings` section.
- `bmad-retrospective` — emits structured sections inside `epic-{N}-retro-*.md`.

If a producer skill changes any of the names below, the consumer capabilities in this skill (DD, SS, SE) lose signal **silently** — they keep running but produce empty or partial reports. Treat this file as a coordination point: every change here is a breaking change for the pipeline.

---

## Code-review tags — inside `### Review Findings`

Producer: [bmad-code-review/steps/step-04-present.md](../../bmad-code-review/steps/step-04-present.md) (lines 21–32 at time of writing).

**Section heading (exact):**
```
### Review Findings
```

**Tag formats (exact, including brackets and spacing):**

| Tag | Bullet template | Meaning for Mira |
|-----|-----------------|------------------|
| `[Review][Decision]` | `- [ ] [Review][Decision] <Title> — <Detail>` | Explicit decision taken during review. Default DD severity: `emergent`. Primary EA candidate. |
| `[Review][Patch]` | `- [ ] [Review][Patch] <Title> [<file>:<line>]` | Localized correction applied during review. Cross-story patterns (same patch in 3+ stories) escalate to `emergent`. |
| `[Review][Defer]` | `- [x] [Review][Defer] <Title> [<file>:<line>] — deferred, pre-existing` | Pre-existing issue intentionally deferred. Mira **does not** consume these — they live in `deferred-work.md` for separate triage. |

**Regex used by consumer (informational — not strict-mode parsing):**
```
^\s*-\s*\[[ x]\]\s*\[Review\]\[(Decision|Patch|Defer)\]\s+(.+)$
```

**Consumer rules:**
- Absence of `### Review Findings` → DD/SS/SE emit `⚠️ bmad-code-review may not have been run`.
- Section present but zero `[Review][*]` tags → fall back to story Tasks/Dev Notes for signal.
- Only `[Defer]` items present → treated as no review signal (defer items belong to deferred-work).

---

## Retrospective headings — inside `epic-{N}-retro-*.md`

Producer: [bmad-retrospective/workflow.md](../../bmad-retrospective/workflow.md), step 11 ("Save Retrospective and Update Sprint Status") around lines 1352–1393.

**Filename pattern (exact glob):**
```
{implementation_artifacts}/epic-{N}-retro-*.md
```

**Required headings (exact strings, case-sensitive, `## ` level — second-level):**

| Heading | Mira consumes it for | Load priority |
|---------|----------------------|---------------|
| `## Significant Discoveries` | EA candidates — architectural assumptions proven wrong. Default severity: `breaking` or `emergent`. | **First.** If ≥3 EA candidates found here, the next two are optional. |
| `## Key Insights and Learnings` | EA candidates — new patterns adopted during the epic. Default severity: `emergent`. | **Second.** Load only if Discoveries yielded fewer than 3 EA candidates. |
| `## Technical Debt` | EA candidates with architectural impact. Default severity: `emergent` minimum. | **Third.** Load only for architectural-scope items. |
| Action items with category `architectural`, `design`, `API`, `data model` | EA candidates. | Scan once per retro. |

**Consumer rules (DD §2 epic scope, SE §2):**
- Headings loaded in priority order, **stopping early** when signal is sufficient (≥3 EA candidates).
- Absence of `epic-{N}-retro-*.md` file → SE/DD epic-scope emit `⚠️ No retrospective found for Epic {N}. EA will rely on story review findings only.`
- Heading present but empty body → treat as no signal for that heading; continue to next.
- Heading missing while file exists → log silently; do not warn (retro variants may legitimately omit a section if there's nothing to report).

---

## How consumers reference this contract

The capabilities in this skill use this file as the canonical reference for tag/heading names. When updating those capabilities:

- DD `01-detect-drift.md` §2 (load source artifacts) and §5 (signal sources table) point to this file.
- SS `02-sync-story.md` §1 (scope and analysis) inherits via DD.
- SE `03-sync-epic.md` §2 (load all source artifacts) and §3 (EA — Emergent Decision Extraction) point to this file.
- ST `00-sync-status.md` does not consume signals directly — it operates on sprint-status and trace only.

Do not duplicate the contract inline in those files. They should say *"per signal-contract.md"* and stop there.

---

## Changing the contract

A change is breaking if it:

- Renames a tag (e.g. `[Review][Decision]` → `[Decision]`)
- Renames a retro heading (e.g. `## Significant Discoveries` → `## Discoveries`)
- Changes the bullet template in a way that breaks the consumer regex
- Removes a section entirely without replacement

Non-breaking changes:

- Adding a new tag type or heading — Mira ignores unknown signals, no harm.
- Adding fields after the title in the bullet body — Mira reads the title and detail loosely.
- Changing the filename date format in `epic-{N}-retro-*.md` — the glob tolerates anything after `epic-{N}-retro-`.

Before making a breaking change, update this file in the same commit and run a smoke test of DD against a story/epic that previously yielded signal.

---

## Future work (out of scope for this iteration)

A `## Machine Summary` block at the end of each retro — structured key:value list of significant_discoveries / key_insights / technical_debt / architectural_action_items — would eliminate the heading-based parsing entirely. This requires a change to `bmad-retrospective` and is tracked as a coordination item, not implemented unilaterally here.
