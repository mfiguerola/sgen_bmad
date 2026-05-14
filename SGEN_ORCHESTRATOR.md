# SGEN Orchestrator — BMAD + Engram para Windsurf v0.3.0

Este repositorio contiene la configuración actual del orquestador SGEN para Windsurf Cascade. Su propósito es dar estructura, trazabilidad y continuidad entre sesiones al flujo de desarrollo basado en la metodología BMAD, con un diseño **LLM-first**, compacto y con menor deriva entre rules, skills y references.

---

## Qué es esto

Cuando trabajas con un agente de IA en un proyecto real, dos problemas aparecen rápido:

1. **El contexto se satura.** El agente carga todo lo que encuentra y empieza a perder coherencia o a mezclar información de fases distintas.
2. **La memoria no persiste.** Cada sesión empieza de cero. El agente no sabe en qué fase estabas, qué decisiones se tomaron ni qué está pendiente.

Este orquestador resuelve ambos problemas combinando dos herramientas:

- **BMAD** — metodología estructurada de desarrollo por fases (Analysis → Planning → Solutioning → Implementation → Iteration)
- **Engram MCP** — capa de memoria persistente que guarda el estado del proyecto entre sesiones

La configuración se divide en piezas para no saturar contexto cuando no hace falta:

- **`.windsurf/rules/global_rules.md`** (`trigger: always_on`) — contiene la **Constitución SGEN** (reversibilidad, honestidad, stack, trazabilidad, confidencialidad), las **reglas de comportamiento** (commits convencionales, sin atribución IA, sin build automático salvo la excepción controlada de F4, verificación antes de afirmar, proponer alternativas con tradeoffs, una pregunta — una espera), el idioma, las reglas de activación del orquestador, y el **protocolo Engram completo para uso fuera de BMAD** (cuándo buscar memoria, triggers de guardado, formato de `mem_save`, session close, protocolo post-compaction). Se carga siempre y funciona como **policy contract global always-on**.
- **`.agents/skills/sgen-orchestrator/SKILL.md`** — el **core del orquestador**. Es compacto y contract-first: contiene solo lo transversal (SESSION START con dispatch, gates pre-flight, contratos de resultado, skill resolver, modelos recomendados, protocolo Engram específico de BMAD, recovery, phase change). Se activa solo cuando el usuario inicia o retoma trabajo estructurado ("continuar proyecto", "crea el PRD", "usa BMAD", etc.).
- **`.agents/skills/sgen-orchestrator-f{N}-{nombre}/SKILL.md`** — **skills de fase** (uno por cada fase BMAD). Todos comparten una estructura LLM-first común con `Trigger:` en la description, headings fijos, gates compactos y output contract explícito. Contienen los protocolos específicos de su fase: routing de skills BMAD, verificación del gate de salida, anti-patrones y economía de contexto. El core los invoca al detectar la fase activa en SESSION START — solo se carga el de la fase actual.
- **`.agents/skills/sgen-orchestrator-f0-foundation/references/`** — detalle operativo de F0 cargado bajo demanda (`f0-protocol-details.md`, `f0-rationalizations-red-flags.md`). Esto reduce coste de contexto sin perder semántica.
- **`.atl/skill-registry.md`** — registro de skills con reglas compactas del proyecto. El orquestador lo carga al inicio de sesión para resolver standards e inyectarlos de forma consistente en delegaciones o ejecuciones que lo necesiten.

Esto permite hacer preguntas puntuales, dudas o fixes pequeños sin arrastrar el flujo BMAD completo en cada conversación. Y dentro del flujo BMAD, una sesión en F4 no carga los protocolos de F0 ni viceversa. El protocolo Engram sigue activo siempre porque vive en `global_rules.md`.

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

Esta regla se refuerza con dos decisiones de diseño: los **phase skills** comparten un formato común, y F0 mueve su detalle más pesado a **references** para que no entre al contexto salvo cuando sea necesario.

### Estado objetivo del proyecto

