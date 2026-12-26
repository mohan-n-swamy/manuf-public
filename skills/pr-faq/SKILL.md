---
name: pr-faq
description: >
  Author, pressure-test, or review a Working Backwards PR/FAQ: customer-first Sentence 1, one-page Press Release anatomy,
  Governing Thought, tradeoff-forcing Tenets in Appendix 1, reconciled numbers, and Customer + Internal FAQs via `faq`.
  Triggers: "/pr-faq", "PR/FAQ", "write a PR/FAQ", "working backwards doc", "mock press release", "mini PR/FAQ".
  SKIP WHEN: standalone FAQ (use `faq`); working paper with no launch (use `amazon-writing-rules`); trivial change.
---

# Working Backwards PR/FAQ (`/pr-faq`)

Write the customer announcement and hard internal Q&A **before** committing engineering effort. Pair this skill with:
- [`faq`](../faq/SKILL.md) — owns Customer and Internal FAQ structure, inline comparison tables, Open Questions (`OQ`), and Hotly Debated Topics (`HDT`).
- [`amazon-writing-rules`](../amazon-writing-rules/SKILL.md) — owns pyramid structure, five-tier evidence labels, table choreography, and print/line-number conventions.

---

## 1. Pre-Draft Gate: Right Artifact & Lightest Opening

1. **PR/FAQ vs. Specialized Working Paper**:
   - **New customer-facing product, service, or major capability** -> Write a PR/FAQ.
   - **Deep dive on one subsystem** (physical layout, scheduling algorithm, compensation model, multi-year financial plan) -> Write a **Specialized Working Paper** via [`amazon-writing-rules`](../amazon-writing-rules/SKILL.md).
2. **Packaging Bias (Feature vs. Standalone Product)**:
   - Default to packaging as a **Feature** inside an existing surface to avoid extra navigation, accounts, and support burden.
   - Ship as a **Standalone product** only when it has **(a) a distinct buyer/daily operator, net-new category, or major strategic bet**, **AND (b) can be adopted independently** without requiring a parent service.
3. **Pick the Lightest Opening**:
   - **Direct on the Press Release (Default)**: Line 1 is the Headline when reviewers already know the product category; put the meeting ask in the first or last Internal FAQ.
   - **One-Paragraph `Overview`**: Use for a pilot or increment on an existing product when reviewers need one explicit approval and one core debate question framed up front (3–4 sentences).
   - **New-Category `Context` Block**: Use *only* for a brand-new category. State market boundary, numbered structural drivers, initial wedge, headline estimates, and exact resource ask, pointing each headline claim to its FAQ (`Financials in FAQ 3.5`, `HDTs in FAQ 3.4`).
   - **Single-Ask Rule**: State the decision ask **once**, never scattered or omitted.

---

## 2. Pyramid Structure Inside a PR/FAQ

1. **Rising-Resolution Governing Thought (`Headline -> Subhead -> P1 Sentence 1`)**:
   - State the customer benefit three times at increasing detail so a reader stopping after `P1` grasps the full promise.
   - **Keep the customer as the grammatical subject of `P1`**, describing the offer in plain English *before* naming product branding:
     - *Pass*: *"Field crews can now log completed site inspections offline in under two minutes and sync reports automatically once back on cell service."*
     - *Fail*: *"Today, Northwind Corp announces FieldSync v1.0, an edge-native offline synchronization platform leveraging CRDT conflict resolution."*
