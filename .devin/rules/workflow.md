---
trigger: always_on
---

## SGEN - BMAD Workflow — Conceptual Phases and Memory

This workflow defines the active conceptual phases, entry/exit gates, and routing rules for this project.

The active workflow continues to live under `.devin/rules/`.

## Purpose

This workflow exists to answer four questions clearly:

1. What phase are we in?
2. What artifact must exist before we continue?
3. What kind of change belongs in which phase?
4. What is the role of BMAD skills versus project rules versus Engram?

It is intentionally simple. It does not try to be an orchestrator runtime.

## Responsibilities

| Component         | Responsibility                                                     |
| ----------------- | ------------------------------------------------------------------ |
| `workflow.md`     | Defines conceptual phases, entry and exit gates, and routing rules |
| Artifacts on disk | Source of truth for project state                                  |
| BMAD skills       | Execute the detailed internal workflow for a concrete task         |
| Engram            | Preserve continuity, decisions, discoveries, and session memory    |

## Phase-To-Skill Resolution

Resolve skills by phase intent, not by assuming one fixed skill name forever.

Important:

1. The lists below are examples, not an exhaustive registry.
2. BMAD versions may rename, split, merge, or add skills.
3. A skill may support more than one phase depending on the installed BMAD version.
4. Phase advancement is determined by artifacts and gates, not by completing a hardcoded list of skill names.

### Common phase-owned skills

| Phase                          | Intent                                           | Common BMAD skills in that phase                                                                                                  |
| ------------------------------ | ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------- |
| F0 — Foundation                | Establish project foundations                    | `bmad-project-context`                                                                                                          |
| F1 — Analysis                  | Explore and validate the problem space           | `bmad-brainstorming`, `bmad-product-brief`, `bmad-prfaq`, `bmad-deep-recon`                                                       |
| F2 — Planning                  | Define what will be built                        | `bmad-prd`, optional `bmad-ux`                                                                                                  |
| F2 -> F3 — Technical handoff   | Distill planning artifacts into the technical contract | `bmad-spec`                                                                                                                     |
| F3 — Solutioning               | Define how the work will be built and decomposed | `bmad-architecture`, `bmad-create-epics-and-stories`, `bmad-project-context`                                                      |
| F4 — Implementation            | Execute reviewed work from concrete stories      | `bmad-sprint-planning` (includes the readiness gate and status view), `sng-atdd`, `bmad-build`, `bmad-build-auto`, `bmad-code-review`, `bmad-qa-generate-e2e-tests` |

### Cross-phase and supporting skills

These skills may appear in several phases or support the workflow without defining phase state themselves.

| Skill category              | Examples                                                                                                                                      | Typical role                                                |
| --------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| Agent/persona activation    | `bmad-agent-analyst`, `bmad-agent-pm`, `bmad-agent-architect`, `bmad-agent-dev`, `bmad-agent-ux-designer`                                  | Adopt a working persona for a task or phase                 |
| Review and challenge        | `bmad-code-review`, `bmad-review` (lenses: `adversarial`, `edge-case-hunter`, `verification-gap`, `structure`, `prose`), `validate-prd-consistency` | Validate quality, consistency, and risks                    |
| Technical handoff and transformation | `bmad-spec`, `bmad-review` (structure and prose lenses for artifact improvement)                                               | Distill, compress, or improve artifacts                     |
| Flow support                | `bmad-help`, `bmad-walkthrough`                                                                                                                | Help the agent orient itself or walk a human through a change |
| Quick flow                  | `bmad-build`                                                                                                                                   | Handle small, well-scoped work outside the full phased path |
| Iteration and correction    | `bmad-correct-course`, `bmad-retrospective`                                                                                                   | Re-route, assess impact, or improve after implementation    |
| Project-specific extensions | `engram`, `sng-visual-qa`, `sng-spec-sync`                                                                                                     | Support project conventions or specialized workflows        |

Use the skill that best matches the phase purpose and expected artifact in the installed BMAD version.

If a BMAD version splits a phase across several skills, all required artifacts and gates must still be satisfied before advancing.

## What This Workflow Governs

This workflow governs:

1. Phase intent
2. Phase order
3. Required artifacts
4. Routing rules for new work
5. Minimal Engram usage expectations

This workflow does not govern:

1. The internal step-by-step procedure of each BMAD skill
2. Runtime orchestration, dispatch, or sub-agent contracts
3. Tool-specific implementation details
4. A separate project state engine outside project artifacts

