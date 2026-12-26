---
name: product-walk
pillar: rigor
description: |
  Think a product's surviving essential jobs through box by box before any screen is finalised: maps the Yourdon Essential Model (middle-out events, FRAM background stops, CRUD data-outward checks) into walk/map.json, runs bounded 2-round cross-provider walk+attack with 2-way loop-back to cut.py/prototype, and emits flows, stories, checklists, and screens from one map file. SKIP: trivial edits, locked packs without changes, or raw manual process pruning (use five-step). Triggers: "/product-walk", "walk the PRD", "box by box", "think this product through", "is this PRD complete".
---

> **BOUND BY THE COMMUNICATION DOCTRINE — `plain-English prose standards (BLUF, short sentences, concrete facts)`.** Cite IDs, do not restate.

# /product-walk — essential model & bounded box-by-box verification

Source: worked out on SampleApp (`2026-11-23`), hardened across ITAM (`2026-11-25`) and sample_ops, and upgraded into the `/manuf` v2 Pillar 1 conveyor (`shape-and-cobuild.md`).

## The answer

You feed it a shaped, post-`cut.py` product. It asks only what it cannot work out from evidence and rulings. It writes the **Essential Model** once in `walk/map.json`. Deterministic code (`walkmap.py`) checks structure, FRAM aspects, and data-outward CRUD completeness, and generates every output (`flows`, `stories`, `screens`, `master-data`, `checklists`, `handoffs`, `readers`, `must-not`, `charts`) so outputs never contradict the map. Two different providers walk and attack claims across **at most 2 bounded rounds**, looping genuine nuances back into `design/` prototypes and `cut.py` rather than inflating screen bloat. Then it recommends Owner lock.

It writes drafts and questions. It cuts nothing silently, rules nothing, and locks nothing. Only the owner does.

## When to call which

| You want | Call | What happens |
|---|---|---|
| Full idea -> ship pipeline (`PR/FAQ` + `cut.py` + co-built `design/` + bounded walk + click-QA + launch) | `/manuf` (`references/shape-and-cobuild.md`) | Runs Station 1 (`station-prfaq.md`, `station-prd.md`, `cut.py`) -> Station 3 co-built prototype -> calls `/product-walk` at Station 2 on **survivors only**. |
| Standalone PRD / map completeness walk (nothing built yet) | `/product-walk` | Builds/checks Essential Model in `walk/map.json`, closes gaps in `<= 2` cross-provider rounds, recommends Lock #1. |
| Raw manual/spreadsheet SOP pruning (no software screens yet) | `/five-step` | Question -> Delete -> Simplify -> Speed up -> Automate before modeling. |
| Journey/place compression on one job (`TRIM` / `FOLD` / `RESHAPE`) | `/zen-product-flow` (`cut.py`) | Compresses screens/inputs before or during 2-way loop-back from a walk finding. |

**Read `references/walk.md` before walking, and `references/map.md` before writing `walk/map.json`.** This `SKILL.md` holds the Essential Model discipline, front/back doors, bounded loop, and loop-back contract.

## If the work is already there: verify, do not redo

| What is already there | What this skill does |
|---|---|
| A detailed PRD, never walked | Map only surviving elements by quoting the PRD verbatim (`src: "prd"`). Nothing in the PRD is rewritten; silences become `draft:*` entries and piled `QUESTIONS.md`. |
| A walk that is done, and a PRD that has not changed | Run `walk-check.py`. On exit `0` it says so and stops. Walk nothing. |
| A walk, and a PRD that changed since (dated revision) | Each round records `prd.md` SHA-256 (`read`). Walk ONLY the changed boxes and the roles whose flows cross them. |
| A walk begun and stopped (`PENDING.md`) | Resume cleanly; finished cross-provider briefs stay cached. |

## Essential Model Discipline (Kills 14-Round Bloat)

Apply all four rules BEFORE expanding `walk/map.json`:

1. **Pre-compress first (`/five-step` -> `cut.py`):** When called inside `/manuf` (`T3`/`T4`), run `/five-step` and `cut.py` (`--mode transactional|admin|nav --map walk/map.json`) BEFORE writing step sheets (`station-prd.md` -> `shape-and-cobuild.md`). Never spend walk rounds debugging screens that `cut.py` deletes or folds.
2. **Yourdon Essential Model (skip "current physical" bloat):** Model ONLY what the product *must* do under ideal technology — essential domain events, essential memory (`tanks[]`), invariant rules, and human decisions. **Skip** mapping 3–4x oversized legacy physical choreography (paper forms, spreadsheet side-hops, redundant re-keying) where ~75% of nodes get discarded.
3. **Middle-out event partitioning (`3–6` / `7 +/- 2` boxes, 1-page stop rule):**
   - Partition stages middle-out around external/temporal business **events** (`events[]`), targeting **`3–6` cohesive boxes** per stage/sub-diagram (cognitive limit `7 +/- 2` — never flat 40-box spaghetti walls or deep arbitrary decomposition).
   - **1-Page Stop Rule (`Y-3`):** Split a parent box (`boxes[].opens`) ONLY when its logic overflows one screen sheet (~15–30 lines) or crosses distinct roles/states. Stop decomposing as soon as a box is one cohesive screen/tool step (`sheet` OR `opens`, never both).
