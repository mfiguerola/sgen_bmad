---
stepsCompleted:
  - step-01-init
  - step-02-discovery
  - step-02b-vision
  - step-02c-executive-summary
  - step-03-success
visionInsights:
  primaryDifferentiator: The GEN methodology itself - an AI-native, Spec-Driven Development (SDD) approach where context and specifications are the source of truth and code is a regenerable byproduct. Sovereign architecture and Sngular's enterprise backing are reinforcements, not the hero.
  audiencePriority: Product decisions optimize for external enterprise buyers (CTO David, VP Sarah). Internal Sngular users (sales, architects) are secondary beneficiaries who leverage the site as a sales-enablement and reference tool; their needs inform content and narrative but do not drive MVP feature scope.
  mvpSuccessPriority: Lead generation primary; SEO/AI visibility is the enabler funnel (sequential, not alternative)
  valueProposition: AI-native delivery with enterprise-grade safeguards - speed without sacrificing security, governance, or quality
classification:
  projectType: web_app
  domain: general
  complexity: medium
  projectContext: greenfield
inputDocuments:
  - docs/project/1.vision.md
  - docs/project/2.business_rules.md
  - docs/project/3.users.md
  - docs/project/4.technical_stack.md
  - docs/project/5.data_architecture.md
  - docs/project/6.integration_contracts.md
  - docs/project/7.ux_strategy.md
  - docs/project/8.ui_specification.md
  - docs/project/9.operational_readiness.md
  - docs/project/10.quality_assurance.md
  - docs/project/11.security.md
  - docs/project/12.scope.md
documentCounts:
  briefCount: 0
  researchCount: 0
  brainstormingCount: 0
  projectDocsCount: 12
workflowType: prd
projectType: greenfield
---

# Product Requirements Document - sgen_bmad

**Author:** SGEN
**Date:** 2026-04-20

## Executive Summary

SGen Web is the public-facing corporate website for **Sngular Gen**, Sngular's AI-native software development initiative. It exists to make the **Gen methodology**—an AI-native, Spec-Driven Development (SDD) approach where specifications are the source of truth and code is a regenerable byproduct—legible, credible, and discoverable to enterprise decision-makers, and to demonstrate it in practice through a site that is itself built and operated under Gen principles.

The MVP is a multilingual (EN / ES / AR with RTL support) Astro 5 SSR single-page site covering Hero, What is Gen, Vision, Gen Cycle, FAQ, and CTA sections, plus a dedicated localized contact flow. The product integrates **GENius**, a scope-constrained AI assistant embedded in the FAQ section (Gemini-backed) that answers methodology questions with profile-aware (`technical` / `business`) and language-aware responses. Five production API endpoints (`/api/ask-ai`, `/api/contact`, `/api/conversations`, `/api/feedback`, `/api/translate`) are hardened at launch with input validation, origin checks, anti-prompt-injection filters, Cloudflare Turnstile, and in-memory rate limiting. MongoDB persists conversations and feedback; AWS SES delivers contact submissions synchronously. Success is measured primarily by qualified enterprise lead submissions, enabled by a preceding SEO / AI-visibility funnel that surfaces Gen terminology to decision-makers.

### What Makes This Special

- **The Gen methodology itself is the product narrative.** Unlike generic AI coding tools that sell tooling, SGen Web articulates a full operational model: AI-native + Spec-Driven Development + auditable quality gates. Specs are the source of truth, code is regenerable, and enterprise controls are embedded from day one.
- **Enterprise-defensible AI, not hype.** The site shows how AI delivery operates *inside* security, governance, and compliance envelopes—exactly the narrative a CTO needs to defend internally. Sovereign architecture options and transparent decision chains differentiate Gen from opaque SaaS AI coding platforms.
- **The site practices what it preaches.** GENius is itself an instance of spec-driven, scope-bounded AI: it only answers Gen / Sngular topics, redacts PII before processing, adapts tone to the reader's profile, and surfaces explicit rate and cost constraints. Visitors do not just read about Gen; they interact with an artefact built and operated under Gen principles. *The demo is the argument.*
- **Gen is backed by Sngular's existing enterprise delivery practice, not positioned as a separate or unproven venture.**
- **Dual-discovery strategy.** The site optimizes both classical SEO and LLM citation (AI visibility) so that decision-makers researching "AI-native development" encounter Gen terminology through whichever channel they use.

## Project Classification

