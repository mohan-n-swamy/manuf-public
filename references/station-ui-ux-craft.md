<!-- rigor: small -->
# Station 3 — UI & UX Craft (`references/station-ui-ux-craft.md`)

> Bound by plain-English prose standards (P, C1–C6). Reuse UI/UX rule IDs (`U0`–`U13`, `U22`), `auteur/references/layout-spacing.md`, and `manuf-qa/viewport-audit/sweep.py`. Never hand-roll UI (`U1`, `U1f`); generate in Claude Design into the active kit (`U0`), vendor into `design/` (`U1c`), and implement pixel-and-token faithfully (`U13`).

## 1. OOUX / ORCA Before Any Layout

Model the domain structure BEFORE drawing a single box or screen — layout is the *last* step:

1. **Objects (O):** Name the 3–7 core domain nouns users think in (e.g., `Store`, `Ticket`, `Shift`, `Asset`, `Inspection`). Each object gets **one** canonical card/summary shape and **one** detail view across the entire app (ban duplicate incompatible representations of the same noun).
2. **Relationships (R):** Map exact cardinality (`1:1`, `1:N`, `M:N`) between objects. Nested `1:N` children render inline inside the parent detail drawer/page instead of spawning orphan sibling pages.
3. **CTAs (C):** Bind every state-changing action to the object + role + state where it is valid (`Role x Object x State -> Allowed CTAs`). If a role cannot perform a CTA, omit or clearly explain the lock — never show a clickable button that fails with a surprise `403`.
4. **Attributes (A):** Sort each object's attributes by **forced ranking** for the persona's next decision:
   - **L1 (Above the fold / card):** Identifier + canonical status (`U22`) + the 1–3 facts that drive the immediate decision (`U7`).
   - **L2 (Progressive disclosure — drawer / expandable section):** Supporting evidence, secondary fields, and related objects.
   - **L3 (Collapsed `<details>` / History tab):** Audit trail, raw IDs, system timestamps, definitions (`U2`).
5. **`U6` Zero-Redundant-Ask Test:** Audit every form field: *"Could the system already know this from session, shift, branch, HR, or parent object?"* If yes, **delete the field** (do not merely pre-fill an editable box). A well-crafted operational form carries usually 1–2 human choices and 1 plain reason.

## 2. All 5 UI Stack States (Designed Inline, Never Afterthoughts)

Every fetching or interactive surface MUST design all 5 states (`U10`, `U12`) in the prototype and vendored pack:

| State | Sub-cases & Exact Contract |
|---|---|
| **1. Ideal** | Populated with **realistic data density** (long names, multi-line Indian addresses, 6-digit amounts, edge timestamps — never 2-word toy copy). |
| **2. Empty** | Split into **3 distinct surfaces**: (a) **First-time / cold-start:** explains purpose + 1 primary teaching CTA (`U12`, e.g. FieldApp blank-install phone setup guide); (b) **Cleared / inbox-zero:** calm confirmation (`"All 14 items reviewed"`) + next useful link; (c) **Filtered zero-results:** names active filter chips + inline `Reset filters` / `Broaden scope`. Never show bare `"No data"`. |
| **3. Partial** | Missing optional photos/fields show clean muted fallbacks (never `undefined`, `NaN`, or broken `<img>`); role-masked commercial fields show intentional masked tokens; offline/degraded queues show a persistent contextual banner naming queued count and sync state. |
| **4. Loading** | `< 100 ms`: render immediately (no spinner flash). `100 ms–1 s`: layout-mirroring skeleton matching exact row/card heights (`CLS < 0.1`) or optimistic UI for reversible toggles. `> 1 s`: inline progress label (`"Saving approval…"`). `> 10 s`: explicit slow-load / timeout banner with `Retry` + `Cancel` (never spin forever). |
| **5. Error** | Inline at the failing surface/control, preserving all user input. Copy states **what failed + why in plain English + exact recovery action** (`Retry`, `Reload latest`, `Contact <owner>`). Zero raw HTTP codes, stack traces, or DB constraint names. **Ban disappearing error toasts.** |

## 3. Statecharts, Sacred Input & Real-World Interaction Safety

- **Explicit async statecharts:** Model every mutation as a finite state machine: `idle -> submitting -> success | conflict_409 | offline_queued | error`.
  - On `submitting`: disable trigger (prevent double-submit), show inline busy label, attach an idempotency key (`Idempotency-Key`), and abort superseded reads via `AbortController`.
  - On `conflict_409`: show what changed remotely and offer `Reload latest` or explicit merge — never silently overwrite another operator's edit.
  - On `offline_queued`: persist payload in IndexedDB, show `"Saved on phone — will sync when online"`, replay idempotently on reconnect, and verify persistence after reload.
- **Sacred user input:** NEVER wipe typed form fields, filters, uploaded previews, or scroll position on validation errors, network hiccups, or `401` session refresh. Warn before navigating away from dirty forms (inline guard + `beforeunload`).
- **Destructive actions:** Prefer **reversible Undo** (soft-delete / archive / superseding correction per `E5`) over confirmation popups. For genuinely irreversible actions (e.g. employee exit, permanent role end), require explicit reason + named target confirmation (`"End role for Alex Rivera"`), never generic `"Are you sure? [OK]"`.

## 4. Posture, Mobile Thumb-Zone & Dynamic Light/Dark Parity

