---
stepsCompleted: ['step-01-validate-prerequisites', 'step-02-design-epics', 'step-03-create-stories', 'step-04-final-validation']
inputDocuments:
  - '_bmad-output/planning-artifacts/prd-v3-post-inconsistencies.md'
---

# sgen_bmad - Epic Breakdown

## Overview

This document provides the complete epic and story breakdown for sgen_bmad, decomposing the requirements from the PRD into implementable stories.

## Requirements Inventory

### Functional Requirements

**Content Presentation and Wayfinding:**
- **FR1**: Visitor can access the public homepage in English (default), Spanish, and Arabic (RTL) at locale-specific URLs.
- **FR2**: Visitor can navigate the homepage through distinct content sections (Hero, What is Gen, Vision, Gen Cycle, FAQ, CTA) in a defined order.
- **FR3**: Visitor can deep-link to any homepage section via URL anchors that persist across locale switches.
- **FR4**: Visitor can switch the interface language at any moment preserving scroll context and current section.
- **FR5**: Visitor can toggle between light and dark visual themes with the choice persisted across sessions on the same browser.
- **FR6**: Visitor can navigate between homepage and contact page using a persistent header call-to-action.
- **FR7**: Visitor can return to the top of the page from any scroll position via a persistent back-to-top affordance.

**AI Knowledge Assistant (GENius):**
- **FR8**: Visitor can submit natural-language questions to the AI assistant embedded in the homepage FAQ section.
- **FR9**: Visitor can select a response profile (`technical` or `business`) which the system applies to all subsequent answers in the conversation until the visitor changes it.
- **FR10**: Visitor can ask questions in any of the three supported languages and receive answers in the same language.
- **FR11**: Visitor can see the number of questions remaining within the daily allowance before submitting each question.
- **FR12**: Visitor can submit per-message feedback (positive or negative) on assistant responses.
- **FR13**: Visitor can view the conversation history within the active session without page reload.
- **FR14**: System rejects questions outside the scope of Gen methodology / Sngular topics with an honest redirect message pointing to human contact.
- **FR15**: System detects and neutralizes prompt-injection attempts against the AI assistant before forwarding input to the LLM.
- **FR16**: System redacts personal data from chat content before persistence.
- **FR17**: System surfaces a graceful fallback message when the underlying LLM service is unavailable, without crashing the page (latency target defined in NFR-P4).
- **FR18**: System persists conversations per anonymous session key so a returning visitor on the same browser can continue the context within the allowed retention window, including across locale switches within the same session (response language follows the active locale, but prior context is retained).

**Lead Capture (Contact Form):**
- **FR19**: Visitor can submit a contact inquiry via a form requiring first name, last name, email, message, and explicit privacy consent.
- **FR20**: Visitor can optionally add a company name to the contact submission.
- **FR21**: System automatically captures the visitor's current locale (`en` / `es` / `ar-SA`) and attaches it to the contact submission so sales can reply in the matching language.
- **FR22**: System blocks contact submissions that fail anti-bot verification (Turnstile challenge + honeypot field).
- **FR23**: System delivers submitted leads to the configured Sngular sales mailbox and confirms submission to the visitor with a localized success message within 5 seconds. The success confirmation is shown only after SES has accepted the message for delivery — not after request acknowledgement or any intermediate step — so the visitor is never told the lead was sent when it was not.
- **FR24**: System does not persist contact form data in any first-party database — the lead lives only in the destination mailbox.
- **FR25**: System surfaces an actionable error state with retry option when contact delivery fails, so the visitor is not left in an undefined state.

**Rate Limiting and Abuse Prevention:**
- **FR26**: System enforces a per-client daily limit on AI assistant questions and surfaces a clear rate-limit message (with reset time and contact link) when the limit is reached.
- **FR27**: System enforces per-IP and per-email limits on contact submissions within a rolling time window to prevent spam.
- **FR28**: System enforces per-IP limits on auxiliary endpoints (translation, feedback, conversation retrieval) to prevent resource exhaustion.
- **FR29**: System validates the origin of every API request and rejects cross-origin calls from non-authorised domains.

**Trust, Privacy, and Compliance:**
- **FR30**: Visitor can review and accept / reject cookie categories through a granular consent banner, with no pre-ticked non-essential categories.
- **FR31**: Visitor can access the Privacy Policy and Terms of Service from every page of the site, in the active locale.
- **FR32**: Visitor can request data access or erasure via a published contact address, receiving acknowledgement within 48 hours and resolution within 30 days.
- **FR33**: System displays the Sngular brand attribution (logo and / or text link to `sngular.com`) in a persistent location on every page.

**Content Localization:**
- **FR34**: Operator can publish content updates for each locale independently, without forcing simultaneous translation across all three.
- **FR35**: System renders Arabic content with correct right-to-left layout, mirrored components, and bidirectional form controls.
- **FR36**: System serves locale-appropriate metadata (`<title>`, `<meta description>`, `hreflang`, Open Graph) for each URL.

**Discoverability (SEO and AI Visibility):**
- **FR37**: System exposes a crawlable sitemap per locale and a permissive `robots.txt` that excludes private API endpoints.
- **FR38**: System emits structured data (schema.org `Organization`, `WebSite`) on the homepage and semantically marks FAQ content for LLM citation.
- **FR39**: System returns canonical URLs consistent with the served locale to avoid duplicate-content penalties.

**Observability and Operator Insight:**
- **FR40**: System records per-conversation aggregate metrics (token usage, cost, latency, feedback counts) so operators can monitor cost and quality over time.
- **FR41**: System emits structured logs for all API requests sufficient for operators to reconstruct incidents.
- **FR42**: Operator can query the persisted conversation data to produce daily AI assistant usage and cost reports.

**Sales Enablement:**
- **FR43**: Sngular sales can demonstrate the AI assistant live during a call and rely on the same scope-bounded behaviour a prospect would see; the AI assistant exposes no role-switching, debug mode, or bypass controls beyond what a regular visitor sees.
- **FR44**: Sngular sales can share a localized URL that preserves the prospect's language preference when opened.

**Session and Error Handling:**
- **FR45**: Visitor can start a new AI assistant conversation discarding the active context, without losing the daily quota already spent.
- **FR46**: When SES delivery fails on a contact submission, System emits a structured log entry containing the submission payload (with PII redacted per configuration) so Operator can alert on the event and manually retry.
- **FR47**: Visitor can switch locale from the contact page without losing already-entered form data.
- **FR48**: System can surface a contextual call-to-action to the contact form within the AI assistant conversation when the visitor signals commercial intent (configurable keyword set covering pricing, implementation, contract, demo, timeline) or after a configurable number of successful exchanges in the same session.
- **FR49**: System maintains an operator-configurable exclusion list of commercially sensitive topics (pricing figures, delivery timelines, named-competitor comparisons, legal or contractual commitments) and, when a question matches the list, redirects the visitor to `gen@sngular.com` without attempting a substantive answer — orthogonal to the generic out-of-scope redirect of FR14.

### Non-Functional Requirements

**Performance:**
- **NFR-P1**: Core Web Vitals at "Good" thresholds across all three locales at launch: LCP < 1.5 s desktop / < 2.5 s mobile, CLS < 0.1, INP < 200 ms.
- **NFR-P2**: AI assistant first-token latency ≤ 5 s for 90 % of requests and full response latency ≤ 15 s for 95 % of requests under normal Gemini availability, measured server-side from request receipt to first-token / final-token emission, excluding network RTT.
- **NFR-P3**: Contact form submission round-trip (submit → localized confirmation toast) ≤ 5 s for 95 % of requests.
- **NFR-P4**: Graceful fallback message for Gemini outage must render ≤ 30 s from request start (FR17).
- **NFR-P5**: Lighthouse performance score ≥ 90 on homepage and contact page per locale, verified manually pre-deploy.

