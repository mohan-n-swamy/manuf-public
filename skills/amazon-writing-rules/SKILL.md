---
name: amazon-writing-rules
description: >
  Narrative memo, Six-Pager, Design Working Paper, Strategy Doc, Financial Review, Decision Proposal, One-Pager, and COE
  discipline: right archetype, Governing Thought + SCQA, MECE ordering, zero-context onboarding, Tenets, and continuous
  line numbers. Triggers: "/amazon-writing-rules", "amazon doc", "six-pager", "working paper", "one-pager", "narrative memo".
  SKIP WHEN: launch PR/FAQ (use `pr-faq`); standalone FAQ (use `faq`).
---

# Narrative Memo & Six-Pager Writing Rules (`/amazon-writing-rules`)

Structured silent-read writing discipline for six-pagers, specialized working papers, strategy narratives, operational/financial reviews, one-pagers, and Correction of Errors (COE) docs. Pair with [`pr-faq`](../pr-faq/SKILL.md) for product launches and [`faq`](../faq/SKILL.md) for standalone FAQs.

---

## 1. Epistemic Purpose — Silent-Read Auditability

A silent-read narrative lets a smart colleague with **zero prior meeting context** evaluate *how* you reached your recommendation — the assumptions, evidence, alternatives, and trade-offs — before discussing it aloud.

- **Five evidence tiers — label every input**:
  1. **Observed** (`n`, absolute date window, source system)
  2. **Desk research / Benchmark** (named external source)
  3. **Estimate** (*"first-cut estimate"* / explicit assumptions)
  4. **Hypothesis** (validation test + owner + date)
  5. **Unknown / Open Question** (`Open Question OQn: <Question>? (Owner: <Name>, ETA: <YYYY-MM-DD>)`)
- **Three altitude layers**:
  1. **Core Narrative (`<= 6 pages`)**: Decision, boundaries, flow, option continuum, one recomputable worked example, sensitivities, candid shortfalls, and `1–2 pages` of Mode B FAQs + Next Steps.
  2. **Appendices (`<= 10 pages`)**: **`Appendix 1: Guiding Tenets`** (`3–7` tradeoff-forcing `"X over Y"` rules tagged *"unless we know better"*), **`Appendix 2: Definitions`**, Option Continuum Grid, diagrams/mocks, data or algorithm spec, and sensitivity matrices.
  3. **Back Pocket (not distributed by default)**: Raw extracts held ready for Q&A. For external readers, include aggregates only, suppress small-`n` cells, and strip all personal identifiers.

---

## 2. Pyramid Gate (Run on Outline and Draft)

1. **Governing Thought (`Section 2: Executive Summary` sentences 1–2)**: State the single recommendation or design outcome first so a reader stopping after Section 2 holds the answer.
2. **`SCQA` Spine**: Situation (agreed reality) -> Complication (baseline gap with numbers) -> Question (how to close the gap within constraints?) -> Answer (outcome first, then means). **Earn `Why` and `Why This Over Alternatives` before `How`.**
3. **Vertical Q&A Chain**: Every section answers the exact question triggered by the section above. Use forward pointers for deferred details and Mode B FAQs for side challenges.
4. **Horizontal Typed MECE Order**: Siblings must be the same kind, non-overlapping, and ordered by one declared key — **Magnitude** (default, largest share first), **Time / Process**, or **Structural Parts**. Announced count must equal delivered count (`N = N`). Pair distinct outer `1)` with inner `(a)` markers.
5. **No Blank Assertion Headings**: Never write topic-only headings (*"Platform Considerations"*, *"Four Levers"*). Every heading states the finding, and Sentence 1 beneath it repeats the full claim so the prose holds up without headings.

---

## 3. Select the Right Archetype Before Writing

