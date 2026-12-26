<!-- rigor: small -->
# Launch Video Orchestration (Thin Wrapper Over `/director` + `/hyperframes`)

`/director` owns story arc, Gate 1 Treatment, framing, and Gate 2 `/demo-cut` QA. `/hyperframes` (commercial org >3 default) or `/remotion-best-practices` (personal / <=3-person org only) owns rendering. **Never duplicate their rules here.** This file owns launch-pack wiring: SHA-locked captures, VO/mix/SRT sync, music licence, and email-sized deliverables.

## 1. End-to-End Orchestration Order

1. **Gate 1 (`/director`):** Draft `director/DIRECTOR-TREATMENT.md` (desktop + mobile surfaces, canonical logo SHA-256s, story-driven runtime) → pass `treatment-check.py` → **STOP for owner approval** before editing compositions or capturing screens.
2. **SHA-Locked Fresh Desktop + Mobile Captures (`capture-screens`):**
   - Probe `/healthz` and `/healthz-web` first; **abort immediately** if either SHA fails to prefix-match `EXPECTED_SHA` (`target_sha`) or if web lags API.
   - Request real auth routes (`/login`, never redirect aliases like `/sign-in`) and assert `new URL(page.url()).pathname === requestedPath`.
   - Pass explicit `colorScheme` (`dark` | `light`) per shot and verify **mean pixel luminance** matches (`dark` shots < 90 luma, `light` shots > 170 luma — never assume `colorScheme` alone switched CSS).
   - Assert exact PNG dimensions (`2880x1800` desktop `1440x900@2x`; `780x1688` mobile `390x844@2x`) and **distinct SHA-256 hashes** across all captures. Re-detect crop coordinates (`>= 48 px` side padding) on each capture generation.
   - **Sanitized/seeded tenant + pixel PII audit:** Capture from a clean seeded/sanitized tenant, then inspect every PNG by eye for leaked prod `₹` amounts, personal `@example.com` emails, `System Import` rows, or `.invalid` addresses.
   - Delete `~/.config/<app>/prod.cookie` immediately after capture and notify owner to rotate the session.
3. **Script, Pronunciation & Single-Source Audio/SRT Pipeline:**
   - **VO pronunciation review:** Before final TTS/recording, check every product name, Indian city/person name, and acronym phonetically (prevents mid-final voice donor splices).
   - **Speech-onset measurement:** Measure VO clips with `ffmpeg -af silencedetect=n=-38dB:d=0.30`; verify leading silence `<= 80 ms` and record exact phrase onset/end windows.
   - **Mix (`build-mix`):** Place VO phrases at measured timestamps, duck music (`0.16–0.18` under VO, `0.27–0.28` in gaps, `0.36–0.38` end-card swell, clean fade out), apply vocal clarity EQ (`220 Hz` & `1.7 kHz` dip), and run two-pass linear `loudnorm` to **`-14.0 LUFS` (`±0.5`)**, true peak **`<= -1.0 dBTP`**, `48 kHz` stereo.
   - **Single-source SRT + burned-in cues (`build-srt`):** Generate `<product>-launch.srt` AND `/*CUES*/` or `const CUES = [...]` from one `cues.json` source. Enforce **zero overlapping cues** (`cue[i].s >= cue[i-1].e`) and exact text/timestamp parity with `index.html`.
4. **Render & Gate 2 (`/director` + `verify-assembly`):**
   - Bundle every logo font locally via `@font-face` and pin canonical logo SHA-256s (never allow fallback fonts or unapproved placeholder marks).
   - Run `hyperframes check`, `directors-cut.py` (0.5 s contact sheets, 3-crop test, decoded end-card hold check `max_diff <= 5/255` through final frame `nb_frames - 1`), and assembly invariants (`scale` tweens end at `1`, zero `[awaiting live web capture]`, zero banned buzzwords).

## 2. Mandatory Music Licence Manifest (`launch.config.json`)

Every `full` launch with video MUST declare `music_licence` and ship the referenced licence file:
```json
"music_licence": {
  "track": "Track Name — Artist",
  "source": "assets/audio/bed.mp3",
  "permitted_use": "internal-only | licensed | royalty-free-verified",
  "file": "MUSIC-LICENCE.md"
}
```
- `MUSIC-LICENCE.md` records track title, writers/composers, exact source path, permitted distribution scope (e.g. *Internal Your Org only; commercial recording, no public/external posting without sync licence*), and required credit/QR lines. Missing `music_licence` or missing `file` fails `launch-preflight.mjs` in `full` mode.

## 3. Exact Deliverable Specs & Size Caps

| Deliverable | Spec / Hard Cap | Purpose |
|---|---|---|
| `<product>-launch.mp4` | `1920x1080`, `30 fps`, `yuv420p`, `aac 48 kHz stereo`, full decode exit `0` | `/launch/` hub & archival master |
| `<product>-launch-web.mp4` | Same stream, **`<= 15 MB`** | Email attachment (fits Gmail `< 25 MB` w/ PDF + GIF) |
| `email-assets/preview.gif` | **`<= 1 MB`**, `~532 px` wide, crisp key frames | Inline `cid:video_preview` teaser in email |
| `contact-sheet.jpg` | `0.5 s` or `1 s` timestamped grid | Visual PDF appendix + `/launch/` hub |
| `<product>-launch.srt` | Non-overlapping ordered cues matching burned-in `CUES` | Email attachment + `/launch/` hub |
