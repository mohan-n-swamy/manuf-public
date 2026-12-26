# Low-Level Design — Modules, Contracts & Runbook

## Module Map

| File | Responsibility | Dependencies |
|---|---|---|
| `scripts/manuf-line.py` | Evaluates Stages 1–6 and `--only <station>` polish checks | Python 3 stdlib |
| `scripts/dmaic-check.py` | `compare`, `proportions`, `power`, and `spc` statistical checks | Python 3 stdlib |
| `scripts/cut.py` | Shortest-path flow cutter emitting `TRIM` / `FOLD` / `RESHAPE` | Python 3 stdlib |
| `scripts/qa-walk-init.py` | Scaffolds declarative `.qa/qa-manifest.json` and hooks | Python 3 stdlib |
| `scripts/qa-walk-runner.mjs` | Runs click-QA manifest and writes `product_tree`-bound report | Node.js 20+ built-ins |
| `scripts/launch-preflight.mjs` | Verifies launch hygiene, URL rules, SHA drift, drafts, and Stage 5 claim gate | Node.js 20+ built-ins |
| `scripts/demo.sh` | Runs all self-tests and dogfood checks offline | POSIX bash |

## Environment Contract (`.env.example`)

All variables are optional. Core scripts run with zero `.env` file present:
- `MANUF_HOME` (default `~/.local/share/manuf` — isolated Playwright tools & backups)
- `TRACE_APPROVER` (default `Owner` — accepted approver name for `trace-check.py` drops)
- Optional overrides: `MANUF_WALKMAP`, `MANUF_WALK_CHECK`, `MANUF_PACK_VALIDATE`, `MANUF_QA_STAMP`, `MANUF_RIGOR_GATE`, `MANUF_RIGOR_RUN`, `RIGOR_REVIEW_QUESTIONS`.

## Operational Runbook

- **Run full verification:** `PYTHONDONTWRITEBYTECODE=1 bash scripts/demo.sh`
- **Add a new workstation manual:** Add `references/station-<name>.md` (`<= 130` lines, ends with `## DO-CONFIRM Checks`), register it in `REQUIRED_STATION_REFS` and `STATION_ALIASES` inside `scripts/manuf-line.py`, and run `python3 scripts/manuf-line.py --self-test`.
- **Rollback a bad workflow change:** `git revert <commit>` and re-run `.github/workflows/manuf-gates.yml`.
