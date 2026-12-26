<!-- rigor: small -->
# Station 1b — Evidence-First PRD, Nuance Scenarios & One-Way Doors (`references/station-prd.md`)

> Bound by plain-English prose standards (P, C1-C6), product, engineering, and AI rule IDs (`P1`–`P12`, `E1`–`E23`, `A1`–`A32`). Reuse `/lenses/product/GUIDE.md`; enforce depth here without copying books verbatim.

## 1. Discovery Evidence & Framing (Zero Fiction Before Mapping)

1. **Mom Test Past-Behavior Evidence (`P4`, `the-mom-test/patterns.md`):**
   - Record ONLY observed past behavior, named file/query/audit surfaces, current manual workarounds, frequency, and actual currencies spent (`time`, `reputation`, `cash`).
   - **Explicit rejections:** *"Users said they would love this"*, *"stakeholders usually check…"*, compliments, or future-tense surveys count as zero evidence. Anchor *"usually"* to the last concrete instance (`date, actor, duration, fallout`).
2. **Opportunity Solution Tree (`OST`, `continuous-discovery-habits/patterns.md`):**
   - Anchor `1 Desired Outcome -> Distinct Customer Opportunities (dated moments/pains, never disguised features) -> Set of 3 Candidate Solutions -> Assumption Tests`. Keep Problem separated from Solution so disconfirming a UI bet pivots cleanly without losing the opportunity.
3. **4 Big Risks Assessment (*Inspired*, BEFORE any `components/CN.md`):**

| Risk | Concrete question to resolve at S1 / S3 | Minimum proof bar |
|---|---|---|
| **Value** | Will target users actually adopt or switch from current workaround? | Real prototype workflow run or historical workaround cost + explicit commitment |
| **Usability** | Can target roles finish the job unaided on real device posture (`375px` / `1440px`)? | Prototype Cognitive Walkthrough + `6` role-representative checks (`station-ui-ux-craft.md`) |
| **Feasibility** | Can our stack hit `P95` latency, cost-per-action, offline/API limits inside appetite? | Spike, query-plan check, or API rate/auth verification (`I2`) |
| **Business Viability** | Does it pass legal, privacy, security, ops staffing, unit economics, and non-goals? | Stakeholder sign-off + policy/`must_not.ruled_by` + unit math (`P12`) |

4. **Shape Up Appetite, Phasing & Non-Goals (`P5`, `P6`, `P7`):**
   - Declare **Track** (`T1..T4`), **Appetite** (fixed time/slice ceiling — problem scales to fit appetite, never silent infinite expansion), **Phase 1 Narrow End-to-End Scope**, explicit numeric **`Stabilise` Exit Criteria** before next sliver (`P7`), and concrete **`Non-Goals` / `must_not` refusals** (`P5`).
5. **Tool-vs-System Decision (Mandatory Written Call):**
   - **Tool:** Stateless utility, single-job helper, or tactical calculator (`cut.py` transactional/admin, negligible multi-role lifecycle, no independent ledger). Build thin; avoid premature workflow/ERP ceremony.
   - **System:** Authoritative system of record (`I3`) owning domain identity, multi-state transitions (`E1/E1a`), multi-role handoffs, append-only history (`E5`), master-data feeders, and reporting views. Name why explicitly; never smear Tool assumptions onto a System or over-engineer a Tool into a System.

## 2. Outcome Triplet, Counter-Metrics & Hard Budgets (`P3`, `P12`, `D8`, `D12`)

Never track a single vanity target without its safety counterweight:

| Layer | Contract in `prd.md` | Example (Ops Restock / Triage) |
|---|---|---|
| **Primary Outcome** *(1 metric)* | Exact `metric`, `baseline` (or *"unknown — to be baselined in Phase 1"*), `target` (`!= baseline`), `unit` — synced verbatim into `walk/counts.json`. | Restock cycle time `P90`: `4.2 days -> <= 4 hours` |
| **Supporting Metrics** *(2–3 leading)* | Step conversion, time-to-delight, walkthrough completion (`U11`), or adoption rate (`H14`). | `% requests settled inside 1 drawer`: `28% -> >= 90%` |
| **Counter / Guardrail Metrics** *(mandatory inverse pair)* | Explicit metric proving Metric A was NOT gamed by shifting defects downstream or dropping safety checks. | `Wrong-site / missing-wipe return rate <= 0.5%` · `7-day reopen rate <= 2%` |

- **Percentile & Distribution Rule (`P12`):** Report human experience in **`P50`, `P75`, `P90`, and `P95`** (never averages alone); compute capacity, cost, revenue, and ROI by integrating across actual cohort distributions.
- **Explicit Budgets (`D8`, `D12`, `A24`):**
  - **Latency:** `P95` first-paint (`<= X ms`), API write (`<= Y ms`), heavy query/filter ceiling (`<= Z ms`), zero unbounded list fetches (`D13`).
  - **Cost-per-Action:** Infra + third-party SMS/API + LLM token ceiling per completed workflow (`target ₹ / $ per transaction`).
  - **10x Breakpoint (`D12`):** Name the first table, index, cron, or queue that breaks at `10x` volume today.
