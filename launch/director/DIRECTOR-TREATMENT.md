# Director's Treatment — `manuf` v2.0 Launch Film (Recut to *Industrial Cinematic*, 72s)

- **Status:** Approved for self-contained open-source build (Gate 1 checked)
- **Engine:** HyperFrames (HTML + GSAP, `1920x1080`, `30 fps`)
- **Canvas:** 1920x1080, 30 fps
- **Planned runtime:** 72.0 s (2160 frames @ 30 fps) — locked frame-exact to Kevin MacLeod's *Industrial Cinematic* (`152.80–224.80 s`, 105 BPM)
- **Target deploy SHA (screens):** `1c3cef4`
- **Storyline lineage:** Recut of editorial film replacing synthetic Python beeps with a real mastered CC-BY 4.0 orchestral/percussive track (`Industrial Cinematic`, 105 BPM), snapping every visual hit, wall smash, honesty valley, rapid montage, and final resolve straight to real studio drum peaks
- **Mobile coverage:** Mobile exception: developer CLI, spec folder, and GitHub documentation workflow (desktop-first 16:9 boards)

## 1. Governing Concept & Narrative Arc

- **One-line promise:** One zero-dependency 6-stage assembly line keeps humans and AI coding agents honest from Working Backwards PR/FAQ to DMAIC proof and launch.
- **Hook (0–6.55 s):** Quiet twilight studio window (`s01-open-desk.jpg`) over pulsing dark bass (`152.80–159.35 s`) — *"Still shipping on vibes?"*
- **Stronger open rationale:** Builds anticipation into the track's real whoosh riser (`164.8–165.85 s`), slamming `manuf v2.0` onto the studio explosion hit at `13.05 s` (`@165.85 s`).
- **Stronger close rationale:** Returns to the same twilight window (`s01-open-desk.jpg`) right on the final `65.40 s` (`@218.20 s`) impact peak, holding `bash scripts/demo.sh` + MIT + CC-BY 4.0 music credit steady across the natural reverb decay (`3.8 s` hold).
- **Tone & restraint:** Warm editorial craft paired with dry engineering honesty; zero hype words, zero unproved comparative percentage claims.

## 2. Visual & Sonic Style Lock

- **Token source:** `specs/001-manuf-v2/design/TASTE-BRIEF.md`
- **Palette tokens:**
  - Warm cream ground / card / ink / muted: `#FBF3E4`, `#FFFFFF`, `#1A1715`, `#4E463E`
  - Dark obsidian / twilight ground / ink / muted: `#0D0B0A`, `#161D24`, `#F6EFE4`, `#A89F93`
  - Accent (one accent rule): `#D95A2B` (coral-vermilion — marker tip, sledgehammer head, station dot, active rule)
- **Typography:** Fraunces (display serif 400–800), Lora (editorial serif 400–700 + italic), Inter (UI/mono companion); local SIL OFL `@font-face` files in `launch/video/assets/fonts/`
- **Film-authored text floor:** `>= 28 px` at `1920x1080`
- **Logo lock (SHA-256):**
  - Primary product logo canonical path: `launch/video/assets/brand/manuf-mark.svg`
  - Canonical logo SHA-256: `203b12cddd130826451f33978ffe4ead78bc344aee104d86e4096a486c1767ec`
  - Recurring mascot `mohan` locked to single-reference riso sheet (explicit owner permission for public repo)
- **Device framing lock:**
  - Desktop board capture CSS size: `1440x900` (`overview.png`, `workflow.png`)
  - Desktop hero rendered width: `>= 1180 px` (`>= 61%` of `1920`) | crisp hairline frame (`<= 4 px`)
  - Mobile capture CSS size: n/a (Mobile exception: developer CLI & GitHub workflow)
- **Sound & VO direction:**
  - VO voice & cadence: Instrumental editorial cut with synced SRT captions (zero synthetic TTS)
  - Music bed & licence status: `"Industrial Cinematic"` — Kevin MacLeod (`incompetech.com`), CC-BY 4.0 (`launch/video/assets/audio/score-industrial.mp3`, `152.80–224.80 s`, `royalty-free-verified`, `launch/MUSIC-LICENCE.md`)
  - Energy curve: quiet pulse (`0–6.55`) -> riser (`6.55–13.05`) -> `@165.85` title hit (`13.05`) -> 105 BPM 6-station groove (`18.50–27.00`) -> overview push (`27.00–30.50`) -> `@183.30` smash drop (`30.50–39.25`) -> `@192.05` workflow proof (`39.25–47.70`) -> `--only` hits (`47.70–52.35`) -> `-7 dB` dipped honesty valley (`52.35–58.05`) -> quiet breath (`58.05–61.05`) -> `@213.85` peak `1.00` 6-stage montage (`61.05–65.40`) -> `@218.20` final resolve + reverb decay (`65.40–72.00`)
  - Loudness target: `-14.0 LUFS`, `<= -1.0 dBTP` (measured `-14.0 LUFS`, `-1.1 dBTP`)
