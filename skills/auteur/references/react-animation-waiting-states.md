# Waiting states — loading · thinking · transcribing · streaming

> Goal: wait time feels **alive and honest**, not blank or spinner-soup.  
> Craft still obeys MOTION-STANDARDS (purpose, reduced-motion, transform/opacity).  
> Waiting is the one place **looped motion is allowed** (progress is continuous).

---

## 1. Decision matrix (pick by duration + certainty)

| Situation | Duration | Certainty | Use | Avoid |
|---|---|---|---|---|
| Button / save | &lt; 1s | known | Button spinner / opacity pulse on label | Full-page spinner |
| Page / list fetch | 0.3–3s | known shape | **Skeleton** matching final layout | Center spinner only |
| Ambiguous 2–10s | medium | unknown | Skeleton **or** staged status text + soft pulse | Fake % |
| &gt; 10s | long | measurable | **Determinate progress** (%, steps, ETA) | Infinite spinner alone |
| LLM / agent **thinking** | variable | multi-phase | Status line that **advances** + quiet pulse | Single “Loading…” forever |
| **Transcribing** audio | known or estimate | bytes/time | Waveform / bar + **% or mm:ss** | Spinner with no progress |
| **Streaming** tokens | continuous | partial output | Live text + caret; no blocking spinner | Typewriter fake on real stream |
| Multi-step job | long | pipeline | Step list (done / active / pending) | One spinner for whole job |

