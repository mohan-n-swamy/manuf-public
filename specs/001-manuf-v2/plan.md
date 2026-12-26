# Plan — `manuf-public` v2.0

Spec: ./prd.md
Status: Locked 2026-12-26

## Technical Context
- Languages: Python 3.12+ (stdlib only), Node.js 20+ (built-in modules only), POSIX bash.
- Storage: plain git-tracked files (JSON, Markdown, HTML, SVG/PNG, PDF, MP4, SRT).
- CI: `.github/workflows/manuf-gates.yml`.

## Decisions Most Likely To Change
1. Default baseline floor (`n >= 20` per arm) — strict for Stage 5 `IMPROVED`.
2. Video delivery size ceiling (`<= 15 MB` web MP4) — fits standard GitHub previews and email links.

## File Allowlist
- `SKILL.md`, `WORKFLOW.md`, `README.md`, `AI-README.md`, `AGENTS.md`, `LICENSE`, `.env.example`, `.gitignore`, `.rigor.md`
- `llms.txt`, `llms-full.txt`, `ai-manifest.json`, `.well-known/agent.json`
- `.github/workflows/manuf-gates.yml`
- `references/*.md` (14 craft manuals)
- `scripts/{manuf-line.py,dmaic-check.py,cut.py,launch-preflight.mjs,qa-walk-init.py,qa-walk-runner.mjs,test_qa_walk.py,demo.sh}`
- `specs/001-manuf-v2/**`
- `docs/{PRD.md,PR-FAQ.md,HLD.md,LLD.md,RESEARCH-2026.md,screens/*.png}`
- `launch/**` (manuals, PR/FAQ, HTML/PDF guide, 600px email, `DRAFT` `.eml`, `director/DIRECTOR-TREATMENT.md`, `video/*`, `MUSIC-LICENCE.md`)
