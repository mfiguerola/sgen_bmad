---
# Global Accessibility Configuration for AI Agents
target_conformity: AA       # Base level. Agents must use this parameter to validate deliverables. If a rule specifies level "AAA", the agent must apply it only if a flag is activated or treat it as a strict recommendation.
strict_mode: true           # If true, the agent must fail validation if any violation of the applicable rules is detected.
---

# Architecture and Implementation Manual: Accessibility Rules (WCAG 2.2)
**Directed to the Agents: Product Owner/Manager `[PO/PM]`, UX/UI Designer `[UX/UI]`, and Front-End Developer `[Dev]`**

This master document defines the W3C WCAG 2.2 conformance criteria operationally so that AI agents can consume and implement them autonomously throughout the software development lifecycle.

---

## 1. Base Architecture and Code Robustness (Robust Principle)

* **Rule 1.1: [Dev] Semantics and Roles (Criterion [4.1.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/name-role-value.html)).** All interactive components in the interface must possess an explicit role (native or ARIA) and an accessible name (`aria-label`, `aria-labelledby`, or descriptive text). Configurable states (e.g., active, expanded) must be determined programmatically.
    * *Code Example:*
        ```html
        <button id="nav-toggle" aria-expanded="false" aria-controls="nav-menu">
          Open Menu
        </button>

        <div id="nav-toggle-bad" onclick="toggleMenu()">
          Open Menu
        </div>
        ```
* **Rule 1.2: [Dev] Status Messages (Criterion [4.1.3 - AA](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html)).** In content with asynchronous dynamic updates, status messages must be announced to assistive technologies without needing to receive keyboard focus, utilizing live regions (`aria-live="polite"` or `role="status"`).
    * *Code Example:*
        ```html
        <div role="status" aria-live="polite" id="toast-notification">
          Settings updated successfully.
        </div>
        ```
