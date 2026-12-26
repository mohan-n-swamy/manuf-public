---
name: product-launch
pillar: execution
description: "Ship internal or org-wide product launches: live probe, PR/FAQ, What-is-X PDF, role manuals, video wrapper, MIME rollout email, and pre-send gates. Use when launching a product or feature. SKIP: mid-build QA (use manuf-qa), pure video direction (use director), or deploy-only (use ship-verify)."
---
<!-- rigor: small -->

# Product Launch (`/product-launch`)

One repeatable launch pipeline from live `/healthz` cutover through verified rollout email and Day-7/Day-30 outcome review — reusing Station 1's `PR-FAQ.md`, `/director`, `/hyperframes`, `/writing-style`, and `/ship-verify` instead of duplicating them.

## 1. Track Selector (Pick One Before Creating Files)

| Track | Use when | What ships | What is skipped |
|---|---|---|---|
| **`mini`** | Specialist tool, slice, or collaborator handoff | Live probe, `ADMIN-ONBOARDING.md` (or roster), `HELP-MANUAL.md` or `HOW-TO-MODIFY.md` + `/faq`, clean email, preflight + Owner send gate, Day-0/7/30 check | Film, `"What is X"` 7-page PDF, inline GIF/MIME pack, `/launch/` hub |
| **`full`** | Org-wide or multi-role launch | Everything in `mini` + `/launch/` hub, synced `PR-FAQ.md`, `"What is X"` A4 PDF, role manuals, Launch Film, embedded MIME email + `.sent.json` | None |

## 2. Reuse Router (Never Duplicate Sibling Skills)

| Deliverable | Call Existing Skill / Station | Load Launch Reference |
|---|---|---|
| Live cutover, TLS, `/healthz` SHA, viewport sweep | `/ship-verify` (`viewport-audit/sweep.py`) | `references/launch-qa-gates.md` |
| Formal `PR-FAQ.md` & Customer/Internal FAQs | Station 1 `PR-FAQ.md` + `/pr-faq` + `/faq` | `references/what-is-x-and-prfaq.md` |
| Prose voice, Minto BLUF, Sign Test, anti-slop | `/writing-style` + `auteur/scripts/anti-slop-lint.sh --prose` | `references/what-is-x-and-prfaq.md` |
| Launch Film treatment, `/demo-cut` & Gate 1/2 QA | `/director` (`treatment-check.py`, `directors-cut.py`) | `references/video-orchestration.md` |
| Film HTML/GSAP render (org >3) or Remotion (<=3) | `/hyperframes` (or `/remotion-best-practices`) | `references/video-orchestration.md` |
| `"What is X"` PDF, manuals, rollout email, preflight, hypercare | *(owned here)* | All 5 files under `references/` |

## 3. Execution Order & SHA Invariant

1. **Pin one `target_sha`:** Run `/ship-verify` so live `/healthz` (and `/healthz-web`) matches `git rev-parse HEAD` and `main_ref`. Record `target_sha`, `main_ref`, `owner`, `mode`, `audience`, `links`, and `prfaq_promises` in `launch.config.json`.
   - Any later commit (or dirty product file) outside `launch/`, `docs/`, `.launch/`, `.qa/` invalidates captures, PDF, video, and email until re-synced.
2. **Admin & role manuals (`mini` + `full`):** Read `references/manuals-and-help.md` → write `ADMIN-ONBOARDING.md` (no tokens/passwords in git; 1:1 24h invite SOP) + role quick-start `HELP-MANUAL.md` (or `HOW-TO-MODIFY.md`).
3. **Sync `PR-FAQ.md` & build `"What is X"` PDF (`mini` uses `/faq`; `full` builds both):** Read `references/what-is-x-and-prfaq.md` → sync (never invent) Station 1's `PR-FAQ.md` to `target_sha`, reconcile every promise to a passing `qa-walk` step ID or `"coming"`, and render A4 `what-is-X.html` → PDF (`pdftoppm` visual page check).
4. **Produce launch film (`full` only):** Read `references/video-orchestration.md` → `/director` Gate 1 → SHA-guarded desktop+mobile capture → pronunciation check + `silencedetect` mix/SRT (`-14 LUFS`, 0 overlaps) → `/director` Gate 2 + `music_licence` + `*-web.mp4 <= 15 MB`.
5. **Build rollout email & waves (`mini` + `full`):** Read `references/rollout-email.md` → 600px inline-CSS HTML + plain text → Target A sponsor preview `.eml` (full `To:`/`Cc:`/`Bcc:` table + live links + known limits) + Target B `X-Status: DRAFT` team `.eml` across segmented waves (Admins → Pilot → Full team).
6. **Run mechanical preflight & `A28` review:** Read `references/launch-qa-gates.md` and run:
   ```bash
   node <skills-dir>/product-launch/scripts/launch-preflight.mjs \
     --dir <launch-dir> --config <launch-dir>/launch.config.json --check-live \
     --out <launch-dir>/.launch/preflight-report.json
   ```
   Run `auteur/scripts/anti-slop-lint.sh --prose`, inspect Chromium 600px/390px email renders, and complete cross-provider adversarial review (`A28`).
7. **One-Way-Door Gate → Hypercare → Outcome Loop:**
   - Send Target A preview `.eml` to Owner/sponsor; **STOP** until explicit approval to send Wave 1/2/3. Save `LAUNCH-YYYY-MM-DD.sent.json`.
   - Execute Day-0 hypercare + rollback readiness, then Day-7 & Day-30 outcome review back into Station 1's `prd.md`.

## 4. Reference Map

| File | Load when |
|---|---|
| `references/what-is-x-and-prfaq.md` | Syncing Station 1 `PR-FAQ.md`, mapping promises to `qa-walk`, or crafting A4 PDF |
| `references/manuals-and-help.md` | Writing role quick-starts, `ADMIN-ONBOARDING.md`, `HOW-TO-MODIFY.md`, `/manuals` |
| `references/video-orchestration.md` | Capturing screens, reviewing VO/SRT/mix sync, declaring `music_licence`, sizing deliverables |
| `references/rollout-email.md` | Building 600px HTML email, preview + `DRAFT` `.eml` pair, send waves, `.sent.json` |
| `references/launch-qa-gates.md` | `launch.config.json`, `launch-preflight.mjs`, `A28` review, Day-0 hypercare, Day-7/30 loop |
