<!-- rigor: small -->
# Launch QA Gates, Config Schema, Hypercare & Outcome Loop

All deterministic pre-launch gates run through `scripts/launch-preflight.mjs` (pass `--spec specs/<id>` to scope Stage 5 `dmaic-report.json` strictly to that spec) and emit `.launch/preflight-report.json`.

## 1. `launch.config.json` Schema

```json
{
  "product": "sample_ops",
  "mode": "full",
  "audience": "public",
  "repo_root": "..",
  "target_sha": "e0c748534d1259f9b579667aa6f66b7623e5315f",
  "main_ref": "origin/main",
  "owner": "Owner",
  "base_url": "https://sample_ops.knowledge-base.dev",
  "health_urls": ["https://sample_ops.knowledge-base.dev/healthz"],
  "links": [
    "https://sample_ops.knowledge-base.dev/",
    "https://sample_ops.knowledge-base.dev/#/phone",
    "https://sample_ops.knowledge-base.dev/launch/"
  ],
  "qa_walk_report": "../.qa/qa-walk-report.json",
  "dmaic_report": "../.qa/dmaic-report.json",
  "prfaq_promises": [
    { "id": "onboard-4-place", "claim": "4-place onboarding without BGV", "qa_step_id": "adm14-verify-approve" },
    { "id": "auto-face-match", "claim": "Automatic face-match scoring", "status": "coming" }
  ],
  "files": {
    "prfaq": "PR-FAQ.md",
    "manual": "HELP-MANUAL.md",
    "admin_onboarding": "ADMIN-ONBOARDING.md",
    "guide_html": "what-is-sample_ops-guide.html",
    "guide_pdf": "What-is-sample_ops-Guide-and-FAQ.pdf",
    "email_html": "team-rollout-email.html",
    "email_draft_eml": "team-draft.eml",
    "video_web": "video-v2/sample_ops-launch-v2-web.mp4",
    "video_srt": "video-v2/sample_ops-launch-v2.srt",
    "video_index": "video-v2/index.html",
    "qr_assets": ["video-v2/assets/brand/qr-sample_ops.svg"]
  },
  "music_licence": {
    "track": "Original editorial score",
    "source": "video-v2/assets/audio/compose_score.py",
    "permitted_use": "royalty-free-verified",
    "file": "MUSIC-LICENCE.md"
  },
  "allow_local_urls_in": []
}
```

## 2. Audience-Scoped URL Rules & Anti-Drift Invariants

| `audience` | Tailnet (`*.example.internal`, `100.64.0.0/10`) | `localhost` / `127.0.0.1` | Raw `:port/` |
|---|---|---|---|
| **`public`** | **FAIL** across shippable docs, PDF, SRT, email, QR | **FAIL** | **FAIL** (except `allow_local_urls_in`) |
| **`internal`** | **PASS** (internal tailnet tools like simulator) | **FAIL** | **PASS** inside tailnet URL or allowlisted file |

- **`docs_tree` hash:** SHA-256 over sorted relative paths + bytes inside `--dir`, **excluding** `preflight-report.json` and `.launch/preflight-report.json`.
- **Zero product-path diff vs `HEAD` AND `main_ref`:** `git diff --name-only <target_sha> HEAD` AND `git diff --name-only <target_sha> <main_ref>` + `git status --porcelain` must have 0 changed product paths (outside `launch/`, `docs/`, `.launch/`, `.qa/`, `node_modules/`). Catches feature-branch squash drift (`origin/main` moving ahead of feature `HEAD`).
- **Prose SHA freshness:** `main @ <sha>` / `captured from (<sha>)` mentions in `guide_html`, `guide_pdf`, `email_html`, `prfaq`, `manual` must match `target_sha`.
- **Raster PDF QR & Seeded Captures:** Decode PDF QR via `pdftoppm` + `zbarimg`; if `zbarimg` is absent, record an explicit `not_verified[]` item with `owner` + `manual_check` (phone scan). Audit PDF text and screenshots for `.invalid`, `System Import`, or leaked `₹`/PII.

## 3. Cross-Provider Adversarial Review (`A28`, Before Preview Send)

Run on a **different provider** from the author before sending Target A preview:
> Review this launch pack (`PR-FAQ.md`, `HELP-MANUAL.md`, `ADMIN-ONBOARDING.md`, extracted PDF text, `team-rollout-email.html`, `launch.config.json`, `preflight-report.json`) against live `git HEAD`, `main_ref`, and `/healthz`. Flag: (1) any claim not backed by `qa-walk-report.json` or marked `coming`, (2) any leaked tailnet/localhost URL, `.invalid` user, PII, `₹`, or token, (3) any recipient list anomaly, (4) any drift across email, PDF, video, and live UI labels. Output `PASS` or `FAIL` with `file:line` citations.

## 4. Day-0 Hypercare & Rollback Runbook (Pre-Committed Before Send)

Before sending Wave 2/3, document in `launch/` (or `ops/RUNBOOK.md`):
- **Day-0 Watch Window (first 4 hours):** Named hypercare owner monitors `/healthz` + `/readyz`, container logs (`5xx` / unhandled errors), auth/OTP delivery, Wave 1/2 onboarding activations, and the support reply channel.
- **Triage & Pause Trigger:** Any P0 (data loss, RBAC/commercial leak, login brick, >2% 5xx) → **immediately pause next email wave** and trigger rollback.
- **Rollback Steps (explicit, tested):**
  1. Restore previous app container image/commit via canonical deploy script + restore previous nginx config in place (`nginx -t && nginx -s reload`).
  2. **Never roll back forward-only DB migrations**; disable broken feature flag/route or restore expand-contract compatibility view instead.
  3. Re-probe `/healthz`, `/readyz`, and affected flow before resuming waves.

## 5. Day-7 & Day-30 Outcome Loop (Back to Station 1 `prd.md`)

Launch is NOT done when the email sends — close the product loop against Station 1's `prd.md`:
- **Day-7 Check (Adoption & Paper-Cuts):** Measure Wave 1/2/3 activation rate (`invited` → `active`), core flow completion vs baseline, top 5 support questions/confusion points, and **guardrail / counter-metrics** (error rates, approval latency, manual fallback usage). Log findings in `launch/` + feed urgent friction into next `qa-walk` / hotfix slice.
- **Day-30 Check (Outcome Metric Verdict):** Compare real 30-day observed data (`n`, window) against `prd.md`'s **Target Outcome Metric** (`baseline -> target`) and `PR-FAQ.md` pilot threshold. Append the measured delta + next product decision (`iterate` | `expand` | `retire`) into `specs/<NNN>/prd.md` `## Revisions` so Station 1 learns from live reality.