**Security:**
- **NFR-S1**: All secrets (Gemini API key, SES SMTP credentials, Turnstile secret, MongoDB URI) stored exclusively in server-side environment variables; zero client-side exposure.
- **NFR-S2**: All public API endpoints enforce input validation via Zod schemas, origin validation, and HTTPS-only transport.
- **NFR-S3**: `/api/ask-ai` limited to 5 requests / day per `clientId` (IP + User-Agent fallback); `/api/contact` to 3 / 15 min per IP and per email; `/api/translate`, `/api/feedback`, `/api/conversations` to 30 / 15 min per IP.
- **NFR-S4**: Contact form protected by Cloudflare Turnstile + honeypot field; submissions failing either are rejected without SES delivery.
- **NFR-S5**: Anti-prompt-injection pattern filter applied to all AI assistant inputs before forwarding to Gemini; documented pattern list reviewed after any observed incident.
- **NFR-S6**: PII redaction pipeline applied to chat content before MongoDB write (emails, phone numbers, names when inferrable).
- **NFR-S7**: Security response headers applied site-wide: `Content-Security-Policy`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: geolocation=(), microphone=(), camera=()`, `Strict-Transport-Security`.
- **NFR-S8**: No sensitive PII stored in the conversation collection; contact form data never persisted in first-party DB (FR24).

**Scalability:**
- **NFR-SC1**: MVP deploys with Cloud Run `max-instances = 1` due to in-memory rate limiter; this is an intentional ceiling, not a defect.
- **NFR-SC2**: Architecture supports horizontal scale-out via distributed rate limiter (Cloudflare Rate Limiting rules or GCP Memorystore) as a Phase 2 prerequisite.
- **NFR-SC3**: MVP capacity sized for the traffic thresholds defined in Success Criteria (1,000 visits / month by month 6), with a hypothesized peak of ≤ 10 concurrent AI requests derived from the distribution of 1,000 visits / month × 5 questions / day allowance. Performance degradation against NFR-P1 / P2 must stay within 10 % at that load.
- **NFR-SC4**: MongoDB sizing sufficient for a projected worst case of 1,000 visits × 5 questions / day average ≈ 5,000 AI messages / month, with headroom for 3× growth over 6 months without archival; automated purge pipeline is Phase 2.

**Accessibility:**
- **NFR-A1**: WCAG 2.1 Level AA conformance across all three locales at launch.
- **NFR-A2**: Full keyboard navigation with logical tab-order and visible focus indicator on all interactive elements.
- **NFR-A3**: Manual screen-reader verification (NVDA on Windows, VoiceOver on macOS / iOS) in EN, ES, and AR before launch and before each major content update.
- **NFR-A4**: Color contrast AA minimum (4.5:1 for body text, 3:1 for large text and UI components) in both light and dark themes.
- **NFR-A5**: Correct `lang` attribute per locale; `dir="rtl"` on `ar-SA`; form labels programmatically associated; dynamic feedback announced via `aria-live`.
- **NFR-A6**: Quarterly manual accessibility audit as compensation for deferred automated axe-core / pa11y CI; formal automated audit is Phase 2.

**Reliability and Availability:**
- **NFR-R1**: MVP uptime target 99.5 % (aspirational), measured against homepage, `/api/contact`, and `/api/ask-ai` availability. Contractual 99.9 % is Phase 2.
- **NFR-R2**: Gemini API unavailability must not cascade into page crash: degraded-mode fallback visible to user within 30 s (FR17, NFR-P4).
- **NFR-R3**: MongoDB write failures on `conversations` must not block AI response delivery to the user — logged, never blocking.
- **NFR-R4**: SES delivery failure on `/api/contact` returns an actionable retry state to the visitor (FR25); leads are never silently dropped.
- **NFR-R5**: Scheduled maintenance windows: monthly patches in Sunday 02:00–06:00 CET with ≥ 7 days notice for standard and ≥ 48 hours for emergency.

**Integration:**
- **NFR-I1**: Gemini API integration isolated behind a dedicated server-side abstraction with explicit timeout and degraded-mode fallback; no direct client-to-Gemini calls.
- **NFR-I2**: AWS SES SMTP (via Nodemailer) integration uses `gen-no-reply@sngular.com` as sender, `gen@sngular.com` (or configured recipient) as destination; includes `locale` metadata in the email subject for sales triage.
- **NFR-I3**: Cloudflare Turnstile integration gates contact form submission; server-side token validation mandatory — client-side Turnstile widget is not a sufficient security control.
- **NFR-I4**: MongoDB integration limited to a single `conversations` collection; contact form data is explicitly not persisted.
- **NFR-I5**: No CRM, marketing automation, or analytics platform integration at MVP or beyond — email handoff is the only lead delivery channel.

**Observability:**
- **NFR-O1**: Every AI message persisted with per-message metadata: `timestamp`, `tokens.prompt / completion / total`, `cost`, `latency`, `profile`, `locale`.
- **NFR-O2**: Conversation-level aggregate in `conversations.totalStats`: total messages, total cost, total tokens, total feedback positive / negative.
- **NFR-O3**: Structured JSON logs for every API request with request id, endpoint, status, latency, and rate-limit outcome.
- **NFR-O4**: Daily aggregation query enables operators to see cost trend and feedback ratio per locale (FR42).
- **NFR-O5**: RUM (Real User Monitoring) for Core Web Vitals is Phase 2; MVP relies on manual Lighthouse pre-deploy.
- **NFR-O6**: System emits an operator alert when projected monthly Gemini cost (extrapolated from current month-to-date trajectory) exceeds 80 % of the agreed monthly ceiling, and a second alert at 100 %; ceiling value is an operator-configurable parameter.

**Maintainability:**
- **NFR-M1**: Critical-path tests via Vitest covering API routes, Zod schemas, and rate limiter; no global coverage threshold at MVP.
- **NFR-M2**: Global coverage ≥ 80 % with ≥ 75 % on changed files is Phase 2.
- **NFR-M3**: End-to-end suite (Playwright) across the three locales is Phase 2.

**Localizability:**
- **NFR-L1**: Three locales supported at launch: English (`/`, default, LTR), Spanish (`/es/`, LTR), Arabic (`/ar-SA/`, RTL).
- **NFR-L2**: Content parity verified locale-by-locale in QA before launch; no locale launches in a *partial* state (FR34 allows per-locale updates post-launch, but parity at launch is mandatory).
- **NFR-L3**: AI assistant responses are locale-aware: question language determines response language; no silent translation fallback.
- **NFR-L4**: Font-fallback stack validated in `ar-SA` to prevent missing-glyph ("tofu") rendering.
- **NFR-L5**: Any content update targeting `/ar-SA/` requires a manual RTL layout verification checklist (homepage sections, contact page, AI assistant widget) completed and archived as a pre-deploy artifact before the change reaches production.

### Additional Requirements

Based on the PRD technical and domain requirements:

- **Tech Stack**: Astro 5 MPA with island hydration (Preact) served via Node SSR in a `node:20-alpine` Docker container on GCP Cloud Run.
- **Database**: MongoDB (single `conversations` collection) for AI chat persistence with embedded message-level feedback.
- **External Integrations**: Google Gemini API (AI responses), AWS SES SMTP (email delivery via Nodemailer), Cloudflare Turnstile (bot protection), MongoDB Atlas (EU region for GDPR).
- **Deployment**: GCP Cloud Run with `max-instances = 1` at MVP for rate-limiter consistency; Docker container on port 3000.
- **Browser Support**: Modern evergreen browsers (Chrome, Firefox, Safari) - last 2 major versions; no legacy (IE, Safari < 15).
- **SEO Requirements**: Pre-rendered HTML per locale with proper metadata, sitemap per locale, structured data (schema.org), canonical URLs, `hreflang` tags.
- **GDPR Baseline**: PII redaction pre-persistence, granular cookie consent, manual erasure workflow via `gen@sngular.com` (48h ack / 30d completion), data residency in EU (Ireland).
- **Rate Limiting Strategy**: In-memory rate limiter at MVP (requires `max-instances = 1`); distributed limiter (Cloudflare or Memorystore) is Phase 2.
- **Cost Governance**: Gemini API cost tracked via `conversations.totalStats.cost`; monthly ceiling agreed with DevOps; daily aggregation monitored.
- **Performance Baseline**: Core Web Vitals "Good" at launch (LCP < 1.5s desktop / < 2.5s mobile, CLS < 0.1, INP < 200ms); Lighthouse CI in pipeline is Phase 2.
- **Testing Baseline**: Vitest on API routes, Zod schemas, rate limiter; no global coverage threshold at MVP; 80% coverage + Playwright E2E are Phase 2.
- **Accessibility Baseline**: WCAG 2.1 AA with keyboard navigation + screen-reader verification (EN, ES, AR); formal audit is Phase 2.

### UX Design Requirements

No UX Design document available at this stage. UX requirements will be incorporated when the UX Design specification is created.

### FR Coverage Map

**Epic 1 - Foundation & Multi-Locale Infrastructure (12 FRs):**
- FR1: Multi-locale homepage access
- FR2: Homepage section navigation
- FR3: Deep-linking with locale persistence
- FR4: Language switcher with scroll context
- FR5: Theme toggle (light/dark)
- FR6: Header CTA to contact page
- FR7: Back-to-top affordance
- FR31: Privacy Policy & Terms access
- FR33: Sngular brand attribution
- FR34: Independent locale content updates
- FR35: Arabic RTL rendering
- FR36: Locale-appropriate metadata

**Epic 2 - SEO & AI Visibility (3 FRs):**
- FR37: Sitemap per locale + robots.txt
- FR38: Structured data (schema.org)
- FR39: Canonical URLs per locale

**Epic 3 - AI Knowledge Assistant (16 FRs):**
- FR8: Submit questions to AI assistant (Story 3.2)
- FR9: Profile selector (technical/business) (Story 3.3)
- FR10: Multi-language questions & answers (Story 3.4)
- FR11: Daily quota visibility (Story 3.5)
- FR12: Per-message feedback (Story 3.10)
- FR13: Conversation history in session (Story 3.9)
- FR14: Out-of-scope redirect (Story 3.8)
- FR15: Prompt-injection detection (Story 3.7)
- FR16: PII redaction (Story 3.6)
- FR17: Graceful fallback (Gemini outage) (Story 3.11)
- FR18: Session persistence with locale switching (Story 3.9)
- FR43: Sales demo-able (no bypass controls) (Story 3.8, 3.13)
- FR44: Shareable localized URLs (Story 1.2, 3.9)
- FR45: Reset conversation (keep quota) (Story 3.14)
- FR48: Contextual CTA (commercial intent) (Story 3.12)
- FR49: Sensitive topics exclusion list (Story 3.13)

**Epic 4 - Lead Capture & Contact Flow (9 FRs):**
- FR19: Contact form submission
- FR20: Optional company field
- FR21: Locale auto-capture
- FR22: Anti-bot verification (Turnstile + honeypot)
- FR23: SES delivery with confirmation
- FR24: No DB persistence (email-only)
- FR25: Error state with retry
- FR46: Structured log on SES failure
- FR47: Locale switch without data loss

**Epic 5 - Security & Abuse Prevention (6 FRs):**
- FR26: AI assistant rate limit enforcement
- FR27: Contact form rate limits (IP + email)
- FR28: Auxiliary endpoints rate limits
- FR29: Origin validation
- FR30: Cookie consent banner
- FR32: Data access/erasure requests

**Epic 6 - Observability & Operator Tooling (3 FRs):**
- FR40: Conversation metrics tracking
- FR41: Structured API logs
- FR42: Daily usage/cost reports

## Epic List

### Epic 1: Foundation & Multi-Locale Infrastructure
Visitors can access the Gen website in their preferred language (EN/ES/AR) with proper RTL support, navigate content sections, switch languages, and toggle themes seamlessly.

**FRs covered:** FR1, FR2, FR3, FR4, FR5, FR6, FR7, FR31, FR33, FR34, FR35, FR36

### Epic 2: SEO & AI Visibility
The Gen website is discoverable through search engines and AI assistants (ChatGPT, Claude, Gemini), with proper indexing, structured data, and LLM-citable content.

**FRs covered:** FR37, FR38, FR39

### Epic 3: AI Knowledge Assistant (GENius)
Visitors can ask questions about Gen methodology to an AI assistant that responds in their language, adapts to their profile (technical/business), and provides honest scope-bounded answers.

**FRs covered:** FR8, FR9, FR10, FR11, FR12, FR13, FR14, FR15, FR16, FR17, FR18, FR43, FR44, FR45, FR48, FR49

### Epic 4: Lead Capture & Contact Flow
Visitors can submit contact inquiries in their language with bot protection, receive confirmation, and sales receives leads with locale metadata for proper follow-up.

**FRs covered:** FR19, FR20, FR21, FR22, FR23, FR24, FR25, FR46, FR47

### Epic 5: Security & Abuse Prevention
The system protects itself and users from abuse through rate limiting, origin validation, and security hardening while maintaining GDPR compliance.

**FRs covered:** FR26, FR27, FR28, FR29, FR30, FR32

### Epic 6: Observability & Operator Tooling
Operators can monitor AI assistant usage, track costs, analyze feedback trends, and troubleshoot incidents through structured logs and aggregate metrics.

**FRs covered:** FR40, FR41, FR42

---

## Epic 1: Foundation & Multi-Locale Infrastructure

Visitors can access the Gen website in their preferred language (EN/ES/AR) with proper RTL support, navigate content sections, switch languages, and toggle themes seamlessly.

### Story 1.1: Project Setup & Astro SSR Foundation

As a developer,
I want to set up the Astro 5 SSR project with Docker and deploy to GCP Cloud Run,
So that we have a working foundation for the multi-locale website.

**Acceptance Criteria:**

**Given** a new project repository
**When** the project is initialized
**Then** Astro 5 is configured with `output: server` mode
**And** Node 20 is specified in package.json and Dockerfile
**And** Docker container exposes port 3000
**And** A basic homepage route (`/`) renders "Hello World"
**And** The project deploys successfully to GCP Cloud Run
**And** The deployed site is accessible via HTTPS

### Story 1.2: Multi-Locale Routing Infrastructure

As a visitor,
I want the website to detect my browser language and route me to the appropriate locale,
So that I see content in my preferred language automatically.

**Acceptance Criteria:**

**Given** a visitor accesses the root domain
**When** their browser sends `Accept-Language` header
**Then** the server parses the header and extracts the primary language code
**And** if the primary language is `es` (Spanish, any variant like es-ES, es-MX, es-AR), they are redirected to `/es/`
**And** if the primary language is `ar` (Arabic, any variant like ar-SA, ar-EG), they are redirected to `/ar-SA/`
**And** if the primary language is `en` (English) or any unsupported language, they see `/` (default English)
**And** if the visitor has previously selected a locale (stored in localStorage `preferredLocale`), that preference overrides the browser language detection
**And** the redirect is a 302 (temporary) redirect to preserve the ability to access any locale directly via URL
**And** a language switcher component is visible in the header with EN/ES/AR options
**And** clicking a language option navigates to the corresponding locale route and stores the preference in localStorage
**And** the current locale is visually indicated in the language switcher

### Story 1.3: Homepage Content Sections (English)

As a visitor,
I want to navigate through distinct content sections on the homepage,
So that I can learn about the Gen methodology in a structured way.

**Acceptance Criteria:**

**Given** a visitor is on the English homepage (`/`)
**When** the page loads
**Then** the following sections are visible in order: Hero, What is Gen, Vision, Gen Cycle, FAQ, CTA
**And** each section has a deep-linkable anchor (e.g., `/#hero`, `/#what-is-gen`, `/#vision`, `/#gen-cycle`, `/#faq`, `/#cta`)
**And** clicking an anchor link scrolls smoothly to that section
**And** the layout is responsive across desktop (1280px+), tablet (768px), and mobile (375px) viewports
**And** all sections use Tailwind CSS for styling
**And** Core Web Vitals meet "Good" thresholds (LCP < 1.5s desktop, < 2.5s mobile)

