# AGENTS.md — Repository Build & Invariant Guide

- **Run all checks:** `PYTHONDONTWRITEBYTECODE=1 bash scripts/demo.sh`
- **Zero runtime dependencies:** Do not add `scipy`, `numpy`, `pandas`, or external `npm` dependencies to `scripts/`.
- **Security invariants:** Zero `shell=True` in Python scripts, reject non-finite floats (`NaN`/`Inf`), keep announcement `.eml` files marked `X-Status: DRAFT`, and run `launch-preflight.mjs` before editing `launch/`.
- **Epistemic honesty:** Keep `specs/001-manuf-v2/baseline-and-proof.md` marked `PENDING` until `n >= 20` independent shipped projects exist. Never invent benchmark numbers.
- **Line caps:** Keep `SKILL.md` under 80 lines and each `references/*.md` manual under 130 lines with a `## DO-CONFIRM Checks` section.
