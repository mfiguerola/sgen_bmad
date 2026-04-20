---
stepsCompleted:
  - step-01-init
  - step-02-discovery
  - step-02b-vision
  - step-02c-executive-summary
  - step-03-success
  - step-04-journeys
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

## User Journeys

### Journey 1 — David, CTO evaluating AI-native delivery (primary, happy path)

**Opening.** David (38, CTO at a mid-sized European financial services company) has a board directive: *"cut feature lead-time by 40 % in 12 months without adding headcount"*. He has spent two weeks evaluating generic AI coding assistants (Copilot, Cursor, Cody) and is unconvinced — none of them answer the question *"how does this operate inside my SOC 2 and SDLC?"*. A LinkedIn post about Gen from a Sngular architect lands in his feed on a Tuesday morning.

**Rising action.** He clicks through to `gen.sngular.com`. The Hero immediately names his concern: "AI-native delivery with enterprise-grade safeguards". Scroll. The **What is Gen** section explains Spec-Driven Development in one paragraph — specs are the source of truth, code is regenerable. Scroll. The **Gen Cycle** diagram shows how the method moves from specification to validated delivery, with quality gates annotated. This is the first AI-coding content he has read that does not start with a screenshot of an IDE.

**Climax.** He reaches the FAQ section and sees GENius. He selects `technical` profile, English, and types: *"How do you enforce merge quality when AI agents open MRs?"*. Within ~5 seconds GENius responds with a scoped, accurate answer that references the Merge Authority role and SonarQube gates, and surfaces a subtle counter ("4 questions remaining today"). He asks two more: *"What is your stance on data sovereignty for the models?"* and *"Does Gen work with our existing GitLab?"*. Both answers stay on-topic; neither tries to sell him; both end with an offer to continue the conversation with a human. He realizes the chatbot is itself a Gen artefact — a specification-bounded AI — and that *the demo is the argument*.

**Resolution.** David clicks "Contact" and lands on `/contact`. He fills first name, last name, email, optionally company, writes a two-paragraph brief, checks the privacy box, completes Turnstile, submits. The request includes `locale: 'en'` auto-captured from the URL. Submission confirmed via toast ("Thank you — we'll get back to you within 2 business days"). The lead arrives at `gen@sngular.com` with English locale tag so Elena replies in English the next morning.

**Capabilities revealed.** Homepage sections with deep-linkable anchors; GENius profile / language selector; scope-bounded AI assistant with rate-limit counter UX; typed conversation history within session; contact form with Turnstile + privacy consent; locale auto-capture from URL; lead email routing with locale metadata.

### Journey 2 — Sarah, VP Digital Transformation, business-first evaluation (primary, happy path)

**Opening.** Sarah (45, VP Digital Transformation at a global insurance group) does not write code. Her concern is: *"I have a delivery SLA with the CEO for Q4 and three vendors on the shortlist. Which one actually ships faster without me eating the security risk?"*. She googles *"AI-native software development platform enterprise"* on a Sunday evening from her iPad.

**Rising action.** The SERP shows `gen.sngular.com` ranked top-5. She clicks. The Hero works. She scrolls past the Gen Cycle (too technical for her taste) and lands on **Vision**, which names the outcome she cares about — *speed without compromising governance*. She uses the language switcher and toggles to Spanish briefly to check if her LATAM office will understand it. Content parity holds. Back to English.

**Climax.** GENius is there. She selects `business` profile. *"What is the typical time-to-first-production-delivery with Gen compared to traditional consulting?"* GENius answers in ROI language: reference delivery metrics, case-shape description (without inventing case studies that do not exist), and surfaces **Sngular's 20-year track record** as the operator. She asks two follow-ups about pricing model and governance, both answered in business terms without any code snippets. She is impressed that the AI did not patronise her with pseudo-technical detail.

**Resolution.** She opens `/contact`, writes a short RFP-style message, submits. The request carries `locale: 'en'`. She expects a meeting request by Tuesday. The form confirmation is localized, explicit, and trustworthy — no dark patterns.