- **Project Type:** `web_app` — Astro 5 SSR multilingual corporate website with embedded AI features and public API endpoints.
- **Domain:** `general` (enterprise B2B corporate marketing with AI-assisted lead generation). No sector-specific regulation beyond GDPR-at-MVP; SOC 2 / ISO 27001 are post-MVP roadmap.
- **Complexity:** `medium` — driven by i18n with RTL (Arabic), GDPR obligations on IP logging and chat content with PII redaction, LLM integration with scope / cost controls, layered API security (rate limiting, Turnstile, anti-prompt-injection, origin validation), Core Web Vitals and 99.5 % uptime MVP SLA. Not `high`: no safety-critical, financial-regulated or health-regulated operations; no external certification as launch condition.
- **Project Context:** `greenfield` — new product built from scratch with a consolidated 12-document context pack (`docs/project/1.vision.md` → `12.scope.md`) as the sole source of truth.

## Success Criteria

### User Success

- **Enterprise decision-makers reach "I get it" in under 3 minutes.** A CTO or VP landing on `/` can articulate, after reading Hero + What is Gen + Gen Cycle, what Gen is, how it differs from generic AI coding tools, and why Sngular is the operator. Proxy metric: time on Hero + What is Gen + Gen Cycle sections ≥ 90 s combined; scroll depth ≥ 70 % on homepage for qualified sessions.
- **Methodology questions are answered in-page, not bounced to email.** A visitor who has a Gen / Sngular methodology question is served by GENius without leaving the site. Success: GENius session completion rate (user asks ≥ 1 question and does not leave the page immediately after) ≥ 60 %; share of methodology-question-driven contact submissions remains below 30 % of total (questions answered by GENius, contact used for qualified engagement).
- **Language parity feels first-class, not translated.** Visitors on `/es/` and `/ar-SA/` reach the contact form at comparable rates to `/`. Success: contact conversion rate per locale within ± 20 % of English baseline; zero RTL-layout critical defects reported in week 1.
- **GENius is trustworthy, not frustrating.** Users who interact with GENius rate it positively. Success: thumbs-up / (thumbs-up + thumbs-down) ≥ 70 %; negative-feedback rate monitored weekly; "daily limit reached" messages below 5 % of sessions that engage the widget.

### Business Success

- **Qualified enterprise leads are the primary conversion KPI.** Target: visit → contact submission rate 1.5–3 % (`3.users.md §3`); lead → meeting scheduled 25–40 %; visit → return within 30 days 20–30 %. At 5 000 monthly uniques (month-6 target), this translates to **75–150 qualified submissions / month** and **19–60 meetings / month** as the MVP business floor.
- **SEO / AI visibility is the enabler funnel, not the target.** Treated as a leading indicator that unlocks the lead KPI. Targets at month 6: Gen-specific keywords ("Gen methodology", "AI-native development platform Sngular", "Spec-Driven Development enterprise") indexed and ranking in top 20; ≥ 1 measurable citation of Gen terminology in LLM responses (ChatGPT / Claude / Gemini) for prompts such as "what is an AI-native development platform"; Google Search Console indexed-pages count = 100 % of public routes per locale.
- **Audience mix stays external-dominant.** Distribution target (`3.users.md §3`): 60 % external B2B prospects, 30 % internal Sngular, 10 % partners / investors. Deviation > ± 10 % on external share triggers review of acquisition strategy.
- **Cost envelope respected.** GENius Gemini spend stays under the MVP monthly budget agreed with DevOps (baseline: ≤ $X / month at 5 000 uniques × ≤ 2 500 questions / month at the 5/day per-user cap). Specific ceiling TBD by DevOps; tracked daily via the `totalStats.cost` aggregation in `conversations`.

### Technical Success

- **Core Web Vitals at "Good" threshold on launch.** LCP < 1.5 s desktop / < 2.5 s mobile, CLS < 0.1, INP < 200 ms on Hero, Gen Cycle, FAQ and Contact pages across all three locales. Measured by Lighthouse CI on release candidates and real-user metrics post-launch.
- **Uptime 99.5 % MVP SLA.** Cloud Run with `max-instances = 1` at MVP for rate-limiter consistency; degraded-mode fallback proven when Gemini API is unavailable (user sees `"Our AI assistant is currently unavailable..."` within 30 s). Measured via synthetic monitoring once provisioned; target is aspirational at MVP, becomes contractual post-MVP at 99.9 %.
- **Zero critical security findings at launch.** 0 critical CVEs in dependency audit; rate limiters enforced on all five public endpoints (`ask-ai` 5 / day / client, `contact` 3 / 15 min per IP + email, `translate` / `feedback` / `conversations` 30 / 15 min per IP); Turnstile blocks ≥ 95 % of automated bot submissions (measured via honeypot + Turnstile logs); anti-prompt-injection patterns fire on the documented list without false positives on legitimate methodology questions.
- **Accessibility baseline verified.** WCAG 2.1 AA passes on keyboard-only navigation across homepage, GENius widget, and contact form for all three locales; screen-reader QA pass completed for EN and AR (RTL); no missing-glyph ("tofu") reports in Arabic.
- **Critical-path test coverage in place.** Vitest suite green on API routes (`ask-ai`, `contact`, `conversations`, `feedback`, `translate`), Zod schemas and rate-limiter logic. No global coverage threshold enforced at MVP; 80 % and Playwright E2E are post-MVP per `12.scope.md §2`.