Al inicio de cada sesión el orquestador ejecuta `node {project_root}/tools/sgen-state.js`, un script Node.js sin dependencias que lee el disco y determina la fase activa de forma determinista: qué artefactos existen, qué secciones están completas y qué bloquea el avance. Esta es la **única ruta válida** del script: el orquestador nunca debe inventar ni ejecutar variantes como `.sgen/scripts/sgen-state.js`. El script ya no vuelca el estado completo por `stdout`: `stdout` devuelve solo un acuse mínimo con la ruta del caché generado, y el orquestador carga el estado real leyendo `.sgen/cache/sgen-state.json`. Este estado objetivo es la fuente primaria de verdad — no depende de Engram ni de la memoria del agente.

El script escribe además `.sgen/cache/sgen-state.json` como caché de sesión local (ignorado en git). El orquestador debe leer ese archivo inmediatamente después de ejecutar el script y usar ese JSON como `{disk_state}`. Si el agente pierde la referencia a `{disk_state}` a mitad de sesión — algo que puede ocurrir tras muchas llamadas consecutivas a herramientas — lee ese archivo directamente en lugar de re-ejecutar el script. El script se ejecuta exactamente una vez por sesión.

### Persistencia con Engram

El agente guarda automáticamente en Engram los eventos clave: cambios de fase, decisiones de arquitectura, stories completadas, deuda técnica. Al iniciar una sesión nueva recupera el estado semántico (aprobaciones, decisiones, contexto de conversación) y lo combina con el estado objetivo del script.

Además, los skills de BMAD (PRD, arquitectura, epics) registran su progreso interno en el frontmatter YAML de cada artefacto mediante un array `stepsCompleted`. El orquestador respalda este frontmatter en Engram en cada sesión — si el agente falla a mitad de un workflow y no actualiza el frontmatter, el progreso se recupera de Engram en la siguiente sesión.

La jerarquía de recuperación si algo falla:

1. **Script disponible** → fase y bloqueos determinados desde disco. Engram aporta contexto semántico.
2. **Script no disponible + Engram disponible** → busca `session/estado` y reconstruye el contexto completo.
3. **Ambos no disponibles** → lee `_bmad-output/planning-artifacts/` e `_bmad-output/implementation-artifacts/` e infiere la fase activa a partir de los artefactos presentes.
4. **Sin artefactos** → informa al usuario y pregunta desde qué fase arrancar.

Si el estado recuperado contradice los archivos en disco, los archivos mandan — son la fuente de verdad. Engram se actualiza con lo que se encuentra.

### Inicio de sesión sin fricción

El orquestador obtiene el nombre de usuario con `git config user.name` (si git está disponible) y deriva el nombre del proyecto y la ruta raíz directamente desde la ubicación del propio SKILL.md — sin depender de git ni de la carpeta local. A continuación ejecuta `{project_root}/tools/sgen-state.js` con su ruta absoluta para obtener el estado objetivo desde disco, y carga el estado semántico de Engram. Después carga el **skill registry** desde Engram o desde `.atl/skill-registry.md` como fallback; si ninguno existe lo genera automáticamente. El registro se cachea para toda la sesión. Finalmente determina la fase activa e **invoca el skill de fase correspondiente** (`sgen-orchestrator-f{N}-{nombre}`) — el core se queda cargado para los contratos transversales, y el skill de fase aporta los protocolos específicos.

### Integridad de fases y trazabilidad

El orquestador aplica un **pre-flight check** antes de invocar cualquier skill: verifica en Engram y en disco que los prerrequisitos del gate anterior están cumplidos. El bloqueo es proactivo — no espera a que el skill falle.

La granularidad del bloqueo dentro de F3 es completa: no se pueden crear epics sin arquitectura previa, ni hacer sprint planning sin epics. Cada skill de F3 verifica que el anterior existe.

Cuando el gate se aprueba, el orquestador guarda en Engram la aprobación con el nombre del usuario y la fecha — útil para auditoría en equipos con múltiples personas.

**Proyectos brownfield**: si el artefacto existe en disco pero el gate no está sellado en Engram (porque el proyecto se migró desde otra herramienta), el orquestador ofrece registrar el gate retroactivamente con confirmación explícita del usuario. La operación queda registrada con trazabilidad completa.

