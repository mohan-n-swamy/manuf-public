#!/usr/bin/env python3
"""Unit and smoke tests for director Gate 1 and Gate 2 scripts."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
TREATMENT_CHECK = SCRIPTS / "treatment-check.py"
DIRECTORS_CUT = SCRIPTS / "directors-cut.py"

VALID_TREATMENT = """# Director's Treatment — Test Product

- **Status:** Draft
- **Engine:** HyperFrames (HTML + GSAP)
- **Canvas:** 1920x1080, 30 fps
- **Planned runtime:** 110.0 s (3300 frames @ 30 fps)
- **Mobile coverage:** required (desktop + mobile)

## 1. Governing Concept & Narrative Arc

- **Hook (0–3 s):** Concrete count lands at 0.6 s.

## 2. Visual & Sonic Style Lock

- **Logo lock (SHA-256):**
  - Canonical logo SHA-256: `203b12cddd130826451f33978ffe4ead78bc344aee104d86e4096a486c1767ec`
- **Banned list:** 3D, neon, purple gradients, buzzwords.

## 3. Shot-by-Shot Beat Sheet

| Beat | Timecode | Duration | Purpose | VO Line | On-Screen Text | Visual / Layout | Screen Source | Surface | Render Width px | Effective UI px | Camera Move | Transition | Sound |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B01 | 0.0–3.0 | 3.0 s | Hook | "119 stores." | "119 stores" | Type hook | none | none | n/a | n/a | Settle | cut | Hit |
| B02 | 3.0–50.0 | 47.0 s | Proof | "Desktop view." | "One board" | Hero frame | `assets/screens/board-desk.png` | desktop | 1280 | 13.3 | Slow pan | wipe | Bed |
| B03 | 50.0–95.0 | 45.0 s | Proof | "Phone view." | "Field ready" | Phone duo | `assets/screens/tasks-mobile.png` | mobile | 390 | 15.0 | Hold | anchor | Click |
| B04 | 95.0–110.0 | 15.0 s | Close / Payoff | "Built together." | "example-app.example.org" | Lockup + URL | none | none | n/a | n/a | Static hold 3 s | fade | Swell |
"""


def run_tc(content: str, extra: list[str] | None = None) -> subprocess.CompletedProcess[str]:
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "DIRECTOR-TREATMENT.md"
        p.write_text(content, encoding="utf-8")
        return subprocess.run(
            ["python3", str(TREATMENT_CHECK), str(p), *(extra or [])],
            capture_output=True, text=True, check=False,
        )


class TreatmentCheckTests(unittest.TestCase):
    def test_valid_over_90s_passes(self) -> None:
        r = run_tc(VALID_TREATMENT)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("no 90 s cap applied", r.stdout)

    def test_missing_mobile_fails(self) -> None:
        bad = VALID_TREATMENT.replace("mobile | 390 | 15.0", "desktop | 1280 | 13.3")
        r = run_tc(bad)
        self.assertEqual(r.returncode, 1)
        self.assertIn("SURFACE-MOBILE", r.stdout)
        self.assertIn("FAIL", r.stdout)

    def test_mobile_exception_warns_not_fails(self) -> None:
        mod = VALID_TREATMENT.replace(
            "- **Mobile coverage:** required (desktop + mobile)",
            "- **Mobile exception:** Desktop-only internal CLI tool.",
        ).replace("mobile | 390 | 15.0", "desktop | 1280 | 13.3")
        r = run_tc(mod)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("Exception recorded", r.stdout)

    def test_small_desktop_width_fails(self) -> None:
        bad = VALID_TREATMENT.replace("1280 | 13.3", "960 | 10.0")
        r = run_tc(bad)
        self.assertEqual(r.returncode, 1)
        self.assertIn("READABILITY", r.stdout)

    def test_purged_logo_sha_fails(self) -> None:
        bad = VALID_TREATMENT.replace(
            "203b12cddd130826451f33978ffe4ead78bc344aee104d86e4096a486c1767ec",
            "deadbeefcafebabe000000000000000000000000000000000000000000000000",
        )
        r = run_tc(bad)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Purged legacy logo SHA", r.stdout)

    def test_derivative_logo_warns(self) -> None:
        mod = VALID_TREATMENT.replace(
            "`203b12cddd130826451f33978ffe4ead78bc344aee104d86e4096a486c1767ec`",
            "`203b12cddd130826451f33978ffe4ead78bc344aee104d86e4096a486c1767ec` (derivative: `c26929e31889ba67c0c43037155a5fc2de082841c9d040d8a8419edeaddc42f4`)",
        )
        r = run_tc(mod)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("derivative/extra SHA flagged", r.stdout)

    def test_banned_buzzword_fails(self) -> None:
        bad = VALID_TREATMENT.replace("Desktop view.", "Unlock seamless workflows.")
        r = run_tc(bad)
        self.assertEqual(r.returncode, 1)
        self.assertIn("BANNED-COPY", r.stdout)

    def test_missing_hook_fails(self) -> None:
        bad = VALID_TREATMENT.replace("| B01 | 0.0–3.0 | 3.0 s | Hook |", "| B01 | 5.0–8.0 | 3.0 s | Intro |")
        r = run_tc(bad)
        self.assertEqual(r.returncode, 1)
        self.assertIn("HOOK-3S", r.stdout)

    def test_short_screen_hold_fails(self) -> None:
        bad = VALID_TREATMENT.replace("| B02 | 3.0–50.0 | 47.0 s |", "| B02 | 3.0–5.0 | 2.0 s |")
        bad = bad.replace("| B03 | 50.0–95.0 |", "| B03 | 5.0–95.0 |")
        r = run_tc(bad)
        self.assertEqual(r.returncode, 1)
        self.assertIn("HOLD-MINS", r.stdout)

    def test_text_only_proof_warns(self) -> None:
        mod = VALID_TREATMENT.replace(
            "`assets/screens/board-desk.png` | desktop | 1280 | 13.3",
            "none | none | n/a | n/a",
        )
        r = run_tc(mod)
        # Missing desktop screen fails too, verify PROOF-PIXELS WARN is emitted
        self.assertIn("PROOF-PIXELS", r.stdout)
        self.assertIn("Text-only proof beat", r.stdout)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg required")
class DirectorsCutSmokeTests(unittest.TestCase):
    def test_smoke_on_synthetic_mp4(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tdir = Path(td)
            mp4 = tdir / "sample.mp4"
            out = tdir / "qa"
            # Generate 4 s 1920x1080@30fps video: dark frame with moving box then 2.5 s steady hold + tone audio
            cmd = [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-i", "color=c=#121110:s=1920x1080:r=30:d=4",
                "-f", "lavfi", "-i", "sine=frequency=440:duration=4",
                "-vf", "drawbox=x='if(lt(t,1.5),100+t*400,700)':y=300:w=500:h=300:color=#f26b1d:t=fill",
                "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-shortest",
                str(mp4),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(res.returncode, 0, res.stderr)

            r = subprocess.run(
                ["python3", str(DIRECTORS_CUT), "--video", str(mp4), "--out", str(out), "--crop-at", "2.5"],
                capture_output=True, text=True, check=False,
            )
            self.assertTrue((out / "report.md").is_file())
            self.assertTrue((out / "contact-sheet.jpg").is_file())
            self.assertTrue((out / "crops" / "crop-1.2x.png").is_file())
            self.assertTrue((out / "crops" / "crop-1.6x.png").is_file())
            self.assertTrue((out / "crops" / "crop-2.0x.png").is_file())
            self.assertTrue((out / "frames" / "end-last.png").is_file())
            report = (out / "report.md").read_text(encoding="utf-8")
            self.assertIn("HOOK-3S", report)
            self.assertIn("CLOSE-HOLD", report)
            self.assertIn("CONTACT-SHEET", report)
            self.assertIn("CROP-TEST", report)
            self.assertIn("AUDIO-LOUDNESS", report)
            self.assertIn("AUDIO-SILENCE", report)


if __name__ == "__main__":
    unittest.main()