2. **`P2 -> P3` Problem-to-Solution Mirror**:
   - **`P2` (Today's baseline)**: Open with a time marker (*"Until now..."*, *"Today..."*). State current alternatives and failure modes with sourced figures, without exaggeration.
   - **`P3` (Solution & visible mechanism)**: Answer each `P2` pain point **in the exact same order** and trace one concrete everyday example to completion (for example: *out of 240 weekly work orders, 38 lacked photos at close-out; after adding mandatory inline capture, 38 dropped to 4 in the pilot draft example — replace with verified real measurements before publishing*). Keep backend architecture out of the PR.
3. **Vertical Q&A Reconciliation**:
   - Every testable claim in the PR maps to a Customer or Internal FAQ. Every number must reconcile identically across Opening, PR, FAQs, Tables, and Appendices. Fix benefit-pillar labels once and reuse them verbatim throughout.

---

## 3. One-Page Press Release Anatomy

Write connected prose paragraphs with a real calendar future dateline (never invalid dates like `"Sep 31"`):

1. **Headline**: Specific customer benefit in plain words (write last).
2. **Sub-headline**: One sentence naming the exact customer group and primary measurable benefit.
3. **Paragraph 1 — Dateline & Standalone Summary (`CITY — Month Day, Year`)**: Who benefits, what the offer does (before brand name), availability/price promise, and primary outcome.
4. **Paragraph 2 — Customer Problem Today**: Concrete current alternatives and why they leave customers stuck, with sourced baselines.
5. **Paragraph 3 — Solution**: Solves `P2` points in matching order using one concrete example and customer-visible mechanism.
6. **Paragraph 4 — Leader Quote**: Adds one substantive commitment or follow-through guarantee not already stated. Flag unapproved quotes `[DRAFT QUOTE — requires sign-off from Name, Role]`.
7. **Paragraph 5 — Customer Experience**: Chronological ~4-sentence walk along one primary path from entry to completion; move options and edge cases to FAQs.
8. **Paragraph 6 — Customer Testimonial**: Named fictional or consented person, plain prior pain, one concrete moment showing the mechanism, and outcome. Add a second testimonial only for two-sided marketplaces.
9. **Paragraph 7 — Call to Action**: Clear starting point (URL/action, availability, pricing).

---

## 4. Tenets, Hygiene & Print Mechanics

- **No Internal Scaffolding on Customer Surfaces**: Never print `TBD`, `XX`, `Owner:`, `ETA`, `internal note`, `MLP`, `HDT`, database IDs, or inline grey code pills in the Press Release or Customer FAQs.
- **Guiding Tenets (`Appendix 1` default)**: Include `3–7` tradeoff-forcing rules (`X over Y`, tagged *"unless you know better"*). Delete any tenet that cannot lose an argument.
- **Print & Navigation Invariants**: Start PR, Customer FAQs, Internal FAQs, and Appendices on clean page boundaries; omit author byline on the title; set Header = `Title | Date`, Footer = `<Org> | Page X of Y`, and continuous left-margin line numbers across all sections and appendices for silent-read meetings.

---

## 5. Customer & Internal FAQs — Invoke `/faq`

Follow [`faq`](../faq/SKILL.md):
- **Customer Experience FAQs**: Second-person Q&As plus one concrete named-persona walkthrough whose steps match the order of later Internal FAQ groups.
- **Internal FAQs**: Problem & why now, demand sizing, rejected alternatives (`+ Table`), **MLP in/out cut-line tied to one hypothesis**, testable pilot success threshold + guardrail, `HDTs` with reversibility-matched verbs, unit economics & sensitivities (`+ Table`), resourcing ask, **strongest reason NOT to launch**, `one-way doors`, and inline `Open Questions (OQn: ... Owner, ETA)`.

---

## 6. Pre-Delivery Gate

- [ ] One-page PR: customer is the subject of `P1`, offer before brand, real calendar date, `P2 -> P3` order matches, `[DRAFT QUOTE]` flagged, zero internal tokens.
- [ ] Reconciled & complete: pillar wording locked; numbers match across every section/table/appendix; every testable PR claim answered in FAQs; ask stated once.
- [ ] Appendix 1 holds tradeoff-forcing Tenets; continuous line numbers run through all sections; `<Org> | Page X of Y` footer; no author byline; clean prose pass (`anti-slop-lint.sh --prose` exits `0`).
