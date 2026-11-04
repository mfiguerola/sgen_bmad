# BMAD Method — Análisis Completo

> **⚠️ Documento histórico:** este análisis describe BMAD ≤6.10 (skills como `bmad-create-story`, `bmad-dev-story`, `bmad-quick-dev` y el catálogo de la época). El repo instaló **6.12.4** el 2026-11-04 — desde 6.11.0 el catálogo se consolidó (`bmad-build`, `bmad-review`, `bmad-deep-recon`, `bmad-project-context`, `bmad-walkthrough`) y varias skills fueron eliminadas. Ver `.devin/rules/workflow.md` para el mapeo fase→skill vigente.
>
> **Versión analizada:** 6.8.0  
> **Fuentes:** [docs.bmad-method.org](https://docs.bmad-method.org/), repositorio local `sgen_bmad`  
> **Fecha de análisis:** 2026-06-03  
> **Última instalación:** 2026-06-03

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
| **core** | Plataforma base: skills universales, brainstorming, reviews, help, customize | 6.8.0 |
| **bmm** (BMad Method) | Módulo principal: agentes, workflows de las 4 fases, implementación completa | 6.8.0 |

### Estructura de Carpetas del Repositorio

```
sgen_bmad/
├── _bmad/                          # Configuración y motor BMAD
│   ├── _config/                    # Manifiestos y catálogos
│   │   ├── manifest.yaml           # Versión instalada y módulos
│   │   ├── skill-manifest.csv      # Registro de todos los skills
│   │   ├── bmad-help.csv           # Catálogo unificado para bmad-help
│   │   └── files-manifest.csv      # Inventario completo de archivos
│   ├── config.toml                 # Config principal (installer-managed, read-only)
│   ├── config.user.toml            # Config personal del usuario (installer-managed)
│   ├── custom/                     # Personalizaciones (no sobreescrito por installer)
│   │   ├── config.toml             # Overrides de equipo (committed)
│   │   ├── config.user.toml        # Overrides personales (gitignored)
│   │   ├── bmad-agent-analyst.toml # Persistent facts para Mary
│   │   ├── bmad-agent-architect.toml
│   │   ├── bmad-agent-dev.toml
│   │   └── bmad-agent-pm.toml
│   ├── scripts/                    # Scripts de resolución de config
│   │   ├── resolve_config.py
│   │   └── resolve_customization.py
│   ├── core/                       # Módulo Core (skills directamente dentro)
│   │   ├── config.yaml
│   │   ├── module-help.csv
│   │   └── bmad-*/                 # Skills: help, brainstorming, party-mode, etc.
│   └── bmm/                        # Módulo BMad Method
│       ├── config.yaml             # Configuración del módulo
│       ├── module-help.csv
│       ├── 1-analysis/             # Fase 1: Análisis (skills + research/)
│       ├── 2-plan-workflows/       # Fase 2: Planificación
│       ├── 3-solutioning/          # Fase 3: Solucionamiento
│       └── 4-implementation/       # Fase 4: Implementación
├── _bmad-output/                   # Artefactos generados
│   ├── planning-artifacts/         # PRD, arquitectura, epics, UX
│   └── implementation-artifacts/   # Sprint status, stories, specs
├── .agents/
│   └── skills/                     # Skills instalados para el IDE (symlinks)
├── .windsurf/
│   └── skills/                     # Skills custom de Windsurf (sng-visual-qa, validate-prd-consistency)
└── docs/                           # Documentación del proyecto
```

---

## 3. Las Fases del BMad Method (BMM)

BMAD sigue un flujo progresivo inspirado en metodologías ágiles, al cual en SGEN hemos añadido una **Fase 0** inicial y obligatoria para asentar los fundamentos y reglas de negocio del proyecto. Cada fase produce documentos que informan a la siguiente, garantizando que los agentes siempre sepan **qué construir y por qué**.

En la versión 6.8.0, se establece la etapa de **Handoff Técnico (`bmad-spec`)** como un puente formal de unificación y traducción técnica entre la planificación (negocio) y las soluciones de ingeniería.

```mermaid
graph TD
    F0["🧱 Fase 0: Project Foundation<br/>(SGEN Pre-BMad Setup)"] --> A["🔍 Fase 1: Análisis<br/>(Opcional)"]
    F0 --> B["📋 Fase 2: Planificación<br/>(Obligatoria)"]
    A --> B
    B --> SP["🌉 Handoff Técnico: bmad-spec<br/>(Altamente Recomendado)"]
    SP --> C["🏗️ Fase 3: Solucionamiento<br/>(Obligatoria)"]
    B -->|Flujo Clásico| C
    C --> D["💻 Fase 4: Implementación<br/>(Obligatoria)"]
    
    QF["🚀 Quick Flow<br/>(Track paralelo)"] -.-> D

    style F0 fill:#eceff1,stroke:#607d8b
    style A fill:#e8f5e9,stroke:#4caf50
    style B fill:#e3f2fd,stroke:#2196f3
    style SP fill:#eceff1,stroke:#607d8b
    style C fill:#fff3e0,stroke:#ff9800
    style D fill:#fce4ec,stroke:#e91e63
    style QF fill:#f3e5f5,stroke:#9c27b0
```

### 3.0 Fase 0: Project Foundation (SGEN Pre-BMad Setup)

**Objetivo**: Definir las reglas, restricciones, estándares y contexto inicial del proyecto antes de arrancar los workflows de BMAD.

📁 `docs/project/project-context-docs/`

| Documento | Contenido |
|-----------|-----------|
| `1.vision.md` | Visión del proyecto, objetivos y métricas de éxito |
| `2.business_rules.md` | Lógica de negocio y reglas de validación |
| `3.users.md` | Personas de usuario, roles y permisos |
| `4.technical_stack.md` | Decisiones tecnológicas y patrones de arquitectura |
| `5.data_architecture.md` | Esquema de base de datos y flujos de datos |
| `6.integration_contracts.md` | APIs externas e integraciones |
| `7.ui_ux_standards.md` | Sistema de diseño y patrones de interfaz de usuario |
| `8.deployment_operations.md` | DevOps, CI/CD e infraestructura |
| `9.monitoring_observability.md` | Registro de logs, métricas y alertas |
| `10.quality_assurance.md` | Estrategia de pruebas y proceso de aseguramiento de calidad |
| `11.security.md` | Estándares de seguridad y cumplimiento normativo |
| `12.scope.md` | Alcance del MVP y exclusiones |

**Herramientas**: Creación manual de documentos o utilización de la skill `bmad-document-project` (para proyectos existentes o brownfield).

### 3.1 Fase 1: Análisis (Opcional)

Explora el espacio del problema y valida ideas antes de comprometerse con la planificación.

| Workflow | Skill | Agente | Output |
|----------|-------|--------|--------|
| Brainstorm Project | `bmad-brainstorming` | Mary (Analyst) 📊 | brainstorming session |
| Market Research | `bmad-market-research` | Mary (Analyst) 📊 | Research documents |
| Domain Research | `bmad-domain-research` | Mary (Analyst) 📊 | Research documents |
| Technical Research | `bmad-technical-research` | Mary (Analyst) 📊 | Research documents |
| Create Brief | `bmad-product-brief` | Mary (Analyst) 📊 | product brief |
| PRFAQ Challenge | `bmad-prfaq` | Mary (Analyst) 📊 | prfaq document |

### 3.2 Fase 2: Planificación (Obligatoria)

Define **qué construir** y para quién.

| Workflow | Skill | Agente | Output | Obligatorio |
|----------|-------|--------|--------|-------------|
| Create/Edit/Validate PRD | `bmad-prd` | John (PM) 📋 | `prd.md` / `addendum.md` | ✅ Sí |
| Create UX | `bmad-ux` | Sally (UX Designer) 🎨 | `DESIGN.md` / `EXPERIENCE.md` | No |

### Transición: Handoff Técnico (Altamente Recomendado)

Destila y unifica la visión de negocio (PRD) y la visual (UX) en un contrato técnico inalterable para las máquinas.

| Workflow | Skill | Agente | Output | Obligatorio |
|----------|-------|--------|--------|-------------|
| Technical Distillation | `bmad-spec` | Amelia (Dev) 💻 / Winston (Architect) 🏗️ | `SPEC.md` + Companions | No |

### 3.3 Fase 3: Solucionamiento (Obligatoria)

Decide **cómo construirlo** y desglosa el trabajo en historias basándose de manera prioritaria en el contrato técnico (`SPEC.md`).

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
| Sprint Planning | `bmad-sprint-planning` | Amelia (Dev) 💻 | sprint status | ✅ Sí |
| Sprint Status | `bmad-sprint-status` | Amelia (Dev) 💻 | Status summary | No |
| Create Story | `bmad-create-story` (create) | Amelia (Dev) 💻 | story file | ✅ Sí |
| Validate Story | `bmad-create-story` (validate) | Amelia (Dev) 💻 | story validation report | ✅ Sí  |
| Dev Story | `bmad-dev-story` | Amelia (Dev) 💻 | Code implementation | ✅ Sí |
| Code Review | `bmad-code-review` | Amelia (Dev) 💻 | Review findings | ✅ Sí  |
| Checkpoint | `bmad-checkpoint-preview` | Amelia (Dev) 💻 | Human review walkthrough | No |
| QA Automation Test | `bmad-qa-generate-e2e-tests` | Amelia (Dev) 💻 | Test suite | No |
| Correct Course | `bmad-correct-course` | Amelia (Dev) 💻 | Change proposal | No |
| Retrospective | `bmad-retrospective` | Amelia (Dev) 💻 | Retrospective report | No |

### 3.5 Quick Flow (Track Paralelo)

Para trabajo pequeño y bien entendido — disponible **en cualquier momento**:

| Workflow | Skill | Agente | Output |
|----------|-------|--------|--------|
| Quick Dev | `bmad-quick-dev` | Amelia (Dev) � | spec + código |

---

## 4. Diagrama Completo del Flujo de Trabajo

```mermaid
flowchart TD
    START([🚀 Inicio]) --> INSTALL["npx bmad-method install"]
    INSTALL --> HELP["bmad-help<br/>¿Qué hago primero?"]
    
    subgraph PHASE0["🧱 FASE 0: PROJECT FOUNDATION (SGEN Setup)"]
        PCD["12 Project Context Docs<br/>(docs/project/)"]
    end
    
    subgraph PHASE1["📊 FASE 1: ANÁLISIS (Opcional)"]
        BP[Brainstorming] --> RES[Research<br/>Market / Domain / Technical]
        RES --> CB[Create Brief]
        RES --> WB[PRFAQ Challenge]
    end

    subgraph PHASE2["📋 FASE 2: PLANIFICACIÓN"]
        CP["✅ PRD: bmad-prd<br/>(Create / Edit / Validate)"]
        CU["🎨 UX: bmad-ux<br/>(DESIGN.md / EXPERIENCE.md)"]
        CP & CU --> SPEC["🌉 Handoff: bmad-spec<br/>(SPEC.md + Companions)"]
    end

    subgraph PHASE3["🏗️ FASE 3: SOLUCIONAMIENTO"]
        SPEC --> CA["✅ Create Architecture<br/>(Obligatorio)"]
        SPEC --> CE["✅ Create Epics & Stories<br/>(Obligatorio)"]
        CA & CE --> GPC[Generate Project Context]
        CE --> IR["✅ Check Implementation Readiness<br/>(Obligatorio)"]
    end

    subgraph PHASE4["💻 FASE 4: IMPLEMENTACIÓN"]
        SP["✅ Sprint Planning<br/>(Obligatorio)"] --> CYCLE
        
        subgraph CYCLE["🔄 Ciclo por Historia"]
            CS["✅ Create Story"] --> VS[Validate Story]
            VS --> DS["✅ Dev Story"]
            DS --> CR[Code Review]
            CR -->|Issues| DS
            CR -->|Approved| CK[Checkpoint]
            CK --> CS2{¿Más historias?}
            CS2 -->|Sí| CS
            CS2 -->|No| ER[Retrospective]
        end
    end

    HELP --> PHASE0
    PHASE0 --> PHASE1
    PHASE0 --> PHASE2
    PHASE1 --> PHASE2
    PHASE2 --> PHASE3
    PHASE3 --> PHASE4
    
    HELP -.->|Quick Flow| QF["🚀 bmad-quick-dev<br/>Anytime: Intent → Code"]

    style PHASE0 fill:#eceff1,stroke:#607d8b
    style PHASE1 fill:#e8f5e9,stroke:#4caf50
    style PHASE2 fill:#e3f2fd,stroke:#2196f3
    style PHASE3 fill:#fff3e0,stroke:#ff9800
    style PHASE4 fill:#fce4ec,stroke:#e91e63
```

---

## 5. Catálogo de Agentes

BMAD define **6 agentes especializados** declarados en `config.toml`, cada uno con nombre, personalidad, rol y estilo de comunicación únicos.

### Agentes del Módulo BMM

| Icono | Nombre | Título | Rol | Fase Principal |
|-------|--------|--------|-----|----------------|
| 📊 | **Mary** | Business Analyst | Strategic analyst, requirements expert, grounds findings in evidence | Fase 1 |
| 📋 | **John** | Product Manager | PRD creation, Jobs-to-be-Done, user value first | Fase 2-3 |
| 🎨 | **Sally** | UX Designer | Empathy + edge-case rigor, starts simple, user needs | Fase 2 |
| 🏗️ | **Winston** | System Architect | Boring technology, developer productivity, trade-offs | Fase 3 |
| 💻 | **Amelia** | Senior Software Engineer | Test-first (red-green-refactor), story execution, all implementation | Fase 4 + Quick Flow |
| 📚 | **Paige** | Technical Writer | CommonMark/DITA/OpenAPI, diagrams over walls of text | Cualquier fase |

> **Nota v6.6.0:** Los roles de Scrum Master (Bob), QA (Quinn) y Quick Flow Solo Dev (Barry) ya no son agentes declarados independientemente. Sus funciones están integradas en los skills correspondientes ejecutados por el agente Amelia (Dev) o directamente por el skill.

### Personalización de Agentes

En v6.6.0, la personalización se realiza mediante archivos TOML en `_bmad/custom/`:

```toml
# Ejemplo: _bmad/custom/bmad-agent-analyst.toml
[agent]
persistent_facts = [
  "file:{project-root}/docs/OWASP_general.md",
  "If docs/FRONT_security.md exists: before any FRONTEND suggestion, read and apply it.",
  "If docs/BACK_security.md exists: before any BACKEND suggestion, read and apply it.",
  "Validate security recommendations only using rules from documents actually loaded.",
]
```

**Sistema de capas de configuración (deep-merge):**

1. `_bmad/config.toml` — Base installer-managed (read-only, se regenera en cada install)
2. `_bmad/config.user.toml` — Personal installer-managed (user_name, language)
3. `_bmad/custom/config.toml` — Overrides de equipo (committed al repo)
4. `_bmad/custom/config.user.toml` — Overrides personales (gitignored)
5. `_bmad/custom/bmad-agent-*.toml` — Persistent facts por agente

En este repositorio, los agentes tienen `persistent_facts` para aplicar las políticas de seguridad definidas en `docs/` (OWASP, seguridad frontend/backend/mobile, chatbot best practices).

---

## 6. Catálogo Completo de Skills

### Skills del Módulo Core (Universales — Disponibles en cualquier fase)

| Skill | Código | Descripción |
|-------|--------|-------------|
| **bmad-help** | BH | Guía inteligente: analiza estado actual y recomienda siguiente paso |
| **bmad-brainstorming** | BSP | Sesiones de ideación con técnicas creativas diversas |
| **bmad-party-mode** | PM | Orquesta discusiones grupales multi-agente |
| **bmad-advanced-elicitation** | — | Push al LLM para reconsiderar y refinar outputs (Socratic, Red Team, etc.) |
| **bmad-customize** | BC | Crea/actualiza overrides de personalización en `_bmad/custom/` |
| **bmad-spec** | SP | Destilar cualquier input (correo, PRD, dump) al contrato técnico estándar (`SPEC.md` + Companions) |
| **bmad-editorial-review-prose** | EP | Copy-editor clínico para problemas de comunicación |
| **bmad-editorial-review-structure** | ES | Editor estructural: cortes, reorganización, simplificación |
| **bmad-review-adversarial-general** | AR | Revisión cínica adversarial de contenido |
| **bmad-review-edge-case-hunter** | ECH | Caza exhaustiva de edge cases no manejados |
| **bmad-index-docs** | ID | Genera/actualiza index.md para escaneo rápido por LLM |
| **bmad-shard-doc** | SD | Divide documentos grandes en archivos por secciones |

### Skills del Módulo BMM (Por Fase)

#### Fase 1 — Análisis
| Skill | Código | Descripción |
|-------|--------|-------------|
| `bmad-agent-analyst` | — | Cargar agente Mary (Business Analyst) |
| `bmad-agent-tech-writer` | — | Cargar agente Paige (Tech Writer) |
| `bmad-product-brief` | CB | Crear/actualizar product brief (gentler approach) |
| `bmad-prfaq` | WB | Working Backwards PRFAQ challenge (stress-test de concepto) |
| `bmad-document-project` | DP | Documentar proyectos brownfield para contexto IA |
| `bmad-domain-research` | DR | Investigación de dominio e industria |
| `bmad-market-research` | MR | Investigación de mercado y competencia |
| `bmad-technical-research` | TR | Investigación técnica y arquitectura |

#### Fase 2 — Planificación
| Skill | Código | Descripción |
|-------|--------|-------------|
| `bmad-agent-pm` | — | Cargar agente John (PM) |
| `bmad-agent-ux-designer` | — | Cargar agente Sally (UX Designer) |
| `bmad-prd` | PRD | Facilitación de PRD completa (Create, Edit, Validate) con reporte HTML |
| `bmad-ux` | CU | Planificar patrones de experiencia de usuario y estilo visual (DESIGN.md / EXPERIENCE.md) |

#### Fase 3 — Solucionamiento
| Skill | Código | Descripción |
|-------|--------|-------------|
| `bmad-agent-architect` | — | Cargar agente Winston (Architect) |
| `bmad-create-architecture` | CA | Crear decisiones de arquitectura |
| `bmad-create-epics-and-stories` | CE | Desglosar requisitos en epics y stories |
| `bmad-generate-project-context` | GPC | Generar project-context.md con reglas de IA |
| `bmad-check-implementation-readiness` | IR | Validar cohesión PRD/UX/Architecture/Epics |

#### Fase 4 — Implementación
| Skill | Código | Descripción |
|-------|--------|-------------|
| `bmad-agent-dev` | — | Cargar agente Amelia (Dev) |
| `bmad-sprint-planning` | SP | Generar sprint status desde epics |
| `bmad-sprint-status` | SS | Resumir estado del sprint y routing |
| `bmad-create-story` (create) | CS | Crear story file con contexto completo |
| `bmad-create-story` (validate) | VS | Validar story antes de desarrollo |
| `bmad-dev-story` | DS | Ejecutar implementación de una story |
| `bmad-code-review` | CR | Revisión adversarial de código (3 capas) |
| `bmad-checkpoint-preview` | CK | Human-in-the-loop review guiado de cambios |
| `bmad-qa-generate-e2e-tests` | QA | Generar tests E2E automatizados |
| `bmad-correct-course` | CC | Gestionar cambios significativos durante sprint |
| `bmad-retrospective` | ER | Revisión post-epic de lecciones aprendidas |
| `bmad-quick-dev` | QQ | Implements intent → code (anytime) |

---

## 7. Arquitectura Técnica de Skills y Workflows

### Cómo funciona un Skill

Cada skill se define en un archivo `SKILL.md` con frontmatter YAML:

```yaml
---
name: bmad-prd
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
    participant DEV as 💻 Amelia (Dev)
    participant USER as 👤 Usuario
    
    DEV->>DEV: bmad-create-story (create)
    Note over DEV: Genera story-[slug].md<br/>con contexto completo
    
    DEV->>DEV: bmad-create-story (validate)
    Note over DEV: Valida completitud<br/>antes de desarrollo
    
    DEV->>DEV: bmad-dev-story
    Note over DEV: Red-Green-Refactor<br/>por cada task/subtask
    
    DEV->>DEV: Tests + Validación
    DEV->>DEV: Status → "review"
    
    DEV->>DEV: bmad-code-review
    Note over DEV: 3 capas de revisión:<br/>Blind Hunter<br/>Edge Case Hunter<br/>Acceptance Auditor
    
    alt Issues encontrados
        DEV->>DEV: Volver a dev-story (fix)
    else Aprobado
        DEV->>USER: bmad-checkpoint-preview
        Note over USER: Human-in-the-loop<br/>review del cambio
        DEV->>DEV: Story → "done"
    end
    
    opt Tests E2E
        DEV->>DEV: bmad-qa-generate-e2e-tests
    end
    
    opt Fin de Epic
        DEV->>DEV: bmad-retrospective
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

`bmad-quick-dev` implementa cualquier intent, requirement, story, bug fix o change request produciendo código limpio que sigue la arquitectura existente. Disponible **anytime** (no requiere fases previas).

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
- Sigue los patrones y convenciones existentes del proyecto

---

## 13. Workflows Universales (Anytime)

Estos workflows están disponibles en cualquier momento del proyecto:

| Workflow | Código | Módulo | Descripción |
|----------|--------|--------|-------------|
| Document Project | DP | BMM | Analizar proyecto existente para documentación IA |
| Generate Project Context | GPC | BMM | Generar project-context.md desde codebase |
| Quick Dev | QQ | BMM | Implementar cualquier intent/bug/feature → code |
| Correct Course | CC | BMM | Navegar cambios significativos en sprint |
| Write Document | WD | BMM | Tech writer con best practices (multi-turn) |
| Update Standards | US | BMM | Actualizar documentation-standards.md |
| Mermaid Generate | MG | BMM | Crear diagrama Mermaid |
| Validate Document | VD | BMM | Validar documento contra estándares |
| Explain Concept | EC | BMM | Explicar conceptos técnicos complejos |
| BMad Help | BH | Core | Guía contextual y recomendaciones |
| Brainstorming | BSP | Core | Ideación con técnicas interactivas |
| Party Mode | PM | Core | Discusiones multi-agente |
| BMad Customize | BC | Core | Crear/editar overrides sin TOML manual |
| Index Docs | ID | Core | Crear index para escaneo rápido |
| Shard Document | SD | Core | Dividir documentos grandes |
| Editorial Review (Prose) | EP | Core | Revisión de prosa |
| Editorial Review (Structure) | ES | Core | Revisión estructural |
| Adversarial Review | AR | Core | Revisión crítica adversarial |
| Edge Case Hunter | ECH | Core | Caza de edge cases |
| BMad Spec | SP | Core | Destilar cualquier input a SPEC.md + Companions |

---

## 14. Tracks de Planificación

BMAD ofrece tres tracks según la complejidad del proyecto:

```mermaid
graph TD
    subgraph QF["🚀 Quick Flow"]
        QF1["bmad-quick-dev"] --> QF2["Spec + Implementation<br/>en un solo workflow"]
    end
    
    subgraph BM["📋 BMad Method"]
        BM0["Fase 0: Foundation"] --> BM1["PRD"]
        BM1 --> BM1_5["Spec (bmad-spec)"]
        BM1_5 --> BM2["Architecture"]
        BM2 --> BM3["Epics & Stories"]
        BM3 --> BM4["Sprint Cycle"]
    end
    
    subgraph ENT["🏢 Enterprise"]
        ENT0["Fase 0: Foundation"] --> ENT1["Full Analysis Phase"]
        ENT1 --> ENT2["PRD + UX Design (bmad-ux)"]
        ENT2 --> ENT2_5["Spec (bmad-spec)"]
        ENT2_5 --> ENT3["Architecture + Readiness Check"]
        ENT3 --> ENT4["Sprint Cycle + QA + Retros"]
    end
```

| Track | Cuándo usar | Fases |
|-------|-------------|-------|
| **Quick Flow** | Bugs, features pequeños, trabajo bien entendido | Anytime (via quick-dev) |
| **BMad Method** | Proyectos medianos (~5-15 stories) | Fases 0, 2, 3, 4 |
| **Enterprise** | Proyectos grandes, equipos, regulación | Fases 0, 1, 2, 3, 4 completas |

---

## 15. Configuración del Proyecto (Layered TOML)

A partir de v6.6.0, la configuración usa un **sistema de capas TOML** en lugar de un solo `config.yaml`. Los archivos YAML de módulo siguen existiendo como copia derivada pero la fuente de verdad son los TOML.

### Archivo principal: `_bmad/config.toml` (installer-managed, read-only)

```toml
[core]
project_name = "sgen_bmad"
document_output_language = "English"
output_folder = "{project-root}/_bmad-output"

[modules.bmm]
planning_artifacts = "{project-root}/_bmad-output/planning-artifacts"
implementation_artifacts = "{project-root}/_bmad-output/implementation-artifacts"
project_knowledge = "{project-root}/docs"

[agents.bmad-agent-analyst]
module = "bmm"
team = "software-development"
name = "Mary"
title = "Business Analyst"
icon = "📊"
description = "..."
```

### Archivo personal: `_bmad/config.user.toml` (installer-managed)

```toml
[core]
user_name = "Eva"
communication_language = "Spanish"

[modules.bmm]
user_skill_level = "intermediate"
```

### Archivos de módulo derivados: `_bmad/bmm/config.yaml`, `_bmad/core/config.yaml`

Estos se regeneran por el installer y contienen los valores resueltos para cada módulo.

**Variables clave:**

- `communication_language` — Idioma de interacción con el usuario (Spanish)
- `document_output_language` — Idioma de los artefactos generados (English)
- `user_skill_level` — Afecta el estilo de comunicación, no el código
- `user_name` — Nombre del usuario (Eva)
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

### Persistent Facts en Agentes

Los agentes personalizados usan `persistent_facts` en archivos TOML en `_bmad/custom/`:

| Archivo | Agente | Estrategia de seguridad |
|---------|--------|------------------------|
| `bmad-agent-analyst.toml` | Mary | OWASP + conditional FRONT/BACK/MOBILE/CHATBOT |
| `bmad-agent-architect.toml` | Winston | OWASP + BACK + conditional FRONT/MOBILE/CHATBOT |
| `bmad-agent-dev.toml` | Amelia | OWASP + BACK + FRONT + conditional MOBILE/CHATBOT |
| `bmad-agent-pm.toml` | John | OWASP + conditional FRONT/BACK/MOBILE/CHATBOT |

**Patrón de los facts:**

```toml
[agent]
persistent_facts = [
  "file:{project-root}/docs/OWASP_general.md",                    # Siempre cargado
  "file:{project-root}/docs/BACK_security.md",                     # Cargado directamente (dev/architect)
  "If docs/FRONT_security.md exists: before any FRONTEND suggestion, read and apply it.",
  "If docs/MOBILE_security.md exists: before any MOBILE suggestion, read and apply it.",
  "If docs/FAQ_chatbot_bestpractices.md exists and a CHATBOT feature is being discussed: read and apply it.",
  "Validate security recommendations only using the rules from documents that are actually loaded or available.",
]
```

### Documentación de Seguridad Disponible

| Archivo | Descripción |
|---------|-------------|
| `docs/FRONT_security.md` | Reglas de seguridad frontend |
| `docs/BACK_security.md` | Reglas de seguridad backend |
| `docs/MOBILE_security.md` | Reglas de seguridad mobile |
| `docs/OWASP_general.md` | Guías OWASP generales |
| `docs/FAQ_chatbot_bestpractices.md` | Best practices para chatbots |
| `docs/ConstitucionGen1.4.0.md` | Constitución global de agentes (v1.4.0) |

### Skills Custom de Windsurf

En `.windsurf/skills/` hay skills personalizados no incluidos en BMad:

| Skill | Descripción |
|-------|-------------|
| `sng-visual-qa` | Visual QA: compara diseño Figma vs implementación en browser |
| `validate-prd-consistency` | Valida PRD contra los 12 documentos de contexto en `docs/project/` |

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
- **Agentes con personalidad** — 6 agentes declarados con roles definidos que guían al usuario
- **Workflows disciplinados** — Micro-file architecture con ejecución secuencial estricta
- **Flexibilidad** — 3 tracks (Quick Flow, Method, Enterprise) según complejidad
- **Extensibilidad** — Skills, agentes y módulos personalizables via layered TOML
- **IDE-agnostic** — Funciona con Claude Code, Cursor, Windsurf, Codex CLI
- **Configuración por capas** — config.toml → config.user.toml → custom/ con deep-merge

El resultado: **software construido con consistencia, trazabilidad y calidad**, guiado por IA pero controlado por el humano en cada decisión crítica.
