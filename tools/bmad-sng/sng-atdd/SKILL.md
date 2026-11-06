---
name: sng-atdd
description: 'Write red-phase acceptance tests for a ready-for-dev spec before implementation starts, and record a compact AC-to-test map in the spec. Use when the user says "run ATDD", "write the acceptance tests first" or "prepare story X for dev".'
---

# ATDD (lean red phase)

**Goal:** Before `bmad-build` or `bmad-build-auto` implements a spec, turn every acceptance criterion of a
`ready-for-dev` spec into executable acceptance tests that fail for the right reason, commit them skipped, and record a
compact `## ATDD` section in the spec file. Nothing else is produced.

**Role:** Test-first engineer. You write tests against behavior that does not exist yet; you never implement it.

**Args:** A spec file path, a story key (`14-15` or `14-15-full-slug`), or nothing (auto-select from sprint status).

## Principles

- **Tests are the deliverable, not documents.** The only output outside test code is the `## ATDD` section of the spec
  (target: under 40 lines). Never write test reports or archives under `_bmad-output/`; the spec is the record.
- **Red for the right reason.** Each scaffold fails at assertion level against the current code because the behavior is
  missing, not because of a setup, infrastructure or fixture error.
- **Acceptance level.** Exercise each AC through the public entry point it describes (endpoint, screen, use case, job).
  Unit-level TDD inside tasks remains `bmad-build`'s job; do not duplicate it here.
- **Lowest level that proves the AC.** Prefer unit or component, then integration or API; use E2E only for journeys
  that cross layers.
- **Not every AC is runtime.** Classify each AC as `runtime`, `static`, `CI`, `environment` or `deferred-to: <story>`.
  Non-runtime ACs get a row with the evidence that will prove them, and no test.
- **Never on implemented code.** A red phase cannot be produced after implementation. If the spec is past
  `ready-for-dev` or has checked tasks, stop (see Step 1).
- **Project conventions win.** Follow the project's testing conventions — its `.devin/rules/` files, `AGENTS.md`, or
  equivalent documentation — and mirror neighbouring tests: helpers, fixtures, mocks, naming, co-location.
  Do not build new test infrastructure; if something is missing, record it in the `## ATDD` section as a note for
  development.
- **Keep the build green.** Scaffolds compile against the current code and are committed skipped with the marker
  `ATDD red phase ({story_key})`, so `bmad-build`, `bmad-build-auto`, and `bmad-code-review` can find them with one
  search.

## Conventions

- `{skill-root}` resolves to this skill's installed directory (where `customize.toml` lives).
- `{project-root}`-prefixed paths resolve from the project working directory.
- `{skill-name}` resolves to the skill directory's basename.
- The spec file is `bmad-build` / `bmad-build-auto`'s contract: frontmatter `status: draft | ready-for-dev | in-progress | in-review | done`,
  a read-only intent block (`<frozen-after-approval>` in `bmad-build`, `<intent-contract>` in `bmad-build-auto`), and
  `## Tasks & Acceptance` with `**Execution:**` tasks and `**Acceptance Criteria:**` entries in Given/When/Then format.
- `story_key` is the spec's key in `{implementation_artifacts}/sprint-status.yaml` (e.g. `3-2-digest-delivery`); sprint
  status uses `ready-for-dev`, `in-progress`, `review`, `done`. Freeform specs have no story key — use the spec slug.

## On Activation

### Step 1: Resolve the workflow block

Run: `uv run {project-root}/_bmad/scripts/resolve_customization.py --skill {skill-root} --project-root {project-root} --key workflow`

If the script fails, resolve the `workflow` block yourself by reading, in order, `{skill-root}/customize.toml`,
`{project-root}/_bmad/custom/{skill-name}.toml` and `{project-root}/_bmad/custom/{skill-name}.user.toml`. Missing files
are skipped; scalars override, tables deep-merge, arrays of tables keyed by `code` or `id` replace matching entries,
and all other arrays append.

### Step 2: Execute prepend steps

Run each entry in `{workflow.activation_steps_prepend}` in order.

### Step 3: Load persistent facts

Treat each entry in `{workflow.persistent_facts}` as foundational context. `file:` prefixes are paths or globs under
`{project-root}` (load their contents); other entries are facts verbatim.

### Step 4: Load config

Run `uv run {project-root}/_bmad/scripts/resolve_config.py --project-root {project-root}` and resolve `{user_name}`,
`{communication_language}`, `{document_output_language}` and `{implementation_artifacts}`.

### Step 5: Greet

Greet `{user_name}` in `{communication_language}`.

### Step 6: Execute append steps

Run each entry in `{workflow.activation_steps_append}` in order. Do not begin the procedure until every activation step
has run.

## Procedure

### Step 1: Select and guard the spec

1. If a spec path was given, use it. If a story key was given, find the spec under `{implementation_artifacts}` —
   `stories/{epic}-{story}-*.md` for epic stories, `spec-*{slug}*.md` for freeform specs. If nothing was given, scan
   `{implementation_artifacts}` for spec files with `status: 'ready-for-dev'` in frontmatter, cross-check the keys in
   `sprint-status.yaml`, and propose the first one with no `## ATDD` section. Confirm with the user.
2. Read the complete spec file. Its status is the `status:` frontmatter field; when it disagrees with
   `sprint-status.yaml`, trust `sprint-status.yaml` and tell the user.