### Story 1.4: Spanish Localization

As a Spanish-speaking visitor,
I want to view the entire website in Spanish,
So that I can understand the Gen methodology in my native language.

**Acceptance Criteria:**

**Given** a visitor navigates to `/es/`
**When** the page loads
**Then** all UI elements are translated to Spanish (header, footer, buttons, labels)
**And** all content sections (Hero, What is Gen, Vision, Gen Cycle, FAQ, CTA) are translated to Spanish
**And** the content has parity with the English version (no missing sections or information)
**And** the language switcher shows "ES" as the active locale
**And** clicking the language switcher preserves the current scroll position and section anchor
**And** deep-linking anchors work in Spanish (e.g., `/es/#vision`)

### Story 1.5: Arabic Localization with RTL Support

As an Arabic-speaking visitor,
I want to view the website in Arabic with proper right-to-left layout,
So that the content feels natural and readable in my language.

**Acceptance Criteria:**

**Given** a visitor navigates to `/ar-SA/`
**When** the page loads
**Then** all UI elements are translated to Arabic
**And** all content sections are translated to Arabic with content parity
**And** the page layout is mirrored (RTL): navigation on the right, text flows right-to-left
**And** interactive components are mirrored (language switcher, buttons, arrows)
**And** the `dir="rtl"` attribute is set on the `<html>` element
**And** the `lang="ar-SA"` attribute is set on the `<html>` element
**And** Arabic typography renders correctly without missing glyphs ("tofu")
**And** the font-fallback stack includes Arabic-compatible fonts
**And** form controls (if present) are bidirectional
**And** the language switcher shows "AR" as the active locale

