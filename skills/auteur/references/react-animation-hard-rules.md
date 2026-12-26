# react-animation — hard rules, libraries, App Router, anti-patterns

Craft numbers also live in `auteur/references/MOTION-STANDARDS.md` — cite, don't invent.

## Hard rules (non-negotiable)

| Rule | Value |
|---|---|
| UI duration | **&lt; 300ms** for chrome (tooltips 125–200, dropdown 150–250, modal 200–500) |
| Enter/exit easing | **ease-out** — never ease-in on UI |
| Strong ease-out token | `cubic-bezier(0.23, 1, 0.32, 1)` |
| Strong ease-in-out | `cubic-bezier(0.77, 0, 0.175, 1)` |
| Appear scale | **never `scale(0)`** — use `0.95–0.97` + opacity 0 |
| Animate properties | **`transform` + `opacity` only** (no width/height/top/left/margin) |
| No `transition: all` | list properties explicitly |
| Interruptible | transitions/springs for toggle/drag — **not** `@keyframes` restart |
| Reduced motion | honor `prefers-reduced-motion: reduce` → opacity-only or none |
| Client boundary | motion with hooks stays in **`'use client'` leaf** components |
| Focus ring | appears **instantly** (never fade-in on `:focus-visible`) |
| Keyboard actions | **no** open/close animation (Raycast rule) |

## Library defaults (2026)

### Prefer `motion/react` (Framer Motion v11+)

```bash
# only if rung ≥ 2 and not already installed
npm i motion
# import from 'motion/react'  (not 'framer-motion' in new code)
```

```tsx
import { motion, AnimatePresence, useReducedMotion } from 'motion/react'
```

- Use **`AnimatePresence`** for exit animations (required for unmount).
- Prefer **`initial` / `animate` / `exit`** objects over variants until you reuse ≥3 times.
- **`layout`** prop for list reorder / size morph (rung 2).
- **`layoutId`** for shared-element transitions (one pair at a time).

### CSS / Tailwind first (rung 1)

```tsx
className="transition-transform duration-150 ease-out active:scale-[0.97]"
// or tokens:
// transition: transform 160ms cubic-bezier(0.23, 1, 0.32, 1);
```

### Reduced motion helper (always)

```tsx
const reduce = useReducedMotion()
// or CSS: @media (prefers-reduced-motion: reduce) { ... }
```

When `reduce`: skip translate/scale; allow instant opacity or no motion.

## Next.js / App Router placement

```
app/
  page.tsx              ← server OK, no motion hooks
  components/
    HeroMotion.tsx      ← 'use client' leaf only
```

- Never sprinkle `motion` across a Server Component tree.
- Pass **static props** into the client leaf; keep data fetching server-side.
- For route transitions: wrap the segment that changes in a client `PageTransition` keyed by `pathname`.

## Anti-patterns (delete on sight)

- Infinite looping hero blobs / gradient "alive" backgrounds by default  
- Stagger &gt; 8 items on first paint (feels slow)  
- `transition-all` · `animate-bounce` on primary CTAs  
- GSAP for a modal  
- Animating `height: auto` without `layout` / grid-template trick  
- Double libraries (`framer-motion` + `motion` + `react-spring`)  
- Page-level `useEffect` scroll jank instead of scroll-driven / IO  

## Relationship to other rig skills

| Skill | When |
|---|---|
| **`frontend-taste`** | Landing/marketing taste + dials; loads MOTION-STANDARDS for craft |
| **`auteur`** | Product UI visual packs — motion still follows this skill when implementing |
| **`brand-tokens`** | ORG surfaces: brand tokens first; motion still &lt;300ms chrome |
| **`code-minimalism`** | Ladder: CSS before new dep |
| **game-animation-*** | Game sprites / video frames — **not** product UI |
