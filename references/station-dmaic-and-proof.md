<!-- rigor: small -->
# Station 5 — DMAIC & Statistical Proof (`references/station-dmaic-and-proof.md`)

> Bound by plain-English prose standards (P, C1–C6) and `1-product-and-prd.md` (`P3`, `P12`, `T10`). Reuse `lenses/data-fluency/GUIDE.md`, `statistics-done-wrong/cheatsheet.md`, `lenses/operations/GUIDE.md`, and `out-of-the-crisis/cheatsheet.md`. Executed via [`../scripts/dmaic-check.py`](../scripts/dmaic-check.py).

## 1. End-to-End DMAIC Conveyor Spine (Stages 1–6)

| Phase | Owner Stage | Concrete Output / Gate |
|---|---|---|
| **Define & Measure** | Stage 1 ([`station-prd.md`](station-prd.md)) | Operational definition, denominator, **Outcome + Counter/Guardrail metrics** (`P90`/`P95` per `P12`), MDE power sample plan, and frozen pre-change baseline (`m >= 20–30` observations when history exists). |
| **Analyze** | Stage 1b / 2 | Pareto (80/20 vital few), 5 Whys root cause, segment confounders (`week/site/role`), Factory Physics bottleneck implied-utilization scan. |
| **Improve** | Stage 3–4 (`assemble`) | Ship candidate change in pilot with **frozen experiment parameters** (never mutate toggle weights mid-flight — [`station-architecture-and-ponytail.md`](station-architecture-and-ponytail.md)). |
| **Proof (Statistical)** | Stage 5 ([`dmaic-check.py`](../scripts/dmaic-check.py)) | Run paired/unpaired comparison + bootstrap CI + `autocorr_warn` check -> write `<spec>/.qa/dmaic-report.json` (or `<repo>/.qa/dmaic-report.json` if no spec). Stage 6 `what-is-x-and-prfaq.md` blocks numeric *"cut X by Y%"* claims unless `verdict === "IMPROVED"`. |
| **Control** | Stage 6 ([`station-reporting-and-alerts.md`](station-reporting-and-alerts.md)) | Pin `SPC` control chart (`--baseline-n`) + counter-metric guardrail to Day-7/Day-30 cadence; log common vs special cause accurately. |

## 2. Sample Size (Power), Hypothesis Matrix & ASA Principles

- **Plan `n` BEFORE measuring:** Exact `t`-distribution planning at `alpha = 0.05`, `power = 0.80–0.90`, practical minimum `delta` (`recommended_n_per_group = max(n_per_group_t, 20)`). `dmaic-check.py` requires `n_pre >= 20` and `n_post >= 20` before emitting `IMPROVED`.

| Outcome Variable & Design | Normal / Balanced Path | Skewed / Small-`n` Path (default for `CT`/`P90` ops) |
|---|---|---|
| **Continuous · Same unit Pre/Post (`--paired`)** | Paired `t`-test | **Wilcoxon signed-rank** on diffs (ties + zeros handled) |
| **Continuous · Independent Cohorts** | **Welch's `t`-test** (unequal var) | **Mann-Whitney `U`** + bootstrap `ci_95` |
| **Binary Rate / Defect (`k / n`)** | 2-Proportion `Z`-test (`np >= 5`) | **Fisher's exact test** (`math.lgamma`, `1e-7` rel tol) |
| **`>= 3` Groups / Sites** | One-way ANOVA | **Kruskal-Wallis** + post-hoc correction |

- **ASA 6 Principles (Non-Negotiable):** `p`-values measure compatibility with the null model under stated assumptions — **never** truth probability or importance. Always pass `--better lower|higher`, report **effect size + `ci_95` + `n` + counter-metric**, and verify **`alpha <= 0.05`**, `p90_regressed == false`, and `zero_variance == false`.
- ***Statistics Done Wrong* Red Flags (`dmaic-check.py` & review block):**
  1. **Peeking / optional stopping:** Stopping early when `p` dips without pre-registered alpha spending.
  2. **p-hacking / forking paths:** Slicing post-hoc subgroups/windows until one hits `p < 0.05`.
  3. **Pseudoreplication:** Treating correlated sub-events inside a handful of clusters (e.g., tasks inside 5 ships) as `n >= 20` independent units.
  4. **Base-rate fallacy:** Scanning many weak metrics yields mostly false positives.
  5. **Mean hiding `P90` / counter-metric regressions (`P12`):** Mean improves while tail latency worsens (`MEAN_P90_CONFLICT`) or counter-metric regresses (blocks `IMPROVED`).

## 3. Factory Physics Flow Laws (engineering reference)

- **Little's Law (`WIP = TH * CT`):** Steady-state identity; never claim CT dropped or WIP rose without tracking `TH` ("no hidden tradeoff").
- **Bottleneck & Kingman `VUT` (`CT_q ~ ((c_a^2 + c_e^2)/2) * (u/(1-u)) * t_e`):** Find the single bottleneck via **implied utilization** (`demand / capacity`; baseline `T_0`, `r_b`, `W_0 = r_b * T_0`); never tighten PWC erratically. Cut **early-stage variability** (`c_a^2`), calibrate finite buffers (*"remove rocks, don't add water"*), and confirm structural redesign via the **Curve Shift Test**.

