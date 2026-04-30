---
stepsCompleted:
  - step-01-init
  - step-02-discovery
  - step-02b-vision
  - step-02c-executive-summary
  - step-03-success
  - step-04-journeys
  - step-05-domain
  - step-06-innovation
  - step-07-project-type
  - step-08-scoping
  - step-09-functional
  - step-10-nonfunctional
  - step-11-polish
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
- **Project Context:** `greenfield` — new product built from scratch, with this PRD as the single source of truth.

## Success Criteria

### User Success

- **Enterprise decision-makers reach "I get it" in under 3 minutes.** A CTO or VP landing on `/` can articulate, after reading Hero + What is Gen + Gen Cycle, what Gen is, how it differs from generic AI coding tools, and why Sngular is the operator. Proxy metric: time on Hero + What is Gen + Gen Cycle sections ≥ 90 s combined; scroll depth ≥ 70 % on homepage for qualified sessions.
- **Methodology questions are answered in-page, not bounced to email.** A visitor who has a Gen / Sngular methodology question is served by GENius without leaving the site. Success: GENius session completion rate (user asks ≥ 1 question and does not leave the page immediately after) ≥ 60 %; share of methodology-question-driven contact submissions remains below 30 % of total (questions answered by GENius, contact used for qualified engagement).
- **Language parity feels first-class, not translated.** Visitors on `/es/` and `/ar-SA/` reach the contact form at comparable rates to `/`. Success: contact conversion rate per locale within ± 20 % of English baseline; zero RTL-layout critical defects reported in week 1.
- **GENius is trustworthy, not frustrating.** Users who interact with GENius rate it positively. Success: thumbs-up / (thumbs-up + thumbs-down) ≥ 70 %; negative-feedback rate monitored weekly; "daily limit reached" messages below 5 % of sessions that engage the widget.

### Business Success

- **Qualified enterprise leads are the primary conversion KPI.** Target: visit → contact submission rate 1.5–3 %; lead → meeting scheduled 25–40 %; visit → return within 30 days 20–30 %. At 5 000 monthly uniques (month-6 target), this translates to **75–150 qualified submissions / month** and **19–60 meetings / month** as the MVP business floor.
- **SEO / AI visibility is the enabler funnel, not the target.** Treated as a leading indicator that unlocks the lead KPI. Targets at month 6: Gen-specific keywords ("Gen methodology", "AI-native development platform Sngular", "Spec-Driven Development enterprise") indexed and ranking in top 20; ≥ 1 measurable citation of Gen terminology in LLM responses (ChatGPT / Claude / Gemini) for prompts such as "what is an AI-native development platform"; Google Search Console indexed-pages count = 100 % of public routes per locale.
- **Audience mix stays external-dominant.** Distribution target: 60 % external B2B prospects, 30 % internal Sngular, 10 % partners / investors. Deviation > ± 10 % on external share triggers review of acquisition strategy.
- **Cost envelope respected.** GENius Gemini spend stays under the MVP monthly ceiling approved by DevOps before production launch, using the 5 000 uniques × ≤ 2 500 questions / month assumption at the 5/day per-user cap. Until approval, cost controls use an operator-configurable provisional ceiling for pre-production validation; tracked daily via the `totalStats.cost` aggregation in `conversations`.

### Technical Success

- **Core Web Vitals at "Good" threshold on launch.** LCP < 1.5 s desktop / < 2.5 s mobile, CLS < 0.1, INP < 200 ms on Hero, Gen Cycle, FAQ and Contact pages across all three locales. Measured by Lighthouse CI on release candidates and real-user metrics post-launch.
- **Uptime 99.5 % MVP SLA.** Cloud Run with `max-instances = 1` at MVP for rate-limiter consistency; degraded-mode fallback proven when Gemini API is unavailable (user sees `"Our AI assistant is currently unavailable..."` within 30 s). Measured via synthetic monitoring once provisioned; target is aspirational at MVP, becomes contractual post-MVP at 99.9 %.
- **Zero critical security findings at launch.** 0 critical CVEs in dependency audit; rate limiters enforced on all five public endpoints (`ask-ai` 5 / day / client, `contact` 3 / 15 min per IP + email, `translate` / `feedback` / `conversations` 30 / 15 min per IP); Turnstile blocks ≥ 95 % of automated bot submissions (measured via honeypot + Turnstile logs); anti-prompt-injection patterns fire on the documented list without false positives on legitimate methodology questions.
- **Accessibility baseline verified.** WCAG 2.1 AA passes on keyboard-only navigation across homepage, GENius widget, and contact form for all three locales; screen-reader QA pass completed for EN and AR (RTL); no missing-glyph ("tofu") reports in Arabic.
- **Critical-path test coverage in place.** Unit/integration test suite, currently implemented with Vitest, green on API routes (`ask-ai`, `contact`, `conversations`, `feedback`, `translate`), schema validation, and rate-limiter logic. No global coverage threshold enforced at MVP; 80 % and browser-based E2E testing, currently planned with Playwright, are post-MVP.

### Measurable Outcomes

| Dimension | Metric | MVP target | Measurement source |
| --- | --- | --- | --- |
| Traffic | Monthly unique visitors | 5 000 by month 6 (range 3 500 – 7 500) | Analytics provider (TBD) |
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
| Security | Critical CVEs at launch | 0 | dependency audit + static analysis tool (SonarQube configured, not enforced at MVP) |

## Product Scope

### MVP — Minimum Viable Product

**In scope at launch**:

- Multilingual homepage per locale (`/`, `/es/`, `/ar-SA/`) with Hero, About / What is Gen, Vision, Gen Cycle, FAQ, CTA sections.
- Standalone contact pages per locale (`/contact`, `/es/contact`, `/ar-SA/contact`) with backend email delivery via AWS SES.
- **GENius** AI assistant embedded in the homepage FAQ section (not a floating widget) with profile (`technical` / `business`) and language-aware responses.
- Five production API endpoints hardened with input validation, origin checks, anti-prompt-injection, Turnstile (contact only), in-memory rate limiting.
- Legal baseline: Terms and Privacy Policy linked from footer for all three locales; contact / legal references present.
- Critical-path unit/integration test suite, currently implemented with Vitest, on API routes, schema validation, and rate-limiter logic.
- GDPR-at-MVP: PII redaction in chat, granular cookie consent, manual erasure workflow via `gen@sngular.com` (48 h ack / 30 d completion).

