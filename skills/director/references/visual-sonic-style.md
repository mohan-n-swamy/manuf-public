# Visual & Sonic Style Discipline

Brand tokens, logo SHA lock, contrast floors, sound-design curve, VO cadence, and banned visual/copy tells.

## 1. Brand Token Binding

Every film locks to **one** verified token source in its treatment before coding starts.

| Product / Context | Token Source | Key Palette (Verified) | Typeface |
|---|---|---|---|
| **Product Film** (any brand/theme) | Your project's `DESIGN.md` or `tokens.css` | Follow verified dark/light surface, ink, muted, and single accent tokens | Local `@font-face` webfonts in `assets/fonts/` |

- **One accent rule:** ration the primary orange accent (`#f26b1d` / `#D95A2B`) for current stage, key numeral, active marker, or cut wipe. Do not flood whole scenes in orange.
- **No unverified shades:** do not invent gradients, tints, or dark-navy themes outside the locked token file.
- **Local `@font-face` fallbacks:** always bundle `.woff2` / `.ttf` fonts locally in `assets/fonts/` so headless Chromium renders identically offline (avoid DejaVu fallback drift).

## 2. Contrast & Legibility Floors

- Body & caption text vs background: **`>= 4.5:1`** (prefer **`>= 7:1`** for burned-in subtitles on a near-opaque pill).
- Large headings (`>= 48 px`): **`>= 3.0:1`**.
- Film-authored text floor: **`>= 28 px`** at `1920x1080` everywhere (captions, credits, labels, sample-view tags).
- Sample / prod data hygiene: **zero real `₹` amounts, zero personal emails/phone numbers, zero customer names** inside captured screenshots unless explicitly cleared for external publication.

## 3. Canonical Logo SHA-256 Lock

- Every logo rendered in a film MUST be matched by **exact SHA-256** against its canonical file.
- **Derivatives are flagged.** If a film creates an outlined SVG (for example because a live `<text>` font falls back to DejaVu Sans in headless Chromium), the treatment must:
  1. Explicitly record the canonical SHA and the derivative SHA.
  2. Document proof of visual equivalence against the canonical file rendered with the real font.
  3. Prefer fixing font loading (`@font-face` local `.ttf`/`.woff2` inside the HTML/SVG environment) so the canonical file itself is used, unless the owner explicitly signs off on the outlined derivative.
- **Canonical SHA Lock:** record the exact `sha256sum` of every logo or mark rendered by the film in `DIRECTOR-TREATMENT.md` and pass `--canonical-sha` to `treatment-check.py`.
- **Example (`manuf-public` mark):** `203b12cddd130826451f33978ffe4ead78bc344aee104d86e4096a486c1767ec`
- **Legacy logo ban:** zero placeholder or unapproved legacy logo marks.

## 4. Sound-Design Energy Curve

| Act | Music level (relative) | Sound design |
|---|---|---|
| **Open (Hook)** | Low/taut bed entering cleanly | Subtle hit/tick on frame 0–0.8 s hook numeral |
| **Reveal / Walkthrough** | Steady ducked under VO (`~0.16–0.20`), lifted slightly in gaps (`~0.26–0.30`) | Clean UI transition ticks (optional, restrained); never cartoon whooshes |
| **Proof Build** | Gradual rhythmic presence | Soft click/shutter only on real actions (e.g., tab switch, photo capture) |
| **Payoff Surge / Close** | Swell (`~0.36–0.42`) timed to land on the product URL | Stepped fade to clean silence over last `1.5–2.5 s` (no hard chop) |

- **Loudness targets:** `-14 LUFS` integrated (`±0.5 LUFS`), true peak **`<= -1.0 dBTP`**, stereo `44.1 kHz` or `48 kHz`.
- **EQ carving:** dip `220 Hz` and `1.7 kHz` slightly on music bed so male baritone VO sits cleanly without cranking music down to zero.
- **Leading silence (`/demo-cut` lift):** measure every VO and SFX clip with FFmpeg (`silencedetect`). Trim unexpected leading silence (`> 80 ms` on VO/SFX, note music intro offset explicitly) so hits align to the intended frame.
- **Licence check:** record music source and licence status in the treatment. Credit + QR code is NOT a commercial sync licence — mark internal-only if unlicensed.

## 5. Voiceover (VO) Cadence

- **Example standing direction:** deep, sonorous, substantial male baritone; grounded, calm, weighty; **slow and unhurried** (`speed 0.85–0.90`, high stability `0.55–0.60`, restrained style `0.12–0.15`). Never hypey, rushed, or breathy.
- Keep spoken scripts tight (~**1.3–1.6 words/second** including pauses -> ~80–100 words/min). Let silence carry real UI shots.
- Sync subtitles (`.srt` + burned-in captions) directly to measured speech onsets (`silencedetect`), never linear word estimates.

## 6. Hard Banned List (Visual, Motion, Copy)

| Category | Banned items |
|---|---|
| **Visuals / Effects** | 3D scenes/turntables/floating laptops, neon glows, `box-shadow` halos, particles, purple/blue mesh gradients, `radial-gradient`/`conic-gradient` backdrops, stock "AI" imagery or generated avatars replacing real screens |
| **Motion** | Kinetic-type slop (bouncing/spinning every word), gratuitous shake/zoom pumps, `repeat: -1` ambient loops, fade-to-black dead gaps between scenes |
| **Logos / UI** | Unapproved/legacy placeholder logos (`legacy-mark`, `placeholder-logo`), stale screenshots from older commits, re-typed mock UI pretending to be the app, film-made fake buttons layered over screenshots |
| **Copy / Buzzwords** | `unlock`, `seamless`, `supercharge`, `game-changer`, `effortless`, `revolutionize`, `next-level`, `AI-powered` (unless literally true & necessary), unverified role counts (e.g., `24 roles` when Darwinbox syncs `20`), em-dash overuse |
| **Framing** | Desktop screens `< 1152 px` wide (`< 60%` width), UI body text `< 12 px` effective, film-authored text `< 28 px`, missing mobile shots when the product ships mobile (without recorded exception) |
