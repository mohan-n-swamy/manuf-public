<!-- rigor: small -->
# Station 3b — Engineering, Data Migrations, Testing & Ops (`references/station-eng-data-and-ops.md`)

> Bound by plain-English prose standards (P, C1–C6). Point to canon — never copy rules verbatim: `2-engineering-and-code.md` (`E1`–`E23`), `4-testing-and-iteration.md` (`T1`–`T10`), `5-deploy-scale-maintain.md` (`D1`–`D16`), `8-integrations.md` (`I1`–`I21`), [`station-architecture-and-ponytail.md`](station-architecture-and-ponytail.md).

## 1. Zero-Downtime Postgres 6-Step Expand-Contract (`D3`, `D9`, `D14`)

Never rename/drop columns or hold long table locks against a running app. Run risky migrations in separate deploys:
1. **Expand (additive, lock-safe):** Begin every DDL transaction with `SET LOCAL lock_timeout = '2s';` (fail fast rather than queueing app reads behind `AccessExclusiveLock`). Run `CREATE INDEX CONCURRENTLY` **outside** any `BEGIN...COMMIT` migration wrapper; if a concurrent build fails, it leaves an `INVALID` index (`pg_index.indisvalid = false`) that must be cleaned up with `DROP INDEX CONCURRENTLY` before re-running. Add new `CHECK`/`FK` constraints as `NOT VALID`, then validate in a separate step (`VALIDATE CONSTRAINT` takes `ShareUpdateExclusiveLock`, non-blocking).
2. **Dual-write + trigger recursion sentinel:** Dual-write old and new shapes idempotently; if using sync triggers, guard with `current_setting('app.in_sync', true)` so cross-table triggers cannot loop.
3. **Throttled batched backfill:** Keyset-paginate batches (`1,000–5,000` rows, `50–200ms` pause) with `WHERE target IS NULL`; watch `pg_stat_activity` for `wait_event_type = 'Lock'`.
4. **Async shadow reads + normalization:** Shadow-read both paths asynchronously and normalize UTC `timestamptz` truncation, integer-paise/float rounding, and explicit sort tie-breakers before switching reads.
5. **Cut over -> soak -> contract:** Flip read toggle, soak one release, remove old writes, then drop legacy columns/tables in a later deploy.
6. **Backup & RLS safety (`D9`, `D14`):** Run `pg_dump -Fc` using a role with `BYPASSRLS` (or superuser). `pg_dump` defaults to `row_security = off` and fails loudly rather than silently skipping rows; **never** pass `--enable-row-security`. Log backup ID + timestamp, and rehearse restore + rollback on a copy first.

## 2. Testing Split (`T4`–`T6`) — Ban Mock-Heavy False Greens

| Layer | What Runs Here | Hard Ban |
|---|---|---|
| **Unit** | Pure domain math, parsers, state machines (`E1`, `A1`) | **Never** mock SQL, RLS, or auth guards to claim security/persistence |
| **Real-DB & Contract (`T4`–`T6`)** | Test what is expensive to get wrong (`T4`: state machines, role permissions, integer money, TZ/fiscal boundaries, reclaim); reproduce before fixing (`T5`) against ephemeral Postgres (`migrations` + `FORCE RLS` + `withRlsTx`) | **Never** SQLite/in-memory DB substitutes for Postgres RLS/triggers |
| **Live E2E (`qa-walk`)** | Unmocked browser/PWA click flows (`click-qa.md`): blank cold-start, media `naturalWidth > 0`, dynamic `prefers-color-scheme`, `viewport-audit` | **Never** count compile-only or mocked fetch as flow proof |

## 3. Single-VPS Budgets (`D15`), Jobs (`D16`), Webhooks & `429` (`I5`–`I18`)

- **Single-VPS resource budgets (`D15`):** Set systemd `MemoryMax`, `CPUQuota`, `Restart=on-failure`, DB pool `max` (leaving head-room for migrations/backups), `journald` `SystemMaxUse=` + logrotate, and disk `<80%` pre-exhaustion alerts.
- **Jobs (`D16`):** Acquire durable advisory/row lock (zero overlapping runs), make work units idempotent, track per-record retry count, route poison rows to a dead-letter/quarantine table with a documented CLI replay command, and fire staleness alerts (`D6`).
- **Webhook single-query log & `429` backoff (`I5`–`I9`):** Check byte length then `crypto.timingSafeEqual` over raw HMAC bytes **first**; record the dedupe key (`webhook_id`, `event_type`, `company_id`, `outcome`, `raw_payload`) in **one single-query audit insert ONLY after the HMAC signature check passes** (prevents unauthenticated attackers from poisoning dedupe keys). Classify retryables (`429`, `5xx`, timeout) vs terminals (`400`, `403`, `404`), honoring `Retry-After` + jittered exponential backoff.

