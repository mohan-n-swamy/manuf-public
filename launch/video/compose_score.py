#!/usr/bin/env python3
"""
Compose an original 68.0s cinematic percussion + ambient stereo score for the
manuf v2.0 Launch Film. Pure Python stdlib (zero external deps, MIT-dedicated).

Exact beat map (mirrors index.html & sub-compositions):
   0.0 -  6.5s : Twilight bookend open — quiet A-minor-9 pad + soft chimes
   6.5 - 13.5s : Paper chaos — ticking rimshots + muted pulse + riser
  13.5 - 18.0s : Title reveal — deep taiko sub impact + still breath
  18.0 - 25.0s : Six-stage assembly line — warm grounded builder groove
  25.0 - 28.5s : Real overview screen — rising tension + snare build
  28.5 - 34.5s : WALL SMASH — massive sledgehammer impact at 28.5s + stomp
  34.5 - 41.0s : Real CLI workflow proof — driving bass & crisp rimshots
  41.0 - 46.0s : Single-station --only terminal — tight clockwork hits
  46.0 - 52.0s : THE VALLEY — near-silent heartbeat honesty beat (N_post = 0)
  52.0 - 56.5s : Calm handover — gentle rising pad swell
  56.5 - 60.0s : Climax 6-stage rapid-fire flash montage (every 0.58s)
  60.0 - 68.0s : Bookend close — huge resolve hit + warm fifth chord tail
"""
from __future__ import annotations

import math
import os
import random
import struct
import wave

SR = 48000
DUR = 68.0
N = int(SR * DUR)

L = [0.0] * N
R = [0.0] * N

rng = random.Random(20261226)


def add_stereo(start_s: float, samples_l: list[float], samples_r: list[float] | None = None) -> None:
    i0 = int(start_s * SR)
    if samples_r is None:
        samples_r = samples_l
    end = min(N, i0 + len(samples_l))
    for i in range(max(0, i0), end):
        idx = i - i0
        L[i] += samples_l[idx]
        R[i] += samples_r[idx]


def env_ad(t: float, a: float, d: float) -> float:
    if t < 0:
        return 0.0
    if t < a:
        return t / max(a, 1e-6)
    return math.exp(-(t - a) / max(d, 1e-6))


