# Narrative & Rhythm Grammar

Story structure, pacing, hold minimums, and runtime discipline for product launch and explainer films.

## 1. Story Arc: Hook -> Tension -> Proof -> Payoff -> Close

Every product film over 15 seconds follows this spine:

| Act | Purpose | Viewer takeaway | Share of runtime (guide) |
|---|---|---|---|
| **Hook (0–3 s)** | Concrete stake, visual fact, or number on frame 0–90 | "Why should I keep watching?" | 3–10% |
| **Tension** | What is messy, fragmented, or high-stakes today (keep tone calm; avoid blaming named teams) | "I feel this problem." | 10–15% |
| **Reveal** | Name the product and show its unified home on real desktop + mobile screens | "That's the product." | 12–20% |
| **Proof (capabilities)** | Walk concrete built-in capabilities **on real product pixels**, not text-card walls | "It actually does the job." | 35–48% |
| **Trust / Scale** | Security, roles, infrastructure, mobile-in-the-field reality | "This is safe for our org." | 10–16% |
| **Payoff & Close** | Resolved claim, canonical brand lockup, clear URL/CTA, held cleanly on a sonic swell | "I know where to go." | 10–15% |

## 2. Opening Hook Rules (First 3 Seconds)

- A concrete stake, surprising number, real product frame, or sharp contrast MUST be readable **before `3.0 s`**.
- **Banned openers:**
  - Slow logo fade-in on empty dark ground.
  - "In today's fast-paced world…" or abstract mission slogans.
  - Spinning 3D renders or neon particles delaying the point.
- **Test:** Freeze frame at `1.5 s` and `2.8 s`. Can a viewer who glanced for two seconds state the hook?

## 3. Stronger Open & Stronger Close Checklist

**Stronger Open:**
- Immediate visual contrast or concrete count/fact at `<= 0.8 s`.
- VO starts inside `0.6–1.0 s` (no dead air > `1.0 s` at film start).
- Motion lands cleanly by `0.5 s` and settles so the viewer reads immediately.

**Stronger Close:**
- Payoff restates the opening promise in resolved form (callback to the hook number or line).
- Product URL / action lands **on the music energy surge** (not trailing quietly after speech ends).
- Final frame holds **decoded and visually steady for >= `2.0 s`** (check the final frame explicitly — encoder tail noise in the last `0.3 s` counts as drift if visible; measure with `directors-cut.py`).
- Canonical logo lockup (exact SHA-256) sits cleanly with zero distortion or derivative drift.

## 4. Runtime Discipline

- **No default 90 s cap.** Runtime is determined by:
  1. Number of proof beats the story genuinely needs.
  2. Unhurried VO duration plus pauses (`0.5–1.2 s` between phrases).
  3. Minimum readable holds on every screen and text card.
- Typical launch film with desktop + mobile walkthroughs and built-in capabilities runs **90–150 s**. Trim filler beats, never trim readable holds or real product proof.

## 5. Beat Pacing, VO Onsets, and Music Sync

- Anchor visual reveals to **measured VO speech onsets** (e.g., `ffmpeg silencedetect`), not guessed percentages.
- Lead visual reveals by **`0.0–0.15 s`** ahead of the spoken phrase so the eye arrives with the ear.
- Place major scene cuts or the closing URL reveal on **music bar/surge hits**.
- Trim leading silence on SFX assets and align sharp peaks to the tap/click frame (see `/demo-cut` audio-onset check).
- Keep VO pauses generous: **`0.45–0.90 s`** between short sentences; **`0.90–1.40 s`** before a major act change.

## 6. Minimum Readable Hold Times

| Element | Minimum hold (fully settled, opaque) | Formula / rule |
|---|---|---|
| On-screen text phrase / callout | **`>= 1.8 s`** | `max(1.8 s, words / 2.8 + 0.5 s)` (approx 168 WPM comfortable reading) |
| Headline + subline card | **`>= 2.5 s`** | `max(2.5 s, total_words / 2.5 + 0.6 s)` |
| Single real product screenshot (desktop or mobile) | **`>= 2.7 s`** | `>= 3.2 s` preferred when VO introduces a new screen |
| Product screenshot with pan/crop highlight | **`>= 3.5 s`** | `1.0 s` settle + `1.5 s` move + `>= 1.0 s` hold on target |
| Closing end card (URL + lockup) | **`>= 4.0 s`** total, **`>= 2.0 s`** static tail hold | Must hold cleanly through the final decoded frame |

## 7. Anti-Wall-of-Text Limits

| Surface | Hard limit |
|---|---|
| Words per text card / capability card | **`<= 14 words`** (headline `<= 6`, subline `<= 8`) |
| Words per burned-in caption cue | **`<= 12 words`**, max **`2 lines`**, fixed box height |
| Simultaneous distinct text blocks on screen | **`<= 3`** (excluding persistent caption band + music credit + inside real UI screenshots) |
| Text-only scenes without product pixels | Avoid back-to-back text-only proof scenes; swap capability cards for real UI crops whenever the feature exists in the app |
| Bullet lists inside a card | **0** — split across sequential beats instead |

## 8. Tone Discipline

- Calm, confident, operational credibility beats hype.
- Never manufacture internal blame hooks (e.g., turning delay metrics into finger-pointing across teams). If a historical metric appears at all, frame it lightly as one solved contrast beat, not the film's thesis.