- **Upfront Adoption Scope (`P11`, `U11`, `H14`, `H15`):** Specify per-audience in-product walkthrough, narrated short video, and 1-page flyer right inside `prd.md` so launch adoption is never dropped under delivery pressure.

## 3. AI Behavior Contract (Mandatory Whenever Any Model Call Exists — `A1`–`A32`)

Skip ONLY if zero runtime LLM/ML inference occurs. Otherwise record all 5 parts BEFORE `architecture.md`:
1. **Determinism & Privacy Boundary (`A1`, `A3`, `A27`):** Prove outputs cannot be computed deterministically (`regex`, SQL rules, lookup tables stay in code). Record provider, model tier (`A2` cheapest capable tier), retention/training policy, permitted data classes (`public|internal|personal|regulated`), and exact PII redaction boundary **before sending one byte** (`A27`).
2. **Typed Output Contract (`A10`–`A14`, `A16`):** Strict JSON schema + `enum` mapped deterministically to `E1` numeric codes (never store raw LLM text as state). Store `(model, prompt_version, timestamp)` once (`A13`); keep taxonomy & rules in admin data tables (`A14`, `E14`); route offline backfills to batch API (`A15`).
3. **15–25 Curated Golden Examples (`A4`, `A21`):** Domain-owner-labeled set stored in repo BEFORE tuning prompts:
   - `5–8` clear positives (`happy`) · `4–6` clean negatives (`clear exclude`) · `4–6` tricky ambiguous/noisy cases (`edge`) · `2–5` unsafe, missing-evidence, or prompt-injection inputs (`refusal`, `A12`/`A23`: external text is untrusted data, never instruction).
4. **Offline Golden-Set Eval & Migration Gate (`A22`):** Runnable script grading **per-category precision/recall & refusal accuracy** (never blended score alone) on every prompt or model change.
5. **HITL Confidence Threshold & Fallback/Override UX (`A12`, `I17`):**
   - Set numeric escalation threshold (e.g. `score < 0.85` -> human review queue feeding back into Golden Set).
   - Define graceful degradation when API times out, hits `stop_reason` truncation/refusal, or rate-limits: instant fallback to manual/rule picker without blocking user completion, plus **one-click non-destructive human override** audited in `E5`.

## 4. 5–8 Messy Real-World Nuance Scenarios (Co-Designed in Prototype, Never Deferred)

Every `prd.md` (and S3 `design/` board set) MUST specify concrete behavior + copy for at least these **8 messy operational realities** BEFORE the owner Lock #1 / #2:

| # | Messy Scenario | Required Product & Inline UI Behavior (`U9`, `U10`, `U12`, `I5`, `I7`) |
|---|---|---|
| **1** | **Partial / Malformed Upload** | Show row-by-row dry-run verdict (`import / skip / fix`), warn on unmapped/hidden columns, neutralize CSV formula chars (`=+-@`), import valid rows atomically, and offer one-click error recovery CSV (never all-or-nothing silent drop). |
| **2** | **Near-Match / Duplicate / Ambiguous Identity** | Display side-by-side discriminating keys (phone, serial, site, date), block silent overwrite, require deliberate confirmation (*"Use existing vs Create distinct"*). |
| **3** | **Offline / Weak / Flaky Signal** | Keep user input on screen (`U10`), persist local draft + idempotency key (`I5`), show explicit queued/retrying indicator, reconcile cleanly on reconnect without duplicate writes. |
| **4** | **Wrong Role / Unauthorised Deep-Link** | Deny at DB/API layer (`E11`, `E20`), render calm human copy naming the missing scope/role + safe exit route — zero leaked fields, zero raw `403` JSON dumps. |
| **5** | **Concurrent Edit (`409` Stale Version)** | Enforce optimistic version/ETag (`E12`), show *who* updated what and *when*, preserve user's unsaved form text, offer *"Reload latest & re-apply"* diff choice. |
| **6** | **Undo / Mistake / Superseding Correction** | Distinguish immediate pre-commit cancel from committed append-only records (`E5`): provide governed **superseding correction** flow recording actor + reason + link to prior row, never DB edits. |
| **7** | **Blank First-Run (`Empty` state)** | Explain purpose in 1 line, offer direct primary starter CTA (`U12`), render **zero** fake metrics or dummy names (`U9`). |
| **8** | **Slow Fetch / Dependency Timeout** | Show structural shimmer mirroring final layout (`U10`), enforce abort/cancel (`AbortController`) past budget, show non-blocking retry while keeping filter/form state intact. |

## 5. Six Compounding One-Way-Door Decisions (`E15`–`E23`, 15x Cost Multiplier)

Reversing any of these post-launch costs ~15x more than getting it right upfront (`software-design-lore.md`). **Lock all 6 in `prd.md` / `architecture.md` BEFORE schema/code:**

