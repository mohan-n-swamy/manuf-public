<!-- rigor: small -->
# Station 3b — Graphics & Charts (`references/station-graphics-and-charts.md`)

> Bound by plain-English prose standards (P, C1–C6). Reuse `lenses/data-fluency/storytelling-with-data/patterns.md`, `information-dashboard-design/patterns.md`, UI/UX rule IDs (`U0`, `U1c`, `U2`, `U14`, `U15–U21`, `U22`). Never chart for decoration — if a single figure or 4-row table answers the question faster, use that.

## 1. Question-to-Chart Chooser Matrix

| Analytical Question | Recommended Visual | Hard Bans / Avoid |
|---|---|---|
| **Headline KPI + delta** | Big tabular figure + target/baseline delta (`Context-First`) | Speedometer / radial gauge |
| **Comparison / Ranking** | Sorted horizontal bar (long labels) or dot/lollipop plot | Pie, donut, 3D bars, unsorted alphabetized bars |
| **Trend over time** | Line chart (solid actuals, dashed forecast; time left -> right per `U2`) | Clustered vertical bars, >4-line spaghetti |
| **Before vs After (2 periods)** | Slopegraph or compact horizontal variance bar | Side-by-side pie pair |
| **Distribution & skew** | Histogram, strip/beeswarm, or box + IQR plot (show outliers!) | Bare mean bar hiding bimodal skew |
| **Composition / Part-to-whole** | 100% stacked bar (<= 5 parts) or sorted bar; treemap only for deep hierarchy | Pie/donut (>2 slices), 3D exploded pie |
| **Correlation / Relationship** | Scatter plot with `n=` + regression/band + *"correlation != causation"* note | Connected line over unsorted X |
| **Actual vs Target / Range** | Bullet graph (target marker + qualitative bands) or KPI + sparkline | Radial dial / traffic-light gauge |
| **Process stability (noise vs signal)** | **SPC Control Chart** (XmR / p-chart / c-chart with `CL`, `UCL`, `LCL`) | Raw line chart triggering knee-jerk alarms |
| **Multi-series (>4 categories)** | **Small multiples** sharing an identical Y-axis scale | Dual Y-axes with independent scales, spaghetti |
| **Process / SOP / Join DAG** | Spanning process table/flow (`U15–U21`); Sankey only for conserved volumes | Numbered prose wall |
| **Status / Compliance Matrix** | Heatmap or canonical `U22` 6-colour status matrix with `PTG` flag | Arbitrary custom traffic-light legends |

## 2. Quantitative Honesty & Data-Ink Restraint

- **Honest baselines & scale-break disclosure:**
  - Length-encoded charts (**bars, areas, stacked bars**) MUST start at **`0`**. Truncating a bar axis distorts visual ratios and is a defect.
  - Position-encoded **line/dot charts** MAY use a zoomed Y-axis only when small relative variance is decision-critical AND the chart displays an explicit visual axis break + subtitle note (`"Y-axis starts at 85% to show daily SLA drift"`).
- **Explicit units, denominators & sample sizes (`n=`):** Every chart states: (a) unit (`₹`, `%`, `min`, `days`, `tickets`), (b) denominator (`per shift`, `of 142 active stores`), (c) sample size (`n=318` — prevents acting on `"100% failure (1 of 1)"`), and (d) time window + timezone (`01–25 Dec 2026 IST`).
- **`null != 0` (Missing data honesty):** Never plot missing/uncollected intervals as `0`. Break line segments across missing periods (or draw a distinct dashed bridge with `"No data"` marker) and render a labelled gap on bars so outages are never mistaken for zero incidents.
- **Tufte / Data-Ink discipline:**
  - Strip 3D extrusions, drop shadows, gradient area fills, heavy outer borders, and redundant trailing decimals (`94%`, not `94.000%` unless precision matters).
  - **Direct-label** series endpoints and key bars instead of forcing eye-travel to a distant legend box (use legends only when direct labels collide).
  - **Pre-attentive hierarchy:** Render comparison/context series in muted neutral grey (`var(--ink-muted)`) and apply accent colour ONLY to the message series or threshold breach.
  - **Ban dual Y-axes** with independent scales (they invite visual manipulation); use aligned small multiples or indexed `%` change from baseline instead.

