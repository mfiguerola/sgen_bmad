# SGEN Orchestrator — BMAD + Engram para Windsurf v0.0.1

Este repositorio contiene la configuración del orquestador SGEN para Windsurf Cascade. Su propósito es dar estructura, trazabilidad y continuidad entre sesiones al flujo de desarrollo basado en la metodología BMAD.

---

## Qué es esto

Cuando trabajas con un agente de IA en un proyecto real, dos problemas aparecen rápido:

1. **El contexto se satura.** El agente carga todo lo que encuentra y empieza a perder coherencia o a mezclar información de fases distintas.
2. **La memoria no persiste.** Cada sesión empieza de cero. El agente no sabe en qué fase estabas, qué decisiones se tomaron ni qué está pendiente.

Este orquestador resuelve ambos problemas combinando dos herramientas:

- **BMAD** — metodología estructurada de desarrollo por fases (Analysis → Planning → Solutioning → Implementation → Iteration)
- **Engram MCP** — capa de memoria persistente que guarda el estado del proyecto entre sesiones

La configuración se divide en dos piezas para no saturar contexto cuando no hace falta:

- **`.windsurf/rules/global_rules.md`** (`trigger: always_on`) — contiene la **Constitución SGEN** (reversibilidad, honestidad, stack, trazabilidad, confidencialidad), las **reglas de comportamiento** (commits convencionales, sin atribución IA, sin build automático, verificación antes de afirmar, proponer alternativas con tradeoffs, una pregunta — una espera), el idioma, las reglas de activación del orquestador, y el **protocolo Engram completo para uso fuera de BMAD** (cuándo buscar memoria, triggers de guardado, formato de `mem_save`, session close, protocolo post-compaction). Se carga siempre.
- **`.windsurf/skills/sgen-orchestrator/SKILL.md`** — contiene el orquestador BMAD completo (fases, gates, routing, protocolo Engram específico de BMAD, modelos recomendados). Se activa solo cuando el usuario inicia o retoma trabajo estructurado ("continuar proyecto", "crea el PRD", "usa BMAD", etc.).

Esto permite hacer preguntas puntuales, dudas o fixes pequeños sin arrastrar el flujo BMAD completo en cada conversación. El protocolo Engram sigue activo siempre porque vive en `global_rules.md`.

---

## Cómo funciona

### Las fases BMAD

El trabajo se organiza en 6 fases secuenciales. Cada una tiene una persona asignada, skills específicos y un gate de calidad que debe superarse antes de avanzar:

| Fase | Nombre | Responsable | Output principal |
|------|--------|-------------|-----------------|
| 0 | Foundation | Mary | 12 context docs en `docs/project/project-context-docs/` |
| 1 | Analysis | Mary | Product Brief, Market Research, Domain Research, Technical Research |
| 2 | Planning | John | PRD validado |
| 2b | UX *(si aplica)* | Sally | UX Design |
| 3 | Solutioning | Winston | Architecture, Epics & Stories, Sprint Plan |
| 4 | Implementation | Amelia | Código, tests, documentación |
| 5 | Iteration | John + Winston | PRD actualizado, correcciones de curso, retrospectivas |

El agente **bloquea el avance a F4** hasta que `bmad-check-implementation-readiness` pasa. No se puede saltar.

Dentro de F4, `bmad-create-story:validate` debe ejecutarse antes de `bmad-dev-story`. Valida que el archivo de story está completo y sin gaps que puedan causar errores en la implementación. Si detecta issues críticos, los corrige antes de proceder.

Al reanudar una story en una sesión nueva o en un batch posterior, el orquestador busca el progreso previo en Engram, lo mergea con el progreso nuevo y guarda el resultado combinado. Nunca sobreescribe — siempre mergea. Esto garantiza que el trabajo de sesiones anteriores no se pierda aunque la conversación se haya cerrado.

### Economía de contexto

Cada fase solo carga los archivos que le corresponden. El agente no lee el PRD completo cuando está implementando una story, ni carga el código cuando está planificando. Esto mantiene el contexto limpio y las respuestas coherentes.

| Fase | Solo carga |
|------|-----------|
| F0 | Codebase existente (brownfield) o nada (greenfield) |
| F1 | `docs/project/project-context-docs/` |
| F2 | Artefactos F1 + context docs |
| F3 | `prd.md` únicamente |
| F4 | Story activa + `architecture.md` |
| F5 | Solo los artefactos afectados por el cambio |

