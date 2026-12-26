<!-- rigor: small -->
# Station 1a — Working Backwards PR/FAQ (`references/station-prfaq.md`)

> Bound by plain-English prose standards (P, C1-C6) and product rule IDs (`P1`–`P12`). Cite and apply `/pr-faq`, `/faq`, `/amazon-writing-rules`, and `/writing-style` (in `skills/writing-style/SKILL.md`) — never duplicate their full manuals here.

## 1. Why Working Backwards Runs AT Station 1 (Never Deferred to Launch)

- **Station 1 is the framing gate (`P2`), not a post-build marketing chore.** Writing `specs/NNN-feature/pr-faq.md` *before* screens or code forces clear customer value, verifiable claims, honest non-goals, and surfaced disagreements while changes cost hours instead of months.
- **Launch (`S6`) syncs `pr-faq.md` — it never invents promises.** `launch-preflight.mjs` audits every shipped promise in `launch.config.json` `prfaq_promises[]` against passing `.qa/qa-walk-report.json` steps. Writing the Press Release and Customer FAQs upfront prevents shipping an unpromisable product or overclaiming in release materials.
- **Validator reality:** `manuf-pack-validate.sh` (§2b) requires both `prd.md` and `pr-faq.md` with the owner's `Locked: YYYY-MM-DD by <user>` stamp before `assemble` (`P8`).

## 2. Track Sizing & Packaging Gate

| Track | Artifact written at S1 | Depth & Sections |
|---|---|---|
| **T4 Greenfield** | Full `specs/NNN-feature/pr-faq.md` | Pre-draft 5 Customer Questions + Packaging gate -> `Overview`/`Context` (only if category/decision frame needed) -> **One-page Press Release (`<= 1 page`)** -> **Customer FAQs (`2nd person`, named-persona walkthrough)** -> **Internal FAQs (`we`, `HDT`, `OQ`, `MLP`, rejected alts, strongest counter-argument, `Promise -> qa-walk` map)** -> `Appendix 1: Guiding Tenets` + `Appendix 2: Definitions / Sensitivity Tables` (`<= 6 pages` core). |
| **T3 Slice** | Tight 1-page mini `specs/NNN-feature/pr-faq.md` | **Short PR or Dear-Customer / Launch-Email frame (`<= 1 page`)** + **3–5 Customer FAQs** + **3–5 Internal FAQs** (MVP hypothesis, top `HDT` + `OQ`, `Non-Goals`, **Promise -> `qa-walk` map**). Skip separate multi-page category briefing; focus strictly on what changes for users and operators in this slice. |
| **T2 Backend** | Optional (required only if handed to `assemble` pack validator) | Concise 1-page **Internal Mechanism / Stakeholder Note** (`pr-faq.md`) naming upstream caller pain, downstream contract impact, non-goals, and rollback criteria with `Locked:` stamp. |
| **T0 / T1** | Skipped | Issue/expected-behavior/verification note or `.rigor.md` suffices (`P2`). |

### Mandatory Pre-Draft Packaging Gate (`(1 OR 2 OR 3) AND 4`)
Evaluate `SKILL.md` BEFORE drafting Headline/P1:
- **Default bias:** Package as a **Feature** inside an existing product/surface to avoid cognitive sprawl and adoption drag.
- **Standalone product / surface ONLY if:** `(1. Distinct buyer or daily operator OR 2. Net-new category/segment OR 3. Significant category-defining bet) AND (4. Can be purchased/used independently without requiring an existing parent service)`.

## 3. Structural Mechanics (Barbara Minto + D1E + /faq Mode A)

### A. Rising-Resolution Governing Thought (`Headline -> Subhead -> P1 Sentence 1`)
- Repeat the core customer value three times at rising precision so stopping after `P1` still leaves the reader holding the complete customer promise (`pr-faq` §2).
- **Customer-first P1 rule:** Keep the customer/operator as grammatical subject throughout `P1`. State what they can now do, for whom, and at what measurable outcome **before** naming internal system branding (`pr-faq` §2).

