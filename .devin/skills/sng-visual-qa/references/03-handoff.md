# Phase 4 — Findings Handoff (post-report, conditional-mandatory)

**You are executing Phase 4 of the sng-visual-qa skill.**

This phase runs **after** the HTML file has been written and the completion line has been sent.
It is the only phase that produces additional chat output.

---

## Trigger condition

Execute this phase **only if** there is at least one finding with confidence **ALTA or MEDIA** in the report — regardless of cause (IMPL_ERROR, DATA_MISMATCH, BROWSER_LIMIT, or any other). Findings in the **Low Confidence block** (confidence BAJA) are excluded. If every finding is BAJA confidence, the skill ends after Phase 3.

---

## Step 4.0 — Resolve implementation artifacts path

Read `{project-root}/_bmad/bmm/config.yaml` and extract `implementation_artifacts`. If the file does not exist or the key is absent, default to `_bmad-output/implementation-artifacts`.

Store as `IMPL_ARTIFACTS`.

---

## Execution

1. **Display the full findings list** — in `{communication_language}`, show a numbered list of **all findings with confidence ALTA or MEDIA** (any cause), grouped by zone. Include the cause badge so the user can differentiate IMPL_ERROR from DATA_MISMATCH at a glance:

   ```
   Hallazgos para handoff — [VIEW_NAME]
   ──────────────────────────────────────
   [ZONE-NAME]
     1. VQA-001 · CRÍTICO   · IMPL_ERROR    · [element] — [one-line description]
     2. VQA-003 · NOTABLE   · DATA_MISMATCH · [element] — [one-line description]
   [ZONE-NAME]
     3. VQA-005 · MENOR     · IMPL_ERROR    · [element] — [one-line description]
   ```

   > **Not shown here:** findings in the Low Confidence block (BAJA) — these require DevTools or design spec clarification before they can be actioned.

2. **Ask the user** in `{communication_language}`:

   > "¿Para cuáles quieres preparar el handoff a historia de desarrollo?
   > **[A]** Una historia por hallazgo (todos los de arriba)
   > **[B]** Una historia por zona (agrupa los hallazgos de cada zona)
   > **[C]** Seleccionar hallazgos específicos (indícame los IDs)
   > **[D]** No es necesario, el informe es suficiente"

3. **On user response [D]:** End the skill. No further output.

> **Note on bmad-create-story availability:** If `bmad-create-story` is not available in this environment, present the seed file path to the developer directly and suggest creating the story manually using the seed's template structure.

4. **On user response [A], [B], or [C]:**

   For each unit to process (finding, zone, or selected ID):

   **a) Write a seed file** to `{IMPL_ARTIFACTS}/vqa-[VIEW_NAME]-[DATE]-[SLUG]-seed.md`
   - `SLUG` = finding ID in lowercase for [A]/[C] (e.g., `vqa-003`), or zone slug for [B] (e.g., `header`)
   - Follow the **Seed file format** below
   - Ensure the output directory exists: `mkdir -p {IMPL_ARTIFACTS}`

   **b) Show a handoff prompt** in chat — one copiable block per seed file, following the **Handoff prompt format** below.

5. **After all seed files are written**, show a summary line:

   > "`N` seed(s) creados en `{IMPL_ARTIFACTS}/`. Abre una ventana nueva por cada uno y sigue las instrucciones del bloque de handoff."

---

## Note on epic assignment

FVB seed files are not part of any existing epic in `epics.md`. When `bmad-create-story` processes a seed, it will not find a matching epic/story number automatically. The user must assign an epic and story number in the new window. The seed's `Suggested story key` field provides a starting point, but the final assignment is manual.

---

## Seed file format

Write the file using the `bmad-create-story` template structure. All fields are pre-filled from the finding data. The file is intentionally incomplete — `bmad-create-story` will enrich it with architecture and tech-stack context in the new window.

```markdown
# Story: fix-[element]-[zone-name]

Status: vqa-seed

## Story

As a developer,
I want to correct the visual fidelity of [element] in [zone-name],
so that the browser implementation matches the Figma design spec.

## Acceptance Criteria

1. [element] debe tener [CSS property] con el valor esperado según Figma
2. La salida visual debe coincidir con el diseño de Figma (referencia: figma-current.png)
3. Sin regresiones en elementos adyacentes de [zone-name]

## Dev Notes

- CSS candidato: `[css_candidate]`
- Delta estimado: [delta]
- Figma muestra: [figma_description from finding]
- Browser muestra actualmente: [browser_description from finding]
- Severidad: [CRÍTICO / NOTABLE / MENOR]
- Suggested story key: vqa-[SLUG] (asigna epic_num y story_num según el sprint activo)

### References

- QA Report: [REPORT_PATH] > [VQA-ID]
- Figma screenshot: sng-visual-qa-output/screenshots/figma-current.png
- Browser screenshot: sng-visual-qa-output/screenshots/browser-current.png
```

For grouping mode [B], the `## Acceptance Criteria` and `## Dev Notes` sections list each finding in the zone as a numbered sub-block.

Note: seed file paths should use `{project-root}` prefix if the IMPL_ARTIFACTS path was loaded from `{project-root}/_bmad/bmm/config.yaml`.

---

## Handoff prompt format

Show one copiable block per seed file, in `{communication_language}`.

The prompt must include the seed file path as part of the invocation message — not as a response to a question — so that `bmad-create-story` receives it as direct user input and skips sprint-status auto-discovery.

```
--- HANDOFF [VQA-ID o ZONE-SLUG] ---
Abre una ventana nueva y pega lo siguiente como primer mensaje:

Ejecuta bmad-create-story con este story docs path:
[IMPL_ARTIFACTS]/vqa-[VIEW_NAME]-[DATE]-[SLUG]-seed.md

Corrección visual: [one-line description]. Severidad: [level].
Asigna el número de épica/historia que corresponda al sprint activo.
---
```

---

## Completion

After all chosen seed files are written and the handoff summary line is shown to the user, the skill is complete. No further output. Do not prompt for additional actions.