## Source Of Truth

Use this order of authority:

1. Artifacts on disk are the source of truth for requirements, architecture, stories, and implementation state.
2. Engram is the continuity layer for decisions, discoveries, and session memory.
3. If Engram and an artifact disagree, the artifact wins until explicitly updated.

Canonical locations:

1. Foundation context: `docs/project/`
2. Planning artifacts: `_bmad-output/planning-artifacts/`
3. Implementation artifacts: `_bmad-output/implementation-artifacts/`

## Session Start Heuristic

At the start of a session:

1. Read the project key from `.devin/rules/project.md` and call `mem_context(project: "<project key from project.md>")`.
2. Inspect the nearest relevant artifacts on disk.
3. Determine whether the project is freshly initialized, in-progress, or reviewed within the current phase.
4. Infer the active phase from the latest reviewed artifact set.
5. Continue from the most specific reviewed artifact that is closest to execution.

Validation rule:

- Do not infer phase advancement from file existence alone.
- If the project is `greenfield`, no downstream artifacts exist, and `docs/project/` remains mostly scaffold/template content, treat the project as `F0 - freshly initialized`.
- If foundation artifacts contain material project-specific content but do not yet satisfy the exit gate, treat the project as `F0 - foundation in progress`.
- Only treat Foundation as reviewed when its reviewed checklist is satisfied.

Guiding rule:

- Never treat Engram as the primary cursor of phase state.
- Use artifacts to determine where the project really is.

## Phase Request Rule

**MANDATORY**: Before responding to any user request that mentions a phase (e.g., "start phase 0", "run F1", "go back to phase X", "what phase are we in"):

1. Call `mem_context` with the project key.
2. Inspect all three canonical artifact locations on disk.
3. Determine the real current phase from artifacts.
4. Only then respond — either confirming the request makes sense or surfacing the contradiction.

Never answer a phase-related request based on assumptions. The project may already be far ahead of what the user says.

## Reviewed Artifact Definition

An artifact is considered reviewed when:

1. It exists on disk.
2. It is sufficiently complete for its purpose.
3. It has no critical placeholders or unresolved gaps.
4. The user or team accepts it as the basis for continuing.

Scaffold/template interpretation:

- A `docs/project/` artifact remains scaffold/template when it is still dominated by instructional text, example-only content, unchecked template checklists, or empty sections without project-specific decisions.
- Scaffold/template artifacts count as existing Foundation inputs, but not as reviewed evidence for advancing beyond `F0 - freshly initialized`.

## Reviewed Checklist By Phase

Use these as minimum exit-check heuristics so that "reviewed" does not depend only on momentary judgment.

| Phase                        | Minimum reviewed checklist                                                                                                                    |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| F0 — Foundation              | Foundation docs exist; required sections are materially filled; no critical gaps block planning                                               |
| F1 — Analysis                | Discovery outputs exist; they are sufficient to support planning; no major unanswered question blocks the PRD                                 |
| F2 — Planning                | `prd.md` exists; it is aligned with foundation artifacts; no critical TBDs or contradictions block solutioning                                |
| F2 -> F3 — Technical handoff | If used, the technical handoff artifact produced by `bmad-spec` reflects the reviewed planning inputs and is accepted as a recommended basis for solutioning |
| F3 — Solutioning             | Architecture and epics exist; they trace to planning artifacts and to the reviewed technical handoff when one is used; implementation can start from concrete reviewed execution units |
| F4 — Implementation          | The active story exists; the story has enough context to implement safely; review and test expectations are clear for the work being executed |

## Conceptual Phases

### Phase 0 — Foundation

Purpose:

- Establish business, domain, technical, UX, quality, security, and scope foundations.
- Distinguish a freshly scaffolded project from a materially worked foundation without advancing phase until the exit gate is met.

Artifacts:

- `docs/project/1.vision.md` through `docs/project/12.scope.md`

Exit gate:

- Foundation documents exist, are coherent enough to proceed, and have been reviewed.

F0 interpretation rule:

- `F0 - freshly initialized`: the project has been scaffolded, but foundation artifacts are still mostly scaffold/template content.
- `F0 - foundation in progress`: foundation artifacts contain material project-specific content, but the exit gate is not yet satisfied.
- `F0 - foundation reviewed`: foundation artifacts satisfy the reviewed checklist and planning may begin.

Engram usage:

- Save only when a foundation decision is revisited with non-obvious tradeoffs or when a foundation constraint affects a later phase in a non-obvious way.