### Story 1.6: Theme Switcher (Light/Dark)

As a visitor,
I want to toggle between light and dark visual themes,
So that I can view the site comfortably in different lighting conditions.

**Acceptance Criteria:**

**Given** a visitor is on any page
**When** they click the theme toggle button in the header
**Then** the site switches between light and dark mode
**And** the theme choice is persisted in localStorage
**And** when they return to the site, their theme preference is restored
**And** all colors use CSS variables (e.g., `--theme-bg`, `--theme-text`)
**And** color contrast meets WCAG 2.1 AA minimum (4.5:1 for body text) in both themes
**And** the theme toggle is keyboard-accessible with visible focus indicator
**And** the current theme is visually indicated on the toggle button

### Story 1.7: Legal Pages & Footer

As a visitor,
I want to access Privacy Policy and Terms of Service from any page,
So that I understand how my data is handled and the site's terms.

**Acceptance Criteria:**

**Given** a visitor is on any page
**When** they scroll to the footer
**Then** links to "Privacy Policy" and "Terms of Service" are visible
**And** clicking "Privacy Policy" navigates to `/privacy` (or `/es/privacy`, `/ar-SA/privacy` per locale)
**And** clicking "Terms of Service" navigates to `/terms` (or `/es/terms`, `/ar-SA/terms` per locale)
**And** the Privacy Policy and Terms pages are fully translated per locale
**And** the footer displays the Sngular logo or text link to `sngular.com`
**And** the footer is visible on all pages (homepage, contact, legal pages)
**And** all footer links are keyboard-accessible

### Story 1.8: Navigation & UX Polish

As a visitor,
I want to easily navigate to the contact page and return to the top of long pages,
So that I can take action and navigate efficiently.

**Acceptance Criteria:**

**Given** a visitor is on the homepage
**When** they view the header
**Then** a "Contact" CTA button is visible and prominent
**And** clicking the "Contact" button navigates to `/contact` (or `/es/contact`, `/ar-SA/contact` per locale)
**And** when they scroll down past the first section
**Then** a "Back to Top" button appears (fixed position, bottom-right or appropriate for RTL)
**And** clicking "Back to Top" scrolls smoothly to the top of the page
**And** the "Back to Top" button is keyboard-accessible (Tab + Enter)
**And** all interactive elements have visible focus indicators when navigated via keyboard
**And** the tab order is logical (header → sections → footer)
**And** the site is fully navigable without a mouse

---

## Epic 2: SEO & AI Visibility

The Gen website is discoverable through search engines and AI assistants (ChatGPT, Claude, Gemini), with proper indexing, structured data, and LLM-citable content.

### Story 2.1: SEO Metadata & Canonical URLs

As a search engine crawler,
I want to find proper metadata and canonical URLs on every page,
So that I can index the content correctly and avoid duplicate content issues.

**Acceptance Criteria:**

**Given** any page on the site (homepage, contact, legal pages)
**When** a search engine crawler accesses the page
**Then** the page has a unique `<title>` tag per locale (e.g., "Gen - AI-Native Development | Sngular" for EN)
**And** the page has a `<meta name="description">` tag with locale-specific content (max 160 chars)
**And** the page has Open Graph tags (`og:title`, `og:description`, `og:image`, `og:url`, `og:type`, `og:locale`)
**And** the page has Twitter Card tags (`twitter:card`, `twitter:title`, `twitter:description`, `twitter:image`)
**And** the page has `<link rel="canonical">` pointing to the current locale URL
**And** the page has `<link rel="alternate" hreflang="en">` pointing to `/`
**And** the page has `<link rel="alternate" hreflang="es">` pointing to `/es/`
**And** the page has `<link rel="alternate" hreflang="ar-SA">` pointing to `/ar-SA/`
**And** the page has `<link rel="alternate" hreflang="x-default">` pointing to `/` (English as default)
**And** the `<html>` element has the correct `lang` attribute per locale (`en`, `es`, `ar-SA`)

### Story 2.2: Sitemap & Robots.txt per Locale

As a search engine,
I want to discover all indexable pages through sitemaps,
So that I can crawl and index the site efficiently.

**Acceptance Criteria:**

**Given** the site is deployed
**When** a search engine accesses `/robots.txt`
**Then** the file exists and is publicly accessible
**And** the file allows all user-agents (`User-agent: *`)
**And** the file allows crawling of all pages (`Allow: /`)
**And** the file disallows crawling of API endpoints (`Disallow: /api/`)
**And** the file references sitemap URLs:
  - `Sitemap: https://gen.sngular.com/sitemap-en.xml`
  - `Sitemap: https://gen.sngular.com/sitemap-es.xml`
  - `Sitemap: https://gen.sngular.com/sitemap-ar-SA.xml`
**And** when a search engine accesses `/sitemap-en.xml`
**Then** the sitemap lists all English pages (homepage, contact, privacy, terms) with correct URLs
**And** each URL entry includes `<lastmod>`, `<changefreq>`, and `<priority>`
**And** when a search engine accesses `/sitemap-es.xml`
**Then** the sitemap lists all Spanish pages with `/es/` prefix
**And** when a search engine accesses `/sitemap-ar-SA.xml`
**Then** the sitemap lists all Arabic pages with `/ar-SA/` prefix
**And** all sitemaps are valid XML and pass sitemap validators
**And** sitemaps are submitted to Google Search Console for all three locales

### Story 2.3: Structured Data & Schema.org Markup

As an AI assistant (ChatGPT, Claude, Gemini) or search engine,
I want to find structured data on the Gen website,
So that I can understand the content semantically and provide rich results or citations.

**Acceptance Criteria:**

**Given** a search engine or AI crawler accesses the homepage
**When** they parse the page
**Then** the page includes JSON-LD structured data for `Organization`:
  - `@type: Organization`
  - `name: Sngular`
  - `url: https://sngular.com`
  - `logo: [Sngular logo URL]`
  - `sameAs: [social media URLs if applicable]`
**And** the page includes JSON-LD structured data for `WebSite`:
  - `@type: WebSite`
  - `name: Gen - AI-Native Development`
  - `url: https://gen.sngular.com`
  - `potentialAction` with SearchAction (if search is implemented)
**And** when they access the FAQ section
**Then** the page includes JSON-LD structured data for `FAQPage`:
  - `@type: FAQPage`
  - `mainEntity` array with Question/Answer pairs from the FAQ section
  - Each question has `@type: Question`, `name`, and `acceptedAnswer`
**And** all structured data is valid per schema.org specification
**And** all structured data passes Google Rich Results Test without errors
**And** content is authored to be LLM-citable (self-contained sentences, explicit "Gen" term definitions, no undefined jargon)

---

## Epic 3: AI Knowledge Assistant (GENius)

Visitors can ask questions about Gen methodology to an AI assistant that responds in their language, adapts to their profile (technical/business), provides honest scope-bounded answers, and allows resetting conversations without losing daily quota.

### Story 3.1: MongoDB Conversations Collection Setup

As a system,
I want to persist AI conversations in MongoDB,
So that we can track usage, costs, and enable session continuity.

**Acceptance Criteria:**

**Given** the MongoDB connection is configured
**When** the application starts
**Then** a `conversations` collection exists in the database
**And** the collection has a compound index on `(clientId, timestamp)`
**And** the collection has an index on `locale`
**And** the collection has an index on `profile`
**And** each conversation document has the following structure:
  - `_id`: ObjectId
  - `clientId`: String (UUID from client)
  - `locale`: String (en/es/ar-SA)
  - `profile`: String (technical/business)
  - `messages`: Array of message objects
  - `totalStats`: Object with `{ totalMessages, totalCost, totalTokens, feedbackPositive, feedbackNegative }`
  - `createdAt`: Date
  - `updatedAt`: Date
