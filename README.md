# manuf — Portable 6-Stage Product Assembly Line

`manuf` is a zero-dependency workflow for shipping better software with human teams or AI coding agents. It combines Working Backwards PR/FAQs, step cutting, Rigor planning, Ponytail simplicity, OWASP/DPDP security checklists, click-by-click QA, statistical DMAIC proof, and gated launch packs behind one CLI gate runner.

![manuf 6-Stage Overview](docs/screens/overview.png)

## 5-Minute Zero-Credential Quickstart

Install `manuf` **and all 21 bundled sibling skills** (plus companion gate scripts) in one command:

```bash
git clone https://github.com/mohan-n-swamy/manuf-public.git
cd manuf-public
./install.sh --target claude --with-deps   # or: agents | codex | cursor | all | project --dir <path>
bash scripts/doctor.sh --target claude
bash scripts/demo.sh
```

No API keys, databases, or SaaS logins are required. Core CLI gates use Python 3.12+ stdlib and Node.js 20+ built-ins only. `--with-deps` checks Node 20+, installs available OS tools (`ffmpeg`, `poppler`, `jq`; `gitleaks` via Homebrew on macOS or optional binary release on Linux), and installs isolated Playwright + Chromium into `$MANUF_HOME/playwright` (auto-resolved by `qa-walk-runner.mjs`).

## Bundled Skill Suite (22 Skills Installed Together)

| Stage | Bundled Skills Included Under `skills/` |
|---|---|
| **Orchestrator** | `manuf` (root `SKILL.md`, 14 station manuals, CLI gates) |
| **1. What & Why** | `pr-faq`, `faq`, `amazon-writing-rules`, `writing-style`, `lenses` |
| **2. How & Who** | `zen-product-flow`, `five-step`, `product-walk`, `auteur` |
| **3. Build It** | `spec`, `rigor`, `ponytail`, `stress-test`, `manuf-product-design`, `manuf-design-qa`, `manufacture`, `secret-scan` |
| **4. Iterate & Field** | `manuf-qa`, `ship-verify` |
| **5. DMAIC Proof** | Built-in `scripts/dmaic-check.py` + `references/station-dmaic-and-proof.md` |
| **6. Adoption & Launch** | `product-launch`, `director` |

Companion gate scripts (`rigor-gate.sh`, `rigor-run.py`, `walk-check.py`, `manuf-qa-stamp.sh`, `manuf-pack-validate.sh`) ship in `scripts/` (`walkmap.py` ships in `skills/product-walk/tools/`) and auto-resolve with zero environment variables. See [ATTRIBUTIONS.md](ATTRIBUTIONS.md) for third-party licence notices.

## How the 6 Stages Work

1. **What & Why:** Lock `prd.md`, `pr-faq.md`, baseline metrics, `plan.md`, and `.rigor.md` before writing code.
2. **How & Who:** Cut or fold extra steps with `scripts/cut.py`, walk every role, and load focused UI/UX, table, chart, and reporting manuals.
3. **Build It:** Apply the 7-rung Ponytail simplicity ladder, zero-downtime Postgres expand-contract migrations, Google SRE burn-rate SLOs, and OWASP ASVS 5.0 / Top 10:2025 / STRIDE / DPDP checklists.
4. **Iterate & Field:** Run declarative click-by-click QA with `scripts/qa-walk-runner.mjs` (negative RBAC, blank install, dark/light parity) and Day-0 hypercare.
5. **DMAIC Proof:** Test whether the metric actually shifted with `scripts/dmaic-check.py` (Welch t, paired t / Wilcoxon signed-rank, Mann-Whitney U, Fisher exact, bootstrap 95% CI, noise-aware P90 tail check, counter-metrics, frozen XmR SPC).
6. **Adoption & Launch:** Ship role manuals, A4 PDF guide, launch video + SRT, and `DRAFT` announcement email gated by `scripts/launch-preflight.mjs` (comparative `%` claims require `verdict === "IMPROVED"` on `n >= 20` per arm or the exact caveat `pilot — baseline pending`).

See [WORKFLOW.md](WORKFLOW.md) for the plain-English visual guide.

![manuf Self-Dogfood CLI Gates](docs/screens/workflow.png)

## Single-Station Polish Mode

Load one focused craft manual for a human or agent on an existing repo without running Stages 1–6 (manual-only stations print `READY — no automated check ran`; they do not claim automated pass status):

```bash
python3 scripts/manuf-line.py . --only security
python3 scripts/manuf-line.py . --only ponytail
python3 scripts/manuf-line.py . --only dmaic
```

Supported aliases: `prfaq`, `prd`, `zen`, `walk`, `screen-design`, `ui-ux`, `filtering`, `charts`, `reporting`, `plan`, `rigor`, `ponytail`, `arch`, `eng`, `security`, `ops`, `tests`, `qa`, `dmaic`, `launch`, `adoption`. Output contract: `Keep · Fix (P0-P3) · Cut · Delight lift`.

## Share With Your Team or CI

- **GitHub Actions (Consumer Repos):** Copy `templates/github-actions-manuf-consumer.yml` into your repository (pinning a verified commit of `manuf-public`) to run Stage 1–6 gates against your own spec path. `.github/workflows/manuf-gates.yml` runs CI for `manuf-public` itself.
- **AI Coding Agents:** Point Claude Code, Codex, Cursor, or Gemini CLI at [SKILL.md](SKILL.md) and [AGENTS.md](AGENTS.md).
- **Environment Overrides:** Copy `.env.example` to `.env` only if you want to wire custom external hooks. All variables are optional.

## Honest Baseline Notice

`manuf` dogfoods its own Stage 5 rule. `N_post = 0` external public adopters exist at release, so [specs/001-manuf-v2/baseline-and-proof.md](specs/001-manuf-v2/baseline-and-proof.md) stays `PENDING` with zero claimed percentage improvements.

## Launch Artifacts

- [What is manuf (A4 PDF)](launch/What-is-manuf.pdf) & [HTML source](launch/what-is-manuf.html)
- [Launch Video (1080p MP4)](launch/video/manuf-launch-web.mp4) & [Subtitles (SRT)](launch/video/manuf-launch.srt)
- [Director's Treatment](launch/director/DIRECTOR-TREATMENT.md) & [Music Licence](launch/MUSIC-LICENCE.md)
- [Quick-Start Manual](launch/HELP-MANUAL.md) & [Maintainer Onboarding](launch/ADMIN-ONBOARDING.md)
- [AI Discovery Index](llms.txt) · [Full Corpus](llms-full.txt) · [AI README](AI-README.md) · [HLD](docs/HLD.md) · [LLD](docs/LLD.md)

## License

MIT — see [LICENSE](LICENSE).
