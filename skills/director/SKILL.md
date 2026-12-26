---
name: director
description: "Video director, stylist, and anti-slop gate for product launch and explainer films (HyperFrames default for commercial orgs, Remotion for personal or up to 3-person). Covers story arc, pacing, desktop+mobile device framing, visual/sonic style lock, Gate 1 (Director's Treatment checker), Gate 2 (Director's Cut rubric + FFmpeg /demo-cut QA), and the learn-taste loop. Triggers: /director, director treatment, storyboard this video, direct this film, video style lock, director's cut, review this launch video. SKIP WHEN: static UI screen design (use auteur); wiki hero image (use visual)."
argument-hint: "[film or video project path]"
pillar: efficiency
allowed-tools: Bash(python3:*), Bash(ffmpeg:*), Bash(ffprobe:*)
---

# director — art direction, story, framing, and QA for product films

`director` is to motion and product films what `auteur` is to UI: narrative discipline, pacing, framing grammar, brand/logo lock, sound curve, and deterministic pass/fail gates — not just technical render checks.

> **Engine neutrality.** `director` directs the film; it does not replace the engine. Default to **HyperFrames** (HTML + GSAP) for Your Org and any commercial org with >3 people (Remotion requires a paid company licence above 3 people). Use **Remotion** only for personal, book, LinkedIn, AI-class, or <=3-person org videos. Read `~/notes/wiki/rig/ui-motion-video-stack.md` before writing video code.

> **Hard rule on existing films.** When directing an existing film project, write treatments, storyboards, capture plans, and cut reports into `director/` without modifying compositions, audio, or renders until the treatment passes Gate 1 and the owner approves it.

## Stage Router (Load by Stage)

| Stage | Mandatory Reference / Template / Script |
|---|---|
| 1. Story, hook, pacing, holds, runtime | Read `references/narrative-rhythm.md` |
| 2. Camera, desktop + mobile framing, legibility, crops, transitions | Read `references/camera-framing.md` |
| 3. Colour tokens, typography, canonical logo SHA lock, sound curve, VO cadence, bans | Read `references/visual-sonic-style.md` (and your project's `DESIGN.md` / `tokens.css`) |
| 4. **Gate 1 — Pre-production Director's Treatment** (required BEFORE any frame is coded) | Copy `templates/DIRECTOR-TREATMENT.md` -> run `python3 scripts/treatment-check.py <treatment.md>` |
| 5. **Build** (only after Gate 1 passes + owner approves) | Load `hyperframes` (commercial org default) or `remotion-best-practices` (personal/<=3-person) |
| 6. **Gate 2 — Director's Cut anti-slop rubric + `/demo-cut` QA** (on rendered MP4) | Read `references/directors-cut-rubric.md` -> run `python3 scripts/directors-cut.py --video <film.mp4> --treatment <treatment.md> --out <dir>` |
| 7. **Learn-taste loop** (record explicit owner corrections) | Read `references/learn-taste.md` (write new rules ONLY with explicit owner approval) |

## Workflow (End-to-End)

1. **Discover real source assets first.** Inventory real product screens (desktop AND mobile if the product ships both), canonical logos (verify SHA-256), existing VO/music, and brand tokens. Never fake UI screens or invent product numbers.
2. **Draft Gate 1 Treatment** using `templates/DIRECTOR-TREATMENT.md`. Record the runtime chosen by the story (no arbitrary 90 s cap), beat-by-beat shot table, style lock, device framing math, and banned list.
3. **Run Gate 1 checker:**
   ```bash
   python3 <skills-dir>/director/scripts/treatment-check.py director/DIRECTOR-TREATMENT.md
   ```
   Exit `0` = ready for owner review. Exit `1` = fix every reported FAIL before touching composition code.
4. **Stop for approval on new/recut treatments.** Present the treatment, storyboard frames/contact sheet, and capture plan to the owner. Only after approval does the build session capture screens and edit compositions.
5. **Capture fresh screens read-only** at target resolution (`1440x900 @2x` = `2880x1800` desktop; `390x844 @2x` = `780x1688` mobile), guarded by expected deploy SHA and distinct-hash checks. Re-detect crop coordinates per recording/capture.
6. **Build with the engine** (`hyperframes` or `remotion-*`). Shared-anchor transitions over real screenshots; never re-typed UI text; never tween `display`/`visibility`/`autoAlpha` on HyperFrames `.clip` elements.
7. **Run Gate 2 Director's Cut:**
   ```bash
   python3 <skills-dir>/director/scripts/directors-cut.py \
     --video path/to/film.mp4 \
     --treatment director/DIRECTOR-TREATMENT.md \
     --out director/qa-run \
     --brand-dir path/to/assets/brand \
     --audio-dir path/to/assets/audio
   ```
   Inspect the generated contact sheet, 3-crop strip, hold-identity diff, leading-silence report, and PASS/FAIL table by eye. Fix failures before delivery.
8. **Update `references/learn-taste.md`** only when the owner gives an explicit correction that should become a standing rule, AND approves writing it.

## Non-Negotiable Principles

- **Show real things from their source.** Real product screens (desktop + mobile when shipped), canonical logo by SHA-256, verified UI tokens. No fake mockups dressed up as live product.
- **No default 90 s cap.** Runtime follows the story and readable hold times. Cutting a screen below reading time to hit an arbitrary clock creates slop.
- **A check beats a sentence.** Every taste rule that can be checked deterministically lives in `treatment-check.py` or `directors-cut.py` and exits non-zero on failure.
- **Paired `/demo-cut` QA.** Contact sheets (0.5 s step), 3-crop legibility test (`1.2x`/`1.6x`/`2.0x`), decoded-frame end-hold check including the final frame, and audio leading-silence measurement run directly via FFmpeg (no Remotion dependency).
- **One resource-safe step at a time.** On constrained hosts, check `uptime` and `free -h` before rendering or decoding full videos; avoid unbounded parallel renders.