## 4. Google SRE 4 Golden Signals & Multi-Burn SLO Alerting

Instrument every live service on the **4 Golden Signals**:
1. **Latency:** `P50`/`P95`/`P99` split **success vs error** (fast `500`s must not mask slow `200`s).
2. **Traffic:** Requests/sec, active jobs/min, queue depth.
3. **Errors:** Explicit `5xx`, failed jobs, **and** silent wrong-content `200`s (e.g. empty/fallback payloads).
4. **Saturation:** RAM %, DB pool %, disk %, CPU load.

**Multi-window multi-burn-rate SLO alerts** (99.9% SLO example; precompute rates via **recording rules**, link **every alert to a 1-page runbook**):

| Burn Rate | Long / Short Window | Action | Purpose |
|---|---|---|---|
| **`14.4x`** | `1h` AND `5m` | **Page** | Fast spike burning ~2% monthly budget in 1h; clears quickly |
| **`6x`** | `6h` AND `30m` | **Page** | Sustained outage burning ~5% budget in 6h |
| **`1–3x`** | `1–3d` AND `2–6h` | **Ticket** | Slow error-budget leak; zero 3am false pages |

- **Low-QPS adjustment:** On internal tools (`<100 req/5m`), require `min_events` (e.g. `>= 3–5` errors) or widen the short window (`15m`–`1h`) so one transient blip never wakes someone.

## 5. Hard-Won Cross-Project Gotchas (`gotchas-index.md`)

- **Nginx `502` / stale bind-mount config:** Docker container recreations change container IPs (`resolver 127.0.0.11 valid=10s` + variable `proxy_pass` or reload nginx); edit bind-mounted `nginx.conf` in place and verify host/container SHA-256 before `nginx -t && nginx -s reload`.
- **Stale Postgres pool after DB recreate:** Drop/recreate leaves pooled Node `pg` sockets dead; restart API cleanly or enforce `idleTimeoutMillis` + reconnect probe.
- **Google OAuth 7-day test-mode expiry:** Unverified OAuth apps in `Testing` revoke refresh tokens after 7 days (`invalid_grant`); publish internal Workspace app or track 7-day rotation (`I21`).
- **Low-RAM VPS killing `tsc` / builds:** Never run unbounded `tsc`/`vite build` alongside prod on a small VPS; build in CI or cap `NODE_OPTIONS="--max-old-space-size=..."`.
- **Multi-client key rotation (`I13`):** Rotate API/preload keys with a dual-key overlap window before revoking old keys so cron/workers do not 401 mid-roll.

## DO-CONFIRM Checks

- [ ] Risky DB change uses 6-step expand-contract (`lock_timeout = '2s'`, `CONCURRENTLY` + `INVALID` cleanup, `NOT VALID` -> `VALIDATE`), with `BYPASSRLS` `pg_dump -Fc` (never `--enable-row-security`) + tested restore (`D3`, `D9`, `D14`).
- [ ] Real-DB tests cover `T4` expensive risks (`FORCE RLS`, permissions, state transitions, money, TZ) and `T5` repro-first regressions (`T4`–`T6`).
- [ ] Single-VPS memory/disk/pool caps + log rotation configured (`D15`); cron jobs locked + dead-letter replayable (`D16`).
- [ ] Webhooks verify raw HMAC (`timingSafeEqual`) **before** recording `webhook_id` dedupe key in single-query log, and backoff on `429` honoring `Retry-After` (`I6`–`I9`).
- [ ] 4 Golden Signals tracked (success vs fail latency split); multi-window burn-rate alerts tuned for QPS + linked to runbooks.
- [ ] Cross-project traps checked: nginx in-place SHA/DNS, pool recycle, OAuth mode, build RAM cap, dual-key rotation overlap.