### Persistencia con Engram

El agente guarda automáticamente en Engram los eventos clave: cambios de fase, decisiones de arquitectura, stories completadas, deuda técnica. Al iniciar una sesión nueva recupera el estado y retoma donde lo dejó, sin que tengas que explicarle el contexto de nuevo.

Si Engram no está disponible en el momento de recuperar el estado, el orquestador sigue una jerarquía de recuperación:

1. **Engram disponible** → busca `session/estado` y reconstruye el contexto completo.
2. **Engram no disponible** → lee `_bmad-output/planning-artifacts/` e `_bmad-output/implementation-artifacts/` e infiere la fase activa a partir de los artefactos presentes.
3. **Sin artefactos** → informa al usuario y pregunta desde qué fase arrancar.

Si el estado recuperado de Engram contradice los archivos en disco, los archivos mandan — son la fuente de verdad. Engram se actualiza con lo que se encuentra.

### Inicio de sesión sin fricción

El orquestador obtiene el nombre de usuario y el nombre del proyecto leyendo `.git/config` directamente — sin ejecutar comandos de terminal, sin prompts de aprobación. Cada miembro del equipo usa su propio git config local, y el nombre del proyecto se extrae del remote origin (no de la carpeta local, que puede variar).

A continuación carga el **skill registry** desde Engram (lectura rápida) o desde `.atl/skill-registry.md` como fallback. Si ninguno existe, lanza automáticamente la skill `skill-registry` para generarlo. El registro contiene reglas compactas (5-15 líneas por skill) que el orquestador inyecta en cada sub-agente según el contexto de código y tarea — sin que el sub-agente tenga que leer los SKILL.md individuales. Una vez cargado, se cachea para toda la sesión.

### Integridad de fases y trazabilidad

El orquestador aplica un **pre-flight check** antes de invocar cualquier skill: verifica en Engram y en disco que los prerrequisitos del gate anterior están cumplidos. El bloqueo es proactivo — no espera a que el skill falle.

La granularidad del bloqueo dentro de F3 es completa: no se pueden crear epics sin arquitectura previa, ni hacer sprint planning sin epics. Cada skill de F3 verifica que el anterior existe.

Cuando el gate se aprueba, el orquestador guarda en Engram la aprobación con el nombre del usuario y la fecha — útil para auditoría en equipos con múltiples personas.

**Proyectos brownfield**: si el artefacto existe en disco pero el gate no está sellado en Engram (porque el proyecto se migró desde otra herramienta), el orquestador ofrece registrar el gate retroactivamente con confirmación explícita del usuario. La operación queda registrada con trazabilidad completa.

### Comportamiento en F0

Al activarse, si el directorio `docs/project/project-context-docs/` existe en disco, el orquestador ejecuta una **F0 Validation Audit** automática: recorre cada doc, cruza sus checklists contra Engram, y reporta en un único mensaje las secciones requeridas incompletas (bloquean el avance) y las opcionales o recomendadas sin decisión registrada. Solo pregunta si hay pendientes — si todo está validado, continúa sin interrumpir.

El audit es **incremental**: cuando un doc queda completamente resuelto, el orquestador guarda un flag en Engram. En sesiones posteriores, los docs con flag se saltan sin leer disco — solo se procesan los que aún tienen pendientes. Tras la primera sesión completa de F0, el audit es prácticamente instantáneo.

Si Gate 0 ya está sellado, el mensaje de confirmación solo aparece en fases F0 y F1 — en F2 en adelante se omite silenciosamente, ya que es implícito.

Durante F0 el orquestador no rellena, no infiere, ni asume contenido. Cada sección de cada context doc debe ser respondida explícitamente por el usuario. El comportamiento concreto:

- **Una pregunta a la vez.** Pregunta una sección, espera la respuesta, y solo entonces avanza a la siguiente.
- **Nunca pre-rellena.** No escribe contenido antes de que el usuario haya respondido, ni siquiera como borrador.
- **Las sugerencias están permitidas, las decisiones no.** Puede ofrecer un ejemplo concreto para ayudar a articular la respuesta, pero siempre como opción, nunca como conclusión.
- **Confirmación antes de avanzar.** Después de escribir la sección con la respuesta del usuario, la muestra y pregunta si refleja lo que quería decir. Solo avanza cuando el usuario confirma.

