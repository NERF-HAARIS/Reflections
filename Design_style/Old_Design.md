# SuitesAI — Internal Product Design System

## Purpose

This document is the implementation guide for every signed-in SuitesAI feature page. It defines the visual and interaction language established by the public landing page and authentication flow, so that the product feels like one authored legal environment rather than a collection of unrelated AI tools.

The central idea is **legal intelligence made productive**. SuitesAI is not an archive, a generic dashboard, or a decorative “AI SaaS” product. It is a place where a practitioner starts with an instruction, develops a position, grounds it in authority, and moves a matter forward.

Use this document when building or revising LexDraft, OpposeAI, CaseIntel, BriefChat, VerdictIQ, CaseDocker, LegalLab, settings, and analytics.

---

## 1. The design thesis

### What the interface should feel like

- Deliberate, editorial, and professionally calm.
- Precise enough for serious legal work; expressive enough to feel memorable.
- Digital, but informed by the material culture of legal practice: margins, docket labels, correspondence, annotations, filing tabs, ruled records, seals, and working papers.
- Confident without looking luxurious for its own sake.
- Dense when the work needs density; spacious when a decision or instruction needs focus.

### What it must not feel like

- A template library of identical rounded cards.
- A dark UI with random neon glows and gradients.
- A bento grid full of metrics without a decision attached to them.
- A generic chat application with a legal icon attached.
- A fake enterprise UI: excessive badges, artificial “live” counters, noise, and dashboard theatre.

### Product narrative

All core tools participate in one sequence:

```text
Instruction → Draft / Analyse / Research → Review → Next decisive action
```

Each feature page should make its place in that sequence obvious within the first screenful.

---

## 2. Visual foundations

### Colour system

The palette has four jobs: establish atmosphere, establish readable working surfaces, show focus, and show status. It is intentionally narrow.

| Token | Value | Use |
|---|---:|---|
| `--ink` | `#101211` | Primary application background; near-black, not pure black. |
| `--ink-raised` | `#171918` | Main working panels and sidebars. |
| `--ink-soft` | `#1B1D1A` | Nested surfaces, document previews, secondary panels. |
| `--vellum` | `#EDE7DB` | Light editorial sections, documents, print/export previews. |
| `--paper` | `#F3EDE2` | Primary light text and high-contrast text on dark surfaces. |
| `--seal` | `#CF4D3C` | The signature accent: primary actions, active state, important markers. |
| `--seal-light` | `#DF7568` | Accent text, hover states, active metadata. |
| `--seal-deep` | `#A33C2E` | Accent on vellum/light surfaces. |
| `--muted` | `rgba(243, 237, 226, .58)` | Supporting body copy on dark backgrounds. |
| `--faint` | `rgba(243, 237, 226, .13)` | Rules, dividers, inactive structure. |
| `--danger` | `#D85A51` | Destructive actions only. Keep visually separate from the brand seal when possible. |
| `--success` | `#91B987` | Completion/healthy status only. Do not turn it into a competing primary accent. |

**Rule:** Seal red is not a decoration. If everything is red, nothing is decisive. On a standard page, reserve it for one primary action, one active indicator, and only the most important emphasis.

### Surface hierarchy

There are only three dark surface levels:

```text
Canvas      #101211   Page background
Raised      #171918   Primary work area / panel / sidebar
Recessed    #1B1D1A   Nested controls, inner document frame, secondary context
```

Do not create a new shade for every card. Contrast should come primarily from layout, borders, spacing, and type hierarchy.

### Borders and shadows

- Default rule: `1px solid rgba(243, 237, 226, .13)`.
- Never use a soft blurred border as the main source of hierarchy.
- Use an offset shadow only for a featured editorial object, modal, document, or decision panel:

```css
box-shadow: 18px 20px 0 rgba(207, 77, 60, .68);
```

- Regular work panels use a very subtle depth shadow or none at all:

```css
box-shadow: 0 12px 32px rgba(0, 0, 0, .16);
```

- Use square corners by default. `0px` or `2px` radius is correct for the product. Save fully rounded shapes for an avatar, a compact status dot, or a genuine score/risk marker.

---

## 3. Typography

### Type roles

