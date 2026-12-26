# Director's Treatment — <Film Title>

- **Status:** Draft (Gate 1 pending owner approval)
- **Engine:** HyperFrames (HTML + GSAP) <!-- or Remotion (personal / <=3-person org only) -->
- **Canvas:** 1920x1080, 30 fps
- **Planned runtime:** <N.N> s (<frames> frames @ 30 fps) — set by story and readable holds (no default 90 s cap)
- **Target deploy SHA (screens):** `<sha>`
- **Storyline lineage:** <source cut kept/refined and why>
- **Mobile coverage:** required (desktop + mobile) <!-- OR: Mobile exception: <reason> -->

## 1. Governing Concept & Narrative Arc

- **One-line promise:** <what the viewer remembers>
- **Hook (0–3 s):** <concrete stake, number, or real product visual — never a logo fade>
- **Stronger open rationale:** <why frame 0–90 hooks immediately>
- **Stronger close rationale:** <how payoff echoes hook and lands URL on music surge with >=2.0 s tail hold>
- **Tone & restraint:** <e.g., calm operational authority; no blame hooks>

## 2. Visual & Sonic Style Lock

- **Token source:** `<exact path to tokens.css or DESIGN.md>`
- **Palette tokens:**
  - Dark ground / card / line / ink / muted: `<hex list>`
  - Light ground / card / line / ink / muted: `<hex list>`
  - Accent (one accent rule): `<hex>`
- **Typography:** Headings `<family weights>`, Body `<family weights>`, local `@font-face` files in `assets/fonts/`
- **Film-authored text floor:** `>= 28 px` at `1920x1080`
- **Logo lock (SHA-256):**
  - Primary product logo canonical path: `<path>`
  - Canonical logo SHA-256: `<64-hex sha256>`
  - Derivative logo (if any): none <!-- if used, record path, SHA-256, equivalence proof, and approval status -->
  - Org/partner logo canonical SHA-256: `<64-hex sha256>`
- **Device framing lock:**
  - Desktop capture CSS size: `1440x900` (`@2x` = `2880x1800`)
  - Desktop hero min rendered width: `>= 1152 px` (`>= 60%` of `1920`) | effective UI body px `>= 12 px`
  - Mobile capture CSS size: `390x844` (`@2x` = `780x1688`)
  - Mobile min rendered width: `>= 360 px` single (`>= 320 px` pair) | effective UI body px `>= 13 px`
  - Device bezel: thin flat hairline (`<= 14 px`), no 3D tilted mockups
- **Sound & VO direction:**
  - VO voice & cadence: `<voice, speed, pauses>`
  - Music bed & licence status: `<track, offset, surge timestamp, internal-only or sync-licensed>`
  - Energy curve: `<open -> build -> payoff surge -> stepped fade>`
  - Loudness target: `-14 LUFS`, `<= -1.0 dBTP`
- **Banned list:** 3D scenes/turntables, neon glows, `box-shadow` halos, particles, purple/blue mesh gradients, stock AI imagery, kinetic-type slop, buzzwords (`unlock`, `seamless`, `supercharge`, `game-changer`, `effortless`), stale UI/colours, unapproved/placeholder logos (`legacy-mark`, `placeholder-logo`), film-made fake UI buttons, real prod `₹` amounts or personal names.

## 3. Shot-by-Shot Beat Sheet

| Beat | Timecode | Duration | Purpose | VO Line | On-Screen Text | Visual / Layout | Screen Source | Surface | Render Width px | Effective UI px | Camera Move | Transition | Sound |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B01 | 0.0–3.0 | 3.0 s | Hook | "<line>" | "<short text>" | <layout> | none (type hook) | none | n/a | n/a | <move> | cut | <sound> |
| B02 | 3.0–10.0 | 7.0 s | Reveal | "<line>" | "<short text>" | <layout> | `assets/screens/home-desk.png` | desktop | 1280 | 13.3 | <move> | orange wipe | <sound> |
| B03 | 10.0–17.0 | 7.0 s | Proof | "<line>" | "<short text>" | <layout> | `assets/screens/tasks-mobile.png` | mobile | 390 | 15.0 | <move> | shared-anchor | <sound> |
| B04 | 17.0–24.0 | 7.0 s | Close / Payoff | "<line>" | "<url + lockup>" | <layout> | none (end card) | none | n/a | n/a | static hold >=2 s | stepped fade | surge + fade |

## 4. Open Decisions & Capture Readiness

- <List any pending asset/cookie/SHA/approval items>

## Next actions
- [ ] Approve treatment and confirm capture target SHA | owner: Owner | due: YYYY-MM-DD | proof: approval reply
