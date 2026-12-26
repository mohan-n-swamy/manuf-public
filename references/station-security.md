<!-- rigor: small -->
# Station 3e — Security, Privacy & Threat Craft (`references/station-security.md`)

> Bound by plain-English prose standards (P, C1–C6). Reuse canon — never copy-paste: `secret-scan/SKILL.md`, `8-integrations.md` (`I8`, `I12`–`I15`: env-supplied creds, rotation, least privilege, account separation), `2-engineering-and-code.md` (`E1`, `E5`), and `manuf-qa/references/hardening-and-perf.md`.

## 1. Risk-Tiered Assurance: OWASP ASVS 5.0 & NIST SSDF (`PW.1.1` / `PW.1.2`)

Pick the assurance floor at Stage 1 before writing code:
- **ASVS 5.0 L1:** Internal low-risk tools with zero PII/money.
- **ASVS 5.0 L2 (House Default):** Multi-tenant apps, employee/patient PII, clinical/ops workflows, billing/approvals.
- **ASVS 5.0 L3:** High-value identity, cryptographic custody, regulated healthcare/financial cores.

**Priority ASVS 5.0 chapters to verify explicitly** (check exact sub-clause text against published ASVS 5.0):
- **V3 (Frontend):** Strict CSP (nonce/hash `script-src`, zero `unsafe-inline`/`unsafe-eval`), zero unescaped `innerHTML`/`dangerouslySetInnerHTML`, `frame-ancestors 'none'`, SRI on third-party scripts.
- **V4 (API & Web Service):** Strict allowlist DTO validation (`additionalProperties: false` — blocks mass assignment), explicit `Content-Type` enforcement, safe payload/pagination caps.
- **V8 (Authorization):** Default-deny server-side per-object (`BOLA`) and per-function (`BFLA`) authorization on every handler (verify exact V8 sub-clause text in ASVS 5.0).
- **V9 (JWT / Tokens):** Pin `alg` allowlist (ban `none` & RS/HS confusion), verify `iss`/`aud`/`exp`/`nbf`, short-lived access tokens (`<= 15 min`) + revocable rotating refresh tokens; never place bearer tokens in URLs or XSS-exposed `localStorage`.
- **V10 (OAuth 2.0 / OIDC):** Require PKCE (`S256`), exact redirect-URI allowlist (zero open redirects or wildcard subdomains), `state` + `nonce` binding, and verified `email_verified` + workspace tenant (`hd`) check before minting a session.
- **V16 (Logging & Errors):** Tamper-evident audit logs for auth, role grants, denials, and exports; zero secrets/tokens/PII/raw coordinates in logs; generic external error copy (never stack traces or SQL internals).

**Lightweight STRIDE PR Checklist (`NIST SSDF PW.1.1/PW.1.2`):** For `T0`/`T1` low-risk diffs, check auth/input/secrets on the diff. For `T3`/`T4` or ANY auth, PII, money, webhook, or migration change, write a 6-line STRIDE pass BEFORE code (verified by `A28` adversary): **S**poofing (auth/session/webhook sig) · **T**ampering (DTO mass-assignment, `409` races, raw payload integrity) · **R**epudiation (append-only `audit_entry`, `E5`) · **I**nfo Disclosure (BOLA, RLS, covert unique errors, log leaks) · **D**oS (rate limits, pagination caps, timeout bounds) · **E**levation of Privilege (BFLA, role-grant guards, SSRF).

## 2. OWASP Top 10:2025 Engineering Guardrails

| ID | Risk | Mandatory Control |
|---|---|---|
| **A01** | Broken Access Control (incl. **SSRF**, **BOLA**, **BFLA**) | Default-deny routes; derive `actor_id`/`tenant_id` from server session only; outbound HTTP fetchers MUST block RFC1918, loopback, link-local (`169.254.169.254`), and DNS-rebinding redirects. |
| **A02** | Security Misconfiguration | Enforce `HSTS`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`; lock CORS allowlist (NEVER `origin: '*'` with `credentials: true`); disable debug endpoints & default accounts; env-only rotated least-privilege credentials (`I12`–`I15`). |
| **A03** | Software Supply Chain Failures | Commit pinned lockfiles; run SCA (`npm audit`/`pip-audit`); ban unverified `curl \| sh`; least-privilege CI tokens; signed commits/merges. |
| **A04** | Cryptographic Failures | TLS 1.3 in transit, AES-256-GCM at rest, Argon2id/scrypt for passwords/PINs, CSPRNG (`crypto.randomBytes`); ban MD5/SHA1/ECB/hardcoded keys. |
| **A05** | Injection | Parameterized SQL only (zero `${...}` interpolation); zero shell string concat; treat entity names as untrusted data everywhere (test `<SCRIPT>alert(1)</SCRIPT>`, `O'Brien; DROP TABLE users;--`, and CSV `=+-@` formula escape — never break real human names with brittle allowlists). |
| **A06** | Insecure Design | Server-enforced closed state machines (`E1`), idempotency keys (`I5`), maker-checker on high-risk actions, negative `must_not` refusals tested in `qa-walk`. |
| **A07** | Authentication Failures | Account + IP rate limits & lockouts on sign-in/OTP/reset; rotate session ID on privilege change; full server-side session revocation on logout/reset; `HttpOnly; Secure; SameSite=Lax\|Strict` cookies + CSRF token on cookie-auth writes. |
| **A08** | Software / Data Integrity | Compute HMAC over **raw request bytes**; verify digest byte lengths match **first** (else `crypto.timingSafeEqual` throws an unhandled 500), then compare digests via `crypto.timingSafeEqual`; enforce `<= 5 min` replay window and record `Webhook-Id` dedupe **only after signature verification passes** (`I8`); ban unsafe deserialization. |
| **A09** | Security Logging & Alerting | Log failed logins, RBAC `403`/`404` probes, role changes, bulk exports, and bad webhook sigs with request IDs; alert on anomalous spikes (`station-reporting-and-alerts.md`). |
| **A10** | Mishandling Exceptional Conditions | **Fail closed** on every auth, policy, crypto, or rate-limit error (never `catch { return allow }`); roll back partial txns; bound timeouts/retries so errors never open bypasses or exhaust pools. |

