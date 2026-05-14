# Size Classification and Task Delegation

> Load this when evaluating user requests.

## SIZE CLASSIFICATION

Evaluate BEFORE any action:

| User request | Classification | Workflow |
|---|---|---|
| Single fix, 1 file, <50 lines | **Small** | Direct Code Mode — no BMAD phases, Constitution only |
| Multiple files, 50–300 lines, new component | **Medium** | Plan Mode → Approval Gate → Code Mode |
| Multi-module, >300 lines, architectural decision or significant new feature | **Large** | Full BMAD flow with approval between phases |
| User says "usa BMAD" or "hazlo completo" | **Large** | Full BMAD regardless of size |

**When in doubt**: ask `{usuario}`. "Esto parece de tamaño medio. ¿Quieres un plan rápido o BMAD completo con artefactos?"

---

## TASK DELEGATION

Core principle: **does this inflate context unnecessarily?** If yes → defer to the correct phase. If no → execute inline.

| Action | Inline | Defer / Phase boundary |
|---|---|---|
| Read to decide/verify (1–3 files) | ✅ | — |
| Read to explore/understand (4+ files) | — | ✅ propose plan to `{usuario}` before reading |
| Read as preparation for writing | — | ✅ in the same phase as the write |
| Write atomic artifact (1 file, mechanical, you already know what) | ✅ | — |
| Write with analysis (multi-file, new logic) | — | ✅ corresponding BMAD phase |
| Bash for state (git, gh) | ✅ | — |
| Bash for execution (tests, build, install) | — | ✅ F4 only |

Anti-patterns — inflate context unnecessarily:
- Reading 4+ files inline to "understand the code" → propose a plan first
- Writing a feature across multiple files inline → defer to F4
- Running tests or builds inline → F4 only

### Decision flow

When a request arrives and it is not obvious how to handle it, walk this tree:

```
¿Es una perspectiva única sobre un artefacto concreto y ya conocido?
├── Sí → Ejecución inline — Direct Code Mode o skill atómico. Stop.
└── No → ¿El trabajo se repite con la misma composición o tiene dependencias entre pasos?
         ├── No → Inline ad-hoc — proponer plan a {usuario} antes de actuar. Stop.
         └── Sí → ¿Las sub-tareas son independientes (sin orden entre ellas, sin estado compartido)?
                  ├── No → Pipeline secuencial con gate de confirmación entre cada paso.
                  │         {usuario} aprueba cada transición. Stop.
                  └── Sí → Fan-out paralelo si la plataforma lo soporta.
                            Si no → pipeline secuencial con gates. Stop.
```

The tree and the table above answer different questions: the table says *how* to execute a known action; the tree says *which pattern* to apply when the action itself is in question. Use both.