| Role | Family | Purpose |
|---|---|---|
| Editorial display | `var(--font-serif)` / Lora | Major page headings, document titles, legal conclusions, large score/numeric moments. |
| Interface sans | `var(--font-sans)` / Inter | Controls, body text, menus, feature labels, explanatory content. |
| Metadata mono | `var(--font-mono)` / Geist Mono | Docket labels, system state, dates, version information, steps, citations, status metadata. |

### Display type

Use editorial type sparingly and with confidence. It should frame a meaningful idea, not label every card.

```css
.app-display {
  font-family: var(--font-serif), Georgia, serif;
  letter-spacing: -0.055em;
  line-height: 0.9;
}
```

Examples:

- “Turn an instruction into a position.”
- “The argument is only as strong as its record.”
- “Three authorities require a response.”

Avoid: `Welcome back, [name]`, `Dashboard`, `Active matters`, and other generic UI labels in display type.

### Metadata

Use metadata to give the interface legal texture, not to make it look technical.

```css
.app-kicker {
  font-family: var(--font-mono), monospace;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: .16em;
  line-height: 1;
  text-transform: uppercase;
}
```

Good examples:

```text
MATTER / 04.26
LEXDRAFT / WORKING COPY
AUTHORITY SEARCH / 12 RESULTS
LAST REVIEWED / 14 MAY 2026
```

Do not use metadata labels simply because space is empty. A label must clarify the object below it.

---

## 4. Layout and spacing

### Grid

- Page canvas: maximum content width `1440px`.
- Desktop horizontal padding: `48px` to `96px`, depending on page complexity.
- Compact working tools: prefer a three-zone composition: context rail, work surface, intelligence/review rail.
- Do not centre every page. Many legal tools should feel like an active desk, anchored to the left with a long working surface.

### Spacing scale

Use a simple rhythm. Do not invent arbitrary gaps.

```text
4  / micro separation
8  / control internals
12 / dense list spacing
16 / normal control spacing
24 / panel interior rhythm
32 / local section separation
48 / section separation
72 / major page movement
96 / editorial hero separation
```

### Dense vs spacious

The product does not need to be spacious everywhere.

- **Spacious:** page opening, a major conclusion, an empty state, a high-stakes action, onboarding.
- **Dense:** drafting tools, research result lists, evidence tables, task queues, document review.

Dense work should still be calm: align everything to a clear grid, rely on rules rather than random containers, and use muted text carefully.

---

## 5. Signature components

### A. Page opening

Every main feature page starts with a page opening, not a generic title row.

```text
[MODULE / CONTEXT KICKER]
Meaningful page statement                         Primary action
One sentence explaining what can happen here.
```

Example for LexDraft:

```text
LEXDRAFT / WORKING STUDIO
Start with the instruction. Shape the argument.
Draft, review and revise legal work without losing the source material.
                                                     + New draft
```

### B. The instruction field

For generative features, the instruction is the centre of gravity. It should look intentional and useful before the user types.

- Use a rectangular, raised surface.
- Give it a clear metadata label: `INSTRUCTION`, `FACT PATTERN`, or `QUESTION FOR REVIEW`.
- Put examples as quiet text below, not as floating chips everywhere.
- The primary generate action should be seal red.

```text
INSTRUCTION
Draft a response to the attached notice, preserving our limitation defence.

Attach source material                                  Generate draft →
```

### C. The working document

Generated material should look like work product, not a chat bubble.

- Use a vellum document surface for reading/review mode.
- Use dark ink surface with a paper interior for drafting mode.
- Add a narrow header with status, title, revision count, and actions.
- Maintain broad reading margins and a serif document body.
- Show changes as intentional marginal marks or lightly tinted insertions, not neon highlights.

### D. The analysis tension panel

OpposeAI must make the relationship between positions visible.

```text
Their assertion         ↔         Our response
Weakness / source                  Counter-authority / next move
```

Use two aligned rectangular panels separated by a narrow “pressure” rail. The rail can show confidence, missing evidence, authority strength, or urgency. Do not use a circular gauge unless it is the most useful representation.

### E. Authority result

Each legal authority should read like a small, useful research card without becoming a rounded-card collection.

