---
# Global configuration for accessibility testing agents
testing_engine: "axe-core"                # Recommended base automated tool for the agent
supported_environments: ["web", "mobile"] # Evaluable test environments
auto_rules_only: false                    # If true, the agent will ignore [Manual] blocks. If false and the agent operates 100% autonomously, it must export the [Manual] points as a backlog of pending tasks for the human team without blocking the pipeline.
---

# Accessibility Testing Practical Guide (How to test)

**Targeted at QA Agents, Development, and Software Auditing**

This guide details the methods, commands, and technical criteria structured algorithmically so that an AI agent can evaluate and identify accessibility failures in digital interfaces using automated tests (`[Auto]`) and assisted semi-manual audits (`[Manual]`).

---

## 1. Keyboard & Focus Testing

Keyboard accessibility is the prerequisite for interacting with screen readers. If a control is not keyboard-operable, it will be inaccessible to assistive products.

* **Golden rule:** Run the complete test flow of the screen using exclusively the keyboard.
* **Standard Keyboard Shortcuts (Agent Procedure):**
    * `Tab` / `Shift + Tab`: Move forward / backward between interactive controls.
    * `Arrow Keys`: Scroll views, navigate through two-dimensional or single-selection lists.
    * `Enter` / `Space`: Trigger links and buttons, or toggle input states.
    * `Escape`: Hide modals, tooltips, or dynamic floating elements.

### Audit Methods for the Agent
* **Rule 1.1: [Manual] Visual Focus.** The agent must visually verify that when interacting with `Tab`, each focused element stands out by using a highly visible focus indicator (minimum contrast of **3:1** against the surrounding background).
* **Rule 1.2: [Auto] Zero Focus Traps.** The evaluating agent must simulate full sequential navigation and validate that the focus never gets trapped indefinitely inside a container.
    * *Axe-core Rule:* `focus-order-semantics` / `tabindex`.
* **Rule 1.3: [Manual] Logical Focus Order.** The sequential path must respect the logical order of visual reading (left to right and top to bottom in Western systems).
* **Rule 1.4: [Auto] [Manual] Navigation without Context Changes.** Validate that simply focusing a control (`focus` event) or modifying a selection (`change` event) does not trigger automatic redirections or form submissions without confirmation.
    * *Axe-core Rule:* `meta-refresh`.
* **Rule 1.5: [Dev] Skip Links.** Pages with repetitive headers or navigation bars must incorporate a link to "skip to content" at the beginning of the DOM tree.

---

## 2. Forms

Ensure technical accessibility and traceability of inputs, checkboxes, switches, radio buttons, and selectors.

### Audit Methods for the Agent
* **Rule 2.1: [Auto] Labels and Accessible Name.** Each input element must have a permanent descriptive label formally associated (`<label for="id">`, `aria-label`, or `aria-labelledby`).
    * *Agent Heuristic:* `placeholder` attributes do not count as valid accessible labels.
    * *Axe-core Rule:* `label` / `input-button-name`.
* **Rule 2.2: [Auto] Semantic Grouping.** Logical multiple-selection blocks (such as radio button groups) must be grouped programmatically to provide unified context to the screen reader.
    * *Axe-core Rule:* `fieldset`.
* **Rule 2.3: [Auto] Required Indicator.** Required inputs must be explicitly indicated using native HTML markup attributes (`required` or `aria-required="true"`).
    * *Axe-core Rule:* `aria-required-attr`.
* **Rule 2.4: [Auto] [Dev] Validation Error Notification.** When triggering a failed validation, the field must update its `aria-invalid="true"` attribute and reference the explanatory error message via the `aria-describedby` attribute.
    * *Axe-core Rule:* `aria-valid-attr-value`.

---

## 3. Images

Static analysis tools detect the presence of `alt` attributes but require supervision to determine the quality and accuracy of the alternative text.

### Audit Methods for the Agent
* **Rule 3.1: [Auto] Informative Images.** They must possess an accurate and concise textual alternative description in the `alt` attribute.
    * *Axe-core Rule:* `image-alt`.