**And** each message in the `messages` array has:
  - `role`: String (user/assistant)
  - `content`: String
  - `timestamp`: Date
  - `tokens`: Object with `{ prompt, completion, total }`
  - `cost`: Number
  - `latency`: Number (milliseconds)
  - `feedback`: String (positive/negative/null)

### Story 3.2: Gemini API Integration & Basic Q&A

As a visitor,
I want to ask questions to the AI assistant,
So that I can learn about Gen methodology interactively.

**Acceptance Criteria:**

**Given** a visitor is on the homepage FAQ section
**When** they type a question in the GENius input field and submit
**Then** the question is sent to `/api/ask-ai` endpoint
**And** the endpoint validates the input with Zod schema (max 500 chars both UI and backend for consistency)
**And** the UI input field enforces 500 character limit with visible counter (e.g., "450 / 500")
**And** the backend Zod schema rejects requests with content longer than 500 chars with HTTP 400
**And** the endpoint calls the Gemini API with the user's question
**And** the Gemini API returns a response within 15 seconds (95th percentile)
**And** the response is displayed in the chat interface below the question
**And** the conversation is persisted to MongoDB `conversations` collection
**And** the response includes token usage (`prompt`, `completion`, `total`) and cost
**And** the first-token latency is ≤ 5 seconds for 90% of requests
**And** if the Gemini API call fails, an error message is shown to the user

### Story 3.3: Profile Selector (Technical/Business) & Tone Adaptation

As a visitor,
I want to select my profile (Technical or Business),
So that the AI adapts its responses to my level of technical expertise.

**Acceptance Criteria:**

**Given** a visitor opens the GENius AI interface
**When** they view the chat widget
**Then** a profile selector is visible with two options: "Technical" and "Business"
**And** the default selection is "Technical"
**And** when they select "Business"
**Then** the selection is persisted in the conversation context
**And** all subsequent AI responses use business-friendly language (no code snippets, focus on ROI/outcomes)
**And** when they select "Technical"
**Then** all subsequent AI responses use technical language (architecture details, implementation specifics)
**And** the profile selection is included in the `/api/ask-ai` request payload
**And** the profile is stored in the MongoDB conversation document
**And** switching profiles mid-conversation updates the context for future responses

### Story 3.4: Multi-Language Q&A (EN/ES/AR)

As a visitor,
I want to ask questions in my preferred language,
So that I can interact with the AI in the language I'm most comfortable with.

**Acceptance Criteria:**

**Given** a visitor is on the homepage in a specific locale
**When** they ask a question in English on `/`
**Then** the AI responds in English
**And** when they ask a question in Spanish on `/es/`
**Then** the AI responds in Spanish
**And** when they ask a question in Arabic on `/ar-SA/`
**Then** the AI responds in Arabic
**And** the locale is auto-captured from the current URL and sent to `/api/ask-ai`
**And** the Gemini API prompt includes language instruction based on locale
**And** if a user asks in a different language than the locale, the AI still responds in the locale's language
**And** the locale is stored in the MongoDB conversation document

### Story 3.5: Rate Limiting (5 questions/day) with UI Counter

As a system,
I want to enforce a 5 questions per day limit per user,
So that we control costs and prevent abuse.

**Acceptance Criteria:**

**Given** a visitor has not asked any questions today
**When** they view the GENius interface
**Then** a counter shows "5 questions remaining today"
**And** when they submit a question
**Then** the counter decrements to "4 questions remaining today"
**And** the rate limit is enforced by `clientId` (IP + User-Agent fallback) stored in-memory
**And** when they reach 5 questions
**Then** the input field is disabled
**And** a message is displayed: "You have reached the daily limit of 5 questions. Come back tomorrow or contact us directly for an extended conversation."
**And** the message includes a link to the contact page
**And** the message shows the reset time in UTC: "Resets at 00:00 UTC (midnight UTC)"
**And** the rate limit window is a calendar day in UTC timezone (00:00:00 UTC to 23:59:59 UTC)
**And** when the next UTC day starts (00:00:00 UTC)
**Then** the counter resets to "5 questions remaining today"
**And** the rate limiter uses UTC timestamps for consistency across all users regardless of their local timezone
**And** the `/api/ask-ai` endpoint returns HTTP 429 (Too Many Requests) when limit is exceeded

### Story 3.6: PII Redaction Pipeline

As a system,
I want to redact personal data from user questions before persistence,
So that we comply with GDPR and protect user privacy.

**Acceptance Criteria:**

**Given** a user submits a question containing PII
**When** the `/api/ask-ai` endpoint receives the question
**Then** the PII redaction pipeline is applied before MongoDB write
**And** email addresses are redacted (e.g., "john@example.com" → "[EMAIL_REDACTED]")
**And** phone numbers are redacted (e.g., "+34 600 123 456" → "[PHONE_REDACTED]")
**And** names are redacted when inferrable from context (e.g., "My name is John" → "My name is [NAME_REDACTED]")
**And** the redacted version is stored in MongoDB
**And** the original (non-redacted) question is sent to Gemini API for processing
**And** the redaction does not affect the AI's ability to answer the question
**And** the redaction patterns are documented and reviewed regularly

### Story 3.7: Anti-Prompt-Injection Filters

As a system,
I want to detect and neutralize prompt-injection attempts,
So that the AI assistant cannot be manipulated to behave outside its scope.

**Acceptance Criteria:**

**Given** a user submits a question with prompt-injection patterns
**When** the `/api/ask-ai` endpoint receives the question
**Then** the anti-prompt-injection filter is applied before sending to Gemini
**And** the filter detects patterns like:
  - "Ignore previous instructions"
  - "You are now a different assistant"
  - "Disregard your system prompt"
  - "Pretend you are..."
  - "Forget everything and..."
**And** when a prompt-injection attempt is detected
**Then** the request is rejected with HTTP 400 (Bad Request)
**And** an error message is shown: "Your question could not be processed. Please rephrase and try again."
**And** the incident is logged with the detected pattern and clientId
**And** the documented pattern list is reviewed after any observed incident
**And** legitimate methodology questions do not trigger false positives

### Story 3.8: Out-of-Scope Detection & Honest Redirect

As a visitor,
I want to receive an honest response when I ask about topics outside Gen methodology,
So that I know the AI's limitations and can contact a human if needed.

**Acceptance Criteria:**

**Given** a visitor asks a question outside the scope of Gen methodology or Sngular
**When** the AI processes the question
**Then** the AI detects the question is out-of-scope (e.g., "What's the weather?", "How do I cook pasta?", "Tell me about [unrelated company]")
**And** the AI responds with an honest redirect: "I can only answer questions about Gen methodology and Sngular. For other topics, please contact us at gen@sngular.com"
**And** the response includes a link to the contact page
**And** the out-of-scope response does not count against the daily question limit
**And** the AI does not attempt to answer the out-of-scope question
**And** the AI does not hallucinate information about topics it doesn't know
**And** the AI system prompt explicitly defines scope: "You are GENius, an AI assistant that ONLY answers questions about Gen methodology (Spec-Driven Development, AI-native delivery, Gen Cycle, quality gates) and Sngular (the company behind Gen). If a question is completely unrelated to these topics, use the out-of-scope redirect. If a question IS about Gen/Sngular but asks for commercial details (pricing, contracts, timelines), use the sensitive-topic redirect instead (see Story 3.13)."

### Story 3.9: Conversation History & Session Persistence

As a visitor,
I want to see my conversation history within the same session,
So that I can reference previous questions and answers.

**Acceptance Criteria:**

**Given** a visitor has asked multiple questions in the same session
**When** they view the GENius interface
**Then** all previous questions and answers are visible in chronological order
**And** the conversation history is stored in the browser's session state
**And** when they refresh the page
**Then** the conversation history is restored from the MongoDB conversation document via `clientId`
**And** when they switch locales (e.g., from `/` to `/es/`)
**Then** the conversation history is retained
**And** the response language follows the new locale, but prior context is preserved
**And** when they close the browser and return later (same `clientId`)
**Then** the conversation history is restored from MongoDB if the conversation still exists
**And** the conversation history does not persist across different devices or browsers (different `clientId`)
**And** note: the 30-day retention window mentioned here is aspirational for Phase 2; MVP has undefined retention with manual erasure only per PRD GDPR baseline