4. **FRAM `background` Function Stop Rule:**
   - Foreground boxes verify FRAM 6-aspect completeness (`F-1`: Input, Output, Precondition, Resource, Control, Time).
   - External, commodity, or upstream/downstream dependencies (`outside[]` orgs/roles/systems, `system:<name>` master feeders, auth/payment/messaging providers) stop cleanly as **FRAM background functions**: declare their boundary contract (`supplies`, `arrives`, `when_late_or_wrong` / `Y-E6`) and **NEVER** decompose their internals into walk boxes.
5. **CRUD / Command-Query Data-Outward Completeness Check (`walkmap.py check`):**
   - Beyond box-to-box step checking, inspect outward from every `entity` and `tank`:
     - **`Y-8..Y-15`:** every main entity has a tank, finite `E1`/`E1a` integer states, reachable `moves[]`, some box that creates it and ends it (`Y-11`), and single-writer attributes read by downstream boxes (`Y-12` catches unverified uploads / write-only fields).
     - **`C-1` CRUD Matrix:** cross-check `entities[].roles` (`C/R/U/D`) against what each role's boxes actually do (`creates`, `sets`, `reads_attr`, `ends`). Every blank or asymmetric cell exposes a missing operational flow (`Archive`, `Correction` superseding entry, `Master-Data Keepers`) or an intentional `must_not` refusal.

## The front door: what you feed it (`walk/intake.md`)

Draft unknowns cleanly with `draft:<id>`; ask missing policy/numbers in piles by kind with recommendations (one at a time in live conversation, B5).

| Fed in | What it is | If missing |
|---|---|---|
| **Outcome** | Exact `metric`, `baseline`, `target != baseline`, `unit` (`station-prd.md` triplet). | Block start. Walk does not start without a real outcome number. |
| **Users & Context** | Roles (`people[]`), posture (`phone on site` vs `desk`), and trigger. | Ask roles; draft posture tagged `draft:*`. |
| **Essential Events & Flows** | Domain events (`events[]`) and surviving jobs post-`/five-step` & `cut.py`. | Derive from existing SOP or Essential Model first. |
| **Rulings & `must_not`** | Owner decisions (`ruled_by`) + forbidden acts + `harm_ref` backs for `cut.py`. | Seed empty; assign every owner answer a permanent ID. |
| **10 Questions + 9 Subjects** | `record`, `load`, `adoption`, `carry_over`, `access`, `offline`, `privacy`, `language`, `waiting`, `cost` + `programme`, `readers`, `measures`, `feeders`, `dossier`, `time`, `evidence`, `rules`, `exits` (+ code-made `handoffs.md`, `checklists.md`). | Answer once in `product_questions`, or mark `{"held": "not needed", "reason": "..."}` (`walk.md` §13). |
| **Standing UI Rules** | `references/principles.md` Part D (`U0`–`U22`) + Station 3 craft manuals. | Default loaded; quote rule IDs on sheets instead of repeating prose. |

## The walk, in bounded order

Detailed mechanics live in [`references/walk.md`](references/walk.md) and [`references/map.md`](references/map.md):