* **Rule 3.2: [Auto] Decorative Images.** They must strictly incorporate an empty alternative attribute (`alt=""`) or the semantic role `role="presentation"` so that the screen reader cleanly ignores them.
    * *Axe-core Rule:* `image-alt` (validates the physical presence of the attribute, not that it is empty).
* **Rule 3.3: [Manual] Functional Images.** In images acting as links or buttons (e.g., a trash icon to delete), the `alt` attribute must describe the action to be triggered ("Delete item"), not the description of the visual graphic.
* **Rule 3.4: [Auto] Images of Text.** Except for strict corporate reasons (logos), text should not be rendered inside bitmap images.

---

## 4. Screen Readers

### Test Protocol for the Agent
1.  **Sequential Navigation:** Turn off mouse interaction and simulate using the *arrow keys* of a physical keyboard to linearly read the flow of text and headings.
2.  **Mobile (VoiceOver/Talkback):** Use the gesture flow based on swiping side to side to sequentially jump through interface elements, instead of tapping scattered points.
3.  **System Configurations:**
    * **NVDA (Windows):** Uses *Browse* mode (arrow navigation throughout the node tree) and *Focus* mode (direct interaction within forms when pressing `Enter`).
    * * **VoiceOver (macOS):** Use Safari as the recommended test browser. Validate that inactive states are unambiguously announced (e.g., "Unavailable" or "Disabled").

---

## 5. Color & Contrast

### Audit Methods for the Agent
* **Rule 5.1: [Auto] Minimum Text Contrast.** Programmatically validate the following minimum ratios:
    * Regular text (under 18pt/24px): **4.5:1** (Level AA) or **7:1** (Level AAA).
    * Large text (18pt/24px or 14pt/18.66px bold or larger): **3:1** (Level AA) or **4.5:1** (Level AAA).
    * *Axe-core Rule:* `color-contrast`.
* **Rule 5.2: [Auto] User Interface Contrast.** Significant active elements (input borders, icons denoting state, or focused buttons) must maintain a contrast of at least **3:1** against the adjacent background.
    * *Axe-core Rule:* `color-contrast-enhanced`.
* **Rule 5.3: [Manual] Color as the Sole Means of Information.** Check that no alert, critical state, or legend relies exclusively on color for its correct interpretation (e.g., adding patterns to diagrams or offering attached descriptive text).

---

## 6. Links & Buttons

The architectural difference between links and buttons governs the correct interaction of an assistive product.

### Audit Methods for the Agent
* **Rule 6.1: [Auto] Architectural Distinction of Elements.**
    * **Link (`<a>`):** Its semantic function is navigation. It must possess a valid `href` attribute and redirect the user to an external or internal destination of the application.
    * **Button (`<button>`):** Its semantic function is the execution of actions on the current screen (e.g., submitting forms, interacting with sliders, or opening floating panels).
    * *Axe-core Rule:* `link-name` / `button-name`.
* **Rule 6.2: [Auto] Disabled Controls.** Controls that are inactive but visible must be declared programmatically using the `aria-disabled="true"` attribute.
    * *Axe-core Rule:* `aria-allowed-attr`.

---

## 7. Automated Testing (Developer Reference)

The following details a reference automated test script using **Playwright** and the official **@axe-core/playwright** library in NodeJS, designed for a development agent to inject directly into continuous integration tasks:

```javascript
import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test.describe('Accessibility Compliance Suite', () => {
    test('Should pass automated WCAG 2.2 AA accessibility checks', async ({ page }) => {
        // Navigate to the target application screen
        await page.goto('http://localhost:3000/dashboard');
        
        // Wait for dynamic components or asynchronous data to render fully
        await page.waitForSelector('main');

        // Run the automated Axe testing engine
        const accessibilityScanResults = await new AxeBuilder({ page })
            .withTags(['wcag2a', 'wcag2aa', 'wcag22aa'])
            .analyze();

        // Validate that no violations are detected
        expect(accessibilityScanResults.violations).toEqual([]);
    });
});
```

