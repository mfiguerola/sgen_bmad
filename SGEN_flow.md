# BMAD Method — Análisis Completo

> **Versión instalada:** 6.12.4  
> **Fuentes:** [docs.bmad-method.org](https://docs.bmad-method.org/), repositorio local `sgen_bmad`  
> **Última actualización:** 2026-11-05

---

## 1. ¿Qué es BMAD?

**BMAD (Build More Architect Dreams)** es un framework de desarrollo impulsado por IA que guía la construcción de software desde la ideación y planificación hasta la implementación agéntica. Proporciona:

- **Agentes de IA especializados** con personalidades y roles definidos
- **Workflows guiados** que estructuran cada fase del desarrollo mediante snapshots inmutables y micro-pasos
- **Planificación inteligente** que se adapta a la complejidad del proyecto
- **Gestión progresiva del contexto** donde cada documento alimenta al siguiente

Funciona con cualquier asistente de IA que soporte skills o prompts de sistema personalizados: Windsurf, Claude Code, Cursor, Codex CLI, etc.

---

## 2. Arquitectura del Ecosistema

BMAD se compone de **módulos** instalables. En este repositorio hay tres módulos activos (31 skills desplegadas en `.agents/skills/`):

| Módulo | Descripción | Origen / Versión |
|--------|-------------|------------------|
| **core** | Plataforma base: skills universales (`bmad-help`, `bmad-brainstorming`, `bmad-review`, `bmad-spec`, `bmad-deep-recon`, `bmad-forge-idea`, `bmad-party-mode`, `bmad-customize`, `bmad-advanced-elicitation`) | Built-in (`6.12.4`) |
| **bmm** (BMad Method) | Módulo principal: 5 agentes especializados y workflows de análisis, planificación, arquitectura e implementación (`bmad-build`, `bmad-code-review`, etc.) | Built-in (`6.12.4`) |
| **sng** (SNG Project Extensions) | Módulo propio del proyecto (`sng-atdd` y `sng-investigate`), instalado vía `--custom-source ./tools/bmad-sng` | Custom (`tools/bmad-sng/`) |

### Estructura de Carpetas del Repositorio

```
sgen_bmad/
├── Makefile                        # Target `make bmad-update` (reinstalación reproducible con --custom-source y --no-shims)
├── _bmad/                          # Configuración y motor BMAD
│   ├── _config/                    # Manifiestos y catálogos
│   │   ├── manifest.yaml           # Versión instalada y módulos (core, bmm, sng)
│   │   ├── skill-manifest.csv      # Registro de las 31 skills instaladas
│   │   ├── bmad-help.csv           # Catálogo unificado para bmad-help
│   │   └── files-manifest.csv      # Inventario completo de archivos con hashes SHA-256
│   ├── config.toml                 # Config principal (installer-managed, read-only)
│   ├── config.user.toml            # Config personal del usuario (gitignored, local)
│   ├── custom/                     # Personalizaciones de equipo (preservadas en cada install)
│   │   ├── config.toml             # Overrides de equipo (committed)
│   │   ├── config.user.toml        # Overrides personales (gitignored)
│   │   ├── bmad-agent-*.toml       # Persistent facts para Mary, Winston, Amelia y John
│   │   ├── bmad-build.toml         # Gate ATDD, handoff a subagente y seguridad en implementación interactiva
│   │   ├── bmad-build-auto.toml    # Gate ATDD, handoff a subagente y seguridad en implementación desatendida
│   │   ├── bmad-code-review.toml   # Auditoría ATDD, higiene de tests y seguridad en code review
│   │   └── bmad-*.toml             # Overrides de architecture, prd, ux, walkthrough, qa, epics
│   ├── render/                     # Snapshots inmutables generados en runtime por render_skill.py (gitignored)
│   ├── scripts/                    # Scripts de resolución y renderizado (ejecutados vía `uv run`)
│   │   ├── config_utils.py
│   │   ├── memlog.py
│   │   ├── render_skill.py
│   │   ├── resolve_config.py
│   │   └── resolve_customization.py
│   ├── core/                       # Config y catálogo del módulo Core
│   │   ├── config.yaml
│   │   └── module-help.csv
│   ├── bmm/                        # Config, catálogo y assets del módulo BMM
│   │   ├── config.yaml
│   │   └── module-help.csv
│   └── sng/                        # Config y catálogo del módulo SNG
│       ├── config.yaml
│       └── module-help.csv
├── tools/
│   └── bmad-sng/                   # Fuente de verdad del módulo `sng` (sng-atdd + sng-investigate)
├── .agents/
│   └── skills/                     # 31 skills desplegadas por el instalador de BMAD (core + bmm + sng)
├── .devin/
│   ├── rules/                      # Reglas siempre activas (workflow.md, project.md, engram.md, etc.)
│   └── skills/                     # Skills específicas de SGEN (sng-visual-qa, sng-spec-sync, validate-prd-consistency)
├── _bmad-output/                   # Artefactos generados durante el ciclo de vida del proyecto
│   ├── planning-artifacts/         # PRD, arquitectura, epics, UX, research
│   ├── specs/                      # Contratos SPEC.md + companions + stories.yaml (bmad-spec)
│   └── implementation-artifacts/   # sprint-status.yaml, specs de historias, investigaciones
└── docs/                           # Documentación fundacional (docs/project/) y guías de seguridad/accesibilidad
```

---

## 3. Las Fases del BMad Method (BMM)

BMAD sigue un flujo progresivo inspirado en metodologías ágiles, al cual en SGEN hemos añadido una **Fase 0** inicial y obligatoria para asentar los fundamentos y reglas de negocio del proyecto, así como un **Gate ATDD (`sng-atdd`)** obligatorio en la Fase 4 antes de implementar cada historia.

```mermaid
graph TD
    F0["🧱 Fase 0: Project Foundation<br/>(SGEN Pre-BMad Setup)"] --> A["🔍 Fase 1: Análisis<br/>(Obligatoria en Greenfield SGEN)"]
    A --> B["📋 Fase 2: Planificación<br/>(Obligatoria)"]
    B --> SP["🌉 Handoff Técnico: bmad-spec<br/>(Altamente Recomendado)"]
    SP --> C["🏗️ Fase 3: Solucionamiento<br/>(Obligatoria)"]
    B -->|Flujo directo| C
    C --> D["💻 Fase 4: Implementación + ATDD Gate<br/>(Obligatoria)"]
    
    QF["🚀 Quick Flow (bmad-build)<br/>(Track paralelo acotado)"] -.-> D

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

📁 `docs/project/`

| Documento | Contenido |
|-----------|-----------|
| `1.vision.md` | Visión del proyecto, objetivos y métricas de éxito |
| `2.business_rules.md` | Lógica de negocio y reglas de validación |
| `3.users.md` | Personas de usuario, roles y permisos |
| `4.technical_stack.md` | Decisiones tecnológicas y patrones de arquitectura |
| `5.data_architecture.md` | Esquema de base de datos y flujos de datos |
| `6.integration_contracts.md` | APIs externas e integraciones |
| `7.ux_strategy.md` | Estrategia de experiencia de usuario |
| `8.ui_specification.md` | Sistema de diseño y especificaciones de interfaz |
| `9.operational_readiness.md` | DevOps, CI/CD, observabilidad e infraestructura |
| `10.quality_assurance.md` | Estrategia de pruebas y aseguramiento de calidad |
| `11.security.md` | Estándares de seguridad y cumplimiento normativo |
| `12.scope.md` | Alcance del MVP y exclusiones |

**Herramientas**: Creación/revisión de los 12 documentos fundacionales y `bmad-project-context` para configurar el bloque gestionado en `AGENTS.md`.

### 3.1 Fase 1: Análisis

Explora el espacio del problema y valida ideas antes de comprometerse con la planificación (obligatoria para proyectos greenfield en SGEN).

| Workflow | Skill | Agente / Módulo | Output |
|----------|-------|-----------------|--------|
| Brainstorm Project | `bmad-brainstorming` | Mary (Analyst) 📊 / Core | Sesión de brainstorming |
| Deep Recon | `bmad-deep-recon` | Core | Investigación (`market`, `domain`, `technical`, `competitive`, `user-voice`, `academic-lit`) + HTML briefing |
| Forge Idea | `bmad-forge-idea` | Core | Stress-test multi-persona de una idea y brief refinado |
| Create Brief | `bmad-product-brief` | Mary (Analyst) 📊 | Product brief |
| PRFAQ Challenge | `bmad-prfaq` | Mary (Analyst) 📊 | Documento PRFAQ (Working Backwards) |

### 3.2 Fase 2: Planificación (Obligatoria)

Define **qué construir** y para quién.

| Workflow | Skill | Agente / Origen | Output | Obligatorio |
|----------|-------|-----------------|--------|-------------|
| Create/Update/Validate PRD | `bmad-prd` | John (PM) 📋 | `prd.md` / `addendum.md` + HTML validation report | ✅ Sí |
| Validate PRD Consistency | `validate-prd-consistency` | `.devin/skills/` | `prd-consistency-report.md` (contraste contra `docs/project/`) | Recomendado |
| Create UX | `bmad-ux` | Sally (UX Designer) 🎨 | `DESIGN.md` / `EXPERIENCE.md` | No |

### Transición: Handoff Técnico (Altamente Recomendado)

Destila y unifica la visión de negocio (PRD) y la visual (UX) en un contrato de 5 campos (`Why`, `Capabilities`, `Constraints`, `Non-goals`, `Success signal`) más archivos companion derivados de `.memlog.md`.

| Workflow | Skill | Módulo | Output | Obligatorio |
|----------|-------|--------|--------|-------------|
| Spec Distillation | `bmad-spec` | BMM / Core | `_bmad-output/specs/spec-{slug}/SPEC.md` + Companions (+ opcional `stories.yaml`) | Recomendado |

### 3.3 Fase 3: Solucionamiento (Obligatoria)

Decide **cómo construirlo** y desglosa el trabajo en unidades ejecutables trazables al PRD y a `SPEC.md`.

| Workflow | Skill | Agente | Output | Obligatorio |
|----------|-------|--------|--------|-------------|
| Architecture | `bmad-architecture` | Winston (Architect) 🏗️ | `architecture.md` | ✅ Sí |
| Create Epics & Stories | `bmad-create-epics-and-stories` | John (PM) 📋 | `epics.md` | ✅ Sí |
| Project Context | `bmad-project-context` | Amelia / Winston | Bloque gestionado en `AGENTS.md` | Recomendado |
| Implementation Readiness & Sprint Plan | `bmad-sprint-planning` | Amelia (Dev) 💻 | Chequeo de readiness (`PASS/CONCERNS/FAIL`) + `sprint-status.yaml` | ✅ Sí |

### 3.4 Fase 4: Implementación + Gate ATDD (Obligatoria)

Construye el proyecto historia a historia bajo el contrato de especificación de `bmad-build` y el gate ATDD de `sng-atdd`.

| Paso / Workflow | Skill | Módulo | Output | Obligatorio |
|-----------------|-------|--------|--------|-------------|
| 0. Sprint Planning / Status | `bmad-sprint-planning` | BMM | `sprint-status.yaml` / resumen de estado | ✅ Sí |
| 1. Planificar Spec de Historia | `bmad-build` / `bmad-build-auto` (Steps 1–2 → `ready-for-dev`) | BMM | Spec de historia (`status: ready-for-dev`, `## Tasks & Acceptance`, `<frozen-after-approval>` / `<intent-contract>`) | ✅ Sí |
| 2. Red-Phase ATDD | `sng-atdd` | SNG | Tests de aceptación en skip (`ATDD red phase (...)`) verificados en rojo + sección `## ATDD` en la spec | ✅ Sí |
| 3. Implementar y Revisar | `bmad-build` / `bmad-build-auto` (Steps 3–5) | BMM | Código de producción, activación de tests ATDD, revisión interna y commit | ✅ Sí |
| 4. Code Review + Trace ATDD | `bmad-code-review` | BMM | Revisión en 4 capas (incluyendo auditoría de trazabilidad ATDD e higiene de tests) | ✅ Sí |
| Walkthrough | `bmad-walkthrough` | BMM | Guía interactiva para revisión humana del cambio | No |
| QA Automation Test | `bmad-qa-generate-e2e-tests` | BMM | Suite de tests API / E2E adicionales | No |
| Investigate | `sng-investigate` | SNG | Investigación forense con hipótesis y evidencias graduadas (`investigations/`) | No |
| Correct Course | `bmad-correct-course` | BMM | Propuesta estructurada de cambio en mitad de sprint | No |
| Retrospective | `bmad-retrospective` | BMM | Informe de retrospectiva post-épica con hallazgos trazados a evidencia | No |
| Spec Sync | `sng-spec-sync` | `.devin/skills/` | Detección de drift y sincronización hacia docs fundacionales | No |
| Visual QA | `sng-visual-qa` | `.devin/skills/` | Informe HTML de paridad visual (Figma vs. Browser) y seeds para `bmad-build` | No |

### 3.5 Quick Flow (Track Paralelo Acotado)

Para trabajo pequeño, cohesivo y de un único objetivo de usuario que no altera alcance ni arquitectura:

| Workflow | Skill | Ruta | Output |
|----------|-------|------|--------|
| Build (Quick / Oneshot) | `bmad-build` | `route: oneshot` o `dispatch` sobre spec libre (`spec-{slug}.md`) | Spec + código + revisión |

---

## 4. Diagrama Completo del Flujo de Trabajo

```mermaid
flowchart TD
    START([🚀 Inicio]) --> INSTALL["make bmad-update"]
    INSTALL --> HELP["bmad-help<br/>¿Qué hago ahora?"]
    
    subgraph PHASE0["🧱 FASE 0: PROJECT FOUNDATION (SGEN Setup)"]
        PCD["12 Project Context Docs<br/>(docs/project/)"] --> PC0["bmad-project-context<br/>(AGENTS.md)"]
    end
    
    subgraph PHASE1["📊 FASE 1: ANÁLISIS"]
        BP["bmad-brainstorming /<br/>bmad-forge-idea"] --> RES["bmad-deep-recon<br/>(Market / Domain / Tech / ...)"]
        RES --> CB["bmad-product-brief /<br/>bmad-prfaq"]
    end

    subgraph PHASE2["📋 FASE 2: PLANIFICACIÓN"]
        CP["✅ bmad-prd<br/>(Create / Update / Validate)"] --> VPRD["validate-prd-consistency"]
        CU["🎨 bmad-ux<br/>(DESIGN.md / EXPERIENCE.md)"]
        VPRD & CU --> SPEC["🌉 Handoff: bmad-spec<br/>(SPEC.md + Companions)"]
    end

    subgraph PHASE3["🏗️ FASE 3: SOLUCIONAMIENTO"]
        SPEC --> CA["✅ bmad-architecture<br/>(architecture.md)"]
        CA --> CE["✅ bmad-create-epics-and-stories<br/>(epics.md)"]
        CE --> SP["✅ bmad-sprint-planning<br/>(Readiness Gate + sprint-status.yaml)"]
    end

    subgraph PHASE4["💻 FASE 4: IMPLEMENTACIÓN (Ciclo por Historia)"]
        SP --> PLAN["1️⃣ bmad-build (Steps 1–2)<br/>Planifica spec → 'Approve and stop'<br/>(status: ready-for-dev)"]
        PLAN --> ATDD["2️⃣ sng-atdd<br/>Tests en rojo (skipped) + sección ## ATDD<br/>Commit red-phase independiente"]
        ATDD --> IMPL["3️⃣ bmad-build (Steps 3–5)<br/>Subagente implementa y activa tests ATDD<br/>+ Review interna (3 capas)"]
        IMPL --> CR["4️⃣ bmad-code-review<br/>4 capas + ATDD Trace & Test Hygiene"]
        CR -->|Findings pendientes| IMPL
        CR -->|Done| WT["bmad-walkthrough (opcional)"]
        WT --> NEXT{¿Más historias?}
        NEXT -->|Sí| PLAN
        NEXT -->|No| ER["bmad-retrospective + sng-spec-sync"]
    end

    HELP --> PHASE0
    PHASE0 --> PHASE1
    PHASE1 --> PHASE2
    PHASE2 --> PHASE3
    PHASE3 --> PHASE4
    
    HELP -.->|Quick Flow| QF["🚀 bmad-build<br/>(Cambio cohesivo aislado)"]

    style PHASE0 fill:#eceff1,stroke:#607d8b
    style PHASE1 fill:#e8f5e9,stroke:#4caf50
    style PHASE2 fill:#e3f2fd,stroke:#2196f3
    style PHASE3 fill:#fff3e0,stroke:#ff9800
    style PHASE4 fill:#fce4ec,stroke:#e91e63
```

---

## 5. Catálogo de Agentes

En BMAD 6.12.4 existen **5 agentes especializados** declarados en `_bmad/config.toml`:

| Icono | Skill | Nombre | Título | Rol | Fase Principal |
|-------|-------|--------|--------|-----|----------------|
| 📊 | `bmad-agent-analyst` | **Mary** | Business Analyst | Rigor estratégico, análisis fundamentado en evidencia verificable y representación de stakeholders | Fase 1 |
| 📋 | `bmad-agent-pm` | **John** | Product Manager | Creación y validación de PRD, enfoque Jobs-to-be-Done y valor de usuario | Fase 2–3 |
| 🎨 | `bmad-agent-ux-designer` | **Sally** | UX Designer | Empatía con el usuario y rigor en casos límite (`DESIGN.md` y `EXPERIENCE.md`) | Fase 2 |
| 🏗️ | `bmad-agent-architect` | **Winston** | System Architect | Decisiones de arquitectura pragmáticas, productividad de desarrollo y análisis de trade-offs | Fase 3 |
| 💻 | `bmad-agent-dev` | **Amelia** | Senior Software Engineer | Disciplina test-first (red-green-refactor), ejecución de specs e implementación | Fase 4 + Quick Flow |

> **Nota de evolución (6.11+):** El agente Technical Writer (Paige) y las skills `bmad-index-docs` / `bmad-shard-doc` fueron retirados upstream en 6.11.0; la revisión editorial y estructural vive ahora en las lentes `prose` y `structure` de `bmad-review`.

---

## 6. Catálogo Completo de Skills Instaladas (31 Skills + 3 Extensiones `.devin`)

### 6.1 Módulo Core (9 ejecuciones / 8 skills en `.agents/skills/`)

| Skill | Código | Descripción |
|-------|--------|-------------|
| `bmad-help` | BH | Analiza el estado actual del proyecto y recomienda el siguiente paso |
| `bmad-brainstorming` | BSP / BP | Sesiones guiadas de ideación con múltiples técnicas creativas |
| `bmad-forge-idea` | FI | Pon a prueba una idea mediante preguntas incisivas desde distintas perspectivas |
| `bmad-deep-recon` | RS | Investigación profunda (`market`, `domain`, `technical`, `competitive`, `user-voice`, `academic-lit`) |
| `bmad-spec` | SPC | Destila cualquier entrada en `SPEC.md` + archivos companion (+ desglose opcional en `stories.yaml`) |
| `bmad-review` | RV | Revisión multi-lente (`adversarial`, `edge-cases`, `verification-gap`, `structure`, `prose`) para código o documentos |
| `bmad-party-mode` | PM | Discusiones grupales multi-agente y paneles de revisión |
| `bmad-advanced-elicitation` | AE | Cuestionamiento profundo (Socratic, Pre-mortem, First Principles, Red Team) en cualquier checkpoint |
| `bmad-customize` | BC | Crea y valida overrides TOML en `_bmad/custom/` para agentes y workflows |

### 6.2 Módulo BMM (21 skills en `.agents/skills/`)

#### Agentes (5)
- `bmad-agent-analyst` (Mary), `bmad-agent-pm` (John), `bmad-agent-ux-designer` (Sally), `bmad-agent-architect` (Winston), `bmad-agent-dev` (Amelia)

#### Fase 1 — Análisis y Contexto Transversal
| Skill | Código | Descripción |
|-------|--------|-------------|
| `bmad-product-brief` | CB | Creación, actualización o validación de Product Brief |
| `bmad-prfaq` | WB | Método Working Backwards de Amazon (nota de prensa + FAQ de clientes/stakeholders) |
| `bmad-project-context` | PC | Configura, refresca o audita el bloque de instrucciones de agentes en `AGENTS.md` |

#### Fase 2 — Planificación
| Skill | Código | Descripción |
|-------|--------|-------------|
| `bmad-prd` | PRD | Creación, actualización y validación de PRD con informe HTML |
| `bmad-ux` | CU | Especificación de diseño visual (`DESIGN.md`) y experiencia interactiva (`EXPERIENCE.md`) |

#### Fase 3 — Solucionamiento
| Skill | Código | Descripción |
|-------|--------|-------------|
| `bmad-architecture` | CA | Creación, actualización y validación del documento de arquitectura (`architecture.md`) |
| `bmad-create-epics-and-stories` | CE | Desglose de requisitos y arquitectura en épicas e historias (`epics.md`) |
| `bmad-sprint-planning` | SP / SS | Valida readiness de implementación (`PASS/CONCERNS/FAIL`), genera `sprint-status.yaml` y muestra el estado del sprint |

#### Fase 4 — Implementación
| Skill | Código | Descripción |
|-------|--------|-------------|
| `bmad-build` | BD | Flujo estándar de implementación en 5 pasos: Clarify & Route → Plan (Spec) → Implement → Review → Present |
| `bmad-build-auto` | — | Una iteración desatendida del bucle de construcción |
| `bmad-code-review` | CR | Revisión independiente de cambios con múltiples capas en paralelo y triaje de hallazgos |
| `bmad-walkthrough` | WT | Recorrido guiado de un cambio para revisión humana (reemplaza a `bmad-checkpoint-preview`) |
| `bmad-qa-generate-e2e-tests` | QA | Generación de tests automatizados de API y E2E para funcionalidades implementadas |
| `bmad-correct-course` | CC | Evaluación de impacto de cambios significativos durante el sprint |
| `bmad-retrospective` | ER | Retrospectiva de épica basada en evidencias (specs, diffs, commits, `sprint-status.yaml`) |

### 6.3 Módulo SNG (`tools/bmad-sng/` → desplegado en `.agents/skills/`)

| Skill | Código | Descripción |
|-------|--------|-------------|
| `sng-atdd` | SA | Fase roja ATDD ligera: convierte cada criterio de aceptación de una spec `ready-for-dev` en tests de aceptación en skip (verificados en rojo) y registra la sección `## ATDD` en la spec |
| `sng-investigate` | SI | Investigación forense de bugs o áreas desconocidas con evidencias graduadas (`Confirmed`, `Deduced`, `Hypothesized`) en `_bmad-output/implementation-artifacts/investigations/` |

### 6.4 Extensiones SGEN en `.devin/skills/`

| Skill | Descripción |
|-------|-------------|
| `validate-prd-consistency` | Valida el PRD frente a los 12 documentos fundacionales de `docs/project/` |
| `sng-visual-qa` | Compara diseños de Figma o capturas de referencia contra la implementación en navegador y genera seeds para `bmad-build` |
| `sng-spec-sync` | Especialista (Mira) en reconciliación de especificaciones y detección de drift tras historias o épicas |

---

## 7. Arquitectura Técnica de Skills y Workflows en 6.12.4

En BMAD 6.12.4 conviven dos mecanismos de ejecución según la complejidad del skill:

1. **Snapshot Rendering inmutable (`render_skill.py`):**
   Skills como `bmad-build` y `bmad-build-auto` invocan en su entrada:
   ```bash
   uv run --no-cache "{project-root}/_bmad/scripts/render_skill.py" --project-root "{project-root}" --skill "{skill-root}"
   ```
   Este script fusiona `_bmad/config.toml`, `_bmad/config.user.toml`, `{skill-root}/customize.toml` y `_bmad/custom/{skill}.toml`, resuelve todos los placeholders (`{{.implementation_artifacts}}`, `{workflow.persistent_facts}`, `{workflow.implementation_handoff}`, `{workflow.review_layers}`, `[[bmad-snapshot:step-01-...]]`) y publica un **snapshot inmutable** bajo `_bmad/render/<skill>/<project-slug>-<hash>/<generation-hash>/workflow.md`.

2. **Resolución directa en activación (`resolve_customization.py` + `resolve_config.py`):**
   Skills como `sng-atdd`, `sng-investigate` o `bmad-code-review` resuelven su bloque `workflow` y la configuración central en el paso `On Activation` mediante `uv run`.

```mermaid
graph LR
    SKILL["SKILL.md<br/>(Entry Point)"] --> RENDER["render_skill.py /<br/>resolve_customization.py"]
    RENDER --> WF["workflow.md<br/>(Snapshot / Orchestrator)"]
    WF --> S1["step-01-clarify-and-route.md"]
    S1 --> S2["step-02-plan.md"]
    S2 --> S3["step-03-implement.md"]
    S3 --> S4["step-04-review.md"]
    S4 --> S5["step-05-present.md"]
    
    style SKILL fill:#e8eaf6,stroke:#3f51b5
    style RENDER fill:#fff9c4,stroke:#fbc02d
    style WF fill:#e3f2fd,stroke:#2196f3
    style S1 fill:#f1f8e9,stroke:#8bc34a
    style S2 fill:#f1f8e9,stroke:#8bc34a
    style S3 fill:#f1f8e9,stroke:#8bc34a
    style S4 fill:#f1f8e9,stroke:#8bc34a
    style S5 fill:#f1f8e9,stroke:#8bc34a
```

---

## 8. Sistema de Gestión de Contexto Progresivo

Cada fase destila el contexto para que los agentes de fases posteriores trabajen con contratos acotados (900–1600 tokens por spec de historia) y sin degradación de ventana de contexto:

```mermaid
graph TD
    DOCS["12 Docs Fundacionales<br/>(docs/project/)"] --> PRD["prd.md + DESIGN.md / EXPERIENCE.md"]
    PRD --> SPEC_KERNEL["SPEC.md + Companions<br/>(bmad-spec)"]
    SPEC_KERNEL --> ARCH["architecture.md + epics.md"]
    ARCH --> SPRINT["sprint-status.yaml<br/>(bmad-sprint-planning)"]
    SPRINT --> EPIC_CTX["epic-N-context.md<br/>(compilado automáticamente por bmad-build)"]
    EPIC_CTX --> STORY_SPEC["Spec de Historia (ready-for-dev)<br/>(bmad-build Step 2)"]
    STORY_SPEC --> ATDD_SEC["Tests en rojo + sección ## ATDD<br/>(sng-atdd)"]
    ATDD_SEC --> CODE["Implementación + Activación ATDD<br/>(bmad-build Step 3)"]
    CODE --> REVIEW["Revisión Multi-Capa<br/>(bmad-build Step 4 + bmad-code-review)"]
    
    AGENTS["AGENTS.md (bmad-project-context)<br/>+ docs/*_security.md"] -.->|Informa a| ARCH
    AGENTS -.->|Informa a| STORY_SPEC
    AGENTS -.->|Informa a| CODE
    AGENTS -.->|Informa a| REVIEW

    style AGENTS fill:#f3e5f5,stroke:#9c27b0,stroke-dasharray: 5 5
```

---

## 9. Máquina de Estados: Sprint Status vs. Spec Frontmatter

En BMAD 6.12 conviven dos vocabularios de estado que se sincronizan entre sí:

1. **En `sprint-status.yaml` (`development_status`):**
   - Epics: `backlog → in-progress → done`
   - Stories: `backlog → ready-for-dev → in-progress → review → done`
2. **En el frontmatter `status:` de la spec de historia (`stories/{id}-{slug}.md` o `spec-{slug}.md`):**
   - `draft → ready-for-dev → in-progress → in-review → done`

> **Nota clave:** Mientras el frontmatter de la spec usa `in-review`, `sprint-status.yaml` mantiene el valor histórico `review`.

```mermaid
stateDiagram-v2
    [*] --> backlog: Historia en epics.md / sprint-status.yaml
    backlog --> ready_for_dev: bmad-build Step 2 ("Approve and stop")
    ready_for_dev --> ready_for_dev_atdd: sng-atdd (crea tests en rojo + ## ATDD y hace commit)
    ready_for_dev_atdd --> in_progress: bmad-build Step 3 (inicia implementación)
    in_progress --> in_review: bmad-build Step 4 / bmad-code-review
    in_review --> in_progress: Hallazgos pendientes (loopback / action items)
    in_review --> done: Revisión limpia y criterios + ATDD en verde
    done --> [*]
```

---

## 10. Ciclo de Implementación Detallado con Gate ATDD (`bmad-build` + `sng-atdd`)

En BMAD 6.12, `bmad-build` unifica la creación de la especificación de la historia y su implementación. El módulo `sng-atdd` se inserta de forma limpia en la pausa **"Approve and stop"** del Paso 2 de `bmad-build`:

```mermaid
sequenceDiagram
    participant USER as 👤 Usuario
    participant BUILD as 💻 bmad-build
    participant ATDD as 🧪 sng-atdd
    participant SUB as 🤖 Subagente Implementador
    participant CR as 🔍 bmad-code-review

    USER->>BUILD: 1. Invoca bmad-build para la historia
    BUILD->>BUILD: Step 1 (Clarify & Route) + Step 2 (Plan)
    Note over BUILD: Investiga código, compila epic-N-context.md,<br/>escribe spec con <frozen-after-approval>,<br/>## Code Map y ## Tasks & Acceptance (GWT)
    BUILD->>USER: Checkpoint 1: ¿Aprobar spec?
    USER->>BUILD: Elige "Approve and stop"
    Note over BUILD: Marca spec `status: ready-for-dev` y se detiene

    USER->>ATDD: 2. Invoca sng-atdd
    ATDD->>ATDD: Verifica spec vs código actual (frena si está stale)
    ATDD->>USER: Propone tabla de mapeo AC → Test y espera aprobación
    USER->>ATDD: Aprueba el plan de tests
    ATDD->>ATDD: Escribe tests, verifica fallo real (rojo),<br/>los pone en skip (`ATDD red phase (...)`)<br/>y añade sección `## ATDD` a la spec
    ATDD->>USER: Commit independiente de fase roja (`test(...): red-phase acceptance tests`)

    USER->>BUILD: 3. Reanuda bmad-build sobre la spec `ready-for-dev`
    BUILD->>BUILD: Step 1 detecta `ready-for-dev` → salta a Step 3 (Implement)
    Note over BUILD: Gate ATDD verifica que existe `## ATDD`.<br/>Guarda `baseline_commit` y lanza subagente
    BUILD->>SUB: implementation_handoff (lee spec + context: + ## ATDD)
    SUB->>SUB: Implementa tareas, quita skips `ATDD red phase`,<br/>pone tests en verde, limpia cabeceras `ATDD SCAFFOLD`
    SUB-->>BUILD: Reporta cambios y verificación
    BUILD->>BUILD: Audita diff, Tasks & Acceptance, I/O Matrix y ausencia de marcadores ATDD
    BUILD->>BUILD: Step 4 (Review interna en 3 capas) + Step 5 (Commit & Present)

    USER->>CR: 4. Invoca bmad-code-review
    CR->>CR: Ejecuta 4 capas en paralelo (Blind Hunter, Edge Case Hunter,<br/>Verification Gap, Acceptance Auditor con ATDD Trace Check)
    CR->>USER: Presenta triaje y sincroniza spec + sprint-status a `done`
```

---

## 11. Revisión de Código: Capas de `bmad-build` y `bmad-code-review`

En 6.12.4 la revisión automatizada lanza subagentes sin contexto en paralelo que inspeccionan el `{diff_file}` desde `{baseline_commit}`:

| Capa (`id`) | Presente en | Enfoque |
|-------------|-------------|---------|
| **Blind Hunter** (`blind-hunter`) | `bmad-build` y `bmad-code-review` | Busca bugs, regresiones y omisiones directamente sobre el diff sin ver la spec, con una cota mínima de hallazgos $N = \min(\lfloor\sqrt{\text{kB}} + 1\rfloor, 10)$ |
| **Edge Case Hunter** (`edge-case-hunter`) | `bmad-build` y `bmad-code-review` | Recorre ramas, condiciones de contorno y el archivo de claims |
| **Verification Gap Reviewer** (`verification-gap`) | `bmad-build` y `bmad-code-review` | Detecta huecos de regresión, falta de adopción o tests débiles/skipeados que no fallarían si el comportamiento cambiase |
| **Acceptance Auditor** (`acceptance-auditor`) | `bmad-code-review` (personalizado en `_bmad/custom/bmad-code-review.toml`) | Audita el diff frente a `{spec_file}`, ejecuta el **ATDD trace check** (tests `runtime` activados y pasando, commit red-phase previo a la implementación comprobando `baseline_commit~1..HEAD`, sin debilitamiento de aserciones) y revisa la **higiene de tests** |

---

## 12. Configuración del Proyecto (Layered TOML)

La configuración sigue una jerarquía de tres capas gestionada por `_bmad/scripts/config_utils.py`, `resolve_config.py` y `resolve_customization.py`:

1. **Defaults de instalación y de skill (read-only, regenerados por `make bmad-update`):**
   - `_bmad/config.toml`
   - `.agents/skills/<skill>/customize.toml`
2. **Overrides de equipo (versionados en Git, preservados en cada update):**
   - `_bmad/custom/config.toml`
   - `_bmad/custom/<skill>.toml`
3. **Overrides personales (ignorados por Git via `*.user.toml`):**
   - `_bmad/config.user.toml` (respuestas personales del instalador como `communication_language`)
   - `_bmad/custom/config.user.toml`
   - `_bmad/custom/<skill>.user.toml`

---

## 13. Personalizaciones Activas en este Repositorio (`sgen_bmad`)

### 13.1 Overrides de Agentes y Workflows (`_bmad/custom/`)

| Archivo | Propósito |
|---------|-----------|
| `bmad-agent-analyst.toml`, `bmad-agent-architect.toml`, `bmad-agent-dev.toml`, `bmad-agent-pm.toml` | Cargan las guías de seguridad (`OWASP_general.md`, `BACK_security.md`, `FRONT_security.md`, `MOBILE_security.md`, `FAQ_chatbot_bestpractices.md`) según el rol |
| `bmad-prd.toml`, `bmad-ux.toml`, `bmad-architecture.toml`, `bmad-create-epics-and-stories.toml`, `bmad-walkthrough.toml`, `bmad-qa-generate-e2e-tests.toml` | Inyectan estándares de accesibilidad (`docs/accessibility_WCAG2.2.md`) y seguridad en los workflows de planificación, diseño, arquitectura y pruebas |
| `bmad-build.toml`, `bmad-build-auto.toml` | Fuerzan el **ATDD Gate** antes de implementar (en `bmad-build-auto` hace HALT con `status: ready-for-dev` tras planificar si aún no existe `## ATDD`), propagan los documentos de seguridad al `context:` de la spec en `step-02` e inyectan las reglas de activación ATDD en `implementation_handoff` para el subagente de `step-03` |
| `bmad-code-review.toml` | Extiende la capa `acceptance-auditor` con el **ATDD trace check** (incluyendo inspección de `<baseline>~1..HEAD` para `baseline_commit` o `baseline_revision`) y **Test hygiene**, y alinea el paso de cierre con el frontmatter `status:` de 6.12 |

### 13.2 Mantenimiento y Actualización (`make bmad-update`)

El instalador de BMAD registra la ruta de `--custom-source` como una ruta absoluta local en `_bmad/_config/manifest.yaml`. Para evitar que una actualización en otra máquina omita silenciosamente el módulo `sng`, utiliza siempre el target del `Makefile`:

```bash
make bmad-update
```

Este comando ejecuta `npx --yes bmad-method@6.12.4 install --directory . --action update --modules core,bmm --tools windsurf --custom-source ./tools/bmad-sng --no-shims --yes`.
