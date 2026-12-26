#!/usr/bin/env python3
"""Gate 2 Director's Cut anti-slop rubric + FFmpeg /demo-cut QA checks.

Pure stdlib Python + ffmpeg/ffprobe (no PIL/numpy, no Remotion dependency).
Memory-safe: decodes only small targeted slices and downsampled frames.
Writes evidence frames, 0.5 s contact sheet, 3-crop strip, and report.md.
Exits 0 if zero automated FAIL rows, 1 otherwise.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

# Reuse Gate 1 treatment checker helpers from sibling file.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib.util

_tc_spec = importlib.util.spec_from_file_location(
    "treatment_check", Path(__file__).resolve().parent / "treatment-check.py"
)
_tc_mod = importlib.util.module_from_spec(_tc_spec)
_tc_spec.loader.exec_module(_tc_mod)


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def probe_video(video: Path) -> dict:
    r = run_cmd([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size:stream=index,codec_type,codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels",
        "-of", "json",
        str(video),
    ])
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {r.stderr.strip()}")
    return json.loads(r.stdout)


def parse_fps(rate: str) -> float:
    if "/" in rate:
        num, den = rate.split("/", 1)
        return float(num) / float(den) if float(den) else 0.0
    return float(rate) if rate else 0.0


def extract_frame_png(video: Path, timestamp: float, out_path: Path) -> bool:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    r = run_cmd([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-ss", f"{max(0.0, timestamp):.3f}",
        "-i", str(video),
        "-frames:v", "1",
        str(out_path),
    ])
    return r.returncode == 0 and out_path.is_file()


def extract_frame_by_index_png(video: Path, frame_idx: int, out_path: Path) -> bool:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    r = run_cmd([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(video),
        "-vf", f"select=eq(n\\,{frame_idx})",
        "-vsync", "0",
        "-frames:v", "1",
        str(out_path),
    ])
    return r.returncode == 0 and out_path.is_file()


def decode_rgb_frame_bytes(video: Path, timestamp: float, w: int = 160, h: int = 90) -> bytes:
    p = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-ss", f"{max(0.0, timestamp):.3f}",
            "-i", str(video),
            "-frames:v", "1",
            "-vf", f"scale={w}:{h}",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ],
        capture_output=True,
        check=False,
    )
    if p.returncode != 0 or len(p.stdout) != w * h * 3:
        return b""
    return p.stdout


def decode_tail_frames_bytes(video: Path, start_frame: int, count: int, w: int = 320, h: int = 180) -> list[bytes]:
    """Decode exact tail frames via frame index (includes the very last frame)."""
    p = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-i", str(video),
            "-vf", f"select=gte(n\\,{start_frame}),scale={w}:{h}",
            "-vsync", "0",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ],
        capture_output=True,
        check=False,
    )
    frame_size = w * h * 3
    if p.returncode != 0 or frame_size <= 0:
        return []
    raw = p.stdout
    n = len(raw) // frame_size
    return [raw[i * frame_size : (i + 1) * frame_size] for i in range(max(0, n - count), n)]


def frame_diff_stats(a: bytes, b: bytes) -> tuple[float, int]:
    """Return (mean_abs_diff, max_abs_diff) across RGB bytes."""
    if not a or len(a) != len(b):
        return 255.0, 255
    total = 0
    mx = 0
    for x, y in zip(a, b):
        d = abs(x - y)
        total += d
        if d > mx:
            mx = d
    return total / len(a), mx


def frame_stats(rgb: bytes) -> tuple[float, float, float]:
    """Return (mean_luma, std_luma, purple_blue_neon_ratio)."""
    if not rgb:
        return 0.0, 0.0, 0.0
    px = len(rgb) // 3
    lumas = []
    neon = 0
    for i in range(0, len(rgb), 3):
        r, g, b = rgb[i], rgb[i + 1], rgb[i + 2]
        y = 0.2126 * r + 0.7152 * g + 0.0722 * b
        lumas.append(y)
        mx = max(r, g, b)
        mn = min(r, g, b)
        if mx >= 120 and (mx - mn) >= 85:
            # High-saturation purple / magenta / electric blue wash check
            if b > g + 55 and b >= r - 20 and r > 70 and b > 150:
                neon += 1
    mean_y = sum(lumas) / px
    var = sum((y - mean_y) ** 2 for y in lumas) / px
    return mean_y, math.sqrt(var), neon / px


def build_contact_sheet(video: Path, duration: float, out_path: Path, step_s: float = 0.5) -> tuple[bool, int, float]:
    """Build timestamped contact sheet at step_s (auto-widened if > 240 tiles)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # Keep contact sheet readable & memory-safe on long films (<= 240 tiles)
    actual_step = step_s
    tiles = max(1, math.ceil(duration / actual_step))
    if tiles > 240:
        actual_step = round(duration / 200.0, 2)
        tiles = math.ceil(duration / actual_step)
    cols = 10
    rows = max(1, math.ceil(tiles / cols))
    vf = (
        f"fps=1/{actual_step},"
        f"scale=240:135,"
        f"drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=14:fontcolor=white:box=1:boxcolor=black@0.65,"
        f"tile={cols}x{rows}:margin=4:padding=4:color=0x181818"
    )
    r = run_cmd([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(video),
        "-vf", vf,
        "-frames:v", "1",
        "-q:v", "4",
        str(out_path),
    ])
    return r.returncode == 0 and out_path.is_file(), tiles, actual_step