- **Banned list:** 3D scenes/turntables, neon glows, purple mesh gradients, buzzwords (`unlock`, `seamless`, `supercharge`, `game-changer`, `effortless`), stock AI imagery, employer/coworker names or logos, fake UI buttons, unproved `%` hero numbers.

## 3. Shot-by-Shot Beat Sheet

| Beat | Timecode | Duration | Purpose | On-Screen Text | Visual / Layout | Render Width px | Surface | Screen Source | Camera Move | Transition | Sound (Track Time) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B01 | 0.0–3.0 | 3.0 s | Hook | "Still shipping on vibes?" | `s01-open-desk.jpg` twilight window hook | 1920 | none | `assets/illo/s01-open-desk.jpg` | slow push | cut | pulse (`152.80 s`) |
| B01b | 3.0–6.55 | 3.55 s | Bookend Open | "Every big build hits the same three traps." | `s01-open-desk.jpg` twilight hold | 1920 | none | `assets/illo/s01-open-desk.jpg` | slow push | cut | pulse (`155.80 s`) |
| B02 | 6.55–13.05 | 6.50 s | The Trap | "Specs bloat. / Steps pile up. / Claims skip proof." | `s02-paper-chaos.jpg` + Fraunces stack | 1920 | none | `assets/illo/s02-paper-chaos.jpg` | subtle drift | cut | riser (`159.35–165.85 s`) |
| B03 | 13.05–18.50 | 5.45 s | Title Reveal | "manuf v2.0 / One 6-stage assembly line." | Obsidian title + coral rule | 1920 | none | none (title) | settle zoom | hard hit | explosion (`@165.85 s`, pk 0.82) |
| B04 | 18.50–27.00 | 8.50 s | Assembly Line | "Six stages. Fourteen manuals." | `s04-assembly.jpg` + 6 pills (`1.14 s` / 2 beats) | 1920 | none | `assets/illo/s04-assembly.jpg` | slow pan | beat pop | 105 BPM groove (`@171.30 s`) |
| B05 | 27.00–30.50 | 3.50 s | Real Overview | "Shape · Cut · Build · Field · Prove · Launch" | Framed `overview.png` (`1260px`) | 1260 | desktop | `assets/screens/overview.png` | gentle push | quick cut | tension (`@179.80 s`) |
| B06 | 30.50–39.25 | 8.75 s | Cut Bloat Hit | "Cut bloat before you build. / Delete steps." | `s05-smash-wall.jpg` coral flash + recoil | 1920 | none | `assets/illo/s05-smash-wall.jpg` | recoil + push | hard flash | smash drop (`@183.30 s`, pk 0.81) |
| B07 | 39.25–47.70 | 8.45 s | Real CLI Proof | "Gates that block bad receipts and unproved % claims." | Framed `workflow.png` (`1280px`) | 1280 | desktop | `assets/screens/workflow.png` | slow push | cut | peak groove (`@192.05 s`, pk 0.89) |
| B08 | 47.70–52.35 | 4.65 s | Single-Station Polish | "Need just one check? Run --only." | Dark terminal card (`MANUAL` / `PENDING`) | 1440 | none | none (CLI card) | crisp reveal | cut | punch groove (`@200.50 s`, pk 0.80) |
| B09 | 52.35–58.05 | 5.70 s | Honesty Valley | "N_post = 0 today. / Baseline pending. Zero fake %." | Obsidian minimalist dual-card hold | 1920 | none | none (valley) | gentle fades | `-7 dB` dip | dipped bed (`205.15–210.85 s`) |
| B10 | 58.05–61.05 | 3.00 s | Handover | "Ready for any team or AI agent. MIT License." | `s07-calm-handover.jpg` | 1920 | none | `assets/illo/s07-calm-handover.jpg` | slow drift | swell | natural breath (`210.85–213.85 s`) |
| B11 | 61.05–65.40 | 4.35 s | Climax Montage | "PR/FAQ · cut.py · Rigor · qa-walk · dmaic · launch" | 6 rapid cards (`0.725 s` each) | 1920 | none | mixed | punch-in | rapid cuts | track peak (`@213.85 s`, pk 1.00) |
| B12 | 65.40–72.00 | 6.60 s | Bookend Close | "bash scripts/demo.sh / github.com/mohan-n-swamy/manuf-public" | `s01-open-desk.jpg` + MIT + CC-BY credit | 1920 | none | `assets/illo/s01-open-desk.jpg` | slow pull -> hold | decay fade | final hit (`@218.20 s`, pk 0.92) |

## 4. Open Decisions & Capture Readiness

- AI-assisted editorial risograph illustrations (`launch/video/assets/illo/*.jpg`) created using an owner-locked mascot reference sheet (explicit owner consent for `manuf-public`).
- Keep `launch/video/manuf-launch-web.mp4 <= 15 MB` (`H.264 yuv420p`, `+faststart`, `-14.0 LUFS`).

## Next actions
- [ ] Re-render 72s film locked to *Industrial Cinematic*, pass Gate 1 + Gate 2 + preflight, push to `manuf-public` | owner: Maintainer | due: 2026-12-26 | proof: `launch/video/manuf-launch-web.mp4` (`<= 15 MB`) and contact sheet inspected
