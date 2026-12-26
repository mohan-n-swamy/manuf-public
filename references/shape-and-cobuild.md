<!-- rigor: small -->
# Pillar 1 — Shape & Co-Build (`references/shape-and-cobuild.md`)

> Bound by plain-English prose standards (P, C1-C6). Conductor reference for `/manuf` Pillar 1 (Stations 1–3). Wires specialist docs without duplicating their manuals.

## 1. Canon & Specialist Line-Up (Before Writing Architecture or Code)

| Source / Workstation | Canonical Gate in Pillar 1 |
|---|---|
| [`station-prfaq.md`](station-prfaq.md) (`/pr-faq`, `/faq`, `amazon-writing-rules`) | **Working Backwards AT Station 1** (`T4` full / `T3` 1-page mini / `T2` concise mechanism note): `(1 OR 2 OR 3) AND 4` packaging gate, Minto `P1 -> P2 -> P3`, `HDT`/`OQ`, Promise -> `qa-walk` map, `Lock #1`. |
| [`station-prd.md`](station-prd.md) (`1-product-and-prd.md`, `Inspired`, *Continuous Discovery*, *Mom Test*, *Shape Up*, `E15–E23`, `A1–A32`) | Past-behavior evidence, `OST`, 4 Big Risks, fixed Appetite + `Non-Goals`, `Tool-vs-System`, Outcome + Supporting + Counter/Guardrail metrics (`P90`/`P95` & cost/action), `AI Behavior Contract` (15–25 golden examples + HITL/fallback), **5–8 messy scenarios**, **6 one-way-door decisions**, universal lifecycle vocab, Settled (`ruled_by`) vs `OQs`, `TRACE.md`. |
| *Effortless Experience* + `/five-step` + `/zen-product-flow` | Delete manual/spreadsheet/WhatsApp waste via `/five-step` first, then run `cut.py` (`transactional`, `admin`, `nav`) before mapping screens. Zero fake delight on ops/admin tools. |
| **Essential Model & Completeness** (`/product-walk`, Yourdon, *FRAM*, *CRUD*) | Skip 3–4x legacy physical models; map the **Essential Model** middle-out (`3–6` / `7 +/- 2` boxes, 1-page `Y-3` stop rule), bound external deps as **FRAM background functions**, verify **CRUD / Command-Query** data-outward (`Y-8..Y-15`, `C-1`), bounded 2-round walk. |
| **Station 3 Craft Manuals** ([`station-screen-design.md`](station-screen-design.md), [`station-ui-ux-craft.md`](station-ui-ux-craft.md), [`station-filtering-and-tables.md`](station-filtering-and-tables.md), [`station-graphics-and-charts.md`](station-graphics-and-charts.md), [`station-reporting-and-alerts.md`](station-reporting-and-alerts.md)) | OOUX/ORCA, all **5 UI Stack states inline**, preserved input, WCAG 2.2 AA, `390px`/`1440px` dynamic light/dark, URL-backed filters/tables, `U14` PNG+CSV charts, 6–7 CSFs x 2–3 prime measures + SPC + 5-channel alert matrix. |

## 2. Strict Pillar 1 Flow (`Station 1 -> Cut -> Co-Build -> Bounded Walk`)

### Step A — Station 1a & 1b: Frame, Working Backwards PR/FAQ & Evidence-First PRD
1. **Classify Track (`T0..T4`) & Packaging Gate:** Confirm `T0..T4` (`manuf/SKILL.md` §1) and `(1 OR 2 OR 3) AND 4` (Feature vs Standalone Service). If replacing an existing human/WhatsApp/spreadsheet workflow, run `/five-step` (`Question -> Delete -> Simplify -> Speed up -> Automate`) first so deleted steps never enter specs.
2. **Write `specs/NNN-feature/pr-faq.md` (`T4` full / `T3` tight 1-page mini):** Apply [`station-prfaq.md`](station-prfaq.md) (`P1` customer-first, `P2 -> P3` order parity, reconciled arithmetic, `HDTs`, `OQs`, Promise -> `qa-walk Step ID` table).
3. **Scaffold `TRACE.md` & Station 1 `prd.md` Core:** Apply [`station-prd.md`](station-prd.md):
   - Mom Test past behavior + `OST` + 4 Big Risks + *Shape Up* Appetite/`Non-Goals` + `Tool-vs-System` call.
   - Outcome metric (`baseline -> target`, `unit`) + Supporting + Counter/Guardrail metrics + `P90`/`P95` latency & cost-per-action budgets + `P11` adoption kit scope.
   - `AI Behavior Contract` (if any model call exists), **5–8 messy scenarios**, **6 compounding one-way-door decisions**, universal status vocabulary (`Provisional -> Active -> Inactive / Suspended -> Archived / Superseded -> Purged`), and Settled Decisions (`ruled_by`) vs contiguous `OQn`.