**Capabilities revealed.** SEO-discoverable landing pages with Gen-term titles and metadata; language switcher that preserves scroll context; business / technical tone adaptation in GENius; neutral framing of Sngular backing; locale auto-capture on contact; toast-style success feedback (bottom-right, 5 s auto-dismiss per `7.ux_strategy.md §10`).

### Journey 3 — David hits the rate limit (primary, edge case / error recovery)

**Opening.** David returns on Wednesday. He had been saving deeper questions for a second session. He asks four technical questions in a row, back-to-back.

**Rising action.** On the fifth question, GENius responds with a friendly rate-limit message: *"You have reached the daily limit of 5 questions. Come back tomorrow or contact us directly for an extended conversation."* The message includes a visible **Contact** link and makes clear the reset is at 00:00 UTC.

**Climax.** Instead of frustration, the message reinforces the *"AI is not unlimited, it is governed"* narrative. David clicks the inline Contact link and lands on `/contact`. The page carries the same locale as the homepage he was on (`en`), so the contact form and its submission automatically use English. David copy-pastes his pending questions into the message field and submits.

**Resolution.** David submits the contact form with his original queue of questions inline. Elena receives a rich lead (English locale tag in the email subject + the full question text in the message body). She books the call the same day.

**Capabilities revealed.** Rate-limit UX with reset-time clarity and escape hatch to contact; locale preservation across homepage ↔ contact page navigation; graceful-degradation pattern aligned with `2.business_rules.md §11.1`.

### Journey 4 — Elena, Sngular Business Solutions Architect, using the site as sales enablement (secondary)

**Opening.** Elena (40, internal Sales at Sngular) is in a 45-minute discovery call with a prospect CTO. Historically she has juggled slides, a PDF brochure, and generic Sngular.com links. Today she screen-shares `gen.sngular.com` directly.

**Rising action.** She walks the prospect through Hero → Gen Cycle → Vision in 6 minutes. When the prospect asks *"how does it handle X?"*, Elena does not answer from memory — she types the question into GENius live. The prospect sees the same answer she would give, with the same scope, tone, and references. Trust builds: *the product demonstrates the method in real time*.

**Climax.** The prospect asks a question Elena is not sure how to answer. GENius returns an honest scope redirect: *"I can only answer about Gen methodology. For engagement commercial terms please contact gen@sngular.com"*. Elena takes over with the commercial answer. The handoff looks natural; no hallucinated answer damages the call.

**Resolution.** At the end of the call Elena sends the prospect the link plus the conversation reference. The prospect continues the exploration solo, within the same conversationId window if still active, or starts a new one on their next visit.

**Capabilities revealed.** Site designed to be demo-able without any hidden states or internal-only surfaces; GENius honest scope boundary that makes it safe to use live; shareable localized URLs; conversation continuity across sessions via clientId persistence.

### Journey Requirements Summary

| Capability area | Journeys | Primary source doc |
| --- | --- | --- |
| Public homepage with deep-linkable anchors per locale | 1, 2, 4 | `12.scope.md §1`, `7.ux_strategy.md §3` |
| GENius embedded in FAQ with profile + language selectors | 1, 2, 3, 4 | `7.ux_strategy.md §3`, `2.business_rules.md §5.1–5.2` |
| Scope-bounded AI with honest out-of-scope redirect | 1, 4 | `2.business_rules.md §3.3 / §9.1` |
| Rate-limit UX with counter, reset time, escape-hatch to contact | 1, 3 | `2.business_rules.md §4.2 / §9.1 / §10.1` |
| Contact form (`firstName`, `lastName`, `email`, `company?`, `message`, `locale`, Turnstile, honeypot, privacy checkbox) with localized confirmation toast | 1, 2, 3 | `2.business_rules.md §13.4`, `8.ui_specification.md §Contact form`, `5.data_architecture.md §3 / §7` |
| Locale auto-capture on `/api/contact` payload so sales replies in the prospect's language | 1, 2, 3 | `2.business_rules.md §13.4`, `5.data_architecture.md` |
| Language switcher with scroll-context preservation, RTL for `ar-SA` | 2, 4 | `7.ux_strategy.md §5 / §15` |
| Conversation persistence per `clientId` / `conversationId` for GENius transcript | 4 | `2.business_rules.md §10.3`, `4.technical_stack.md §5` |