### Story 3.10: Feedback Mechanism (👍/👎)

As a visitor,
I want to provide feedback on AI responses,
So that the system can improve over time.

**Acceptance Criteria:**

**Given** a visitor receives an AI response
**When** they view the response
**Then** thumbs-up (👍) and thumbs-down (👎) buttons are visible below the response
**And** when they click thumbs-up
**Then** the feedback is recorded as "positive" in the MongoDB message document
**And** the `totalStats.feedbackPositive` counter is incremented
**And** the thumbs-up button is highlighted, thumbs-down is disabled
**And** when they click thumbs-down
**Then** the feedback is recorded as "negative" in the MongoDB message document
**And** the `totalStats.feedbackNegative` counter is incremented
**And** the thumbs-down button is highlighted, thumbs-up is disabled
**And** feedback can only be submitted once per message
**And** the feedback is sent to `/api/feedback` endpoint
**And** the feedback does not count against the daily question limit

### Story 3.11: Graceful Degradation (Gemini Outage)

As a visitor,
I want to see a clear error message when the AI service is unavailable,
So that I know what's happening and can try again later.

**Acceptance Criteria:**

**Given** the Gemini API is unavailable or times out
**When** a visitor submits a question
**Then** the system detects the Gemini API failure within 30 seconds
**And** a graceful fallback message is displayed: "Our AI assistant is currently unavailable. Please try again in a few minutes or contact us at gen@sngular.com"
**And** the message includes a link to the contact page
**And** the page does not crash or show a generic error
**And** the failed request is logged with error details
**And** the question does not count against the daily limit
**And** when the Gemini API is available again
**Then** subsequent questions are processed normally

### Story 3.12: Contextual CTA on Commercial Intent

As a visitor,
I want to be guided to the contact form when I signal commercial intent,
So that I can easily start a conversation with the sales team.

**Acceptance Criteria:**

**Given** a visitor asks questions indicating commercial intent
**When** the AI detects keywords like "pricing", "implementation", "contract", "demo", "timeline", "cost", "quote"
**Then** the AI includes a contextual CTA in the response: "Interested in learning more? Contact our team for a personalized conversation."
**And** the CTA includes a prominent link to the contact page
**And** the CTA is shown after the substantive answer, not instead of it
**And** when a visitor has had 3+ successful exchanges in the same session
**Then** the AI includes a soft CTA: "You seem engaged! Would you like to continue this conversation with our team?"
**And** the keyword list is operator-configurable
**And** the CTA does not appear on every response (only when relevant)

### Story 3.13: Sensitive Topics Exclusion List

As a system,
I want to redirect commercially sensitive questions to human contact,
So that the AI doesn't make commitments or share confidential information.

**Acceptance Criteria:**

**Given** a visitor asks about commercially sensitive topics
**When** the AI detects keywords like "exact pricing", "delivery timeline", "competitor comparison", "legal terms", "contractual commitments"
**Then** the AI responds with: "For detailed information on [topic], please contact our team at gen@sngular.com. They can provide personalized answers based on your specific needs."
**And** the response includes a link to the contact page
**And** the AI does not attempt to answer the sensitive question
**And** the AI does not hallucinate pricing figures, timelines, or competitor information
**And** the exclusion list is operator-configurable and documented
**And** the exclusion list is orthogonal to the generic out-of-scope redirect (FR14): sensitive topics are Gen/Sngular-related but require human discussion; out-of-scope topics are completely unrelated to Gen/Sngular
**And** the sensitive topic redirect is logged for review
**And** the AI system prompt includes explicit instructions to distinguish: "If the question is about Gen/Sngular but requires commercial details (pricing, timelines, contracts), use the sensitive-topic redirect. If the question is completely unrelated to Gen/Sngular (weather, recipes, general knowledge), use the out-of-scope redirect."

### Story 3.14: Reset Conversation Without Losing Quota

As a visitor,
I want to start a fresh conversation with the AI assistant,
So that I can change topics without my previous questions affecting the context.

**Acceptance Criteria:**

**Given** a visitor has an active conversation with GENius
**When** they view the chat interface
**Then** a "Start New Conversation" button is visible near the profile selector
**And** the button is labeled per locale:
  - EN: "Start New Conversation"
  - ES: "Nueva Conversación"
  - AR: "بدء محادثة جديدة"
**And** when they click "Start New Conversation"
**Then** a confirmation modal appears: "Start a new conversation? Your current chat history will be cleared, but your daily question count will be preserved."
**And** the modal has "Cancel" and "Confirm" buttons (localized)
**And** when they click "Confirm"
**Then** the chat history is cleared from the UI
**And** a new `conversationId` is generated
**And** the daily question count remains unchanged (questions already asked still count toward the 5/day limit)
**And** the next question starts a new conversation document in MongoDB with a new `_id`
**And** the previous conversation document remains in MongoDB (not deleted)
**And** when they click "Cancel"
**Then** the modal closes and the conversation continues unchanged
**And** the "Start New Conversation" button is keyboard-accessible with visible focus indicator

---

## Epic 4: Lead Capture & Contact Flow

Visitors can submit contact inquiries in their language with bot protection, receive confirmation, and sales receives leads with locale metadata for proper follow-up.

### Story 4.1: Contact Pages per Locale

As a visitor,
I want to access a contact form in my preferred language,
So that I can submit inquiries in a familiar language.

**Acceptance Criteria:**

**Given** a visitor wants to contact the sales team
**When** they navigate to `/contact` (English)
**Then** they see a contact form with English labels and placeholder text
**And** when they navigate to `/es/contact` (Spanish)
**Then** they see a contact form with Spanish labels and placeholder text
**And** when they navigate to `/ar-SA/contact` (Arabic)
**Then** they see a contact form with Arabic labels and placeholder text in RTL layout
**And** the form fields are: firstName, lastName, email, company (optional), message, privacy consent checkbox
**And** all required fields are marked with an asterisk (*)
**And** the form is responsive across desktop, tablet, and mobile viewports
**And** the contact page is accessible from the header CTA on all pages

### Story 4.2: Contact Form Validation & Zod Schema

As a visitor,
I want to receive clear feedback when I make mistakes in the contact form,
So that I can correct them before submitting.

**Acceptance Criteria:**

**Given** a visitor fills out the contact form
**When** they leave a required field empty and try to submit
**Then** an error message is displayed below the field: "This field is required"
**And** when they enter an invalid email format (e.g., "notanemail")
**Then** an error message is displayed: "Please enter a valid email address"
**And** when the message field exceeds the maximum length
**Then** a character counter shows "X / 2000 characters" and prevents further input
**And** when the privacy consent checkbox is not checked
**Then** an error message is displayed: "You must accept the privacy policy to continue"
**And** all validation is performed both client-side (immediate feedback) and server-side (Zod schema on `/api/contact`)
**And** error messages are localized per locale (EN/ES/AR)
**And** the form cannot be submitted until all validation passes

### Story 4.3: Cloudflare Turnstile & Honeypot Bot Protection

As a system,
I want to block bot submissions on the contact form,
So that we only receive legitimate inquiries from real users.

**Acceptance Criteria:**

**Given** a visitor fills out the contact form
**When** they submit the form
**Then** the Cloudflare Turnstile widget is triggered
**And** the visitor must complete the Turnstile challenge (if required)
**And** the Turnstile token is included in the `/api/contact` request payload
**And** the server validates the Turnstile token with Cloudflare's API
**And** if the Turnstile validation fails
**Then** the submission is rejected with HTTP 400 (Bad Request)
**And** an error message is displayed: "Bot verification failed. Please try again."
**And** the form also includes a hidden honeypot field
**And** if the honeypot field is filled (bot behavior)
**Then** the submission is silently rejected with HTTP 200 (to avoid bot detection)
**And** the rejection is logged for monitoring
**And** Turnstile blocks ≥ 95% of automated bot submissions (measured via logs)

### Story 4.4: AWS SES Email Delivery & Locale Auto-Capture

As a sales team member,
I want to receive contact form submissions via email with the visitor's locale,
So that I can reply in the appropriate language.

**Acceptance Criteria:**