Esto evita que el agente construya documentos de contexto basados en suposiciones que luego contaminan todas las fases siguientes.

### Una conversación por fase, modelo elegido conscientemente

Windsurf Cascade no soporta cambio de modelo dentro de una conversación. Por eso el flujo está diseñado para que **cada fase se ejecute en una conversación nueva**, con el modelo adecuado seleccionado antes de arrancar.

Al completar cada fase, el orquestador muestra un mensaje de transición con instrucciones exactas:

```
📋 FASE 2 COMPLETADA — Planning
Artefactos: prd.md | Decisiones clave: [...] | Engram: ✓

─────────────────────────────────────────────────────
▶ PARA CONTINUAR CON FASE 3 — Solutioning (Winston):
  1. Abre una conversación nueva en Windsurf
  2. Modelo recomendado: Smartest (Opus Thinking / Gemini Ultra)
     → Fase de arquitectura compleja
  3. Escribe: "continuar proyecto"

El orquestador retomará automáticamente desde Engram.
─────────────────────────────────────────────────────
```

Engram mantiene el estado entre conversaciones — no se pierde nada al abrir una sesión nueva.

### Modelos recomendados por fase

| Fase / Tarea | Modelo |
|-------------|--------|
| F0 — Relleno de context docs | Ligero — Flash / Haiku |
| F1 — Analysis (research completo) | Smartest — Opus Thinking / Gemini Ultra |
| F2 — Creación del PRD | Smartest — Opus Thinking / Gemini Ultra |
| F2 — Validación y edición del PRD | Alto razonamiento — GPT High / O-Series |
| F2b — UX Design | Alto razonamiento — GPT High / O-Series |
| F3 — Arquitectura | Smartest — Opus Thinking / Gemini Ultra |
| F3 — Epics, Stories, Sprint Plan | Alto razonamiento — GPT High / O-Series |
| F4 — `bmad-create-story` | Smartest — Opus Thinking / Gemini Ultra |
| F4 — `bmad-create-story:validate` | Ligero — Flash / Haiku |
| F4 — `bmad-dev-story`, code review | Alto razonamiento — GPT High / O-Series |
| F4 — Generación de tests e2e | Competente de código — Kimi K2.5 / Codex / GPT-5.2 |
| F5 — Corrección con impacto arquitectónico | Smartest — Opus Thinking / Gemini Ultra |
| F5 — Retrospectiva, edición PRD | Alto razonamiento — GPT High / O-Series |
| Git, scaffolding, tareas mecánicas | Ligero — Flash / Haiku |

---

## Puntos fuertes respecto a usar BMAD solo

| Aspecto | BMAD nativo | Con este orquestador |
|---------|-------------|----------------------|
| Coordinación de fases | Manual, el usuario decide cuándo avanzar | El orquestador guía y bloquea avances prematuros |
| Qué carga en contexto | Lo que Cascade decide en el momento | Acotado explícitamente por fase |
| Estado entre sesiones | Se pierde al cerrar Windsurf | Persiste en Engram, se recupera al inicio |
| Saltar fases | Posible sin restricción | Bloqueado por pre-flight check antes de cada skill — con escape hatch para proyectos brownfield |
| Guardar decisiones | Solo si el usuario lo pide | Automático en cambios de fase, arquitectura y stories |
| Tamaño de la tarea | Siempre flujo BMAD completo | Proporcional: Small → directo, Medium → plan, Large → BMAD |
| Modo de trabajo | Sin opciones | Interactivo (revisión en cada fase) o Automático (ejecución continua) |
| Modelo por fase | Mismo modelo para todo | Conversación nueva por fase con modelo adecuado |
| Recuperación ante fallos | Empezar de cero | Fallback a artefactos en disco si Engram no está disponible |

---

## Estructura del repositorio

