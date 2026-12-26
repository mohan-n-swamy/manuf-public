<!-- rigor: small -->
# Station 3d — Screen Design (`references/station-screen-design.md`)

> Wraps the bundled specialist skill `/auteur` — never squashes or duplicates it. Load `/auteur` craft references on demand: `frontend-taste.md`, `layout-spacing.md`, and `learn-taste.md`.

## 1. Entry Precondition: Surviving Screens Only (Post-`cut.py`)

- **Never design screens before `cut.py` passes.** Screen design runs strictly on the **surviving places** left after Station 1–2 cuts (`places <= 3` before delight, `<= 5` total, `<= 7` inputs/place, `nav <= 7`). Drawing cut screens wastes design tokens and re-introduces deleted bloat.
- **Kit selection & named surface project (`U0`, `U1a`, `U1c`):**
  - Choose **your brand kit vs **Default Theme kit** (everything else, plus all working docs) by **audience** before generating a single artboard.
  - Create a dedicated dated surface project (`YYYY-MM-DD-<project>-<surface>`) inheriting the active kit — never leave default `auteur *` names and never dump product screens into the kit project itself.
  - Write `TASTE-BRIEF.md` (dials from `frontend-taste.md`) and `ui-flow.md` before generation.

## 2. Claude Design Prompt Audit (`A..E` — Run Before Every Generation)

Every prompt sent to Claude Design (`https://claude.ai/artifacts/design`) MUST pass all 5 checks:

| Gate | Requirement | Prevents |
|---|---|---|
| **A. Kit & `_ds/` Binding** | Name the inherited kit (`U0`) and bind all surfaces/inks/type/radii to `_ds/` design-system tokens (`var(--*)`). **Design system wins style; product pack wins domain meaning** (canonical `U22` status colours never collide with decorative accents). | Parallel hand-rolled CSS (`U1`/`U1f`), token drift, colour collisions (`U2`). |
| **B. Blast-Radius Line** | Include an explicit **`Create ONLY: <exact screen IDs & artboard names>`** boundary line + explicit `Must-not` exclusions from `map.json`. | Surprise bonus pages, duplicate modals, invented nav links. |
| **C. Real-Data Density & Honest Figures** | Feed realistic domain records (long Indian names, multi-line addresses, real INR/count ranges, edge timestamps). Mark any unknowable/unwired figure as an honest empty state (`—` / `Not yet wired`). | Toy 2-word mocks, `Lorem ipsum`, fake `99.9%` metrics (`U9`), `[site supervisor's email]` placeholders. |
| **D. 5 UI Stack States + 5–8 Messy Nuances** | Do **NOT** draw Ideal-only boards. Explicitly depict `Empty` (first-time teaching CTA `U12` + filtered zero-results), `Loading` skeleton, `Partial`/offline-queued, inline `Error`/refusal, AND the PRD's 5–8 messy real nuances (near-match block, `409` conflict, permission-masked view, partial upload, blank first-run, undo/correction). | Unhandled states improvised poorly by coding agents at build time (`U10`). |
| **E. Dual Posture & Dual Theme** | Generate **`390px` mobile** AND **`1440px` desktop** artboards matching each screen's declared posture (`U4`/`U5`) in **both `light` AND `dark`** themes — explicitly covering login cards, portals/modals, tooltips, charts, and theme-appropriate brand logos (dynamic `prefers-color-scheme`, never a hardcoded `#FFFFFF` card or light-ink logo on a dark ground). | Shrunken-desktop mobile overflow, broken dark-mode login/modal surfaces. |

## 3. Vendoring, `--timeout 1200` & Sibling Etag Verification

- **Long multi-board timeout:** Pass `--timeout 1200` on heavy Claude Design generation/export jobs so multi-screen boards finish cleanly without partial truncation.
- **Full vendoring (`U1c`):** Export and commit the **complete** project under `specs/NNN/design/` (`_ds/` tokens, CSS, components, icons, logos, and every `.html` board) so a fresh clone renders 100% offline with zero external account dependency.
- **Sibling etag & asset integrity check:** Before calling generation complete, verify every sibling board and `_ds/` asset has valid non-zero bytes, matching export etags/revisions (no mixed old/new board revisions from separate runs), zero broken relative `src`/`href` paths, and `golden-lint.py` clean for Default Theme-kit packs (`U2`).

## 4. Real Source-of-Truth `data-contract.json` (`NEEDS_LIVE_WIRE` STOP)

- For every visible figure, badge, column, filter, and CTA on every board, record an entry in `specs/NNN/data-contract.json` mapping `screen_id + slot -> exact API endpoint / DB column / OB source` with **exact field names** matching `lld.md`.
- Any visual slot lacking a real backend source MUST be tagged **`NEEDS_LIVE_WIRE`** with a hard **`STOP`** component in `execution-plan.md` — never silently faked with hardcoded demo arrays (`U9`).

## 5. User Lock (`U3`) & Post-Build Visual Parity (`U13`)

- **Only the owner locks a design (`U3`):** Present the rendered boards, `TASTE-BRIEF.md`, and `ui-flow.md` to the owner; iterate until the owner explicitly records `Locked: YYYY-MM-DD by the owner` on `ui-flow.md`. Never self-stamp.
- **Design changes flow back (`U1e`):** If implementation or `qa-walk` exposes a genuine layout/state flaw, update the surface project in Claude Design and re-vendor cleanly as its own commit — never accumulate ad-hoc hand-rolled CSS overrides.
- **Mandatory pixel-and-token parity (`U13`):** After Stage 4 build, capture side-by-side comparison PNGs (optional visual-diff CLI or Playwright) into `<pack>/.qa/visual/<screen>-compare.png` at `1440x900` and `375x812`, **open and visually inspect every comparison PNG** (reading TSX alone never passes), and enforce **anti-two-decker** (never mount a static `.dc.html` picture above a separate `live-panel-*` form — PNG presence enforced by `manuf-qa-stamp.sh`).

## DO-CONFIRM Checks

- [ ] Only post-`cut.py` surviving screens designed; kit chosen by audience (`U0`) in a named, dated surface project (`U1a`).
- [ ] Prompts passed Audit `A..E`: `_ds/` token binding, `Create ONLY` blast-radius line, real-data density, all 5 UI states + 5–8 messy nuances, `390px` + `1440px` in both `light` and `dark` (incl. login card & logos).
- [ ] Full kit + boards vendored offline under `design/` (`U1c`) with verified sibling etags and zero broken asset links.
- [ ] `data-contract.json` maps every visible slot to a real SoT (or explicit `NEEDS_LIVE_WIRE` STOP); zero dummy metrics (`U9`).
- [ ] the owner recorded `Locked: YYYY-MM-DD` (`U3`); post-build comparison PNGs saved in `.qa/visual/` and visually inspected (`U13`).