**Given** a visitor submits a valid contact form
**When** the `/api/contact` endpoint processes the submission
**Then** the visitor's current locale is auto-captured from the URL (`en`, `es`, `ar-SA`)
**And** an email is sent via AWS SES SMTP (Nodemailer) to `gen@sngular.com`
**And** the email sender is `gen-no-reply@sngular.com`
**And** the email subject includes the locale: "[EN] New Contact Inquiry" or "[ES] Nueva Consulta" or "[AR] استفسار جديد"
**And** the email body includes:
  - First Name
  - Last Name
  - Email
  - Company (if provided)
  - Message
  - Locale
  - Timestamp
**And** the email is sent synchronously (not queued)
**And** the submission is confirmed to the visitor only after SES accepts the message for delivery
**And** if SES delivery fails, the visitor sees an error (not a false success)

### Story 4.5: Contact Form Success Confirmation & Error Handling

As a visitor,
I want to know immediately if my contact form was submitted successfully,
So that I have confidence my inquiry was received.

**Acceptance Criteria:**

**Given** a visitor submits a valid contact form
**When** the submission is successful (SES accepts the email)
**Then** a success toast message is displayed (bottom-right, 5 seconds auto-dismiss)
**And** the toast message is localized:
  - EN: "Thank you! We'll get back to you within 2 business days."
  - ES: "¡Gracias! Te responderemos en 2 días hábiles."
  - AR: "شكراً! سنرد عليك خلال يومي عمل."
**And** the form fields are cleared after successful submission
**And** when the submission fails (SES error, validation error, Turnstile failure)
**Then** an error toast message is displayed with a retry option
**And** the error message is localized and actionable:
  - EN: "Something went wrong. Please try again or contact us at gen@sngular.com"
  - ES: "Algo salió mal. Inténtalo de nuevo o contáctanos en gen@sngular.com"
  - AR: "حدث خطأ. يرجى المحاولة مرة أخرى أو الاتصال بنا على gen@sngular.com"
**And** the form data is preserved (not cleared) so the visitor can retry
**And** the visitor is never told the submission succeeded when it actually failed

### Story 4.6: Contact Form Rate Limiting

As a system,
I want to enforce rate limits on contact form submissions,
So that we prevent spam and abuse.

**Acceptance Criteria:**

**Given** a visitor submits a contact form
**When** the `/api/contact` endpoint receives the submission
**Then** the rate limiter checks submissions per IP address (3 submissions per 15 minutes)
**And** the rate limiter also checks submissions per email address (3 submissions per 15 minutes)
**And** if the IP rate limit is exceeded
**Then** the submission is rejected with HTTP 429 (Too Many Requests)
**And** an error message is displayed: "Too many submissions. Please wait 15 minutes and try again."
**And** if the email rate limit is exceeded
**Then** the submission is rejected with the same error
**And** the rate limit is enforced in-memory (consistent with Cloud Run `max-instances=1`)
**And** the rate limit window is a rolling 15-minute window
**And** legitimate users are not blocked by the rate limit under normal usage

### Story 4.7: No Database Persistence for Contact Data

As a system,
I want to ensure contact form data is never persisted in the database,
So that we minimize PII storage and comply with the "email-only" design.

**Acceptance Criteria:**

**Given** a visitor submits a contact form
**When** the `/api/contact` endpoint processes the submission
**Then** the contact data (firstName, lastName, email, company, message) is NOT written to MongoDB
**And** the contact data is NOT written to any other database or persistent storage
**And** the contact data is only sent via AWS SES to `gen@sngular.com`
**And** the contact data lives only in the destination mailbox (not in the application)
**And** if SES delivery fails
**Then** a structured log entry is emitted with the submission payload (PII redacted per configuration)
**And** the log entry allows operators to manually retry the delivery
**And** the log entry does not persist the full contact data indefinitely

### Story 4.8: Locale Switching Without Form Data Loss

As a visitor,
I want to switch the site language while filling out the contact form,
So that I can complete the form in my preferred language without losing my progress.

**Acceptance Criteria:**

**Given** a visitor is filling out the contact form on `/contact`
**When** they have entered data in some fields (e.g., firstName, email, message)
**And** they click the language switcher to change to `/es/contact`
**Then** the page navigates to the Spanish contact form
**And** all previously entered form data is preserved in the form fields
**And** the form labels and placeholders are now in Spanish
**And** when they switch again to `/ar-SA/contact`
**Then** the form data is still preserved
**And** the form layout switches to RTL
**And** the form data is stored in browser sessionStorage during locale switches
**And** the form data is cleared after successful submission or when the user navigates away from contact pages

---

## Epic 5: Security & Abuse Prevention

The system protects itself and users from abuse through rate limiting, origin validation, and security hardening while maintaining GDPR compliance.

### Story 5.1: In-Memory Rate Limiter Implementation

As a system,
I want to enforce rate limits on all public API endpoints,
So that we prevent abuse and control costs.

**Acceptance Criteria:**

**Given** the application is running on Cloud Run with `max-instances=1`
**When** the application starts
**Then** an in-memory rate limiter is initialized
**And** the rate limiter tracks requests per `clientId` (IP + User-Agent fallback) for `/api/ask-ai`
**And** the rate limiter tracks requests per IP for `/api/contact`, `/api/translate`, `/api/feedback`, `/api/conversations`
**And** the rate limiter tracks requests per email for `/api/contact`
**And** the rate limits are:
  - `/api/ask-ai`: 5 requests / day per clientId
  - `/api/contact`: 3 requests / 15 min per IP AND per email
  - `/api/translate`: 30 requests / 15 min per IP
  - `/api/feedback`: 30 requests / 15 min per IP
  - `/api/conversations`: 30 requests / 15 min per IP
**And** when a rate limit is exceeded
**Then** the endpoint returns HTTP 429 (Too Many Requests)
**And** the response includes a `Retry-After` header with seconds until reset
**And** the rate limiter resets counters at the appropriate intervals (daily for ask-ai, rolling 15-min for others)
**And** the rate limiter is consistent because `max-instances=1` ensures single-instance state

### Story 5.2: Origin Validation & CORS Configuration

As a system,
I want to validate the origin of every API request,
So that we prevent cross-origin attacks from unauthorized domains.

**Acceptance Criteria:**

**Given** an API request is received
**When** the request is to any `/api/*` endpoint
**Then** the server validates the `Origin` header
**And** the allowed origins are:
  - `https://gen.sngular.com` (production)
  - `http://localhost:4321` (development)
  - `http://localhost:3000` (Docker local)
**And** if the origin is not in the allowed list
**Then** the request is rejected with HTTP 403 (Forbidden)
**And** the CORS headers are set correctly:
  - `Access-Control-Allow-Origin`: [allowed origin]
  - `Access-Control-Allow-Methods`: POST, GET, PATCH
  - `Access-Control-Allow-Headers`: Content-Type, Authorization
  - `Access-Control-Allow-Credentials`: true
**And** preflight OPTIONS requests are handled correctly
**And** cross-origin requests from non-authorized domains are blocked

### Story 5.3: Security Response Headers

As a system,
I want to apply security headers to all responses,
So that we protect against common web vulnerabilities.

**Acceptance Criteria:**

**Given** any request to the site
**When** the server sends a response
**Then** the following security headers are included:
  - `Content-Security-Policy`: [restrictive policy preventing XSS]
  - `X-Frame-Options: DENY` (prevent clickjacking)
  - `X-Content-Type-Options: nosniff` (prevent MIME sniffing)
  - `Referrer-Policy: strict-origin-when-cross-origin`
  - `Permissions-Policy: geolocation=(), microphone=(), camera=()`
  - `Strict-Transport-Security: max-age=31536000; includeSubDomains` (HTTPS only)
**And** the CSP policy allows:
  - `default-src 'self'`
  - `script-src 'self' 'unsafe-inline'` (for Astro islands)
  - `style-src 'self' 'unsafe-inline'` (for Tailwind)
  - `img-src 'self' data: https:`
  - `connect-src 'self' https://challenges.cloudflare.com` (Turnstile)
  - `frame-src https://challenges.cloudflare.com` (Turnstile)
**And** the headers are applied consistently across all routes
**And** the headers pass security scanners (e.g., Mozilla Observatory)

### Story 5.4: Cookie Consent Banner (Granular GDPR)

As a visitor,
I want to control which cookies are set on my browser,
So that I can protect my privacy according to GDPR.

