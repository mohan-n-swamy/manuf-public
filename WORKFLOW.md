# The `manuf` Workflow — Plain-English Guide

This guide explains the 6-stage `manuf` workflow for someone seeing it for the first time.

## How It Works (The Assembly Line)

Think of building software like a factory floor with six clear workstations. You do not run every station for a tiny typo fix. You pick the track that fits your job, then move left to right.

```mermaid
flowchart LR
  S1["1. What & Why\n(PR/FAQ, PRD, Baseline, Plan)"] --> S2["2. How & Who\n(Cut Steps, Walk Roles, UX)"]
  S2 --> S3["3. Build It\n(Rigor, Ponytail, Eng, Security)"]
  S3 --> S4["4. Iterate & Field\n(Click-QA, Pilot, Hypercare)"]
  S4 --> S5["5. DMAIC Proof\n(p-value, CI, Tail, SPC)"]
  S5 --> S6["6. Adoption & Launch\n(Manuals, PDF, Email, Gate)"]
  S5 -. "No shift or tail harm" .-> S1
```

| Stage | Plain Question It Answers | Main Output | Script Check |
|---|---|---|---|
| **1. What & Why** | What problem are we solving, for whom, and what is the baseline today? | `prd.md`, `pr-faq.md`, `plan.md`, `.rigor.md` | `manuf-line.py` |
| **2. How & Who** | Which steps can we delete or fold before anyone draws a screen? | `zen-flow/*/report.json`, `walk/counts.json`, `design/` | `cut.py` |
| **3. Build It** | How do we build cleanly, simply, safely, and securely? | `manifest.json`, `.rigor.md`, code + tests | `manuf-line.py --only security` |
| **4. Iterate & Field** | Does every role, button, error, and dark/light screen actually work? | `.qa/qa-walk-report.json` | `qa-walk-runner.mjs` |
| **5. DMAIC Proof** | Did the outcome metric actually shift beyond random noise? | `.qa/dmaic-report.json`, `.qa/spc-report.json` | `dmaic-check.py` |
| **6. Adoption & Launch** | Can a new user adopt it cleanly, and are all launch claims honest? | `launch/` pack + PDF + `DRAFT` email | `launch-preflight.mjs` |

## Why Use It

- **Cuts bloat before code exists:** `cut.py` forces `TRIM`, `FOLD`, or `RESHAPE` before design starts.
- **Catches real defects, not mock happiness:** `qa-walk-runner.mjs` tests negative role access, broken assets, blank installs, and dark/light parity.
- **Stops unproved hype:** `dmaic-check.py` checks effect size, confidence intervals, P90 tail regressions, counter-metrics, and autocorrelation. `launch-preflight.mjs` blocks comparative `%` marketing claims unless Stage 5 passed (`IMPROVED`) or the sentence explicitly says `pilot — baseline pending`.
- **Works for one quick intervention too:** Run `python3 scripts/manuf-line.py . --only security` (or `charts`, `filtering`, `ponytail`, `dmaic`, `qa`, `launch`) on an existing repo without rebuilding the whole pack.

## Best Reason Not To Use It

**Overhead on tiny or exploratory bets.** If you are testing a throwaway weekend prototype or fixing a two-line bug, six stages slow you down without earning their cost. Use `T0 Tiny` and ship directly.

## Share It With Any Team or AI Agent

1. **Human teams:** Clone the repo, run `./install.sh --target claude --with-deps` and `bash scripts/demo.sh`, and copy `templates/github-actions-manuf-consumer.yml` into your own project repo (pinning a commit SHA).
2. **AI coding agents:** Point Claude Code, Codex, Cursor, or Gemini CLI at `SKILL.md` and `AGENTS.md`. The agent loads only the station manual it needs instead of stuffing every rule into context at once.
3. **Zero lock-in:** All core scripts use Python 3 standard library and built-in Node.js APIs. No cloud account, database, or API key is required.
