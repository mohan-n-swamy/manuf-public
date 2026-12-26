# Director's Treatment — `manuf` v2.0 Launch Film (Editorial Cut)

- **Status:** Approved for self-contained open-source build (Gate 1 checked)
- **Engine:** HyperFrames (HTML + GSAP, `1920x1080`, `30 fps`)
- **Canvas:** 1920x1080, 30 fps
- **Planned runtime:** 68.0 s (2040 frames @ 30 fps) — set by story beats, comfortable reading holds, and musical resolve
- **Target deploy SHA (screens):** `initial-public-v2`
- **Storyline lineage:** Original editorial film combining quiet midnight bookend, risograph `mohan` mascot scenes performing the 6-stage line, real rendered boards (`overview.png`, `workflow.png`), CLI proof, and a near-silent obsidian honesty valley before resolve
- **Mobile coverage:** Mobile exception: developer CLI, spec folder, and GitHub documentation workflow (desktop-first 16:9 boards)

## 1. Governing Concept & Narrative Arc

- **One-line promise:** One zero-dependency 6-stage assembly line keeps humans and AI coding agents honest from Working Backwards PR/FAQ to DMAIC proof and launch.
- **Hook (0–6.5 s):** Quiet twilight studio window (`s01-open-desk.jpg`) — `mohan` at his desk with glowing coral marker: *"Still shipping on vibes?"* Never a blank logo fade.
- **Stronger open rationale:** Opens in the emotional world of the builder before introducing any tool name, then cuts sharply to the concrete paper-chaos trap (`s02-paper-chaos.jpg`).
- **Stronger close rationale:** Returns to the same twilight window (`s01-open-desk.jpg`) as a calm bookend after the honest `N_post = 0` valley and calm handover, landing `bash scripts/demo.sh` + MIT License with a `>= 4.0 s` readable tail hold on a warm resolving fifth chord.
- **Tone & restraint:** Warm editorial craft paired with dry engineering honesty; zero hype words, zero unproved comparative percentage claims.

## 2. Visual & Sonic Style Lock

- **Token source:** `specs/001-manuf-v2/design/TASTE-BRIEF.md`
- **Palette tokens:**
  - Warm cream ground / card / ink / muted: `#FBF3E4`, `#FFFFFF`, `#1A1715`, `#4E463E`
  - Dark obsidian / twilight ground / ink / muted: `#0D0B0A`, `#161D24`, `#F6EFE4`, `#A89F93`
  - Accent (one accent rule): `#D95A2B` (coral-vermilion — marker tip, sledgehammer head, station dot, active rule)
- **Typography:** Fraunces (display serif 400–800), Lora (editorial serif 400–700 + italic), Inter (UI/mono companion); local SIL OFL `@font-face` files in `launch/video/assets/fonts/` — zero remote font hotlinks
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
  - VO voice & cadence: Instrumental editorial cut with synced SRT captions (no synthetic TTS robotic voice)
  - Music bed & licence status: Original pure-stdlib synthesized cinematic percussion + ambient score (`launch/video/compose_score.py`), `royalty-free-verified` (`launch/MUSIC-LICENCE.md`)
  - Energy curve: nocturnal chimes open -> ticking rimshots -> sub title hit -> 6-station groove -> massive wall-smash hit at `28.5 s` -> driving proof pulse -> near-silent heartbeat valley (`46.0–52.0 s`) -> rapid 6-station climax montage (`56.5–60.0 s`) -> warm resolve & stepped fade (`60.0–68.0 s`)
  - Loudness target: `-14 LUFS`, `<= -1.0 dBTP`
- **Banned list:** 3D scenes/turntables, neon glows, purple mesh gradients, buzzwords (`unlock`, `seamless`, `supercharge`, `game-changer`, `effortless`), stock AI imagery, employer/coworker names or logos, fake UI buttons, unproved `%` hero numbers.

## 3. Shot-by-Shot Beat Sheet