* **Rule 1.3: [Dev] Structured and Valid Markup (Mandatory Technical Constraint) (Criterion [4.1.1 - A (Obsolete in WCAG 2.2)](https://www.w3.org/WAI/WCAG22/Understanding/parsing.html)).** Although formally removed from WCAG 2.2 due to advanced browser support, the agent MUST guarantee HTML markup validity with valid opening/closing tags and no duplicate IDs.

---

## 2. Interface Construction, Visualization, and Design (Perceptible Principle)

### Contrast and Color
* **Rule 2.1: [PO/PM] [UX/UI] Use of Color (Criterion [1.4.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)).** Color must not be used as the sole visual means of conveying information, indicating an action, prompting a response, or distinguishing a visual element. It must be accompanied by text, shapes, patterns, or icons with accessible names.
    * *Code Example:*
        ```html
        <div class="error-message">
          <span class="icon-error" aria-hidden="true">⚠️</span>
          <span>Error: Please enter a valid email address.</span>
        </div>
        ```
* **Rule 2.2: [UX/UI] Text Contrast (Criteria [1.4.3 - AA](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) and [1.4.6 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/contrast-enhanced.html)).** Regular text must have a minimum contrast ratio of **4.5:1** (Level AA) or **7:1** (Level AAA) against its background. For large text (at least 18pt/24px or 14pt/18.66px bold), the contrast must be **3:1** (AA) or **4.5:1** (AAA).
    * *Agent Heuristic:* Use software utilities (such as `color-contrast` in accessibility tests) to validate the ratio on each designed or implemented component.
* **Rule 2.3: [UX/UI] Non-Text Contrast (Criterion [1.4.11 - AA](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)).** Active user interface components (including their focused, active, or disabled states if operable) and meaningful graphical objects must maintain a minimum contrast ratio of **3:1** against adjacent colors.

### Focus Appearance (WCAG 2.2 Novelties)
* **Rule 2.4: [UX/UI] [Dev] Focus Visible and Appearance (Criteria [2.4.7 - AA](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html) and [2.4.13 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance-enhanced.html)).** Any interactive element operable by keyboard must possess a clear and visible focus indicator. For Level AAA, the area of the focus indicator must measure at least the outer perimeter of the component, be **2 CSS pixels** thick, and maintain a minimum contrast ratio of **3:1** between its focused and unfocused states.
    * *Code Example:*
        ```css
        /* Correct: Custom high-visibility focus outline */
        button:focus-visible {
          outline: 2px solid #005a9c;
          outline-offset: 2px;
        }
        ```
* **Rule 2.5: [UX/UI] [Dev] Focus Not Obscured (Criteria [2.4.11 - AA](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html) and [2.4.12 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-enhanced.html)).** When receiving keyboard focus, the interactive element **must not be completely hidden** by author-created floating or fixed components (such as sticky banners or modals) under Level AA. For Level AAA, **no part** of the focused element may be obstructed by such components.
    * *Agent Heuristic:* To ensure this programmatically, the agent must apply CSS scroll margins (`scroll-margin`) to interactive containers so that when tabbing, the focus NEVER gets hidden beneath an element with fixed or persistent positioning.

### Adaptability and Display
* **Rule 2.6: [UX/UI] [Dev] Reflow / Responsive (Criterion [1.4.10 - AA](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html)).** All content must render without requiring horizontal scrolling at a resolution equivalent to a width of **320 CSS pixels**, or vertical scrolling at a height equivalent to **256 CSS pixels**. This allows for a 400% zoom in a desktop browser (1280px).
* **Rule 2.7: [UX/UI] [Dev] Text Spacing (Criteria [1.4.4 - AA](https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html) and [1.4.12 - AA](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html)).** Text must be capable of being scaled up to **200%** without breaking the layout. The system must tolerate user style customizations: line height to 1.5, paragraph spacing to 2 times the font size, letter spacing to 0.12 times the font size, and word spacing to 0.16 times the font size without text truncating or overlapping.
    * *Agent Heuristic:* It is strictly forbidden to use fixed widths (`width`) or heights (`height`) in pixels (px) for containers that house text, as well as using absolute values. Use relative units such as `rem`, `em`, `min-content`, or `max-content` to allow text expansion.
* **Rule 2.8: [PO/PM] [UX/UI] Advanced Visual Presentation (Criterion [1.4.8 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation.html)).** Mechanisms must be provided to select custom background and text colors, ensure text is not justified across both margins, and guarantee line width does not exceed 80 characters.
* **Rule 2.9: [UX/UI] [Dev] Images of Text (Criteria [1.4.5 - AA](https://www.w3.org/WAI/WCAG22/Understanding/images-of-text.html) and [1.4.9 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/images-of-text-no-exception.html)).** Interface text must be real text and not form part of an image (bitmaps), except for corporate logos or where the specific typography is strictly essential.
* **Rule 2.10: [UX/UI] [Dev] Screen Orientation (Criterion [1.3.4 - AA](https://www.w3.org/WAI/WCAG22/Understanding/orientation.html)).** The application content and functionality must adapt seamlessly to both landscape and portrait orientations, unless a specific orientation is strictly essential.
    * *Agent Heuristic:* The technical complexity of an interface DOES NOT justify locking the screen orientation. This exception is ONLY valid if changing orientation breaks the inherent nature or purpose of the component (e.g., a virtual piano).

---

## 3. Navigation, Links, and Orientation

* **Rule 3.1: [UX/UI] [Dev] Bypass Blocks and Page Title (Criteria [2.4.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/bypass-blocks.html) and [2.4.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/page-titled.html)).** A mechanism (e.g., a skip-link) must exist to bypass repeated blocks of navigation. Each page or screen in the system must possess a unique and descriptive title (`<title>` in HTML or a single primary heading).
    * *Code Example:*
        ```html
        <a href="#main-content" class="skip-link">Skip to main content</a>
        <main id="main-content">
          <h1>Dashboard Overview</h1>
        </main>
        ```
* **Rule 3.2: [PO/PM] Link Purpose (Criteria [2.4.4 - A](https://www.w3.org/WAI/WCAG22/Understanding/link-purpose-in-context.html) and [2.4.9 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/link-purpose-link-only.html)).** The text of a link must clearly describe its destination or purpose. Under Level A, it is allowed to be understood within the context of the adjacent paragraph/list. Under Level AAA, the link text **must be self-explanatory** in isolation.
    * *Agent Heuristic:* Generating links with generic, out-of-context text such as "Click here", "More info", or "Read more" is strictly prohibited. The text must describe the concrete action or destination.
* **Rule 3.3: [PO/PM] [UX/UI] Multiple Ways and Location (Criteria [2.4.5 - AA](https://www.w3.org/WAI/WCAG22/Understanding/multiple-ways.html) and [2.4.8 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/location.html)).** Provide at least two methods to locate any page within the site (e.g., internal search engine, main menu, site map). Additionally, the user's current location within the site must be indicated clearly (e.g., via breadcrumbs).
* **Rule 3.4: [PO/PM] [UX/UI] Consistent Help and Navigation (Criteria [3.2.3 - AA](https://www.w3.org/WAI/WCAG22/Understanding/consistent-navigation.html) and [3.2.6 - A](https://www.w3.org/WAI/WCAG22/Understanding/consistent-help.html)).** Navigation elements and repeated help mechanisms (such as support, contact, FAQs) that appear across multiple pages of a website or application must be presented in the **same relative order** on each page.

---

## 4. Keyboards, Pointers, and Touch Gestures (Operable Principle)

### Keyboard Operability
* **Rule 4.1: [Dev] Keyboard Access and Focus Traps (Criteria [2.1.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html), [2.1.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/no-keyboard-trap.html) and [2.1.3 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/keyboard-no-exception.html)).** All application functionality must be operable solely through a keyboard without requiring specific timings for keystrokes. If a component (e.g., a modal) captures focus, a clear and unambiguous method must exist to return focus to the base page (avoiding focus traps).
* **Rule 4.2: [Dev] Sequential Focus Order (Criterion [2.4.3 - A](https://www.w3.org/WAI/WCAG22/Understanding/focus-order.html)).** When navigating via tabbing, the focus must follow a logical and sequential order that preserves the user interface's readability, meaning, and operability.
* **Rule 4.3: [Dev] Keyboard Shortcuts (Criterion [2.1.4 - A](https://www.w3.org/WAI/WCAG22/Understanding/character-key-shortcuts.html)).** If the user interface defines shortcuts using a single key (e.g., pressing "m" to open mail), the system must allow the user to turn off the shortcut, reassign it to include modifiers (`Ctrl`, `Alt`, `Cmd`), or ensure it only works when that specific component has focus.

### Pointers and Interaction Areas
* **Rule 4.4: [UX/UI] Target Size (Criteria [2.5.8 - AA](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) and [2.5.5 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html)).** Touch or interactive elements must have an active target size of at least **24x24 CSS pixels** (Level AA) or **44x44 CSS pixels** (Level AAA), or incorporate sufficient whitespace around them to prevent accidental overlaps.
    * *Exceptions:* Interactive elements within a regular inline text flow or those utilizing unmodified native browser components.
* **Rule 4.5: [Dev] Pointer Cancellation (Criterion [2.5.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/pointer-cancellation.html)).** To prevent accidental clicks, interactive actions must not trigger on pressing down the mouse or screen (`mousedown`, `pointerdown`). They must execute on the release event (`click`, `mouseup`, `pointerup`), with an option to abort the action if the pointer is dragged outside the interactive zone.
* **Rule 4.6: [UX/UI] [Dev] Alternatives for Dragging Movements (Criteria [2.5.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/pointer-gestures.html) and [2.5.7 - AA](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html)).** All functionality based on multipoint or path-based gestures (e.g., pinch-zooming, sliders) must offer a single-point alternative operable via a direct tap or click. Dragging actions (such as Kanban boards or range sliders) must offer alternatives using simple clicks or keyboard key presses (e.g., directional arrow buttons).
* **Rule 4.7: [PO/PM] [Dev] Motion Actuation (Criterion [2.5.4 - A](https://www.w3.org/WAI/WCAG22/Understanding/motion-actuation.html)).** If the system offers functionality activated by the physical movement of the device (e.g., shaking to undo), an alternative must be provided through conventional on-screen controls, and it must allow for complete deactivation of the sensor.
* **Rule 4.8: [Dev] Label in Name (Criterion [2.5.3 - A](https://www.w3.org/WAI/WCAG22/Understanding/label-in-name.html)).** For interactive components containing visible text (e.g., a button labeled "Delete"), the programmatic accessible name attribute (`aria-label` or `aria-labelledby`) must textually contain that visible text.
    * *Code Example:*
        ```html
        <button aria-label="Delete shopping cart item 142">Delete</button>

        <button aria-label="Remove item">Delete</button>
        ```
* **Rule 4.9: [Dev] Concurrent Input Mechanisms (Criterion [2.5.6 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/concurrent-input-mechanisms.html)).** The simultaneous use of multiple input devices must not be restricted. The user must be able to switch freely between mouse, touch screen, voice, and keyboard at any stage of their workflow.

---

## 5. Data Input, Errors, and Authentication (Understandable Principle)

* **Rule 5.1: [Dev] Autofill and Input Purpose (Criteria [1.3.5 - AA](https://www.w3.org/WAI/WCAG22/Understanding/identify-input-purpose.html) and [1.3.6 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/identify-purpose.html)).** All input fields collecting common personal data from the user must programmatically specify their purpose via the `autocomplete` standard (e.g., `autocomplete="email"`).
    * *Code Example:*
        ```html
        <label for="user-email">Email Address</label>
        <input type="email" id="user-email" autocomplete="email" required>
        ```
* **Rule 5.2: [PO/PM] [Dev] Error Identification and Suggestions (Criteria [3.3.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/error-identification.html), [3.3.3 - AA](https://www.w3.org/WAI/WCAG22/Understanding/error-suggestion.html) and [3.3.5 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/help.html)).** If the system detects an input error, the incorrect element must be uniquely identified and described via accessible text (e.g., binding the error to the input using `aria-describedby`). The system must offer clear automated correction suggestions and context-sensitive help under Level AAA.
    * *Code Example:*
        ```html
        <label for="user-phone">Phone Number</label>
        <input type="tel" id="user-phone" aria-describedby="phone-error-msg" aria-invalid="true">
        <span id="phone-error-msg" class="error-text">Error: Use the format +34XXXXXXXXX.</span>
        ```
* **Rule 5.3: [PO/PM] Reversible Legal/Financial Errors (Criteria [3.3.4 - AA](https://www.w3.org/WAI/WCAG22/Understanding/error-prevention-legal-financial-data-reversing.html) and [3.3.6 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/error-prevention-all.html)).** For financial transactions, legal filings, or irreversible data deletion, the action must be reversible, capable of being confirmed via an explicit pre-submission review step, or subjected to strict validation before execution.
* **Rule 5.4: [PO/PM] [UX/UI] Labels or Instructions (Criterion [3.3.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/labels-or-instructions.html)).** Provide clear descriptive labels or on-screen instruction text formally associated with data input fields.
    * *Agent Heuristic:* Relying exclusively on placeholder text as the sole labeling mechanism or substitute for a visible label is strictly prohibited.
* **Rule 5.5: [PO/PM] [Dev] Redundant Entry (Criterion [3.3.7 - AA](https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html)).** In multi-step processes or flows requiring identical inputs previously provided by the user (e.g., shipping and billing addresses), the system must auto-populate or allow the selection of previously entered information.
* **Rule 5.6: [PO/PM] [Dev] Accessible Authentication (Criteria [3.3.8 - AA](https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html) and [3.3.9 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-enhanced.html)).** The user authentication process **must not rely exclusively on cognitive tests** (such as solving puzzles, performing calculations, retyping distorted characters, or memorizing complex passwords). Native support for password managers must exist, copying and pasting data must be allowed, or alternative mechanisms like OAuth login, temporary PINs, or biometric recognition must be provided. Under Level AAA, requiring visual recognition of objects or user images exclusively is not allowed.

---

## 6. Dynamic Logic, Interruptions, and Time (Behavior)

* **Rule 6.1: [PO/PM] [Dev] Timing Adjustable (Criteria [2.2.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/timing-adjustable.html), [2.2.3 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/no-timing.html) and [2.2.6 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/timeouts.html)).** Any time limit (e.g., session expiration) must be easily paused, deactivated, or extended by the user. The user must be notified at least 20 seconds before expiration and allowed to extend it via a single keyboard action (e.g., spacebar or click).
* **Rule 6.2: [UX/UI] [Dev] Pause, Stop, Hide (Criterion [2.2.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html)).** Any element that blinks, scrolls, or auto-updates (such as sliders, carousels, or animated banners) for more than **5 seconds** must feature accessible controls to pause, stop, or hide it.
* **Rule 6.3: [UX/UI] [Dev] Content on Hover or Focus (Criterion [1.4.13 - AA](https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html)).** If a visual component (e.g., tooltip or secondary menu) triggers via cursor hover (`hover`) or keyboard focus (`focus`):
    1.  The user must be able to dismiss the content without moving focus or pointer (e.g., pressing the `ESC` key).
    2.  The mouse pointer must be able to hover over the new content without it abruptly closing.
    3.  It must remain visible persistently until the focus or pointer is explicitly removed.
* **Rule 6.4: [UX/UI] [Dev] Flash Rate (Criteria [2.3.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html) and [2.3.2 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes.html)).** No visual element on the interface may blink, flash, or strobe **more than 3 times in any one-second period** to prevent induced photosensitive seizures.
* **Rule 6.5: [UX/UI] Vestibular Animation (Criterion [2.3.3 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html)).** Users must be provided with a mechanism to deactivate animations that simulate spatial movement or physical depth (such as parallax effects or complex scrolling), unless they are strictly essential.
    * *Agent Heuristic:* Always respect the operating system's reduced motion directive. The agent must ensure the design reacts dynamically by nullifying or smoothing visual transitions and effects.
        ```css
        @media (prefers-reduced-motion: reduce) {
          * {
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
            scroll-behavior: auto !important;
          }
        }
        ```
* **Rule 6.6: [Dev] Changes of Context without Consent (Criteria [3.2.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/on-focus.html), [3.2.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/on-input.html) and [3.2.5 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/change-on-request.html)).** Focusing an element or altering the value of an interactive field (such as selecting a dropdown item or filling out an input) must not automatically trigger a change of context (such as auto-submitting the form, opening a new window, or redirecting) unless the user has been explicitly warned beforehand.

---

## 7. Reading, Native Semantics, and Multimedia

* **Rule 7.1: [Dev] Language of Page and Parts (Criteria [3.1.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/language-of-page.html) and [3.1.2 - AA](https://www.w3.org/WAI/WCAG22/Understanding/language-of-parts.html)).** The default language of the document must be specified correctly via the `lang` attribute on the HTML root node. Any secondary section written in a different language must specify its own corresponding `lang` attribute.
* **Rule 7.2: [PO/PM] [UX/UI] Reading Level and Comprehension (Criteria [3.1.3 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/unusual-words.html), [3.1.4 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/abbreviations.html) and [3.1.5 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/reading-level.html)).** Facilitate mechanisms (glossaries, explanatory tooltips) to define unusual words, idioms, or acronyms. If text content requires reading skills more advanced than lower secondary education, a summary or supplementary simplified version in an accessible reading format must be provided.
* **Rule 7.3: [Dev] Text Alternatives (Criterion [1.1.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/non-text-content.html)).** All non-decorative images must possess a text alternative in the `alt` attribute that accurately represents their function or content. Purely decorative images must force an empty alt attribute (`alt=""`) or possess `role="presentation"` so assistive technologies clean-skip them.
* **Rule 7.4: [PO/PM] Synchronized Multimedia (Criteria [1.2.1](https://www.w3.org/WAI/WCAG22/Understanding/audio-only-and-video-only-prerecorded.html) to [1.2.9](https://www.w3.org/WAI/WCAG22/Understanding/audio-only-live.html) - Levels A to AAA).** Pre-recorded or live audio/video files must incorporate, matching their targeted conformance level: accessible written transcripts, full descriptive captions for the hearing impaired, audio descriptions during speech gaps, or sign language interpretation.
* **Rule 7.5: [PO/PM] [Dev] Audio Control (Criteria [1.4.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/audio-control.html) and [1.4.7 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/low-or-no-background-audio.html)).** If any audio plays automatically for more than **3 seconds**, a direct mechanism must exist for the user to pause it or adjust its volume independently from the overall operating system volume.
* **Rule 7.6: [Dev] Info and Relationships (Criteria [1.3.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/info-and-relationships.html) and [1.3.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/meaningful-sequence.html)).** The logical structure, relationships, and visual groupings presented on screen must be faithfully reproduced programmatically within the accessibility tree through strict use of native semantic markup (headings `<h1>-<h6>`, landmark containers like `<main>`, `<nav>`, `<aside>`, `<header>`, and structured data tables with `<th>` and `<td>`).
    * *Agent Heuristic:* The order of elements within the HTML code must strictly match the logical, direct human comprehension sequence.

---

# Annex: Specific Accessibility Rules for Mobile Applications (iOS / Android)

This annex unifies and complements native technical, hardware, and mobile usability standards, integrating specific mobile accessibility guidelines that expand upon general WCAG principles.

## 11. Native Semantic Implementation (iOS and Android)

* **Rule 11.1: [Dev] Base Descriptive Properties.** Every interactive or informative component must be programmed with descriptive labels for assistive tools (VoiceOver/TalkBack).
    * *Agent Heuristic:* When generating mobile views, strictly separate implementations based on the target platform.
    * *Implementation Directives:*
        * **In iOS (SwiftUI):** Configure `accessibilityLabel(_:)` (element description) and `accessibilityHint(_:)` (resulting action).
        * **In Android (Compose):** Inside the `semantics` modifier, employ `contentDescription` for text alternatives of images/icons, and `stateDescription` to notify active states.
    * *Code Example:*
        ```swift
        // SwiftUI - Correct implementation of accessibility labels
        Button(action: { self.playMusic() }) {
            Image(systemName: "play.fill")
        }
        .accessibilityLabel("Play")
        .accessibilityHint("Starts playing the current audio track")
        ```
        ```kotlin
        // Jetpack Compose - Correct implementation of accessibility labels
        IconButton(onClick = { playMusic() }) {
            Icon(
                imageVector = Icons.Default.PlayArrow,
                contentDescription = stringResource(R.string.accessibility_play_button)
            )
        }
        ```
* **Rule 11.2: [Dev] Custom Component Context.** If developing a non-standard custom component, its role and native semantic traits must be assigned explicitly.
    * *Implementation Directives:*
        * **In iOS (SwiftUI):** Employ `.accessibilityAddTraits(_:)` (e.g., passing `.isButton` or `.isHeader`).
        * **In Android (Compose):** Define the `role` property in the `semantics` block (e.g., `Role.Button`) and utilize `heading()` for headers.
* **Rule 11.3: [Dev] Grouping Views.** To prevent fragmented screen reader announcements, contiguous subviews making up a single logical block of information must be grouped programmatically.
    * *Implementation Directives:*
        * **In iOS (SwiftUI):** Use the `.accessibilityElement(children: .combine)` modifier.
        * **In Android (Compose):** Utilize `mergeDescendants = true` inside the parent container's `semantics` modifier.
    * *Code Example:*
        ```swift
        // SwiftUI - Grouping views to prevent fragmented screen reader navigation
        VStack(alignment: .leading) {
            Text("Order #12048").font(.headline)
            Text("Status: Shipped").font(.subheadline)
        }
        .accessibilityElement(children: .combine)
        ```
        ```kotlin
        // Jetpack Compose - Grouping elements under a single accessible node
        Column(
            modifier = Modifier.semantics(mergeDescendants = true) {}
        ) {
            Text(text = "Order #12048", style = MaterialTheme.typography.titleMedium)
            Text(text = "Status: Shipped", style = MaterialTheme.typography.bodyMedium)
        }
        ```
* **Rule 11.4: [Dev] Hide Decorative Elements.** User interface elements serving purely as ornament or visual decoration must be excluded from the accessibility tree to avoid hindering navigation.
    * *Implementation Directives:*
        * **In iOS (SwiftUI):** Apply `.accessibilityHidden(true)`.
        * **In Android (Compose):** Set `contentDescription = null` on images or use `importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO` in traditional Views.

## 12. Navigation, Mobile Focus, and User Flow

* **Rule 12.1: [UX/UI] [Dev] Coherent Focus Order.** The screen reader must traverse the interface in a sequential logical order (typically left-to-right and top-to-bottom). If the visual layout or business logic requires an alternate path, it must be configured programmatically.
    * *Implementation Directives:*
        * **In iOS (SwiftUI):** Use `.accessibilitySortPriority(_:)` to alter relative order.
        * **In Android (Compose):** Adjust navigation through advanced semantic properties within the reader tree.
* **Rule 12.2: [PO/PM] [Dev] Avoid Intrusive Auto-Reloads.** Do not program automated screen updates or dynamic canvas reordering without explicit user interaction, as these actions disorient screen readers and trigger involuntary loss of focus.
* **Rule 12.3: [PO/PM] [UX/UI] Step Limits and Flow Traceability.** Any functional screen in the app must be reachable in a maximum of **3 steps** from main navigation. In long processing flows, the system must indicate current progression (e.g., "Step 2 of 5"), allowing agile bidirectional navigation (back and forth) to fix potential entry errors.
    * *Agent Heuristic:* For complex setup flows, split layouts into simple steps (wizards) to reduce cognitive load, ensuring the agent always structures back-navigation controls accessibly.

## 13. Touch Interaction, Gestures, and Micro-Interactions

* **Rule 13.1: [PO/PM] [UX/UI] Alternatives for Complex Gestures.** Gestures based on dragging, multi-finger swiping, pinch-to-zoom, or device-shaking must always feature a single-tap alternative (a single touch or click on a conventional interface control) (Extension of general **Rule 4.6**).
* **Rule 13.2: [PO/PM] [UX/UI] Avoid Mandatory Long-Press Gestures.** Any functionality activated via long-press gestures or rapid double-taps must feature an alternative based on single clicks to prevent severe barriers for users with motor limitations.
* **Rule 13.3: [UX/UI] Agnostic Instructions and Wording.** Application usage instructions must not make explicit reference to physical interaction types (such as "double tap to continue" or "press enter"). Employ abstract, semantic action-oriented terms like "activate the button to continue."
* **Rule 13.4: [Dev] Cancel Touch on Release (Event Up).** Critical actions on buttons and touch areas must trigger only on the screen release event (*touch up* / *pointer up*), letting users abort actions by dragging their finger off the button boundary before lifting it (Extension of general **Rule 4.5**).
* **Rule 13.5: [Dev] Non-Interference with System Gestures.** The application must not interfere with the native gesture navigation of the mobile operating system (e.g., swiping edges to go back or pulling down notification centers).

## 14. Interface Design and Hardware (Sizes and Consistency)

* **Rule 14.1: [UX/UI] Physical Target Size.** Interactive elements must be configured to maintain a physical interaction target size between **7 and 10 millimeters** per side, preserving a minimum **1-millimeter** separation between adjacent elements to mitigate accidental touch errors (Physical equivalence of general **Rule 4.4**).
    * *Agent Heuristic:* Given that the agent cannot measure real millimeters on hardware, it must translate this rule into mandatory software units: interactive elements must measure a minimum of 44x44 points in iOS (SwiftUI) and a minimum of 48x48 dp in Android (Jetpack Compose), maintaining a perimeter separation of at least 8dp/points from adjacent components.
* **Rule 14.2: [PO/PM] [UX/UI] Plain Text Alternatives for Icons.** To prevent cognitive barriers arising from the exclusive use of iconography, the app must offer a configuration setting that allows replacing icons with readable descriptive plain text.
* **Rule 14.3: [UX/UI] [Dev] Respect System Preferences.** The application must inherit and react dynamically to global accessibility styles configured by the user in the mobile OS, such as dynamic type scaling (*Dynamic Type* / large fonts), high-contrast modes, and dark mode palettes (*Dark Mode*).
* **Rule 14.4: [UX/UI] Consistency with Native Design Guidelines.** Visual design must adhere to official platform human interface guidelines (Apple Human Interface Guidelines for iOS, and Google Material Design for Android) to reduce cognitive friction and the learning curve of navigation.

## 15. Data Input, Autofill, and Timings

* **Rule 15.1: [Dev] Contextual Keyboard Invocation.** To optimize data entry, the agent must natively invoke the specific keyboard type corresponding to the required format (e.g., displaying a purely numeric keypad for zip codes or phone inputs).
    * *Implementation Directives:*
        * **In iOS (SwiftUI):** Use the `.keyboardType(_:)` modifier (e.g., `.numberPad`).
        * **In Android (Compose):** Use `KeyboardOptions` setting `keyboardType = KeyboardType.Number`.
* **Rule 15.2: [Dev] Native Autofill Configuration.** Facilitate rapid personal data entry by leveraging the native autofill APIs of each mobile ecosystem (Extension of general **Rule 5.1**).
    * *Implementation Directives:*
        * **In iOS (SwiftUI):** Use the `.textContentType(_:)` modifier.
        * **In Android (Compose):** Employ the `autofillTypes` attribute within the accessibility setup.
* **Rule 15.3: [Dev] Enable Clipboard Actions.** The agent is strictly prohibited from blocking native copy, cut, and paste text actions within application text fields.
    * *Agent Heuristic:* Always respect the native behavior of the system. The agent must not apply modifiers or generate code that overrides or limits copying, cutting, pasting, or context menu opening in text fields.
* **Rule 15.4: [Dev] Keyboard Key Repeat Delay.** In entry flows processing hardware or virtual keyboard interaction, a configurable delay for continuous key presses of at least **2 seconds** must be supported, along with an accidental repeat bounce filter of at least **0.5 seconds**.
* **Rule 15.5: [PO/PM] Exceptional Time Extensions.** When the system sets transactional time limits (e.g., payment gateways or authentication checkouts), it must provide users the ability to manually extend that deadline up to **24 hours**, safeguarding critical legal or bank security scenarios (Extension of general **Rule 6.1**).

## 16. Sensors, Biometrics, and Output Alternatives

* **Rule 16.1: [PO/PM] [Dev] Alternate Channel to Haptic Feedback.** Do not communicate events, errors, or critical statuses exclusively via vibrations or haptic feedback. Devices without integrated vibration motors (like tablets) strictly require a readable audio or visual alert alternative. When programming success confirmations or critical error alerts, the agent must ensure haptic feedback is ALWAYS accompanied by a visual UI update (such as a component state change) or via audible notification systems.
* **Rule 16.2: [PO/PM] [Dev] Alternative to Biometric Authentication.** Biometric security systems (FaceID, TouchID, or Android fingerprint recognition) must never be configured as the sole point of access. The system must always demand a conventional text or pattern-based alternative (PIN, password, or passphrase).
* **Rule 16.3: [Dev] Lock Key Feedback.** When activating or deactivating persistent physical hardware toggles (such as "Caps Lock" on connected keyboards), the app must emit audible alerts or state vibrations informing the user without requiring visual verification.

## 17. Multimedia, Captions, and Real-Time Communications

* **Rule 17.1: [Dev] Native Caption Styling and Customization.** Multimedia players must not limit captions to open burnt-in video images; they must let users dynamically adjust typography, font size, and background container color through the OS accessibility preferences.
    * *Implementation Directives:*
        * **In iOS:** Integrate `AVTextStyleRule` inside the `AVPlayer` controller.
        * **In Android:** Utilize the `CaptionStyleCompat` class paired with the `SubtitleView` component from `Media3 ExoPlayer`.
* **Rule 17.2: [Dev] Technical Quality in Bidirectional Channels.** Integrated video call channels must guarantee an upper audio frequency response limit of at least **7000 Hz**, and a minimum video transmission frame rate of **QVGA** quality at **20 frames per second**.
* **Rule 17.3: [Dev] RTT Support and Caller Identification.** Integrated native telephone or video calling systems must support RTT (*Real-Time Text*) technology to send text simultaneously as typed, and provide actionable clear-text caller ID data.

## 18. Documentation and Support

* **Rule 18.1: [PO/PM] Integrated Mobile Accessibility Statement.** The mobile application must include an accessible section within its settings or help menu hosting the product's Accessibility Statement and specifying the targeted conformance level achieved.
* **Rule 18.2: [PO/PM] [Dev] Accessibility Issue Reporting Channel.** Maintain a direct, rapid, and accessible communication channel (form, direct email, or support chat) specifically engineered for users to report accessibility bugs or barriers encountered while navigating the mobile application.