- **Posture split (`U4`, `U5`):** Design **lean-back mobile (`375–390px`)** and **lean-forward desktop (`1440px`)** as distinct postures over the same data, never a shrunken desktop grid.
  - **Mobile thumb-zone:** Place primary action buttons, navigation tabs, and submit bars in the lower comfortable thumb arc (sticky bottom bar or bottom sheet, respecting `env(safe-area-inset-bottom)`). Move destructive actions (`Delete`, `Exit`, `Reject`) out of accidental-tap edges.
  - **Viewport sweep:** Every screen must pass `viewport-audit/sweep.py` (`320–1920px`, `0px` horizontal overflow, zero clipped text/controls).
- **Light/dark token discipline & dynamic listener:**
  - **Design system wins style; product pack wins meaning:** Pull ALL surfaces, inks, borders, shadows, and elevation strictly from vendored kit tokens (`var(--*)`, `U0`/`U2`). Product domain semantics (e.g. `U22` status colours) never collide with decorative accents.
  - **Every surface must theme — no exceptions:** Login cards, portals, modals, tooltips, charts, and brand logos MUST switch surfaces and assets cleanly between `light` and `dark`. Hardcoded `#FFFFFF` cards or light-ink SVG logos on dark backgrounds (observed live on Acme Ops `/login` dark mode) are defects.
  - **Dynamic `prefers-color-scheme` listener (MANDATORY):** Never read `matchMedia('(prefers-color-scheme: dark)')` only once at app mount. Subscribe to `matchMedia.addEventListener('change', ...)` when user preference is `system`, AND immediately update `<html data-theme>` + theme-bound logo assets without requiring a page reload.

## 5. Cognitive Walkthrough & WCAG 2.2 Interactive Checklist

Run the **4 Cognitive Walkthrough questions** on every primary task BEFORE locking the design (`U3`):
1. Will the persona naturally try to achieve the right effect at this step?
2. Will they immediately notice the right control is available (without hunting menus)?
3. Will the label/affordance clearly link that control to their goal (zero internal jargon)?
4. Once clicked, will they immediately see clear confirmation of progress toward completion?

**WCAG 2.2 AA+ Interactive Gate (mandatory on every shipped surface):**
- **`2.4.3` Focus Order:** DOM order matches visual reading order; opening a dialog/drawer traps focus inside the portal and returns focus to the triggering element on close (`Escape` closes).
- **`2.4.11` / `2.4.12` Focus Not Obscured:** Sticky headers, bottom bars, and banners NEVER cover the currently focused element (`scroll-margin-top` / `scroll-margin-bottom` applied).
- **`2.4.13` Focus Appearance:** Visible `:focus-visible` ring (`>= 2px` solid perimeter, `>= 3:1` contrast against both inner and outer adjacent colors). Never write `outline: none` without a compliant replacement.
- **`2.5.7` Dragging Movements:** Every drag-and-drop, slider, or Kanban reorder MUST provide a single-pointer button/menu + keyboard alternative.
- **`2.5.8` & `2.5.5` Target Size:** Minimum `24x24px` (WCAG AA) for dense desktop controls with clear spacing; minimum **`44x44px`** (AAA / mobile primary touch targets) on phone screens.
- **`4.1.3` Status Messages:** Async confirmations, filter counts, and save banners use `role="status"` / `aria-live="polite"`; blocking errors use `role="alert"` / `aria-live="assertive"` without stealing keyboard focus.
- **`1.4.3` & `1.4.11` Contrast:** `>= 4.5:1` for normal text, `>= 3:1` for large text (`>= 18pt` / `14pt bold`) AND `>= 3:1` for inputs, borders, icons, focus rings, and chart strokes — verified in **both** light and dark modes.

## 6. Micro-Interactions, Calm Delight & Concrete Anti-Slop Bans

- **Delight = calm clarity:** Transitions (`150–250ms`, ease-out) explain spatial state transitions (drawer slide, row highlight on live SSE update, inline check confirmation). Always honour `prefers-reduced-motion: reduce` (instant state swaps, zero parallax/bounce).
- **Hard Anti-Slop Bans:**
  - Zero generic purple/indigo AI gradients, decorative glassmorphism, or gratuitous card-inside-card nesting (`U2`).
  - Zero two-decker pages (static `.dc.html` mockup stacked above a `live-panel-*` form — blocked by `manuf-qa/checks.py`).
  - Zero icon-only buttons without accessible labels (`aria-label` + visible tooltip/text).
  - Zero unrendered placeholders (`[site supervisor's email]`, `lorem`, `undefined`, `[object Object]`) or dummy KPIs (`U9`).
  - Zero celebratory confetti/animations on routine operational or clinical workflows.

## DO-CONFIRM Checks

- [ ] Core objects, relationships, CTAs, and forced-ranked attributes (ORCA) agreed before layout; `U6` redundant fields deleted.
- [ ] All 5 UI states (`Ideal`, 3 `Empty` variants, `Partial`, timed `Loading`, inline `Error`) designed; user input preserved on failure.
- [ ] Async statechart handles double-submit, `AbortController`, `409` conflict, and offline queue cleanly.
- [ ] Dynamic `prefers-color-scheme` listener works live (incl. login card, portals, and brand logos); zero hardcoded white cards in dark mode.
- [ ] WCAG 2.2 (`2.4.3`, `2.4.11–13`, `2.5.7–8`/`2.5.5`, `4.1.3`, `1.4.3`/`1.4.11`) and `320–1920px` sweep pass with zero anti-slop hits.