## 4. Statistical Process Control — SPC Rules (engineering reference)

| Metric / Data Shape | Primary Chart | Control Limits & Guardrails |
|---|---|---|
| **Individual continuous series** (`n=1`/pt) | **`XmR`** (`I-MR`) | Classical `CL_I +/- 2.660 * MR_bar`; robust median `+/- 3 * (MMR / 0.954)` where **`MMR / 0.954` is 1-sigma** (`null` when `MMR == 0`). Freeze via `--baseline-n K` (`m >= 20–30`). |
| **Rational homogeneous subgroups** | `Xbar-R` (`<=8`) / `Xbar-S` (`>8`) | Subgroup purely within homogeneous strata. |
| **Small sustained drift (`< 1.5 sigma`)** | `EWMA` / `CUSUM` | Apply after baseline stability is confirmed. |
| **Proportions / Counts (`k/n`, `c/u`)** | **`Laney p'`** / **`Laney u'`** | Prevents overdispersion false alarms on large `n`; zero symmetric zone rules on skewed counts. |
| **Rare events / intervals** | `g` / `t` | Count or time between rare incidents/outages. |

- **Critical SPC Anti-Traps:** (1) Default to **Rule 1 (`3-sigma`)** (`ARL_0 ~ 369–370.4` for **1 chart with known limits**; note combined estimated `I+mR` charts fire more often in short runs, while enabling all Nelson 1–8 / WECO 1–4 run rules drops `ARL_0` to `~74` / `~93` in 6,000-run simulation). (2) Check lag-1 `autocorr_warn` using `max(0.2, 1.96/sqrt(n))` as an **advisory** flag alongside verdict. (3) **NEVER apply run rules to `mR`** or **zone rules to skewed `c`/`u`**. (4) **Deming tampering ban:** Never adjust stable common-cause noise.

## 5. Exact [`../scripts/dmaic-check.py`](../scripts/dmaic-check.py) CLI & Canonical Report Schema

```bash
python3 scripts/dmaic-check.py power --sd 18 --delta 10 --alpha 0.05 --power 0.80 --json
python3 scripts/dmaic-check.py compare --pre 42,38,45,... --post 24,22,26,... --better lower [--paired] \
  [--counter-pre ... --counter-post ... --counter-better lower] --out specs/<id>/.qa/dmaic-report.json --json
python3 scripts/dmaic-check.py proportions --pre-bad 18 --pre-n 30 --post-bad 3 --post-n 30 --better lower --out specs/<id>/.qa/dmaic-report.json --json
python3 scripts/dmaic-check.py spc --values=-1,2,3,... [--baseline-n 25] [--input data.json] --out specs/<id>/.qa/spc-report.json --json
python3 scripts/dmaic-check.py --self-test
```

Canonical `<spec>/.qa/dmaic-report.json` keys: `command`, `better` (`lower|higher`), `verdict`, `alpha` (`<= 0.05` required at gate), `n_pre`, `n_post`, `ci_95` (`[lo, hi]`), `data_sha256` (64-hex), `commit` (40-hex or `null`), `p90_regressed`, `zero_variance`, `autocorr_warn` (advisory flag at `max(0.2, 1.96/sqrt(n))`).
- **`compare` / `proportions` verdicts:** `IMPROVED` · `REGRESSED` · `MEAN_P90_CONFLICT` · `NO_CLEAR_SHIFT` · `INSUFFICIENT_BASELINE` (`n < 20`).
- **`spc` verdicts:** `IN_CONTROL` · `SPECIAL_CAUSE_I` · `SPECIAL_CAUSE_MR` · `SPECIAL_CAUSE_BOTH` · `INSUFFICIENT_BASELINE`. *(Pass negative leading values with `=` as `--values=-1,2,3`.)*

## DO-CONFIRM Checks

- [ ] Stage 1 locked unit, `better` direction (`lower|higher`), `P90`/`P95`, counter-metric, and `power` sample plan (`max(n_t, 20)`) before launch.
- [ ] Experiment toggles frozen; zero peeking, subgroup slicing, or nested-cluster pseudoreplication.
- [ ] Report written strictly to `<spec>/.qa/dmaic-report.json` (or `<repo>/.qa/dmaic-report.json`) with finite inputs (`NaN`/`Inf` rejected exit `2`), `alpha <= 0.05`, `ci_95`, `data_sha256`, `p90_regressed == false`, and `zero_variance == false`.
- [ ] Quantitative claims in Stage 6 require `verdict === "IMPROVED"`; `IN_CONTROL` never substitutes for pre/post shift proof.
- [ ] SPC uses frozen `--baseline-n` (`m >= 20–30`), median `+/- 3 * (MMR / 0.954)` (disabled if `MMR == 0`), Rule-1 separate `I`/`mR` signals, and zero tampering inside limits.