```
.windsurf/
├── rules/
│   └── global_rules.md          # Constitución SGEN + activación del skill + protocolo Engram (always_on)
└── skills/
    ├── sgen-orchestrator/       # Orquestador BMAD completo (invocación por intención)
    ├── skill-registry/          # Genera el registro de skills con reglas compactas (añadido manualmente)
    │   └── skill-resolver.md   # Protocolo de resolución e inyección de skills en sub-agentes
    ├── bmad-agent-analyst/
    ├── bmad-agent-pm/
    ├── bmad-agent-architect/
    ├── bmad-agent-dev/
    ├── bmad-agent-ux-designer/
    └── ...                      # ~40 skills BMAD disponibles

docs/
├── constitucionSGEN.md          # Principios éticos y operativos de SGEN
├── gen-workflow-completo.md     # Referencia del workflow BMAD completo
└── project/
    └── project-context-docs/    # 12 docs de contexto (se crean en F0)

_bmad-output/
├── planning-artifacts/          # PRD, research docs (F1, F2)
└── implementation-artifacts/    # Architecture, UX, Epics, Sprint plan (F3)

.atl/
└── skill-registry.md            # Registro de skills con reglas compactas (generado automáticamente al iniciar sesión)
```

---

## Requisitos

- **Windsurf** con Cascade activado
- **BMAD 6.3.0** — versión de la metodología con la que están escritos los skills de este repositorio
- **Engram MCP** configurado en el workspace (para la persistencia entre sesiones)
- **Git** con remote origin configurado (para la detección automática de usuario y proyecto)

Si Engram no está disponible el flujo sigue funcionando, pero el estado no persiste entre sesiones — el agente usará los artefactos en disco como fallback para inferir la fase activa.

---

## Instalación

### 1. Clonar el repositorio

Clona este repositorio en la raíz de tu proyecto. La carpeta `.windsurf/` se incorpora automáticamente — Windsurf detectará los rules y skills sin configuración adicional.

### 2. Instalar Engram

En Mac o Linux, instala Engram con Homebrew:

```bash
brew install gentleman-programming/tap/engram
```

Para más información o instalación manual, consulta el repositorio oficial: [github.com/Gentleman-Programming/engram](https://github.com/Gentleman-Programming/engram)

### 3. Configurar el MCP de Engram en Windsurf

Añade la siguiente configuración en los ajustes de MCP de Windsurf:

```json
{
  "mcpServers": {
    "engram": {
      "args": [
        "mcp",
        "--tools=agent"
      ],
      "command": "engram"
    }
  }
}
```

Con esto, el orquestador tiene acceso a la memoria persistente entre sesiones. Si Engram no está configurado, el flujo sigue funcionando pero el estado no persiste — el agente usará los artefactos en disco como fallback.

---

## Primer uso

1. Abre el proyecto en Windsurf
2. Para arrancar o retomar un proyecto BMAD, escribe algo como **"continuar proyecto"**, **"¿dónde lo dejamos?"**, **"vamos a crear el PRD"** o **"usa BMAD"**
3. Cascade activa el skill `sgen-orchestrator`, lee el estado desde Engram y te saluda con la fase activa (o te pregunta por qué fase empezar si es nuevo)
4. Si prefieres modo automático o interactivo, díselo en ese primer mensaje

Para preguntas puntuales, dudas sobre el código o fixes pequeños, escribe con normalidad — el flujo BMAD no se carga salvo que lo invoques. La Constitución SGEN sigue aplicando siempre.

---

## Referencia rápida de skills

Los skills se invocan por nombre en la conversación. Los más usados:

| Skill | Cuándo usarlo |
|-------|--------------|
| `bmad-checkpoint-preview` | Revisión human-in-the-loop antes de mergear |
| `bmad-code-review` | Revisión adversarial del código en cualquier momento |
| `bmad-correct-course` | Cambio significativo durante el sprint |
| `bmad-create-story:validate` | Validar una story antes de implementarla (obligatorio antes de `bmad-dev-story`) |
| `bmad-distillator` | Comprimir un artefacto grande antes de guardarlo en Engram |
| `bmad-help` | No sabes qué skill usar o en qué fase estás |
| `bmad-quick-dev` | Implementación rápida sin pasar por todas las fases |
| `bmad-review-adversarial-general` | Revisión adversarial de cualquier artefacto (no solo código) — disponible en todas las fases |
| `sgen-orchestrator` | Iniciar, continuar o avanzar cualquier flujo BMAD. Lo activa Cascade automáticamente cuando detecta intención de trabajo estructurado. |
| `skill-registry` | Generar o actualizar el registro de skills del proyecto. Se lanza automáticamente al inicio de sesión si no existe; también puede invocarse manualmente tras instalar o eliminar skills. |