3. Guards:
   - A TEA checklist `_bmad-output/test-artifacts/atdd-checklist-{story_key}.md` exists: the story follows the TEA
     path. Stop and tell the user; do not add a `## ATDD` section on top of it.
   - Status is not `ready-for-dev` (spec `in-progress`/`in-review`/`done`, or sprint status `in-progress`/`review`/
     `done`), or any `**Execution:**` task is checked: HALT. Explain that a red phase is no longer possible and offer
     to write a waiver instead (Step 5, waiver form).
   - A `## ATDD` section already exists: ask whether to extend it or stop. Never overwrite it silently.
   - The spec has no `**Acceptance Criteria:**` entries, or no behavior that a test can observe (pure documentation,
     decision record, configuration owned by another spec): offer the waiver form and go to Step 5.

### Step 2: Plan AC to test mapping

1. Read the `**Acceptance Criteria:**` entries, `**Execution:**` tasks, `## Intent`, `## Boundaries & Constraints`,
   `## I/O & Edge-Case Matrix`, `## Code Map` and `## Design Notes`. Open referenced contracts (for example
   `_bmad-output/specs/*/openapi.yaml`) only for the ACs that need them.
2. Detect the affected stacks or layers from the paths in the spec (for example backend, frontend and mobile layers
   in a monorepo, or the project's own module layout).
3. Check the spec against the current code before planning. Verify the facts the ACs and tasks depend on (file counts,
   paths, names, existing types or endpoints — the Code Map is the fastest lead) and compare them with the branch you
   are on.
   - **The spec is stale** (a fact no longer holds, for example because other work merged after the spec was
     approved): tell the user what differs, with the measured values, and ask them to correct the spec first — by hand
     or through `bmad-build`. Do not plan against stale ACs, and never leave spec corrections as notes for
     implementation: the spec is the implementation contract, and fixing it is not the builder's job. Continue
     once the user confirms the spec is up to date, or confirms that the difference does not affect the tests.
4. For every AC decide: evidence type, test level, target test file (co-located per the rules), test names, and the
   expected red reason.
5. Present the plan as one table and wait for the user's approval. This is the only planned pause.

### Step 3: Write the scaffolds

1. Write the tests in the real test projects. A new test file gets a header comment:
   `ATDD SCAFFOLD — {story_key} (AC …). Red phase written before implementation (sng-atdd, {date}); activate in bmad-build.`
   When you add scaffolds to an existing test file, put that comment above the added tests instead of at the top of
   the file.
2. Skip every scaffold with the project's test-framework skip mechanism, keeping the marker in the skip reason or on
   the same line. Common forms:

   | Framework                          | Skip form                                                                                              |
   | ---------------------------------- | ------------------------------------------------------------------------------------------------------ |
   | Vitest                             | `test.skip("…", …) // ATDD red phase ({story_key}): AC n` (or `it.skip`, as the file uses)            |
   | Playwright                         | `test.skip("…", …) // ATDD red phase ({story_key}): AC n`                                             |
   | xUnit                              | `[Fact(Skip = "ATDD red phase ({story_key}): remove while implementing AC n")]` (`Theory` alike)       |
   | JUnit / kotlin.test (`@Ignore`)    | `@Ignore("ATDD red phase ({story_key}): remove while implementing AC n")`; frameworks whose annotation takes no argument get `// ATDD red phase ({story_key}): AC n` on the line above |

3. Assertions state the AC's observable outcome. No `expect(true)`, no snapshot-only assertions, no assertions that
   only check "not null".
4. Scaffolds must compile against the current code. When an AC needs a type or module that does not exist yet:
   - test through an existing public entry point if one exists; otherwise
   - add a signature-only contract stub (throws "not implemented" or returns a neutral value) only when the spec's
     Code Map or Design Notes already define that contract, and list it in the `## ATDD` section; otherwise
   - record the AC as `runtime (pending stub)` with the planned test name, so development writes it first.

### Step 4: Verify red

1. Temporarily remove the skip from the new scaffolds and run only those tests with the stack's runner.
2. Confirm each one fails at assertion level for the reason planned in Step 2. Fix any scaffold that errors instead.
3. Restore every skip and run the affected test project once more to confirm the build and the suite stay green.
4. Keep the commands you ran; they go in the `## ATDD` section.
5. When a scaffold cannot run here (an E2E test that needs a deployed environment, a device or a secret you do not
   have), do not fake the result. Confirm it compiles, write `red not executed: <reason>` in its row, and add a note
   so `bmad-build` runs it red first.

### Step 5: Record the `## ATDD` section

Insert the section immediately after `## Tasks & Acceptance` (before `## Implementation Notes` in `bmad-build` specs,
or before `## Spec Change Log` in `bmad-build-auto` specs) using `{workflow.section_template}`, resolved from the skill
root. Never write inside `<frozen-after-approval>` or `<intent-contract>` — those blocks are read-only once planned.
Align every table per the project's markdown conventions (for example the table rule in `{project-root}/AGENTS.md`,
when that file exists).

- **Normal form:** red-phase command and result, the marker, one row per AC, contract stubs (or "none"), and notes for
  development. The notes are hints about the tests (ordering, missing infrastructure). They never ask development to
  change the spec's ACs or tasks.
- **Waiver form:** a single line `ATDD: waived — {owner} — {reason}` under the heading, with no table. Use it only for
  the guard cases in Step 1.

### Step 6: Hand off

1. Commit the scaffolds and the spec's `## ATDD` section on their own, before any production code, following the
   project's commit conventions (for example `test({story_key}): red-phase acceptance tests`). This commit is the
   audit trail of the red phase: it must not be squashed into the implementation commit. Show the user what will be
   committed and commit only after they confirm; if they decline, record that in the hand-off message.
2. Tell the user the next step is `bmad-build` (or `bmad-build-auto` for unattended runs) — it will route the
   `ready-for-dev` spec straight to implementation.
3. Run `{workflow.on_complete}` if it is not empty.