1. **DB Schema Boundaries & Engine (`E15`, `E20`):** Domain tables, ownership boundaries, and DB-enforced deny-by-default row-level security (`RLS`) — never rely on handler-layer `if` guards alone.
2. **External API Contracts, Idempotency & Webhooks (`E23`, `I5`–`I11`):** Stable operation-derived `Idempotency-Key` on every write, explicit external ID columns (`E2`, never overloaded as PKs), constant-time webhook signature verification, `Webhook-Id` dedup, persist raw payload first + return `200 OK` fast + process async, and fetch authoritative state unless contract dictates otherwise.
3. **Money & Bitemporal Time (`E3`, `E4`, `E18`):** Integer minor units (`bigint` paise/cents) + explicit ISO currency + separate tax fields + single rounding rule (never `float`); UTC `timestamptz` everywhere rendered local (`IST`), tracking both `effective_at` (world truth) and `recorded_at` (system ingestion) for retroactive HR/finance updates plus explicit India FY boundaries (`Apr–Mar`).
4. **Primary Key Strategy (`E2`, `E16`):** Ordered surrogate keys (`bigint` identity, `UUIDv7`, or `ULID`) to prevent B-tree write amplification — **ban random `UUIDv4` as clustered PKs**; business natural keys sit in unique-indexed alternate columns.
5. **Hard vs Soft Delete, Audit Ledger & Legal Erasure (`E5`, `E17`, `E19`, `E21`):** Declare per-entity delete semantics upfront (`soft delete` default with query filter + partial unique index `WHERE deleted_at IS NULL`, vs justified `hard delete` + external audit); keep immutable event payloads free of direct PII (or per-subject crypto-shred keys) and add schema upcasting for event evolution.
6. **Core State-Machine & Lookup Taxonomy (`E1`, `E1a`, `E12`, `E14`):** `xxyy SMALLINT` (`xx` = flow band, `yy` = state in tens, e.g., `0110`, `0250`), mutable lookup table `(code, alias, description, sort_order, active, effective_from)`, DB/API-enforced transition map with serialization. Reserve strings strictly for external standards (ISO codes, HTTP, MIME).

## 6. Universal Status / Lifecycle Vocabulary (One Product-Wide Canon)

Declare one shared lifecycle distinction across every entity (`manuf-product-design` §3b) so screens never invent colliding synonyms:
- **`Provisional`** *(draft / unverified)* · **`Active`** *(operational)* · **`Inactive`** *(paused/idle — still owned, still counted, reactivatable)* · **`Suspended`** *(held by rule/risk)* · **`Archived`** *(closed for new acts — historical truth, cost, and custody remain queryable)* · **`Superseded`** *(replaced by newer dated version via chain pointer, never overwritten)* · **`Purged`** *(scrubbed per legal erasure rule)*.
- **Three iron invariants:** (1) `Inactive != Archived` · (2) `Archived != Deleted/Purged` · (3) Renewals & corrections create a forward-linked chain, never mutate history.
- Track operational workstreams separately using only the **`U22` 6-colour + mandatory `PTG`** scheme (`Blue/Green/Yellow/Red/Grey/Black`, never mixing status palettes).

## 7. Governance Inside `prd.md`: Settled Decisions, `OQs`, `TRACE`, & Revisions

- **Settled Decisions vs Open Questions (`P9`, `P10`):**
  - `## Settled Decisions`: `| Decision ID | Choice & Plain Meaning | Reversal Cost (1W/2W) | ruled_by (the owner + Date) |` — log conversation rulings same day (`P10`).
  - `## Open Questions`: contiguous `OQn: <Exact question>? (Owner: <Name>, ETA: <YYYY-MM-DD>)` — never fill an undecided policy/number with hallucinated text (`P9`, `B7`).
- **`TRACE.md` Enforcement (`trace-check.py`):** Assign a stable ID (`C-01`, `R12-1`) to every approved upstream item, research finding, and decision. Carry it literally through `prd.md` -> `design/` -> `architecture.md` & `components/`. Any cut item requires `DROPPED at <stage>: <reason> — approved by the owner YYYY-MM-DD, decision: <file>` backed by `Approved: drop <ID> at <stage> by the owner <date>`.
- **Post-Lock Revisions Rule (`P8`, `walk-check.py`):** Append post-lock scope additions/changes under `## Revisions` with date + `ruled_by`. Because `walk-check.py` binds to `prd.md` SHA-256, edit -> re-walk affected boxes/roles -> update `walk/counts.json` cleanly.

## DO-CONFIRM Checks

- [ ] Problem cites Mom Test past behavior + `OST`; 4 big risks, appetite, `Non-Goals`, and `Tool-vs-System` recorded.
- [ ] Metric triplet (`Primary Outcome` + `Supporting` + `Counter/Guardrail`), `P90/P95` latency, cost-per-action, `10x` breakpoint, and `P11` adoption kit scoped.
- [ ] If AI exists: 5-part `AI Behavior Contract` (15–25 Golden Set + fallback/override UX + HITL threshold + `A27` redaction boundary) written.
- [ ] All 8 messy scenarios specified and wired into S3 prototype; all 6 one-way-door decisions explicitly settled (`15x` rule).
- [ ] Universal lifecycle vocabulary declared; Settled Decisions (`ruled_by`) separate from dated `OQn`; `TRACE.md` IDs synced.
