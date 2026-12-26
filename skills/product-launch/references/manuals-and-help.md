<!-- rigor: small -->
# Manuals, Admin Onboarding & Operator Runbooks

A launch fails on Day 1 if users do not know their first 5 minutes, admins lack credentials, or internal jargon leaks into user docs.

## 1. Role-by-Role Quick-Start Cards (`HELP-MANUAL.md`)

Open with a **Quick Start (5-minute)** matrix (`Role | Device | Entry URL | Install Required?`), followed by one compact card per active role:
- **First 5 minutes:** Exact sign-in method (Google SSO vs 1:1 invite link + PIN), first screen landed on, and how to verify setup worked.
- **Top 5 jobs:** Action → exact screen/route → **exact button/tab labels** verbatim from `qa-walk` (never invent labels or shorten button copy).
- **Boundaries & escalations:** What this role *cannot* see/do (scoped data, masked commercial fields) and who resolves exceptions.

## 2. PWA / Mobile Install & Offline Recovery

Whenever the product ships a mobile browser app / PWA:
- **Android (Chrome):** Open `<entry_url>` → 3-dot menu (top right) → **Add to Home screen** → **Install / Add**.
- **iPhone (Safari):** Open `<entry_url>` → **Share** (square with arrow) → **Add to Home Screen** → **Add**.
- **Optional native add-on rule:** State explicitly *who* needs it (e.g. `sample_ops.apk` ONLY for pocket-locked background GPS trails) and tell everyone else to stay 100% in the browser.
- **Offline & cache tips:** Explain what queues locally offline vs requires network, and document hard-refresh recovery (`Cmd+Shift+R` / clear site data; `sw.js` must never cache `/v1/*` or signed URLs).

## 3. `ADMIN-ONBOARDING.md` (Mandatory Before Wave 1 Email)

Maintain an auditable provisioning ledger with **zero secrets in git**:
1. **Provisioned Admins Table:** `Person | Employee Code | Email | Role | Scope | State (invited | active)` — plus a named **Break-Glass Owner** account.
2. **Data Quirks / Temporary Workarounds:** Record any schema constraint workarounds (e.g. reserved non-routable placeholder phone `+910000000002` when `staff.phone` is `NOT NULL`) with an explicit `## Next actions` cleanup item.
3. **Adding Future Admins & Resets:** Exact UI path (`Users → Add user`, mandatory scope fields like `Home branch` for `supervisor`, `Admins → Reset web sign-in`).
4. **1:1 24-Hour Invite SOP & Escalation:**
   - One-time activation / set-password links (`link_token=...`, OTPs) MUST be sent in private 1:1 emails/messages — NEVER inside `ADMIN-ONBOARDING.md`, team rollout emails, or group chats.
   - Document expiry (`24h`), single-use behavior, and who re-issues expired links (`Escalation owner`).

## 4. `HOW-TO-MODIFY.md` (Technical / Simulator / Collaborator Handoffs)

Mandatory when engineers, analysts, or external AI assistants will tune or extend the system post-launch:
1. **Repo & Branch Rules:** Clone URL, base branch, personal branch prefix (`<name>/<topic>`), PR-only merge rule (never push `main`/`master`).
2. **Run & Test Commands:** Exact commands + expected pass lines (`ALL X/X TESTS PASSED`, build command).
3. **What to Change & Where Table:** Map domain edits (`prices`, `shifts`, `layouts`, `scenarios`) to data files vs frozen engine code.
4. **Invariants & `"For the AI reading this"`:** Numeric units (integer paise, UTC timestamps, percentiles), frozen directories (`docs/sources/`), and mandatory pre-PR test checks.

## 5. In-App `/manuals` & Contextual `?` Help Parity

When the app embeds in-app help (`/manuals/:roleKey` + persistent `?` Help button):
- **Declared posture per role:** Field roles default to `mobile` (`390px`); desk/admin roles default to `desktop` (`1280px`), with toggle to inspect either.
- **Live board parity:** Mount real vendored/compiled components inside a clearly badged `Sandbox` / `Sample mode` frame; assert **0 non-`GET` writes** during playback.
- **Security & copy parity:** Enforce role scoping (`403` before `404` for outside roles), commercial redaction (`DM-W307`), zero `@example.com` emails or internal spec codes (`DM-W*`, `ROLE_CODE`) in `web/dist`, and keep external `HELP-MANUAL.md` labels synchronized with `/manuals`.

## 6. Troubleshooting Table & Readability / Accessibility Check

Include a **Symptom → Cause → Exact Fix** table covering: expired 1-time link, camera/GPS permission blocked, stale SW cache after deploy, outside-geofence drift, disabled approve button (near-match names), and map tiles blocked by proxy.
- **Readability & A11y gate:** Run `anti-slop-lint.sh --prose` on `HELP-MANUAL.md` (`exit 0`); verify plain grade-8 English, zero horizontal overflow at `375px` on `/manuals`, keyboard focus on Help/close buttons, and flag any unreviewed non-English draft notices explicitly.