### Growth Features (Post-MVP)

**Near-term**:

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
- **Testing maturity**: unit/integration coverage ≥ 80 % / ≥ 75 % on changed files, browser-based E2E testing, enforced static analysis quality gate, linting, and pre-commit hooks.

### Vision (Future)

**Longer-term**:

- Public **case studies / resources section** with CMS-backed editorial workflow — the reference library of Gen in the wild.
- **Security certifications** (SOC 2 Type II, ISO 27001, ENS) with formal owner, audit budget and client-agreed timeline.

**Aspirational** (derived from vision):

- Gen as the **operating standard** for enterprise AI-native delivery: public-facing documentation, citable artefacts, transparent decision chains searchable by buyers and LLMs alike.
- Global expansion of localized content and geography-specific case studies.

## User Journeys

Primary journeys focus on external enterprise buyers. Internal stakeholders such as Elena (sales enablement) and Carlos (Lead Architect) are secondary users who use the site as reference material for Gen's agentic delivery practices; their needs inform clarity and credibility but do not drive MVP feature scope.

### Journey 1 — David, CTO evaluating AI-native delivery (primary, happy path)

**Opening.** David (38, CTO at a mid-sized European financial services company) has a board directive: *"cut feature lead-time by 40 % in 12 months without adding headcount"*. He has spent two weeks evaluating generic AI coding assistants (Copilot, Cursor, Cody) and is unconvinced — none of them answer the question *"how does this operate inside my SOC 2 and SDLC?"*. A LinkedIn post about Gen from a Sngular architect lands in his feed on a Tuesday morning.

**Rising action.** He clicks through to `gen.sngular.com`. The Hero immediately names his concern: "AI-native delivery with enterprise-grade safeguards". Scroll. The **What is Gen** section explains Spec-Driven Development in one paragraph — specs are the source of truth, code is regenerable. Scroll. The **Gen Cycle** diagram shows how the method moves from specification to validated delivery, with quality gates annotated. This is the first AI-coding content he has read that does not start with a screenshot of an IDE.

**Climax.** He reaches the FAQ section and sees GENius. He selects `technical` profile, English, and types: *"How do you enforce merge quality when AI agents open MRs?"*. Within ~5 seconds GENius responds with a scoped, accurate answer that references the Merge Authority role and SonarQube gates, and surfaces a subtle counter ("4 questions remaining today"). He asks two more: *"What is your stance on data sovereignty for the models?"* and *"Does Gen work with our existing GitLab?"*. Both answers stay on-topic; neither tries to sell him; both end with an offer to continue the conversation with a human. He realizes the chatbot is itself a Gen artefact — a specification-bounded AI — and that *the demo is the argument*.

**Resolution.** David clicks "Contact" and lands on `/contact`. He fills first name, last name, email, optionally company, writes a two-paragraph brief, checks the privacy box, completes Turnstile, submits. The request includes `locale: 'en'` auto-captured from the URL. Submission confirmed via toast ("Thank you — we'll get back to you within 2 business days"). The lead arrives at `gen@sngular.com` with English locale tag so Elena replies in English the next morning.

**Capabilities revealed.** Homepage sections with deep-linkable anchors; GENius profile / language selector; scope-bounded AI assistant with rate-limit counter UX; typed conversation history within session; contact form with Turnstile + privacy consent; locale auto-capture from URL; lead email routing with locale metadata.

### Journey 2 — Sarah, VP Digital Transformation, business-first evaluation (primary, happy path)

**Opening.** Sarah (45, VP Digital Transformation at a global insurance group) does not write code. Her concern is: *"I have a delivery SLA with the CEO for Q4 and three vendors on the shortlist. Which one actually ships faster without me eating the security risk?"*. She googles *"AI-native software development platform enterprise"* on a Sunday evening from her iPad.

**Rising action.** The SERP shows `gen.sngular.com` ranked top-5. She clicks. The Hero works. She scrolls past the Gen Cycle (too technical for her taste) and lands on **Vision**, which names the outcome she cares about — *speed without compromising governance*. She uses the language switcher and toggles to Spanish briefly to check if her LATAM office will understand it. Content parity holds. Back to English.

**Climax.** GENius is there. She selects `business` profile. *"What is the typical time-to-first-production-delivery with Gen compared to traditional consulting?"* GENius answers in ROI language: reference delivery metrics, case-shape description (without inventing case studies that do not exist), and surfaces **Sngular's 20-year track record** as the operator. She asks two follow-ups about pricing model and governance, both answered in business terms without any code snippets. She notes that the AI did not patronise her with pseudo-technical detail.

**Resolution.** She opens `/contact`, writes a short RFP-style message, submits. The request carries `locale: 'en'`. She expects a meeting request by Tuesday. The form confirmation is localized, explicit, and trustworthy — no dark patterns.

**Capabilities revealed.** SEO-discoverable landing pages with Gen-term titles and metadata; language switcher that preserves scroll context; business / technical tone adaptation in GENius; neutral framing of Sngular backing; locale auto-capture on contact; toast-style success feedback (bottom-right, 5 s auto-dismiss).

### Journey 3 — David hits the rate limit (primary, edge case / error recovery)

**Opening.** David returns on Wednesday. He had been saving deeper questions for a second session. He asks four technical questions in a row, back-to-back.

**Rising action.** On the fifth question, GENius responds with a friendly rate-limit message: *"You have reached the daily limit of 5 questions. Come back tomorrow or contact us directly for an extended conversation."* The message includes a visible **Contact** link and makes clear the reset is at 00:00 UTC.

**Climax.** Instead of frustration, the message reinforces the *"AI is not unlimited, it is governed"* narrative. David clicks the inline Contact link and lands on `/contact`. The page carries the same locale as the homepage he was on (`en`), so the contact form and its submission automatically use English. David copy-pastes his pending questions into the message field and submits.

**Resolution.** David submits the contact form with his original queue of questions inline. Elena receives a rich lead (English locale tag in the email subject + the full question text in the message body). She books the call the same day.

**Capabilities revealed.** Rate-limit UX with reset-time clarity and escape hatch to contact; locale preservation across homepage ↔ contact page navigation; graceful-degradation pattern.

### Journey 4 — Elena, Sngular Business Solutions Architect, using the site as sales enablement (secondary)