## 3. Colourblind-Safe Palettes, Semantic Locking & Typography

- **Triple Coding (NEVER colour alone):** Every series, threshold, and status MUST pair hue with **shape / marker / line-dash pattern + explicit text label** so deuteranopia, protanopia, tritanopia, and grayscale prints remain 100% legible.
- **Right palette for the data type:**
  - *Categorical* (`<= 6` distinct classes): perceptually separated colourblind-safe hues; collapse long tails into `"Other (N)"` with drill-down.
  - *Sequential* (magnitude `0 -> max`): single- or two-hue luminance ramp (light -> dark on light ground; dark -> bright on dark ground).
  - *Diverging* (variance around a meaningful midpoint like `0%` or target): neutral midpoint flanked by two distinct opposite hues, with polarity resolved per metric (`more-is-good` vs `less-is-good`, `U2`).
- **Brand & `U22` token lock (`U0`, `U2`, `U22`):** Pull all chart inks, gridlines, and surfaces strictly from vendored kit `var(--*)` tokens. Never let default charting-library rainbows collide with canonical `U22` status hues (`Blue` Completed, `Green` On Track, `Yellow` Delayed, `Red` Blocked, `Grey` Not Started, `Black` Dropped).
- **Typographic hierarchy & dark/light contrast:**
  - Use an **answer-first headline** (`"On-time check-ins rose 14% after reminder rollout"`) + muted metric subtitle (`"% of assigned shifts · n=1,420 · Dec 2026 IST"`), never a generic label (`"Check-in Chart"`).
  - Apply `font-variant-numeric: tabular-nums` on every axis tick, data label, KPI, and tooltip.
  - Verify `>= 4.5:1` contrast for text labels and `>= 3:1` for lines, bars, markers, and threshold rules in **both** light and dark themes.

## 4. Export (`U14`), Process Diagrams (`U15–U21`) & Accessibility

- **Crisp SVG & high-DPI rendering:** Render charts as responsive `<svg>` for sharp vector scaling across desktop, mobile, print, and PDF. Fall back to `<canvas>` at `devicePixelRatio >= 2` ONLY above ~5,000 plotted points, keeping axes/labels crisp.
- **`U14` Paired PNG + CSV Export:** Every chart/data panel carries an inline PNG export control (excluded from the captured PNG) generating a tight-cropped high-DPI (`>= 2x`) image with an embedded caption naming **title, subtitle/metric, timeframe + timezone, active scope/filters, source, and `n=`** — paired with a sanitized CSV download of the exact underlying series.
- **Process & Service Diagrams (`U15–U21`):**
  - Author steps, inputs, joins, exit conditions, and durations ONCE as structured data; render desktop spanning table, mobile linear card flow, and screen-reader step list from that single source (`U18`).
  - Place each input's quantity + unit directly inside the step that consumes it (`U16`); state every step's exit condition and non-trivial wait duration (`U17`); explicitly label split/reserved/reintroduced inputs (`U19`); include a 1-line notation key on first use (`U20`); separate with hairlines, never boxed cell grids (`U21`).
- **Tooltip, touch & keyboard accessibility:**
  - Tooltips MUST work via hover, **tap-to-toggle on touch** (never hover-only), and keyboard focus (`tabindex="0"` navigating points with arrow keys).
  - Provide `<svg role="img" aria-labelledby="chart-title chart-desc">` with a concise summary sentence plus an accessible `"View data table"` toggle (or paired CSV/table) for screen-reader users.

## DO-CONFIRM Checks

- [ ] Chart type matches the analytical question; zero 3D, zero >2-slice pies/donuts, zero dual Y-axes, zero speedometer gauges.
- [ ] Bar/area axes start at `0`; units, denominator, `n=`, timezone, and `null != 0` missing-data gaps are explicit.
- [ ] Direct labels used where readable; series are triple-coded (colour + shape/dash + text) with `>= 3:1` mark / `>= 4.5:1` text contrast in both light & dark modes.
- [ ] Every panel exports a tight `2x` captioned PNG (`U14`, button omitted) paired with sanitized CSV; process diagrams obey `U15–U21`.
- [ ] Tooltips work on touch + keyboard; SVG carries accessible title/description + data-table fallback.
