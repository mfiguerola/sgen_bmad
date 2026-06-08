---
name: map-docs
description: Discover and catalog the project's foundational documents
menu-code: MD
---

Communicate with {user_name} in {communication_language}. Write output in {document_output_language}.

# Map Docs

Discover, catalog, and cache the set of foundational documents Mira will analyze during sync operations. All other capabilities depend on this map. Runs silently on first use of DD/SS/SE if the map does not exist yet.

## Process

### 1. Check for existing map

If `{planning_artifacts}/spec-sync/docs-map.md` exists:
- Load the catalog and check `last-updated`.
- **≤ 7 days old**: use it directly — inform `{user_name}` with one line: "Using doc map from {last-updated} — {N} foundational docs." **STOP — return to menu.**
- **> 7 days old**: ask `{user_name}`: "I have a doc map from {last-updated} ({X} days ago). Refresh it or use this version?"
- If use existing: **STOP — return to menu.**

### 2. Run the scan script

Discovery, frontmatter parsing, H1 keyword classification, line counting, and ADR location are handled deterministically by `scripts/scan-foundational-candidates.py`. Do **not** scan the directory tree manually — invoke the script via the `Bash` tool:

```bash
python3 {skill-root}/scripts/scan-foundational-candidates.py \
  --planning-artifacts "{planning_artifacts}" \
  --implementation-artifacts "{implementation_artifacts}" \
  --project-root "{project-root}" \
  --language "{document_output_language|default=en}"
```

The script emits a JSON payload to stdout with this shape:

```json
{
  "convention": [{"path": "...", "type": "prd|architecture|design|project-context", "lines": N, "h1": "...", "frontmatter_type": "...", "reason": "convention"}],
  "discovered": [{"path": "...", "type": "...", "lines": N, "h1": "...", "frontmatter_type": "...", "reason": "frontmatter type: api | h1 keyword: ..."}],
  "adr": {"path": "...", "count": N, "status": "found|not-yet-created"},
  "stats": {"scanned": N, "excluded": N},
  "language": "en"
}
```

What the script enforces (do not duplicate this logic in prose with the user):
- Convention patterns: `PRD*.md`, `project-context.md`, `arch*.md`, `architecture*.md`, `design-system*.md`, `design_system*.md`
- Discovery exclusions: `{implementation_artifacts}/**`, `spec-sync/**`, `node_modules`, `.git`, `.claude`, `.windsurf`, `.bmad`, files <30 lines, story/retro/changelog/deferred-work/sprint-status/lessons-learned filename patterns
- Foundational classification: frontmatter `type:` ∈ `{spec, architecture, prd, design, api}` OR (H1 keyword match in language set AND lines > 100)
- Languages with built-in keyword sets: English (`en`), Spanish (`es`). For other language codes the script falls back to the combined English+Spanish set; if accuracy matters, extend `H1_KEYWORDS` in the script.

If the script fails (non-zero exit, missing Python 3, malformed JSON), inform `{user_name}` and HALT — do not fall back to a manual LLM-driven scan.

### 3. Present candidates and elicit missing docs

The script's heuristic discovery has blind spots: docs without foundational frontmatter, names outside BMAD conventions, or paths in unconventional locations get missed. The user almost always knows about docs the scan can't see. Ask them — directly, not as an escape-hatch option.

**3a. Render the candidates** as a numbered list, splitting `convention` and `discovered`. Show the file path, line count, and (for discovered entries) the classification reason. Append the ADR location and existing count.

```
📋 Foundational doc candidates for {project_name}

Convention (included by default):
  [1] {planning_artifacts}/PRD.md
  [2] docs/architecture.md
  [3] docs/design-system.md

Discovered:
  [4] docs/api-spec.md  (220 lines — "API Specification" · frontmatter type: api)
  [5] docs/data-model.md  (180 lines · h1 keyword: data model)

ADRs: {adr.path}  ({adr.count} existing files{ — status: not-yet-created if applicable})
```

**3b. Explicit completeness check** — always ask, even if the lists above look complete:

> *"Is there any foundational doc that's not above? The scan can miss docs that don't follow BMAD naming conventions, lack foundational frontmatter, or live in unusual locations. List paths separated by commas, or say 'no'."*

If the `discovered` section is empty (only convention matches surfaced), strengthen the prompt with concrete examples:

> *"I only found the standard docs (PRD / architecture / design-system). Many projects also have specific docs like `api-spec.md`, `runbook.md`, `glossary.md`, `integration-guide.md`, or domain-specific docs. Is there anything along those lines I should include?"*

**HALT — wait for response.**

For each path the user provides:
- Verify it exists (`test -f` via `Bash`). If not, ask whether the path is a typo or the doc is yet to be created (in the latter case skip it for now — Mira maps existing docs).
- Run a quick line count and extract the H1 if available.
- Append it to a `{user_added}` list with `type: user-added` and `reason: explicit user inclusion`.

**3c. Present final selection menu:**

```
Final list to include (after your additions):
  Convention:   [1] [2] [3]
  Discovered:   [4] [5]
  User-added:   [6] docs/runbook.md  (340 lines — "Operations Runbook")

Options:
  a) Accept all (recommended)
  b) Exclude IDs: [list]
```

When `{user_name}` seems uncertain (first time mapping, no prior `docs-map.md`, asks "which should I pick?"), gently steer toward **Accept all**: the map is non-destructive — it only controls which docs DD/SS/SE later analyze — and can be refined any time by re-running MD.

**HALT — wait for `{user_name}` selection.**

### 4. Write `{planning_artifacts}/spec-sync/docs-map.md`

Ensure `{planning_artifacts}/spec-sync/` directory exists. Include every accepted doc — convention, discovered, and user-added — in a single table. The `Source` column makes it auditable why each doc is in the map (and helps when re-running MD later to spot what was manually added vs. auto-discovered).

```markdown
---
last-updated: {date}
---

# Foundational Docs Map

| ID   | Path | Type | Lines | Source |
|------|------|------|-------|--------|
| F-01 | {planning_artifacts}/PRD.md | prd | {N} | convention |
| F-02 | {planning_artifacts}/architecture.md | architecture | {N} | convention |
| F-03 | {planning_artifacts}/design-system.md | design | {N} | convention |
| F-04 | docs/api-spec.md | api | {N} | discovered |
| F-05 | docs/runbook.md | other | {N} | user-added |

## ADR Location
{adr_path}
```

### 5. Confirm

> ✅ Doc map saved — {N} foundational docs cataloged.
> ADRs: {adr_path}
> All sync operations will use this map. Run MD again at any time to refresh.

## Output

`{planning_artifacts}/spec-sync/docs-map.md` — cached foundational doc catalog used by DD, SS, and SE.

**MD complete — return to Mira's capability menu or to the calling capability (DD/SS/SE) if this was triggered automatically.**
