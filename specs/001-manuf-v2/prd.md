# PRD — `manuf` Portable 6-Stage Product Assembly Line

Track: T4
Locked: 2026-12-26 by Maintainer

## 1. Problem & Evidence

Teams and AI coding agents repeatedly hit four failure modes when shipping software:
1. Features grow mid-build because nobody cuts excess steps before drawing screens.
2. Engineering skips simple stdlib solutions, locks no plan checklist, or misses security and migration safeguards.
3. Quality checks rely on mocked tests or prose summaries instead of click-by-click verification.
4. Launches broadcast bold percentage improvements without a pre-registered baseline, confidence interval, or tail-risk check.

## 2. Opportunity & Solution

`manuf` provides one lean conductor (`SKILL.md` + `scripts/manuf-line.py`), 14 concise craft manuals (`references/`), zero-dependency CLI gates (`cut.py`, `manuf-line.py`, `dmaic-check.py`, `launch-preflight.mjs`, `qa-walk-runner.mjs`), and a drop-in GitHub Actions workflow (`.github/workflows/manuf-gates.yml`).

- **Tool vs System:** `manuf` is a stateless **Tool** (repo-local files + deterministic CLI scripts; no central server or database).
- **Non-Goals:** No SaaS dashboard, no cloud billing, no proprietary LLM SDK lock-in, no autonomous public publishing.

## 3. Outcomes, Guardrails & Budgets

- **Primary Outcome:** Reduce unverified or reworked product releases (baseline: pending adopter telemetry; target: lower walk-round churn and fewer escaped defects at `n >= 20` independent ships per arm — `pilot — baseline pending`).
- **Counter-Metric:** Do not slow down `T0`/`T1` small changes or increase gate-bypass overrides.
- **Latency & Dependency Budget:** Core self-tests complete in `< 20 s` on a standard laptop using only Python 3 stdlib and built-in Node.js 20+ APIs.

## 4. Six One-Way-Door Decisions (Tool Scope)

1. **File layout:** `specs/<id>/`, `references/`, `scripts/`, `launch/`.
2. **State/report contracts:** JSON schemas for `report.json`, `qa-walk-report.json`, `.qa/dmaic-report.json`, `.qa/spc-report.json`, and `preflight-report.json`.
3. **Zero runtime deps:** pure Python stdlib + Node built-ins (no `scipy`, `numpy`, or `npm` packages).
4. **Epistemic rule:** `n_pre >= 20` and `n_post >= 20` independent observations required for `IMPROVED`; otherwise `INSUFFICIENT_BASELINE`.
5. **Security boundary:** zero `shell=True`, strict finite-number parsing, draft-only email output (`X-Status: DRAFT`).
6. **License:** MIT (`LICENSE`).
