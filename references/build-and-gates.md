<!-- rigor: small -->
# Build, Click-QA, DMAIC Proof & Launch (`references/build-and-gates.md`)

> Bound by plain-English prose standards (P, C1-C6). Conveyor glue linking specialist manuals — never duplicates them: `RIGOR-ALGORITHM.md`, `/spec`, [`station-architecture-and-ponytail.md`](station-architecture-and-ponytail.md), [`station-eng-data-and-ops.md`](station-eng-data-and-ops.md), [`station-security.md`](station-security.md), and [`station-dmaic-and-proof.md`](station-dmaic-and-proof.md).

## 0. Formal Plan Lock Gate (Before Any Code on `T1`–`T4`)

- Write `plan.md` (via `/spec`, zero `[NEEDS CLARIFICATION]`, decisions-most-likely-to-change on top, exact file allowlist) + `.rigor.md` (Q0–Q6 via `rigor-gate.sh --validate`, run **RED** first with `rigor-run.py`).
- Any file edit outside the allowlist stops the line until the plan is updated; follow `AGENTS.md` two-way/one-way door edict (cross-provider `A28` first on one-way doors; explicit yes on destructive ops).

## 1. Pillar 2a — Pack, Compounding Decisions & `plan-qa` (Pre-Assemble)

1. Author the minimal engineering pack from locked Pillar 1 artifacts (`T2`/`T3`/`T4`), delegating architecture via `/manuf-product-design`:
   - `architecture.md`: HLD, interfaces/contracts, shared-state coupling map (§9.4), risks + detection guards (keep separate `lld.md`/`risks.md` only on >50k LOC monorepos).
   - **One-Way-Door 6-Decision Lock (MUST lock before any code — 15x cost multiplier, engineering reference):**
     1. **DB engine & schema** (relational invariants, unique constraints, foreign keys, index plan).
     2. **External API contracts & webhook boundaries** (versioning, `Idempotency-Key`, webhook deduplication via `Webhook-Id`, constant-time signature verify, fast `200 OK` before async work).
     3. **Money & bitemporal time** (integer minor units `bigint` + ISO currency, never floats; UTC `timestamptz` separating event/business time from record time + explicit display TZ).
     4. **Primary key & partitioning strategy** (clustered-index locality, monotonic/UUIDv7 vs UUIDv4).
     5. **Deletion, retention & audit model** (hard delete vs soft archive vs append-only partitioned audit ledger; `inactive != archived != deleted` + superseding corrections).
     6. **Core lifecycle state codes & lookup vs enum taxonomy** (`E1`/`E1a` `xxyy` integers; lookup tables for evolving domain types vs enums for closed engine states).
   - Verify `prd.md` **Settled Decisions** (every one carrying `ruled_by`) and **`TRACE`** carry-forward (no approved requirement dropped without the owner's dated approval).
   - `manifest.json`: machine DAG (`components[]`, `ui_screens[]`, verification commands).
   - `components/CN.md`: 7 executor-proof fields (`PLACEMENT`, `CODE`, `COMMANDS`, `EXPECTED`, `PRECONDITIONS`, `POSTCONDITIONS`, `STOP`) + YAGNI rung + optional second-model tier (`cheap|code|adversarial|native`). Zero dummy/placeholder prod tokens.
2. Run mechanical + plan-gap validation:
   ```bash
   bash scripts/manuf-pack-validate.sh specs/NNN-feature
   # when repo has >1 pack, verify cross-pack gate chains, symbols, and golden-thread order
   ```
3. Run `/manuf-design-qa` and write the commit-bound stamp (`>= A` required before assemble):
   ```bash
   bash scripts/manuf-qa-stamp.sh write design-qa specs/NNN-feature <GRADE> --notes='plan-qa'
   bash scripts/manuf-qa-stamp.sh check design-qa specs/NNN-feature --min=A
   ```

## 2. Pillar 2b — Machine, Assemble & Zero-Downtime Migrations

Follow `/manufacture` (`assemble` for `T2`/`T3`/`T4`; `change` with `.rigor.md` for `T1`):
- **§9 ritual:** `Diagnose -> Machine -> Fit-check (BEFORE/AFTER) -> Map-couplings -> Harden-entries`.
- **UI fidelity rule:** implement vendored `specs/NNN-feature/design/*` faithfully; save side-by-side screenshot PNGs into `<pack>/.qa/visual/*-compare.png` (valid `\x89PNG` >= 100B) and inspect every diff PNG with `read_file`.
- **Expand-Contract Schema Migrations:** Never ship a breaking `DROP`/`RENAME`/`NOT NULL` cut in one deploy alongside running old app code:
  1. **Expand:** add nullable/default column or new table; deploy dual-write/backfill (`idempotent` batch); verify backfill completeness.
  2. **Switch:** read from new column/table once 100% backfilled; deploy app reading new contract.
  3. **Contract:** drop old column/constraint in a *separate* follow-up PR after soak. Keep a pre-deploy DB snapshot + tested rollback command on disk before any prod migration.
- **Multi-provider dispatch:** optionally route component builds to an independent second model/provider by tier; stop the line on any failed AFTER check or suite count drift.

## 3. Pillar 2c — Structured Click-by-Click QA, Adversary & Merge/Deploy Gates

Run `/manuf-qa` + `click-qa.md` before any PR/merge (skip browser pass only on `T0`/`T2`):

1. **Scaffold & run Click-QA (`qa-walk`)**:
   ```bash
   python3 scripts/qa-walk-init.py specs/NNN-feature
   node scripts/qa-walk-runner.mjs specs/NNN-feature/.qa/qa-manifest.json
   python3 viewport-audit/sweep.py "$APP_URL" <routes...>
   ```
   - 80/20 rule: declarative `.qa/qa-manifest.json` (zero `if`/`loop`) + <=150-LOC `.qa/qa-hooks.mjs` (no un-allowlisted browser scripts).
   - Verifies 3 core oracles (refusal/RBAC, broken runtime/blank install, forbidden/dummy copy) + full torture playbook (multi-tenant negative RBAC, double-click idempotency, TZ/midnight/leap boundaries, `409` concurrency, upload/CSV formula injection, `1,000+` row pagination, dynamic `prefers-color-scheme` dark/light parity, keyboard/WCAG 2.2 AA).
   - Runner derives `computed_grade` in `.qa/qa-walk-report.json` bound to `product_tree` SHA-256 (excludes `.qa/` and `launch/`). Any `failed > 0`, `flaky > 0`, or `p0_not_verified > 0` caps grade below `A`.
2. **Cross-provider adversarial review (`A28`) + Pressure-test**:
   - Run cross-provider `adversary` pass on the real diff (`mutation`, `exception`, `control`, `coupling`, `api-real`, `real-sot`) + `/stress-test`.
3. **Write commit- & report-derived QA stamp (D47 anti-bypass enforced):**
   ```bash
   bash scripts/manuf-qa-stamp.sh write manuf-qa specs/NNN-feature <GRADE> \
     --env=<local|staging|prod> --from-report=specs/NNN-feature/.qa/qa-walk-report.json --notes='...'
   bash scripts/manuf-qa-stamp.sh check manuf-qa specs/NNN-feature --min=A
   ```
   - `manuf-qa-stamp.sh` rejects empty/`"-"`/missing commit SHAs, invalid U13 PNGs, stale `product_tree` SHA-256, and any grade above `qa-walk-report.json`'s `computed_grade`.
   - `manuf-qa-check.py` (D47) enforces `manuf-qa >= A` on PR/merge (`gh pr merge`, `git merge`, `git push main`) and `A+++ --env=prod` on deploy scripts — including **code-only PRs** in pack-managed repos (matched via `components/*.md` placement, `.session/ACTIVE`, `specs/<slug>` branch, or latest pack fallback).
   - Always run `/ship-verify` live probe after deploy (`SERVED == BUILT`).

## 4. Pillar 3 — DMAIC Proof, Launch, Day-0 Hypercare & Control Loop

1. **Stage 5 Statistical Proof** via [`station-dmaic-and-proof.md`](station-dmaic-and-proof.md) + [`../scripts/dmaic-check.py`](../scripts/dmaic-check.py):
   - Compare real pilot/production observations against Stage 1 locked baseline (`--better lower|higher`, `n >= 20` per arm, `alpha <= 0.05`, Welch t / Wilcoxon `--paired` / Mann-Whitney U / Fisher exact + bootstrap 95% CI + `p90_regressed: false` + Factory Physics Curve Shift). Write **`<spec>/.qa/dmaic-report.json`** (inside `.qa/` so `product_tree` stays intact!) before broad marketing claims.
2. **Stage 6 Launch & Adoption Handoff** via `/product-launch`:
   - **`mini` track:** `/ship-verify` live URL + `ADMIN-ONBOARDING.md` + `HELP-MANUAL.md` (`/faq`) + rollout email draft + `launch-preflight.mjs`.
   - **`full` track:** adds `/pr-faq`, `what-is-X` A4 PDF (bold numeric claims gated on `dmaic-report.json`), built-in in-product guides, role-by-role manuals, `director` (PR `#224` when merged) + `/hyperframes` video (`*-web.mp4 <= 15 MB` + synced `.srt`), MIME preview email + **DRAFT-only** team `.eml` awaiting the owner's explicit send approval.
3. **Day-0 Hypercare & Rollback Gate:**
   - First `2h` + `24h` post-cutover: verify live `/healthz` + `/readyz` SHA, worker/cron heartbeats, `5xx` rate, and break-glass admin login; confirm rollback trigger threshold (`5xx > 1%` or P0 auth/data fault -> execute tested rollback command immediately).
4. **Day-7 & Day-30 Control Loop (Closes Back to Stage 1):**
   - Measure real production telemetry against Stage 1 `prd.md`'s **Outcome + Supporting + Counter/Guardrail metrics** (`baseline -> target`) using SPC Rule-1 control limits (`XmR`/`p'`/`u'`).
   - If the outcome missed target or a counter-metric regressed, do NOT bolt on Band-Aids — open a `T3` slice or `/five-step` cut back at **Stage 1** with the measured evidence.

## 5. DO-CONFIRM Checklist (8 Killer Items)

- [ ] **Formal Plan + Rigor Locked:** `plan.md` has zero `[NEEDS CLARIFICATION]`; `.rigor.md` validates + ran RED first + green `.rigor.receipt.tsv` at finish.
- [ ] **6 One-Way Doors, Security & Ponytail Passed:** DB/API/money-time/PK/retention/lifecycle + STRIDE/ASVS/DPDP (`station-security.md`) + 7-rung ladder & `/ponytail-review` (`station-architecture-and-ponytail.md`) + `manuf-pack-validate.sh` VALID + `.qa/design-qa.json >= A`.
- [ ] **Safe Migration & Ops Ready:** 6-step expand-contract (`lock_timeout`, `CONCURRENTLY`, `NOT VALID`), `D14` tested restore, `D15`/`D16`/SRE burn-rate alerts (`station-eng-data-and-ops.md`).
- [ ] **No Invented UI / Dummies:** built UI matches `design/` (comparison PNGs >= 100B inspected) with zero dummy prod tokens.
- [ ] **Click-QA Torture Green on HEAD:** `.qa/qa-walk-report.json` `failed=0`, `flaky=0`, `p0_not_verified=0`, `product_tree` matches `HEAD`; `not_verified[]` explicitly owned.
- [ ] **Cross-Provider Verified + Secret Scan:** `A28` adversary pass + `/stress-test` + `/secret-scan` resolved real findings on final diff.
- [ ] **Stamp Valid (`D47`) & Live Served == Built:** `.qa/manuf-qa.json` derived from report (`>= A` merge, `A+++ --env=prod` deploy); `/ship-verify` confirms `/healthz` SHA + zero Day-0 regression.
- [ ] **DMAIC Proof & Adoption Closed:** `dmaic-check.py` ran (or marketing copy explicitly marked `"pilot — baseline pending"`); `launch-preflight.mjs` exits `0`; the owner send gate intact.
