---
name: auteur
description: >
  UI design workflow, anti-slop frontend taste, layout/spacing standards, React motion rules, and approval-gated taste
  learning. Guides browser-based design in Claude Design (claude.ai/artifacts/design), vendoring packs into design/,
  and faithful token-exact implementation. Triggers: "/auteur", "design this screen", "landing page", "dashboard",
  "de-slop this UI", "motion/react", "spring animation".
---

# auteur — Browser-First UI Design, Taste & Motion

> **Tooling note:** Standalone `auteur` CLI and `claude-design` MCP endpoints are retired. Design directly in the browser at [`https://claude.ai/artifacts/design`](https://claude.ai/artifacts/design), export/vendor the resulting design files into your repository under `specs/NNN-feature/design/` (or `design/`), and implement faithfully from those vendored files.

## When to Use

Use `auteur` whenever creating or polishing a user-facing screen before coding: landing page, dashboard, form, empty state, modal, component, or visual redesign.

## Sub-Capabilities (Load Automatically by Surface)

| Surface / Need | Reference / Script Inside This Skill |
|---|---|
| Marketing, landing, portfolio, anti-slop check | [`references/frontend-taste.md`](references/frontend-taste.md) + [`references/MOTION-STANDARDS.md`](references/MOTION-STANDARDS.md); run `bash scripts/anti-slop-lint.sh <file>` |
| React / Next / Vite motion & transitions | [`references/react-animation.md`](references/react-animation.md), [`references/react-animation-hard-rules.md`](references/react-animation-hard-rules.md), [`references/react-animation-recipes.md`](references/react-animation-recipes.md), [`references/react-animation-waiting-states.md`](references/react-animation-waiting-states.md) |
| Layout, spacing, grid, safe areas, responsive widths | [`references/layout-spacing.md`](references/layout-spacing.md) (project design tokens remain authoritative) |
| Recording explicit UI taste corrections (approval-gated) | [`references/learn-taste.md`](references/learn-taste.md); manage entries via `python3 scripts/learn_taste.py` |

## Product-Design Workflow (Inside `manuf` or Standalone)

1. **Write the Taste Brief first:** Record your Design Read, audience, palette/type constraints, and three craft dials in `design/TASTE-BRIEF.md` (see [`references/frontend-taste.md`](references/frontend-taste.md)).
2. **Prepare brand assets (if branded):** Vendor approved brand logo/SVG/font files into `specs/NNN-feature/design/brand/` before prompting the design tool. Reference those exact files — never ask the generator to redraw a company logo.
3. **Specify the active design system in every prompt:** Name your project's `DESIGN.md` / token source explicitly (dark and light themes when applicable) so prompts never drift to generic defaults. Include banned defaults: no invented metrics, no unrequested purple mesh gradients, no placeholder lorem ipsum, and no invented logos.
4. **Show processes clearly:** When a screen documents a workflow, setup, runbook, or recipe, show inputs as rows with amounts/units, steps left to right with exit conditions and durations, hairline dividers rather than dense cell grids, a short key on first use, and a linear responsive layout from the same data.
5. **Design in browser & vendor into git:** Open [`https://claude.ai/artifacts/design`](https://claude.ai/artifacts/design), run your prompt, generate variations when comparing options, and save the accepted files into `specs/NNN-feature/design/`. A design that exists only in a browser URL and is never vendored into the repo is **not done**.
6. **Bind the data contract:** Ensure `design/` documents real source-of-truth field names (or marks gaps `NEEDS_LIVE_WIRE`). Never invent production numbers.
7. **Implement faithfully:** Translate the vendored `design/` tokens, layout, spacing, and copy verbatim into code. Do **not** fall back to unreviewed hand-rolled parallel CSS when design tooling is unavailable — pause and report the blocker instead.

## Post-Handoff Verification

- Check [`references/layout-spacing.md`](references/layout-spacing.md) before writing layout CSS; ensure mobile parity at `375px` with zero horizontal scroll.
- Run `bash scripts/anti-slop-lint.sh <file>` on built frontend files.
- Prefer **Motion** (`import { motion } from "motion/react"`) for React transitions and layout animations instead of ad-hoc CSS keyframes; honor `prefers-reduced-motion`.
- Record user taste rulings via `python3 scripts/learn_taste.py` (see [`references/learn-taste.md`](references/learn-taste.md)).

## Related Skills

- [`frontend-taste`](references/frontend-taste.md) — taste dials, palette bans, and anti-slop rules
- [`manuf-product-design`](../manuf-product-design/SKILL.md) — full PRD -> design -> HLD/LLD pack workflow
- [`manuf-qa`](../manuf-qa/SKILL.md) — post-build visual, viewport, and runtime QA
