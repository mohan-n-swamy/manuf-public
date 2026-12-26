<!-- rigor: small -->
# Rollout Email, MIME Previews, Send Waves & Audit Receipt

Emailing humans is a **one-way door**. Never go straight from HTML draft to team blast.

## 1. 600px HTML & Plain-Text Craft (Email-Client Hardening)

- **Layout:** `600px` max-width centered `<table>` (`role="presentation"`, `cellspacing="0" cellpadding="0"`). Use **100% inline CSS** (never `<style>` classes, CSS grid, flexbox, or CSS custom properties — Gmail/Outlook strip them).
- **Dark/Light Client Quirks & Outlook MSO Safety:**
  - Set explicit background and foreground hexes on every container (`#f3f1ee` outer, `#ffffff` card, `#121110` header with `3px solid #f26b1d` accent, `#17140f` body ink, `#c2410c` links) so Gmail/Apple Mail auto-dark-mode inversion keeps legible contrast.
  - Keep CTA buttons simple (`<a>` with `display:inline-block;padding:11px 22px;background:#f26b1d;color:#ffffff;font-weight:700;border-radius:8px;text-decoration:none`), plus optional `<!--[if mso]>` fallback if Windows Outlook desktop dominates.
  - Set `alt="..."`, `display:block;border:0;width:100%;max-width:532px;height:auto` on all inline images.
- **BLUF Content Order (`/writing-style`):**
  1. **Header:** Org + programme eyebrow, outcome headline (`<Product> is live on <domain>`), 1-line summary.
  2. **Opener:** Who gets it, what changes today, exact public HTTPS (or `internal` tailnet) URL.
  3. **Inline Visuals (`full` only):** `cid:video_preview` GIF (`<= 1 MB`) + playback note naming attached `*-web.mp4` & `.srt`; **Required Reading** card (`border-left:4px solid #f26b1d`) with `cid:pdf_cover` JPG + 1-sentence PDF summary.
  4. **Role Changes Box:** `<= 5` crisp bullets telling each role their day-one action.
  5. **Primary CTAs + Sign-in + Reply Routing:** Direct CTA buttons, exact sign-in method (zero passwords/tokens), and **explicit support owner + reply channel** (never ambiguous or dead `no-reply`).
  6. **Footer:** Credits, music credit + link (`full`), and distribution notice (*"Internal Your Org distribution only"*).
- **Plain-Text Fallback:** Always attach a clean `text/plain` alternative carrying all URLs, role steps, and support owner.

## 2. Two-Target MIME Build (`multipart/mixed` → `related` → `alternative`)

1. **Target A — Sponsor Preview (`<product>-review.eml`):**
   - `To:` Owner / designated sponsor ONLY.
   - Prepends: (a) **Full Recipient Audit Table (`# | Name | Email | Role | Channel: To/Cc/Bcc`)**, (b) **Live Link Table** (all URLs + verified HTTP status), and (c) **Known Limits / Open Items**.
2. **Target B — Team Rollout Draft (`<product>-team-draft.eml`):**
   - Full `To:` / `Cc:` / `Bcc:` headers, identical tested HTML/plain/attachments, header **`X-Status: DRAFT`**, total MIME payload **`< 25 MB`**. Never sent automatically.

## 3. Segmented Send Waves (Never Big-Bang Cold)

| Wave | Timing | Audience | Goal | Gate to Next Wave |
|---|---|---|---|---|
| **Wave 1** | `T - 24h` | Provisioned Admins & Ops Heads (`ADMIN-ONBOARDING.md`) | Activate 1:1 invite links, verify `200`/`403` scope, confirm `admins` table = `active` | All Wave 1 admins active; 0 P0 auth issues |
| **Wave 2** | `T + 0` | Pilot cohort (`5–20` users / 1–2 sites) | First real-world shifts/tasks under Day-0 hypercare | Day-0 check clean; 0 P0/P1 blockers |
| **Wave 3** | `T + 24–48h` | Full target team (`DRAFT` `.eml`) | Org-wide adoption with verified FAQ + manual + film | Explicit Owner approval after preview + Wave 2 |

## 4. Pre-Send Checks & Audit Receipt

1. `launch-preflight.mjs` passes (`exit 0`).
2. Render email HTML in headless Chromium at `600px` and `390px`: assert `scrollWidth <= clientWidth` and zero broken `<img>`.
3. Complete cross-provider adversarial review (`A28`), send Target A preview, and **STOP** for explicit Owner approval.
4. Immediately after sending each wave, write `LAUNCH-YYYY-MM-DD.sent.json`:
   ```json
   {
     "status": "SENT",
     "wave": "wave-3-team",
     "verified_at": "ISO-8601 UTC",
     "message_id": "<gmail-id>",
     "headers": { "from": "...", "to": "...", "cc": "...", "subject": "..." },
     "body_matches_reviewed_draft": true,
     "served_artifact_sha": "<target_sha>"
   }
   ```
