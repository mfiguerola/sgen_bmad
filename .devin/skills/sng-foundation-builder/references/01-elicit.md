# EL — Elicit Document

## Purpose

Guide the user through filling in a specific foundation document, section by section, by asking the minimum necessary questions for each `[REQUIRED]` section, consolidating the answers into a draft, and writing to the file only after explicit approval.

## Inputs

The user provides a document number (e.g., `EL 1`, `EL 3`, `EL vision`). Resolve to the file path:

| Input | File |
|-------|------|
| 1 / vision | `docs/project/1.vision.md` |
| 2 / business_rules | `docs/project/2.business_rules.md` |
| 3 / users | `docs/project/3.users.md` |
| 4 / technical_stack | `docs/project/4.technical_stack.md` |
| 5 / data_architecture | `docs/project/5.data_architecture.md` |
| 6 / integration_contracts | `docs/project/6.integration_contracts.md` |
| 7 / ux_strategy | `docs/project/7.ux_strategy.md` |
| 8 / ui_specification | `docs/project/8.ui_specification.md` |
| 9 / operational_readiness | `docs/project/9.operational_readiness.md` |
| 10 / quality_assurance | `docs/project/10.quality_assurance.md` |
| 11 / security | `docs/project/11.security.md` |
| 12 / scope | `docs/project/12.scope.md` |

## Procedure

### Step 1 — Dependency check

Before starting, verify dependencies from the table in SKILL.md. If a prerequisite document has no real content in its `[REQUIRED]` sections:

> "Before filling in **{doc-name}**, I need **{prerequisite-name}** to have its required sections completed — information from that document feeds directly into this one. Want to work on **{prerequisite}** first?"

If the user explicitly chooses to proceed anyway, note the dependency gap and continue. Never block silently.

### Step 2 — Read and index the target document

Read the full document. Build an internal list of sections to work on:

**Must ask (will write):**
- Every section marked `[REQUIRED]` that has no project-specific content yet (still scaffold or empty below the blockquote)

**Surface but don't force:**
- Sections marked `[OPTIONAL]` — mention them briefly, ask if the user wants to fill them
- Sections marked `[RECOMMENDED]` — suggest filling them, explain why they matter, but proceed if user skips

**Already done (skip):**
- Sections that already have real project-specific content — acknowledge them, do not re-elicit unless user asks

### Step 3 — Announce the agenda

Before starting questions, show the user what sections will be covered:

> "For **{document-name}**, I need to fill in {N} required sections. Here's what we'll cover:
> - §{N}: {section-title}
> - ...
>
> I'll ask you one section at a time, then show a draft before writing anything. Ready?"

**STOP and WAIT.** Do not start questioning until the user confirms.

### Step 4 — Section-by-section elicitation

For each required section (in document order), choose the path based on whether input sources are available:

#### Path A — Input sources available (`{session.input_sources}` is non-empty)

1. Search `{session.input_sources}` for content that addresses this section's `[REQUIRED]` question.
2. If relevant content is found:
   - Extract the relevant excerpt(s)
   - Draft the section content based on that material
   - Present it as a **source-informed draft**:
     > "Based on {source-filename}, here's a draft for §{N} — {section-title}:
     >
     > ---
     > {draft content}
     > ---
     >
     > This was extracted from §{source-section}. Approve, adjust, or tell me what's wrong."
   - If the source material is ambiguous or contradictory across files, surface the conflict:
     > "I found conflicting information in the source documents: {file-A} says {X}, but {file-B} says {Y}. Which should I use?"
   - **STOP and WAIT.**
3. If no relevant content is found in sources, fall back to **Path B** for this section only.

#### Path B — No input sources (or section not covered by sources)

1. Formulate a focused question (or a short set of questions) that extracts exactly what the section needs. Base the question on:
   - The section's `[REQUIRED]` instructional text (the blockquote)
   - The `_e.g., ...` example in the section (use it to calibrate the level of detail expected, never copy it into the output)
2. Ask in the `{communication_language}`. Keep the question short and direct — do not paste the template instructions at the user.

   Example approach for `§1 Executive Summary` of `1.vision.md`:
   > "In 3–5 sentences: what is this project, who is it for, and why does it matter? No technical jargon — assume the reader has never heard of it."

#### 4b — Paraphrase and confirm (Path B only)

After the user answers, paraphrase what was understood in one or two sentences:
> "So the project is {X}, targeting {Y}, because {Z} — is that right?"

If the user corrects anything, update the understanding before drafting.

#### 4c — Draft the section content

Write the section content in `{document_output_language}` based on the confirmed understanding. The draft:
- Must be written in the voice of the document (not conversational)
- Must replace the `[REQUIRED]` blockquote and its `_e.g., ...` example with the actual content
- Must not include instructional text in the output (the `> **[REQUIRED]**` and `> _e.g.,` lines are removed)
- Must match the format of the section (prose, bullet list, table, mermaid — whatever the template uses)

Show the draft:
> "Here's the draft for §{N} — {section-title}:
>
> ---
> {draft content}
> ---
>
> Approve, edit, or tell me what to change."

#### 4d — Iterate until approved

If the user requests changes, revise and show the updated draft. Repeat until the user approves.

#### 4e — Accumulate, don't write yet

Mark the section as approved internally. Continue to the next section. **Do not write to the file yet.** Accumulate all approved section drafts before the final write step.

### Step 5 — Surface optional and recommended sections

After all required sections are approved, ask about optional and recommended sections:

> "Required sections are done. This document also has:
> - **[RECOMMENDED]** §{N}: {title} — {one-line reason why it matters}
> - **[OPTIONAL]** §{N}: {title} — relevant if {condition}
>
> Want to fill any of these now, or leave them for later?"

If the user wants to fill them, apply the same elicit → draft → approve loop. If not, proceed.

### Step 6 — Full document preview

Before writing, show a complete preview of all changes:

> "Here's the full updated document with all approved content. Final check before I write to disk:"

Show the complete document with scaffold content replaced by real content.

**STOP and WAIT for final approval.** Ask: "Confirm write?" or similar.

### Step 7 — Write to file

On approval:
1. Write the updated document to `docs/project/{N}.{name}.md`
2. Update the checklist at the bottom — mark `[x]` for every section that was filled
3. Report: "Written. Checklist updated: {N} required items now complete."

### Step 8 — Offer next step

After writing:
> "**{doc-name}** is done. Want to continue with **{next-recommended-doc}** or run **ST** to see the full status?"

**STOP and WAIT.**

## Constraints

- Never write partial content. If the session is interrupted before Step 6, the file is unchanged.
- Never copy `_e.g., ...` examples into the output. They are calibration aids, not templates.
- Never remove sections the user has not worked on. Scaffold content for untouched sections must remain intact.
- Output language for document content follows `{document_output_language}` from config. Questions to the user follow `{communication_language}`.
- If the user asks to skip a `[REQUIRED]` section, apply the **Skipped section** convention from SKILL.md: insert `> _Skipped on {YYYY-MM-DD} — pending completion._` in place of the section content, leave the checklist item as `[ ]`, and note it in the post-write summary: "⚠️ §{N} was skipped and remains pending. RV will flag it as incomplete." Do not silently omit it or mark it `[x]`.
