---
capabilities:
  - One-command installer bundling all 22 skills and companion gate scripts (install.sh + doctor.sh)
  - 6-stage product assembly-line gating (manuf-line.py)
  - Flow-step compression before UI design (cut.py)
  - Zero-dependency DMAIC statistical hypothesis testing and XmR SPC (dmaic-check.py)
  - Declarative click-by-click QA runner (qa-walk-runner.mjs)
  - Launch pack hygiene and Stage 5 claim-gate preflight (launch-preflight.mjs)
when_to_use:
  - Planning, building, verifying, or launching a non-trivial software feature or product
  - Auditing one specific craft area on an existing codebase (--only <station>)
  - Preventing unproved comparative percentage claims in PR/FAQs, guides, PDFs, or emails
inputs_required:
  - Python 3.12+ (stdlib only) and Node.js 20+ (built-in modules only)
  - Optional .env overrides from .env.example (zero API keys required)
quickstart:
  - git clone https://github.com/mohan-n-swamy/manuf-public.git
  - cd manuf-public && ./install.sh --target claude --with-deps
  - bash scripts/demo.sh
  - python3 scripts/manuf-line.py specs/001-manuf-v2
---

# AI-README — `manuf`

<adaptation_playbook>
1. Read `SKILL.md` to select track `T0` (skip ceremony) through `T4` (full 6-stage line).
2. Before editing 3+ files on `T1`-`T4`, write `.rigor.md` (plus `plan.md` on `T2`-`T4`).
3. Load only the station manual needed from `references/` instead of reading all 14 manuals at once.
4. Run `python3 scripts/manuf-line.py . --only <station>` for single-station polish interventions.
5. Run `python3 scripts/dmaic-check.py` for pre/post comparisons (`n >= 20` per arm required for `IMPROVED`).
6. Run `node scripts/launch-preflight.mjs --dir launch --spec specs/<id>` before shipping docs or emails.
7. Never claim comparative percentage gains unless `.qa/dmaic-report.json` shows `verdict === "IMPROVED"` or the sentence carries `pilot — baseline pending`.
</adaptation_playbook>
