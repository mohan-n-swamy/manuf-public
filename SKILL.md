---
name: manuf
description: "Portable 6-stage product assembly-line workflow for shaping, walking, building (Rigor + Ponytail + Engineering + Security), field-verifying, DMAIC-proving, and launching software products or changes. Works with any AI coding agent or standalone CLI."
---

# manuf — Portable 6-Stage Product Assembly Line

`manuf` sequences 21 bundled sibling skills (`skills/`), 14 station manuals (`references/`), companion gate helpers (`scripts/`), and deterministic CLI gates across six product stages ([`WORKFLOW.md`](WORKFLOW.md), [`scripts/manuf-line.py`](scripts/manuf-line.py)). Install the entire suite in one command: `./install.sh --target claude --with-deps` (or `agents | codex | cursor | all | project --dir <path>`).

**Formal Plan Mode (before editing code on `T1`–`T4`):**
Write `plan.md` (no `[NEEDS CLARIFICATION]`, exact file allowlist) on `T2`–`T4`, and `.rigor.md` (objective, flawless checks, must-not table) on `T1`–`T4`. Validate before building; stop on any unapproved scope expansion.

## Track & Skip Matrix

| Track | When to use | Stages Run | Skipped |
|---|---|---|---|
| **T0 Tiny** | 1–2 files, no DB/API/auth/route/UI-flow change | Direct edit + test | Stages 1–6 |
| **T1 Refactor** | 3+ files in existing feature, no new screens | `.rigor.md` + Stage 3 + Stage 4 | Stages 1–2, `specs/` |
| **T2 Backend** | New API, job, or migration (`ui_screens: []`) | Stage 1 + 3 + 4 (+ Stage 5 if metric) | `cut.py`, UI manuals |
| **T3 Slice** | 1–5 screens or 1–2 jobs in existing app | Stage 1 (mini PR/FAQ) → 2 → 3 → 4 → 5 (→ 6) | Full-product re-walk |
| **T4 Greenfield** | New product or 2+ roles or 6+ screens | **Full Stages 1 → 2 → 3 → 4 → 5 → 6** | Nothing |

## The 6 Stages & Craft Manuals

| Stage | Goal | Manual(s) & Executable Gate |
|---|---|---|
| **1. What & Why** | Customer promise, PRD, baseline, plan lock | [`references/station-prfaq.md`](references/station-prfaq.md), [`references/station-prd.md`](references/station-prd.md), baseline in [`references/station-dmaic-and-proof.md`](references/station-dmaic-and-proof.md) |
| **2. How & Who** | Cut excess steps, walk roles, design UX/tables/charts/alerts | [`references/shape-and-cobuild.md`](references/shape-and-cobuild.md) (`scripts/cut.py`), [`references/station-screen-design.md`](references/station-screen-design.md), [`references/station-ui-ux-craft.md`](references/station-ui-ux-craft.md), [`references/station-filtering-and-tables.md`](references/station-filtering-and-tables.md), [`references/station-graphics-and-charts.md`](references/station-graphics-and-charts.md), [`references/station-reporting-and-alerts.md`](references/station-reporting-and-alerts.md) |
| **3. Build It** | Architecture, Ponytail simplicity, DB/ops, security | [`references/station-architecture-and-ponytail.md`](references/station-architecture-and-ponytail.md), [`references/station-eng-data-and-ops.md`](references/station-eng-data-and-ops.md), [`references/station-security.md`](references/station-security.md), [`references/build-and-gates.md`](references/build-and-gates.md) |
| **4. Iterate & Field** | Click-by-click QA, pilot rollout, hypercare | [`references/station-click-qa.md`](references/station-click-qa.md) (`scripts/qa-walk-init.py`, `scripts/qa-walk-runner.mjs`) |
| **5. DMAIC Proof** | Did the metric shift statistically vs baseline? | [`references/station-dmaic-and-proof.md`](references/station-dmaic-and-proof.md) (`scripts/dmaic-check.py` → `.qa/dmaic-report.json`) |
| **6. Adoption & Launch** | Manuals, guides, PDF, email drafts, claim gate | `scripts/launch-preflight.mjs --dir launch --spec specs/<id>` (gates comparative `%` claims on Stage 5 `IMPROVED` or `pilot — baseline pending`) |

## Quick Commands

```bash
bash scripts/demo.sh                                                    # 30-second zero-credential tour
python3 scripts/manuf-line.py specs/001-manuf-v2                        # check Stages 1..6
python3 scripts/manuf-line.py . --only security                         # single-station polish mode
python3 scripts/dmaic-check.py compare --pre ... --post ... --better lower --json --out specs/001-manuf-v2/.qa/dmaic-report.json
node scripts/launch-preflight.mjs --dir launch --spec specs/001-manuf-v2
```

**Single-station polish aliases:** `prfaq · prd · zen · walk · screen-design · ui-ux · filtering · charts · reporting · plan · rigor · ponytail · arch · eng · security · ops · tests · qa · dmaic · launch · adoption`. Output contract: **`Keep · Fix (P0-P3) · Cut · Delight lift`**.