**Opening.** Elena (40, internal Sales at Sngular) is in a 45-minute discovery call with a prospect CTO. Historically she has juggled slides, a PDF brochure, and generic `sngular.com` links. Today she screen-shares [`gen.sngular.com`](https://gen.sngular.com) directly.

**Rising action.** She walks the prospect through Hero → Gen Cycle → Vision in 6 minutes. When the prospect asks *"how does it handle X?"*, Elena does not answer from memory — she types the question into GENius live. The prospect sees the same answer she would give, with the same scope, tone, and references. Trust builds: *the product demonstrates the method in real time*.

**Climax.** The prospect asks a question Elena is not sure how to answer. GENius returns an honest scope redirect: *"I can only answer about Gen methodology. For engagement commercial terms please contact [gen@sngular.com](mailto:gen@sngular.com)"*. Elena takes over with the commercial answer. The handoff looks natural; no hallucinated answer damages the call.

**Resolution.** At the end of the call Elena sends the prospect the link plus the conversation reference. The prospect continues the exploration solo, within the same conversationId window if still active, or starts a new one on their next visit.

**Capabilities revealed.** Site designed to be demo-able without any hidden states or internal-only surfaces; GENius honest scope boundary that makes it safe to use live; shareable localized URLs; conversation continuity across sessions via clientId persistence.

### Journey Requirements Summary

| Capability area | Journeys |
| --- | --- |
| Public homepage with deep-linkable anchors per locale | 1, 2, 4 |
| GENius embedded in FAQ with profile + language selectors | 1, 2, 3, 4 |
| Scope-bounded AI with honest out-of-scope redirect | 1, 4 |
| Rate-limit UX with counter, reset time, escape-hatch to contact | 1, 3 |
| Contact form (`firstName`, `lastName`, `email`, `company?`, `message`, `locale`, Turnstile, honeypot, privacy checkbox) with localized confirmation toast | 1, 2, 3 |
| Locale auto-capture on `/api/contact` payload so sales replies in the prospect's language | 1, 2, 3 |
| Language switcher with scroll-context preservation, RTL for `ar-SA` | 2, 4 |
| Conversation persistence per `clientId` / `conversationId` for GENius transcript | 4 |

## Domain-Specific Requirements

Domain is classified as `general` with `medium` complexity. There are no sector-specific regulations (no HIPAA / PCI-DSS / FDA). The medium complexity is driven by cross-cutting horizontal concerns: GDPR, i18n + RTL, LLM governance, and layered API security. This section consolidates the constraints those concerns impose on MVP scope.

### Compliance and Regulatory

- **GDPR at MVP level**: IP addresses are personal data (TJUE C-582/14 *Breyer*); chat free-text may contain PII. Legal bases declared: legitimate interest (rate limiting, security, anti-abuse) and consent + legitimate interest (contact form, AI chat). Granular cookie consent (no pre-ticked boxes). PII redaction applied to chat content before persistence. Manual erasure workflow via `gen@sngular.com` with SLA 48 h acknowledgement / 30 d completion.
- **GDPR gaps explicitly deferred to post-MVP**: formal DPIA, Article 30 record of processing activities, automated retention / purge pipeline, automated erasure endpoint, DPO-signed privacy policy. MVP relies on manual processes; post-MVP industrialises them.
- **Accessibility**: WCAG 2.1 AA target with keyboard-only navigation and screen-reader verification across the three locales. Not an MVP hard gate — formal WCAG audit-readiness is post-MVP, but baseline conformance required at launch.
- **No sector-specific regulation**: no HIPAA, PCI-DSS, FDA, or SOC 2 obligations at MVP. SOC 2 Type II, ISO 27001, and ENS are roadmap items with no fixed launch date.

### Technical Constraints — Security

- **Public API surface hardened at launch**: five endpoints (`/api/ask-ai`, `/api/contact`, `/api/conversations`, `/api/feedback`, `/api/translate`) protected by schema-based input validation, origin validation, anti-prompt-injection pattern filters, Cloudflare Turnstile on contact, and in-memory rate limiting.
- **Rate limiting matrix**: `/api/ask-ai` 5 / day per `x-client-id` (fallback IP + User-Agent); `/api/contact` 3 / 15 min per IP + per email; `/api/translate`, `/api/feedback`, `/api/conversations` 30 / 15 min per IP. In-memory limiter implies Cloud Run `max-instances = 1` at MVP for consistency; distributed limiter (Cloudflare Rate Limiting rules or GCP Memorystore) is post-MVP.
- **LLM scope control**: GENius answers only Gen / Sngular topics. Out-of-scope questions return a redirect message that states the assistant cannot answer the request and points to `gen@sngular.com`. Anti-prompt-injection patterns documented with specific trigger list. No hallucinated case studies, no commercial commitments, no legal / financial / binding advice.
- **LLM cost governance** (`conversations.totalStats.cost` field): per-request token usage and cost captured; daily aggregation tracked; MVP monthly ceiling to be agreed with DevOps before launch. MVP cost baseline formula: `costUSD = (inputTokens × 0.075 + outputTokens × 0.15) / 1,000,000`, using the approved Gemini pricing assumption for pre-launch estimation; pricing or model changes require updating this formula before production recalibration.
- **Secrets management**: all secrets in environment variables, never client-side. `GEMINI_API_KEY`, `AWS_SES_SMTP_*`, `CLOUDFLARE_TURNSTILE_SECRET`, `MONGO_URI` scoped to server-only contexts.
- **Input length hardening**: UI caps at 500 chars, backend schema validation accepts up to 2000 (defence-in-depth).

### Technical Constraints — Data and Privacy

- **Minimum data collection principle**: only name / email / company / message / locale (contact), user questions + AI responses + device metadata (conversations). No sensitive categories per Art. 9 GDPR. Contact form data is *not* persisted in the DB — delivered synchronously via AWS SES and lives in the destination mailbox.
- **PII redaction pipeline** on chat content before MongoDB write. Specific pattern list (emails, phone numbers, names when inferrable) must be applied pre-persistence — not post hoc.
- **Encryption posture at MVP**: standard HTTPS in transit via hosting platform; no explicit at-rest encryption configuration at MVP (not formally classified). Upgrading to explicit encryption policy is part of the SOC 2 / ISO 27001 post-MVP track.
- **Data retention**: undefined at MVP — manual erasure only. Automated retention / purge pipeline for `conversations` is post-MVP.

### Technical Constraints — Internationalisation

- **Three locales at launch**: `/` (English, default, LTR), `/es/` (Spanish, LTR), `/ar-SA/` (Arabic, **RTL**).
- **RTL support is a first-class constraint**, not a translation afterthought: requires bidirectional layout, mirrored components, font-fallback stack to prevent missing-glyph ("tofu"), and aria-live / lang-attribute correctness for screen readers.
- **Language switcher** must preserve scroll context and session state across locale changes.
- **Content parity** across locales validated in QA before launch; AI responses must be locale-aware (question language → matching response language).

### Integration Requirements

- **Gemini API**: REST via API key, used in `src/pages/api/ask-ai.ts` and `src/pages/api/translate.ts`. Degraded-mode fallback required if Gemini is unavailable ("Our AI assistant is currently unavailable..." within 30 s).
- **AWS SES (SMTP)** via a server-side mail delivery library, currently Nodemailer, for contact delivery. From address: `gen-no-reply@sngular.com`. To address: `gen@sngular.com` (or the configured recipient).
- **Cloudflare Turnstile** for contact-form bot protection.
- **MongoDB (Atlas or equivalent)** — single `conversations` collection for AI chat persistence with embedded message-level feedback.
- **No CRM integration at MVP**: lead handoff is email-only; Sngular's CRM is populated off-platform by sales.

### Performance and Availability

- **Core Web Vitals "Good" at launch**: LCP < 1.5 s desktop / < 2.5 s mobile, CLS < 0.1, INP < 200 ms across all three locales.
- **Uptime SLA 99.5 % at MVP** (aspirational), contractual 99.9 % post-MVP. Enablers for the post-MVP stretch: Cloud Run `min-instances ≥ 1`, synthetic monitoring with alerting, on-call rotation.

### Domain-Specific Risks and Mitigations

The consolidated risk register with severity and Post-MVP escalation lives in *Project Scoping and Phased Development → Risk Mitigation Strategy*. This section only lists risks that are **specific to the domain horizontals** (GDPR, i18n / RTL, LLM governance, lead routing) and not already captured there:

- **GDPR complaint before DPIA is formalised** — manual erasure workflow operational on day 1; Privacy Policy linked in footer per locale; legal basis documented per data-type; DPIA and automated retention pipeline are Phase 2.
- **Bot / spam on contact form** — Turnstile + honeypot + per-IP and per-email rate limiting on `/api/contact`.
- **AR sales rep receives EN-tagged lead** — `locale` field in `/api/contact` payload mirrored into the lead email subject line; routing rules live in sales triage, not in the platform.

## web_app Specific Requirements

### Project-Type Overview

Astro 5 MPA with island hydration (Preact) served via Node SSR in a `node:20-alpine` Docker container on GCP Cloud Run. Three localized sites (`/`, `/es/`, `/ar-SA/`), no SPA routing, no WebSockets, no real-time. SEO and accessibility are first-class MVP concerns.

### Key Questions Answered

- **SPA or MPA?** — Astro MPA with islands hydration (Preact); SSR with Node adapter.
- **Browser support?** — Modern evergreen (Chrome, Firefox, Safari) verified manually before each deploy. No legacy (IE, Safari < 15).
- **SEO needed?** — Yes, critical. KPI: *"Indexed routes per locale = 100 %"* via Google Search Console.
- **Real-time?** — No. Request / response only: AI chat HTTP, contact form POST, no WebSockets / SSE / presence.
- **Accessibility?** — WCAG 2.1 AA target across all three locales. Formal audit-readiness is post-MVP.

### Browser Matrix

| Browser | Minimum version | Coverage | Verification |
| --- | --- | --- | --- |
| Chrome / Chromium | Evergreen (last 2 majors) | ✅ | Manual pre-deploy |
| Firefox | Evergreen (last 2 majors) | ✅ | Manual pre-deploy |
| Safari (macOS + iOS) | Evergreen (last 2 majors) | ✅ | Manual pre-deploy |
| Edge | Evergreen (Chromium-based) | ✅ (inherits Chrome) | Spot-check |
| Legacy (IE, Safari < 15, etc.) | ❌ | Not supported | N/A |

Device type (`desktop` / `mobile` / `tablet`) and browser string captured in `conversations.deviceInfo` for observability only, never gating functionality.

### Responsive Design

- **Approach**: mobile-first with Tailwind CSS v4.
- **Breakpoints**: Tailwind default scale (`sm`, `md`, `lg`, `xl`), no customisation.
- **Container widths** (`Container.astro`): `narrow` = `max-w-4xl`, `default` = `max-w-7xl`, `wide` = `max-w-[1600px]`.
- **Spacing rhythm**: 4 px base, section padding `py-20 lg:py-32`.
- **QA reference viewports**: mobile 375 / 390 px, tablet 768 / 820 px, desktop 1280 / 1920 px.
- **Mobile responsiveness** validated before each deploy.
- **RTL parity**: responsive **and** RTL validated together in `ar-SA` at every breakpoint — layout, navigation, language switcher, forms.

### Performance Targets

Applies across all locales and viewports:

| Metric | MVP target | Post-MVP stretch | Tool |
| --- | --- | --- | --- |
| LCP desktop | < 1.5 s | < 1.2 s | Lighthouse CI + RUM |
| LCP mobile | < 2.5 s | < 2.0 s | Lighthouse CI + RUM |
| CLS | < 0.1 | < 0.1 | Lighthouse CI |
| INP | < 200 ms | < 200 ms | RUM (post-MVP) |
| TBT (Lighthouse proxy) | Good | — | Chrome DevTools |

**Current implementation**: performance monitored manually via Chrome DevTools Lighthouse before each deploy. Lighthouse CI in pipeline is post-MVP.

**Post-MVP enablers**: image optimisation pipeline (WebP / AVIF with responsive `srcset`), JS hydration audit to minimise client-side work, Cloud Run `min-instances ≥ 1` to eliminate cold starts.

### SEO Strategy

- **Indexability**: pre-rendered HTML per locale with `<title>`, `<meta description>`, Open Graph, and correct `hreflang` across `/`, `/es/`, `/ar-SA/`.
- **Sitemap** per locale, linked from `robots.txt`.
- **Canonical URLs** consistent with served locale.
- **Structured data**: `Organization` and `WebSite` schema.org on homepage; `FAQPage` candidate on the FAQ section.
- **KPIs**: organic traffic share ≥ 40 %, Gen term mentions in LLM responses ≥ 1 confirmed by month 6.
- **GEO / AEO (Generative Engine Optimization)**: content authored to be citable by LLMs — self-contained sentences, explicit "Gen" term definitions, no undefined internal jargon. Treated as a distribution channel on par with Google.
- **Robots.txt**: permissive by default; `/api/*` excluded.

### Accessibility Level

- **Target**: **WCAG 2.1 AA** across all three locales.
- **MVP minimums**:
  - Full keyboard navigation (logical tab-order, visible focus).
  - Screen-reader verification with NVDA / VoiceOver in EN, ES, and AR.
  - Color contrast validated in both light and dark themes.
  - Correct `lang` attribute per locale; `dir="rtl"` on `ar-SA`.
  - Forms with associated labels, accessible error messages, `aria-live` for dynamic feedback.
  - Images with meaningful `alt`; decorative iconography with `aria-hidden`.
- **MVP exclusions**: formal automated WCAG audit tooling in CI — post-MVP. Quarterly manual accessibility audit as compensation.

### Implementation Considerations

- **Stack**: Astro 5 + Preact islands + Tailwind CSS v4 + `astro-icon` (lucide + material-symbols), custom SVGs in `public/icons`.
- **Theming**: light / dark via `.light` class on `<html>`; tokens in `:root` and `:root.light`; inline `style="...var(--theme-...)"` for dynamic theming.
- **Deploy target**: GCP Cloud Run in `node:20-alpine` container, managed by DevOps.
- **Session state**: `localStorage` only (client UUID, theme / locale preferences); no cookies beyond the consent banner. Graceful degradation if localStorage unavailable.
- **Skipped sections (CSV `skip_sections`)**: `native_features` and `cli_commands` do not apply — no native components, no CLI.

## Project Scoping and Phased Development

`Product Scope` defines what is included, deferred, future-facing, and excluded in this PRD. `Project Scoping and Phased Development` explains how the work is organized over time; it must not add or remove product commitments independently.

### MVP Strategy and Philosophy

**Approach chosen**: **Problem-solving MVP** with emphasis on *demonstrable method*. The product is the argument: if the public site cannot operate the Gen methodology on itself safely, reliably, and in all three locales, Gen is not sellable. The MVP validates the thesis *"AI-native delivery with enterprise-grade safeguards"* by making the site itself a live reference case.

**Critical questions answered**:

- *What makes a user say "this is useful"?* — GENius answers methodology questions accurately, honestly (out-of-scope redirect), and the contact form converts frictionlessly — in all three languages.
- *What makes an investor / partner say "this has potential"?* — Coherent Gen narrative, measurable lead-generation KPIs, and LLM visibility tracked as a new distribution channel.
- *What is the fastest path to validated learning?* — Launch the three locales + GENius + contact flow with minimum instrumentation (`conversations.totalStats`, basic analytics) and measure against the Success Criteria thresholds defined above.

**Resource requirements**: MVP team — DevOps for GCP Cloud Run, one Astro frontend dev, one TypeScript / Node backend dev, part-time QA for tri-locale manual regression, a consulted DPO (not dedicated) for GDPR baseline. No in-house ML team — Gemini as a service.

### MVP Feature Set (Phase 1) — launch

**Core user journeys supported**:

- Journey 1 — David, CTO (technical profile, full-funnel happy path)
- Journey 2 — Sarah, VP Digital Transformation (business profile, full-funnel happy path)
- Journey 3 — David hits rate limit (error-recovery path to contact)
- Journey 4 — Elena, internal sales using the site live in a call

**Must-have capabilities**:

- **Multilocale homepage** at `/`, `/es/`, `/ar-SA/` with sections Hero, What is Gen, Vision, Gen Cycle, FAQ, CTA; deep-linkable anchors; full RTL in `ar-SA`.
- **Contact pages** `/contact`, `/es/contact`, `/ar-SA/contact` with validated fields (firstName, lastName, email, optional company, message, auto-captured locale, Turnstile, honeypot, privacy checkbox) + AWS SES delivery.
- **GENius AI** embedded in homepage FAQ (not a floating widget) with profile (`technical` / `business`) and language-aware responses; scope-bounded to Gen / Sngular; honest out-of-scope redirect.
- **5 API endpoints** (`/api/ask-ai`, `/api/contact`, `/api/conversations`, `/api/feedback`, `/api/translate`) with schema-based input validation, origin validation, anti-prompt-injection, Turnstile on contact, in-memory rate limiting (matrix per endpoint).
- **Trust baseline**: footer with Terms / Privacy links per locale, granular cookie consent, manual GDPR erasure workflow via `gen@sngular.com` (48 h ack / 30 d completion), PII redaction pre-persistence on chat.
- **Critical-path tests**: unit/integration tests, currently implemented with Vitest, over API routes + schema validation + rate limiter, no global coverage threshold.
- **Minimum observability**: `conversations.totalStats` with cost / latency / tokens per message, structured logs, manual Lighthouse pre-deploy.
- **Accessibility baseline**: WCAG 2.1 AA on keyboard + screen-reader + contrast + RTL, audited manually.
- **Performance baseline**: Core Web Vitals "Good" (LCP < 1.5 s desktop / < 2.5 s mobile, CLS < 0.1).

### Post-MVP — Phase 2 (Growth, 0–6 months post-launch)

- **Testing infrastructure maturity**: Lighthouse CI in pipeline; global coverage target ≥ 80 %; ≥ 75 % on changed files; browser-based E2E suite, currently planned with Playwright; automated WCAG audit tooling.
- **GDPR industrialisation**: formal DPIA, Article 30 RoPA, automated retention / purge pipeline for `conversations`, automated erasure endpoint, DPO-signed privacy policy.
- **Performance stretch**: LCP < 2.0 s mobile / < 1.2 s desktop, INP < 200 ms measured by RUM, image optimisation pipeline (WebP / AVIF + responsive `srcset`), JS hydration audit.
- **Uptime stretch**: 99.9 % SLA with Cloud Run `min-instances ≥ 1`, synthetic monitoring with alerting, documented on-call rotation.
- **Distributed rate limiter** (Cloudflare Rate Limiting rules or GCP Memorystore) as a prerequisite for true autoscaling.
- **Sales enablement layer**: locale-based routing rules in the `gen@sngular.com` mailbox; leads-by-week / locale / profile dashboard; visitor → lead conversion metrics publishable to the team.

### Post-MVP — Phase 3 (Expansion, 6–18 months)

- **Public case studies / resources section** with CMS-backed editorial workflow — the reference library of Gen in the wild.
- **Security certifications**: SOC 2 Type II, ISO 27001, ENS with formal owner, audit budget, and client-agreed timeline.
- **AI assistant evolution research**: evaluate whether post-MVP usage data justifies richer assistant capabilities such as opt-in cross-session continuity, follow-up suggestions, or prompt experimentation; any such capability requires explicit privacy, retention, consent, and governance rules before implementation.

### Permanently Out of Scope

Explicit no-revival across phases:

- **CRM integration** — lead handoff is email-only by design; Sngular's CRM is populated off-platform by sales.
- **Marketing automation**: lead scoring, drip campaigns, multi-touch attribution, nurturing workflows.
- **Real-time human chat** on the site.
- **User authentication / authorization areas**: no customer portal, private dashboards, SSO, or enterprise identity integrations.
- **Full CMS / backoffice** for non-technical content editing.
- **Mobile native apps**, e-commerce, payment processing, or contract signature workflows.
- **GENius legal, financial, or binding consulting advice**: the AI assistant must not provide commitments in those domains.
- **Migration / replatform** of unrelated Sngular websites.
- **A/B testing platform** or experimentation framework in MVP.
- **Custom admin panel** for analytics or content moderation.
- **Native push notifications, SMS, or WhatsApp notification workflows.**
- **Multi-region data residency customization** per client.
- **SLA-backed 24/7 support operations** as a product-delivered MVP capability.
- **Generic project templates** unrelated to Gen methodology.

### Risk Mitigation Strategy

**Technical risks**:

| Risk | Severity | MVP mitigation | Post-MVP escalation |
| --- | --- | --- | --- |
| In-memory rate limiter inconsistent under scale | High | Cloud Run `max-instances = 1` | Distributed rate limiter (Phase 2) |
| Gemini API outage | High | Degraded-mode fallback < 30 s; contact form as escape hatch | Synthetic monitoring + alerting (Phase 2) |
| Prompt injection in GENius | High | Pattern list pre-Gemini, scope-bounded prompt, honest redirect | Continuous pattern-list review based on observed incidents |
| LLM cost runaway | Medium | `totalStats.cost` + 5 / day rate limit + monthly ceiling with DevOps | Alert thresholds + automated budget caps (Phase 2) |
| PII leakage to LLM / DB | High | PII redaction pipeline pre-persistence | Formal DPIA + audit (Phase 2) |
| RTL / Arabic layout defects | Medium | Manual tri-locale QA + font-fallback stack | Tri-locale browser-based E2E suite (Phase 2) |

**Market risks**:

- *What if the visitor → lead funnel misses the Success Criteria thresholds?* — MVP mitigation: basic instrumentation from day 1; weekly conversion-rate review over the first 90 days; if the funnel underperforms, iterate copy and CTA before adding features.
- *What if buyers prefer the generic Sngular site?* — Mitigation: explicit positioning of `gen.sngular.com` as a *technical sub-brand* with bi-directional linkage; Elena as sales bridge.
- *What if LLM visibility does not materialise within 6 months?* — KPI calibrated as "≥ 1 confirmed by month 6"; on miss, escalate Phase 2 *content authoring for AEO* more aggressively.

**Resource risks**:

- *What if resources are lower than planned?* — The MVP is cuttable by axis: launch first EN + ES and follow with AR fast-follow (at a narrative cost to the enterprise-global positioning). Never cut: API security, GDPR baseline, accessibility baseline. Those are non-negotiable even in a reduced MVP.
- *Minimum team size*: 1 senior full-stack + 1 part-time DevOps + 1 part-time QA + consulted DPO. Below that, the MVP is not deliverable with the trust guarantees its thesis requires.

### Feature Acceptance Pattern

Each feature derived from this PRD must be accepted against its mapped FR/NFR, localized UX state, relevant security/privacy controls, accessibility baseline, and manual QA evidence for the affected locale(s). A feature is not complete if it only satisfies the happy path while leaving required error, loading, rate-limit, fallback, or consent states unverified.

## Functional Requirements

These FRs are the **capability contract** for the product. Actors: *Visitor* (any public user), *System* (the platform itself), *Operator* (DevOps Engineer / authorized product maintainer with backend access), *Sngular sales* (internal users demoing the site). All FRs are implementation-agnostic.

### Content Presentation and Wayfinding

- **FR1**: Visitor can access the public homepage in English (default), Spanish, and Arabic (RTL) at locale-specific URLs.
- **FR2**: Visitor can navigate the homepage through distinct content sections (Hero, What is Gen, Vision, Gen Cycle, FAQ, CTA) in a defined order.
- **FR3**: Visitor can deep-link to any homepage section via URL anchors that persist across locale switches.
- **FR4**: Visitor can switch the interface language at any moment preserving scroll context and current section.
- **FR5**: Visitor can toggle between light and dark visual themes with the choice persisted across sessions on the same browser.
- **FR6**: Visitor can navigate between homepage and contact page using a persistent header call-to-action.
- **FR7**: Visitor can return to the top of the page from any scroll position via a persistent back-to-top affordance.

### AI Knowledge Assistant (GENius)

- **FR8**: Visitor can submit natural-language questions to the AI assistant embedded in the homepage FAQ section.
- **FR9**: Visitor can select a response profile (`technical` or `business`) at conversation start; the system applies that profile to all answers in the conversation. To change profile, the visitor must start a new conversation.
- **FR10**: Visitor can ask questions in any of the three supported languages and receive answers in the same language.
- **FR11**: Visitor can see the number of questions remaining within the daily allowance before submitting each question.
- **FR12**: Visitor can submit per-message feedback (positive or negative) on assistant responses.
- **FR13**: Visitor can view the conversation history within the active session without page reload.
- **FR14**: System rejects questions outside the scope of Gen methodology / Sngular topics with a redirect message that states the assistant cannot answer the request and points the visitor to human contact.
- **FR15**: System detects and neutralizes prompt-injection attempts against the AI assistant before forwarding input to the LLM.
- **FR16**: System redacts personal data from chat content before persistence.
- **FR17**: System surfaces a graceful fallback message when the underlying LLM service is unavailable, without crashing the page (latency target defined in NFR-P4).
- **FR18**: System persists conversations per anonymous session key so a returning visitor on the same browser can continue the context within the allowed retention window, including across locale switches within the same session (response language follows the active locale, but prior context is retained). A persisted conversation record must contain at least one user message and one assistant response.

### Lead Capture (Contact Form)

- **FR19**: Visitor can submit a contact inquiry via a form requiring first name, last name, email, message, and explicit privacy consent.
- **FR20**: Visitor can optionally add a company name to the contact submission.
- **FR21**: System automatically captures the visitor's current locale (`en` / `es` / `ar-SA`) and attaches it to the contact submission so sales can reply in the matching language.
- **FR22**: System blocks contact submissions that fail anti-bot verification (Turnstile challenge + honeypot field).
- **FR23**: System delivers submitted leads to the configured Sngular sales mailbox and confirms submission to the visitor with a localized success message within 5 seconds. The success confirmation is shown only after SES has accepted the message for delivery — not after request acknowledgement or any intermediate step — so the visitor is never told the lead was sent when it was not.
- **FR24**: System does not persist contact form data in any first-party database — the lead lives only in the destination mailbox.
- **FR25**: System surfaces an actionable error state with retry option when contact delivery fails, so the visitor is not left in an undefined state.

### Rate Limiting and Abuse Prevention

- **FR26**: System enforces a per-client daily limit on AI assistant questions and surfaces a clear rate-limit message (with reset time and contact link) when the limit is reached.
- **FR27**: System enforces per-IP and per-email limits on contact submissions within a rolling time window to prevent spam.
- **FR28**: System enforces per-IP limits on auxiliary endpoints (translation, feedback, conversation retrieval) to prevent resource exhaustion.
- **FR29**: System validates the origin of every API request and rejects cross-origin calls from non-authorised domains.

### Trust, Privacy, and Compliance

- **FR30**: Visitor can review and accept / reject cookie categories through a granular consent banner, with no pre-ticked non-essential categories.
- **FR31**: Visitor can access the Privacy Policy and Terms of Service from every page of the site, in the active locale.
- **FR32**: Visitor can request data access or erasure via a published contact address, receiving acknowledgement within 48 hours and resolution within 30 days.
- **FR33**: System displays the Sngular brand attribution (logo and / or text link to `sngular.com`) in a persistent location on every page.

### Content Localization

- **FR34**: Operator (DevOps Engineer / authorized product maintainer) can publish content updates for each locale independently, without forcing simultaneous translation across all three.
- **FR35**: System renders Arabic content with correct right-to-left layout, mirrored components, and bidirectional form controls.
- **FR36**: System serves locale-appropriate metadata (`<title>`, `<meta description>`, `hreflang`, Open Graph) for each URL.

### Discoverability (SEO and AI Visibility)

- **FR37**: System exposes a crawlable sitemap per locale and a permissive `robots.txt` that excludes private API endpoints.
- **FR38**: System emits structured data (schema.org `Organization`, `WebSite`) on the homepage and semantically marks FAQ content for LLM citation.
- **FR39**: System returns canonical URLs consistent with the served locale to avoid duplicate-content penalties.

### Observability and Operator Insight

- **FR40**: System records per-conversation aggregate metrics (token usage, cost, latency, feedback counts) so operators can monitor cost and quality over time.
- **FR41**: System emits structured logs for all API requests sufficient for operators to reconstruct incidents.
- **FR42**: Operator (DevOps Engineer / authorized product maintainer) can query the persisted conversation data to produce daily AI assistant usage and cost reports.

### Sales Enablement

- **FR43**: Sngular sales can demonstrate the AI assistant live during a call and rely on the same scope-bounded behaviour a prospect would see; the AI assistant exposes no role-switching, debug mode, or bypass controls beyond what a regular visitor sees.
- **FR44**: Sngular sales can share a localized URL that preserves the prospect's language preference when opened.

### Session and Error Handling

- **FR45**: Visitor can start a new AI assistant conversation discarding the active context, without losing the daily quota already spent.
- **FR46**: When SES delivery fails on a contact submission, System emits a structured log entry containing the submission payload (with PII redacted per configuration) so Operator (DevOps Engineer / authorized product maintainer) can alert on the event and manually retry.
- **FR47**: Visitor can switch locale from the contact page without losing already-entered form data.
- **FR48**: System redirects commercially oriented AI assistant questions (pricing, implementation timelines, contracts, demos, named-competitor comparisons, legal or binding commitments) to human contact without providing substantive commercial terms. The redirect message points the visitor to the contact form or `gen@sngular.com`.

## Non-Functional Requirements

### Performance

- **NFR-P1**: Core Web Vitals at "Good" thresholds across all three locales at launch: LCP < 1.5 s desktop / < 2.5 s mobile, CLS < 0.1, INP < 200 ms.
- **NFR-P2**: AI assistant first-token latency ≤ 5 s for 90 % of requests and full response latency ≤ 15 s for 95 % of requests under normal Gemini availability, measured server-side from request receipt to first-token / final-token emission, excluding network RTT.
- **NFR-P3**: Contact form submission round-trip (submit → localized confirmation toast) ≤ 5 s for 95 % of requests.
- **NFR-P4**: Gemini outage fallback message must render ≤ 30 s from request start, preserve the current page/session state, and offer a retry or contact-form path (FR17).
- **NFR-P5**: Lighthouse performance score ≥ 90 on homepage and contact page per locale, verified manually pre-deploy.

### Security

- **NFR-S1**: All secrets (Gemini API key, SES SMTP credentials, Turnstile secret, MongoDB URI) stored exclusively in server-side environment variables; zero client-side exposure.
- **NFR-S2**: All public API endpoints enforce schema-based input validation, origin validation, and HTTPS-only transport.
- **NFR-S3**: `/api/ask-ai` limited to 5 requests / day per `clientId` (IP + User-Agent fallback); `/api/contact` to 3 / 15 min per IP and per email; `/api/translate`, `/api/feedback`, `/api/conversations` to 30 / 15 min per IP.
- **NFR-S4**: Contact form protected by Cloudflare Turnstile + honeypot field; submissions failing either are rejected without SES delivery.
- **NFR-S5**: Anti-prompt-injection pattern filter applied to all AI assistant inputs before forwarding to Gemini; documented pattern list reviewed after any observed incident.
- **NFR-S6**: PII redaction pipeline applied to chat content before MongoDB write (emails, phone numbers, names when inferrable).
- **NFR-S7**: Security response headers applied site-wide: `Content-Security-Policy`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: geolocation=(), microphone=(), camera=()`, `Strict-Transport-Security`.
- **NFR-S8**: No sensitive PII stored in the conversation collection; contact form data never persisted in first-party DB (FR24).

### Scalability

- **NFR-SC1**: MVP deploys with Cloud Run `max-instances = 1` due to in-memory rate limiter; this is an intentional ceiling, not a defect.
- **NFR-SC2**: Architecture supports horizontal scale-out via distributed rate limiter (Cloudflare Rate Limiting rules or GCP Memorystore) as a Phase 2 prerequisite.
- **NFR-SC3**: MVP capacity sized for the traffic thresholds defined in Success Criteria (5,000 monthly uniques by month 6), with a hypothesized peak of ≤ 10 concurrent AI requests derived from the expected distribution of qualified traffic and the 5 questions/day per-user allowance. Performance degradation against NFR-P1 / P2 must stay within 10 % at that load.
- **NFR-SC4**: MongoDB sizing sufficient for a planning baseline of 5,000 monthly uniques × ≤ 5 AI questions per engaged visitor ≈ 25,000 AI messages / month, with headroom for 3× growth over 6 months without archival; automated purge pipeline is Phase 2.

### Accessibility

- **NFR-A1**: WCAG 2.1 Level AA conformance across all three locales at launch.
- **NFR-A2**: Full keyboard navigation with logical tab-order and visible focus indicator on all interactive elements.
- **NFR-A3**: Manual screen-reader verification (NVDA on Windows, VoiceOver on macOS / iOS) in EN, ES, and AR before launch and before each major content update.
- **NFR-A4**: Color contrast AA minimum (4.5:1 for body text, 3:1 for large text and UI components) in both light and dark themes.
- **NFR-A5**: Correct `lang` attribute per locale; `dir="rtl"` on `ar-SA`; form labels programmatically associated; dynamic feedback announced via `aria-live`.
- **NFR-A6**: Quarterly manual accessibility audit as compensation for deferred automated WCAG audit tooling in CI; formal automated audit is Phase 2.

### Reliability and Availability

- **NFR-R1**: MVP uptime target 99.5 % (aspirational), measured against homepage, `/api/contact`, and `/api/ask-ai` availability. Contractual 99.9 % is Phase 2.
- **NFR-R2**: Gemini API unavailability must not cascade into page crash: degraded-mode fallback visible to user within 30 s (FR17, NFR-P4).
- **NFR-R3**: MongoDB write failures on `conversations` must not block AI response delivery to the user — logged, never blocking.
- **NFR-R4**: SES delivery failure on `/api/contact` returns a retry state that explains the delivery failure, preserves the entered form data, and offers a retry action or human contact path (FR25); leads are never silently dropped.
- **NFR-R5**: Scheduled maintenance windows: monthly patches in Sunday 02:00–06:00 CET with ≥ 7 days notice for standard and ≥ 48 hours for emergency.

### Integration

- **NFR-I1**: Gemini API integration isolated behind a dedicated server-side abstraction with explicit timeout and degraded-mode fallback; no direct client-to-Gemini calls.
- **NFR-I2**: AWS SES SMTP integration via a server-side mail delivery library, currently Nodemailer, uses `gen-no-reply@sngular.com` as sender, `gen@sngular.com` (or configured recipient) as destination; includes `locale` metadata in the email subject for sales triage.
- **NFR-I3**: Cloudflare Turnstile integration gates contact form submission; server-side token validation mandatory — client-side Turnstile widget is not a sufficient security control.
- **NFR-I4**: MongoDB integration limited to a single `conversations` collection; contact form data is explicitly not persisted.
- **NFR-I5**: No CRM, marketing automation, or analytics platform integration at MVP or beyond — email handoff is the only lead delivery channel (see *Permanently Out of Scope*).

### Observability

- **NFR-O1**: Every AI message persisted with per-message metadata: `timestamp`, `tokens.prompt / completion / total`, `cost`, `latency`, `profile`, `locale`.
- **NFR-O2**: Conversation-level aggregate in `conversations.totalStats`: total messages, total cost, total tokens, total feedback positive / negative.
- **NFR-O3**: Structured JSON logs for every API request with request id, endpoint, status, latency, and rate-limit outcome. Translation requests also log token usage and estimated cost, with translation log retention capped at 1,000 entries.
- **NFR-O4**: Daily aggregation query enables operators to see cost trend and feedback ratio per locale (FR42).
- **NFR-O5**: RUM (Real User Monitoring) for Core Web Vitals is Phase 2; MVP relies on manual Lighthouse pre-deploy.
- **NFR-O6**: System emits an operator alert when projected monthly Gemini cost (extrapolated from current month-to-date trajectory) exceeds 80 % of the agreed monthly ceiling, and a second alert at 100 %; ceiling value is an operator-configurable parameter.

### Maintainability

- **NFR-M1**: Critical-path unit/integration tests cover API routes, schema validation, and rate limiter; no global coverage threshold at MVP.
- **NFR-M2**: Global coverage ≥ 80 % with ≥ 75 % on changed files is Phase 2.
- **NFR-M3**: Browser-based end-to-end suite across the three locales is Phase 2.

> **Documentation freshness policy** (not an NFR — policy guidance): this PRD is the single source of truth; any change in business rules, data, or scope requires updating the PRD in the same PR as the implementation change.

### Localizability

- **NFR-L1**: Three locales supported at launch: English (`/`, default, LTR), Spanish (`/es/`, LTR), Arabic (`/ar-SA/`, RTL).
- **NFR-L2**: Content parity verified locale-by-locale in QA before launch; no locale launches in a *partial* state (FR34 allows per-locale updates post-launch, but parity at launch is mandatory).
- **NFR-L3**: AI assistant responses are locale-aware: question language determines response language; no silent translation fallback.
- **NFR-L4**: Font-fallback stack validated in `ar-SA` to prevent missing-glyph ("tofu") rendering.
- **NFR-L5**: Any content update targeting `/ar-SA/` requires a manual RTL layout verification checklist (homepage sections, contact page, AI assistant widget) completed and archived as a pre-deploy artifact before the change reaches production.