---

## 8. Accessibility Manual Validation Checklist (AA / AAA)

This structured checklist brings together all manual validation criteria organized by the four principles of WCAG 2.2. AI evaluating agents must iterate through and verify these points interactively (using the `[x]` markdown format for completed items), depending on the level defined in the project's `target_conformity` parameter.

### Principle 1: Perceivable

#### A. Alternative Text (Alt Text)
* [ ] **[AA]** All relevant and informative images possess descriptive alternative text.
* [ ] **[AA]** Purely decorative images are marked as empty (`alt=""`) or with the `presentation` role.
* [ ] **[AA]** Interactive videos have corresponding text descriptions or alternatives.
* [ ] **[AAA]** All complex graphics (diagrams, infographics, dashboards) have detailed descriptions outside the image in close accessible text (e.g., a data table).

#### B. Multimedia Content
* [ ] **[AA]** All pre-recorded videos with audio have synchronized captions.
* [ ] **[AA]** Content based solely on audio has a full text transcript.
* [ ] **[AA]** Audio descriptions are provided for videos that contain critical visual information not described in the main dialogue.
* [ ] **[AAA]** All pre-recorded videos have integrated extended audio descriptions.
* [ ] **[AAA]** All live-streamed multimedia content possesses real-time captions and simultaneous audio descriptions.

#### C. Adaptable Content
* [ ] **[AA]** The screen content can be read, interpreted, and understood without relying exclusively on color.
* [ ] **[AA]** Visual charts or diagrams have an adjacent equivalent text description.

#### D. Visual Readability and Contrast
* [ ] **[AA]** The contrast ratio between text and background is at least **4.5:1** for normal text and **3:1** for large text.
* [ ] **[AAA]** The contrast ratio is at least **7:1** for normal text and **4.5:1** for large text.
* [ ] **[AAA]** The use of images of text is completely avoided, except when the typography is strictly essential (e.g., corporate logos).

#### E. Information Presentation
* [ ] **[AAA]** All content based purely on audio (such as podcasts) has a detailed and structured text transcript.

#### F. Distinguishable Elements and Control
* [ ] **[AA]** Interface content is scalable and resizable up to **200%** zoom without loss of functionality or layout distortion.
* [ ] **[AA]** Audio or videos do not play automatically. If they do, the user has immediate control to pause, mute, or stop playback.

#### G. Changes in Visual Presentation
* [ ] **[AA]** The design tolerates user customization of text spacing, line height, and font size without text overlapping or information loss.

---

### Principle 2: Operable

#### A. Keyboard
* [ ] **[AA]** All system functionality and interactivity is operable exclusively via the hardware keyboard.
* [ ] **[AA]** There are no keyboard traps (no area or component permanently blocks or confines focus).
* [ ] **[AAA]** Any interface functionality operable by complex touch gestures or motion actuation can alternatively be executed using only the keyboard.

#### B. Timing Control
* [ ] **[AA]** Users have controls to adjust, turn off, or receive expiration warnings for transactional time limits.
* [ ] **[AA]** Content that scrolls, blinks, or updates for more than **5 seconds** has accessible pause and stop mechanisms.
* [ ] **[AAA]** No time limits are set to complete system tasks, or an explicit alternative is offered to remove them without time pressure.

#### C. Prevention of Visual Seizures
* [ ] **[AA]** There is no content, animation, or flashing element on screen with a frequency greater than three flashes per second.

#### D. Animations and Motion
* [ ] **[AAA]** Any decorative animation or repetitive screen movement can optionally be disabled by the user to avoid distractions or vestibular dizziness.