1. **Archetype A — Specialized System, Layout, Flow, or Algorithm Working Paper**:
   - `1. Aim` (scope in/out, review ask, baseline footnote naming prior given decisions) -> `2. Executive Summary` (SCQA, goals, Governing Thought, candid shortfalls) -> `3. Context & Boundary Conditions` (zero-context onboarding + decision table) -> `4. Happy-Flow Walkthrough` (numbered steps + 1 flow diagram before math) -> `5. Empirical Inputs` (source window, filters, `n`, `P50/P90`, seasonality, proxy validity) -> `6. Subsystem Design & Option Continuums` (extremes vs. middle + **1 recomputable toy example**) -> `7. Population Model, Single-Lever & Non-Additive Combined Sensitivities` -> `8. Mode B FAQs & Next Steps` -> `Appendices`.
2. **Archetype B — Proposal / Investment Six-Pager**:
   - `1. Aim` -> `2. Executive Summary` -> `3. Context` -> `4. Problem & Root Causes` (largest share first) -> `5. Proposed Solution & 4-Part Mechanism` (*Tool -> Adoption -> Inspection -> Iteration*) -> `6. Rejected Alternatives` -> `7. Risks & Mitigations` -> `8. Execution Plan, Ask & Next Steps` -> `Appendices`.
3. **Archetype C — Product & Operations Strategy**:
   - `Purpose / Exec Summary` -> `Launch Scope vs. Deferred` -> `Customer-Journey Pillars` -> `Operations, Benchmarks & Unit-Cost Levers` -> `Rollout & Decision Ask` -> `FAQs & Appendices`.
4. **Archetype D — Financial or Service-Quality Review**:
   - `Objective & Exec Summary` (actuals vs. plan in `bps`, misses up front) -> `Highlights / Lowlights` -> `Magnitude-Ordered Drivers` (finding heading -> inline `#` table -> root cause -> `Recommendation:` with Owner + ETA) -> `Action Table / Sensitivity FAQs` -> `Appendices`.
   - *Compact stubs*: **1-Pager** = Situation -> Goals (Owner + Mechanism) -> Worries -> Appendices. **COE** = Timeline -> Impact -> 5 Whys -> Action items with owners and dates (never close with *"known issue"*).

---

## 4. Table Choreography, Prose & Print Mechanics

- **Inline Decision Tables (No Prose Number Walls)**: Keep causal reasoning in prose; put multi-column series in an inline numbered table (`#` column, caption, `*` footnotes, key takeaway below) directly between the paragraphs interpreting it. Every multi-axis sensitivity grid includes one ***"How to read this table:"*** note naming the base-plan cell plus one upside and one downside cell.
- **Reconciliation & Precision**: Numbers match identically across Summary, Body, Tables, FAQs, and Appendices. State rate deltas in **`bps`** (`3% -> 5%` = `+200 bps`, never *"2% increase"*). Define `"we"` on first use. Expand acronyms on first use. Cut vague qualifiers and bare adverbs.
- **Print & Review Invariants**: Clean `10–11 pt` monochrome-legible pages (`>= 0.5"` margins, zero color-only legends, no pie or 3D charts, no inline grey code pills in prose), no author byline on the title, Header = `Title | Date`, Footer = `<Org> | Page X of Y`, and continuous left-margin line numbers across all sections and appendices.

---

## 5. Pre-Delivery Gate

- [ ] Stranger test: acronyms expanded, non-universal terms in `Appendix 2`, `"we"` defined, baseline assumptions explicit.
- [ ] Pyramid & count check: Governing Thought in §2; `Why` + `Rejected Alternatives` before `How`; headings state findings; `N` announced = `N` delivered.
- [ ] Model & data integrity: 5-tier evidence labels; provenance + carry-over check stated; 1 recomputable toy example before population runs; 100% cross-surface number reconciliation.
- [ ] Core `<= 6 pages`; Tenets in `Appendix 1`; no author byline; continuous line numbers; `anti-slop-lint.sh --prose` exits `0`.