### Phase 1 — Analysis

Purpose:

- Explore the problem space before formal planning.

Typical outputs:

- Product brief
- Market, domain, or technical research
- Brainstorming outputs

Exit gate:

- Discovery outputs are sufficient to support planning and have been reviewed.

Project rule:

- In this project, Phase 1 is mandatory for greenfield work, even if some BMAD versions model analysis as optional.

Engram usage:

- Save validated assumptions, rejected assumptions, and findings that materially change scope, constraints, or direction.

### Phase 2 — Planning

Purpose:

- Define what will be built and for whom.

Core artifact:

- `_bmad-output/planning-artifacts/prd.md`

Exit gate:

- The PRD exists, is aligned with the foundation, and has been reviewed.

Engram usage:

- Save only when planning reveals contradictions in earlier artifacts or forces a previously unclear scope decision.

### Transition — Technical Handoff

Purpose:

- Distill the reviewed planning artifacts into the technical contract used by solutioning.

Core artifact:

- `_bmad-output/implementation-artifacts/SPEC.md` or the equivalent technical handoff artifact created by `bmad-spec`

Exit gate:

- If the technical handoff is used, its artifact should be aligned with the reviewed planning inputs and reviewed before it is used as input to solutioning.

Project rule:

- In this project, the `bmad-spec` handoff is optional but strongly recommended between Planning and Solutioning.

Operational guidance:

- Suggest the `bmad-spec` handoff before Solutioning when PRD or UX complexity, ambiguity, or cross-functional coordination would benefit from a technical contract.

Engram usage:

- Save only when the handoff introduces non-obvious technical constraints, clarifies ambiguity that affects later implementation, or records a discarded interpretation that matters later.

### Phase 3 — Solutioning

Purpose:

- Define how the planned work will be built and decomposed, using the reviewed technical handoff when one exists.

Core artifacts:

- `_bmad-output/planning-artifacts/architecture.md`
- `_bmad-output/planning-artifacts/epics.md`

Optional supporting artifacts:

- `_bmad-output/implementation-artifacts/SPEC.md` or the equivalent reviewed handoff artifact
- `AGENTS.md` context block produced by `bmad-project-context`
- readiness report
- implementation-ready story artifacts if the installed BMAD version creates them here

Exit gate:

1. Architecture exists and traces to planning artifacts.
2. If a reviewed technical handoff artifact exists, architecture should trace to it as well.
3. Epics decompose the work into execution units.
4. Implementation can start from concrete, reviewed artifacts.
5. If the installed BMAD version includes a readiness validation gate, that gate must be satisfied before implementation begins.

Engram usage:

- Save architectural decisions with tradeoffs.
- Save technical conventions that implementation must follow.
- Save discarded alternatives when the reason matters for future work.

### Phase 4 — Implementation 

Purpose:

- Execute approved work one implementation-ready story at a time.

Typical artifacts:

- story files
- sprint status or planning artifacts
- code changes
- test artifacts
- review outputs

Minimum execution prerequisites:

1. There is at least one concrete story artifact with enough context to implement.
2. If the installed BMAD version uses story states, the execution unit is in a valid implementation-ready state (for example a `stories.yaml` entry dispatched to `bmad-build`, or a legacy status such as `ready-for-dev`).
3. If the installed BMAD version uses sprint planning or status tracking, the implementation state has been initialized.

Execution rule:

1. Do not implement from ideas, chats, PRD text, or architecture notes alone.
2. Implement only from a concrete story or equivalent implementation-ready artifact.
3. If a story state system exists, the story must be in a valid ready state before work starts.
4. If the BMAD version separates create, validate, develop, and review, respect those lifecycle steps.

Engram usage:

- Save completed stories.
- Save bugs with root cause and fix.
- Save patterns, conventions, and gotchas discovered during implementation.

### ATDD Gate — mandatory for implementation stories

The per-story test lifecycle is lean: tests live in code and evidence lives in the spec — the artifact `bmad-build`
(or `bmad-build-auto`) produces in its plan step (`status:` frontmatter, `## Tasks & Acceptance`, and a read-only
`<frozen-after-approval>` or `<intent-contract>` block).

#### Required sequence