### Comportamiento en F0

Toda la lógica concreta de F0 (audit, validation, elicitation, anti-patrones, Gate 0) vive en el skill `sgen-orchestrator-f0-foundation`, que el core invoca al detectar fase F0 en SESSION START. El skill principal de F0 se mantiene compacto y el detalle largo vive en **references locales**. Esto resume su comportamiento.

Al activarse en F0, el orquestador detecta el estado de cada doc usando el campo `next_required` que `sgen-state.js` calcula por cada uno. El script recorre las cabeceras `## N. Título` del archivo y devuelve la primera cuyo cuerpo aún contiene un placeholder `> **[REQUIRED]**` sin reemplazar — es la fuente de verdad de "dónde estás" en ese doc.

- **`next_required.index > 1`** → DOC EN PROGRESO. El usuario ya ha rellenado al menos §1, así que la elicitación reanuda directamente desde `next_required.heading`, **saltándose el audit por completo**. El progreso guardado en Engram (`bmad/phase-0/{doc-slug}/elicitation-progress`) se consulta solo como contexto auxiliar (sugerencias previas, anotaciones), nunca como autoridad sobre dónde reanudar.
- **`next_required.index === 1`** → DOC FRESCO. Esto significa "primer documento pendiente en orden canónico", no necesariamente "documento en el que ya iba el usuario". El orquestador ejecuta la **F0 Validation Audit** usando los datos ya parseados por `sgen-state.js` — sin leer los docs de nuevo desde disco. El script entrega el estado de cada sección (requeridas incompletas, opcionales sin decisión, bloques sin reemplazar) y el audit cruza esos datos contra Engram para saber qué opcionales fueron saltados conscientemente y qué items están diferidos. El resultado se reporta en un único mensaje. Solo pregunta si hay pendientes — si todo está validado, continúa sin interrumpir.

**F0 Read Prohibition.** En F0, el agente **nunca** abre archivos bajo `docs/project/project-context-docs/` por su cuenta. Toda la información de estado (existe/completo, próxima sección requerida, items de checklist, placeholders sin reemplazar) viene del JSON del script. Esto evita los errores típicos de los modelos contando posiciones de secciones — anunciar §5 cuando es §6 — y asegura que la economía de contexto no se rompa. Los únicos casos en los que se permite Read sobre un context doc: el usuario lo pide explícitamente, o el agente está a punto de escribir en el doc y necesita el contexto del template inmediatamente alrededor.
- **`next_required` es `null`** → todas las requeridas del doc están cubiertas; pasa al siguiente doc o, si no quedan, al cierre de Gate 0.

Esta detección **por contenido** se aplica a las **secciones requeridas**: el placeholder `> **[REQUIRED]**` es la fuente de verdad, independiente del estado del checkbox del checklist o de las entradas de Engram. Si por la razón que sea el doc se editó fuera del flujo de elicitación, el script sigue detectando correctamente la primera sección sin contenido.

Para las **secciones opcionales/recomendadas** la fuente sigue siendo el checkbox del checklist + las entradas de Engram (`skipped-sections`, `pending-sections`). Esto es coherente con la norma de equipo: los opcionales siempre se deciden vía elicitación, nunca editando el archivo a mano. La norma se aplica explícitamente para que checkbox y contenido no diverjan.

El audit es **incremental**: cuando un doc queda completamente resuelto, el orquestador guarda un flag en Engram. En sesiones posteriores, los docs con ese flag se saltan sin procesarlos. Tras la primera sesión completa de F0, el audit es prácticamente instantáneo.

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

### Arquitectura del orquestador: core + skills de fase

El orquestador está dividido en un **core transversal** y **seis skills de fase**. El core es siempre el punto de entrada: lo activa Cascade cuando detecta intención de trabajo estructurado ("continuar proyecto"). Una vez en SESSION START, el core determina la fase activa desde `sgen-state.js` y/o Engram, e invoca el skill de fase correspondiente. El skill de fase aporta los protocolos específicos de esa fase; el core conserva los contratos transversales, los gates, el state handling y la resolución de standards.