#### E. Navigation and Orientation
* [ ] **[AA]** There is a visible mechanism to skip repetitive navigation blocks (skip-links) at the beginning of the page.
* [ ] **[AA]** Each page or screen in the system has a descriptive and structured title (`<title>`).
* [ ] **[AA]** The visual focus indicator when navigating by keyboard is clear, evident, and maintains high contrast.
* [ ] **[AA]** Links have an identifiable purpose and destination directly from their text or programmatic context.
* [ ] **[AAA]** A detailed index or structured table of contents is provided for all lengthy reading documents or complex information architectures.
* [ ] **[AAA]** Users have advanced mechanisms to jump directly to main and important sections of the screen (beyond the general navigation skip-link).

---

### Principle 3: Understandable

#### A. Content Readability
* [ ] **[AA]** The content uses direct, clear, and simple language as much as possible.
* [ ] **[AA]** On-screen definitions or explanations are provided for jargon, idioms, or specialized terms.
* [ ] **[AAA]** Text is written at a reading level lower than lower secondary education. For more complex topics, a summary or a complementary simplified version is included.
* [ ] **[AAA]** An accessible and navigable glossary of terms is included for unusual words or industry technicalities.

#### B. Predictable Behavior
* [ ] **[AA]** Links that initiate navigation to new browser tabs or windows inform visually and programmatically of this behavior.
* [ ] **[AA]** Navigation bars and menus are consistent and appear in the same location throughout the product.
* [ ] **[AA]** Interactive components behave predictably (focusing a field does not alter context or automatically submit information).
* [ ] **[AAA]** Complex forms incorporate detailed real-time explanations and clear suggestions on how to fill out data.
* [ ] **[AAA]** Field text autocompletion and prediction features can optionally be disabled at the user's request.

#### C. Input Assistance and Instructions
* [ ] **[AA]** Errors detected in forms are precisely identified and explained textually to the user in an accessible manner.
* [ ] **[AA]** Automated correction suggestions for spelling or formatting errors are offered in real time when filling out inputs.
* [ ] **[AA]** Fields and inputs have textual labels unambiguously associated on screen.

#### D. Critical Error Prevention
* [ ] **[AAA]** For any form input or transaction, a detailed review screen and the option to easily undo or modify data before final submission are provided.
* [ ] **[AAA]** Detailed contextual instructions on how to resolve validation errors are provided on screens with complex transactions or legal flows.

---

### Principle 4: Robust

#### A. Technical Compatibility
* [ ] **[AA]** The site's codebase respects web standards (valid tags, no duplicate IDs) and applies ARIA roles and attributes correctly.
* [ ] **[AA]** Interfaces are compatible with recent versions of assistive products, screen readers (NVDA, VoiceOver), and standard web browsers.
* [ ] **[AA]** All controls and forms are correctly labeled so that assistive technologies parse them without fragmentation.
* [ ] **[AAA]** Complex custom interactive components (widgets, custom sliders) have meticulous ARIA semantics mapping and simulate native keyboard patterns in a manner compatible with screen readers.

#### B. Structure and Semantic Markup
* [ ] **[AA]** Section headings (`<h1>` to `<h6>`) follow a logical, orderly, and sequential hierarchy free of level skips.
* [ ] **[AA]** Data lists are implemented using native semantic containers (`<ul>`, `<ol>`, `<dl>`).
* [ ] **[AA]** Interactive control elements have appropriate roles that unambiguously distinguish buttons from links.

#### C. Dynamic States
* [ ] **[AAA]** Explicit and asynchronous information about the state of any custom interface widget (enabled/disabled, selected/unselected, expanded/collapsed) is conveyed in an accessible manner.

---

### Advanced Evaluation Aspects (AAA & Manual)

* [ ] **[Manual] Testing with Real Users:** Manual test cycles with people with disabilities (visual, auditory, motor, and cognitive) are planned and executed to validate the real usability of the system.
* [ ] **[Auto + Manual] Instrumented Testing:** Combine the use of automatic static linters (`axe-core`, `Lighthouse`) to detect the base technical structure, complementing it with meticulous manual testing for AAA criteria.
* [ ] **[Manual] Voice Interaction:** Check that in environments supporting voice command interaction, users with speech disabilities or hearing limitations have an equivalent alternative control channel.