## 3. PostgreSQL Row-Level Security (RLS) Traps

Never assume enabling `ENABLE ROW LEVEL SECURITY` alone isolates tenants:
1. **Table owners & superusers bypass RLS by default:** Application DB user MUST be `NOSUPERUSER NOBYPASSRLS` and MUST NOT own the tables (belt-and-suspenders: also apply `ALTER TABLE ... FORCE ROW LEVEL SECURITY` on every tenant table).
2. **`TRUNCATE` and `REFERENCES` (FK checks) bypass RLS:** Revoke `TRUNCATE` from app roles; verify FK error messages cannot probe foreign-tenant primary keys.
3. **`UNIQUE` / `FK` covert channels:** A global `UNIQUE (email)` leaks whether another tenant registered that address via `23505` errors. Scope uniqueness by `(tenant_id, ...)` and map DB constraint violations to generic client responses.
4. **Pooled connection leak (and parameterized binding):** Bind tenant context inside an explicit transaction via parameterized **`SELECT set_config('app.tenant_id', $1, true)`** — NEVER string-interpolated `SET LOCAL` (which cannot take bind params) and NEVER session-level `SET` on PgBouncer/pooled connections.
5. **Backups (`BYPASSRLS` role required):** Run logical `pg_dump` backups with a dedicated read-only backup role granted **`BYPASSRLS`** (or superuser). `pg_dump` already sets `row_security = off` by default (which errors rather than silently omitting rows if RLS would filter); **never** pass `--enable-row-security` to backups, and prove restore on an empty DB (`D14`).

## 4. India DPDP Act & Rules 2025 Technical Safeguards Checklist

> *Not legal advice — confirm lawful basis, retention periods, and breach timelines with legal counsel before shipping or changing product retention.* (Staged Rules 3, 5–16, 22, 23 take effect ~18 months post-Nov 2025 publication, ~May 2027.)

- **Lawful basis (consent + Section 7 legitimate uses):** Support both unbundled per-purpose **consent** (append-only versioned ledger binding `(subject_id, purpose_code, notice_version, language, granted_at, channel)`, zero pre-checked bundles) AND **Section 7 legitimate uses** (e.g., employment processing where applicable, rather than treating consent as the sole basis).
- **Withdrawal propagation webhook:** Withdrawal MUST be as easy as opt-in and trigger an event/webhook halting dependent consent-based processing immediately without manual ops tickets.
- **Data Principal rights cascade:** Machine-readable export, audited correction (`E5` superseding record), and erasure/anonymization cascading across primary DB, search indexes, object blobs, and downstream processors (respecting statutory minimum retention below).
- **Retention, encryption & breach deadlines:** TLS 1.3 + AES-256 + Just-in-Time (JIT) MFA for privileged/prod access; **Rule 8(3) >= 1-year minimum retention** of personal data, associated traffic data, and processing logs before erasure unless other law requires longer (do NOT run sub-1-year purges without counsel sign-off; keep logs PII/coordinate-clean where permissible); **breach notification runbook** meeting **CERT-In (28 Apr 2022) 6-hour** reporting for listed incidents and **DPDP Rule 7(2)** Board intimation without delay with detailed notice within **72 hours**.

## 5. Automated Security Gates & Single-Station Polish (`--only security`)

Run before merge/deploy: `/secret-scan` (TruffleHog / secret sweep), available SAST scanners (`semgrep --config auto`, `gitleaks`), negative RBAC & refusal checks in `qa-walk`, and cross-provider adversarial review (`A28`). For standalone `--only security` polish, return **`Keep · Fix (P0–P3) · Cut · Delight lift`** with concrete exploit paths per P0/P1.

## DO-CONFIRM Checks

- [ ] ASVS 5.0 tier (L1/L2/L3; `V3`, `V4`, `V8`, `V9`, `V10`, `V16`) + risk-tiered STRIDE pass completed before code; `A28` cross-provider adversary reviewed auth/PII/money diffs.
- [ ] Every API enforces default-deny `BOLA`/`BFLA`, strict DTO allowlist (zero mass assignment), CSRF on cookie writes, locked CORS, rate limits, and SSRF egress blocks.
- [ ] Zero SQL/shell interpolation; entity names tested with `<SCRIPT>`, `; DROP`, and CSV `=+-@` payloads without breaking valid human names.
- [ ] Webhooks compute HMAC over raw body, check digest length before `crypto.timingSafeEqual`, enforce replay window, and record `Webhook-Id` dedupe only post-verify (`I8`); all auth/policy exceptions fail closed (`A10`).
- [ ] Postgres app role is `NOBYPASSRLS` non-owner (`FORCE RLS`, `SELECT set_config('app.tenant_id', $1, true)` per txn, scoped `UNIQUE` constraints, `TRUNCATE` revoked); `pg_dump` uses a `BYPASSRLS` backup role without `--enable-row-security`.
- [ ] DPDP safeguards (counsel-confirmed) wired: consent ledger + Section 7 basis, withdrawal webhook, rights cascade, Rule 8(3) >= 1-year retention, CERT-In 6h / DPDP Rule 7(2) 72h breach runbook.
- [ ] `/secret-scan`, `gitleaks`, and available SAST checks exited `0` with env-only, rotated, least-privilege, account-separated credentials (`I12`–`I15`).
