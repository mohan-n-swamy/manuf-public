---
name: zen-product-flow
description: |
  Shortest customer path to a named delight moment and a completed action. Zoom out to the product model, zoom in to screens and fields, delete every step, edge case, and super-edge case those two moments or a named harm do not require, and fold multi-place paths when scratch proves fewer places suffice. Triggers: "/zen-product-flow", "zen product flow", "shortest path to value", "delete edge cases in this flow", "simplify this user journey".
---

# Zen product flow

Zen Product Flow takes one job (or primary nav surface) and returns the shortest path from start to two named moments: the **delight** moment (first visible value or calm clarity) and the **done** moment (completed committed action). It zooms out to objects, states, roles, and handoffs, zooms in to every screen, click, field, decision, permission, confirm, wait, and branch, deletes everything those two moments or a governed `harm` do not require, consolidates multi-place flows when a from-scratch model folds cleanly (`FOLD`), and names one architectural class change when caps still fail (`RESHAPE`).

A manual/WhatsApp/spreadsheet business process or SOP runs [`/five-step`](../five-step/SKILL.md) first; only surviving software steps enter `cut.py`.

## Rules

- **One job per run** (plus one dedicated `--mode nav` run for primary navigation). Name `job`, `delight` (mandatory in `transactional`), and `done` (mandatory in `transactional` and `admin`) before any cut. Delight is user-visible result or calm clarity, never a setup-complete toast.
- **You tag; `scripts/cut.py` decides.** A cut you dislike means a tag was wrong — fix the tag and rerun; never re-add a cut step in prose.
- **States stay inline, never screens.** Fail, empty, loading, partial/offline, `409` conflict, and cancel/leave are states of the surviving place (`station-ui-ux-craft.md`), never steps and never extra screens.
- **Named harm requires governance.** A `harm` string starts with `money:`, `health:`, `legal:`, or `loss:` followed by the reason. When `--map walk/map.json` is passed, every `harm` step MUST also carry `harm_ref` resolving to a `must_not` entry in `walk/map.json` whose `ruled_by` exists and does not start with `draft:` (blocks arbitrary `harm:` inflation).
- **Smallest winning verdict wins (`TRIM` -> `FOLD` -> `RESHAPE`):**
  - **`TRIM`**: trimmed `current` passes all caps (`<=3` before delight, `<=5` places, `<=7` inputs/place) and either `scratch` does not safely fold places or drops an `arch` class (`FIXTURE`-style domain object change). Ship `TRIM`; do not force an architectural rewrite.
  - **`FOLD`**: trimmed `current` fits caps in `transactional`/`admin` mode, yet valid `scratch` keeps all named harms with strictly fewer `places` (`scr.places < cur.places`, e.g., ITAM `05-assign-laptop` `2 -> 1` drawer fold) and zero domain `arch` rewrite (`classes == []`, not worse on steps/before_delight). Exit `0`; ship the folded `scratch` path.
  - **`RESHAPE`**: trimmed `current` exceeds caps (or fails `<=7` inputs/place), and eliminating **one** `arch` class (`object`, `state`, `handoff`, `early-data`, `role`, or `edge-type`) puts `scratch` inside every cap with every named harm preserved. Exit `0`; ship `scratch` and remove that one model class cleanly.
  - **`INCOMPLETE` / `BLOCKED` / `FAIL`**: exits `1`; finish `scratch`, restore dropped `harm`, resolve multi-class removals, or fold >7 field inputs/harms onto fewer places before handoff.
- **Anti-cheat rules.** Never retag a required step as `neither`, stuff `>7` fields onto 1 screen, hide an unremoved plain step on another place, shift a kept `before_delight` step after delight without `arch`, or drop a `harm`. `cut.py` fails closed on all five.

## Steps

