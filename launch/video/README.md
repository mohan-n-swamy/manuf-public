# `manuf` v2.0 Launch Film — Rebuild Guide

`manuf-launch-web.mp4` (72.0 s, 1920x1080, 30 fps, H.264 `yuv420p`, `+faststart`, `-14.0 LUFS`) is built with HyperFrames and cut frame-exact to Kevin MacLeod's **"Industrial Cinematic"** (`152.80–224.80 s`, 105 BPM, CC-BY 4.0 — bundled at `assets/audio/score-industrial.mp3`).

## Rebuild from Scratch

```bash
npx hyperframes check --json
npx hyperframes render -q looks -w 2 -o manuf-launch.mp4
ffmpeg -y -i manuf-launch.mp4 -c:v libx264 -preset slow -crf 24 \
  -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 128k manuf-launch-web.mp4
```

See `../director/DIRECTOR-TREATMENT.md` for the shot list and beat-locked timecodes, and `../MUSIC-LICENCE.md` for the required CC-BY 4.0 attribution.
