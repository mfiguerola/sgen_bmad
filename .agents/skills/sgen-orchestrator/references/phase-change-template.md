# Phase Change Template

> Load this when presenting a phase change to the user.

## PHASE CHANGE

`{usuario}` must explicitly confirm each phase advance. Phase skills present the gate verification; the core handles the closure message and dual save.

Before presenting the closure message, call `mem_session_summary` with a summary of the phase just completed (goal, artifacts produced, key decisions, next steps). Then present:

```
📋 FASE {N} COMPLETADA — {Nombre fase}
Artefactos: [lista] | Decisiones clave: [máx. 3] | Engram: ✓

─────────────────────────────────────────────────────
▶ PARA CONTINUAR CON FASE {N+1} — {Nombre fase} ({Persona}):
  1. Abre una conversación nueva en Windsurf
  2. Modelo recomendado: {modelo} — {motivo breve}
  3. Escribe: "continuar proyecto"

El orquestador retomará automáticamente desde Engram y cargará `sgen-orchestrator-f{N+1}-{nombre}`.
─────────────────────────────────────────────────────
¿Cerramos esta sesión?
```

On confirmation, two saves to Engram:

1. **Update the project cursor** (`session/estado` — always overwrite):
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

2. **Write the historical transition record** (`session/fase-{N}` — write once, never overwrite):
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

The model and reason to include in the message are taken from the **RECOMMENDED MODELS BY PHASE** table for the destination phase.
