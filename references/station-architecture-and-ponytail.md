<!-- rigor: small -->
# Station 3a — Architecture, Rigor & Ponytail Efficiency (`references/station-architecture-and-ponytail.md`)

> Bound by plain-English prose standards (P, C1–C6). Point to canon — never restate it: `RIGOR-ALGORITHM.md`, `ponytail/SKILL.md`, `lenses/engineering/GUIDE.md`, `2-engineering-and-code.md` (`E1`–`E23`).

## 1. Rigor Algorithm Inside the Build (Pointer, Not Copy)

Every `T1`–`T4` change runs **Question Zero + Q1–Q6** in `<work-dir>/.rigor.md` BEFORE editing the 3rd file (`rigor-gate.sh --validate`, then `rigor-run.py` while **RED** so every check proves it can fail):
- **Q0 (`EXISTING SOURCE` / `ACTIONABLE ADDITION`):** Blocks rebuilding a helper, table, API, or doc that already exists in-repo or in your rule docs or `lenses/`.
- **Q1 (`OBJECTIVE` -> `FLAWLESS`):** Feeds Stage 1 baseline + Stage 5 DMAIC proof; every bullet ends in a runnable check.
- **Q2 (`MUST` + exhaustive `MUST NOT`):** More `MUST NOT` rows than `MUST`; feeds Stage 2 `product-walk` and Stage 4 `qa-walk` negative tests.
- **Q3 (Known failure modes):** Pull real incidents from git history, this session, and `gotchas-index.md`.
- **Q4–Q6 (Micro checks · Impossible-to-miss rung · `MICRO` vs `ASSEMBLY`):** Unit 1 finishes the full check chain before Unit 2 starts (`V-A`).
- **Receipt gate:** No `"done"` until `.rigor.receipt.tsv` is fresh and green via `python3 scripts/rigor-run.py .rigor.md`.

## 2. Two-Question Deliberation Rule & Risk-Scaled Review (engineering reference)

Stop inverting deliberation time (days debating a library, 10 minutes on a schema — `E15`):
1. **What does reversal cost in 6 months?** If `< 1 day` (two-way door: helper, copy, local refactor, feature flag) -> decide and build now.
2. **Does delay improve available information?** Only hold a design review when reversal is expensive **AND** waiting/spiking produces better facts.

| Change Risk Tier | Consensus / Review Bar | Required Pre-Merge Pass |
|---|---|---|
| Docs / copy / T0 typo | ~50% (author + lint) | Validator + diff read |
| Reversible refactor / T1 | ~65% (author + tests) | `.rigor.md` + regression tests |
| Feature slice / T3–T4 | ~80% | `design-qa >= A` + `qa-walk` + `A28` |
| Security / auth / billing / prod migration | ~85%+ (strict) | Threat model (`station-security.md`) + cross-provider adversary review before destructive or production actions |

## 3. Architecture Craft — Deep Modules & Design It Twice (`lenses/engineering`)

- **Complexity = dependencies + obscurity (Ousterhout):** Before locking `architecture.md` on `T3`/`T4`, write **2 structurally different designs** ("design it twice") for any non-trivial module or schema; reject the one with wider caller surface or leaked internal state.
- **Deep modules (`E8`):** Narrow interface over rich implementation; pull complexity downward away from callers; define errors out of existence (e.g., idempotent `DELETE` returning `200`/`204` instead of throwing `404` on retries — engineering reference).
- **Tracer bullets (Pragmatic Programmer):** Ship one thin vertical slice end-to-end (DB -> API -> UI -> test) before fanning out N parallel components (`V-A`).
- **Feature flags outside domain logic (`E22`, engineering reference):** Centralize flags in one `FeatureDecisions` / resolver layer injected into business code; test **both ON and OFF** states in CI; every Release Toggle carries an owner + removal task/expiry ("time bomb") — **never mutate Experiment Toggle parameters mid-flight** (breaks Stage 5 stats).
- **Real-world input tolerance:** Never reject valid human names for non-ASCII, punctuation, or single names; never parse street addresses with fragile regexes (`libaddressinput` / `libphonenumber`). Escape/parameterize at render and query boundaries instead.
- **Coupling & `components/CN.md` (7 executor-proof fields):** `PLACEMENT · CODE · COMMANDS · EXPECTED · PRECONDITIONS · POSTCONDITIONS · STOP` + optional second-model tier. Zero speculative abstractions (no 1-impl interface, no 1-product factory, no unrequested config).

## 4. Ponytail 7-Rung Efficiency Gate (Run at S3 Plan AND Pre-Merge Diff)

Walk `ponytail/SKILL.md` **after reading the full flow** — never skip comprehension to shrink a diff:

| Rung | Question Before Adding Code / Infra | Action |
|---|---|---|
| **1. YAGNI** | Does this need to exist for the stated outcome? | Delete / skip; note `"skipped: X, add when Y"`. |
| **2. Reuse** | Helper, pattern, table, or library already in repo? | Reuse it; check `Q0` and grep every caller for root-cause fix. |
| **3. Stdlib** | Language stdlib covers it (e.g. `math`, `crypto`, `pathlib`)? | Zero extra package. |
| **4. Native** | DB constraint, CSS, `<input type="date">`, or RLS covers it? | Let the platform enforce it. |
| **5. Installed dep** | Existing `package.json` / `pyproject.toml` dep solves it? | Never add a new dep for 10 lines. |
| **6. One line** | Clean readable one-liner exists? | Write one boring line. |
| **7. Minimum** | Still needed? | Minimum clear code + **one runnable self-check**. |

- **Debt-ceiling comments:** Mark deliberate shortcuts with `# ponytail: <ceiling>, upgrade when <trigger>` (tracked via `/ponytail-debt`).
- **Pre-merge simplification:** Run `/ponytail-review` on `git diff` to cut dead helpers, single-use wrappers, and speculative options before `A28`.
- **When NOT to be lazy (HARD FENCE):** Never simplify away **trust-boundary input validation, data-loss guards, authN/authZ/security controls, accessibility basics, calibration knobs, or the one runnable check** protecting non-trivial logic.

## 5. Single-Station Polish Output (`--only ponytail` / `--only arch`)

Return: **`Keep · Fix (P0–P3) · Cut · Delight lift`**, plus for each Cut: exact LOC/deps removed and the ceiling trigger to re-add it.

## DO-CONFIRM Checks

- [ ] `.rigor.md` passes `rigor-gate.sh --validate`; `rigor-run.py` ran **RED first**, then green `.rigor.receipt.tsv` at finish.
- [ ] One-way doors got Two-Question deliberation (`E15`); non-trivial modules were designed twice; deep narrow interfaces (`E8`).
- [ ] Feature flags isolated in one decision layer (`E22`), tested ON+OFF, with expiry; zero mid-flight experiment edits.
- [ ] Every new module, queue, cache, and dependency passed the 7-rung Ponytail ladder; shortcuts carry `# ponytail:` ceilings.
- [ ] Security, input validation, data-loss, and a11y guards were NOT simplified away; `/ponytail-review` checked the diff.