def taiko(amp: float = 0.65, f0: float = 115.0, f1: float = 42.0, dur: float = 0.55, grit: float = 0.18):
    n = int(dur * SR)
    ol, or_ = [0.0] * n, [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / SR
        freq = f1 + (f0 - f1) * math.exp(-t * 16.0)
        phase += 2.0 * math.pi * freq / SR
        body = math.sin(phase) * env_ad(t, 0.004, 0.19)
        sub = math.sin(phase * 0.5) * 0.35 * env_ad(t, 0.006, 0.25)
        punch = rng.uniform(-1.0, 1.0) * grit * env_ad(t, 0.001, 0.018)
        s = math.tanh((body + sub + punch) * 1.45) * amp
        ol[i] = s
        or_[i] = s * 0.96
    return ol, or_


def rimshot(amp: float = 0.22, freq: float = 1450.0, pan: float = 0.0):
    n = int(0.085 * SR)
    ol, or_ = [0.0] * n, [0.0] * n
    lg = math.sqrt(0.5 * (1.0 - pan))
    rg = math.sqrt(0.5 * (1.0 + pan))
    for i in range(n):
        t = i / SR
        click = math.sin(2 * math.pi * freq * t) * 0.5 + math.sin(2 * math.pi * freq * 1.62 * t) * 0.3
        noise = rng.uniform(-1.0, 1.0) * 0.55
        s = (click + noise) * env_ad(t, 0.0008, 0.014) * amp
        ol[i] = s * lg
        or_[i] = s * rg
    return ol, or_


def station_tick(amp: float = 0.30, freq: float = 740.0):
    n = int(0.14 * SR)
    ol, or_ = [0.0] * n, [0.0] * n
    for i in range(n):
        t = i / SR
        s = (
            math.sin(2 * math.pi * freq * t) * 0.6
            + math.sin(2 * math.pi * (freq * 0.5) * t) * 0.35
            + rng.uniform(-0.25, 0.25)
        ) * env_ad(t, 0.001, 0.025) * amp
        ol[i] = or_[i] = s
    return ol, or_


def smash_impact(amp: float = 0.96):
    n = int(1.6 * SR)
    ol, or_ = [0.0] * n, [0.0] * n
    phase = 0.0
    lp_l = lp_r = 0.0
    for i in range(n):
        t = i / SR
        freq = 32.0 + 132.0 * math.exp(-t * 9.0)
        phase += 2 * math.pi * freq / SR
        boom = math.sin(phase) * env_ad(t, 0.002, 0.42)
        crack_l = rng.uniform(-1.0, 1.0) * env_ad(t, 0.001, 0.09)
        crack_r = rng.uniform(-1.0, 1.0) * env_ad(t, 0.001, 0.09)
        debris = math.sin(2 * math.pi * (410 + 170 * math.sin(t * 23)) * t) * 0.08 * env_ad(t - 0.06, 0.005, 0.18)
        lp_l = 0.72 * lp_l + 0.28 * crack_l
        lp_r = 0.72 * lp_r + 0.28 * crack_r
        ol[i] = math.tanh((boom * 0.95 + crack_l * 0.45 + lp_l * 0.55 + debris) * 1.6) * amp
        or_[i] = math.tanh((boom * 0.95 + crack_r * 0.45 + lp_r * 0.55 - debris * 0.5) * 1.6) * amp
    return ol, or_


def chime(freq: float, amp: float = 0.12, dur: float = 1.9, pan: float = 0.0):
    n = int(dur * SR)
    ol, or_ = [0.0] * n, [0.0] * n
    lg = math.sqrt(0.5 * (1.0 - pan))
    rg = math.sqrt(0.5 * (1.0 + pan))
    for i in range(n):
        t = i / SR
        s = (
            math.sin(2 * math.pi * freq * t) * 0.70
            + math.sin(2 * math.pi * freq * 2.0 * t) * 0.22
            + math.sin(2 * math.pi * freq * 3.01 * t) * 0.08
        ) * env_ad(t, 0.008, dur * 0.32) * amp
        ol[i] = s * lg
        or_[i] = s * rg
    return ol, or_


def riser(start_s: float, dur: float, amp: float = 0.22) -> None:
    n = int(dur * SR)
    ol, or_ = [0.0] * n, [0.0] * n
    lp = 0.0
    phase = 0.0
    for i in range(n):
        u = i / n
        t = i / SR
        freq = 110.0 * (2.7 ** u)
        phase += 2 * math.pi * freq / SR
        noise = rng.uniform(-1.0, 1.0)
        lp = (0.94 - 0.5 * u) * lp + (0.06 + 0.5 * u) * noise
        env = (u ** 2.3) * (1.0 - max(0.0, (u - 0.96) / 0.04))
        s = (math.sin(phase) * 0.38 + lp * 0.85) * env * amp
        ol[i] = s * (0.85 + 0.15 * math.sin(t * 6.0))
        or_[i] = s * (0.85 - 0.15 * math.sin(t * 6.0))
    add_stereo(start_s, ol, or_)


def pad_segment(start_s: float, dur: float, freqs: list[float], amp: float = 0.08, fade_in: float = 1.0, fade_out: float = 1.0) -> None:
    n = int(dur * SR)
    ol, or_ = [0.0] * n, [0.0] * n
    for i in range(n):
        t = i / SR
        env = 1.0
        if t < fade_in:
            env = 0.5 * (1.0 - math.cos(math.pi * t / max(fade_in, 1e-4)))
        if t > dur - fade_out:
            rem = max(0.0, dur - t)
            env *= 0.5 * (1.0 - math.cos(math.pi * rem / max(fade_out, 1e-4)))
        sl = sr = 0.0
        for idx, f in enumerate(freqs):
            det = 0.18 if idx % 2 == 0 else -0.18
            sl += math.sin(2 * math.pi * (f - det) * t + idx * 0.7) / len(freqs)
            sr += math.sin(2 * math.pi * (f + det) * t + idx * 1.1) / len(freqs)
        sl += 0.18 * math.sin(2 * math.pi * freqs[0] * 2.0 * t)
        sr += 0.18 * math.sin(2 * math.pi * freqs[0] * 2.0 * t)
        ol[i] = sl * env * amp
        or_[i] = sr * env * amp
    add_stereo(start_s, ol, or_)


def bass_pulse(start_s: float, dur: float, bpm: float, root_hz: float = 55.0, amp: float = 0.22) -> None:
    beat = 60.0 / bpm
    t = 0.0
    while t < dur - 0.05:
        n = int(min(beat * 0.88, dur - t) * SR)
        ol, or_ = [0.0] * n, [0.0] * n
        for i in range(n):
            u = i / SR
            s = math.sin(2 * math.pi * root_hz * u) + 0.35 * math.sin(2 * math.pi * root_hz * 2.0 * u)
            s = math.tanh(s * 1.35) * env_ad(u, 0.012, beat * 0.38) * amp
            ol[i] = or_[i] = s
        add_stereo(start_s + t, ol, or_)
        t += beat


# 1. Twilight bookend open (0.0 - 6.5s) — audible right from 0.05s!
pad_segment(0.0, 6.6, [55.0, 110.0, 164.81, 196.0], amp=0.068, fade_in=0.25, fade_out=0.6)
add_stereo(0.08, *chime(440.0, amp=0.070, dur=2.2, pan=-0.25))
for ct, cf, cp in [(1.8, 523.25, 0.25), (3.6, 392.0, -0.18), (5.1, 659.25, 0.30)]:
    add_stereo(ct, *chime(cf, amp=0.055, dur=2.0, pan=cp))

# 2. Paper chaos (6.5 - 13.5s)
pad_segment(6.5, 7.1, [65.41, 130.81, 196.0], amp=0.070, fade_in=0.3, fade_out=0.4)
for k in range(14):
    add_stereo(6.7 + k * 0.5, *rimshot(amp=0.16 if k % 2 == 0 else 0.09, freq=1320 + (k % 3) * 140, pan=-0.22 if k % 2 == 0 else 0.22))
add_stereo(6.5, *taiko(amp=0.48, f0=102, f1=44, dur=0.5))
add_stereo(9.0, *taiko(amp=0.40, f0=96, f1=45, dur=0.45))
add_stereo(11.0, *taiko(amp=0.44, f0=104, f1=43, dur=0.45))
riser(11.8, 1.65, amp=0.20)

# 3. Title reveal (13.5 - 18.0s)
add_stereo(13.5, *taiko(amp=0.90, f0=130, f1=34, dur=1.2, grit=0.22))
pad_segment(13.5, 4.1, [55.0, 110.0, 164.81, 220.0], amp=0.095, fade_in=0.05, fade_out=1.0)
add_stereo(13.55, *chime(220.0, amp=0.10, dur=3.0, pan=0.0))

# 4. Six-stage assembly line groove (18.0 - 25.0s)
add_stereo(18.0, *taiko(amp=0.68, f0=116, f1=40, dur=0.6))
pad_segment(18.0, 7.0, [73.42, 110.0, 146.83, 220.0], amp=0.080, fade_in=0.2, fade_out=0.3)
bass_pulse(18.0, 7.0, bpm=116, root_hz=73.42, amp=0.19)
for k in range(6):
    ts = 18.5 + k * 0.95
    add_stereo(ts, *station_tick(amp=0.32, freq=520 + k * 65))
    add_stereo(ts, *rimshot(amp=0.16, freq=1420 + k * 55, pan=(-0.25 if k % 2 == 0 else 0.25)))

# 5. Real overview screen + build to smash (25.0 - 28.5s)
pad_segment(25.0, 3.5, [65.41, 98.0, 130.81], amp=0.085, fade_in=0.15, fade_out=0.15)
for ts, a in [(25.0, 0.50), (25.9, 0.54), (26.6, 0.58), (27.2, 0.62), (27.7, 0.68), (28.1, 0.72)]:
    add_stereo(ts, *taiko(amp=a, f0=110 + (ts - 25.0) * 6, f1=40, dur=0.35))
riser(26.7, 1.75, amp=0.27)

# 6. WALL SMASH (28.5 - 34.5s)
add_stereo(28.5, *smash_impact(amp=0.96))
pad_segment(28.5, 6.0, [55.0, 82.41, 110.0, 164.81], amp=0.11, fade_in=0.05, fade_out=0.35)
bass_pulse(29.0, 5.4, bpm=120, root_hz=55.0, amp=0.26)
for k in range(11):
    t_k = 29.0 + k * 0.5
    add_stereo(t_k, *taiko(amp=0.52 if k % 2 == 0 else 0.34, f0=106, f1=42, dur=0.34))
    add_stereo(t_k + 0.25, *rimshot(amp=0.18, freq=1600, pan=0.22 if k % 2 == 0 else -0.22))

# 7. Real CLI workflow proof (34.5 - 41.0s)
pad_segment(34.5, 6.5, [65.41, 98.0, 130.81, 196.0], amp=0.095, fade_in=0.1, fade_out=0.25)
bass_pulse(34.5, 6.3, bpm=124, root_hz=65.41, amp=0.25)
step = 60.0 / 124.0
k = 0
while 34.5 + k * step < 40.7:
    ts = 34.5 + k * step
    add_stereo(ts, *taiko(amp=0.56 if k % 2 == 0 else 0.34, f0=112, f1=41, dur=0.30, grit=0.20))
    add_stereo(ts + step * 0.5, *rimshot(amp=0.19, freq=1620, pan=0.24 if k % 2 == 0 else -0.24))
    k += 1

# 8. Single-station --only terminal (41.0 - 46.0s)
pad_segment(41.0, 5.0, [55.0, 82.41, 110.0, 164.81], amp=0.095, fade_in=0.1, fade_out=0.3)
for idx, ts in enumerate([41.15, 42.6, 44.1]):
    add_stereo(ts, *taiko(amp=0.66, f0=120, f1=38, dur=0.45))
    add_stereo(ts, *station_tick(amp=0.35, freq=660 + idx * 120))
for k in range(10):
    add_stereo(41.0 + k * 0.5, *rimshot(amp=0.14, freq=1500, pan=-0.2 if k % 2 == 0 else 0.2))

# 9. THE VALLEY — Honesty Beat (46.0 - 52.0s): drastic drop to near silence!
pad_segment(46.0, 6.1, [55.0, 82.41, 110.0], amp=0.036, fade_in=0.35, fade_out=0.55)
for hb in [46.5, 48.0, 49.5, 51.0]:
    add_stereo(hb, *taiko(amp=0.20, f0=72, f1=38, dur=0.35, grit=0.03))
    add_stereo(hb + 0.24, *taiko(amp=0.13, f0=68, f1=36, dur=0.28, grit=0.02))

# 10. Calm handover swell (52.0 - 56.5s)
pad_segment(52.0, 4.7, [73.42, 110.0, 146.83, 220.0], amp=0.115, fade_in=0.7, fade_out=0.25)
riser(53.2, 3.25, amp=0.22)
for ts in [52.0, 53.3, 54.4, 55.3, 55.9]:
    add_stereo(ts, *taiko(amp=0.52, f0=110, f1=40, dur=0.42))

# 11. Climax 6-stage rapid-fire flash montage (56.5 - 60.0s)
for j in range(6):
    ts = 56.5 + j * 0.58
    amp = 0.62 + 0.30 * (j / 5.0)
    add_stereo(ts, *taiko(amp=amp, f0=118 + j * 5, f1=36, dur=0.30, grit=0.26))
    add_stereo(ts, *rimshot(amp=0.26, freq=1600 + j * 80, pan=-0.32 if j % 2 == 0 else 0.32))

# 12. Bookend close & resolve (60.0 - 68.0s)
add_stereo(60.0, *taiko(amp=0.95, f0=132, f1=32, dur=1.6, grit=0.20))
pad_segment(60.0, 7.8, [110.0, 164.81, 220.0, 329.63], amp=0.080, fade_in=0.05, fade_out=2.6)
add_stereo(60.15, *chime(440.0, amp=0.068, dur=3.5, pan=-0.2))
add_stereo(60.50, *chime(659.25, amp=0.058, dur=3.8, pan=0.2))
add_stereo(63.40, *chime(220.0, amp=0.050, dur=3.5, pan=0.0))

out_dir = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(out_dir, "assets", "audio"), exist_ok=True)
wav_path = os.path.join(out_dir, "assets", "audio", "score.wav")

peak = max(max(abs(x) for x in L), max(abs(x) for x in R), 1e-6)
gain = 0.90 / peak
with wave.open(wav_path, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    buf = bytearray(N * 4)
    for i in range(N):
        fade = 1.0
        if i > N - int(0.45 * SR):
            fade = max(0.0, (N - i) / (0.45 * SR))
        sl = max(-1.0, min(1.0, math.tanh(L[i] * gain * 1.12) * fade))
        sr = max(-1.0, min(1.0, math.tanh(R[i] * gain * 1.12) * fade))
        struct.pack_into("<hh", buf, i * 4, int(sl * 32767), int(sr * 32767))
    wf.writeframes(buf)

print(f"Wrote {wav_path} ({DUR}s, {SR}Hz stereo, raw peak={peak:.3f})")
