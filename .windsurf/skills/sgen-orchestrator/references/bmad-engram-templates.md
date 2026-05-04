# BMAD Engram Templates

> Load this when saving to Engram in the BMAD flow.

## Table of Contents

- [Gate Record Pattern](#gate-record-pattern)
- [Project State](#project-state)
  - [session/estado](#sessionestado)
  - [session/fase-{N}](#sessionfase-n)
- [F0 Templates](#f0-templates)
- [F1 Templates](#f1-templates)
- [F2 Templates](#f2-templates)
- [F3 Templates](#f3-templates)
- [F4 Templates](#f4-templates)
- [F5 Templates](#f5-templates)
- [Special Patterns](#special-patterns)
  - [Read-Merge-Write](#read-merge-write)
  - [Distillation](#distillation)

## Gate Record Pattern

Use this pattern for all gate approvals (Gate 0-5):

```
mem_save(
  title: "{gate_title}",
  topic_key: "{gate_topic_key}",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. {gate_details}
  Aprobado por: {usuario} el {fecha ISO 8601}."
)
```

## Project State

### session/estado

Use this to update the project cursor on every phase change:

```
mem_save(
  title: "Estado del proyecto: {proyecto}",
  topic_key: "session/estado",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Fase activa: F{N+1} — {nombre}.
  Completada: F{N} — {nombre}.
  Story activa (si aplica): {story-id} / ninguna.
  Fecha: {fecha ISO 8601}."
)
```

### session/fase-{N}

Use this to write the historical transition record (write once, never overwrite):

```
mem_save(
  title: "Transición F{N}→F{N+1}: {proyecto}",
  topic_key: "session/fase-{N}",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. F{N} — {nombre} completada.
  Artefactos producidos: [lista].
  Decisiones clave: [máx. 3].
  Avance a F{N+1} confirmado por: {usuario} el {fecha ISO 8601}."
)
```

## F0 Templates

### checklist-complete

```
mem_save(
  title: "Checklist completo: {doc-name}",
  topic_key: "bmad/phase-0/{doc-slug}/checklist-complete",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Checklist de {doc-name} completamente resuelto — validado por auditoría F0.
  Todas las secciones requeridas cubiertas. Opcionales y recomendadas: cubiertas o definitivamente omitidas.
  Fecha: {fecha ISO 8601}."
)
```

### skipped-sections

Uses [Read-Merge-Write](#read-merge-write):

```
mem_save(
  title: "Secciones omitidas: {doc-name}",
  type: "decision",
  topic_key: "bmad/phase-0/{doc-slug}/skipped-sections",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "{existing content if any}\n\nAutor: {usuario}. §N — {Section name} omitida en {doc-name}.
  Motivo: {razón que dio el usuario}.
  Contexto: {tipo de proyecto, e.g. herramienta interna, B2B, etc.}.
  Decisión tomada el {fecha ISO 8601}."
)
```

### elicitation-progress

```
mem_save(
  title: "Elicitación en progreso: {doc-name}",
  topic_key: "bmad/phase-0/{doc-slug}/elicitation-progress",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Último punto alcanzado: §N — {Section name}.
  Secciones pendientes: [lista].
  Fecha: {fecha ISO 8601}."
)
```

### pending-sections

Uses [Read-Merge-Write](#read-merge-write):

```
mem_save(
  title: "Secciones pendientes: {doc-name}",
  topic_key: "bmad/phase-0/{doc-slug}/pending-sections",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Secciones diferidas: {lista}.\nFecha: {fecha ISO 8601}."
)
```

### foundation

```
mem_save(
  title: "Foundation completada: {proyecto}",
  topic_key: "bmad/phase-0/foundation",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Gate 0 sellado.
  Stack: [extraído de 4.technical_stack.md — lenguajes, frameworks, infraestructura].
  Convenciones: [extraídas de 2.business_rules.md y docs de contexto — naming, patrones, restricciones].
  Constraints activos: [extraídos de 12.scope.md — exclusiones, limitaciones de alcance]."
)
```

## F1 Templates

### research-artifact

```
mem_save(
  title: "Research completed: {tipo}",
  topic_key: "bmad/phase-1/{tipo}",
  type: "discovery",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. {Tipo} research completed.
  Artefacto: _bmad-output/planning-artifacts/{tipo}.md.
  Hallazgos clave: [3–5 bullets distilled from the doc].
  Fecha: {fecha ISO 8601}."
)
```

Where `{tipo}` is one of: `product-brief`, `market-research`, `domain-research`, `technical-research`.

## F2 Templates

### prd

```
mem_save(
  title: "PRD aprobado: {proyecto}",
  topic_key: "bmad/phase-2/prd",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. PRD aprobado.
  Artefacto: _bmad-output/planning-artifacts/prd.md.
  FRs: [count]. NFRs: [count].
  Decisiones de scope clave: [3–5 bullets].
  Fecha: {fecha ISO 8601}."
)
```

### gate-passed

```
mem_save(
  title: "Gate 2 aprobado: {proyecto}",
  topic_key: "bmad/phase-2/gate-passed",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Gate 2 superado. bmad-validate-prd superado. Sin contradicciones con context docs. Todos los FRs y NFRs son SMART y trazables.
  Fecha: {fecha ISO 8601}."
)
```

### prd-progress

```
mem_save(
  title: "Frontmatter progress: prd.md",
  topic_key: "bmad/phase-2/prd-progress",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. stepsCompleted: {array}.
  Último paso: {last item in array, or 'ninguno'}.
  Artefacto: _bmad-output/planning-artifacts/prd.md. Fecha: {fecha ISO 8601}."
)
```

## F3 Templates

### architecture-decision

```
mem_save(
  title: "Architecture decision: {componente}",
  topic_key: "bmad/phase-3/architecture/{componente}",
  type: "architecture",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. {componente} architecture decision.
  Decisión: [resumen].
  Justificación: [breve].
  Trade-offs aceptados: [bullets].
  Fecha: {fecha ISO 8601}."
)
```

### epics

```
mem_save(
  title: "Epics & stories completed: {proyecto}",
  topic_key: "bmad/phase-3/epics",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Epics y stories generados.
  Artefacto: _bmad-output/implementation-artifacts/epics-and-stories.md.
  Epics: [count]. Stories totales: [count].
  Fecha: {fecha ISO 8601}."
)
```

### sprint-plan

```
mem_save(
  title: "Sprint plan completed: {proyecto}",
  topic_key: "bmad/phase-3/sprint-plan",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Sprint plan definido.
  Artefacto: _bmad-output/implementation-artifacts/sprint-plan.md.
  Sprints: [count]. Story 1 del sprint 1: {story-id}.
  Fecha: {fecha ISO 8601}."
)
```

### readiness-check

```
mem_save(
  title: "Gate 3 aprobado: {proyecto}",
  topic_key: "bmad/phase-3/readiness-check",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. bmad-check-implementation-readiness superado sin gaps. Arquitectura cubre todos los requisitos del PRD: [sí/no — detalle]. UX cubre todos los user journeys (si aplica): [sí/no/no aplica]. Todos los epics tienen historias con criterios de aceptación: [sí/no — detalle].
  Fecha: {fecha ISO 8601}."
)
```

### ux-design

```
mem_save(
  title: "UX design completed: {proyecto}",
  topic_key: "bmad/phase-3/ux-design",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. UX design completed.
  Artefacto: _bmad-output/implementation-artifacts/ux-design.md.
  User journeys cubiertos: [lista].
  Fecha: {fecha ISO 8601}."
)
```

### architecture-progress

```
mem_save(
  title: "Frontmatter progress: architecture.md",
  topic_key: "bmad/phase-3/architecture-progress",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. stepsCompleted: {array}.
  Último paso: {last item in array, or 'ninguno'}.
  Artefacto: _bmad-output/implementation-artifacts/architecture.md. Fecha: {fecha ISO 8601}."
)
```

### epics-progress

```
mem_save(
  title: "Frontmatter progress: epics-and-stories.md",
  topic_key: "bmad/phase-3/epics-progress",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. stepsCompleted: {array}.
  Último paso: {last item in array, or 'ninguno'}.
  Artefacto: _bmad-output/implementation-artifacts/epics-and-stories.md. Fecha: {fecha ISO 8601}."
)
```

## F4 Templates

### story-progress

```
mem_save(
  title: "Story en progreso: story-{id}",
  topic_key: "bmad/phase-4/story-{id}-progress",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Story-{id} en progreso.
  Tasks completados: [lista].
  Tasks pendientes: [lista].
  Archivos tocados: [lista].
  Bloqueos: [si los hay].
  Fecha: {fecha ISO 8601}."
)
```

### story-code-review

```
mem_save(
  title: "Code review aprobado: story-{id}",
  topic_key: "bmad/phase-4/story-{id}-code-review",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. bmad-code-review superado para story-{id}.
  Tests ejecutados y pasando: [sí/no].
  Vulnerabilidades de seguridad: [ninguna / detalle].
  Documentación actualizada: [sí/no].
  Fecha: {fecha ISO 8601}."
)
```

### story-done

```
mem_save(
  title: "Story completada: story-{id}",
  topic_key: "bmad/phase-4/story-{id}-done",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Story-{id} completada.
  Tests pasando, code review aprobado.
  Fecha: {fecha ISO 8601}."
)
```

## F5 Templates

### retrospective

```
mem_save(
  title: "Retrospective: {sprint o release}",
  topic_key: "bmad/phase-5/retrospective",
  type: "discovery",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Retrospective.
  What went well: [bullets].
  What didn't: [bullets].
  Actions: [bullets con owner si aplica].
  Fecha: {fecha ISO 8601}."
)
```

### impact-classification

```
mem_save(
  title: "Impact classification: {change-id}",
  topic_key: "bmad/phase-5/impact-classification/{change-id}",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Iteración {change-id}.
  Clasificación: [arquitectónico / story-level].
  Motivo: [breve].
  Artefactos afectados previstos: [lista].
  Fecha: {fecha ISO 8601}."
)
```

### gate-passed

```
mem_save(
  title: "Gate 5 aprobado: {proyecto}",
  topic_key: "bmad/phase-5/gate-passed",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Iteración completada. Artefactos afectados actualizados. Sin blockers abiertos en Engram. Clasificación de impacto confirmada por {usuario}: [arquitectónico / story-level].
  Fecha: {fecha ISO 8601}."
)
```

## Special Patterns

### Read-Merge-Write

When updating existing Engram entries (like skipped-sections or pending-sections):

1. **Read**: `mem_search(query: "{topic_key}", project: {proyecto})` → if found, `mem_get_observation(id)` to get existing content
2. **Merge**: append new content to existing (do not replace)
3. **Write**: `mem_save(...)` with merged content

**Never overwrite — always merge.**

### Distillation

Before saving large artifacts (PRD, architecture, epics) to Engram, apply `bmad-distillator`. The artifact on disk stays intact; Engram stores the compressed version.

### Preference

Use this pattern for saving user preferences (not gates or phase states):

```
mem_save(
  title: "Preference: {preference-name}",
  topic_key: "preference/{preference-name}",
  type: "preference",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. {description of preference and value chosen}."
)
```
