# Layout & Spacing Reference

Focused, modular reference distilled from six official design systems. **Loaded by `skills/auteur/SKILL.md` whenever laying out, designing, or coding a screen.**

> **Kit precedence (hard rule):** The rig's active design kit stays authoritative for its own tokens. These rules fill gaps and catch eyeballed spacing — they **never override** kit tokens:
> - **Personal / vault / non-ORG work** → **Your personal design kit** (your project's `design/DESIGN.md`, e.g., φ ladder: `2.4, 3.8, 6.1, 9.9, 16, 25.9, 41.9, 67.8, 109.7, 177.5 px`, `gutter: 25.9px`, `compact-gutter: 109.7px`).
> - **Your Org surfaces** → **Your Org** (your project's `design/DESIGN.md`, 4 px / rem ladder: `0.25rem` 4 px, `0.5rem` 8 px, `1rem` 16 px, `1.5rem` 24 px, `2rem` 32 px, `gutter: 1.5rem`, `margin: 2rem`).

---

## 1. Before You Lay Out Anything (6-Point Checklist)

1. **Pick the grid & base unit** — use the active kit's ladder first; otherwise default to the 4 px fallback base unit below.
2. **Snap every spacing value to the scale** — no arbitrary `13px`, `19px`, or `27px` gaps; parent owns gaps (`gap`/stack), children avoid stray outer margins.
3. **Respect safe areas, margins & touch targets** — keep content/controls clear of notches, Dynamic Island, toolbars, and overscan; enforce `≥ 44×44` (web/iOS) or `≥ 48×48` (Android) hit areas.
4. **Use space tokens, never raw magic numbers** — bind spacing to named tokens so density and breakpoint step-downs stay systematic.
5. **Define adaptive behaviour across breakpoints** — design mobile-first (doctrine U5, usable at `375px` with zero horizontal scroll) and specify what reveals, divides, resizes, repositions, or swaps at tablet/desktop widths.
6. **Structure the page on a column grid** — choose 12 columns (standard web) or 24 columns (dense console), keep gutters fixed while columns flex, and state start/end columns for dynamic regions.

---

## 2. Official Systems Distilled

Every numeric value below comes directly from the cited official page (or named official sibling doc).

### Apple HIG — Layout
Source: https://developer.apple.com/design/human-interface-guidelines/layout *(fetched via official JSON endpoint; last changelog entry Sep 9, 2026)*
- **Hierarchy & reading order:** top-to-bottom, leading-to-trailing (support RTL via standard components). Use alignment for grouping and indentation for subordination.
- **Size classes (not device/orientation):** horizontal and vertical axes are each `compact` or `regular`. Keep functionality identical across classes; adapt how much is visible (e.g., tab bar → sidebar in regular width).
- **Safe areas & layout guides:** always place content/controls inside system-defined safe areas, margins, and guides (`SafeAreaRegions`, `UILayoutGuide`, `NSLayoutGuide`) so hardware features (Dynamic Island, camera housing) and bars never obstruct UI. Support Dynamic Type (stack horizontal pairs vertically and let rows grow when text enlarges).
- **Platform constants:**
  - **macOS:** avoid controls/critical info at window bottom; avoid content behind top camera housing.
  - **tvOS:** inset primary content **60 pt** top/bottom and **80 pt** sides (overscan safe area); pad focusable items for zoom clearance.
  - **visionOS:** support resizing; center content horizontally at very large sizes; place button centers at least **60 pt** apart; put supplemental content in adjacent windows, not ornaments.
  - **watchOS:** max **3** glyph buttons or **2** text buttons side by side in a row.

### Google Material Design 3 — Canonical Layouts
Source: https://m3.material.io/foundations/layout/canonical-examples/overview *(breakpoints table from official sibling `https://m3.material.io/foundations/layout/applying-layout/window-size-classes`)*
- **Scaffold regions:** bar, rail, pane.
- **3 canonical layouts (+ layering):**
  - **Feed:** cards in a configurable grid for scanning large collections.
  - **List-detail:** two side-by-side panes (explorable list + selected item detail).
  - **Supporting pane:** primary area (~**2/3** of window) + secondary supporting panel (remainder).
  - **Layering (custom):** levitate a focused-task pane above content (e.g., cart, comments, event creation).
- **5 breakpoints (width in dp):**
  | Breakpoint | Width | Panes | Navigation |
  |---|---|---|---|
  | Compact | `< 600dp` | 1 | Nav bar / modal expanded rail |
  | Medium | `600–839dp` | 1 (rec.) or 2 (low-density) | Nav bar / modal rail |
  | Expanded | `840–1199dp` | 1 or 2 (rec.) | Modal or standard expanded rail |
  | Large | `1200–1599dp` | 1 or 2 (rec.) | Modal or standard expanded rail |
  | Extra-large | `1600dp+` | 1–3 (rec.) | Modal or standard expanded rail |
- **5 transition questions:** what to *reveal*, *divide*, *resize*, *reposition*, and *swap* (swap only functionally equivalent components, e.g. bottom sheet → menu).
- **Line length:** keep prose between **40–60 characters per line** across breakpoints.

### Microsoft Fluent 2 — Layout
Source: https://fluent2.microsoft.design/layout
- **Base unit:** **4 px** (`pt` iOS, `dp` Android, `px` Web React), measured from bounding box. Half/offset steps **2, 6, 10** exist solely for icon padding/alignment to the 4 px grid.
- **Global spacing ramp:** `sizeNone` **0** · `size20` **2** · `size40` **4** · `size60` **6** · `size80` **8** · `size100` **10** · `size120` **12** · `size160` **16** · `size200` **20** · `size240` **24** · `size280` **28** · `size320` **32** · `size360` **36** · `size400` **40** · `size480` **48** · `size520` **52** · `size560` **56**.
- **Touch targets:** iOS & Web **44×44**, Android **48×48**.
- **Grid:** **12-column** typical on web (halves/thirds/fourths/sixths); gutters = multiple of base unit; margins = fixed or %. Grid types: baseline, column, manuscript, modular. Align objects (icons/images) centrally and text left.
- **Breakpoints (px):** `small` **320–479** · `medium` **480–639** · `large` **640–1023** · `x-large` **1024–1365** · `xx-large` **1366–1919** · `xxx-large` **1920+**.
- **5 responsive techniques:** reposition, resize, reflow, show/hide, re-architect.

### IBM Carbon — Spacing
Source: https://carbondesignsystem.com/building-blocks/foundations/spacing/overview *(last updated Sep 30, 2026)*
- **Base pattern:** multiples of **2, 4, and 8**, complementing the 2x Grid and type scale.
- **Scale tokens (`$spacing-01`–`$spacing-13`):**
  - `01`: **2px** (`0.125rem`) · `02`: **4px** (`0.25rem`) · `03`: **8px** (`0.5rem`) · `04`: **12px** (`0.75rem`) · `05`: **16px** (`1rem`) · `06`: **24px** (`1.5rem`) · `07`: **32px** (`2rem`) · `08`: **40px** (`2.5rem`) · `09`: **48px** (`3rem`) · `10`: **64px** (`4rem`) · `11`: **80px** (`5rem`) · `12`: **96px** (`6rem`) · `13`: **160px** (`10rem`).
- **Fixed tokens:** tokens do not auto-scale; explicitly jump scale steps at breakpoints (e.g., `1440px` `$spacing-05` → `768px` `$spacing-03`).
- **Ownership & non-tokens:** prefer a `Stack` / parent `gap` over child margins. Non-token options: `center`, `auto` (asymmetric fluid space), `gutter` (between 12 columns). Percentages (`50%`, `33%`) allowed for page splits and min/max widths.

### Atlassian Design — Spacing
Source: https://atlassian.design/foundations/spacing/
- **Base unit:** **8 px** (`space.100 = 8px`); token suffix = % of base unit (`space.200 = 2× = 16px`).
- **Space tokens:** `space.0` **0px** (`0rem`) · `space.025` **2px** (`0.125rem`) · `space.050` **4px** (`0.25rem`) · `space.075` **6px** (`0.375rem`) · `space.100` **8px** (`0.5rem`) · `space.150` **12px** (`0.75rem`) · `space.200` **16px** (`1rem`) · `space.250` **20px** (`1.25rem`) · `space.300` **24px** (`1.5rem`) · `space.400` **32px** (`2rem`) · `space.500` **40px** (`2.5rem`) · `space.600` **48px** (`3rem`) · `space.800` **64px** (`4rem`) · `space.1000` **80px** (`5rem`).
- **Negative tokens:** `space.negative.025` to `space.negative.400` (**-2px to -32px**); prefer a `Bleed` primitive before reaching for negative space.
- **3 usage bands:** Small **0–8px** (`space.0`–`space.100`: icon/text gaps, badges, input padding, tight card internals) · Medium **12–24px** (`space.150`–`space.300`: buttons, avatars, card sections) · Large **32–80px** (`space.400`–`space.1000`: page sections, header offset).
- **Guidelines:** group by similarity, group by proximity, create order/hierarchy with whitespace, vary rhythm intentionally, and apply optical adjustment *using scale units*.

### Ant Design — Layout
Source: https://ant.design/docs/spec/layout/ *(breakpoints from official sibling `https://github.com/ant-design/ant-design/blob/master/components/grid/index.en-US.md`)*
- **Grid unit & board:** **8 px** base unit; unified design board width **1440** (mainstream widths: **1920, 1440, 1366, 1280**).
- **2 adaptation types:** **Left-Right** (fixed left nav, fluid right work area) and **Top-Bottom** (minimum side margins; once hit, center content scales dynamically).
- **24-column raster:** e.g. `1440` top-bottom layout → **1168** content width split into 24 columns; column width flexes while **gutter stays fixed**. Recommend at most **4 boxes** horizontally (min 1).
- **Designer → engineer handoff (4 rules):** mark dynamic layout area, prefer even numbers, deliver critical gutter/column values, define blocks by start and end column.
- **Grid breakpoints:** `xs < 576px` · `sm ≥ 576px` · `md ≥ 768px` · `lg ≥ 992px` · `xl ≥ 1200px` · `xxl ≥ 1600px` · `xxxl ≥ 1920px`.
- **Unverified from text:** the exact numbers inside Ant Design's two "Common Scales" 8-fold arrays are published as raster PNG images on the spec page, not text; omitted here rather than guessed.

---

## 3. Reconciled Rig Default (Gap-Filler Only)

Use when the active kit (Ink and Paper or Your Org) does **not** already define a spacing token or grid for the surface:

- **Base unit:** **4 px** (`2, 6, 10` only for icon alignment/optical nudges).
- **Fallback spacing scale:** `0, 2, 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96 px` — bind to semantic tokens, never scatter raw literals.
- **Column grid:** **12 columns** for standard web apps/marketing/dashboards; **24 columns** only for dense enterprise/console grids. Keep gutters fixed while columns flex.
- **Adaptive breakpoints (mobile-first, U5):** `< 600px` compact (1 pane; verify at `375px`, zero horizontal scroll) · `600–839px` medium (1 pane, or 2 low-density) · `840–1199px` expanded (2 panes) · `1200–1599px` large (2 panes) · `1600px+` extra-large (2–3 panes).
- **Readability & ergonomics:** prose **40–60 ch/line**; touch targets **≥ 44×44 px** (web/iOS) / **≥ 48×48 dp** (Android); step scale tokens down at narrower breakpoints explicitly.
- **Ownership:** parent containers own spacing (`gap`, stack); avoid child outer margins and negative margins unless using a bleed/breakout primitive.

---

## 4. Built-Screen Verification Checklist

Apply to rendered desktop and `375px` mobile views (paired with U13 visual comparison PNGs):

- [ ] **No off-scale spacing:** computed `gap`/`padding`/`margin` values match either the active kit tokens or the 4 px fallback scale (no eyeballed `13px`, `19px`, `27px`).
- [ ] **Safe areas clear:** no text, CTA, or critical status sits under notches, Dynamic Island, fixed bars, window bottoms, or overscan insets.
- [ ] **Adaptive change at breakpoints:** layout intentionally reveals, divides, resizes, repositions, or swaps between compact (`< 600px`), medium/expanded (`600–1199px`), and desktop (`≥ 1200px`) — not just stretched wider.
- [ ] **Zero mobile overflow:** `375px` viewport has no horizontal scroll and interactive controls meet `≥ 44×44 px` touch target size.
- [ ] **Columns & alignment hold:** grid blocks align to declared column starts/ends with consistent fixed gutters; icons/media align cleanly against left-aligned text.
- [ ] **Hierarchy via space:** related items sit closer than unrelated groups; sections breathe without relying on nested card borders (hairlines over boxes per U2/U21).
- [ ] **Kit precedence respected:** Ink and Paper / Your Org kit tokens are unchanged and never overwritten by fallback values.

---

## Attribution

Inspired by @brunosolenne (https://x.com/brunosolenne/status/2135489094574567474); distilled from Apple HIG Layout, Material 3 Canonical layouts, Fluent 2 Layout, IBM Carbon Spacing, Atlassian Spacing, Ant Design Layout:

- https://developer.apple.com/design/human-interface-guidelines/layout
- https://m3.material.io/foundations/layout/canonical-examples/overview
- https://fluent2.microsoft.design/layout
- https://carbondesignsystem.com/building-blocks/foundations/spacing/overview
- https://atlassian.design/foundations/spacing/
- https://ant.design/docs/spec/layout/
