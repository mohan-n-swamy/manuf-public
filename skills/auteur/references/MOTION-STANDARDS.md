# Motion Standards — cited craft values

> Reference values behind every motion decision. **Cite these exact numbers in findings — never approximate.** When you set `MOTION_INTENSITY` or justify an animation in §6, pull the curve/duration/rule from here.
>
> Stolen-doctrine note: distilled from `github.com/emilkowalski/skills` (Emil Kowalski — Sonner/Vaul author, ex-Vercel/Linear) per the steal-ladder. Values lifted verbatim; the audit-then-plan *mechanism* was NOT lifted (already covered by `manuf-product-design` + `/manufacture assemble`). Source if you need a rule exact: `github.com/emilkowalski/skills/blob/main/skills/review-animations/STANDARDS.md`.

---

## 1. Should it animate? (frequency gate — decide BEFORE picking a curve)

| Frequency | Decision |
|---|---|
| 100+ times/day (keyboard shortcuts, command-palette toggle) | **No animation. Ever.** |
| Tens of times/day (hover, list navigation) | Remove or drastically reduce |
| Occasional (modals, drawers, toasts) | Standard animation |
| Rare / first-time (onboarding, feedback, celebrations) | Can add delight |

Never animate keyboard-initiated actions — repeated hundreds of times/day, animation makes them feel slow. (Raycast has no open/close animation — correct for something used hundreds of times/day.) Valid purposes for motion: spatial consistency, state indication, explanation, feedback, preventing jarring change. **"It looks cool" on a frequently-seen element is not a valid purpose.** Strongest fix is often to *delete* the animation.

## 2. Easing (decision order)

- Entering / exiting → **`ease-out`** (starts fast, feels responsive)
- Moving / morphing on screen → **`ease-in-out`**
- Hover / color change → **`ease`**
- Constant motion (marquee, progress) → **`linear`**
- Default → **`ease-out`**

**Never `ease-in` on UI** — starts slow, delays the exact moment the user is watching. `ease-out` 200ms *feels* faster than `ease-in` 200ms. Built-in CSS easings are too weak; use strong custom curves as tokens:

```css
--ease-out:    cubic-bezier(0.23, 1, 0.32, 1);      /* strong ease-out for UI */
--ease-in-out: cubic-bezier(0.77, 0, 0.175, 1);     /* strong ease-in-out for on-screen movement */
--ease-drawer: cubic-bezier(0.32, 0.72, 0, 1);      /* iOS-like drawer curve (Ionic) */
```

Find curves at [easing.dev](https://easing.dev/) / [easings.co](https://easings.co/) — don't hand-roll from scratch.

## 3. Duration budgets — **UI animations stay under 300ms**

| Element | Duration |
|---|---|
| Button press feedback | 100–160ms |
| Tooltips, small popovers | 125–200ms |
| Dropdowns, selects | 150–250ms |
| Modals, drawers | 200–500ms |
| Marketing / explanatory | Can be longer |

A 180ms dropdown feels more responsive than a 400ms one. Faster spinners make load *feel* faster (same actual time). Instant tooltips after the first (skip delay + animation) make a toolbar feel faster.

## 4. Physicality & origin

- **Never `scale(0)`.** Nothing in the real world appears from nothing. Start `scale(0.9–0.97)` + `opacity: 0`.
- **Origin-aware popovers** — scale from the trigger, not center:
  ```css
  .popover { transform-origin: var(--radix-popover-content-transform-origin); } /* Radix */
  .popover { transform-origin: var(--transform-origin); }                       /* Base UI */
  ```
  **Modals are exempt** — appear centered; `transform-origin: center` is correct there. Do not flag it.
- **Button press feedback** — `transform: scale(0.97)` on `:active`, `transition: transform 160ms ease-out`. Subtle (0.95–0.98). Any pressable element.
  (Gives SKILL.md §3 tactile `:active` rule its exact value.)

## 5. Interruptibility (the single most important motion principle)

CSS **transitions** retarget the current on-screen value mid-animation; **`@keyframes` restart from zero.** Anything triggered rapidly or reversible mid-motion (toasts stacking, toggles, drags, expand/collapse) MUST use transitions or springs — never keyframes.

- Entry without JS: `@starting-style` (legacy fallback: `data-mounted` set in `useEffect`).
- Gesture-driven motion → springs (they carry velocity when interrupted).
- Always animate the **presentation** (current on-screen) value, never the target value — starting from the target value causes a visible jump on interrupt.
- Decompose 2D gesture motion into independent X and Y springs (a single spring on 2D distance desyncs).

Apple-style spring (easier to reason about, recommended): `{ type: "spring", duration: 0.5, bounce: 0.2 }`.

## 6. Response (kill latency — Apple *Designing Fluid Interfaces*, WWDC 2018)

- Respond on **pointer-down**, not release. Highlight a button the instant it's pressed; waiting for `click` feels dead.
- Feedback must be continuous *during* a drag/slider/drawer — update 1:1 with the pointer the whole way, never only on gesture-complete.
- Audit every latency on the input path: debounces, artificial timers, the ~300ms tap delay. Anything non-essential on the input path is a regression.

---

## When to cite this file

Fires from `frontend-taste` §6 when `MOTION_INTENSITY > 4` OR when reviewing/auditing existing animation code. For a marketing page the frequency gate (§1) rarely bans motion (elements are seen once), but easing (§2), duration (§3), and `scale(0)` (§4) apply to every entrance. For product UI (dashboards/app flows) `auteur` owns the build — but these values still govern its motion.