### Step B — Station 1c: 1-Page Essential Model -> `cut.py` BEFORE Screen/Walk Bloat
1. Sketch a **1-page Yourdon Essential Model** listing surviving domain jobs, admin/master hubs, primary nav destinations, external `outside[]` parties (bounded as **FRAM background functions**), and `must_not` harms.
2. Run `cut.py` per job and on primary nav BEFORE writing full `map.json` step sheets:
   ```bash
   python3 scripts/cut.py zen-flow/<job>/inventory.json \
     --mode <transactional|admin|nav> --max-inputs 7 --map walk/map.json --out zen-flow/<job>
   ```
   - `transactional`: `before_delight <= 3`, `places <= 5`, `kind == "field"` inputs/place `<= 7`.
   - `admin`: *Effortless Experience* waives fake `has_delight`; `places <= 3` (hub + drawer/modal), inputs/place `<= 7`.
   - `nav`: primary nav `places <= 7`.
   - `--map walk/map.json`: every `tag == "harm"` MUST carry `harm_ref` resolving to a non-draft `must_not.ruled_by`.
3. **Obey Verdict Discipline (`TRIM` | `FOLD` | `RESHAPE`):**
   - `TRIM`: Ship trimmed current path; no architectural rewrite.
   - **`FOLD`**: Current fits caps, yet `scratch` consolidates onto fewer `places` without domain class removal (`e.g. 2 -> 1` drawer fold) — ship the folded `scratch` path.
   - `RESHAPE`: Current fails caps; eliminate exactly **1** `arch` class so `scratch` fits all caps with every `harm` intact.
   - Fold all cut `edge`/`super-edge`/failure steps into inline UI states (`Empty`, `Loading`, `Error`, `Refusal`, `409`), never extra screens. Stop on `FAIL`/`BLOCKED`/`INCOMPLETE`.

### Step C — Station 3: Co-Build Prototype / Claude Design Boards & Craft Workstations (`T3` / `T4`)
1. Execute [`station-screen-design.md`](station-screen-design.md) (`U0` kit selection, `design/TASTE-BRIEF.md`, `/auteur` / Claude Design) and load matching craft manuals upfront:
   - Always: [`station-ui-ux-craft.md`](station-ui-ux-craft.md) (OOUX/ORCA, Cognitive Walkthrough, WCAG 2.2 AA, dynamic `prefers-color-scheme` parity).
   - Data lists/search/exports: [`station-filtering-and-tables.md`](station-filtering-and-tables.md).
   - Visuals/metrics/flows: [`station-graphics-and-charts.md`](station-graphics-and-charts.md).
   - Role dashboards/notifications: [`station-reporting-and-alerts.md`](station-reporting-and-alerts.md).
