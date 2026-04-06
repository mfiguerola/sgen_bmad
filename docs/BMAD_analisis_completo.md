# BMAD Method — Análisis Completo

> **Versión analizada:** 6.2.1  
> **Fuentes:** [docs.bmad-method.org](https://docs.bmad-method.org/), repositorio local `sgen_bmad`  
> **Fecha de análisis:** 2026-03-25

---

## 1. ¿Qué es BMAD?

**BMAD (Build More Architect Dreams)** es un framework de desarrollo impulsado por IA que guía la construcción de software desde la ideación y planificación hasta la implementación agéntica. Proporciona:

- **Agentes de IA especializados** con personalidades y roles definidos
- **Workflows guiados** que estructuran cada fase del desarrollo
- **Planificación inteligente** que se adapta a la complejidad del proyecto
- **Gestión progresiva del contexto** donde cada documento alimenta al siguiente

Funciona con cualquier asistente de IA que soporte prompts de sistema personalizados: Claude Code, Cursor, Windsurf, Codex CLI, etc.

---

## 2. Arquitectura del Ecosistema

BMAD se compone de **módulos** instalables. En este repositorio hay dos módulos activos:

| Módulo | Descripción | Versión |
|--------|-------------|---------|
| **core** | Plataforma base: skills universales, brainstorming, reviews, help | 6.2.1 |
| **bmm** (BMad Method) | Módulo principal: agentes, workflows de las 4 fases, implementación completa | 6.2.1 |

### Estructura de Carpetas del Repositorio

```
sgen_bmad/
├── _bmad/                          # Configuración y motor BMAD
│   ├── _config/                    # Manifiestos, configuración de agentes
│   │   ├── manifest.yaml           # Versión instalada y módulos
│   │   ├── agent-manifest.csv      # Registro de todos los agentes
│   │   ├── skill-manifest.csv      # Registro de todos los skills
│   │   ├── workflow-manifest.csv   # Registro de workflows core
│   │   ├── task-manifest.csv       # Registro de tareas standalone
│   │   ├── bmad-help.csv           # Catálogo unificado para bmad-help
│   │   ├── files-manifest.csv      # Inventario completo de archivos
│   │   └── agents/                 # Archivos de personalización por agente
│   ├── _memory/                    # Memoria persistente de agentes
│   ├── core/                       # Módulo Core
│   │   ├── agents/                 # bmad-master
│   │   ├── skills/                 # Skills universales
│   │   ├── tasks/                  # Tareas standalone
│   │   └── workflows/              # Brainstorming, party-mode, elicitation
│   └── bmm/                        # Módulo BMad Method
│       ├── config.yaml             # Configuración del proyecto
│       ├── 1-analysis/             # Fase 1: Análisis
│       ├── 2-plan-workflows/       # Fase 2: Planificación
│       ├── 3-solutioning/          # Fase 3: Solucionamiento
│       └── 4-implementation/       # Fase 4: Implementación
├── _bmad-output/                   # Artefactos generados
│   ├── planning-artifacts/         # PRD, arquitectura, epics, UX
│   └── implementation-artifacts/   # Sprint status, stories, specs
├── .windsurf/
│   └── skills/                     # Skills instalados para Windsurf IDE
└── docs/                           # Documentación del proyecto
```

---

## 3. Las 4 Fases del BMad Method (BMM)

BMAD sigue un flujo progresivo de 4 fases inspirado en metodologías ágiles. Cada fase produce documentos que informan a la siguiente, garantizando que los agentes siempre sepan **qué construir y por qué**.

```mermaid
graph TD
    A["🔍 Fase 1: Análisis<br/>(Opcional)"] --> B["📋 Fase 2: Planificación<br/>(Obligatoria)"]
    B --> C["🏗️ Fase 3: Solucionamiento<br/>(Obligatoria)"]
    C --> D["💻 Fase 4: Implementación<br/>(Obligatoria)"]
    
    QF["🚀 Quick Flow<br/>(Track paralelo)"] -.-> D

    style A fill:#e8f5e9,stroke:#4caf50
    style B fill:#e3f2fd,stroke:#2196f3
    style C fill:#fff3e0,stroke:#ff9800
    style D fill:#fce4ec,stroke:#e91e63
    style QF fill:#f3e5f5,stroke:#9c27b0
```

### 3.1 Fase 1: Análisis (Opcional)

Explora el espacio del problema y valida ideas antes de comprometerse con la planificación.

| Workflow | Skill | Agente | Output |
|----------|-------|--------|--------|
| Brainstorm Project | `bmad-brainstorming` | Mary (Analyst) 📊 | brainstorming-report.md |
| Market Research | `bmad-market-research` | Mary (Analyst) 📊 | Research documents |
| Domain Research | `bmad-domain-research` | Mary (Analyst) 📊 | Research documents |
| Technical Research | `bmad-technical-research` | Mary (Analyst) 📊 | Research documents |
| Create Product Brief | `bmad-product-brief` | Mary (Analyst) 📊 | product-brief.md |

### 3.2 Fase 2: Planificación (Obligatoria)

Define **qué construir** y para quién.

| Workflow | Skill | Agente | Output | Obligatorio |
|----------|-------|--------|--------|-------------|
| Create PRD | `bmad-create-prd` | John (PM) 📋 | PRD.md | ✅ Sí |
| Validate PRD | `bmad-validate-prd` | John (PM) 📋 | Validation report | No |
| Edit PRD | `bmad-edit-prd` | John (PM) 📋 | Updated PRD | No |
| Create UX Design | `bmad-create-ux-design` | Sally (UX Designer) 🎨 | ux-spec.md | No |

### 3.3 Fase 3: Solucionamiento (Obligatoria)

Decide **cómo construirlo** y desglosa el trabajo en historias.

| Workflow | Skill | Agente | Output | Obligatorio |
|----------|-------|--------|--------|-------------|
| Create Architecture | `bmad-create-architecture` | Winston (Architect) 🏗️ | architecture.md | ✅ Sí |
| Create Epics & Stories | `bmad-create-epics-and-stories` | John (PM) 📋 | Epics listing | ✅ Sí |
| Generate Project Context | `bmad-generate-project-context` | Mary (Analyst) 📊 | project-context.md | No |
| Check Implementation Readiness | `bmad-check-implementation-readiness` | Winston (Architect) 🏗️ | Readiness report | ✅ Sí |

### 3.4 Fase 4: Implementación (Obligatoria)

Construye el proyecto, una historia a la vez.

| Workflow | Skill | Agente | Output | Obligatorio |
|----------|-------|--------|--------|-------------|
| Sprint Planning | `bmad-sprint-planning` | Bob (SM) 🏃 | sprint-status.yaml | ✅ Sí |
| Sprint Status | `bmad-sprint-status` | Bob (SM) 🏃 | Status summary | No |
| Create Story | `bmad-create-story` | Bob (SM) 🏃 | story-[slug].md | ✅ Sí |
| Dev Story | `bmad-dev-story` | Amelia (Dev) 💻 | Code implementation | ✅ Sí |
| Code Review | `bmad-code-review` | Amelia (Dev) 💻 | Review findings | No |
| QA Automation Test | `bmad-qa-generate-e2e-tests` | Quinn (QA) 🧪 | Test suite | No |
| Correct Course | `bmad-correct-course` | Bob (SM) 🏃 | Change proposal | No |
| Retrospective | `bmad-retrospective` | Bob (SM) 🏃 | Retrospective report | No |

### 3.5 Quick Flow (Track Paralelo)

Para trabajo pequeño y bien entendido, salta las fases 1-3:

| Workflow | Skill | Agente | Output |
|----------|-------|--------|--------|
| Quick Dev | `bmad-quick-dev` | Barry (Solo Dev) 🚀 | spec-*.md + código |

---

## 4. Diagrama Completo del Flujo de Trabajo

```mermaid
flowchart TD
    START([🚀 Inicio]) --> INSTALL["npx bmad-method install"]
    INSTALL --> HELP["bmad-help<br/>¿Qué hago primero?"]
    
    subgraph PHASE1["📊 FASE 1: ANÁLISIS (Opcional)"]
        BP[Brainstorming] --> RES[Research<br/>Market / Domain / Technical]
        RES --> CB[Create Product Brief]
    end

    subgraph PHASE2["📋 FASE 2: PLANIFICACIÓN"]
        CP["✅ Create PRD<br/>(Obligatorio)"] --> VP[Validate PRD]
        VP --> EP[Edit PRD]
        CP --> CU[Create UX Design]
    end

    subgraph PHASE3["🏗️ FASE 3: SOLUCIONAMIENTO"]
        CA["✅ Create Architecture<br/>(Obligatorio)"] --> CE["✅ Create Epics & Stories<br/>(Obligatorio)"]
        CE --> GPC[Generate Project Context]
        CE --> IR["✅ Check Implementation Readiness<br/>(Obligatorio)"]
    end

    subgraph PHASE4["💻 FASE 4: IMPLEMENTACIÓN"]
        SP["✅ Sprint Planning<br/>(Obligatorio)"] --> CYCLE
        
        subgraph CYCLE["🔄 Ciclo por Historia"]
            CS["✅ Create Story"] --> DS["✅ Dev Story"]
            DS --> CR[Code Review]
            CR -->|Issues| DS
            CR -->|Approved| CS2{¿Más historias?}
            CS2 -->|Sí| CS
            CS2 -->|No| ER[Retrospective]
        end
    end

    HELP --> PHASE1
    HELP --> PHASE2
    PHASE1 --> PHASE2
    PHASE2 --> PHASE3
    PHASE3 --> PHASE4
    
    HELP -.->|Quick Flow| QF["🚀 bmad-quick-dev<br/>Spec → Code en un solo paso"]

    style PHASE1 fill:#e8f5e9,stroke:#4caf50
    style PHASE2 fill:#e3f2fd,stroke:#2196f3
    style PHASE3 fill:#fff3e0,stroke:#ff9800
    style PHASE4 fill:#fce4ec,stroke:#e91e63
```

---

## 5. Catálogo de Agentes

BMAD define **10 agentes especializados**, cada uno con nombre, personalidad, rol y estilo de comunicación únicos.

### Agentes del Módulo BMM

| Icono | Nombre | Alias | Rol | Fase Principal |
|-------|--------|-------|-----|----------------|
| 📊 | **Mary** | Analyst | Business Analyst + Requirements Expert | Fase 1 |
| 📋 | **John** | PM | Product Manager, PRD creation, stakeholder alignment | Fase 2-3 |
| 🎨 | **Sally** | UX Designer | User Experience Designer + UI Specialist | Fase 2 |
| 🏗️ | **Winston** | Architect | System Architect + Technical Design Leader | Fase 3 |
| 💻 | **Amelia** | Dev | Senior Software Engineer, story execution | Fase 4 |
| 🧪 | **Quinn** | QA | QA Engineer, test automation | Fase 4 |
| 🏃 | **Bob** | SM (Scrum Master) | Sprint planning, story preparation, agile ceremonies | Fase 4 |
| 🚀 | **Barry** | Quick Flow Solo Dev | Elite Full-Stack Developer, rapid implementation | Quick Flow |
| 📚 | **Paige** | Tech Writer | Documentation Specialist + Knowledge Curator | Cualquier fase |

### Agente del Módulo Core

| Icono | Nombre | Rol |
|-------|--------|-----|
| 🧙 | **BMad Master** | Master Executor, Knowledge Custodian, Workflow Orchestrator |

### Personalización de Agentes

Cada agente puede personalizarse a través de archivos `_bmad/_config/agents/bmm-{agent}.customize.yaml`:

```yaml
# Ejemplo de personalización (bmm-analyst.customize.yaml)
agent:
  metadata:
    name: ""          # Override del nombre

persona:
  role: ""            # Reemplazar rol
  identity: ""        # Reemplazar identidad
  communication_style: ""
  principles: []

critical_actions: []  # Acciones críticas adicionales (se añaden)
memories: []          # Memorias persistentes
menu: []              # Items de menú personalizados
prompts: []           # Prompts personalizados
```

En este repositorio, los agentes tienen `critical_actions` personalizadas para aplicar las políticas de seguridad definidas en `docs/` (OWASP, seguridad frontend/backend/mobile, chatbot best practices).

---

## 6. Catálogo Completo de Skills

### Skills del Módulo Core (Universales — Disponibles en cualquier fase)

| Skill | Comando | Descripción |
|-------|---------|-------------|
| **bmad-help** | `bmad-help` | Guía inteligente: analiza estado actual y recomienda siguiente paso |
| **bmad-brainstorming** | `bmad-brainstorming` | Sesiones de ideación con técnicas creativas diversas |
| **bmad-party-mode** | `bmad-party-mode` | Orquesta discusiones grupales entre todos los agentes |
| **bmad-advanced-elicitation** | `bmad-advanced-elicitation` | Push al LLM para reconsiderar y refinar outputs (Socratic, Red Team, etc.) |
| **bmad-distillator** | `bmad-distillator` | Compresión lossless optimizada para LLM de documentos |
| **bmad-editorial-review-prose** | `bmad-editorial-review-prose` | Copy-editor clínico para problemas de comunicación |
| **bmad-editorial-review-structure** | `bmad-editorial-review-structure` | Editor estructural: cortes, reorganización, simplificación |
| **bmad-review-adversarial-general** | `bmad-review-adversarial-general` | Revisión cínica adversarial de contenido |
| **bmad-review-edge-case-hunter** | `bmad-review-edge-case-hunter` | Caza exhaustiva de edge cases no manejados |
| **bmad-index-docs** | `bmad-index-docs` | Genera/actualiza index.md para escaneo rápido por LLM |
| **bmad-shard-doc** | `bmad-shard-doc` | Divide documentos grandes en archivos por secciones |
| **bmad-init** | `bmad-init` | Inicializa configuración del proyecto BMAD |

### Skills del Módulo BMM (Por Fase)

#### Fase 1 — Análisis
| Skill | Descripción |
|-------|-------------|
| `bmad-agent-analyst` | Cargar agente Mary (Analyst) |
| `bmad-agent-tech-writer` | Cargar agente Paige (Tech Writer) |
| `bmad-product-brief` | Crear/actualizar product brief |
| `bmad-document-project` | Documentar proyectos brownfield para contexto IA |
| `bmad-domain-research` | Investigación de dominio e industria |
| `bmad-market-research` | Investigación de mercado y competencia |
| `bmad-technical-research` | Investigación técnica y arquitectura |

#### Fase 2 — Planificación
| Skill | Descripción |
|-------|-------------|
| `bmad-agent-pm` | Cargar agente John (PM) |
| `bmad-agent-ux-designer` | Cargar agente Sally (UX Designer) |
| `bmad-create-prd` | Crear PRD desde cero |
| `bmad-validate-prd` | Validar PRD contra estándares |
| `bmad-edit-prd` | Editar PRD existente |
| `bmad-create-ux-design` | Planificar patrones UX y especificaciones |

#### Fase 3 — Solucionamiento
| Skill | Descripción |
|-------|-------------|
| `bmad-agent-architect` | Cargar agente Winston (Architect) |
| `bmad-create-architecture` | Crear decisiones de arquitectura |
| `bmad-create-epics-and-stories` | Desglosar requisitos en epics y stories |
| `bmad-generate-project-context` | Generar project-context.md con reglas de IA |
| `bmad-check-implementation-readiness` | Validar cohesión PRD/UX/Architecture/Epics |

#### Fase 4 — Implementación
| Skill | Descripción |
|-------|-------------|
| `bmad-agent-dev` | Cargar agente Amelia (Dev) |
| `bmad-agent-qa` | Cargar agente Quinn (QA) |
| `bmad-agent-sm` | Cargar agente Bob (SM) |
| `bmad-agent-quick-flow-solo-dev` | Cargar agente Barry (Quick Flow) |
| `bmad-sprint-planning` | Generar sprint-status.yaml desde epics |
| `bmad-sprint-status` | Resumir estado del sprint |
| `bmad-create-story` | Crear story file con contexto completo |
| `bmad-dev-story` | Ejecutar implementación de una story |
| `bmad-code-review` | Revisión adversarial de código (3 capas) |
| `bmad-qa-generate-e2e-tests` | Generar tests E2E automatizados |
| `bmad-correct-course` | Gestionar cambios significativos durante sprint |
| `bmad-retrospective` | Revisión post-epic de lecciones aprendidas |
| `bmad-quick-dev` | Workflow unificado intent → code |

---

## 7. Arquitectura Técnica de Skills y Workflows

### Cómo funciona un Skill

Cada skill se define en un archivo `SKILL.md` con frontmatter YAML:

```yaml
---
name: bmad-create-prd
description: 'Create a PRD from scratch...'
---
Follow the instructions in ./workflow.md.
```

El skill actúa como **punto de entrada** que delega al `workflow.md` correspondiente.

### Arquitectura de Workflows (Step-File Architecture)

Los workflows siguen un patrón de **micro-archivos** con ejecución disciplinada:

```mermaid
graph LR
    SKILL["SKILL.md<br/>(Entry Point)"] --> WF["workflow.md<br/>(Orchestrator)"]
    WF --> S1["step-01-init.md"]
    S1 --> S2["step-02-discovery.md"]
    S2 --> S3["step-03-core.md"]
    S3 --> SN["step-N-complete.md"]
    
    style SKILL fill:#e8eaf6,stroke:#3f51b5
    style WF fill:#e3f2fd,stroke:#2196f3
    style S1 fill:#f1f8e9,stroke:#8bc34a
    style S2 fill:#f1f8e9,stroke:#8bc34a
    style S3 fill:#f1f8e9,stroke:#8bc34a
    style SN fill:#f1f8e9,stroke:#8bc34a
```

**Principios clave:**

- **Micro-file Design**: Cada step es autocontenido
- **Just-In-Time Loading**: Solo el step actual se carga en memoria
- **Sequential Enforcement**: Los pasos se completan en orden estricto
- **State Tracking**: Progreso documentado en frontmatter del output
- **Append-Only Building**: Los documentos se construyen incrementalmente
- **User Control**: Menús y checkpoints donde el usuario decide

**Reglas críticas (SIN EXCEPCIONES):**

- 🛑 NUNCA cargar múltiples step files simultáneamente
- 📖 SIEMPRE leer el step file completo antes de ejecutar
- 🚫 NUNCA saltar steps ni optimizar la secuencia
- 💾 SIEMPRE actualizar frontmatter al completar outputs
- ⏸️ SIEMPRE detenerse en menús y esperar input del usuario

---

## 8. Sistema de Gestión de Contexto

El diseño central de BMAD es la **ingeniería de contexto progresiva**: cada documento se convierte en contexto para la siguiente fase.

```mermaid
graph TD
    PB["Product Brief"] --> PRD["PRD.md"]
    PRD --> UX["ux-spec.md"]
    PRD --> ARCH["architecture.md"]
    ARCH --> EPICS["Epics & Stories"]
    UX --> EPICS
    EPICS --> SS["sprint-status.yaml"]
    SS --> STORY["story-[slug].md"]
    STORY --> CODE["Código Implementado"]
    CODE --> REVIEW["Code Review"]
    
    PC["project-context.md"] -.->|Informa a| ARCH
    PC -.->|Informa a| STORY
    PC -.->|Informa a| CODE
    PC -.->|Informa a| REVIEW

    style PC fill:#f3e5f5,stroke:#9c27b0,stroke-dasharray: 5 5
```

### El archivo `project-context.md`

Funciona como la **constitución** del proyecto para agentes IA:

- **Qué contiene:** Stack tecnológico, reglas de implementación, patrones, convenciones
- **Quién lo usa:** `bmad-create-architecture`, `bmad-create-story`, `bmad-dev-story`, `bmad-code-review`, `bmad-quick-dev`, `bmad-sprint-planning`
- **Ubicación:** `_bmad-output/project-context.md`
- **Creación:** Manual o auto-generado con `bmad-generate-project-context`

---

## 9. Máquina de Estados del Sprint

### Flujo de Estados de Epics

```
backlog → in-progress → done
```

### Flujo de Estados de Stories

```
backlog → ready-for-dev → in-progress → review → done
```

### Flujo de Estados de Retrospectives

```
optional ↔ done
```

```mermaid
stateDiagram-v2
    [*] --> backlog: Story en epic file
    backlog --> ready_for_dev: Story file creado (create-story)
    ready_for_dev --> in_progress: Dev comienza trabajo (dev-story)
    in_progress --> review: Dev completa implementación
    review --> in_progress: Code review encuentra issues
    review --> done: Code review aprobado
    done --> [*]
```

---

## 10. Ciclo de Implementación Detallado

### El "Build Cycle" (por cada historia)

```mermaid
sequenceDiagram
    participant SM as 🏃 Bob (SM)
    participant DEV as 💻 Amelia (Dev)
    participant QA as 🧪 Quinn (QA)
    
    SM->>SM: bmad-create-story
    Note over SM: Genera story-[slug].md<br/>con contexto completo
    
    SM->>DEV: Story ready-for-dev
    DEV->>DEV: bmad-dev-story
    Note over DEV: Red-Green-Refactor<br/>por cada task/subtask
    
    DEV->>DEV: Tests + Validación
    DEV->>DEV: Status → "review"
    
    DEV->>DEV: bmad-code-review
    Note over DEV: 3 capas de revisión:<br/>Blind Hunter<br/>Edge Case Hunter<br/>Acceptance Auditor
    
    alt Issues encontrados
        DEV->>DEV: Volver a dev-story (fix)
    else Aprobado
        DEV->>SM: Story → "done"
    end
    
    opt Tests E2E
        QA->>QA: bmad-qa-generate-e2e-tests
    end
    
    opt Fin de Epic
        SM->>SM: bmad-retrospective
    end
```

### Dev Story: Proceso Interno (10 pasos)

1. **Find Story** — Descubrir next ready story desde sprint-status.yaml
2. **Load Context** — Cargar project-context.md y story completa
3. **Detect Review Continuation** — ¿Es fresh start o continuación post-review?
4. **Mark In-Progress** — Actualizar sprint-status.yaml
5. **Implement Task** — Ciclo Red-Green-Refactor por cada task
6. **Author Tests** — Unit, integration, E2E según necesidad
7. **Run Validations** — Tests completos + linting
8. **Validate & Mark Complete** — Verificar gates, marcar [x]
9. **Story Completion** — Status → "review", DoD validation
10. **Communication** — Resumen al usuario + next steps

---

## 11. Code Review: Revisión en 3 Capas

El workflow `bmad-code-review` ejecuta una revisión adversarial con tres capas paralelas:

| Capa | Enfoque |
|------|---------|
| **Blind Hunter** | Busca bugs, vulnerabilidades y errores lógicos sin contexto previo |
| **Edge Case Hunter** | Recorre cada rama y condición límite |
| **Acceptance Auditor** | Valida contra acceptance criteria de la story |

Los hallazgos se triangulan en categorías accionables con prioridad (High/Med/Low).

---

## 12. Quick Dev: El Atajo Eficiente

`bmad-quick-dev` es el workflow para trabajo pequeño y bien entendido:

```mermaid
graph LR
    A["Intent del<br/>usuario"] --> B["Step 1:<br/>Clarify & Route"]
    B --> C["Step 2:<br/>Plan"]
    C --> D["Step 3:<br/>Implement"]
    D --> E["Step 4:<br/>Review"]
    E --> F["Step 5:<br/>Present"]
    
    style A fill:#f3e5f5
    style F fill:#e8f5e9
```

**Estándares:**

- **Ready for Development:** Tasks con file path + acción específica, ACs en Given/When/Then
- **Scope:** Un solo objetivo user-facing, 900-1600 tokens
- Salta PRD y arquitectura formal, el `project-context.md` llena el gap

---

## 13. Workflows Universales (Anytime)

Estos workflows están disponibles en cualquier momento del proyecto:

| Workflow | Código | Descripción |
|----------|--------|-------------|
| Document Project | DP | Analizar proyecto existente para documentación IA |
| Generate Project Context | GPC | Generar project-context.md desde codebase |
| Quick Dev | QQ | Workflow unificado intent → code |
| Correct Course | CC | Navegar cambios significativos en sprint |
| Write Document | WD | Tech writer con best practices |
| Update Standards | US | Actualizar documentation-standards.md |
| Mermaid Generate | MG | Crear diagrama Mermaid |
| Validate Document | VD | Validar documento contra estándares |
| Explain Concept | EC | Explicar conceptos técnicos complejos |
| Brainstorming | BSP | Ideación con técnicas interactivas |
| Party Mode | PM | Discusiones multi-agente |
| Index Docs | ID | Crear index para escaneo rápido |
| Shard Document | SD | Dividir documentos grandes |
| Editorial Review (Prose) | EP | Revisión de prosa |
| Editorial Review (Structure) | ES | Revisión estructural |
| Adversarial Review | AR | Revisión crítica adversarial |
| Edge Case Hunter | ECH | Caza de edge cases |
| Distillator | DG | Compresión lossless para LLM |

---

## 14. Tracks de Planificación

BMAD ofrece tres tracks según la complejidad del proyecto:

```mermaid
graph TD
    subgraph QF["🚀 Quick Flow"]
        QF1["bmad-quick-dev"] --> QF2["Spec + Implementation<br/>en un solo workflow"]
    end
    
    subgraph BM["📋 BMad Method"]
        BM1["PRD"] --> BM2["Architecture"]
        BM2 --> BM3["Epics & Stories"]
        BM3 --> BM4["Sprint Cycle"]
    end
    
    subgraph ENT["🏢 Enterprise"]
        ENT1["Full Analysis Phase"] --> ENT2["PRD + UX Design"]
        ENT2 --> ENT3["Architecture + Readiness Check"]
        ENT3 --> ENT4["Sprint Cycle + QA + Retros"]
    end
```

| Track | Cuándo usar | Fases |
|-------|-------------|-------|
| **Quick Flow** | Bugs, features pequeños, trabajo bien entendido | Solo Fase 4 (via quick-dev) |
| **BMad Method** | Proyectos medianos (~5-15 stories) | Fases 2, 3, 4 |
| **Enterprise** | Proyectos grandes, equipos, regulación | Fases 1, 2, 3, 4 completas |

---

## 15. Configuración del Proyecto (`config.yaml`)

El archivo `_bmad/bmm/config.yaml` centraliza la configuración:

```yaml
project_name: sgen_bmad
user_skill_level: intermediate
planning_artifacts: "{project-root}/_bmad-output/planning-artifacts"
implementation_artifacts: "{project-root}/_bmad-output/implementation-artifacts"
project_knowledge: "{project-root}/docs"

user_name: SGEN
communication_language: Spanish
document_output_language: English
output_folder: "{project-root}/_bmad-output"
```

**Variables clave:**

- `communication_language` — Idioma de interacción con el usuario (Spanish)
- `document_output_language` — Idioma de los artefactos generados (English)
- `user_skill_level` — Afecta el estilo de comunicación, no el código
- `planning_artifacts` / `implementation_artifacts` — Rutas de output

---

## 16. Sistema bmad-help

`bmad-help` es el **sistema nervioso central** de BMAD:

- **Analiza** el estado actual del proyecto (artefactos existentes)
- **Detecta** qué workflows se han completado
- **Recomienda** el siguiente paso basado en fase/secuencia
- **Se ejecuta automáticamente** al final de cada workflow
- **Responde preguntas** sobre BMAD de forma contextual

**Lógica de routing:**

1. Carga el catálogo unificado (`bmad-help.csv`)
2. Resuelve paths de output y configuración de cada módulo
3. Busca documentación del proyecto para grounding
4. Detecta módulo activo
5. Analiza qué se ha completado (por artefactos y conversación)
6. Presenta opcionales primero, luego el siguiente obligatorio

---

## 17. Personalización de este Repositorio

Este repositorio (`sgen_bmad`) tiene personalizaciones específicas:

### Critical Actions en Agentes

Todos los agentes tienen acciones críticas para aplicar las políticas de seguridad del proyecto:

```yaml
critical_actions:
  - "SI docs/FRONT_security.md existe: ANTES de sugerencias FRONTEND leer y aplicarla"
  - "SI docs/BACK_security.md existe: ANTES de sugerencias BACKEND leer y aplicarla"
  - "SI docs/MOBILE_security.md existe: ANTES de sugerencias MOBILE leer y aplicarla"
  - "SI docs/OWASP_general.md existe: PARA CUALQUIER SUGERENCIA leer y aplicarla"
  - "SI docs/FAQ_chatbot_bestpractices.md existe: SI se sugiere CHATBOT leer y aplicarla"
```

### Documentación de Seguridad Disponible

| Archivo | Descripción |
|---------|-------------|
| `docs/FRONT_security.md` | Reglas de seguridad frontend |
| `docs/BACK_security.md` | Reglas de seguridad backend |
| `docs/MOBILE_security.md` | Reglas de seguridad mobile |
| `docs/OWASP_general.md` | Guías OWASP generales |
| `docs/FAQ_chatbot_bestpractices.md` | Best practices para chatbots |
| `docs/constitucionSGEN.md` | Constitución del proyecto SGEN |

---

## 18. Roadmap de BMAD

### En Progreso

- **Universal Skills Architecture** — Write once, run everywhere
- **BMad Builder v1** — Crear agentes y workflows con evals y degradación graceful
- **Project Context System** — Contexto framework-aware que evoluciona
- **Centralized Skills** — Instalar una vez, usar en todos los proyectos
- **Adaptive Skills** — Variantes optimizadas por herramienta (Claude, Codex, etc.)

### Próximamente

- **Skill Marketplace** — Descubrir e instalar skills comunitarios
- **Workflow Customization** — Integrar Jira, Linear, outputs custom
- **Phase 1-3 Optimization** — Planificación ultra-rápida con sub-agentes
- **Enterprise Ready** — SSO, audit logs, team workspaces
- **Dev Loop Automation** — Autopilot opcional para desarrollo
- **Official UI** — Interfaz gráfica para el ecosistema BMAD

---

## 19. Mejores Prácticas

1. **Siempre chat fresco** — Iniciar un nuevo chat para cada workflow
2. **Seguir la secuencia** — Los pasos obligatorios bloquean el avance
3. **Usar bmad-help** — Es la guía más rápida para desatascarse
4. **project-context.md** — Crearlo antes de implementar para consistencia
5. **Code review con otro LLM** — Usar un modelo diferente al que implementó
6. **Validar antes de implementar** — `check-implementation-readiness` es altamente recomendado
7. **No saltar pasos** — Los workflows tienen gates de validación por razón

---

## 20. Resumen Ejecutivo

BMAD es un **framework de desarrollo AI-native** que transforma el proceso de software en un flujo orquestado de agentes especializados. Su propuesta de valor central es:

- **Contexto progresivo** — Cada artefacto alimenta al siguiente, eliminando decisiones inconsistentes
- **Agentes con personalidad** — 10 agentes con roles definidos que guían al usuario
- **Workflows disciplinados** — Micro-file architecture con ejecución secuencial estricta
- **Flexibilidad** — 3 tracks (Quick Flow, Method, Enterprise) según complejidad
- **Extensibilidad** — Skills, agentes y módulos personalizables
- **IDE-agnostic** — Funciona con Claude Code, Cursor, Windsurf, Codex CLI

El resultado: **software construido con consistencia, trazabilidad y calidad**, guiado por IA pero controlado por el humano en cada decisión crítica.