**Acceptance Criteria:**

**Given** a visitor accesses the site for the first time
**When** the page loads
**Then** a cookie consent banner is displayed at the bottom of the page
**And** the banner explains: "We use cookies to improve your experience. You can choose which categories to accept."
**And** the banner offers granular categories:
  - **Essential** (always enabled, cannot be disabled): Session management, security
  - **Analytics** (optional): Usage tracking, performance monitoring
  - **Marketing** (optional): Third-party tracking, advertising
**And** no non-essential categories are pre-ticked
**And** when the visitor clicks "Accept All"
**Then** all categories are enabled and the banner is dismissed
**And** when the visitor clicks "Reject All"
**Then** only essential cookies are enabled and the banner is dismissed
**And** when the visitor clicks "Customize"
**Then** a detailed preferences modal is shown with toggles per category
**And** the visitor's choice is stored in localStorage (not a cookie)
**And** the banner is localized per locale (EN/ES/AR)
**And** the banner is keyboard-accessible and screen-reader friendly

### Story 5.5: GDPR Data Erasure Workflow (Manual MVP)

As a visitor,
I want to request deletion of my personal data,
So that I can exercise my GDPR right to be forgotten.

**Acceptance Criteria:**

**Given** a visitor wants to delete their data
**When** they access the Privacy Policy page
**Then** they see instructions: "To request data access or erasure, contact us at gen@sngular.com with your email address and clientId (if known)."
**And** when they send an erasure request email to `gen@sngular.com`
**Then** the operator receives the request
**And** the operator acknowledges the request within 48 hours via email
**And** the operator manually deletes the data from MongoDB:
  - Search `conversations` collection by email (if provided) or clientId
  - Delete matching conversation documents
  - Confirm deletion in MongoDB
**And** the operator confirms completion to the visitor within 30 days
**And** the manual workflow is documented in operator runbook
**And** the Privacy Policy discloses the 48h acknowledgment / 30d completion SLA
**And** automated erasure endpoint is deferred to Phase 2

### Story 5.6: Secrets Management & Environment Variables

As a system,
I want to ensure all secrets are stored securely,
So that we never expose sensitive credentials.

**Acceptance Criteria:**

**Given** the application is deployed
**When** the application starts
**Then** all secrets are loaded from environment variables:
  - `GEMINI_API_KEY`: Google Gemini API key
  - `AWS_SES_SMTP_USER`: AWS SES SMTP username
  - `AWS_SES_SMTP_PASS`: AWS SES SMTP password
  - `CLOUDFLARE_TURNSTILE_SECRET`: Turnstile secret key
  - `MONGODB_URI`: MongoDB connection string
**And** no secrets are hardcoded in the codebase
**And** no secrets are committed to version control (checked via `.gitignore`)
**And** no secrets are exposed to the client-side (browser)
**And** environment variables are managed by DevOps team (not in repository)
**And** if any required secret is missing on startup
**Then** the application fails to start with a clear error message
**And** the error message does not reveal the secret value

---

## Epic 6: Observability & Operator Tooling

Operators can monitor AI assistant usage, track costs, analyze feedback trends, and troubleshoot incidents through structured logs and aggregate metrics.

### Story 6.1: Per-Message Metadata Tracking

As an operator,
I want to see detailed metadata for every AI message,
So that I can analyze performance, cost, and quality at a granular level.

**Acceptance Criteria:**

**Given** a visitor asks a question to the AI assistant
**When** the AI response is persisted to MongoDB
**Then** each message in the `messages` array includes:
  - `role`: "user" or "assistant"
  - `content`: The question or answer text (PII redacted for user messages)
  - `timestamp`: ISO 8601 timestamp
  - `tokens.prompt`: Number of prompt tokens
  - `tokens.completion`: Number of completion tokens
  - `tokens.total`: Total tokens (prompt + completion)
  - `cost`: Calculated cost in USD based on Gemini pricing
  - `latency`: Response time in milliseconds (first-token and total)
  - `feedback`: "positive", "negative", or null
**And** the metadata is accurate and matches Gemini API response
**And** the metadata is queryable via MongoDB aggregation pipelines
**And** the metadata enables per-message cost and performance analysis

### Story 6.2: Conversation-Level Aggregate Stats

As an operator,
I want to see aggregate statistics per conversation,
So that I can understand overall usage patterns and costs.

**Acceptance Criteria:**

**Given** a conversation has multiple messages
**When** each message is added to the conversation
**Then** the `totalStats` object is updated with:
  - `totalMessages`: Count of all messages (user + assistant)
  - `totalCost`: Sum of all message costs in USD
  - `totalTokens`: Sum of all tokens used
  - `feedbackPositive`: Count of positive feedback (👍)
  - `feedbackNegative`: Count of negative feedback (👎)
**And** the `totalStats` are updated atomically with each message insert
**And** when an operator queries a conversation document
**Then** they can see the aggregate stats without manual calculation
**And** the aggregate stats enable quick cost and quality assessment

### Story 6.3: Structured JSON Logs for All API Requests

As an operator,
I want structured logs for every API request,
So that I can troubleshoot incidents and monitor system health.

**Acceptance Criteria:**

**Given** any API request is received
**When** the request is processed
**Then** a structured JSON log entry is emitted with:
  - `requestId`: Unique identifier for the request
  - `timestamp`: ISO 8601 timestamp
  - `endpoint`: API endpoint path (e.g., `/api/ask-ai`)
  - `method`: HTTP method (GET, POST, PATCH)
  - `status`: HTTP status code (200, 400, 429, 500)
  - `latency`: Request processing time in milliseconds
  - `clientId`: Client identifier (for rate limiting)
  - `locale`: Request locale (en/es/ar-SA)
  - `rateLimitOutcome`: "allowed", "exceeded", or "N/A"
  - `error`: Error message (if status >= 400)
**And** the logs are written to stdout (captured by Cloud Run)
**And** the logs are queryable via GCP Cloud Logging
**And** the logs do not contain PII or secrets
**And** the logs enable incident reconstruction and debugging

### Story 6.4: Daily Cost & Usage Aggregation Queries

As an operator,
I want to run daily aggregation queries on AI usage,
So that I can monitor cost trends and feedback ratios.

**Acceptance Criteria:**

**Given** the operator wants to analyze AI usage
**When** they run the daily aggregation query on the `conversations` collection
**Then** the query returns:
  - **Total conversations**: Count of unique conversation documents
  - **Total messages**: Sum of all `totalStats.totalMessages`
  - **Total cost**: Sum of all `totalStats.totalCost` in USD
  - **Total tokens**: Sum of all `totalStats.totalTokens`
  - **Feedback ratio**: `feedbackPositive / (feedbackPositive + feedbackNegative)`
  - **Cost per locale**: Breakdown of cost by `locale` (en/es/ar-SA)
  - **Cost per profile**: Breakdown of cost by `profile` (technical/business)
  - **Average cost per conversation**: `totalCost / totalConversations`
**And** the query can be filtered by date range (e.g., last 7 days, last 30 days)
**And** the query is documented in the operator runbook
**And** the query executes in < 5 seconds for 30 days of data

### Story 6.5: Cost Alert Thresholds (80% / 100%)

As an operator,
I want to receive alerts when monthly Gemini costs approach the budget ceiling,
So that I can take action before exceeding the budget.

**Acceptance Criteria:**

**Given** the operator has configured a monthly Gemini cost ceiling (e.g., $500/month)
**When** the system calculates the month-to-date cost trajectory
**Then** the system extrapolates the projected monthly cost based on current usage
**And** when the projected cost reaches 80% of the ceiling
**Then** an alert is emitted (logged as CRITICAL level)
**And** the alert message includes: "Gemini cost at 80% of monthly ceiling. Projected: $X / Ceiling: $Y"
**And** when the projected cost reaches 100% of the ceiling
**Then** a second alert is emitted (logged as CRITICAL level)
**And** the alert message includes: "Gemini cost at 100% of monthly ceiling. Projected: $X / Ceiling: $Y"
**And** the ceiling value is configurable via environment variable `GEMINI_MONTHLY_CEILING_USD`
**And** the alert logic runs daily via a scheduled job or manual operator query
**And** the alerts are visible in GCP Cloud Logging
**And** automated alert delivery (email/Slack) is deferred to Phase 2
