# DESIGN.md — Curriculum Compass (HKU Major & Minor Q&A)

## Direction & Layout

**Purpose & mood.** A small, browser-based question-answer desk over a fixed corpus of HKU faculty curriculum documents. The audience is a Year 1 or Year 2 student who is confused by handbook wording, plus the course grader who checks whether the tool refuses safely. Mood: an academic reference desk — quiet paper, printed-handbook rhythm, precise typographic hierarchy. It must feel *verifiable* and *bounded*, never like a general-purpose chatbot. It must not feel like a fintech dashboard, a marketing page, or a glossy AI product.

**First visual signal.** A narrow ink-navy masthead stating the tool's scope in one line, immediately followed by a warm paper-tinted disclaimer ribbon: "Informational only — verify every requirement with the official handbook or HKU SIS." That ribbon is the product's identity: the tool announces its own limits before it answers anything.

**Defining visual idea.** The **cited answer card**: every normal answer is rendered as a document excerpt — a serif-body answer block, then numbered citation chips `[1] [2]` that expand in place to the verbatim handbook passage, its programme, its curriculum year, and its source link. Refusals render in the same card shell but with a seal-red left rule and a "what to do instead" list. This single component distinguishes the product.

**Visual reference.** HKU/registry handbook pages and library catalogue records: ruled tables, small-caps section labels, restrained two-tone printing, numbered footnotes. No external reference was supplied by the user; this is a typographic convention reference, not an inspected asset.

**Layout & rhythm.** Maximum content width `1200px`, gutters `24px` mobile / `40px` desktop. The `/ask` workspace is an asymmetric `68 / 32` split: answer stream on the left, a sticky "Corpus & curriculum year" panel on the right (year filter, coverage list, retrieval mode, cached-answer master switch). The `/` landing page is a stacked column: one-line scope statement (48px display serif), a numbered 4-item "how it works" strip that mirrors the proposal pipeline, three clickable example questions, and a scope-bar pair (`What it does` / `What it never does`). Section spacing is a strict `32 / 48 / 72px` rhythm; cards use `16px` gaps and `20px` padding. No centered card carousels, no hero imagery.

**Breakpoints.** `<640px`: single column, answer stream first, corpus panel collapses into a dismissible sheet, section padding `24px`, masthead scope line wraps to two lines, citation chips stay tappable at `36px` height. `640–1023px`: single column with the corpus panel as a stacked card below the composer. `≥1024px`: the `68 / 32` workspace split with sticky panel, `240px` minimum answer-card width.

**Do / Don't.**
- Do: ruled 1px borders, small-caps section labels, numbered footnotes, tabular course lists, explicit "cached" / "live" provenance badges.
- Do: keep the refusal visual language (seal-red left rule) visibly different from the answer language (verified-green citation rule).
- Don't: gradient backgrounds, glassmorphism, purple/blue glow, shadow-heavy floating cards, rounded-3xl "AI assistant" bubbles, emoji in answer bodies.
- Don't: hide citations behind a modal-only interaction; the passage must be expandable inline directly beneath the answer.
- Don't: show any curriculum number without a citation chip next to it.

## Tokens

**Colors.**
- Paper background `#FBFAF7`; panel surface `#FFFFFF`; sunken/filter strip `#F4F1EA`.
- Ink `#16243D` (headings, primary text); ink-soft `#4A5468` (body, secondary); ink-faint `#7C8598` (captions, timestamps).
- Rule border `#DCD7CC`; strong rule `#C4BDAD`.
- Primary (actions, links, focus) `#1B3A6B`; primary hover `#142B50`.
- Verified green `#1F6F5C` (citation rail, grounded badge, answered state).
- Seal red `#A3312A` (refusal rail, disclaimer ribbon text, error state).
- Amber `#B4741A` on `#FBF0DC` (cached / demo-safety badges).
- Term badge tints: Fall `#E7EEF7` / Spring `#EEF5EC` / Summer `#F7F1E3`, all with ink text.
- Accent scarcity rule: green, red and amber appear only as state rails, badges and links — never as large fills except the 4%-coverage disclaimer ribbon.

**Typography.**
- Display/headings: `Spectral` (serif, high stroke contrast) — 700 at 48/1.1 for the landing statement, 600 at 28/1.25 for section titles, 600 at 20/1.3 for card titles. Fallback `Georgia, serif`.
- Body/UI: `IBM Plex Sans` — 400 at 16/1.6 (answer body), 400 at 14/1.5 (panel text), 500 at 14 (buttons), 500 at 12 with `letter-spacing .08em` and `text-transform: uppercase` (section labels, badges).
- Mono: `IBM Plex Mono` — 500 at 13 for course codes, chunk ids, scores.
- Density: answer body max `72ch`; citation quotes 14/1.55; never below 12px anywhere.

