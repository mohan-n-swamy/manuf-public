<!-- rigor: small -->
# Station 3a — Filtering & Tables (`references/station-filtering-and-tables.md`)

> Bound by plain-English prose standards (P, C1–C6). Reuse UI/UX rule IDs (`U2`, `U4`, `U5`, `U6`, `U10`, `U12`, `U14`, `U18`, `U21`), `lenses/data-fluency/information-dashboard-design/patterns.md`, and `auteur/references/layout-spacing.md`.

## 1. URL-Backed State, Saved Views & Smart Defaults

- **URL is single source of truth:** Encode active view, facets, search query, date window, sort key/direction, and pagination cursor in URL query parameters (`?view=waiting&branch=BLR-1&q=ravi&sort=due_at&dir=asc&cursor=...`).
  - Hard reload (`qa-walk` `reload_persist`), browser Back/Forward, and pasted Slack/email links MUST restore the exact table slice.
  - Validate query params defensively on load: if a deep link references an archived filter value or out-of-scope branch, fall back safely to default scope with a plain inline banner — never blank-screen or 500.
- **Role-scoped defaults + 1-click presets (`U6`, `U7`):** Land each role on their immediate decision queue (`Waiting on me`, `Late today`, `My sites`) via top-bar preset pills instead of an unfiltered 10,000-row ledger. Pre-bind session-known scope (role, branch, city); never make users re-select their own branch (`U6`).
- **Saved views (for analytical/multi-filter screens):** Allow saving named filter+sort combinations (`My overdue tickets`) without cluttering the toolbar; always distinguish modified views (`Unsaved changes · Reset`) from saved defaults.
- **Active filter chips + context-preserving Reset:** Render every non-default filter as a keyboard-removable chip (`Branch: Bengaluru Central ×`) directly above the table. Provide a single `Reset filters` button whenever `active_filters >= 1` that clears user-added facets while **preserving primary route/scope context** (e.g. stays inside the current store or today's shift unless the user explicitly clicks `Show all`).

## 2. Search, Date Boundaries & Server-Side Pagination

- **Debounced search + exact ID/code + fuzzy matching:**
  - Debounce free-text typing `250–300 ms` and cancel superseded requests via `AbortController` so an older slow query can never overwrite newer results.
  - Support exact/prefix matching from `>= 1` char on structured identifiers (employee code `WK-1042`, ticket `#4812`, phone `+9198...`, PAN/asset tag) alongside `>= 2` char case/accent/typo-tolerant fuzzy search on names and descriptions.
  - Never clear the search input on zero results; let the user fix 1 typo immediately.
- **Honest UTC / IST date-range boundaries (`E4`):**
  - Store UTC `timestamptz`, display and filter in the explicit business timezone (e.g. `Asia/Kolkata`, labelled in the date-picker chip and export header).
  - Translate inclusive calendar dates (`From 2026-12-01` to `To 2026-12-01`) into half-open UTC intervals `[2026-12-01T00:00:00+05:30, 2026-12-02T00:00:00+05:30)` so `23:59:59 IST` records are never silently dropped and `00:00:00` midnight records are never double-counted.
- **Server-side pagination vs virtualized scroll + total-count honesty:**
  - Default to **server-side keyset/cursor pagination** (`limit <= 100` rows/page, default `25` or `50`). Never fetch unbounded `SELECT *` into client memory.
  - Use virtualized scroll ONLY for continuous live feeds/logs (`> 200` rows) where visual scanning dominates, and preserve keyboard navigation + `aria-rowcount` / `aria-rowindex`.
  - **Total-count honesty:** Display exact bounds (`1 to 25 of 28 records`) when exact count is cheap (`< 50ms`), or explicit bounded honesty (`Showing 1–50 of 1,000+ matching — refine filters`) when exact `COUNT(*)` is capped. Never show fake page counts or stale totals after a mutation.
- **Hard N+1 Ban (`qa-walk` `n_plus_one_bans`):** Never issue per-row `GET /items/:id/...` requests to populate table cells (e.g., placements, latest status, or history counts). Hydrate list rows via one batched API query (`?ids=...` or SQL join/CTE).

## 3. Column Hierarchy, Alignment, Sticky Chrome & Multi-Sort

- **Scannable alignment & typography (`Text For Lookup`):**
  - **Left-align** text, names, and descriptions.
  - **Right-align** numeric quantities, counts, percentages, and money (`E3`), always styled with `font-variant-numeric: tabular-nums` so decimal points and digits line up vertically.
  - **Monospace or tabular styling** for IDs, codes, phone numbers, and ISO dates/times.
  - **Units in the header, not every cell:** Write `Amount (₹)`, `Duration (min)`, `Distance (m)` in `<th>` once (repeat in cells only when rows carry mixed units).
- **Column priority & hairlines (`U2`, `U21`, `layout-spacing.md`):** Place primary identifier + canonical status (`U22`) in columns 1–2, primary decision facts next, and row action cleanly at the trailing edge. Move secondary metadata into the row detail drawer instead of building 22-column horizontal scrollbars. Separate rows with subtle hairlines and whitespace, never heavy boxed cell grids.
- **Sticky headers & key column:** Freeze `<thead>` on vertical scroll and freeze the primary identifier column on wide desktop tables (with a subtle edge shadow signaling horizontal scrollability).
- **Multi-sort + deterministic tie-breakers:**
  - Expose `aria-sort="ascending|descending|none"` on sortable headers; support secondary sort (Shift+click or Sort popover).
  - Every server `ORDER BY` MUST append a deterministic tie-breaker (`ORDER BY <sort_col> <dir>, id ASC`) so rows with equal timestamps/scores never duplicate or vanish across pagination boundaries.

## 4. Bulk Actions, CSV/Excel Import & Export Hygiene

- **Bulk selection (Page vs All-Matching — zero ambiguity):**
  - Header checkbox selects **only the visible page** (`"25 selected on this page"`). When more rows match, render an explicit inline opt-in banner: `"Select all 312 records matching current filters"`.
  - **Dry-run preview before mutation:** Bulk actions show exact impact (`"284 will be approved · 28 skipped (missing face ref / already closed)"`) before committing.
  - **Partial-failure recovery CSV:** When bulk mutations encounter per-row refusals (`409`/`422`), commit valid rows idempotently (or clearly report atomic rollback) and provide an immediate 1-click **Download failed rows CSV** containing row ID + plain error reason so operators fix and re-run only the failed subset.
- **Excel / CSV upload craft:**
  - Auto-map column headers case/whitespace/punctuation-insensitively (`Employee Code` -> `employee_code`), preview the first 10 parsed rows, and highlight missing required columns, unrecognized extra columns (warning, never silent drop), duplicate keys, and row-level schema errors BEFORE write.
  - Reject 0-byte, oversize, or wrong-MIME files inline with plain limits (`"Max 10 MB, .csv or .xlsx only"`).
- **CSV / Excel export hygiene (`U14`):**
  - Export strictly from the **active server-filtered query** (never silently export only page 1; if capped, state the cap explicitly).
  - Include context metadata (filename or cover header: `view`, `active_filters`, `scope`, `timezone`, `generated_at`).
  - **Formula-injection neutralization (MANDATORY):** Prefix any string cell whose first non-whitespace character is `=`, `+`, `-`, `@`, `\t`, or `\r` with a leading single quote (`'`) so Excel/Sheets cannot execute formulas on open.
  - Pair CSV data export beside every panel PNG download (`U14`).

## 5. Empty Recovery, Mobile Card Fold & Accessibility

- **Zero-results inline recovery:** When filters/search yield 0 rows, render inline inside the table body: `"No matches for <active chips / query>"` with 1-click `Reset filters` and `Broaden date/scope` — never a blank white box or error popup. First-run empty state teaches with a primary CTA (`U12`).
- **Responsive mobile card fold (`U5`, `U18` at `375–390px`):** Render desktop `<table>` and mobile scannable cards from the **same underlying data source** (`U18`). Each mobile card shows: top line (identifier + `U22` status pill), 2–3 key label/value pairs, and `>= 44x44px` tap actions — with **0px horizontal overflow** (`viewport-audit/sweep.py`).
- **Keyboard & screen-reader parity:** Semantic `<table>`/`<thead>`/`<th scope="col">` (or full ARIA grid roles), table `<caption>`/`aria-label`, keyboard row focus/activation (`Enter`/`Space`), and `aria-live="polite"` status region announcing result counts and sort changes (`"1 to 25 of 28 records, sorted by Late minutes descending"`).

## DO-CONFIRM Checks

- [ ] Filter/sort/search/page state round-trips through URL on hard reload and browser Back (`qa-walk` `reload_persist`).
- [ ] Debounced search aborts stale calls; date ranges use explicit timezone half-open intervals; server pagination uses deterministic tie-breaker (`<= 100`/page) with zero N+1 row fetches.
- [ ] Left-aligned text, right-aligned `tabular-nums`, units in headers, sticky `<thead>`/key column, and hairline rows.
- [ ] Bulk actions distinguish page vs all-matching, preview impact, and offer failed-row recovery CSV; exports neutralize `= + - @ \t \r` formulas.
- [ ] Filtered zero-results recovers inline; `390px` mobile folds cleanly to cards with `0px` horizontal overflow; keyboard + `aria-live` announcements work.
