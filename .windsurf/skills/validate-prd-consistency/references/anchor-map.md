# Anchor Map — PRD topics ↔ context documents

This file is loaded on demand during Steps 2 and 4 of the validation. Use it to (a) decide where to verify any given PRD claim and (b) drive the reverse coverage pass.

## Table of contents

1. Forward map — PRD topic → authoritative source
2. Reverse anchors — items from context docs that the PRD must reflect

---

## 1. Forward map — PRD topic → authoritative source

For any PRD claim, find its row by topic and verify against the listed source(s) and section(s).

| PRD topic | Authoritative source(s) | Tier | What to compare |
|---|---|---|---|
| Executive summary, vision, value prop | `1.vision.md` §1–§3 | 1 | Wording of vision, value proposition, strategic goals |
| Success metrics / KPIs / targets | `1.vision.md` §5 (Success Metrics and Analytics) | 1 | KPI names, numeric targets, dashboards |
| Long-term vision, market opportunity | `1.vision.md` §6–§8 | 1 | Forward-looking claims, market sizing |
| Key assumptions, risks, constraints | `1.vision.md` §9–§11 | 1 | Assumptions, risk register, timeline/budget/team/tech/legal constraints |
| Personas / user types | `3.users.md` §1, §11 | 1 | Persona names, descriptions, segmentation |
| Roles and permissions | `3.users.md` §2 | 1 | Role list, permission matrix |
| User journeys (intent / outcome) | `3.users.md` §4 | 1 | Flow steps, entry/exit points |
| User journeys (UI realization) | `7.ux_strategy.md` §7 | 1 | Screen-by-screen flow |
| User volume / segmentation | `3.users.md` §3, §11 | 1 | Volume estimates, segmentation logic |
| Accessibility | `3.users.md` §12, `7.ux_strategy.md` | 1 | WCAG level, keyboard nav, screen-reader requirements |
| In-scope / out-of-scope / phases | `12.scope.md` §1–§5 | 1 | MVP list, deferred list, exclusions, phase order, dependencies |
| MVP acceptance criteria | `12.scope.md` §6 | 1 | Measurable acceptance gates |
| Functional requirements (rules) | `2.business_rules.md` §3–§5 | 1 | Validation rules, decision tables, formulas |
| Business invariants | `2.business_rules.md` §2 | 1 | Invariant statements (must always hold) |
| Calculations / formulas | `2.business_rules.md` §4 | 1 | Exact numeric formulas (e.g. token cost, rate limit) |
| Regulatory / GDPR / PII | `2.business_rules.md` §1, `11.security.md` | 1+2 | Compliance claims |
| Domain model / entities | `5.data_architecture.md` §1 | **2** | Entity names and definitions |
| Schema / fields / relationships | `5.data_architecture.md` §2, §4 | **2** | Field-level constraints, cardinalities |
| Naming conventions (data) | `5.data_architecture.md` §3 | **2** | Table/column casing, naming rules |
| Data lifecycle / retention | `5.data_architecture.md` §13, §17 | **2** | Create/update/delete rules, retention windows |
| Data sensitivity classification | `5.data_architecture.md` §16 | **2** | PII/PCI/etc. tiers |
| Backup / recovery (data) | `5.data_architecture.md` §18 | **2** | RPO/RTO, backup cadence |
| Integrations consumed | `6.integration_contracts.md` §3 | 1 | Provider names, endpoints, auth, rate limits |
| Integrations exposed (own APIs) | `6.integration_contracts.md` §4 | 1 | Endpoint list, request/response schemas |
| Protocols, formats, mapping | `6.integration_contracts.md` §5–§7 | 1 | Transport, payload format, transformations |
| Tech stack / framework / runtimes | `4.technical_stack.md` §3–§6 | **2** | Frontend, backend, DB, external integrations |
| System overview, architecture pattern | `4.technical_stack.md` §1–§2 | **2** | Pattern (e.g. monolith, modular monolith, microservices) |
| Environment / config / dev setup | `4.technical_stack.md` §7–§8 | **2** | Env variables, local setup |
| API design standards | `4.technical_stack.md` §11 | **2** | REST conventions, versioning, error format |
| Logging standards | `4.technical_stack.md` §12 | **2** | Log format, levels, correlation IDs |
| Error handling strategy | `4.technical_stack.md` §13 | **2** | Error taxonomy, propagation rules |
| Performance targets | `4.technical_stack.md` §14 | **2** | Latency, throughput, concurrency targets |
| CI/CD pipeline | `4.technical_stack.md` §10 (CI/CD section) | **2** | Build, test, deploy stages |
| Threat model | `11.security.md` §1 | **2** | Assets, threat actors, attack surfaces |
| Authentication | `11.security.md` §3 | **2** | Auth mechanism (OAuth, JWT, session) |
| Password / account security | `11.security.md` §4 | **2** | Hashing, lockout, MFA |
| Authorization | `11.security.md` §5 | **2** | Role × resource × action matrix |
| Session management | `11.security.md` §6 | **2** | Session lifetime, invalidation |
| Data in transit / at rest | `11.security.md` §7–§8 | **2** | TLS, KMS, encryption at rest |
| Secrets management | `11.security.md` §9 | **2** | Vault / KMS / env approach |
| Cookie security | `11.security.md` §10 | **2** | Flags (HttpOnly, Secure, SameSite) |
| QA / testing strategy | `10.quality_assurance.md` §1, §3 | 1 | Unit / integration / E2E split, coverage targets |
| Definition of Done | `10.quality_assurance.md` §2 | 1 | Quality gates per story |
| Defect management | `10.quality_assurance.md` §5 | 1 | Severity, SLA |
| Performance testing | `10.quality_assurance.md` §11 | 1 | Load/stress test plan |
| Code review / coding standards | `10.quality_assurance.md` §12 | 1 | Review gates, lint config |
| Deployment strategy | `9.operational_readiness.md` §1 | **2** | Environments, promotion flow |
| Monitoring & observability | `9.operational_readiness.md` §2 | **2** | Metrics, traces, logs |
| Alerts and escalation | `9.operational_readiness.md` §3 | **2** | Alert routing |
| Incident management | `9.operational_readiness.md` §4 | **2** | Severity levels, response times |
| Runbooks | `9.operational_readiness.md` §5 | **2** | Required runbooks |
| Disaster recovery | `9.operational_readiness.md` §6 | **2** | RPO/RTO, drill cadence |
| Support tiers / SLAs | `9.operational_readiness.md` §11 | **2** | Tier definitions, response/resolution SLAs |
| UI design system | `8.ui_specification.md` §1–§3 | 1 | Approach (existing vs from-scratch), library |
| Visual language | `8.ui_specification.md` §4–§8 | 1 | Color palette, typography, spacing, iconography, branding |
| UX states (empty / loading / error / success) | `7.ux_strategy.md` §12, §13 | 1 | State coverage per screen |
| Information architecture / navigation | `7.ux_strategy.md` §3–§6 | 1 | Sitemap, navigation, URL structure |
| Interaction patterns / forms / modals | `7.ux_strategy.md` §8–§10 | 1 | Standard patterns |
| Permission-based UI | `7.ux_strategy.md` §11 | 1 | What each role sees |
| Content strategy / tone | `7.ux_strategy.md` §14 | 1 | Voice, microcopy guidelines |