2. **Co-design the 5–8 messy scenarios from `station-prd.md` + all 5 UI Stack states directly inside the prototype boards with the owner** (`Ideal`, `Empty`, `Partial`, `Loading`, `Error`, `409` conflict, `0`-byte/partial upload, offline queue, wrong-role calm refusal, preserved inputs).
3. Vendor locked boards under `specs/NNN-feature/design/` + real SoT `data-contract.json` -> the owner stamps `Locked: YYYY-MM-DD by <user>` in `ui-flow.md` (Lock #2).

### Step D — Station 2: Survivor PRD Completion, Bounded 2-Round Walk & 2-Way Loop-Back
1. Complete `prd.md` and `walk/map.json` **strictly on surviving places/jobs** (no duplicate `FLOWS.md`, `ENTITY-MODEL.md`, `SCENARIO-MATRIX.md`, `ACTOR-CATALOGUES.md`, or `SCREEN-LIST.md` — `map.json` + `walkmap.py build` owns all views).
2. Enforce deterministic completeness before calling any reader:
   ```bash
   python3 docs/skills/product-walk/tools/walkmap.py check specs/NNN-feature
   python3 docs/skills/product-walk/tools/walkmap.py build specs/NNN-feature
   ```
   Confirms middle-out events, `3–6` / `7 +/- 2` 1-page `Y-3` bounds, FRAM `F-1` + `background` stops, **CRUD / Command-Query data-outward (`Y-8..Y-15`, `C-1`)**, upload verification sets, and single-role master-data keepers (consolidating uploads unless `device`/`auth_role` conflicts).
3. Run `/product-walk` **bounded to 2 cross-provider rounds** (`walker != attacker`, `A28`):
   - **Round 1:** walk + attack surviving boxes/roles + resolve findings into `map.json` / `prd.md`.
   - **Round 2:** verify fixes + close dry (`W1..W8 == 0`, `new_claims_stood == 0`).
   - **Round `>= 3` blocked** by `walk-check.py` unless the round carries `added_element_or_harm: true` (a genuine 2-way loop-back addition) or the owner's `escalated_reason` (`>= 15` chars). Never burn open-ended multi-week walks.
4. **2-Way Loop-Back Rule (When the Walk Uncovers a Real Nuance):**
   - Never slap an unplanned extra screen or detour into `map.json` prose!
   - If the nuance is an inline state, field affordance, or validation/error prompt -> update the existing `design/` board & prototype (`station-ui-ux-craft.md`) and `sheet` together.
   - If the nuance threatens place count, adds a real `harm`, or splits a step -> **loop back and re-run `cut.py` ONLY on that 1 affected job** (`zen-flow/<job>/`), record any new `must_not.ruled_by`, verify `TRIM`/`FOLD`/`RESHAPE`, update `design/`, and re-walk only what changed.
5. Run `walk-check.py` + `trace-check.py --stage prd` -> the owner stamps `Locked: YYYY-MM-DD by <user>` on `prd.md` and `pr-faq.md` (Lock #1). Backend-only (`T2`) uses `walk/counts.json` `{"not_needed": "<15+ char concrete reason>"}`.

## 3. Minimal Pillar 1 Artifacts (`specs/NNN-feature/`)

- `pr-faq.md` (`T4` full / `T3` tight mini / `T2` concise mechanism note if packed; Lock #1) + `TRACE.md`
- `prd.md` (Evidence/OST, 4 risks, Appetite/Non-Goals, Tool-vs-System, Outcome+Counter metrics, AI Contract, 5–8 messy scenarios, 6 One-Way Doors, Lifecycle vocab, Decisions/OQs, Revisions, Lock #1)
- `zen-flow/<job>/inventory.json` + `report.{md,json}` (all `TRIM`, `FOLD`, or single-class `RESHAPE`; zero `FAIL`/`BLOCKED`)
- `walk/map.json` + `walk/counts.json` (+ generated `walk/*.md` from `walkmap.py build`)
- `design/` (`TASTE-BRIEF.md`, vendored boards, `data-contract.json`) + `ui-flow.md` (Lock #2) — skipped for `T2`

## 4. Pillar 1 DO-CONFIRM Checklist (7 Killer Items)

- [ ] **PR/FAQ & Packaging upfront:** `(1 OR 2 OR 3) AND 4` evaluated; `pr-faq.md` written at S1 with `Promise -> qa-walk` table.
- [ ] **PRD complete & grounded:** Mom Test + OST + 4 risks + Outcome/Counter-metrics + `AI Behavior Contract` (if AI) + **5–8 messy scenarios** + **6 one-way doors**.
- [ ] **Waste pruned & flows cut:** `/five-step` cut manual steps; `cut.py` passed (`TRIM`/`FOLD`/`RESHAPE`), `<= 7` fields/place, every `harm` backed by `must_not.ruled_by`.
- [ ] **Co-built with Craft Workstations:** Prototype & `design/` boards cover 5 UI Stack states + 8 nuances with real `data-contract.json`.
- [ ] **Essential Walk closed:** `walkmap.py check` = 0 gaps (incl. `C-1` CRUD + FRAM `background`); bounded `<= 2` cross-provider rounds (2-way loop-back honored if nuance surfaced).
- [ ] **TRACE & SHA clean:** `trace-check.py --stage prd` and `walk-check.py` exit `0`.
- [ ] **Owner Locks:** the owner stamped `Locked:` on `prd.md`, `pr-faq.md`, and `ui-flow.md`.
