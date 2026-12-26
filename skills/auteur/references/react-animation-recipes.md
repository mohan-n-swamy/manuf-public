# React motion recipes (copy / adapt)

Craft numbers from `frontend-taste/MOTION-STANDARDS.md`.  
Import modern path: `motion/react` (package: `motion`).

---

## Tokens (drop in global CSS)

```css
:root {
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-in-out: cubic-bezier(0.77, 0, 0.175, 1);
  --ease-drawer: cubic-bezier(0.32, 0.72, 0, 1);
  --dur-press: 160ms;
  --dur-popover: 180ms;
  --dur-modal: 250ms;
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

Prefer opacity-only under reduced-motion in JS rather than nuking all transitions when state feedback still helps.

---

## 1. Press / hover (CSS only — rung 1)

```tsx
<button
  type="button"
  className="transition-transform duration-150 ease-out active:scale-[0.97] hover:-translate-y-px"
>
  Save
</button>
```

No Framer. No bounce.

---

## 2. Fade + slide mount (rung 2)

```tsx
'use client'
import { motion, useReducedMotion } from 'motion/react'

export function FadeIn({ children }: { children: React.ReactNode }) {
  const reduce = useReducedMotion()
  return (
    <motion.div
      initial={reduce ? false : { opacity: 0, y: 8, scale: 0.98 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.2, ease: [0.23, 1, 0.32, 1] }}
    >
      {children}
    </motion.div>
  )
}
```

---

## 3. Modal with exit (AnimatePresence)

```tsx
'use client'
import { AnimatePresence, motion, useReducedMotion } from 'motion/react'

export function Modal({ open, onClose, children }: {
  open: boolean
  onClose: () => void
  children: React.ReactNode
}) {
  const reduce = useReducedMotion()
  return (
    <AnimatePresence>
      {open && (
        <motion.div
          className="fixed inset-0 z-50 flex items-center justify-center"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: reduce ? 0 : 0.18 }}
        >
          <button
            type="button"
            aria-label="Close"
            className="absolute inset-0 bg-black/40"
            onClick={onClose}
          />
          <motion.div
            role="dialog"
            aria-modal="true"
            className="relative z-10 w-full max-w-md rounded-xl bg-white p-6 shadow-xl"
            initial={reduce ? false : { opacity: 0, scale: 0.96, y: 8 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={reduce ? undefined : { opacity: 0, scale: 0.96, y: 8 }}
            transition={{ duration: 0.22, ease: [0.23, 1, 0.32, 1] }}
          >
            {children}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
```

---

## 4. Drawer (sheet from bottom)

```tsx
'use client'
import { AnimatePresence, motion, useReducedMotion } from 'motion/react'

const drawerEase = [0.32, 0.72, 0, 1] as const

export function Drawer({ open, onClose, children }: {
  open: boolean
  onClose: () => void
  children: React.ReactNode
}) {
  const reduce = useReducedMotion()
  return (
    <AnimatePresence>
      {open && (
        <>
          <motion.div
            className="fixed inset-0 z-40 bg-black/40"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
          />
          <motion.div
            role="dialog"
            aria-modal="true"
            className="fixed inset-x-0 bottom-0 z-50 max-h-[85dvh] rounded-t-2xl bg-white p-4"
            initial={reduce ? false : { y: '100%' }}
            animate={{ y: 0 }}
            exit={reduce ? undefined : { y: '100%' }}
            transition={{ duration: 0.25, ease: drawerEase }}
          >
            {children}
          </motion.div>
        </>
      )}
    </AnimatePresence>
  )
}
```

---

## 5. Stagger list

```tsx
'use client'
import { motion, useReducedMotion } from 'motion/react'

const container = {
  hidden: {},
  show: { transition: { staggerChildren: 0.05 } },
}
const item = {
  hidden: { opacity: 0, y: 6 },
  show: { opacity: 1, y: 0, transition: { duration: 0.18, ease: [0.23, 1, 0.32, 1] } },
}

export function StaggerList({ items }: { items: string[] }) {
  const reduce = useReducedMotion()
  if (reduce) {
    return (
      <ul>{items.map((t) => <li key={t}>{t}</li>)}</ul>
    )
  }
  return (
    <motion.ul variants={container} initial="hidden" animate="show">
      {items.map((t) => (
        <motion.li key={t} variants={item}>{t}</motion.li>
      ))}
    </motion.ul>
  )
}
```

Cap stagger: if `items.length > 8`, drop stagger or only animate first screen.

---

## 6. Layout reorder

```tsx
'use client'
import { motion } from 'motion/react'

export function ReorderRow({ id, children }: { id: string; children: React.ReactNode }) {
  return (
    <motion.li layout layoutId={id} transition={{ duration: 0.2, ease: [0.23, 1, 0.32, 1] }}>
      {children}
    </motion.li>
  )
}
```

---

## 7. Route / page transition (App Router)

```tsx
'use client'
import { motion, useReducedMotion } from 'motion/react'
import { usePathname } from 'next/navigation'

export function PageTransition({ children }: { children: React.ReactNode }) {
  const pathname = usePathname()
  const reduce = useReducedMotion()
  return (
    <motion.div
      key={pathname}
      initial={reduce ? false : { opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2, ease: [0.23, 1, 0.32, 1] }}
    >
      {children}
    </motion.div>
  )
}
```

Wire in a client layout shell around `{children}` — not inside every page.

---

## 8. Shared element (layoutId pair)

```tsx
// list card
<motion.div layoutId={`item-${id}`} onClick={() => open(id)} />

// detail header (same layoutId when open)
<motion.div layoutId={`item-${id}`} />
```

Only one pair active. Exit detail before opening another.

---

## 9. Drag-to-dismiss sheet (spring — rung 3)

```tsx
'use client'
import { motion, useReducedMotion, type PanInfo } from 'motion/react'

export function DragSheet({ onClose, children }: {
  onClose: () => void
  children: React.ReactNode
}) {
  const reduce = useReducedMotion()
  function onDragEnd(_: unknown, info: PanInfo) {
    if (info.offset.y > 120 || info.velocity.y > 500) onClose()
  }
  return (
    <motion.div
      drag={reduce ? false : 'y'}
      dragConstraints={{ top: 0, bottom: 0 }}
      dragElastic={0.2}
      onDragEnd={onDragEnd}
      initial={reduce ? false : { y: '100%' }}
      animate={{ y: 0 }}
      exit={reduce ? undefined : { y: '100%' }}
      transition={{ type: 'spring', duration: 0.5, bounce: 0.2 }}
      className="fixed inset-x-0 bottom-0 rounded-t-2xl bg-white p-4"
    >
      {children}
    </motion.div>
  )
}
```

---

## 10. Tailwind-only accordion height (no Framer)

Prefer `grid-template-rows: 0fr → 1fr` for interruptible height:

```css
.acc { display: grid; transition: grid-template-rows 200ms cubic-bezier(0.23,1,0.32,1); }
.acc[data-open='false'] { grid-template-rows: 0fr; }
.acc[data-open='true']  { grid-template-rows: 1fr; }
.acc > .inner { overflow: hidden; min-height: 0; }
```

---

## Install gate (this rig)

Only if package.json lacks `motion` / `framer-motion` and rung ≥ 2:

```bash
npm i motion
```

Adding a dep requires user `dep-ok` if hooks enforce it. Prefer already-installed stack.