1. **Name & select mode.** Write `job`, `delight` (`transactional` only), and `done` (`transactional`/`admin`) in one line each, and choose the matching mode:

   | Mode | When to use | Caps enforced |
   |---|---|---|
   | `--mode transactional` *(default)* | Customer/operator value jobs (`delight` + `done`) | `<= 3` places before delight, `<= 5` places total, `<= 7` `kind=="field"` inputs/place |
   | `--mode admin` | Back-office, compliance, master-data setups (*Effortless Experience*: waives fake delight) | `<= 3` places total (hub + drawer/modal), `<= 7` `field` inputs/place, `has_done` |
   | `--mode nav` | Primary sidebar / navigation taxonomy (e.g. ITAM `29 -> 6`) | `<= 7` places total, `steps > 0`, `<= 7` `field` inputs/place |

2. **Zoom out.** List current objects, states, roles, and handoffs. Build a `scratch` model with only what `delight` and `done` (plus named `harm`s) require.
3. **Zoom in.** Inventory `current` and `scratch` — one row per `screen`, `click`, `field`, `decision`, `permission`, `confirm`, `wait`, or `branch`. Set `"harm_ref"` on every `"tag": "harm"` step matching `walk/map.json#must_not[].id`.
4. **Run the cut.** From the spec/project folder:

```bash
python3 scripts/cut.py zen-flow/<job>/inventory.json \
  --mode <transactional|admin|nav> --max-inputs 7 --map walk/map.json --out zen-flow/<job>
```

5. **Inspect `zen-flow/<job>/report.md` and `report.json`.** Ship `TRIM`, `FOLD`, or single-class `RESHAPE` directly to design/build. On `FAIL`, `BLOCKED`, or `INCOMPLETE`, fix tags/model or escalate cleanly. Never proceed past Station 1 on a failing report.

## Tags & Inventory Schema

- **Tags:** `delight` · `done` · `harm` · `edge` · `super-edge` · `neither`
- **`arch` classes:** `""` | `object` | `state` | `handoff` | `early-data` | `role` | `edge-type`
- **Cut rule:** `edge`, `super-edge`, `neither`, plus soft steps (`permission`, `confirm`, `wait`) without `tag == "harm"` are deleted automatically.

```json
{
  "job": "assign an available laptop to an employee",
  "delight": "sees employee name on the laptop at 0120 Assigned",
  "done": "issue movement (0110 to 0120) and audit event saved",
  "current": [
    {
      "id": "c1",
      "name": "verify custody wipe blocker",
      "kind": "decision",
      "tag": "harm",
      "harm": "loss: un-wiped device assignment leaks prior owner data",
      "harm_ref": "N1",
      "before_delight": true,
      "place": "asset_drawer",
      "arch": ""
    }
  ],
  "scratch": []
}
```

## CLI Contract (`scripts/cut.py`)

- `--mode transactional|admin|nav` (default: `transactional`)
- `--max-inputs <N>` (default: `7`; pass `0` only if intentionally benchmarking unbounded inputs)
- `--map <path/to/walk/map.json>` (enforces non-empty `harm_ref` resolving to `must_not[]` with non-draft `ruled_by`)
- `--out <dir>` (writes `report.md` + `report.json`; exit `0` on `TRIM|FOLD|RESHAPE`, `1` on `FAIL|BLOCKED|INCOMPLETE`, `2` on invalid input/reference)
- `--self-test` (deterministic self-test covering `TRIM`, `FOLD`, `RESHAPE`, `FAIL`, `BLOCKED`, `INCOMPLETE`, `42-field` fail, `--map` enforcement, `--mode admin`, and `--mode nav`)

## Sources

Mechanisms paraphrased, not reprinted: [minimum path to value](https://github.com/coreyhaines31/marketingskills/blob/main/skills/onboarding/references/minimum-path-to-value.md) (inventory-delete-rebuild), [layers-interaction-flow](https://github.com/jamiemill/layers-skills/blob/main/skills/layers-interaction-flow/SKILL.md) (place cap), [design-onboard](https://github.com/tinh2/skills-hub-registry/blob/main/ux/design-onboard/SKILL.md) (screens-before-value), [agent-simplification](https://github.com/elevenlabs/plugin/blob/main/architect/skills/agent-simplification/SKILL.md) (prove simpler model keeps harms), `/five-step` (delete before optimize).

## Next actions

- [ ] Run `python3 scripts/cut.py --self-test` after modifying tags/modes | owner: Owner | due: 2026-12-26 | proof: `self-test ok` exit 0