```text
SUPREME COURT / 98% RELEVANCE                     [open]
Case name / citation
One-sentence holding in large enough type to understand instantly.
Why it matters to this question.
```

Use rules between results. Let the list feel like a research register.

### F. Next decisive action

Feature pages should resolve toward a next action. This is a single focused module, never a stack of generic “tips.”

```text
NEXT DECISIVE ACTION
Review acknowledgement dated 14 May before finalising limitation response.
Due tomorrow / 09:30                                      Open matter →
```

Use the seal accent on the left rule or key status—not on every line.

---

## 6. Feature blueprints

### LexDraft — “The legal studio”

**Question answered:** What needs to be drafted, and how can I make the next version stronger?

```text
Context rail        Instruction + drafting form         Working document
Matter/source       Main instruction                     Document content
Template            Material attachments                 Revision history
Jurisdiction        Generate / refine actions            Citations / comments
```

- Use a document-led interface, not a dashboard.
- The generated draft is the largest visual element.
- Put suggestions in a narrow rail or footer, never over the document body.
- Use states such as `WORKING COPY`, `SOURCE LINKED`, `READY FOR REVIEW`.

### OpposeAI — “The argument room”

**Question answered:** Where is the other side vulnerable, and what should we say in response?

```text
Their case             Pressure rail                 Our answer
Assertion              Risk / strength / gap         Counter-argument
Source                  Contradiction                 Supporting authority
```

- Use the seal red only for threats, weak points, and the response action.
- Use no more than one visual “risk score” at a time.
- Make the recommendation specific: action + reason + source.

### CaseIntel — “The authority desk”

**Question answered:** Which authority changes the answer to this legal question?

```text
Question / filters         Authority register              Holding inspector
Jurisdiction               Search results                   Full extract
Court / years              Relevance and holdings           Pinpoint citations
Matter context             Save to matter                   Related authorities
```

- The search question is prominent.
- Use a left-to-right reading sequence: query → result → source.
- Citation precision is a product strength: make it quiet but obvious.

### BriefChat — “The record conversation”

**Question answered:** What does this body of material actually say?

- Do not style it like a consumer messenger.
- User prompts should be modest and clearly distinct from an AI working response.
- AI answers should behave like a legal memorandum: conclusion first, reasoning next, sources attached.
- Keep selected source passages visible in a stable reference rail.

### CaseDocker — “The matter desk”

**Question answered:** What needs to move in this matter now?

- Lead with the matter name, current stage, and next decisive action.
- Use a docket/timeline register rather than KPI tiles.
- Tasks, deadlines, evidence and communications should be slices of the same matter—not disconnected widgets.
- On matter detail pages, use a vellum “briefing note” overview above the denser operational tabs.

### VerdictIQ — “The decision brief”

**Question answered:** What should the team consider before taking the next procedural or strategic step?

- Avoid oversized pseudo-precise probability visuals.
- Explain confidence as supporting evidence, assumptions and countervailing facts.
- Use a decisive editorial conclusion at the top followed by the factors that support or weaken it.

### Analytics — “The practice report”

**Question answered:** Where is the practice gaining or losing attention, time and momentum?

- Treat analytics as a report, not a command centre full of cards.
- One hero chart/observation per section.
- Pair every metric with a plain-language consequence or prompt.
- Use serif display numerals only for the two or three figures that genuinely deserve emphasis.

---

## 7. Interaction principles

### Animate work, not decoration

Good motion demonstrates something useful:

- A draft assembles after submission.
- A response path appears as an assertion is selected.
- An authority inspector opens from a precise citation.
- A panel expands because more legal context is required.

Avoid:

- Permanently pulsing dots.
- Cards floating for no reason.
- Large entrance animations on every page visit.
- Shimmer placeholders after actual content has loaded.
- Hover effects that alter layout or obstruct reading.

### Motion settings

- Standard entrance: `opacity 0 → 1`, `y: 10 → 0`, duration `200–350ms`.
- Editorial hero entrance: up to `700ms`; use only on marketing/onboarding screens.
- Workspace transitions: fast, quiet, and tied to user input.
- Respect `prefers-reduced-motion` for nonessential movement.

### Feedback states

