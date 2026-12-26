<!-- rigor: small -->
# Click-by-Click QA Protocol (`qa-walk`)

Structured click-by-click, screen-by-screen browser QA for `/manuf` Stage 5 and standalone `/manuf-qa --walk`. Mandatory for any UI, route, or auth change; skip only for docs-only or headless pure-library changes.

## 1. 80/20 Architecture (No 1,000-Line Brittle Scripts)

- **80% Declarative Manifest (`.qa/qa-manifest.json`):** Pure JSON data. **Zero control-flow DSL** — `qa-walk-runner.mjs` hard-fails (`computed_grade: "F"`) if any step or op contains `if`, `else`, `elif`, `for`, `while`, `loop`, `switch`, `case`, `eval`, `code`, `script`, `fn`, `condition`, or `branch`.
- **20% Thin Hook Module (`.qa/qa-hooks.mjs`, <= 150 LOC):** Single file exporting named async functions ONLY for non-declarative glue: booting `blank`/`seeded` test envs, minting auth sessions, out-of-band triggers (sync/webhook), and read-only DB assertions (QA scripts NEVER write SQL). Every referenced `auth_hook`, `hook`, or `db_assert_hook` is verified against the named exports of `.qa/qa-hooks.mjs`.
- **Ban on rogue browser scripts:** `qa-walk-runner.mjs` scans the repo for any `.js`/`.mjs`/`.cjs`/`.ts`/`.tsx` file importing `playwright`, `playwright-core`, `@playwright/test`, or `puppeteer` outside `.qa/qa-hooks.mjs`, `viewport-audit/`, `playwright.config.*`, and explicit `allowlisted_scripts[]` (globs supported). Any un-allowlisted script fails the run (`computed_grade: "C"`).

## 2. Scaffold & Coverage Diff

Generate `.qa/qa-manifest.json` + stub `.qa/qa-hooks.mjs` from existing build artifacts instead of hand-authoring boilerplate:

```bash
python3 <skills-dir>/manuf-qa/scripts/qa-walk-init.py <repo-or-pack> \
  [--map walk/map.json] [--zen-flow zen-flow/] [--routes web/src/router.tsx --routes 'web/src/routes/**/*.tsx'] [--design design/]
```

Derivation: `map.json#people` -> `roles[]`; `map.json#screens` + router globs (merged on `screenId`) + `design/*.html` -> `screens[]` (`:param` normalized to `{{param}}`); `zen-flow/*/inventory.json#scratch` -> `steps[]`; `map.json#must_not` -> refusal steps + `global_oracles.forbidden_text_regex`.

**Mandatory Coverage Diff (runs even in `--validate-only`):**
1. Router files (`meta.routes_files[]` / `meta.routes_file`) -> every route must exist in `screens[].route` (or `coverage_waivers.routes[]`).
2. `map.json#people` (`meta.map_file`) -> every role must exist in `roles[].id` (or `coverage_waivers.roles[]`).
3. `map.json#must_not` -> every ID must appear in `steps[].covers_must_not[]` (or `coverage_waivers.must_nots[]`).
Any uncovered route, role, or `must_not` yields `coverage_gaps > 0` and caps `computed_grade` at `C`.

## 3. Three Core Oracles First, Then Full 7-Oracle Matrix

Evaluate the **3 core oracles** first — they catch the production defects unit tests and static design-QA miss:

| # | Oracle | Binary Pass Condition | Fail Severity |
|---|---|---|---|
| **1** | **Refusal & Negative RBAC** | Client refusal (`zero_writes: true`) sends **0** non-GET HTTP calls and renders refusal text; every `(screen, denied_role)` renders denial/redirect (zero privileged controls) AND `denied_expect.api_probe` returns `403`/`404` (never `200`). | `P0` (RBAC leak) / `P1` (bad write) |
| **2** | **Broken Runtime & Blank Install** | `0` `pageerror`, `0` `console.error`, `0` unexpected HTTP `>=400` (outside `expect_status`), every visible `<img>` has `complete && naturalWidth > 0`, `blank` (unseeded) install completes without auth bounce or brick. | `P0` (crash/5xx/brick) / `P1` (broken media) |
| **3** | **Forbidden & Dummy Copy** | `0` hits in rendered `body.innerText` on `undefined`, `NaN`, `[object Object]`, `lorem`, `sampleData`, `fakeUser`, `TODO`, bracket placeholders (`[site supervisor's email]`), or domain bans from `must_not`. | `P0` |
| **4** | **Reload Persistence** | Every mutating step (`kind: "action"`) executes `page.reload()` and re-asserts persisted DOM state (`reload_persist`) + optional read-only `db_assert_hook`. | `P0` |
| **5** | **N+1 & API Budget** | `0` violations of `global_oracles.n_plus_one_bans` (e.g. per-row fetches instead of batch calls); every declared `api_writes[]` observed with matching status. | `P1` |
| **6** | **Viewport, Theme & Visuals** | Reuses `viewport-audit/sweep.py` (`320..1920px`, exit 0 — never duplicate width measurement); captures `390x844` (`mob`) + `1440x900` (`desk`) in `light` + `dark` (`<step_id>-<screen>-<slug>-<role>-<vp>-<theme>.png`); flags byte-identical `light`/`dark` PNGs; writes `fail-<step_id>-<role>.png` + `.txt` on failure. | `P1` (overflow/theme) / `P2` (copy drift) |
| **7** | **Logs & Tree Binding** | Local server log has `0` error lines; `.qa/qa-walk-report.json` binds `commit_sha` + `product_tree` SHA-256 (excludes `.qa/` and top-level `launch/` so committing stamps/launch docs stays green, while ANY committed or uncommitted product edit turns red). | `P0` (stale/dirty) |

