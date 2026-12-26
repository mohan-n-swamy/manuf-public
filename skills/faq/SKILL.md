---
name: faq
description: >
  Author, stress-test, or audit Working Backwards FAQs: Customer + Internal FAQs inside a `/pr-faq` (Mode A),
  or closing Operational/Strategic FAQs for a 6-Pager, Working Paper, Strategy Doc, or Financial Review (Mode B).
  Enforces answer-first Sentence-1 replies, MECE groupings, Hotly Debated Topics, and dated Open Questions.
  Triggers: "/faq", "write FAQs", "hard FAQ", "stakeholder FAQ", "customer FAQ", "HDT", "FAQ for this 6-pager".
---

# Working Backwards & Narrative FAQ (`/faq`)

Use this skill to write, pressure-test, or audit decision-ready FAQs. Pair it with [`pr-faq`](../pr-faq/SKILL.md) for product launches or [`amazon-writing-rules`](../amazon-writing-rules/SKILL.md) for narrative memos and working papers.

---

## 1. Two Operating Modes (Never Mix Their Jobs)

1. **Mode A — Inside a `/pr-faq` (Proof and Plan Behind the Press Release)**:
   - **Customer Experience FAQs (`FAQ 2.1, 2.2...`)**: Written in second person (*"you / your"*) as if answering a real customer, ordered most-asked first, containing **zero internal notes, codenames, or acronyms**.
   - **Internal / Stakeholder FAQs (`FAQ 3.1, 3.2...`)**: Written in `"we"`; flat numbered list when concise (`<= 8` questions), or grouped under **thematic sub-headers** when longer (for example: *Product*, *Operations*, *Economics*, *Rollout & Pilot*).
2. **Mode B — Closing FAQs of a Six-Pager, Working Paper, Strategy Doc, or Financial Review**:
   - Continues the document's section numbering (`1–2 pages`, ordered by reviewer risk, no customer persona).
   - **Mandatory Mode B structure**:
     - `Q1` restates the core recommendation or resource ask with exact numbers for skimmers.
     - Include **"What changed since the previous plan or baseline, and why?"** whenever an earlier baseline exists.
     - Wire pointers **both ways** (Body points forward to `FAQ N`; `FAQ N` points back to `Section M`), and **never introduce a new recommendation** that was not argued in the body.

---

## 2. Answer-First Pyramid & Table Discipline

1. **Sentence-1 Deletion Test**:
   - Delete everything after Sentence 1: the question must still be answered.
   - Yes/No questions open with **`Yes.`** or **`No.`** plus the primary reason in the same sentence. Quantitative questions open with the exact figure. Never write pointer-only answers (*"See Table 2"*) or bare tables without a takeaway sentence.
   - If a reviewer's question rests on a flawed metric, **answer the asked question first**, then explain which input metric governs.
2. **`N = N` Typed MECE Groupings**:
   - If Sentence 1 announces `N` drivers or dimensions, **deliver exactly `N` labeled groups in the same words and order**.
   - Group supporting points by one declared key — **Magnitude** (largest share first), **Process Sequence**, **Structural vs. Chosen Parts**, or **Stakeholder** — using bold lead-ins and complete sentences, with distinct outer `1)` vs. inner `(a)` markers.
   - **Multi-Option / Competitor Comparisons**: Comparing 3+ options in a wall of prose fails review. Summarize the takeaway in two sentences and insert a **numbered inline table** (`#` column, slice caption, own offering first, `*` footnotes, takeaway below). Every multi-axis sensitivity matrix carries **one** *"How to read this table:"* note naming the base-plan cell, one upside cell, and one downside cell (for example: base cell `B2 = $42/unit`, downside cell `D4 = -$18/unit`).
3. **Named-Persona Walkthrough (Mode A Customer FAQs Only)**:
   - Walk one realistic fictional persona and trigger in 2–3 present-tense paragraphs (for example, *Maya, a small-bakery manager reordering weekly flour deliveries*). Alternate each **general product rule** (*"You can always override a suggested quantity before checkout"*) with one **quantified instance** (*"fee $0, under 90 seconds, 14 of 16 staples pre-filled"*), show every exit path, and mirror those steps in the same order inside subsequent Internal FAQs.

---

## 3. Epistemic Honesty, HDTs, OQs, Cut-Lines & Silent Risks

1. **Five-Tier Evidence Labels**: Tag every quantitative claim as **Observed** (`n`, window, source), **Desk research** (named source), **Estimate** (*"first-cut estimate"*), **Hypothesis** (test + owner + date), or **Unknown**.
2. **Hotly Debated Topics (`HDTs`)**:
   - **Binary bold title**: *"Should we `<Option A>` or `<Option B>`?"*
   - **Both sides argued at full strength** with numbers across the real trade-off dimensions (*Business*, *Customer*, *Legal*, *Technical/Operational*) — never straw-man the losing option.
   - **Explicit Door Type + Reason**: Label **`one-way door`** or **`two-way door`** and state why (or how reversibility is built via a sunset rule).
   - **Matched Recommendation Verb**: **`We recommend launching...`** + numbered mitigations `1)..k)` covering what the losing option did better (one-way doors), vs. **`We recommend experimenting with...`** + explicit unwind trigger (two-way doors).
3. **Checkable Open Questions (`OQ`)**:
   - Place inline right under the FAQ it qualifies:
     `Open Question OQ1: <Exact question>? (Owner: <Named Owner>, ETA: <YYYY-MM-DD>)`
   - Blank owners, skipped numbers (`OQ1, OQ2, OQ4`), or undated placeholders fail review (`TBD` is allowed only with a named dependency, owner, and date).
4. **Hypothesis-Tied Cut-Line & Silent Risks**:
   - Define **in-scope** vs. **out-of-scope** for v1 using one test: *"minimum needed to test our core hypothesis while meeting the acceptable customer bar."*
   - Include the questions teams prefer to dodge: **"What is the strongest reason NOT to build this, and what will disappoint customers most?"**, **"Which silent ownership gaps have no red metric yet?"** (with closure ETA), and **"What are our top recurring user frictions?"** (current rate, target, action, and owner).

---

## 4. Pre-Delivery Gate

- [ ] Mode A separates 2nd-person Customer FAQs (zero internal tokens) from `"we"` Internal FAQs; Mode B continues section numbering (`1–2 pp`), leads `Q1` with the ask, covers *"What changed?"*, wires bidirectional pointers, and adds zero surprise recommendations.
- [ ] Every answer passes the Sentence-1 deletion test; `N` announced = `N` delivered; multi-option comparisons use `#`-numbered tables; matrices include one *"How to read this table:"* note.
- [ ] Five-tier evidence labels intact; HDTs state both sides, door type, matched verb, and mitigations; every `OQn` has contiguous numbering, `Owner`, and `YYYY-MM-DD` ETA.
- [ ] No internal scaffolding IDs, empty stubs, or generic AI filler remain.