| Step           | Purpose                                                                                                     | Skill                                                      | Exit condition                                                                                                                                                   |
| -------------- | ----------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1. Plan spec   | Investigate and write the spec, then pause after planning ("approve and stop" in `bmad-build`, or halt at `ready-for-dev` in `bmad-build-auto`) | `bmad-build` / `bmad-build-auto` (plan step)               | Spec exists with `status: ready-for-dev`; for epic stories the sprint status key is also `ready-for-dev`                                                           |
| 2. ATDD        | Turn every acceptance criterion into a red-phase acceptance test before any production code                 | `sng-atdd`                                                 | Each `runtime` criterion has a skipped test verified red for the right reason, committed on its own before any production code, or the spec records `ATDD: waived` |
| 3. Implement   | Build the spec and activate its ATDD tests                                                                  | `bmad-build` / `bmad-build-auto` (implement step)          | No `ATDD red phase (` marker remains and all tests pass                                                                                                           |
| 4. Review      | Code review plus ATDD trace check and test hygiene                                                          | `bmad-code-review`                                         | Findings are fixed, deferred with owner/expiry, or explicitly waived                                                                                               |
| 5. Close       | Decide spec status and merge readiness                                                                      | Spec + sprint status                                       | Spec is `done` only when review findings are resolved or formally waived                                                                                           |

#### Rules

1. **No separate test documents.** Per-spec test evidence lives in the spec: the `## ATDD` section (written by `sng-atdd`) and `## Implementation Notes` / `## Auto Run Result` (written by `bmad-build` / `bmad-build-auto`). Do not create test reports or archives under `_bmad-output/`.
2. **ATDD only before implementation.** A red phase cannot be produced once the code exists. If a spec reaches implementation without ATDD, either run `sng-atdd` (nothing implemented yet) or record `ATDD: waived — <owner> — <reason>` in its `## ATDD` section.
3. **Stale specs are fixed before ATDD, not during development.** If the spec's counts, paths or names no longer match the code, `sng-atdd` stops and asks for the spec to be corrected; `bmad-build` / `bmad-build-auto` never rewrites Acceptance Criteria or Execution tasks.
4. **Skipped scaffolds keep the build green.** ATDD tests are committed skipped with the marker `ATDD red phase (<story_key or spec slug>)`; `bmad-build` / `bmad-build-auto` removes every marker as it implements the matching criterion.
5. **Use the correct evidence type:** classify each criterion as `runtime`, `static`, `CI`, `environment`, or `deferred-to: <story>`. Do not create low-value tests solely to prove static wiring or configuration that is better verified by source or configuration checks.
6. **Respect ownership boundaries:** if an acceptance criterion belongs to a later story (for example, CI behavior owned by a pipeline story), mark it as `deferred-to: <story>` instead of silently treating it as complete.
7. **External prerequisites are evidence:** for external dependencies (databases, environments, secrets, services), record the target environment and setup in the spec's notes before interpreting test results.
8. **Where the gate is enforced:** the ATDD gate in `bmad-build` and `bmad-build-auto` and the ATDD trace check and test hygiene in `bmad-code-review` come from `_bmad/custom/bmad-build.toml`, `_bmad/custom/bmad-build-auto.toml`, and `_bmad/custom/bmad-code-review.toml`. `sng-atdd` ships in the project BMad module `tools/bmad-sng/` (see its README); edit it there, never in `.agents/skills/`.

#### Transition for in-flight specs

The gate applies when a spec with acceptance criteria starts implementation from `ready-for-dev`. Specs already `in-progress` or `in-review`/`review` (sprint status) when the gate was adopted continue as they are, without ATDD, and `bmad-code-review` reports them as pre-gate specs instead of flagging a missing `## ATDD`.

#### Minimum Story F4 close checklist

- [ ] Spec artifact is implementation-ready and aligned with the current code.
- [ ] `## ATDD` section exists with acceptance-criterion-to-test rows, or `ATDD: waived` with owner and reason.
- [ ] No `ATDD red phase (` marker remains and the activated tests pass.
- [ ] Code review findings, including the ATDD trace check, are fixed or tracked with owner and expiry.
- [ ] Spec status and sprint status match.

## Phase Entry Checklist

| Phase | Minimum prerequisite                                                                                       |
| ----- | ---------------------------------------------------------------------------------------------------------- |
| F0    | Greenfield start or explicit need to establish foundation                                                  |
| F1    | Foundation reviewed                                                                                        |
| F2    | Discovery outputs reviewed                                                                                 |
| F3    | PRD reviewed; if a technical handoff artifact produced by `bmad-spec` exists, it should also be reviewed |
| F4    | Architecture and execution structure reviewed; at least one implementation-ready story exists              |

## Quick Flow