---

## 2. Reverse anchors — items the PRD must reflect

For each row below, verify a corresponding statement exists in the PRD. If missing, classify the finding per the severity rubric (most are Critical when the anchor concerns scope, security, KPIs, or invariants). **Tier 2 rule:** skip anchors sourced exclusively from an unfilled Tier 2 doc; apply lenient severity if the Tier 2 doc is unfilled but the anchor has partial coverage elsewhere.

### From `1.vision.md`

- §5 Success Metrics — every KPI name with its quantitative target → must appear in the PRD's Success Criteria.
- §3 Value Proposition — must be reflected in PRD Executive Summary.
- §11 Constraints (timeline, budget, compliance) — must be acknowledged in PRD scope or non-functional sections.

### From `3.users.md`

- §1 every persona — must appear in PRD Users / User Journeys section by name.
- §2 every role with its permissions — must appear in PRD authorization section, consistent with `11.security.md §5`.
- §4 every main user journey — must appear in PRD User Journeys.

### From `12.scope.md`

- §1 every MVP item — must be covered by a PRD functional requirement.
- §3 every explicit exclusion — must appear in PRD's Out-of-Scope section verbatim or near-verbatim.
- §4–§5 phase order and dependencies — must align with PRD's phasing.
- §6 MVP acceptance criteria — must align with PRD's success criteria and FRs.

### From `2.business_rules.md`

- §2 every business invariant — must be enforced by at least one FR or NFR in the PRD.
- §3 validation rules with thresholds — must appear in PRD FRs with the same numeric values.
- §4 every formula — must appear in the PRD with identical inputs/outputs.
- §5 every decision table — must be referenced (and numeric branches must match).

### From `5.data_architecture.md` *(Tier 2 — conditional)*

- §1 every domain entity — must be mentioned in PRD (at least by name).
- §16 sensitive-data classification — must be reflected in PRD security/compliance section.
- §17 retention policy — must appear in PRD non-functional or compliance section.

### From `6.integration_contracts.md`

- §3 every consumed integration — must appear in PRD's integrations list.
- §4 every exposed API — must appear in PRD's integrations list.

### From `4.technical_stack.md` *(Tier 2 — conditional)*

- §3–§6 chosen frontend, backend, DB, integrations — must match PRD architecture section.
- §14 every performance target — must appear in PRD non-functional requirements.

### From `11.security.md` *(Tier 2 — conditional)*

- §3 authentication mechanism — must appear in PRD security section.
- §5 authorization matrix — must align with PRD role/permission descriptions.
- §1 threat model headline threats — should be acknowledged in PRD.

### From `9.operational_readiness.md` *(Tier 2 — conditional)*

- §1 deployment environments — must appear in PRD operational section.
- §11 SLA tiers — must appear in PRD non-functional requirements.

### From `10.quality_assurance.md`

- §1 testing strategy — must appear in PRD's QA section.
- §2 Definition of Done — must align with PRD acceptance criteria pattern.

### From `7.ux_strategy.md` and `8.ui_specification.md`

- §4 (UX) screen inventory and §1–§3 (UI) design-system approach — must be summarized in PRD UX/UI section.
- §12–§13 (UX) state coverage — PRD should require empty/loading/error/success states for every screen.