## 4. Torture Playbook (Mandatory Scenarios for Real Apps)

Every non-trivial product walk MUST cover these defect classes wherever applicable (explicitly waive with reason in `not_verified[]` if hardware/external):

1. **Multi-Role & Multi-Tenant Negative RBAC Matrix:**
   - Test every privileged route and API mutation across: (a) unauthorized role (`worker` hitting `/admins`), (b) cross-tenant/cross-branch peer (`North supervisor` fetching `South` worker ID directly via URL or `GET /v1/records/:id`), (c) tampered write body (`role: "owner"` or foreign `org_id` injected in JSON), and (d) stripped/expired session cookie.
   - Require: `403`/`404` status (never `200`, never `500`), zero record details or cross-tenant counts leaked in response body or `audit_entry`, and zero privileged action buttons rendered.
2. **Destructive & Idempotency Torture Tests:**
   - **Double-click submit:** trigger rapid double-click on Create/Approve/Pay CTAs -> assert submit locks immediately (`disabled`/in-flight) OR idempotency key yields **1** created/mutated row (never 2).
   - **Refresh mid-submit / Back-button replay:** reload or click browser Back right after `POST` -> verify clean idempotent landing state without duplicate write or broken form.
   - **Cancel / Undo / Superseding correction:** cancel mid-wizard leaves 0 partial rows; correction/reversal creates a superseding/audit record (`status` vocabulary: `inactive != archived != deleted`).
   - **Soft-delete & Archive visibility:** deleted/archived item vanishes from active lists & pickers, yet historical audit trails and linked reports still render cleanly without `404` or `undefined`.
3. **Timezones, Calendars & Clock Boundaries:**
   - Pin `meta.frozen_clock` to boundary instants: **IST/UTC midnight split** (`2026-12-25T18:15:00Z` = `23:45 IST` vs `2026-12-25T18:45:00Z` = `00:15 IST +1 day`), **month-end** (`30`/`31`), and **leap-day** (`2028-02-29`). Verify server date grouping, SLA timers, and daily rollups agree with display timezone.
   - **Future-timestamp refusal:** entering a date/time `> now` on past-event forms must fail client validation with `0` HTTP mutations.
4. **Concurrent Edit & Optimistic Locking (`409 Conflict`):**
   - Open the same entity in two contexts (`ctxA`, `ctxB`). `ctxA` saves v1 -> v2. `ctxB` submits stale v1 -> MUST receive `409` (never silently overwrite `ctxA`), preserve `ctxB`'s unsaved draft text, and offer reload/diff recovery.
5. **File Upload & Export Torture Suite:**
   - Test: `0`-byte file (rejected cleanly), oversize file `> limit` (rejected before hang), spoofed extension/MIME (`.txt` renamed `.pdf` or `.sh` renamed `.png` rejected by magic-byte check), unicode/spaces/quotes in filename (`rōle "copy" (1).png`), and fake camera stream (`--use-fake-device-for-media-stream`).
   - **CSV/Excel formula injection:** seed a field starting with `=1+1`, `+CMD`, `-1`, `@SUM`, export CSV, and verify cells are escaped/prefixed (`'`) so spreadsheets never execute formulas.
6. **Cold-Start (`blank`) vs Realistic Scale (`1,000+` Rows):**
   - **Blank DB (`blank`):** zero rows, zero demo seed — verify onboarding/first-run guidance appears cleanly (no auth bounce, no crash, no disabled mystery buttons).
   - **Scale (`1,000+` rows seeded):** verify server pagination (page 1 -> page 2 -> back), filter + sort latency, `0` N+1 per-row queries, and exact arithmetic reconciliation between summary KPI cards and filtered/paginated totals.
7. **Dynamic `prefers-color-scheme` Listener & Dark/Light Parity (Prevents Live `/login` Theme-Mismatch Defects):**
   - Test BOTH cold-loading in `dark`/`light` AND toggling OS `emulateMedia({ colorScheme })` dynamically without page reload (plus explicit in-app theme toggle if present).
   - Assert: (a) `light` and `dark` screenshots are NOT byte-identical (`theme_parity` check), (b) inner cards/modals/inputs switch surface tokens (never hardcoded `#FFFFFF` cards on a dark `<html>` shell), and (c) brand logos swap dark/light variants (`naturalWidth > 0`) with readable contrast.
