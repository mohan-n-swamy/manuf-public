# `manuf` v2.0 Launch Film — Rebuild Guide

`manuf-launch-web.mp4` (68 s, 1920x1080, 30 fps, H.264 `yuv420p`, `+faststart`, `-14 LUFS`) is built with HyperFrames and an original pure-Python synthesized score. Generated audio intermediates (`score.wav`, `score.mp3`) and `.hyperframes/` scratch state are gitignored so the repository stays lean and clean.

## Rebuild from Scratch

```bash
python3 compose_score.py
ffmpeg -y -i assets/audio/score.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" \
  -ar 48000 -c:a libmp3lame -b:a 192k assets/audio/score.mp3
npx hyperframes check --json
npx hyperframes render -q looks -w 2 -o manuf-launch.mp4
ffmpeg -y -i manuf-launch.mp4 -c:v libx264 -preset slow -crf 24 \
  -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 128k manuf-launch-web.mp4
```

See `../director/DIRECTOR-TREATMENT.md` for the shot list and style lock, and `../MUSIC-LICENCE.md` for audio, font, and illustration licences.