Quick Flow is allowed only when all of the following are true:

1. The work is a single cohesive user-facing goal.
2. The work does not require new foundation, planning scope, or significant solutioning.
3. Existing project context is sufficient to implement safely.

If Quick Flow reveals scope expansion, ambiguity, or architectural impact, route the work back into the phased workflow immediately.

Quick Flow circuit breaker:

Abort Quick Flow and route back into the phased workflow if any of the following becomes true:

1. A second user-facing scope appears.
2. The work requires changes to requirements, scope, architecture, or technical conventions.
3. The work requires creating or materially updating planning or solutioning artifacts.
4. The change stops being explainable as one cohesive implementation unit.
5. As a secondary warning sign, the work starts touching multiple layers or an unexpectedly wide file set.

## Change Routing

When new work appears during implementation, route it before coding.

| Situation                                           | Route to                                                  |
| --------------------------------------------------- | --------------------------------------------------------- |
| Exploratory work or uncertainty                     | Phase 1                                                   |
| Requirement or scope change                         | Phase 2                                                   |
| Technical structure or convention change            | Phase 3                                                   |
| Work already covered by the active story            | Phase 4                                                   |
| New execution unit not covered by an existing story | Create or update the relevant story before implementation |
| Foundational assumption or scope-boundary change    | Phase 0                                                   |

Only continue implementation after the affected artifact has been updated and reviewed.

### Operational Guidance

Use `Change Routing` as the conceptual decision rule.

- If routing identifies a significant implementation-time change that impacts multiple upstream artifacts, prefer using `bmad-correct-course` to perform structured impact analysis and produce a change proposal before continuing implementation.
- Do not treat `bmad-correct-course` as the only valid mechanism for every routed change.
- For localized or phase-specific work, use the skill or workflow that best matches the routed phase intent in the installed BMAD version.
- Phase advancement and return-to-implementation are still determined by updated artifacts and review gates, not by the name of a specific skill.

### Downstream Re-Review Policy

When work is routed back to an earlier phase, downstream artifacts are not deleted, but they must no longer be treated as reviewed until they are checked again against the updated upstream source.

| Routing move        | Downstream consequence                                                                            |
| ------------------- | ------------------------------------------------------------------------------------------------- |
| F4 -> F3            | Active implementation artifacts require re-review against the updated solutioning artifacts       |
| F4 -> F2            | Solutioning and implementation artifacts require re-review against the updated planning artifacts |
| F3 -> F2            | Solutioning artifacts require re-review after planning changes                                    |
| Any move back to F0 | All later-phase artifacts may require re-review because foundational assumptions changed          |

Guiding rule:

- Treat downstream artifacts as pending re-review, not as automatically invalid or deleted.

## Engram Role

Use Engram to preserve:

1. Decisions with tradeoffs
2. Discoveries and gotchas
3. Bugs and root causes
4. Patterns and conventions
5. Session continuity

Do not use Engram as:

1. The primary state engine of the workflow
2. The authoritative phase cursor
3. A replacement for required project artifacts

## Engram Usage By Phase

| Phase                        | Engram mode               | Save when                                                                                                              |
| ---------------------------- | ------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| F0 — Foundation              | Significant events only   | A foundation decision is revisited with meaningful tradeoffs or a non-obvious foundation constraint affects later work |
| F1 — Analysis                | Significant events only   | Discovery validates or rejects a major assumption, or changes expected scope or direction                              |
| F2 — Planning                | Significant events only   | A contradiction or unplanned scope decision appears while shaping the PRD                                              |
| F2 -> F3 — Technical handoff | Significant events only   | The handoff introduces non-obvious technical constraints, resolves ambiguity that affects implementation, or records a discarded interpretation that matters later |
| F3 — Solutioning             | Proactive important saves | Architecture decisions, implementation conventions, discarded alternatives, readiness-relevant discoveries             |
| F4 — Implementation          | Proactive important saves | Completed stories, bugs, patterns, and stack gotchas                                                                   |

## Anti-Goals

This workflow must not evolve into:

1. A runtime orchestrator with hidden state
2. A second source of truth beside project artifacts
3. A duplicate of the internal logic already owned by BMAD skills
4. A process that blocks progress because memory and execution are over-coupled

## Design Principle

Keep the system legible.

- Workflow rules define the frame.
- Artifacts define the state.
- Skills do the work.
- Engram preserves continuity.

If a new mechanism makes those boundaries less clear, it probably does not belong in the workflow.