| Beat | Timecode | Duration | Purpose | On-Screen Text | Visual / Layout | Render Width px | Surface | Screen Source | Camera Move | Transition | Sound |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B01 | 0.0–3.0 | 3.0 s | Hook | "Still shipping on vibes?" | `s01-open-desk.jpg` twilight window hook | 1920 | none | `assets/illo/s01-open-desk.jpg` | slow push 1.0->1.02 | cut | nocturnal pad + chimes |
| B01b | 3.0–6.5 | 3.5 s | Bookend Open | "Every big build hits the same three traps." | `s01-open-desk.jpg` twilight window hold | 1920 | none | `assets/illo/s01-open-desk.jpg` | slow push 1.02->1.04 | cut | soft chimes |
| B02 | 6.5–13.5 | 7.0 s | The Trap | "Specs bloat. / Steps pile up. / Claims skip proof." | `s02-paper-chaos.jpg` left, Fraunces stack right | 1920 | none | `assets/illo/s02-paper-chaos.jpg` | subtle drift 1.0->1.03 | cut | ticking rimshots + riser |
| B03 | 13.5–18.0 | 4.5 s | Title Reveal | "manuf v2.0 / One 6-stage assembly line. Zero dependencies." | Obsidian title card + coral rule spark | 1920 | none | none (title) | settle zoom | cut + breath | sub taiko impact |
| B04 | 18.0–25.0 | 7.0 s | Assembly Line | "Six stages. Fourteen craft manuals." | `s04-assembly.jpg` + numbered station pills | 1920 | none | `assets/illo/s04-assembly.jpg` | slow pan 1.0->1.03 | coral dot pop | grounded pulse groove |
| B05 | 25.0–28.5 | 3.5 s | Real Overview | "Shape · Cut · Build · Field · Prove · Launch" | Framed `overview.png` (`1260px`) on cream | 1260 | desktop | `assets/screens/overview.png` | gentle push 1.0->1.025 | quick cut | rising snare + riser |
| B06 | 28.5–34.5 | 6.0 s | Cut Bloat Hit | "Cut bloat before you build. / Delete steps. Kill checkbox theater." | `s05-smash-wall.jpg` coral flash + recoil | 1920 | none | `assets/illo/s05-smash-wall.jpg` | recoil 1.07->1.0->1.025 | hard cut + flash | sledgehammer impact + stomp |
| B07 | 34.5–41.0 | 6.5 s | Real CLI Proof | "Gates that block bad receipts and unproved % claims." | Framed `workflow.png` (`1280px`) on dark slate | 1280 | desktop | `assets/screens/workflow.png` | slow push | cut | driving bass + rimshots |
| B08 | 41.0–46.0 | 5.0 s | Single-Station Polish | "Need just one check? Run --only." | Dark terminal card cycling `--only security`, `ponytail`, `dmaic` | 1440 | none | none (CLI card) | crisp line reveal | cut | tight percussive groove |
| B09 | 46.0–52.0 | 6.0 s | Honesty Valley | "The honest part: N_post = 0 today. / Baseline pending. Zero fake %." | Obsidian minimalist dual-card hold | 1920 | none | none (valley) | gentle fade holds | quiet drop | heartbeat + silence |
| B10 | 52.0–56.5 | 4.5 s | Handover | "Ready for any team or AI agent. / Zero API keys. MIT License." | `s07-calm-handover.jpg` right, copy left | 1920 | none | `assets/illo/s07-calm-handover.jpg` | slow drift | swell | rising pad + taiko |
| B11 | 56.5–60.0 | 3.5 s | Climax Montage | "PR/FAQ · cut.py · Rigor · qa-walk · dmaic · launch" | 6 rapid-fire stage cards (`0.55s` each) | 1920 | none | mixed boards + illo | punch-in | rapid cuts | accelerando drum burst |
| B12 | 60.0–68.0 | 8.0 s | Bookend Close | "bash scripts/demo.sh / github.com/mohan-n-swamy/manuf-public" | `s01-open-desk.jpg` twilight return + clean QR/URL (`>=4s` hold) | 1920 | none | `assets/illo/s01-open-desk.jpg` | slow pull -> hold | stepped fade | resolve taiko + fifth chord |

## 4. Open Decisions & Capture Readiness

- AI-assisted editorial risograph illustrations (`launch/video/assets/illo/*.jpg`) created using an owner-locked mascot reference sheet (explicit owner consent for `manuf-public`; not photographs) and inspected visually before HyperFrames render.
- Keep `launch/video/manuf-launch-web.mp4 <= 15 MB` (`H.264 yuv420p`, `+faststart`, `-14 LUFS`).

## Next actions
- [ ] Inspect generated `mohan` illo frames, render HyperFrames MP4, and pass Gate 2 `directors-cut.py` | owner: Maintainer | due: 2026-12-26 | proof: `launch/video/manuf-launch-web.mp4` (`<= 15 MB`) and contact sheet inspected