- Loading: use a document/workflow-specific skeleton. Example: a ruled document surface for LexDraft, not generic gray boxes.
- Success: a small check and clear status line. Do not use confetti.
- Error: explain what failed, what was preserved, and what the user can do next.
- Empty: frame the first useful action around an actual use case, not “No items found.”

---

## 8. Removing vibe-coded residue

When revising existing pages, actively remove the following patterns.

### Remove or reduce

- Multiple competing accent colours per page.
- Purple/blue/green feature-card colour coding when there is no semantic need.
- Full-page radial glows, glass effects, and large blur layers.
- Excessive `rounded-xl`, `rounded-2xl`, and `rounded-full` use.
- Gradient text used as a substitute for hierarchy.
- Every panel receiving an icon in a colored square.
- Repeated “AI-powered”, “command centre”, “neural”, “operational node”, or “next-gen” language.
- Generic dashboard cards containing a number but no decision or action.
- Decorative badging such as `PRO`, `LIVE`, `AUTO`, or `SMART` unless it reflects a real state.

### Replace with

| Old pattern | Better replacement |
|---|---|
| Bright feature card | Ruled register row with module name, one useful sentence, and an action. |
| Soft glass panel | Ink raised surface with a crisp rule and intentional padding. |
| Gradient headline | Serif display headline plus one seal-red phrase. |
| Floating AI sparkle | A concrete state line: `3 authorities linked`, `Draft ready for review`. |
| Large metric tile | A conclusion with one supporting metric. |
| Rainbow labels | Seal red for focus; muted neutral states; green only for completed/healthy. |
| Generic empty state | A contextual first action with a real sample instruction. |

---

## 9. Implementation utilities

These utilities are a sufficient starting point for new components. Prefer reusable classes or tokens over copying arbitrary Tailwind values into every component.

```css
:root {
  --ink: #101211;
  --ink-raised: #171918;
  --ink-soft: #1b1d1a;
  --vellum: #ede7db;
  --paper: #f3ede2;
  --seal: #cf4d3c;
  --seal-light: #df7568;
  --line: rgba(243, 237, 226, .13);
  --muted: rgba(243, 237, 226, .58);
}

.product-panel {
  background: var(--ink-raised);
  border: 1px solid var(--line);
}

.editorial-panel {
  background: var(--ink-soft);
  border: 1px solid var(--line);
  box-shadow: 18px 20px 0 rgba(207, 77, 60, .68);
}

.paper-panel {
  background: var(--vellum);
  color: var(--ink);
}

.seal-action {
  background: var(--seal);
  color: #fffaf0;
  border: 0;
  border-radius: 0;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: .12em;
  padding: 14px 20px;
  text-transform: uppercase;
}

.seal-action:hover {
  background: var(--seal-light);
  transform: translateY(-2px);
}
```

### Accessibility non-negotiables

- Do not convey status through color alone; pair it with text or an icon.
- Maintain readable contrast on dark surfaces, especially muted body copy.
- Provide visible keyboard focus states; seal red is appropriate for focused primary controls.
- Do not use motion to hide essential information.
- All icon-only actions need labels/tooltips.
- Preserve readable type size in documents and research output; legal work is reading-heavy.

---

## 10. Review checklist

Before calling an internal page finished, ask:

1. Can a practitioner say what this screen lets them accomplish in five seconds?
2. Is there a clear primary action, and only one visually dominant action?
3. Does the layout privilege the actual legal work over decorative chrome?
4. Are the colours doing semantic work, especially the seal red?
5. Is the page a composition of meaningful areas rather than a grid of interchangeable cards?
6. Is every animation attached to an action, state change, or useful transition?
7. Would this still feel like SuitesAI if all icons were removed?
8. Have generic SaaS terms, glowing decoration, rainbow badges, and over-rounded cards been removed?
9. Does it look calm at density, not merely empty?
10. Does it tell the truth about what the feature actually does?

If the answer to questions 1, 3, 5, or 10 is no, rethink the page structure before adjusting colors, shadows, or icons.

---

## One-sentence north star

> SuitesAI should feel like a well-prepared legal desk: clear enough to think in, structured enough to act from, and expressive enough to remember.
