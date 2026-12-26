# Attributions & Third-Party Licences

`manuf-public` original scripts, workflows, templates, and documentation are licensed under the MIT License (`LICENSE`). Specific bundled or referenced components carry their own upstream licences:

| Component | Path | Upstream / Source | Licence | Included Notice |
|---|---|---|---|---|
| `secret-scan` | `skills/secret-scan/` | `mukul975` (per `skills/secret-scan/LICENSE`) | Apache-2.0 | `skills/secret-scan/LICENSE` |
| `frontend-taste` concepts | `skills/auteur/references/frontend-taste.md` | `Leonxlnx/taste-skill` (Copyright (c) 2026 Leonxlnx) | MIT | `THIRD_PARTY_LICENSES/MIT-NOTICES.md` |
| `learn_taste` pattern | `skills/auteur/scripts/learn_taste.py` | `emilkowalski/skills` (Copyright (c) 2026 Emil Kowalski) | MIT | `THIRD_PARTY_LICENSES/MIT-NOTICES.md` |
| `viewport-audit` | `skills/manuf-qa/viewport-audit/` | `jakubkrehel/skills` (Copyright (c) 2026 Jakub Krehel) | MIT | `THIRD_PARTY_LICENSES/MIT-NOTICES.md` |
| `diff-review-constraints` | `skills/manuf-qa/references/diff-review-constraints.md` | `gemini-cli-extensions/code-review` | Apache-2.0 | `THIRD_PARTY_LICENSES/APACHE-2.0-NOTICE.md` (full text) |
| `ponytail` concepts | `skills/ponytail/` | `DietrichGebert/ponytail` (Copyright (c) 2026 DietrichGebert) | MIT | `THIRD_PARTY_LICENSES/MIT-NOTICES.md` |
| Fraunces, Lora, Inter webfonts | `launch/video/assets/fonts/` | Google Fonts (SIL Open Font License 1.1) | OFL-1.1 | `THIRD_PARTY_LICENSES/OFL-1.1.txt` (full text) |
| GSAP 3.12.5 runtime | `launch/video/assets/gsap.min.js` | GreenSock (`gsap.com/standard-license`) | GreenSock Standard License (**excluded from MIT grant**) | Header inside `gsap.min.js` |
| Launch film score | `launch/video/assets/audio/score-industrial.mp3` | `"Industrial Cinematic"` — Kevin MacLeod (`incompetech.com`) | CC-BY 4.0 | `launch/MUSIC-LICENCE.md` |
| Launch film illustrations | `launch/video/assets/illo/*.jpg` | AI-assisted editorial risograph illustrations using owner-locked mascot sheet (explicit consent; not photographs) | MIT (repo artwork) | `launch/MUSIC-LICENCE.md` |

## Book-Distilled Guides (Rights-Safe Scope)

Chapter-by-chapter summaries and book-extracted directories of commercial books have been removed from `skills/lenses/` and `skills/writing-style/`. Only high-level domain `GUIDE.md` files, concise checklists, external reading pointers, and original frameworks remain.

## Optional External Tools (Not Bundled)

- **HyperFrames CLI** (`npx hyperframes`) — video rendering engine for re-rendering the launch film.
- **illo** (MIT, `https://illo-skill.com`) — editorial mascot illustration workflow.
- **Playwright / Chromium / FFmpeg / Poppler / gitleaks** — installed on demand via `./install.sh --with-deps` from official system package managers.