### Measurable Outcomes

| Dimension | Metric | MVP target | Measurement source |
| --- | --- | --- | --- |
| Traffic | Monthly unique visitors | 5 000 by month 6 (range 3 500 – 7 500) | Analytics provider (TBD: §9 `4.technical_stack.md`) |
| Lead conversion | Visit → contact submission | 1.5–3 % | Analytics + AWS SES delivery logs |
| Lead quality | Lead → meeting scheduled | 25–40 % | Sales team weekly report (CRM is off-platform) |
| Retention | Visit → return within 30 days | 20–30 % | Analytics |
| Audience mix | External B2B share of sessions | ≥ 60 % ± 10 % | Analytics (profile selector + inferred) |
| AI visibility | Gen term mentions in LLM responses | ≥ 1 confirmed by month 6 | Manual probing + user reports |
| SEO | Indexed routes per locale | 100 % | Google Search Console |
| Performance | LCP desktop / mobile | < 1.5 s / < 2.5 s | Lighthouse CI + RUM |
| Uptime | Availability | ≥ 99.5 % | Synthetic monitoring |
| AI quality | GENius positive feedback ratio | ≥ 70 % | `conversations.totalStats` + feedback aggregation |
| Cost | Gemini monthly spend | ≤ MVP ceiling (DevOps-agreed) | `conversations.totalStats.cost` |
| Security | Critical CVEs at launch | 0 | `npm audit` + SonarQube (configured, not enforced at MVP) |

## Product Scope

### MVP — Minimum Viable Product

**In scope at launch** (full list in `@c:\Users\cristina.rodriguez\sgen_bmad\docs\project\12.scope.md` §1):

- Multilingual homepage per locale (`/`, `/es/`, `/ar-SA/`) with Hero, About / What is Gen, Vision, Gen Cycle, FAQ, CTA sections.
- Standalone contact pages per locale (`/contact`, `/es/contact`, `/ar-SA/contact`) with backend email delivery via AWS SES.
- **GENius** AI assistant embedded in the homepage FAQ section (not a floating widget) with profile (`technical` / `business`) and language-aware responses.
- Five production API endpoints hardened with input validation, origin checks, anti-prompt-injection, Turnstile (contact only), in-memory rate limiting.
- Legal baseline: Terms and Privacy Policy linked from footer for all three locales; contact / legal references present.
- Critical-path Vitest suite on API routes, Zod schemas, rate-limiter logic.
- GDPR-at-MVP: PII redaction in chat, granular cookie consent, manual erasure workflow via `gen@sngular.com` (48 h ack / 30 d completion).

### Growth Features (Post-MVP)

**Near-term** (from `12.scope.md §2`):

- Undesired on-screen behavior fixes, sustainability widget reliability improvements, weekly feedback cycle.
- WCAG audit-readiness (keyboard-flow + screen-reader QA pass + accessibility statement).

**Mid-term**:

- Expanded SEO / content authority (deeper pages, structured metadata, thought-leadership content).
- Advanced analytics dashboards (funnel, chat usage, CTA conversion, contact attribution).
- Chat quality operations (prompt evaluation, response scorecards, versioned prompt governance).
- **GDPR maturity**: formal DPIA, Article 30 record, automated retention / purge pipeline for `conversations`, automated erasure endpoint, DPO-signed privacy policy.
- **Distributed rate limiting**: Cloudflare Rate Limiting rules (preferred) or GCP Memorystore to unlock Cloud Run autoscaling beyond `max-instances = 1`.
- **Performance stretch**: LCP ≤ 2.0 s mobile / ≤ 1.2 s desktop, INP ≤ 200 ms, CLS ≤ 0.1; Lighthouse CI, image-optimization pipeline.
- **Uptime stretch SLA**: 99.9 % with `min-instances ≥ 1`, proven degraded-mode, synthetic monitoring + on-call rotation.
- **Testing maturity**: Vitest coverage ≥ 80 % / ≥ 75 % on changed files, Playwright E2E, SonarQube gate enforced, ESLint + pre-commit hooks.

### Vision (Future)

**Longer-term** (from `12.scope.md §2`):

- Public **case studies / resources section** with CMS-backed editorial workflow — the reference library of Gen in the wild.
- **Security certifications** (SOC 2 Type II, ISO 27001, ENS) with formal owner, audit budget and client-agreed timeline.

**Aspirational** (beyond current docs, derived from vision):

- Gen as the **operating standard** for enterprise AI-native delivery: public-facing documentation, citable artefacts, transparent decision chains searchable by buyers and LLMs alike.
- Global expansion of localized content and geography-specific case studies.