### B. `P2 -> P3` as `R1 -> R2` (Problem Order == Solution Order)
- **`P2` (`R1` Undesired Today):** Open with a clean time marker (*"Today…"*, *"Until now…"*). Describe concrete baseline alternatives and failure modes using sourced evidence (never emotional exaggeration or straw-manning).
- **`P3` (`R2` Desired Outcome & Visible Mechanism):** Answer each `P2` pain point **in the exact same order** with one end-to-end concrete customer example and hard numbers, hiding backend architecture, ML internals, and code-level enums (`pr-faq` §2–3).
- Continue through **Leader Quote** (adds one concrete accountability loop; mark unapproved quotes `[DRAFT QUOTE — requires sign-off from Name, Role]`) -> **P5 Experience Walkthrough** (4 crisp chronological sentences along primary path) -> **P6 Customer Testimonial** (real human voice; add second only for 2-sided marketplace) -> **P7 CTA** (`<= 1 page` total, real future calendar date).

### C. Sourced Baseline & Arithmetic Reconciliation
- Tag every quantitative claim with `/amazon-writing-rules` **5-tier evidence verbs**: **Observed** (`n`, window, source), **Desk research** (named source), **Estimate**, **Hypothesis** (test + owner + date), or **Unknown**.
- State rate changes in **`bps`** (`3% -> 5%` = `+200 bps`, never *"2% increase"*).
- Reconcile **100% of numbers arithmetically** across `Overview`, Press Release, Customer FAQs, Internal FAQs, Inline Tables, and Appendices (and keep chosen benefit pillar words identical verbatim everywhere).

### D. Customer vs Internal FAQs, `HDTs`, `OQs`, `Tenets` (`/faq` Mode A)
- **Customer FAQs (`FAQ 2.1…`):** Strictly **2nd person (`you/your`)**, most-asked first, including one named-persona end-to-end walkthrough (mixing general rule + concrete instance) with **zero internal tokens or system IDs**.
- **Internal FAQs (`FAQ 3.1…`):** Strictly `"we"`. Must include:
  - **Sentence-1 deletion test** (`Yes.`/`No.` or exact number answers the question if the rest is deleted) + `N=N` MECE groups + `#`-numbered comparison tables with one *"How to read this table?"* note for matrices.
  - **MLP Cut-Line:** Exact In/Out table tied to **one testable hypothesis** without lowering the acceptable customer quality bar.
  - **Hotly Debated Topics (`HDTs`):** Bold binary title (*"Should we A or B?"*), both sides argued at full strength with metrics, explicit **`one-way door` vs `two-way door`** classification + reason, and reversibility-matched bold recommendation (`"We recommend launching…"` + mitigations `1..k` vs `"We recommend experimenting…"` + unwind trigger).
  - **Contiguous Open Questions:** Inline right under the relevant FAQ as `Open Question OQn: <Exact question>? (Owner: <Name>, ETA: <YYYY-MM-DD>)` — zero skipped numbers, blank owners, or undated placeholders (`P9`).
  - **Hardest Unflinching Questions:** Rejected alternatives (`+ Table`), unit economics & p95 capacity/latency bounds (`P12`), **strongest reason NOT to ship / worst CEO email**, silent ownership gaps (*"dogs not barking"*), and top quantifiable *"paper cuts"*.
- **Guiding Tenets (`Appendix 1`):** `3–7` tradeoff-forcing rules (`X over Y`, tagged `unless you know better`) — delete any motherhood tenet that cannot lose an argument.
- **Formatting & Lint:** Continuous left-margin line numbers across every section/appendix, `<Org> Confidential | Page X of Y`, zero author byline, zero inline grey `<code>` pills in prose, zero scaffolding leaks, `anti-slop-lint.sh --prose` exit `0`.

## 4. Promise -> `qa-walk` Step ID Reconciliation Table (Audited at S5 & S6)

Include this exact table in `pr-faq.md` (`Internal FAQ` or closing section) BEFORE the owner Lock #1 so claims are born testable:

| Promise ID | PR/FAQ Claim (exact metric/promise) | Role & Surface | Ship Scope (`Now` / `Coming`) | `qa_step_id` (wired at S5) | Target Release / Status |
|---|---|---|---|---|---|
| `PR-01` | Operators assign available laptop in 1 drawer (`< 60s P95`) | Ops / Asset Drawer | `Now` | `step-05-assign` | Mapped -> `.qa/qa-walk-report.json` |
| `PR-02` | WhatsApp two-way SLA reminders for pending returns | Employee / Mobile | `Coming` | `—` | Marked *"Planned / Coming"* in Customer FAQ + `launch.config.json` (`status: "coming"`) |

- **Gate rule:** Every `Now` claim MUST map to a passing `qa_step_id` in `.qa/qa-walk-report.json` (`failed === 0`) before S6 Launch (`launch-preflight.mjs`). Any claim NOT built in Phase 1 MUST move to `Coming` (with *"Planned / Not in initial launch"* stated explicitly in Customer-facing prose) or be deleted from `pr-faq.md` via the owner's revision stamp.

## 5. Concrete Nuanced Failure Examples (Catch Before Critique Round)

| Anti-Pattern | Broken PR/FAQ Line *(Reject)* | Crisp Bar-Raiser Rewrite *(Pass)* |
|---|---|---|
| **1. Solution-First P1** | *"Today Ops launches SmartFlow v2, a Next.js + Postgres state-machine engine leveraging role rules…"* | *"Warehouse supervisors now clear returned devices to stock in under two minutes from a single inspection drawer."* |
| **2. Weasel Words** | *"Dramatically accelerates approvals and seamlessly empowers best-in-class reliability."* | *"Cuts laptop restock cycle time from `P90 4.2 days` to `<= 4 hours` (Observed, Aug ticket log `n=318`)."* |
| **3. Unbacked / Fake Quote** | *Customer quote: "This omni-channel super-platform unlocked massive synergy!"* · Fake VP sign-off. | Spoken plain human: *"I used to open four tabs just to check wipe status; now it's right above the Restock button."* Flag unapproved leader quotes `[DRAFT QUOTE — requires sign-off from Name, Role]`. |
| **4. Hidden / Scattered Ask** | Headcount ask in `Overview` (`2 engineers`), `FAQ 3.8` (`3 engineers + contractor`), no single approval question. | State the ask **once** (`Overview` or `Internal FAQ 1`): *"We seek approval for Phase 1 pilot (1 engineer, 4-week appetite, existing infra) to move restock `P90` from `4.2d -> 4h`."* |
| **5. Missing Non-Goals / Fuzzy MLP** | *"Deferred items will follow fast in Phase 2."* | Explicit `Non-Goals` + MLP table: **Out in Phase 1:** multi-currency depreciation, automatic vendor RMA API (`Manual link only; revisit after 60-day stabilize`). |
| **6. Internal Jargon & Scaffolding Leaks** | *"See `HDT #2` (`[First Six #1]`): `s_cpo_asset` transitions `0190->0110` `(internal note: TBD ETA)`."* in PR or Customer FAQ. | Customer FAQs carry plain customer words and zero internal IDs/notes; move open policies to `Internal FAQ OQn: ... (Owner: Name, ETA: Date)`. |
| **7. Arithmetic & POV Drift** | PR says *"22 steps across 4 tools"*; Table 1 sums to `19` · P2 switches *"if you submit… wait until they verify"*. | Every count reconciles across PR, Tables, FAQs, Appendices; stay consistently 3rd-person in PR and 2nd-person in Customer FAQs. |

## DO-CONFIRM Checks

- [ ] Track (`T4` full / `T3` mini / `T2` mechanism note) and `(1 OR 2 OR 3) AND 4` Packaging gate decided upfront.
- [ ] `P1` keeps customer as subject before branding; `P2 -> P3` preserves exact problem order; `<= 1 page` PR, `<= 6 pages` core.
- [ ] 5-tier evidence verbs attached; 100% arithmetic reconciliation across PR, FAQs, tables, and appendices; `bps` used for rate deltas.
- [ ] Customer FAQs zero-token/zero-jargon (`you/your`); Internal FAQs carry `HDTs` (door type + matched verb + mitigations), contiguous `OQs` (`Owner + ETA`), `MLP`, worst failure, and `Tenets`.
- [ ] `Promise -> qa-walk Step ID` table populated (`Now` vs `Coming`), ready for the owner critique + `Lock #1` (`P8`).