def build_three_crops(video: Path, timestamp: float, cx_pct: float, cy_pct: float, out_dir: Path, vw: int, vh: int) -> list[Path]:
    """Generate /demo-cut 3-crop test (1.2x, 1.6x, 2.0x) centred at cx_pct/cy_pct."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for z in (1.2, 1.6, 2.0):
        cw = int(round(vw / z)) // 2 * 2
        ch = int(round(vh / z)) // 2 * 2
        x0 = max(0, min(vw - cw, int(round(vw * (cx_pct / 100.0) - cw / 2))))
        y0 = max(0, min(vh - ch, int(round(vh * (cy_pct / 100.0) - ch / 2))))
        op = out_dir / f"crop-{z:.1f}x.png"
        r = run_cmd([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-ss", f"{max(0.0, timestamp):.3f}",
            "-i", str(video),
            "-frames:v", "1",
            "-vf", f"crop={cw}:{ch}:{x0}:{y0}",
            str(op),
        ])
        if r.returncode == 0 and op.is_file():
            paths.append(op)
    return paths


def measure_loudness(media: Path) -> tuple[float | None, float | None]:
    r = run_cmd([
        "ffmpeg", "-hide_banner", "-nostats",
        "-i", str(media),
        "-af", "ebur128=peak=true",
        "-f", "null", "-",
    ])
    summary = (r.stderr or "").split("Summary:")[-1]
    mi = re.search(r"I:\s+(-?[\d.]+)\s+LUFS", summary)
    mp = re.search(r"Peak:\s+(-?[\d.]+)\s+dBFS", summary)
    return (float(mi.group(1)) if mi else None), (float(mp.group(1)) if mp else None)


def measure_leading_silence_ms(media: Path, noise_db: int = -38) -> float:
    r = run_cmd([
        "ffmpeg", "-hide_banner", "-nostats",
        "-i", str(media),
        "-af", f"silencedetect=n={noise_db}dB:d=0.02",
        "-f", "null", "-",
    ])
    err = r.stderr or ""
    m_start = re.search(r"silence_start:\s*([\d.]+)", err)
    m_end = re.search(r"silence_end:\s*([\d.]+)", err)
    if m_start and float(m_start.group(1)) <= 0.03 and m_end:
        return round(float(m_end.group(1)) * 1000.0, 1)
    return 0.0


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description="Gate 2 Director's Cut rubric + FFmpeg /demo-cut QA")
    ap.add_argument("--video", type=Path, required=True, help="Rendered MP4 path")
    ap.add_argument("--out", type=Path, required=True, help="Output directory for report and frames")
    ap.add_argument("--treatment", type=Path, default=None, help="Gate 1 DIRECTOR-TREATMENT.md path")
    ap.add_argument("--brand-dir", type=Path, default=None, help="Directory holding logo files")
    ap.add_argument("--audio-dir", type=Path, default=None, help="Directory holding VO/SFX/music source files")
    ap.add_argument("--text-file", type=Path, action="append", default=[], help="Extra text files (.srt/.html) for banned-term scan")
    ap.add_argument("--crop-at", type=float, default=None, help="Timestamp (s) for /demo-cut 3-crop test")
    ap.add_argument("--crop-xy", type=str, default="50,50", help="Target centre x,y in %% for 3-crop test")
    ap.add_argument("--beat-times", type=str, default="", help="Comma-separated beat timestamps (s) for frame grabs")
    args = ap.parse_args()

    if not args.video.is_file():
        print(f"ERROR: video not found: {args.video}", file=sys.stderr)
        return 1

    args.out.mkdir(parents=True, exist_ok=True)
    frames_dir = args.out / "frames"
    crops_dir = args.out / "crops"
    rows: list[tuple[str, str, str, str]] = []  # (check, status, detail, evidence)

    def add(cid: str, status: str, detail: str, evidence: str = "-") -> None:
        rows.append((cid, status, detail, evidence))

    # 1. Stream probe
    info = probe_video(args.video)
    streams = info.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = float(info.get("format", {}).get("duration") or 0.0)
    vw = int(v_stream.get("width") or 0) if v_stream else 0
    vh = int(v_stream.get("height") or 0) if v_stream else 0
    fps = parse_fps(str(v_stream.get("r_frame_rate") or "0")) if v_stream else 0.0
    nb_frames = int(v_stream.get("nb_frames") or 0) if v_stream and v_stream.get("nb_frames") else int(round(duration * fps))

    if v_stream and a_stream and vw == 1920 and vh == 1080 and 29.5 <= fps <= 30.5:
        add("TECH-STREAM", "PASS", f"{vw}x{vh}, {fps:.2f} fps, {duration:.2f}s ({nb_frames} frames), audio={a_stream.get('codec_name')}", str(args.video.name))
    else:
        add("TECH-STREAM", "FAIL", f"Got {vw}x{vh} @{fps:.2f}fps audio={bool(a_stream)} dur={duration:.2f}s", str(args.video.name))

    # 2. Runtime vs treatment
    if args.treatment and args.treatment.is_file():
        ttext = args.treatment.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"\*\*planned runtime:\*\*\s*(\d+(?:\.\d+)?)\s*s", ttext, re.IGNORECASE)
        if m:
            planned = float(m.group(1))
            delta = duration - planned
            st = "PASS" if abs(delta) <= 2.0 else "FAIL"
            add("RUNTIME-MATCH", st, f"actual={duration:.2f}s vs planned={planned:.2f}s (delta={delta:+.2f}s)", args.treatment.name)
        else:
            add("RUNTIME-MATCH", "WARN", "No '**Planned runtime:**' line found in treatment", args.treatment.name)
    else:
        add("RUNTIME-MATCH", "REVIEW", f"No treatment supplied; rendered runtime={duration:.2f}s", "-")

    # 3. Hook 0-3 s
    h05 = frames_dir / "hook-0.5s.png"
    h15 = frames_dir / "hook-1.5s.png"
    h28 = frames_dir / "hook-2.8s.png"
    extract_frame_png(args.video, 0.5, h05)
    extract_frame_png(args.video, 1.5, h15)
    extract_frame_png(args.video, min(2.8, max(0.5, duration - 0.1)), h28)
    rgb05 = decode_rgb_frame_bytes(args.video, 0.5)
    rgb28 = decode_rgb_frame_bytes(args.video, min(2.8, max(0.5, duration - 0.1)))
    _, std05, _ = frame_stats(rgb05)
    _, std28, _ = frame_stats(rgb28)
    hook_diff, _ = frame_diff_stats(rgb05, rgb28)
    if std05 < 5.0 and std28 < 5.0:
        add("HOOK-3S", "FAIL", f"Frames at 0.5s and 2.8s appear nearly blank (std={std05:.1f}/{std28:.1f})", "frames/hook-0.5s.png, frames/hook-2.8s.png")
    elif hook_diff < 1.0 and std05 < 10.0:
        add("HOOK-3S", "FAIL", f"Little visible hook content/change in 0.5–2.8s (diff={hook_diff:.2f})", "frames/hook-1.5s.png")
    else:
        add("HOOK-3S", "PASS", f"Visual hook active in 0–3s (std05={std05:.1f}, std28={std28:.1f}, delta={hook_diff:.1f})", "frames/hook-0.5s.png, frames/hook-1.5s.png, frames/hook-2.8s.png")

    # 4. /demo-cut decoded-frame end-hold check (MUST include last frame!)
    end_2s_png = frames_dir / "end-minus-2s.png"
    end_last_png = frames_dir / "end-last.png"
    extract_frame_png(args.video, max(0.0, duration - 2.0), end_2s_png)
    if nb_frames > 0:
        extract_frame_by_index_png(args.video, nb_frames - 1, end_last_png)
    tail_count = min(nb_frames, max(2, int(round(fps * 2.0))))
    tail_start = max(0, nb_frames - tail_count)
    tail_frames = decode_tail_frames_bytes(args.video, tail_start, tail_count, w=320, h=180)
    if len(tail_frames) >= 2:
        last_frame = tail_frames[-1]
        penult_mean, penult_max = frame_diff_stats(tail_frames[-2], last_frame)
        hold_2s_mean, hold_2s_max = frame_diff_stats(tail_frames[0], last_frame)
        # Walk backwards from last frame to find consecutive identical span (max_diff <= 1)
        exact_steady = 1
        for f in reversed(tail_frames[:-1]):
            _, mx = frame_diff_stats(f, last_frame)
            if mx <= 1:
                exact_steady += 1
            else:
                break
        if hold_2s_max <= 1:
            add("CLOSE-HOLD", "PASS", f"Final {len(tail_frames)} decoded frames pixel-steady (max_diff={hold_2s_max}/255 incl. last frame)", "frames/end-minus-2s.png, frames/end-last.png")
        elif hold_2s_max <= 8 and hold_2s_mean < 0.5:
            add("CLOSE-HOLD", "WARN", f"Minor tail drift in final 2.0s: max_diff={hold_2s_max}/255 mean={hold_2s_mean:.3f} (last-vs-prev max={penult_max}/255, exact_tail={exact_steady}f)", "frames/end-minus-2s.png, frames/end-last.png")
        else:
            add("CLOSE-HOLD", "FAIL", f"Final 2.0s NOT held steady (max_diff={hold_2s_max}/255 mean={hold_2s_mean:.2f}, exact_tail={exact_steady}f)", "frames/end-minus-2s.png, frames/end-last.png")
    else:
        add("CLOSE-HOLD", "FAIL", "Could not decode tail frames for end-hold assertion", "-")

    # 5. /demo-cut 0.5 s contact sheet
    sheet_path = args.out / "contact-sheet.jpg"
    ok_sheet, tiles, actual_step = build_contact_sheet(args.video, duration, sheet_path, 0.5)
    add(
        "CONTACT-SHEET",
        "PASS" if ok_sheet else "FAIL",
        f"{tiles} tiles at {actual_step}s step" if ok_sheet else "FFmpeg contact sheet failed",
        "contact-sheet.jpg" if ok_sheet else "-",
    )

    # 6. /demo-cut 3-crop test (1.2x / 1.6x / 2.0x)
    crop_t = args.crop_at if args.crop_at is not None else min(max(0.0, duration * 0.25), max(0.0, duration - 1.0))
    try:
        cx_s, cy_s = args.crop_xy.split(",", 1)
        cx_pct, cy_pct = float(cx_s), float(cy_s)
    except Exception:
        cx_pct, cy_pct = 50.0, 50.0
    crop_paths = build_three_crops(args.video, crop_t, cx_pct, cy_pct, crops_dir, vw or 1920, vh or 1080)
    add(
        "CROP-TEST",
        "REVIEW" if len(crop_paths) == 3 else "FAIL",
        f"3-crop strip (1.2x/1.6x/2.0x) at {crop_t:.1f}s centre ({cx_pct:.0f}%,{cy_pct:.0f}%): verify full label + >=48px side padding",
        ", ".join(f"crops/{p.name}" for p in crop_paths) if crop_paths else "-",
    )

    # 7. Audio loudness
    lufs, tp = measure_loudness(args.video)
    if lufs is None or tp is None:
        add("AUDIO-LOUDNESS", "FAIL", "Could not measure ebur128 loudness", "-")
    elif abs(lufs + 14.0) <= 1.0 and tp <= -1.0:
        st = "PASS" if abs(lufs + 14.0) <= 0.5 else "WARN"
        add("AUDIO-LOUDNESS", st, f"Integrated {lufs:.1f} LUFS (target -14.0), true peak {tp:.1f} dBTP (<= -1.0)", str(args.video.name))
    else:
        add("AUDIO-LOUDNESS", "FAIL", f"Integrated {lufs:.1f} LUFS, true peak {tp:.1f} dBTP (out of spec)", str(args.video.name))

    # 8. Audio leading silence
    main_sil = measure_leading_silence_ms(args.video)
    sil_notes = [f"main={main_sil:.0f}ms"]
    sil_warn = main_sil > 1000.0
    if args.audio_dir and args.audio_dir.is_dir():
        for af in sorted(args.audio_dir.iterdir()):
            if af.suffix.lower() in (".mp3", ".wav", ".m4a", ".aac", ".ogg"):
                ms = measure_leading_silence_ms(af)
                sil_notes.append(f"{af.name}={ms:.0f}ms")
                if "vo" in af.name.lower() or "sfx" in af.name.lower():
                    if ms > 80.0:
                        sil_warn = True
    add(
        "AUDIO-SILENCE",
        "WARN" if sil_warn else "PASS",
        "; ".join(sil_notes),
        str(args.audio_dir) if args.audio_dir else str(args.video.name),
    )

    # 9. Logo SHA-256 audit
    sha_table: list[tuple[str, str, str]] = []
    if args.brand_dir and args.brand_dir.is_dir():
        purged = []
        derivs = []
        canon_vals = set(_tc_mod.KNOWN_CANONICAL_SHAS.values())
        for bf in sorted(args.brand_dir.iterdir()):
            if bf.is_file() and bf.suffix.lower() in (".svg", ".png", ".jpg", ".jpeg", ".ico"):
                h = sha256_file(bf)
                if h[:16] in _tc_mod.PURGED_LOGO_PREFIXES or re.search(r"(legacy-mark|placeholder-logo)", bf.name, re.IGNORECASE):
                    tag = "PURGED/BANNED"
                    purged.append(bf.name)
                elif h in canon_vals:
                    tag = "CANONICAL"
                elif "logo" in bf.name.lower() and "outlined" in bf.name.lower():
                    tag = "DERIVATIVE (flag)"
                    derivs.append(f"{bf.name} ({h[:12]})")
                else:
                    tag = "OTHER"
                sha_table.append((bf.name, h[:16], tag))
        if purged:
            add("LOGO-SHA", "FAIL", f"Purged/banned brand asset(s): {', '.join(purged)}", str(args.brand_dir))
        elif derivs:
            add("LOGO-SHA", "WARN", f"Derivative logo present (verify equivalence & owner approval): {', '.join(derivs)}", str(args.brand_dir))
        else:
            add("LOGO-SHA", "PASS", f"Audited {len(sha_table)} brand file(s); zero purged/banned logos", str(args.brand_dir))
    else:
        add("LOGO-SHA", "REVIEW", "No --brand-dir supplied; inspect logos visually in hook/end frames", "frames/hook-1.5s.png, frames/end-last.png")

    # 10. Banned-term scan across text files
    scan_hits: list[str] = []
    for tf in args.text_file:
        if tf.is_file():
            txt = tf.read_text(encoding="utf-8", errors="replace")
            for ln, line in enumerate(txt.splitlines(), 1):
                if re.search(r"^\s*(//|/\*|<!--)", line):
                    continue
                m1 = _tc_mod.BANNED_COPY_RE.search(line)
                m2 = _tc_mod.BANNED_VISUAL_REF_RE.search(line)
                if m1:
                    scan_hits.append(f"{tf.name}:{ln} '{m1.group(0)}'")
                if m2:
                    scan_hits.append(f"{tf.name}:{ln} '{m2.group(0)}'")
    if args.text_file:
        add("BANNED-SCAN", "PASS" if not scan_hits else "FAIL", "Zero banned buzzwords/legacy refs" if not scan_hits else "; ".join(scan_hits[:8]), ", ".join(p.name for p in args.text_file))
    else:
        add("BANNED-SCAN", "REVIEW", "No --text-file supplied for copy/composition scan", "-")

    # 11. Sampled beat frames + palette/neon-wash probe
    if args.beat_times.strip():
        times = [float(x.strip()) for x in args.beat_times.split(",") if x.strip()]
    else:
        n = 6
        times = [round(duration * (i + 0.5) / n, 1) for i in range(n)]
    beat_files = []
    luma_samples = []
    neon_max = 0.0
    for t in times:
        if 0.0 <= t < duration:
            bf = frames_dir / f"beat-{t:.1f}s.png"
            if extract_frame_png(args.video, t, bf):
                beat_files.append(f"frames/{bf.name}")
            rgb = decode_rgb_frame_bytes(args.video, t)
            mean_y, _, neon_r = frame_stats(rgb)
            luma_samples.append(f"{t:.1f}s:{'light' if mean_y >= 150 else 'dark'}({mean_y:.0f})")
            if neon_r > neon_max:
                neon_max = neon_r
    if neon_max > 0.12:
        add("PALETTE-MATCH", "WARN", f"High-saturation purple/blue wash detected ({neon_max*100:.1f}% px); luma={', '.join(luma_samples)}", ", ".join(beat_files))
    else:
        add("PALETTE-MATCH", "PASS", f"No neon purple/blue wash (max {neon_max*100:.1f}% px); {', '.join(luma_samples)}", ", ".join(beat_files))

    # 12. Treatment Gate 1 surface check summary
    if args.treatment and args.treatment.is_file():
        tc_res, tc_fails = _tc_mod.check_treatment(args.treatment, [])
        tc_map = {cid: (st, det) for cid, st, det in tc_res}
        for key in ("SURFACE-DESKTOP", "SURFACE-MOBILE", "TEXT-DENSITY"):
            if key in tc_map:
                add(f"TRT-{key}", tc_map[key][0], tc_map[key][1], args.treatment.name)
    else:
        add("SURFACES", "REVIEW", "Verify real desktop & mobile product screens in sampled beat frames", ", ".join(beat_files))

    # Write report.md
    passes = sum(1 for _, st, _, _ in rows if st == "PASS")
    warns = sum(1 for _, st, _, _ in rows if st == "WARN")
    reviews = sum(1 for _, st, _, _ in rows if st == "REVIEW")
    fails = sum(1 for _, st, _, _ in rows if st == "FAIL")

    lines = [
        f"# Director's Cut Report — `{args.video.name}`",
        "",
        f"- **Video:** `{args.video}` ({vw}x{vh}, {fps:.2f} fps, {duration:.2f}s, {nb_frames} frames)",
        f"- **Verdict:** **{'FAIL (do not deliver)' if fails else ('CONDITIONAL / REVIEW' if (warns or reviews) else 'PASS')}**",
        f"- **Counts:** {passes} PASS · {warns} WARN · {reviews} REVIEW · {fails} FAIL",
        "",
        "## Gate 2 Rubric Results",
        "",
        "| Check | Status | Detail | Evidence |",
        "|---|---|---|---|",
    ]
    for cid, st, det, ev in rows:
        safe_det = det.replace("|", "\\|")
        lines.append(f"| `{cid}` | **{st}** | {safe_det} | {ev} |")

    if sha_table:
        lines.extend([
            "",
            "## Brand Asset SHA-256 Audit",
            "",
            "| File | SHA-256 (16) | Status |",
            "|---|---|---|",
        ])
        for fname, h16, tag in sha_table:
            lines.append(f"| `{fname}` | `{h16}` | {tag} |")

    lines.extend([
        "",
        "## Human / Eye-Review Checklist",
        "",
        "- [ ] Hook clarity at `frames/hook-1.5s.png` and `frames/hook-2.8s.png`",
        "- [ ] 3-crop legibility (`crops/crop-1.2x.png`, `crop-1.6x.png`, `crop-2.0x.png`): full label + >=48 px side padding",
        "- [ ] Desktop and mobile product screens readable at arm's length (no fake UI, no ₹ amounts, no personal names)",
        "- [ ] Rendered logo matches canonical export-2 geometry in open & close frames",
        "- [ ] Music surge hits URL/close cleanly and fades without clipping",
        "",
        "## Next actions",
        f"- [ ] Review Gate 2 frames and resolve any FAIL/WARN rows | owner | due: 2026-12-23 | {(args.out / 'report.md')}",
        "",
    ])

    report_path = args.out / "report.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
