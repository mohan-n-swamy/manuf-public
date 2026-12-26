# Gate 2: Director's Cut Anti-Slop Rubric

Concrete pass/fail checks run against a rendered MP4 + its Gate 1 treatment before delivery. Automated checks live in `scripts/directors-cut.py` (FFmpeg/ffprobe + stdlib Python only); visual taste checks requiring a human eye are flagged explicitly as `REVIEW` with frame-grab paths.

## 1. Automated Pass/Fail Checks (`scripts/directors-cut.py`)

| Check ID | Category | Pass condition | Evidence produced |
|---|---|---|---|
| `TECH-STREAM` | Stream & frame | Valid video stream, expected resolution (`1920x1080` default), `30 fps`, audio stream present | ffprobe JSON summary |
| `RUNTIME-MATCH` | Rhythm | Rendered duration matches treatment planned runtime within `±2.0 s` (no arbitrary 90 s truncation) | duration delta |
| `HOOK-3S` | Open | Non-blank visual activity present before `3.0 s` (frame `0.5 s` and `2.5 s` differ from solid flat background AND motion/change occurs in `0.0–3.0 s`) | `frames/hook-0.5s.png`, `frames/hook-1.5s.png`, `frames/hook-2.8s.png` |
| `CLOSE-HOLD` | `/demo-cut` hold | Final `2.0 s` decoded frames checked **including the very last frame** (`nb_frames - 1`): measure mean/max block diff between `end - 2.0 s` and `last - 1` / `last` frame. Reports exact steady hold span and flags tail encoder drift (`max_diff > 5/255` or moving tail) | `frames/end-minus-2s.png`, `frames/end-last.png` |
| `CONTACT-SHEET` | `/demo-cut` sheet | `0.5 s`-step timestamped contact sheet generated (full film covered) | `contact-sheet.jpg` |
| `CROP-TEST` | `/demo-cut` 3-crop | Generates `1.2x` / `1.6x` / `2.0x` centre/target crops on representative UI showcase frame(s) so clipping and `>= 48 px` side padding can be verified | `crops/crop-1.2x.png`, `crops/crop-1.6x.png`, `crops/crop-2.0x.png` |
| `AUDIO-LOUDNESS` | Sonic | Integrated loudness `-14.0 LUFS ± 1.0 LUFS` (strict target `±0.5`), true peak `<= -1.0 dBTP` | ebur128 summary |
| `AUDIO-SILENCE` | `/demo-cut` onset | Leading silence measured on main MP4 audio (`<= 1.0 s` at film open) and optionally every clip in `--audio-dir` (flags VO/SFX clips with `> 80 ms` leading silence) | per-clip silence ms |
| `LOGO-SHA` | Brand lock | All referenced logo files in `--brand-dir` checked by SHA-256: zero purged/banned hashes, flags unapproved derivatives alongside canonical match | SHA-256 table |
| `BANNED-SCAN` | Anti-slop | Treatment + optional `.srt`/composition text scanned for banned buzzwords (`unlock`, `seamless`, `supercharge`, `game-changer`, `effortless`), placeholder logos (`legacy-mark`, `placeholder-logo`), neon/glow/mesh/3D markers | matched line list |
| `TEXT-DENSITY` | Rhythm | Treatment beat table checked for text density (`<= 14 words` on-screen card text, `<= 3` simultaneous elements) and hold minimums | flagged beat IDs |
| `SURFACES` | Framing | Desktop AND mobile real-screen shots verified in treatment (unless `Mobile exception:` recorded); sample desktop/mobile beat frames extracted for eye verification | `frames/beat-*.png` |
| `PALETTE-MATCH` | Colour | Samples average/dominant background luminance on dark/light scene frames to confirm expected dark/light alternation and absence of neon-purple/blue washes (HSV saturation+hue check on sampled frames) | RGB/hue probe log |

## 2. Human / Eye-Review Checks (Always Logged Alongside Automated Output)

After `directors-cut.py` writes `report.md` and frame grabs, inspect:
1. **Hook clarity** (`hook-1.5s.png`, `hook-2.8s.png`): can a first-time viewer read the stake in two seconds?
2. **Legibility on 3-crop strip** (`crop-1.2x/1.6x/2.0x.png`): is the full label/heading unclipped with `>= 48 px` side padding?
3. **Desktop + mobile readability** (`beat-*.png`): is UI body text clearly legible at arm's length? Are device frames thin and flat?
4. **No fake UI / no stale pixels**: are all screens real captures from the target deploy SHA? Any `₹` amounts or personal names?
5. **Logo match**: does the rendered logo in open & close frames match the canonical brand geometry (no fallback font drift or unapproved mark)?
6. **Music energy curve**: does the URL/close land on the energy swell and fade cleanly without chopping?

## 3. Verdict Rules

- **PASS**: Zero automated `FAIL` rows, all `REVIEW` frames inspected and signed off.
- **CONDITIONAL / NEEDS FIX**: Any `WARN` (e.g., derivative logo flagged, minor leading silence `> 80 ms`, tail compression block `<= 5/255`) — resolve or record explicit owner waiver before ship.
- **FAIL (do not deliver)**: Any automated `FAIL` (broken hook, missing desktop or mobile surface without exception, unreadable framing, banned buzzword/logo, clipping, loudness > `-1.0 dBTP`, runtime mismatch).
