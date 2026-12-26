<!-- rigor: small -->
# Camera, Device Framing & Transitions (`references/camera-framing.md`)

> Companion to `director/SKILL.md` Stage 2. Keep product pixels crisp, legible, and faithful to real desktop + mobile layouts.

## 1. Capture Specs
- **Desktop:** `1440x900 @2x` (`2880x1800` PNG), dark or light theme matching treatment style lock.
- **Mobile:** `390x844 @2x` (`780x1688` PNG) whenever the product ships mobile web or phone screens.
- Re-detect crop coordinates per recording/capture; never reuse stale bounding boxes across deploys.

## 2. Framing & Legibility
- One hero focal zone per beat; keep supporting chrome subtle or cropped out cleanly.
- Scale product captures so body text stays readable at `1920x1080` viewing distance (no microscopic full-page dumps).
- Never cover live UI controls, headings, or key data with caption bands, badges, or callouts (`hyperframes/scripts/screenshot_overlay_check.py`).
- Preserve device aspect ratios without stretching; keep padding balanced (`hyperframes/scripts/crop_padding_test.py`).

## 3. Motion & Transitions
- Prefer shared-anchor cuts and crisp crossfades over busy zooms or whip-pans.
- Never tween `display`, `visibility`, or `autoAlpha` on HyperFrames `.clip` elements.
- Hold key screens and end cards still long enough to read cleanly (verify tail hold via `hyperframes/scripts/hold_identity_check.py`).
