---
name: frontend-taste
description: |
  Anti-slop taste layer for marketing/landing pages, portfolios, redesigns — Design Read + three dials (DESIGN_VARIANCE/MOTION_INTENSITY/VISUAL_DENSITY) + pre-flight check so UI isn't LLM-templated. SKIP: product UI — dashboards, tables, app flows, admin forms (auteur). Triggers: build/redesign a landing page/hero/marketing site/portfolio, "make this not look AI-generated", "give it taste", "de-slop this UI".
pillar: effectiveness

---

# frontend-taste — Anti-Slop Frontend Taste Layer

> **Scope:** landing pages, marketing sites, portfolios, redesigns. **NOT** dashboards, data tables, or multi-step product UI (that is `auteur`'s job — they are complementary, not overlapping).
> Every rule below is **contextual**. None fires automatically. Read the brief first, then pull only what fits.
>
> Stolen-mechanism note: distilled from `github.com/Leonxlnx/taste-skill` (MIT, the `design-taste-frontend` skill) per the steal-ladder — mechanism kept, framework install-command appendices dropped (link below). Source if you need a rule verbatim: `https://github.com/Leonxlnx/taste-skill/blob/main/skills/taste-skill/SKILL.md`. Catalog: `knowledge-base/wiki/claude/loops-elorm-catalog.md` is a sibling steal from the same author.
>
> **2026-07-19 steal-ladder delta:** folded high-signal gates from `github.com/Nutlope/hallmark` (anti-slop design skill) into §4b + pre-flight — **mechanism only**, no Hallmark install, no second skill. Diff matrix: knowledge-base `1.field/projects/steal-ladder-2026-07-19-handover.md`.

---

## 0. DESIGN READ (before any code)

Most LLM design output is bad because the model jumps to a default aesthetic instead of reading the room. Before touching code:

**Read these signals:** page kind (landing SaaS/consumer/agency/event · portfolio dev/designer/studio · redesign preserve-vs-overhaul · editorial) · vibe words the user used ("Linear-style", "brutalist", "premium", "Apple-y", "editorial") · reference URLs/screenshots/brands named · audience (B2B procurement vs design-conscious consumer vs recruiter — **the audience picks the aesthetic, not your taste**) · existing brand assets (logo/color/type — for redesigns these are starting material) · quiet constraints (accessibility-first, public-sector, regulated, kids' — these OVERRIDE aesthetics).

**Output one line before generating:**
> *"Reading this as: \<page kind> for \<audience>, with a \<vibe> language, leaning toward \<design system / aesthetic family>."*

If the brief is ambiguous AND the read genuinely diverges, ask **exactly one** clarifying question ("closer to Linear-clean or Awwwards-experimental?"). If you can infer confidently, do NOT ask — declare and proceed.

**Anti-default discipline:** do NOT reach for AI-purple gradients · centered hero over dark mesh · three equal feature cards · generic glassmorphism · infinite micro-animations · Inter + slate-900. These are the LLM defaults. Reach past them deliberately.

---

## 1. THE THREE DIALS (core configuration)

After the Design Read, set three dials. Every layout/motion/density decision is gated by these. Set them **conversationally** — never ask the user to edit a file.

* **`DESIGN_VARIANCE`** (1 = perfect symmetry → 10 = artsy chaos)
* **`MOTION_INTENSITY`** (1 = static → 10 = cinematic/physics)
* **`VISUAL_DENSITY`** (1 = art-gallery airy → 10 = cockpit/packed)

**Baseline `8 / 6 / 4`** unless the Design Read overrides.

**Dial inference (read → values):**

| Signal | VAR | MOT | DEN |
|---|---|---|---|
| minimalist / clean / calm / editorial / Linear-style | 5-6 | 3-4 | 2-3 |
| premium consumer / Apple-y / luxury / brand | 7-8 | 5-7 | 3-4 |
| playful / Awwwards / experimental / agency | 9-10 | 8-10 | 3-4 |
| landing / portfolio / marketing (default) | 7-9 | 6-8 | 3-5 |
| trust-first / public-sector / regulated / a11y-critical | 3-4 | 2-3 | 4-5 |
| redesign — preserve | match | +1 | match |
| redesign — overhaul | +2 | +2 | match |

Use the exact variable names — never invent aliases (`LAYOUT_VARIANCE`, `ANIM_LEVEL`).

---

## 2. DESIGN-SYSTEM MAP

Once you have the read + dials, pick a foundation. Do NOT invent CSS for things that have an official package; do NOT pretend an aesthetic trend is an official system.

| Brief reads as… | Reach for |
|---|---|
| Microsoft / enterprise SaaS | Fluent UI (`@fluentui/react-components`) |
| Material-flavored product | `@material/web` + Material 3 tokens |
| GitHub-ish product / devtool | Primer CSS / Primer Brand |
| public-sector (UK / US) | GOV.UK Frontend / USWDS |
| owned, customizable components | shadcn/ui (customize radii/colors/shadows — NEVER default state) · Radix Themes |
| generic but solid | Bootstrap 5.3 |

Install commands per system: see the source appendix (link in header). One design system per project — no Material + shadcn mixed.

---

## 3. DESIGN ENGINEERING DIRECTIVES (bias correction)

LLMs default to clichés. Override proactively. Each rule has a context override.

**Typography:** Inter discouraged as default (OK for neutral/Linear-style/public-sector). Prefer Geist, Outfit, Cabinet Grotesk, Satoshi. **Serif is VERY discouraged as default** ("creative brief = serif" is the #1 tested AI-tell) — only when the brand names a serif OR the family is genuinely editorial/luxury/heritage AND you can articulate why. **Banned default serifs:** `Fraunces`, `Instrument_Serif`. Emphasis within a headline = italic/bold of the SAME font, never inject a random serif word. Italic display words with descenders (`y g j p q`) need `leading-[1.1]` min + `pb-1`.

**Color:** max 1 accent, saturation < 80%. **THE LILA RULE:** no default AI-purple/blue glow — neutral bases (Zinc/Slate/Stone) + one high-contrast accent (Emerald, Electric Blue, Deep Rose, Burnt Orange). **Color Consistency Lock:** one accent across the WHOLE page. **Premium-consumer palette BAN:** for cookware/wellness/artisan/luxury briefs do NOT default to beige+brass+oxblood+espresso (`#f5f1ea` bg, `#b08947`/`#9a2436` accent, `#1a1714` text). Rotate: Cold Luxury (silver/chrome/smoke) · Forest (deep green/bone/amber) · Black-and-Tan · Cobalt+Cream · Terracotta+Slate · monochrome+one pop. Don't ship the same warm-craft palette twice in a row.

**Layout:** anti-center bias when `VARIANCE > 4` (split-screen, asymmetric, scroll-pinned) — centered hero OK only for editorial/manifesto/launch. Cards ONLY when elevation = real hierarchy; else `border-t`/`divide-y`/negative space. Tint shadows to background hue, no pure-black drops. **Shape Consistency Lock:** one corner-radius scale per page.

**Interactive states (always implement full cycles, not just success):** skeleton loaders (not spinners) · composed empty states · inline/contextual errors · tactile `:active` (`-translate-y-[1px]` / `scale-[0.98]`). **Button contrast** WCAG AA (no white-on-white CTA). **CTA wrap ban** (label fits one line desktop, ≤3 words). **No duplicate CTA intent** ("Get in touch" + "Let's talk" on one page = fail — one label per intent). Label ABOVE input, error BELOW, never placeholder-as-label.

**Hero discipline (hard rules):** hero fits initial viewport · headline ≤2 lines · subtext ≤20 words AND ≤4 lines · CTAs visible without scroll · top padding ≤`pt-24` · max 4 text elements (eyebrow-or-brand-strip, headline, subtext, CTAs) · "Trusted by" logo wall lives UNDER the hero, never inside · nav on ONE line ≤80px height.

**Section variety:** layout-family repetition ban (8 sections → ≥4 different families) · zigzag image+text-split max 2 in a row · bento needs rhythm + exact cell count (N items → N cells, no empty tiles) + background diversity (≥2-3 cells with real image/gradient/pattern). **Eyebrow restraint (#1 violated rule):** max 1 eyebrow (small uppercase tracking label) per 3 sections; mechanical check = count `uppercase tracking` instances ≤ `ceil(sectionCount/3)`. **Split-header ban:** no "big left headline + small right floating paragraph" — stack vertically (max-w-65ch).

**Images (landing pages are visual products — text-only is slop):** gen-tool first → `picsum.photos/seed/{descriptive}/{w}/{h}` second → explicit `<!-- TODO: photo 1600x1200 -->` placeholder last. Even minimalist sites need 2-3 real images. Real SVG logos for social proof (Simple Icons `cdn.simpleicons.org/{slug}/ffffff`, devicon), not text wordmarks; logo wall = logos only, no category labels. **Banned:** div-based fake screenshots/dashboards/terminals (the #1 Tell) · hand-rolled decorative SVGs as default · hand-rolled SVG icons (use Phosphor/HugeIcons/Radix/Tabler).

**Content density:** headline ≤8 words + sub ≤25 words + one visual-or-CTA per section. No 20-row data tables on marketing pages (top 3-5 + "view full"). Lists >5 items → card grid / tabs / scroll-snap / marquee, NOT default `<ul> divide-y`. Spec sheets → 2-col card grid or grouped chunks, never `border-b` on every row. Copy self-audit: re-read every visible string, kill grammatically-broken / AI-hallucinated / mock-poetic phrases. Fake-precise numbers (`92%`, `4.1×`, `5.8mm`) only from real data or labeled mock.

**Theme lock:** ONE theme (light/dark/auto) for the whole page — no section inverts mid-scroll.

---

## 4. AI TELLS (forbidden unless brief explicitly asks)

- **No** neon/outer glows · pure `#000000` (use zinc-950) · oversaturated accents · gradient text on big headers · custom cursors.
- **No** 3-column equal feature cards · mathematically-awkward gaps.
- **"Jane Doe" effect:** no generic names (John Doe/Sarah Chan) · no egg avatars · no fake-perfect numbers (99.99%, 50%) · no startup-slop brand names (Acme/Nexus/SmartFlow) · no filler verbs (Elevate/Seamless/Unleash/Next-Gen/Revolutionize).
- **Production-test tells (hard bans):** version labels in hero (V0.6/BETA/EARLY-ACCESS) · section-number eyebrows (`00/INDEX`, `001 · Capabilities`, `06 · how it works`) · `01/4` pagination on tiles · middle-dot `·` as default separator (max 1 per metadata line) · decorative status dots · `<br>`-broken italicized headlines · vertical rotated text · crosshair/hairline decoration grids · fake version footers (`v1.4.2`, `last sync 4s ago`) · "Quietly in use at" / "Field notes" / "On our desks" poetic labels · weather/locale/time strips (`LIS 14:23 · 18°C`) · micro-meta sentences under eyebrows · generic step labels ("Stage 1/2/3", "Phase 01/02/03" — use the verb directly) · pills/tags overlaid on images · pretentious photo-credit captions · scoring bars with filled background tracks · scroll cues (`Scroll`, `↓ scroll`) · decoration text strips (`BRAND. MOTION. SPATIAL.`) · floating top-right sub-text in section headers.

### EM-DASH BAN (the single most-violated Tell — non-negotiable, binary, zero)
**`—` and separator-`–` are COMPLETELY banned** everywhere visible: headlines, eyebrows, pills, button text, captions, body, quotes, attribution, alt text. No "use sparingly" — **zero**. Restructure: period, comma, parentheses, colon, or line break. Attribution uses ` - ` (spaced hyphen) or a line break. Ranges (`2018-2026`, `€40-80k`) use a hyphen. The only permitted dashes are the regular hyphen `-` and the math minus. One `—` anywhere = Pre-Flight Fail, rewrite.

### 4b. HALLMARK DELTAS (2026-07-19 fold — high-signal only)

Source: Nutlope/hallmark slop-test + disciplines. **Already covered above (do not duplicate):** Inter ban, purple gradient, 3-card grid, Jane Doe/Acme, em-dash, fake screenshots, hero fold, eyebrow restraint, motion <300ms, reduced-motion, WCAG button contrast.

**Fold these additional gates:**

1. **Pre-emit self-critique (six axes, 1–5).** Before shipping UI, score: **P**hilosophy · **H**ierarchy · **E**xecution · **S**pecificity · **R**estraint · **V**ariety. Any axis **&lt; 3** → revision pass. Optional stamp in CSS: `/* taste · pre-emit: P# H# E# S# R# V# */`.

2. **Honest metrics — no fabrication.** If the brief did not supply a number, do **not** invent `10×`, `99.9%`, `50,000+ teams`, `+47% conversion`. Use `—` + "metric to confirm", grey placeholder, or drop the stat slot. Extends §3 fake-precise rule to **all** unsolicited quantitative claims.

3. **Locked tokens — no mid-render improvisation.** Once a palette/type system is chosen, colours and font-families go through named tokens (`var(--color-accent)`, `var(--font-display)`) or Tailwind theme keys — not one-off hex/OKLCH/`font-family: "Random"` scattered in components. Missing token → add to token block first.

4. **Re-drawn chrome ban (extends fake-screenshot ban).** No hand-built browser chrome (traffic lights + URL pill), fake phone frames, fake IDE/title-bar code windows. Real screenshot in a hairline `<figure>`, or bare content.

5. **Microinteraction hard bans.** No `transition-all` / `transition: all` (list properties). No uniform `hover:scale-105` (or same scale on many unrelated nodes). No bouncy/overshoot easings on UI chrome (buttons/modals/tooltips). Animate `transform` + `opacity` only — never width/height/top/left/margin/padding. **Focus ring appears instantly** (no fade-in on `:focus-visible`).

6. **Accent footprint.** Accent solid fills + accent-coloured large type should stay ~**≤5% of a single viewport** (emphasis, not paint). Retreat if the page is "brand-coloured wallpaper."

7. **Nav / footer fingerprints.** Default AI chrome fails: wordmark-left + 4–5 text links + button-right + hairline + white bar; footer = 4 columns Product/Company/Resources/Legal + social row + tiny copyright. Rotate structure (minimal 2-link, floating pill, masthead, statement footer, etc.) unless brief is literally a docs hub.

8. **Italic display headers ban.** Headings (`h1`–`h6`, hero title, wordmark, stats) stay **roman**. No italic emphasis-word inside a headline (`Built to <em>think</em>`). Italic only in body paragraphs. (Stricter than §3 "italic same font" — that remains for body only.)

9. **Layout safety.** `overflow-x: clip` on **both** `html` and `body` (prefer `clip` over `hidden` so sticky/fixed survive). Prose measure **45–75ch**. Interactive flex rows that mix button + text use `align-items: center`.

10. **Input state discipline.** Border-width stays **1px** across default/hover/focus/error (no layout jump). Focus via `outline` + offset, not thicker border. Input height matches adjacent button height (≥44px touch floor). Helper/error slot reserves `min-height: 1lh`. Disabled = opacity + `not-allowed` + native `disabled`/`aria-disabled` (not opacity alone).

11. **Eight interactive states (component-shaped work).** When shipping a single control (button/input/card CTA), implement: default · hover · `:focus-visible` · `:active` · disabled · loading · error · success (not just default+hover+success).

12. **Structural variety across projects.** Two landings in a row must not share the same hero → 3-features → CTA → footer fingerprint. Change section rhythm / nav / footer family, not only colours.

**SKIPPED from Hallmark (deliberate):** 20-theme catalog + macrostructure machine, `.hallmark/log.json` diversification runtime, `study` URL DNA verb, Together AI branding, full 58-gate file as a separate skill, component preview HTML scaffolding. Those are product bulk, not taste deltas.

---

## 5. REDESIGN PROTOCOL (audit-first)

When the brief is a redesign: do NOT overhaul blind. First **audit** the existing page — what works (keep), what's broken (fix), what brand assets exist (reuse: logo/color/type/photography are starting material, not optional). State preserve-vs-overhaul explicitly. Set dials relative to existing (preserve = match, overhaul = +2 variance/motion). Only then generate.

---

## 6. PERFORMANCE & MOTION GUARDRAILS

> **Craft values live in [`MOTION-STANDARDS.md`](MOTION-STANDARDS.md)** — cite the exact curve/duration/rule from there, never approximate. This section is the *plumbing* (perf, reduced-motion, scroll); MOTION-STANDARDS is the *craft* (easing decision-order, <300ms budgets, frequency gate, `scale(0)` ban, interruptibility). Load it when `MOTION_INTENSITY > 4` or auditing existing motion.

- Every animation justifiable in one sentence (hierarchy / storytelling / feedback / state) — no GSAP-for-show. If `MOTION_INTENSITY > 4`, the page actually animates (claimed = shown).
- Entrances use `ease-out` never `ease-in`; strong custom curve (`cubic-bezier(0.23,1,0.32,1)`), not bare CSS easing; UI motion <300ms. Never `scale(0)` (use `scale(0.95)` + `opacity:0`). Full table + reasoning: MOTION-STANDARDS §2–4.
- No `window.addEventListener('scroll')` — use `useScroll()` / ScrollTrigger / IntersectionObserver / CSS scroll-driven only. Wrap `prefers-reduced-motion` for everything `MOTION > 3`. Motion isolated in `'use client'` leaf components, memoized, `useEffect` with strict cleanup.
- `min-h-[100dvh]` never `h-screen`. Mobile collapse explicit per multi-column section. Core Web Vitals: LCP <2.5s, INP <200ms, CLS <0.1.

---

## 7. PRE-FLIGHT CHECK (run before outputting code — not optional)

Run every box. If any fails, the output is **not done**.

- [ ] Design Read one-liner declared?
- [ ] Dial values explicit + reasoned from brief (not silent baseline)?
- [ ] Design system chosen (or aesthetic labeled honestly)? One system, no mixing.
- [ ] Redesign mode detected + audit done (if applicable)?
- [ ] **ZERO em-dashes (`—`/separator-`–`) anywhere.** (Non-negotiable.)
- [ ] Theme Lock · Color Lock (one accent) · Shape Lock (one radius) all hold?
- [ ] Button contrast WCAG AA · no CTA wrap at desktop · form contrast AA?
- [ ] Serif discipline (not Fraunces/Instrument_Serif, different from last project)?
- [ ] Premium-consumer palette ≠ beige+brass+espresso default?
- [ ] **Italic headers ban** — display/headings roman only (§4b.8)?
- [ ] Italic descenders (body only) have `leading-[1.1]` + `pb-1`?
- [ ] Hero fits viewport (≤2-line headline, ≤20-word sub, CTA visible, `pt-24` cap, ≤4 text elements)?
- [ ] **Eyebrow count ≤ `ceil(sectionCount/3)`** (mechanical)?
- [ ] Split-header ban · zigzag ≤2-in-a-row · no duplicate CTA intent?
- [ ] Logo wall = logos only, under hero, real SVG marks (not text wordmarks)?
- [ ] Bento: rhythm + exact cell count + background diversity?
- [ ] Section-layout-repetition: ≥4 families across 8 sections?
- [ ] Real images (gen → picsum-seed → labeled placeholder); no div fake-screenshots / fake browser-phone-IDE chrome; no hand-rolled decorative SVGs?
- [ ] No image-overlaid pills · no decorative photo captions · no version footers · no micro-meta under eyebrows · no hero-bottom text strip · no floating corner sub-text?
- [ ] No filled-track scoring bars · no locale/time/weather strips · no scroll cues · no hero version labels · no section-number eyebrows · no decorative dots?
- [ ] No `border-t`+`border-b` on every list row?
- [ ] Content density sane (≤25-word subs, no 20-row tables, **no invented metrics**)?
- [ ] Quotes ≤3 lines, clean attribution?
- [ ] Copy self-audit done (no broken / hallucinated strings)?
- [ ] Motion motivated + shown · reduced-motion wrapped · marquee ≤1/page · nav one-line ≤80px?
- [ ] **No `transition-all` · no mass `hover:scale-105` · focus ring not faded-in** (§4b.5)?
- [ ] **Accent footprint ~≤5% viewport · nav/footer not AI-default fingerprint** (§4b.6–7)?
- [ ] **Pre-emit 6-axis critique** scored; any &lt;3 revised (§4b.1)?
- [ ] No AI Tells from §4 · Core Web Vitals plausible?
- [ ] `overflow-x: clip` on html+body when shipping full pages (§4b.9)?

If a single box can't be honestly ticked, fix before delivering.

**Deterministic backstop (run it, don't just trust the checklist):** after generating, run
`bash <skills-dir>/auteur/scripts/anti-slop-lint.sh <output-dir-or-file>` — a regex G-guard
(AI-purple-gradient, Inter/John-Doe/console.log/img-no-alt tells; exit 1 on blocking
hits, CI/pre-commit safe). Em-dash checks are informational; three-card layouts are not checked. The checklist requires review; the script enforces only its implemented lint rules. Prose-only:
`anti-slop-lint.sh --prose <file>`. Pre-commit: `anti-slop-lint.sh --staged`.

---

## Examples

**Scenario A — "build a landing page for my dev-tool startup."**
Design Read: *"Reading this as: SaaS landing for a technical B2B audience, Linear-clean vibe, leaning shadcn/ui."* Dials `6 / 4 / 3`. Generate: split hero (not centered), Geist not Inter, one emerald accent locked, real screenshot via gen-tool (no div fake-terminal), ≤3 eyebrows across 9 sections, zero em-dashes. Pre-flight matrix before output.

**Scenario B — "make this cookware page look premium, not AI."**
Design Read: *"premium-consumer DTC, warm-craft family."* Trigger the **premium-consumer palette ban** — refuse the default beige+brass+espresso, pick Forest (deep green/bone/amber) instead. Spec sheet → 2-col card grid, not `border-b`-per-row. Real product photography, ≤20-word hero sub.

**Scenario C — "redesign this site."**
Enter **§5 audit-first**: list what works/breaks, inventory existing brand assets (reuse logo/color/type), declare preserve-vs-overhaul, set dials relative to existing (preserve = match), then generate. Never overhaul blind.

## Relationship to other rig skills

- **`react-animation`** — implement motion in React (CSS → `motion/react` → springs). This skill owns *taste dials + MOTION-STANDARDS craft*; `react-animation` owns *how to code it*. Co-fire when shipping animated React UI.
- **`auteur`** — generates the visual pack (claude.ai/design). **Manufacturing order is fixed:** frontend-taste (this skill: Design Read + dials + anti-slop) **→** auteur (prompt embeds TASTE-BRIEF) **→** vendor `specs/NNN/design/` **→** HLD/LLD/assemble implement the pack. Never reverse. Product chrome (dashboards/tables) still uses auteur for layout; this skill still supplies Design Read + token/anti-slop so packs do not default to LLM purple/Inter.
- **`manuf-product-design` / `manufacture`** — product pipeline. Taste brief → auteur packs → locked `design/` → specs that **faithfully** implement packs (no hand-rolled parallel CSS, no dummy prod values). Shared under `<skills-dir>/` for Claude · Codex · Grok.
- **`visual` / `illo`** — generate imagery/diagrams. frontend-taste says *use* gen-tools for hero/section assets.
- **`brand-tokens`** — Branded landings: your organization's palette/type **overrides** generic anti-default rules (brand = quiet constraint per §0). Vendor approved logo assets into `design/brand/` and list their paths in `design/TASTE-BRIEF.md` under `## Brand assets`.
- **writing-style / human-proofing** — Copy Self-Audit (§3) + em-dash ban (§4); co-fire for marketing copy.

### How to ensure this skill is used (operators)

1. **Manufacturing:** `/manuf-product-design` Phase 0 step 4a forces `design/TASTE-BRIEF.md` before auteur.
2. **Ad-hoc design:** before `/auteur` or freehand markup, run §0 Design Read + set dials out loud; run `anti-slop-lint.sh` on output.
3. **Assemble/deploy:** manufacture forbids inventing CSS past vendored packs; prod V-gate greps dummy tokens.
4. **If someone "just codes a landing":** stop — no design lock; back to taste + auteur.

## Routing: this skill is the taste layer

The `frontend-design` plugin skill was retired with its plugin (rig-consolidation D-R-09/D-R-16, 2026-09-03). Taste for landing pages, marketing sites, portfolios, and redesigns is this skill; product UI is `auteur`; nothing else in the rig owns design taste.