| Pieza | Cuándo se carga | Qué aporta |
|---|---|---|
| `sgen-orchestrator` (core) | Siempre que se activa el orquestador | SESSION START, pre-flight, size classification, skill resolver, result contract, recovery, phase change |
| `sgen-orchestrator-f0-foundation` | Solo si la fase activa es F0 | Audit, validation, elicitation, Gate 0 |
| `sgen-orchestrator-f1-analysis` | Solo si la fase activa es F1 | Routing F1 + Gate 1 |
| `sgen-orchestrator-f2-planning` | Solo si la fase activa es F2 (incluye F2b UX) | Routing F2/F2b + Gate 2 |
| `sgen-orchestrator-f3-solutioning` | Solo si la fase activa es F3 | Routing F3 + Gate 3 |
| `sgen-orchestrator-f4-implementation` | Solo si la fase activa es F4 | Routing F4 + story continuity + Gate 4 |
| `sgen-orchestrator-f5-iteration` | Solo si la fase activa es F5 | Routing F5 + impact classification + Gate 5 |

**Beneficio**: una sesión en F4 ve el core + el skill F4, sin cargar inline los protocolos de F0, las rationalizations específicas de F0, ni los gates detallados de las otras fases. El agente se mantiene focalizado en lo que su fase necesita.

Como cada cambio de fase implica una conversación nueva (limitación de Cascade respecto al cambio de modelo), no hay acumulación de skills entre fases: cada sesión arranca cargando solo el core + el skill de su fase activa. Además, todos los phase skills siguen una estructura común y el detalle pesado vive en references donde hace falta.

**Qué vive en el core**: SESSION START + dispatch, gate pre-flight, contratos de resultado, modelos recomendados, protocolo Engram (convenciones + topic keys + Gate Record Pattern), recovery rule, skill resolver, size classification, mensaje de phase change, red flags transversales.

**Qué vive en cada skill de fase**: persona responsable, skills BMAD disponibles en esa fase, secuencia obligatoria si la hay, criterios y ejecución del gate de salida, anti-patrones específicos, economía de contexto detallada para esa fase. F0 además contiene los protocolos largos apoyándose en references locales.

### Anti-racionalización y señales de alerta

El skill incluye dos mecanismos de auto-corrección que no son habituales en orquestadores:

**Rationalizations**: tabla de atajos que el agente estará tentado a tomar (saltarse el pre-flight porque "recuerda" el gate, rellenar secciones F0 con lo que el usuario ya describió, ignorar un `skill_resolution: fallback`) con el contra-argumento documentado para cada uno. El objetivo es anticipar la degradación de comportamiento antes de que ocurra.

**Red Flags**: lista de señales observables de que algo está fallando en tiempo real (SESSION START demasiado rápido, fase avanzada sin mensaje de gate, contenido F0 escrito sin pregunta previa). El agente las comprueba durante la ejecución y se detiene a corregir antes de continuar.

Ambos mecanismos protegen los pasos con más fricción — los que el agente tiende a abreviar cuando el contexto está cargado o la conversación lleva tiempo.

### Coordinador, no un router

Un router puro decide a qué skill llamar y no añade valor propio. Este orquestador no es un router — tiene cuatro responsabilidades que un router no puede tener:

1. **Bloquea invocaciones**: el pre-flight check verifica en Engram y en disco que los prerequisitos del gate anterior están cumplidos antes de invocar cualquier skill. Si no están, bloquea y reporta. Un router no tiene autoridad para bloquear.
2. **Gestiona estado entre sesiones**: `session/estado`, el sync de frontmatter de artefactos, el escape hatch para proyectos brownfield y la jerarquía de recuperación en cuatro niveles son decisiones de gestión de estado, no de routing.
3. **Controla la economía de contexto**: el Phase Execution Protocol define explícitamente qué carga cada fase y qué tiene prohibido cargar. Un router no tiene opinión sobre el contexto.
4. **Asegura consistencia entre ejecuciones**: resuelve el skill registry y aplica sus compact rules antes de delegaciones o ejecuciones sensibles, reduciendo drift entre agentes, rules y skills.

