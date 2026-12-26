<!-- rigor: small -->
# PR/FAQ Sync & "What Is X" Guide + PDF Craft

Station 1 (`references/station-prfaq.md`), `/pr-faq`, `/faq`, and `/writing-style` own Working Backwards prose and rules — **never duplicate or contradict them here**. This reference owns syncing Station 1's `PR-FAQ.md` to live `target_sha` and producing a crisp, overflow-free A4 `"What is X"` guide + PDF.

## 1. Sync (Never Invent) Station 1's `PR-FAQ.md`

- **Single source of truth:** Start from `specs/<NNN-feature>/pr-faq.md` authored at Station 1. Do NOT invent a second product story at launch time.
- **Pre-launch delta sync:** Update ONLY what changed during build/QA:
  1. Pin exact live URL (`https://...`), dateline, and `target_sha` (`repo @ <sha>`).
  2. Replace any `[DRAFT QUOTE — requires sign-off]` only if the named person explicitly signed off; otherwise keep the `[DRAFT QUOTE]` tag (or omit unapproved quotes on external/team PDFs).
  3. Move any cut or deferred capability into the **Included vs Deliberately Outside / Coming** section — never leave stale promises in prose!
  4. Resolve or carry forward every `OQ` with concrete `Owner + ETA`.

## 2. Promise-to-`qa-walk` Step Reconciliation Table

Every capability promised in `PR-FAQ.md` or the `"What is X"` PDF MUST appear in `launch.config.json` `prfaq_promises[]` and in a launch reconciliation table:

| Promise ID | PR/FAQ Claim | Mode (`live` \| `coming`) | `qa-walk` Step ID & Status | Notes / Scope Guard |
|---|---|---|---|---|
| `onboard-4-place` | 4-place onboarding without BGV | `live` | `adm14-verify-approve` (`passed`) | Verified on `target_sha` |
| `auto-face-match` | Automated face-match scoring | `coming` | `n/a` (explicitly marked `coming`) | Manual side-by-side review today |

- **Gate:** `launch-preflight.mjs` fails if any `live` promise lacks a `passed` `qa_step_id` in `.qa/qa-walk-report.json` (on matching `commit_sha`, `failed === 0`), OR if a `coming` capability is presented as live in prose.

## 2b. Stage 5 Statistical Proof Claim Gate (Before Bold Outcome Numbers)

- **No unproved before/after hero stats:** Do **NOT** print bold comparative outcome claims (e.g. *"cut turnaround by 42%"*, *"reduced bad visits from 39% to 12%"*, *"saved Rs 15,000/day"*) in `PR-FAQ.md`, `"What is X"` HTML/PDF, or rollout emails without a passing `.qa/dmaic-report.json` produced by `skills/manuf/scripts/dmaic-check.py` (see `references/station-dmaic-and-proof.md`).
- **Required proof fields:** Pass `--spec specs/<id>` to `launch-preflight.mjs` so it reads strictly `<spec>/.qa/dmaic-report.json` (no unrelated repo fallback). That JSON must record `verdict === "IMPROVED"`, `command` in `compare|proportions`, `better` in `lower|higher`, `n_pre >= 20` and `n_post >= 20`, `alpha <= 0.05`, `p90_regressed === false`, `zero_variance === false`, ordered `ci_95` strictly agreeing with `better`, and 64-hex `data_sha256` (surface `autocorr_warn` / `p90_inconclusive` if `true`). A human reviewer must still verify each claimed number matches the measured effect in that report.
- **Fallback for anything other than `IMPROVED`:** Whenever `dmaic-report.json` is absent or holds any verdict other than `"IMPROVED"` (including `REGRESSED`, `MEAN_P90_CONFLICT`, `NO_CLEAR_SHIFT`, `INSUFFICIENT_BASELINE`), tag every interim comparative claim **`"pilot — baseline pending"`** (or state only descriptive counts with `n` and date window, never a causal lift).

## 3. `"What Is X"` A4 HTML → PDF Craft (7-Section Blueprint)

Build a single self-contained HTML (`@page { size: A4 portrait; margin: 11mm 12mm; }`, `-webkit-print-color-adjust: exact`) using ONLY local `assets/` (zero remote font/image hotlinks that break offline or print blank):

1. **Cover + Executive Summary + 4 KPI Tiles:** Product title, 1-sentence BLUF value promise, live URL banner (public HTTPS or explicit tailnet notice if `internal`), and 4 concrete numbers (e.g. `Live Screens`, `Onboarding Steps`, `Languages`, `Mandatory Installs = 0`).
2. **Included vs Deliberately Outside / Coming Table:** 3 columns (`Live Today` | `Deliberately Outside / Optional` | `Why`) — prevents support expectations drift.
3. **Architecture / How We Built It:** Plain-English stack summary (DB/API/web/offline), security & privacy posture (RLS, `no-referrer`, PII/secret guards), deterministic rules vs AI fallback boundary, and exact source commit (`repo @ target_sha`).
4. **Core End-to-End Flow:** Numbered step cards (`1..N`) using exact live button/screen names verified by `qa-walk`.
5. **Live Desktop & Mobile Screenshots:** Real captures from `target_sha` (`2880x1800` desk, `780x1688` mob) on sanitized/seeded data — zero `[awaiting live web capture]`, zero raw `₹` prod amounts or personal emails.
6. **Role Directory, Troubleshooting & Film Strip:** Concise role table, top 5 troubleshooting fixes, launch film contact sheet (`contact-sheet.jpg`), and QR pointing to `base_url`.
7. **Promise Reconciliation, Credits & `## Next actions`:** Attribution, verified sources, and `- [ ] verb | owner | due: YYYY-MM-DD | proof` items.

## 4. Typography, Pagination & Visual `pdftoppm` Checks

- **Print CSS invariants:**
  - `h2, h3 { break-after: avoid; page-break-after: avoid; }` — ban orphan headings at page bottoms.
  - `.shot, .box, .kpi, .step4, tr { break-inside: avoid; page-break-inside: avoid; }` — never split a screenshot caption or table row across pages.
  - Footer on every page: `<Org> · <Product> · Page X of Y · <Date>` (`@bottom-left`/`@bottom-right` or `.foot` inside explicit `.page` blocks).
  - Continuous `.ln` margin line numbers on formal PR/FAQs per `/pr-faq`.
- **Mandatory render + eye verification:**
  ```bash
  chromium --headless --disable-gpu --no-pdf-header-footer --print-to-pdf=What-is-X.pdf what-is-x.html
  pdftoppm -png -r 150 What-is-X.pdf pdf-check/page
  pdftotext What-is-X.pdf - | bash <skills-dir>/auteur/scripts/anti-slop-lint.sh --prose -
  ```
  - Open every `pdf-check/page-*.png` by eye: reject horizontal clipping (`scrollWidth > clientWidth`), broken `<img>` (`naturalWidth === 0`), overlapping text, or a trailing 2-line overflow page (tighten spacing or rebalance sections rather than shipping an awkward orphan page).
