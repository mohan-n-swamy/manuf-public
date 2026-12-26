<!-- rigor: small -->
# Station 3c — Reporting & Alerts (`references/station-reporting-and-alerts.md`)

> Bound by plain-English prose standards (P, C1–C6). Reuse `lenses/data-fluency/GUIDE.md` (`OMTM`, `Information Dashboard Design`), UI/UX rule IDs (`U7`, `U8`, `U14`, `U22`), plus engineering reference (*Single-Receiver & Burn-Rate Alerting*) and `ui-ux-ref` (*5-State + HAZOP*).

## 1. Role, Decision-Rights & Single-Screen Discipline

- **1 Role + 1 Decision-Rights Contract per View:** Every dashboard or report declares:
  1. **Owning role** (exact persona who acts on it) and **1 named exception receiver** for escalations.
  2. **Cadence** (`Real-time Operational`, `Daily Tactical`, `Weekly/Monthly Analytical`, or `Quarterly Strategic`).
  3. **Decision authority:** The exact action(s) that role is empowered to take on seeing a red/yellow metric (`Approve`, `Reassign`, `Escalate`, `Pause rollout`). Never dump unactionable telemetry onto a role that cannot act on it.
- **Measure density caps (`Simultaneity of Vision`, `U7`):**
  - Organize each reporting view around **6–7 Critical Success Factors (CSFs)** with **2–3 prime measures** (executive summary) or **5–10 exception measures** (operational command screen) visible together on **1 screen** without tab-hopping.
  - ***What* on screen, *why* behind 1 click:** Show the answer, target/baseline delta, and trend above the fold (`U7`); put record-level proof (`MEASURE.records`) 1 click away via filtered drill-down (`Click The Data`).
