# Standards & Research Synthesis (`docs/RESEARCH-2026.md`)

`manuf` grounds each stage in established software engineering, security, operations, and statistical standards:

1. **Product Framing & Discovery:** Working Backwards PR/FAQ, Mom Test past-behavior evidence, Opportunity Solution Trees, four product risks (Value, Usability, Feasibility, Viability), Essential Modeling, and FRAM background stop rules.
2. **UI/UX & Accessibility:** OOUX/ORCA object modeling, five inline UI Stack states (Ideal, Empty, Partial, Loading, Error), Cognitive Walkthrough, and WCAG 2.2 AA (`2.4.3`, `2.4.11–13`, `2.5.5`/`2.5.7`/`2.5.8`, `4.1.3`, `1.4.3`/`1.4.11`).
3. **Architecture & Efficiency:** Deep modules and "design it twice" (Ousterhout), DDIA reliability/consistency tradeoffs, DORA four metrics, and the 7-rung Ponytail simplicity ladder (YAGNI, reuse, stdlib, native platform, installed dep, one line, minimum code).
4. **Security & Privacy:** OWASP ASVS 5.0 (`L1–L3`; `V3`, `V4`, `V8`, `V9`, `V10`, `V16`), OWASP Top 10:2025 (`A01`–`A10`), NIST SSDF `PW.1.1`/`PW.1.2` lightweight STRIDE PR checklists, PostgreSQL `BYPASSRLS` backup and covert-channel caveats, and India DPDP Act & Rules 2025 + CERT-In timelines (with legal-counsel caveat).
5. **Zero-Downtime Operations:** Six-step PostgreSQL expand-contract (`SET LOCAL lock_timeout`, `CREATE INDEX CONCURRENTLY` with `INVALID` cleanup, `NOT VALID` + `VALIDATE CONSTRAINT`, shadow reads), Google SRE Four Golden Signals, and multi-window multi-burn-rate SLO alerting.
6. **Statistical Proof & Process Control:** ASA 6 Principles on p-values, *Statistics Done Wrong* guards (power, peeking, p-hacking, pseudoreplication), Factory Physics (Little's Law, Kingman's `VUT`, Practical Worst Case, Curve Shift Test), and SPC rules (median `± 3*(MMR/0.954)`, Laney `p'/u'`, Rule-1 `ARL_0`, `max(0.2, 1.96/sqrt(n))` advisory autocorrelation flag).
7. **AI Discovery Standards:** `README.md`, `AI-README.md`, `llms.txt` / `llms-full.txt`, Schema.org `ai-manifest.json`, `.well-known/agent.json`, and `AGENTS.md`.

**GitHub discovery topics:** `ai-agents`, `product-engineering`, `software-workflow`, `dmaic`, `six-sigma`, `spc`, `owasp`, `asvs`, `qa-automation`, `rigor`, `yagni`, `pr-faq`, `claude-code`, `github-actions`, `zero-dependencies`.