Rule of thumb ([Smashing: progress indicators](https://www.smashingmagazine.com/2016/12/best-practices-for-animated-progress-indicators/)):

- **&lt; ~2s** → skeleton or inline indicator  
- **2–10s** → skeleton + optional status copy  
- **&gt; ~10s** → percent / steps / time remaining  

Skeleton beats spinner when content shape is known (perceived speed).

---

## 2. Status copy that feels smart (thinking / tool use)

Never leave one frozen string for 30s. Cycle or advance:

| Phase | Example copy |
|---|---|
| received | “Got it…” |
| retrieve | “Pulling context…” |
| think | “Thinking…” |
| tool | “Running search…” / “Transcribing audio…” |
| write | “Writing…” |
| stuck &gt; N s | “Still working — this can take a minute” + cancel |

**Implementation:** state machine `phase`, not random marketing fluff. Only advance when the backend signals a phase (or a real timer with honest “still working”).

---

## 3. Pattern recipes (React)

### 3a. Soft pulse skeleton (content load)

```tsx
// CSS: animate pulse opacity — shadcn Skeleton is the baseline
// https://ui.shadcn.com/docs/components/skeleton
export function CardSkeleton() {
  return (
    <div className="space-y-3" aria-busy="true" aria-live="polite">
      <div className="h-4 w-2/3 animate-pulse rounded bg-zinc-200 dark:bg-zinc-800" />
      <div className="h-4 w-full animate-pulse rounded bg-zinc-200 dark:bg-zinc-800" />
      <div className="h-4 w-5/6 animate-pulse rounded bg-zinc-200 dark:bg-zinc-800" />
    </div>
  )
}
```

Match real layout (avatar circle + 3 lines, table rows, chart box). Wrong-shaped skeleton = jarring CLS.

### 3b. Thinking / phase line (AI wait)

```tsx
'use client'
import { AnimatePresence, motion, useReducedMotion } from 'motion/react'

const EASE = [0.23, 1, 0.32, 1] as const

export function ThinkingLine({ phase }: { phase: string }) {
  const reduce = useReducedMotion()
  return (
    <div className="flex items-center gap-2 text-sm text-zinc-500" aria-live="polite">
      {/* three-dot breath — allowed loop while waiting */}
      <span className="flex gap-1" aria-hidden>
        {[0, 1, 2].map((i) => (
          <span
            key={i}
            className="h-1.5 w-1.5 rounded-full bg-zinc-400"
            style={
              reduce
                ? undefined
                : { animation: `wait-dot 1.2s ease-in-out ${i * 0.15}s infinite` }
            }
          />
        ))}
      </span>
      <AnimatePresence mode="wait">
        <motion.span
          key={phase}
          initial={reduce ? false : { opacity: 0, y: 4 }}
          animate={{ opacity: 1, y: 0 }}
          exit={reduce ? undefined : { opacity: 0, y: -4 }}
          transition={{ duration: 0.18, ease: EASE }}
        >
          {phase}
        </motion.span>
      </AnimatePresence>
    </div>
  )
}

/* CSS
@keyframes wait-dot {
  0%, 80%, 100% { opacity: 0.35; transform: translateY(0); }
  40% { opacity: 1; transform: translateY(-2px); }
}
*/
```

### 3c. Transcribing (audio → text)

Prefer **progress** over vibe-only:

```tsx
export function TranscribeWait({
  progress, // 0–1 if known, else null
  seconds,
}: {
  progress: number | null
  seconds?: number
}) {
  return (
    <div className="space-y-2" aria-busy="true" aria-live="polite">
      <div className="flex items-center justify-between text-sm">
        <span>Transcribing…</span>
        <span className="tabular-nums text-zinc-500">
          {progress != null
            ? `${Math.round(progress * 100)}%`
            : seconds != null
              ? `${seconds}s`
              : ''}
        </span>
      </div>
      {/* waveform stub: bars with staggered opacity (CSS), not fake accuracy */}
      <div className="flex h-8 items-end gap-0.5" aria-hidden>
        {Array.from({ length: 24 }).map((_, i) => (
          <span
            key={i}
            className="w-1 flex-1 rounded-sm bg-orange-500/70 origin-bottom"
            style={{
              height: `${30 + ((i * 17) % 70)}%`,
              animation: `wave 0.9s ease-in-out ${(i % 6) * 0.08}s infinite alternate`,
            }}
          />
        ))}
      </div>
      {progress != null && (
        <div className="h-1 overflow-hidden rounded-full bg-zinc-200">
          <div
            className="h-full bg-orange-500 transition-[width] duration-200 ease-out"
            style={{ width: `${progress * 100}%` }}
          />
        </div>
      )}
    </div>
  )
}

/* @keyframes wave { from { transform: scaleY(0.4); } to { transform: scaleY(1); } } */
```

If you only have “job started” with no progress: show **elapsed time** + cancel, not a lying progress bar.

### 3d. Streaming tokens (real LLM output)

Do **not** fake-type real tokens (double animation). Stream as it arrives; paint smoothly:

1. Buffer tokens in a ref  
2. Flush to React state every ~50–100ms (not every token)  
3. Optional blinking caret while `isStreaming`  
4. Virtualize long threads  

Refs: [MacArthur / TypeIt stream notes](https://macarthur.me/posts/streaming-text-with-typeit), Sam Selikoff stream demos, open-webui for production chat patterns.

```tsx
// caret only — text itself updates from stream buffer
export function StreamCaret({ on }: { on: boolean }) {
  if (!on) return null
  return (
    <span
      className="ml-0.5 inline-block h-[1em] w-[2px] translate-y-0.5 bg-current"
      style={{ animation: 'caret 1s step-end infinite' }}
      aria-hidden
    />
  )
}
/* @keyframes caret { 50% { opacity: 0 } } */
```

### 3e. Multi-step job (deploy, pipeline, long tool run)

```tsx
type Step = { id: string; label: string; status: 'done' | 'active' | 'pending' | 'error' }

export function StepWait({ steps }: { steps: Step[] }) {
  return (
    <ol className="space-y-2" aria-live="polite">
      {steps.map((s) => (
        <li key={s.id} className="flex items-center gap-2 text-sm">
          <span aria-hidden>
            {s.status === 'done' && '✓'}
            {s.status === 'active' && '◉'} {/* pulse via CSS */}
            {s.status === 'pending' && '○'}
            {s.status === 'error' && '!'}
          </span>
          <span className={s.status === 'pending' ? 'text-zinc-400' : ''}>{s.label}</span>
        </li>
      ))}
    </ol>
  )
}
```

Active step: soft pulse. Done: check. Never animate completed steps again.

### 3f. Button pending (short wait)

```tsx
<button disabled={pending} className="inline-flex items-center gap-2">
  {pending && <span className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-current border-r-transparent" />}
  {pending ? 'Saving…' : 'Save'}
</button>
```

Keep button size stable (min-width) so layout doesn’t jump.

---

## 4. Accessibility (required)

| Rule | How |
|---|---|
| Announce wait | `aria-busy="true"` on the region; `aria-live="polite"` for phase text |
| Don’t spam live region | Update phase on **change**, not every frame |
| Reduced motion | Dots → static; bars → static height; keep status **text** |
| Cancel | Long waits need Escape / Cancel button when possible |
| Focus | Don’t trap focus in a decorative spinner |

---

## 5. Sources (waiting-specific)

### Craft / UX
- [Smashing — Animated progress indicators](https://www.smashingmagazine.com/2016/12/best-practices-for-animated-progress-indicators/) — loop vs % vs skeleton by duration  
- [Nielsen Norman — skeleton screens](https://www.nngroup.com/articles/skeleton-screens/) (search if URL moves)  
- Apple HIG — progress indicators; respond continuously  

### Components to steal from
- [shadcn Skeleton](https://ui.shadcn.com/docs/components/skeleton)  
- [shadcn Spinner / Progress](https://ui.shadcn.com/docs/components) when present  
- [Sonner](https://sonner.emilkowal.ski/) — loading toasts that feel finished  
- GetStream / chat SDKs — [typing indicator patterns](https://getstream.io/chat/docs/sdk/react/guides/customization/typing-indicator/)  
- Vercel AI SDK / AI Elements — chat message + tool status UX (when in stack)  
- Open WebUI — real-world streaming chat reference  

### Streaming / typing
- [Streaming text with TypeIt (React)](https://macarthur.me/posts/streaming-text-with-typeit)  
- Buffer + rAF/interval flush (community pattern; avoid setState per token)  

### Catalogs for *delight* waits (steal 1, don’t dump)
- Magic UI / Aceternity — text shimmer, beam borders (hero only, not every row)  
- React Bits — loaders section  
- Lottie — “thinking orb” only for rare delight, not form submit  

### What not to use for wait UX
- **react-bootstrap** spinner alone — fine for admin; not “exciting”  
- Fake 0→100% bars that jump to 100 on complete — feels broken  
- Infinite full-page spinners for known layouts  

---

## 6. Anti-slop for waiting

| Boring | Better |
|---|---|
| Centered grey spinner forever | Skeleton of final UI |
| “Loading…” for 40s | Phase: thinking → tool → writing |
| Spinner during transcription | Waveform + % or elapsed |
| Typewriter on real token stream | Live stream + caret |
| Rainbow indeterminate bar | Brand accent, one motion language |
| Spinner on every table cell | One region skeleton |

---

## 7. Checklist before shipping a wait UI

- [ ] Duration bucket chosen (skeleton / status / progress)  
- [ ] Copy advances or shows elapsed after ~5–8s  
- [ ] `aria-busy` + live region  
- [ ] Reduced-motion path keeps meaning  
- [ ] Cancel / stop if job can hang  
- [ ] No layout jump (reserved height)  
- [ ] Exit: content replaces wait with short fade (≤200ms), not a second spinner  