- **Mandatory Counter-Metrics Pairing (Goodhart's Law Guard):** Every headline KPI MUST sit beside its balancing guardrail metric on the same view so gaming A cannot silently degrade B (e.g., *Tickets closed/day* <-> *48h reopen rate*; *Onboarding approval speed* <-> *Audit defect rate*; *Auto-approved check-ins* <-> *Out-of-fence false-accept rate*).

## 2. Management by Exception & SPC Signal-vs-Noise Filtering

- **Hide in-tolerance noise (`Highlight Scarcity`):** Fold healthy, on-track rows into calm summary counts (`"138 of 142 posts covered"`) and surface ONLY variances, ageing queues, breached SLAs, and forecast breaches (`Yellow`/`Red` with `PTG`, `U22`).
- **SPC Common-Cause vs Special-Cause Discipline:**
  - Never alert or trigger management tampering on single-point random daily jitter (**common-cause variation**).
  - Lock Statistical Process Control (`CL`, `UCL`, `LCL`) limits only after a verified stable baseline (`N >= 20–30` subgroups or `>= 300` events) and flag **special-cause signals** (point outside `3σ`, 7–8 consecutive points on one side of centreline, 6+ monotonic trend points, or multi-window **burn-rate forecast breach** before SLA exhaustion).
- **Blameless early-flagging design:** Frame exception queues and alerts around **blockers and Path to Green (`PTG`: action, owner, target date)** — never shaming individual leaderboards. People must be rewarded for flagging risks early rather than hiding red status until a customer feels it.

## 3. 5-Channel Notification & Escalation Decision Matrix

Choose the lowest-interruption channel that matches urgency, actionability, and user context (Google SRE **Urgent + Actionable + Real** test + Apple **in-app suppression**):

| Channel | When to Use | UX & Delivery Contract | Hard Bans |
|---|---|---|---|
| **1. Dedicated Screen / Queue** | Routine work waiting, SLA ageing, daily exception triage | Sorted queue on role Home (`U7`) with 1-click resolution + `MEASURE.records` drill-down. | Never send push/SMS for routine queue items. |
| **2. Inline Indicator** | Persistent degraded state (offline queue, stale data feed, partial sync, read-only mode) | Non-blocking contextual pill/banner naming what is degraded, since when, and who owns recovery. | Never hide degradation behind silent stale numbers. |
| **3. Inline Validation / Refusal** | Synchronous input error or domain refusal (`must_not`, RBAC, `409` stale version) | Anchored directly to the control/form (`sheet.lines.wrong`); blocks write (`0` HTTP mutations); preserves input. | **HARD BAN on disappearing error toasts** (toasts allowed ONLY for trivial positive feedback like `"Copied"`). |
| **4. Digest or Ticket** | Actionable non-urgent (`> 4h` SLA) rollups, daily/weekly summaries, batched reminders | Scheduled batch (`Push` stage) linking directly to URL-backed filtered slice; **suppress external push/email when user is actively viewing that screen in-app**. | Never send 20 separate emails when 1 morning digest suffices. |
| **5. Real-Time Urgent Alert** | Passes ALL 3 SRE tests: **Urgent** (minutes matter: safety, money loss, imminent SLA **forecast breach**), **Actionable** (runbook + inline action `U8`), **Real** (special-cause verified) | Route to **1 named receiver** (`reporting-ref` — group-channel blasts drop attention ~30% per duplicate); apply upstream root-cause inhibition (suppress child symptom storms); include inline action (`U8`). | Never blast unowned alerts into group channels; never page on common-cause noise. |

## 4. Dedup, Cooldown, Escalation, Freshness & Total Reconciliation

- **Anti-storm alert hygiene:**
  - **Dedup key:** Collapse duplicates by `(entity_id, rule_id, incident_window)` so a flapping sensor/job updates 1 open alert instead of firing 50 messages.
  - **Cooldown & reminder ladder:** Enforce a cooldown window after resolution; run a bounded escalation ladder (`T+0` named primary -> `T+30m` reminder -> `T+60m` escalate to named backup/manager, then stop).
  - **Ack / Snooze / Resolve:** `Acknowledge` silences re-paging while keeping the item visibly open in the queue; `Snooze` requires a bounded duration + written reason; `Resolve` records cause, action taken, and actor in append-only audit history (`E5`).
- **Data freshness, staleness & cutoffs (`IST` / `UTC` honest):**
  - Display `Data as of YYYY-MM-DD HH:MM IST` + refresh cadence + cutoff definition (`"Closed shifts up to 23:59 IST"` vs `"Live rolling"`) in every report header and `U14` PNG caption.
  - Automatically surface an inline **Stale Data warning pill** whenever pipeline lag exceeds SLA (e.g., `> 15 min` on live ops boards, `> 24 h` on daily rollups) so leaders never make decisions on silently frozen numbers.
- **Summary <-> Detail Total Reconciliation (Zero Mystery Drift):**
  - Clicking any summary KPI tile (`Pending: 12`, `Shortage: 4`) MUST open the detail view using the **exact same filter predicate, scope, and timezone cutoff** so `summary_count === drilldown_total`.
  - If intentional deduplication or exclusions cause counts to differ (e.g., 12 events across 9 unique staff), display the explicit reconciliation line inline (`"12 open events across 9 staff"`).
- **Quarterly Rule & Signal Pruning (`< 1x/quarter`):**
  - Instrument every alert rule and dashboard widget with `owner`, `receiver`, `fires_90d`, `acted_pct`, and `dismissed_pct`.
  - Quarterly audit MUST retire or demote any alert rule that fires **`< 1x/quarter`** (dead maintenance burden / untested threshold) or has **`> 50%` dismiss-without-action rate** (alarm fatigue).

## DO-CONFIRM Checks

- [ ] View declares 1 owning role, 1 exception receiver, cadence, decision authority, and paired counter-metric.
- [ ] Single screen stays within `6–7 CSFs` / `2–3` prime or `5–10` exception measures; healthy noise folded; SPC separates special-cause from common-cause jitter.
- [ ] All notifications follow the 5-channel matrix: zero disappearing error toasts, in-app suppression on digests, 1 named receiver + dedup/cooldown/escalation on urgent alerts.
- [ ] Header & `U14` exports show `Data as of <IST>` + cutoff + staleness warning; summary KPI counts reconcile 1:1 with drill-down totals.
- [ ] Every alert rule tracks fire/action rates for quarterly pruning (`< 1x/quarter` retired); all `Yellow`/`Red` items carry `PTG` (`U22`).