**Spacing & shapes.** Scale `4 / 8 / 12 / 16 / 20 / 24 / 32 / 48 / 72`. Radii: inputs and buttons `4px`, cards `6px`, citation chips, badges and term pills `999px`. Icon buttons are square `36px` with `4px` radius — nothing in this product is circular except status dots (`6px`).

**Elevation & depth.** Depth comes from rules, not shadows: `1px solid #DCD7CC` for cards, `2px solid #C4BDAD` for the masthead underline, `0 1px 2px rgba(22,36,61,.06)` only for the sticky corpus panel and the composer bar. Sticky elements sit at z-20; citation expansion is in-flow (no overlay). No blur, no translucency.

## Shared Patterns & States

- **ScopeRibbon** — full-width `#F4F1EA` strip, seal-red left rule `3px`, 13px ink-soft text with the informational-only disclaimer. Always visible on every page, non-dismissible.
- **AnswerCard** — surface white, `6px` radius, `1px` rule border, `20px` padding, `4px` left rail colored by outcome (green answered / red refused / amber unknown). Header row: intent badge + curriculum-year badge + provenance badge (`live` = ink outline, `cached` = amber, `rule` = ink-soft). Body: serif-free markdown body at 16/1.6 with tabular course lists. Footer: citation chips.
- **CitationChip + CitationQuote** — chip `[1]` mono 13px, pill, ink outline, `36px` min tap height; hover fill `#E7EEF7`; expanded state renders an indented quoting block with a `3px` green left rule, verbatim quote, source title, year, and an external handbook link. Toggle via `aria-expanded`, keyboard operable.
- **QuestionComposer** — textarea (auto-grow to 5 lines) + primary submit button `Ask` + a "Prefer cached demo answers" switch + example-question chips above. Disabled + inline error while empty; `Loading` state with a three-dot pulse and the live step label ("Retrieving passages…", "Synthesising with citations…"). Enter submits, Shift+Enter newlines.
- **CorpusPanel** — ruled list of loaded sources grouped by curriculum year; each row shows programme, type, year, and a `DEMO` amber badge when `is_demo`. Includes the year filter select (`Auto-detect` default) and a coverage summary line.
- **PipelineStrip** — inline SVG diagram, the only decorative graphic in the product: INPUT → PROCESSING → OUTPUT boxes with scope bars beneath, drawn with tokens (no gradient).
- **TestTableRow** — evaluation table row with case number, question, expected, actual (truncated with expand), and a pass/fail pill (green `PASS` / red `FAIL` / amber `PENDING`). Export button produces a CSV download.
- **Empty / error / not-built states** — corpus empty: ruled blank panel with "No sources loaded for this year"; AI unavailable and no cache match: amber card "Live model unavailable — retry or use demo-safe mode"; secondary nav destinations render a labeled "not built yet" panel rather than a broken route.
- **Motion.** 150ms `ease-out` for hover/focus, 180ms for citation expansion, 900ms staggered dot pulse for the thinking state, `opacity/transform` only. Nothing animates on page load; the first screen renders fully with no scroll-triggered reveal.
- **Accessibility.** Contrast ≥ 4.5:1 for all text (ink on paper = 12.8:1; seal red on paper = 6.3:1). Visible focus ring `2px #1B3A6B` with `2px` offset. All icon buttons carry `aria-label`. Citation chips are real `<button>`s with `aria-expanded`/`aria-controls`. Table headers use `scope="col"`. Answer loading state uses `aria-busy` and a `role="status"` live region for new answers.

## Media

Real photography or illustration would mislead here: this is an information-verification tool whose value is textual evidence, so imagery is deliberately *not* used, and abstract gradient or decorative SVG substitutes are not used either. The only visual asset is the inline **PipelineStrip** SVG, drawn in code from the token palette. Provenance is communicated typographically: course codes in `IBM Plex Mono`, curriculum years in small-caps badges, and `DEMO` corpus entries flagged in amber so no graded walkthrough can mistake placeholder text for verified handbook content. Body fonts are loaded from Google Fonts (`Spectral`, `IBM Plex Sans`, `IBM Plex Mono`) with `Georgia` / system-sans / `ui-monospace` fallbacks so the layout holds if the fonts fail to load.
