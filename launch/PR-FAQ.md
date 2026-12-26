# PR/FAQ — `manuf` v2.0 Open-Source Workflow

**Status:** Open-source release candidate (pilot — baseline pending)

## Press Release

**Headline:** `manuf` Brings a Portable 6-Stage Product Assembly Line to Any Engineering Team or AI Coding Agent

**Summary:** Engineers can now drop one zero-dependency toolkit into any Git repository to guide ideas from Working Backwards PR/FAQ and step-cutting through Rigor planning, Ponytail simplicity, OWASP/DPDP security checklists, click-by-click QA, statistical DMAIC proof, and gated launch packs.

Today, product workflows are scattered across slide decks, ad-hoc PR templates, and giant prompt files that agents skim and ignore. Teams discover excess screens after coding starts, pass mock-heavy unit tests while live dark mode breaks, and share launch emails claiming improvement without measuring variance or tail risk.

`manuf` replaces one monolithic checklist with six focused stages, 14 concise station manuals, and runnable CLI gates that fail loudly on missing baselines, non-finite inputs, unproved marketing claims, or drifted docs. Every script runs locally with zero credentials, zero cloud accounts, and zero third-party packages.

**Getting Started:** Clone the repository and run `bash scripts/demo.sh` to execute all self-tests and sample checks in under one minute. Copy `templates/github-actions-manuf-consumer.yml` into your project (pinning a release commit) to enforce gates on every pull request.

## Customer FAQ

**Q: Who is `manuf` built for?**
A: Solo builders, product engineers, and small teams using AI coding agents (Claude Code, Codex, Cursor, Gemini CLI) who want repeatable craft without enterprise bureaucracy.

**Q: When should I skip it?**
A: Skip Stages 1–6 for 1–2 file typos, docs-only edits, or throwaway afternoon prototypes (`T0 Tiny`).

**Q: Does it prove my product improved?**
A: `scripts/dmaic-check.py` compares pre and post observations (`n >= 20` per arm) using Welch's t-test, paired t / Wilcoxon signed-rank, Mann-Whitney U, exact Fisher's test, bootstrap 95% confidence intervals, P90 tail checks, counter-metrics, and advisory autocorrelation flags. Until `n >= 20` independent units exist, it reports `INSUFFICIENT_BASELINE`.

## Internal FAQ & Promise Mapping

| Promise | `qa-walk` Step ID / Automated Proof |
|---|---|
| Zero-dependency self-tests pass locally | `scripts/demo.sh` (`step-demo-run`) |
| Blocks unproved comparative `%` launch claims | `scripts/launch-preflight.mjs` (`h1..h9b`) |
| Rejects `NaN`/`Inf`, regressions, and noisy P90 blind spots | `scripts/dmaic-check.py --self-test` (`11` groups) |
| Compresses bloated flows before screen design | `scripts/cut.py --self-test` + `adopt-manuf/report.json` |
| Statistical lift on adopter projects | `coming` (`pilot — baseline pending`, `n >= 20` ships required) |

## Appendix 1 — Tenets

1. Cut before designing (unless you know better).
2. Point to specialist manuals; never squash every craft into one wall of text.
3. Require executable proof over prose promises.
4. Keep small edits fast (`T0`/`T1` skip ceremony).
5. Label pending baselines honestly; never ship unproved hero numbers.
