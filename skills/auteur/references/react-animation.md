---
name: react-animation
description: |
  Implement UI motion in React (and Next/Vite/Remix) the frugal way — CSS first, then motion/react (Framer), then springs/gestures only when needed. Covers entrances, lists, modals/drawers, page transitions, hover/press, layout morphs, reduced-motion, and App Router 'use client' isolation. Triggers: "/react-animation", "animate this", "add motion", "framer motion", "motion/react", "page transition", "AnimatePresence", "spring animation", "make this feel fluid", "microinteraction", "stagger children". SKIP: marketing-only taste dials (frontend-taste); game sprite animation (game-animation-frames); pure CSS landing with no React.
pillar: effectiveness
---

# react-animation — React / UI motion skill

> **Job:** ship the *smallest correct* motion for a React surface.  
> **Craft numbers** → [`auteur/references/MOTION-STANDARDS.md`](MOTION-STANDARDS.md) — **cite, don't invent**.  
> **Hard rules + libs** → [`react-animation-hard-rules.md`](react-animation-hard-rules.md).  
> **Recipes** → [`react-animation-recipes.md`](react-animation-recipes.md).  
> *2026-08-02 steal-ladder: tiered loader (LifeOS progressive-disclosure pattern).*

## 0. Before any code (30 seconds)

1. **Name the purpose** in one line: hierarchy · feedback · state · spatial continuity · explanation.  
   If purpose = "looks cool" on a high-frequency control → **delete** (MOTION-STANDARDS §1).
2. **Frequency gate** (MOTION-STANDARDS §1): 100+/day → no anim; tens/day → minimal; occasional → standard; rare → delight OK.
3. **Stack ladder** (stop at first rung that delivers):

| Rung | Use when | Library |
|---|---|---|
| 1 | Hover, color, opacity, simple press, focus | **CSS** `transition` (+ Tailwind) |
| 2 | Mount/unmount, stagger, layout morph, shared layout | **`motion/react`** (Framer Motion) |
| 3 | Drag, fling, interruptible physics | **Springs** (`motion` spring or `react-spring`) |
| 4 | Complex timeline / SVG path draw | **Motion timeline** or Lottie (asset-driven) |

**YAGNI:** do not install Framer for a button hover. Prefer **one** motion lib per app.

4. **Declare** before coding:  
   > *Purpose: \<…>. Frequency: \<low|med|high>. Rung: \<1–4>. Reduced-motion: yes.*

## 1. Hard rules + libraries

**Read** [`react-animation-hard-rules.md`](react-animation-hard-rules.md) before writing motion code (duration &lt;300ms, transform+opacity only, no scale(0), reduced-motion, `'use client'` leaf).

## 2. Pattern menu (pick one)

Full code in [`react-animation-recipes.md`](react-animation-recipes.md).

| Need | Pattern | Rung |
|---|---|---|
| Button press | CSS `active:scale-[0.97]` | 1 |
| Hover lift (cards) | CSS transform 150ms ease-out | 1 |
| Fade/slide mount | `motion.div` initial→animate | 2 |
| Modal / drawer | `AnimatePresence` + backdrop + panel | 2 |
| List enter stagger | parent `staggerChildren` 0.04–0.06 | 2 |
| List reorder | `layout` on items | 2 |
| Toast stack | transition-based height/y | 2–3 |
| Page / route change | layoutId or exit/enter on route key | 2 |
| Drag sheet | spring + drag="y" | 3 |

## 3. Implementation checklist (before done)

- [ ] Purpose + frequency + rung declared  
- [ ] MOTION-STANDARDS durations/curves used  
- [ ] `transform`/`opacity` only  
- [ ] Exit path if mount animates (`AnimatePresence`)  
- [ ] `useReducedMotion` or CSS media covered  
- [ ] `'use client'` isolated to leaf  
- [ ] Keyboard path not slowed by motion  
- [ ] Dep added only if rung ≥2 **and** not already in package.json (`dep-ok` if gated)

## 4. How to invoke

- Slash: `/react-animation`  
- Phrase: "add motion to this modal", "stagger the list", "framer this page transition"  
- Auto-load when writing `motion.` / `AnimatePresence` / microinteractions in React  

**Default output:** (1) purpose/rung line (2) minimal code (3) reduced-motion note (4) what was *not* installed.