1. **Principles (`walk/principles.md`):** Seed Part A from owner rulings + Parts B–D. Un-locked files carry a `draft` banner.
2. **Re-engineer & Compress (`five-step` + `cut.py`):** Prune manual work first; compress journeys (`cut.py`: `TRIM`/`FOLD`/`RESHAPE`) before mapping sheets.
3. **Write Essential Map (`walk/map.json`):** Stages, `3–6` boxes (`F-1` answers + step sheets), external `outside[]` background functions, `events[]`, `tanks[]`, `entities[]` (`roles`, `states`, `moves`), `dictionary[]`, `master_data[]`, `must_not[]`, `product_questions`.
4. **Deterministic Closure (`walkmap.py check`):** Run `python3 tools/walkmap.py check <spec>`. Fix structural, FRAM, level (`Y-L`/`I-1`), and CRUD (`C-1`/`Y-12`) gaps until `0` code gaps remain.
5. **Emit Single-SoT Outputs (`walkmap.py build`):** Generates `boxes.md`, `flows.md`, `stories.md`, `screens.md`, `master-data.md`, `checklists.md`, `handoffs.md`, `readers.md`, `must-not.md`, `prd-additions.md`, `charts/*.md`. Never hand-edit generated files.
6. **Cross-Provider Walk & Attack (Round 1):** Walker (`grok`) runs forward (stage/box/sheet/5-word) + backward (`Act`/`Verify`/`Report` per role); second provider (`claude`, A28) attacks every claim with verbatim brief quotes and checks the 11 subjects (`missed` -> W8). Small features run in one sitting (`walk/forward.md` + `walk/backward.md`) + one cross-provider call.
7. **Apply **2-Way Loop-Back** (Do NOT Add Ad-Hoc Walk Screens):**
   - Inline nuance (copy, state, `5-state` fallback, confirmation cue, `U10`/`409`) -> update `design/` prototype (`station-ui-ux-craft.md`) + `sheet` directly.
   - Structural gap / new `harm` / step split -> loop back to `cut.py` **only on that 1 affected job** (`zen-flow/<job>/`), confirm `must_not.ruled_by`, verify `TRIM`/`FOLD`/`RESHAPE`, sync `design/` + `map.json`.
   - Settle classes with House Rules (`L6`), resolve owner piles (`QUESTIONS.md`, `CUTS.md`, `OVERRIDES.md`), rebuild briefs/outputs (`walkmap.py build`), and record `prd.md` SHA.
8. **Verification Round & Gate (Round 2 -> `walk-check.py`):** Re-walk changed boxes/roles across providers, collect counts (`walkrun.py collect <spec> round-2`), and run `python3 manuf/scripts/walk-check.py <spec>`.

## Bounded 2-Round Rule & Honest Stopping

**Target = 2 rounds total.** `walk-check.py` blocks any `round >= 3` (aside from the legacy 3rd dry closing pass `R1 > 0, R2 == 0, R3 == 0`) **unless** the round explicitly declares:
- `"added_element_or_harm": true` (a genuine new domain element/harm surfaced via 2-way loop-back), **OR**
- `"escalated_reason": "<>=15 char non-placeholder reason from Owner>"`.

Never burn open-ended loops chasing stylistic preferences; close open owner items via `QUESTIONS.md` and stop.

**Done** = `walk-check.py` exits `0` (`>= 2` rounds, last 2 rounds `new_claims_stood == 0`, `W1..W8 == 0`, valid `outcome`, every role confirmed by real role-holder with date or `>= 15`-char waiver, `cuts > 0` or `no_cuts_reason`, cross-provider every round, `prd.md` SHA fresh, bounded round rule satisfied).

**Handed over, not done** when blocked on external truth: `"attacker": "none"` (no 2nd provider available; same-provider read is a labeled consistency check only per `A28`), `{"role": "...", "pending": "<who>"}`, or owner answers waiting in `QUESTIONS.md`/`CUTS.md`. Never forge counts or quotes.

## Back-Door Generated Outputs (`walkmap.py build`)

`walk/boxes.md` · `walk/charts/` · `walk/flows.md` · `walk/stories.md` · `walk/screens.md` · `walk/master-data.md` · `walk/checklists.md` · `walk/handoffs.md` · `walk/readers.md` · `walk/must-not.md` · `walk/prd-additions.md` · human piles `QUESTIONS.md` / `CUTS.md` / `OVERRIDES.md` / `counts.json`.

**Next gate after `walk-check.py` exits `0`:** `trace-check.py --stage prd` -> Owner Lock #1 (`prd.md` + `pr-faq.md`) -> architecture & `/manufacture`.

## Rules That Do Not Bend

- Workers run with tools off (`L1`); every prompt holds brief text inline and stays `< 90,000` chars for Grok (`L2`).
- Two different providers (`walker != attacker`, `A28`); verify every quote literally against the brief (`walk.md` §6).
- Closed checks only (`L3`); settle repeated gaps via one House Rule (`L6`); check every proposed cut against the whole model (`L5`).
- Words + data-outward model only inside `/product-walk` (`B8`); visual mocks/CSS stay in Station 3 (`design/`), linked only via 2-way loop-back.
- Owner's live words after lock enter as dated `## Revisions` (`P8`/`P10`), re-walking only affected boxes/roles.

## Related

- `/manuf` `shape-and-cobuild.md` · `station-prd.md` · `station-prfaq.md` · [`/zen-product-flow`](../zen-product-flow/SKILL.md) · [`/five-step`](../five-step/SKILL.md) · `manuf-product-design`
- [`references/walk.md`](references/walk.md) · [`references/map.md`](references/map.md) · [`references/outputs.md`](references/outputs.md) · [`references/principles.md`](references/principles.md) · [`references/cases.md`](references/cases.md)
- `tools/walkmap.py` · `tools/walkrun.py` · `manuf/scripts/walk-check.py` · `manuf/scripts/manuf-pack-validate.sh`