Cuando una petición solo necesita routing (un fix pequeño en un archivo), la tabla SIZE CLASSIFICATION lo deriva a Direct Code Mode y el orquestador se aparta — no activa el flujo BMAD. El orquestador sabe cuándo es la herramienta adecuada y cuándo no.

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
| Qué carga en contexto | Lo que Cascade decide en el momento | Acotado explícitamente por fase y reducido con references cuando hace falta |
| Estado entre sesiones | Se pierde al cerrar Windsurf | Objetivo: script en disco + caché `.sgen/cache/`. Semántico: Engram. Frontmatter de artefactos respaldado en Engram |
| Saltar fases | Posible sin restricción | Bloqueado por pre-flight check antes de cada skill — con escape hatch para proyectos brownfield |
| Guardar decisiones | Solo si el usuario lo pide | Automático en cambios de fase, arquitectura y stories |
| Tamaño de la tarea | Siempre flujo BMAD completo | Proporcional: Small → directo, Medium → plan, Large → BMAD |
| Modo de trabajo | Sin opciones | Interactivo (revisión en cada fase) o Automático (ejecución continua) |
| Modelo por fase | Mismo modelo para todo | Conversación nueva por fase con modelo adecuado |
| Recuperación ante fallos | Empezar de cero | Fallback a artefactos en disco si Engram no está disponible |
| Consistencia entre agentes | Depende de la conversación | Skill registry + compact rules resueltos al inicio |

---

## Estructura del repositorio

```
.windsurf/
├── rules/
│   └── global_rules.md                       # Constitución SGEN + activación del skill + protocolo Engram (always_on)
└── skills/
    ├── bmad-agent-analyst/
    ├── bmad-agent-pm/
    ├── bmad-agent-architect/
    ├── bmad-agent-dev/
    ├── bmad-agent-ux-designer/
    └── ...                                   # skills específicos de Windsurf / BMAD que sigan viviendo aquí

.agents/
└── skills/
    ├── sgen-orchestrator/                    # Core del orquestador (source of truth multi-IDE)
    ├── sgen-orchestrator-f0-foundation/      # Protocolos de F0: audit, validation, elicitation, Gate 0
    │   └── references/                       # Detalle F0 extraído bajo demanda (protocol details, rationalizations, red flags)
    ├── sgen-orchestrator-f1-analysis/        # Routing F1 + Gate 1
    ├── sgen-orchestrator-f2-planning/        # Routing F2 (PRD) + F2b (UX) + Gate 2
    ├── sgen-orchestrator-f3-solutioning/     # Routing F3 (architecture/epics/sprint) + Gate 3
    ├── sgen-orchestrator-f4-implementation/  # Routing F4 (dev-story) + story continuity + Gate 4
    ├── sgen-orchestrator-f5-iteration/       # Routing F5 + impact classification + Gate 5
    └── skill-registry/                       # Skill registry del orquestador, compartido entre IDEs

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

.sgen/
└── cache/                       # Ignorado en git — caché de sesión local
    └── sgen-state.json          # Generado por tools/sgen-state.js en cada SESSION START

tools/
└── sgen-state.js                # Script Node.js de detección de estado objetivo — ejecutado en cada SESSION START
```

---

## Requisitos

- **Windsurf** con Cascade activado
- **BMAD 6.3.0** — versión de la metodología con la que están escritos los skills de este repositorio
- **Engram MCP** configurado en el workspace (para la persistencia entre sesiones)
- **Git** con remote origin configurado (para la detección automática de usuario y proyecto)
- **Node.js** — para ejecutar `tools/sgen-state.js`, el script de detección de estado objetivo
- **Windsurf → Settings → Allow Cascade Access to Gitignore File: activado** — necesario para que el agente pueda leer `.sgen/cache/sgen-state.json` durante la recuperación mid-session. Sin este setting el agente no puede acceder a archivos ignorados por `.gitignore`.

Si Engram no está disponible el flujo sigue funcionando, pero el estado semántico no persiste entre sesiones. Si Node.js no está disponible, el orquestador usa Engram y los artefactos en disco como fallback para determinar la fase activa.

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