8. **Keyboard-Only, Cognitive Walkthrough & WCAG 2.2 AA Checks:**
   - Traverse primary journeys using **keyboard only** (`Tab`, `Shift+Tab`, `Enter`, `Space`, `Escape`): zero keyboard traps, modal focus trapped inside open dialog and restored to trigger on `Escape`, visible focus ring (`2.4.13`), Focus Order (`2.4.3`), and Focus Not Obscured by sticky headers/footers (`2.4.11`/`2.4.12`).
   - Verify Target Size (`2.5.8` >= `24x24` CSS px; mobile `2.5.5` >= `44x44`), drag-and-drop single-pointer alternative (`2.5.7`), `aria-live` status announcements (`4.1.3`), and inline `Empty`/`Loading`/`Error` states that preserve typed input without disappearing error toasts.

## 5. Real-App Execution Mechanics

- **Semantic locators & portals/modals:** Locate ONLY via `getByRole`, `getByLabel`, `getByText`. For React/Radix/MUI portals and modals, query at **page root** (`page.getByRole('dialog')`), never scoped inside the triggering button/row.
- **Seeded sessions + real login proof:** Use fast `auth_hook` session minting for bulk role walks, PLUS one dedicated real UI login step (`kind: "auth"`) proving sign-in form, OTP/password/CSRF, cookie flags, and `returnTo` redirect end-to-end.
- **Offline IndexedDB + server sync:** `{ "op": "set_offline", "value": true }` -> act -> assert queued UI -> `{ "op": "set_offline", "value": false }` -> wait for sync `200` -> `page.reload()` -> assert server-persisted state.
- **2-context SSE / live-update barrier:** Keep observer (`context: "web"`) and actor (`context: "phone"` or hook) open together; trigger write in actor, assert observer DOM updates **without reload**.
- **Dynamic vars & justified masks:** Interpolate `{{var}}` from captures/env; mask dynamic clocks/avatars ONLY via `mask_selectors: [{ selector, reason }]` (empty reason fails validation).

## 6. Flake Triage, `not_verified[]`, Derived Grade & Evidence Integrity

- **`flaky != green`:** A step failing attempt 1 and passing on retry is flagged `flaky: true`, caps `computed_grade` at **`B`**, and exits `1`.
- **Flake root-cause triage playbook:** When a step flakes, diagnose (1) missing `waitForResponse`/API settle, (2) animation/transition race, (3) non-deterministic clock/order, or (4) shared test-DB pollution. **NEVER** fix a flake by adding `sleep`/`waitForTimeout`, increasing retries, or relaxing assertions.
- **`not_verified[]` rules:** Every unverified external boundary (real IdP OAuth, external webhook/Slack/SMS, physical camera/GPS, prod-only DNS/cron) MUST be declared with non-empty `owner`, `reason`, `manual_check`, and `severity` (`P0|P1|P2|P3`). Missing `owner`/`manual_check` -> `P0`. Any `P0` in `not_verified[]` -> **hard cap `C` (blocks merge & deploy)**.
- **Derived `computed_grade` (never self-typed):**
  - `F` — invalid schema, control-flow DSL key, or `0` executed steps in `run` mode.
  - `C` — any `P0`/`P1` (incl. `theme_parity`), `failed > 0`, `p0_not_verified > 0`, `coverage_gaps > 0`, or `unallowlisted_scripts > 0`.
  - `B` — `flaky > 0`, any `P2`, or `--validate-only`.
  - `A` — live `run`, `0` failed/flaky/gaps/unallowlisted/`P0-P2`.
  - `A+++` — `A` on `env=prod` (or live-probed `staging`) with `0` `P3` and clean `viewport-audit/sweep.py` (`overflow_sweep.enabled !== false`).
- **Evidence integrity (`product_tree` SHA-256):** Sorted POSIX paths of tracked + untracked non-ignored files excluding `.qa/`, top-level `launch/`, `.git/`, `node_modules/`, `__pycache__/`; outer SHA-256 over `<rel>\0<file_sha256_hex>\n`. Any P0/P1 code fix changes `product_tree` -> re-run failed journey + full smoke on new `HEAD`, then stamp via `--from-report`:

```bash
node <skills-dir>/manuf-qa/scripts/qa-walk-runner.mjs specs/NNN/.qa/qa-manifest.json --repo . --validate-only
node <skills-dir>/manuf-qa/scripts/qa-walk-runner.mjs specs/NNN/.qa/qa-manifest.json --repo .
bash manuf/scripts/manuf-qa-stamp.sh write manuf-qa specs/NNN A --env=local --from-report=specs/NNN/.qa/qa-walk-report.json
```
