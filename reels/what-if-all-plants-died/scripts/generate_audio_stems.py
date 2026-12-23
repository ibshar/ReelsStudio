#!/usr/bin/env python3
"""Generate cinematic apocalyptic -> hopeful BGM + timestamp-locked SFX stems, duck under VO, and master to -14.2 LUFS."""

from __future__ import annotations

import json
import math
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 48000
DURATION = 116.182
N_SAMPLES = int(round(SR * DURATION))


def write_stereo_wav(path: Path, left: np.ndarray, right: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    stereo = np.stack([np.clip(left, -0.99, 0.99), np.clip(right, -0.99, 0.99)], axis=1)
    pcm = (stereo * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def one_pole_lowpass(x: np.ndarray, cutoff_hz: float) -> np.ndarray:
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / SR
    alpha = dt / (rc + dt)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += alpha * (x[i] - acc)
        y[i] = acc
    return y


def generate_bgm(out_path: Path) -> None:
    """Evolving cinematic score: mysterious suspense -> dark tension -> apocalyptic climax -> hopeful piano."""
    t = np.arange(N_SAMPLES, dtype=np.float64) / SR
    rng = np.random.default_rng(7701)

    # Dark suspense & apocalyptic orchestral pads (0.00 - 96.42s)
    dark_chords = [
        (0.00, 12.12, [73.42, 110.00, 146.83, 174.61, 220.00]),   # Dm9 (Lush -> Hook)
        (12.12, 25.93, [58.27, 87.31, 116.54, 155.56]),           # Bbm / tension (Food chain)
        (25.93, 41.96, [55.00, 98.00, 130.81, 164.81]),           # Am7 / Gsus (Oxygen crisis)
        (41.96, 58.97, [49.00, 98.00, 146.83, 174.61]),           # Gm/D abyssal (Oceans)
        (58.97, 77.46, [65.41, 103.83, 155.56, 196.00]),          # Cm7/Ab tension (Civilization)
        (77.46, 96.42, [55.00, 82.41, 110.00, 146.83, 164.81]),   # A7sus4 -> Dm climax (Wasteland)
    ]

    pad_l = np.zeros(N_SAMPLES, dtype=np.float64)
    pad_r = np.zeros(N_SAMPLES, dtype=np.float64)

    for start, end, freqs in dark_chords:
        i0 = max(0, int((start - 0.40) * SR))
        i1 = min(N_SAMPLES, int((end + 0.35) * SR))
        seg_t = t[i0:i1]
        env = np.ones_like(seg_t)
        fade_s = int(0.60 * SR)
        if len(env) > 2 * fade_s:
            env[:fade_s] = np.sin(np.linspace(0, math.pi / 2, fade_s)) ** 2
            env[-fade_s:] = np.cos(np.linspace(0, math.pi / 2, fade_s)) ** 2

        seg_l = np.zeros_like(seg_t)
        seg_r = np.zeros_like(seg_t)
        for k, f in enumerate(freqs):
            detune = 0.0032 * (1 if k % 2 == 0 else -1)
            vib = 0.14 * np.sin(2.0 * math.pi * 0.22 * seg_t + k * 0.7)
            ph_l = 2.0 * math.pi * (f * (1.0 - detune)) * seg_t + vib
            ph_r = 2.0 * math.pi * (f * (1.0 + detune)) * seg_t - vib
            osc_l = 0.72 * np.sin(ph_l) + 0.22 * np.sin(2.0 * ph_l) + 0.06 * np.sin(3.0 * ph_l)
            osc_r = 0.72 * np.sin(ph_r) + 0.22 * np.sin(2.0 * ph_r) + 0.06 * np.sin(3.0 * ph_r)
            w = 0.32 if k == 0 else 0.19
            seg_l += w * osc_l
            seg_r += w * osc_r

        pad_l[i0:i1] += seg_l * env
        pad_r[i0:i1] += seg_r * env

    # Moment of eerie drop after "Gone." (7.28 - 8.10s)
    drop_mask = np.ones(N_SAMPLES, dtype=np.float64)
    d0, d1 = int(7.15 * SR), int(8.25 * SR)
    drop_len = d1 - d0
    dip = 1.0 - 0.85 * np.sin(np.linspace(0, math.pi, drop_len)) ** 1.5
    drop_mask[d0:d1] = dip

    # Dark suspense rhythmic sub-pulse (12.12 - 95.8s), swelling toward Scene 6 climax
    bpm_freq = 74.0 / 60.0
    pulse_phase = (t * bpm_freq) % 1.0
    pulse_env = np.exp(-pulse_phase * 7.2) * np.where((t >= 12.12) & (t <= 95.8), 1.0, 0.0)
    climax_boost = 1.0 + 0.55 * np.exp(-((t - 86.0) / 10.0) ** 2)
    pulse_wave = np.sin(2.0 * math.pi * 58.0 * t) * pulse_env * climax_boost * 0.22

    # Apocalyptic sub-rumble bed (26.0 - 95.8s)
    rumble_noise = one_pole_lowpass(rng.normal(0.0, 0.16, N_SAMPLES), 115.0)
    rumble_env = np.where((t >= 25.9) & (t <= 95.8), 0.35 + 0.45 * np.clip((t - 58.0) / 30.0, 0.0, 1.0), 0.0)
    rumble = rumble_noise * rumble_env

    # Scene 7 (96.42 - 116.18s): Hopeful cinematic felt piano + warm strings (Fmaj9 -> Cmaj7 -> Dm9 -> F)
    hopeful_chords = [
        (96.60, 101.50, [87.31, 130.81, 174.61, 220.00, 261.63]),   # Fmaj9
        (101.50, 106.40, [65.41, 130.81, 196.00, 246.94, 293.66]),  # Cmaj9
        (106.40, 111.30, [73.42, 110.00, 174.61, 220.00, 261.63]),  # Dm9
        (111.30, 116.18, [87.31, 130.81, 174.61, 220.00, 349.23]),  # Fmaj7 resolve
    ]
    piano_l = np.zeros(N_SAMPLES, dtype=np.float64)
    piano_r = np.zeros(N_SAMPLES, dtype=np.float64)

    for start, end, freqs in hopeful_chords:
        i0 = int(start * SR)
        i1 = min(N_SAMPLES, int((end + 0.8) * SR))
        seg_t = t[i0:i1]
        env = np.ones_like(seg_t)
        fade_s = int(0.55 * SR)
        if len(env) > 2 * fade_s:
            env[:fade_s] = np.sin(np.linspace(0, math.pi / 2, fade_s)) ** 2
            env[-fade_s:] = np.cos(np.linspace(0, math.pi / 2, fade_s)) ** 2
        warm_l = np.zeros_like(seg_t)
        warm_r = np.zeros_like(seg_t)
        for k, f in enumerate(freqs):
            ph_l = 2.0 * math.pi * (f * 0.998) * seg_t
            ph_r = 2.0 * math.pi * (f * 1.002) * seg_t
            warm_l += 0.22 * (0.80 * np.sin(ph_l) + 0.20 * np.sin(2.0 * ph_l))
            warm_r += 0.22 * (0.80 * np.sin(ph_r) + 0.20 * np.sin(2.0 * ph_r))
        piano_l[i0:i1] += warm_l * env
        piano_r[i0:i1] += warm_r * env

        # Gentle felt-piano arpeggio notes every 0.62s
        note_times = np.arange(start + 0.05, end - 0.15, 0.62)
        for n_idx, nt in enumerate(note_times):
            ni0 = int(nt * SR)
            n_dur = min(int(1.8 * SR), N_SAMPLES - ni0)
            if n_dur <= 0:
                continue
            lt = np.arange(n_dur, dtype=np.float64) / SR
            nf = freqs[(n_idx % (len(freqs) - 1)) + 1]
            n_env = np.exp(-lt / 0.55)
            n_env[: min(80, n_dur)] *= np.linspace(0.0, 1.0, min(80, n_dur))
            note = (0.75 * np.sin(2.0 * math.pi * nf * lt) + 0.25 * np.sin(4.0 * math.pi * nf * lt)) * n_env * 0.26
            pan = 0.5 + 0.18 * math.sin(n_idx * 1.1)
            piano_l[ni0 : ni0 + n_dur] += note * (1.0 - pan * 0.3)
            piano_r[ni0 : ni0 + n_dur] += note * (0.7 + pan * 0.3)

    # Low-pass master bed strictly below 460 Hz so VO 500Hz-4kHz stays pristine
    dark_l = (pad_l + pulse_wave + rumble) * drop_mask
    dark_r = (pad_r + pulse_wave + rumble) * drop_mask
    mix_l = one_pole_lowpass(dark_l + piano_l, 450.0)
    mix_r = one_pole_lowpass(dark_r + piano_r, 450.0)

    # Fade in 0.40s, fade out 2.00s
    fi = int(0.40 * SR)
    fo = int(2.00 * SR)
    mix_l[:fi] *= np.linspace(0.0, 1.0, fi)
    mix_r[:fi] *= np.linspace(0.0, 1.0, fi)
    mix_l[-fo:] *= np.linspace(1.0, 0.0, fo)
    mix_r[-fo:] *= np.linspace(1.0, 0.0, fo)

    peak = max(np.max(np.abs(mix_l)), np.max(np.abs(mix_r)), 1e-6)
    scale = 0.30 / peak
    write_stereo_wav(out_path, mix_l * scale, mix_r * scale)


def add_sub_thump(buf_l: np.ndarray, buf_r: np.ndarray, t0: float, amp: float = 0.62, f_start: float = 120.0, f_end: float = 34.0, dur: float = 0.28) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(int(dur * SR), N_SAMPLES - i0)
    if n <= 0:
        return
    lt = np.arange(n, dtype=np.float64) / SR
    freq = f_end + (f_start - f_end) * np.exp(-lt / 0.045)
    phase = 2.0 * math.pi * np.cumsum(freq) / SR
    env = np.exp(-lt / (dur * 0.34))
    env[: min(64, n)] *= np.linspace(0.0, 1.0, min(64, n))
    sig = np.sin(phase) * env * amp
    buf_l[i0 : i0 + n] += sig
    buf_r[i0 : i0 + n] += sig


def add_heartbeat(buf_l: np.ndarray, buf_r: np.ndarray, t0: float, amp: float = 0.45) -> None:
    add_sub_thump(buf_l, buf_r, t0, amp=amp, f_start=92.0, f_end=36.0, dur=0.18)
    add_sub_thump(buf_l, buf_r, t0 + 0.22, amp=amp * 0.72, f_start=84.0, f_end=34.0, dur=0.18)


def add_whoosh(buf_l: np.ndarray, buf_r: np.ndarray, t0: float, dur: float = 0.36, amp: float = 0.26, reverse: bool = False, rng: np.random.Generator | None = None) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(int(dur * SR), N_SAMPLES - i0)
    if n <= 0:
        return
    if rng is None:
        rng = np.random.default_rng(7701)
    noise = rng.normal(0.0, 1.0, n)
    lt = np.linspace(0.0, 1.0, n)
    env = ((lt ** 2.3) * np.exp(-(1.0 - lt) * 1.1)) if reverse else (np.sin(lt * math.pi) ** 1.3)
    band = (one_pole_lowpass(noise, 4600.0) - one_pole_lowpass(noise, 380.0)) * env * amp
    buf_l[i0 : i0 + n] += band * 1.08
    buf_r[i0 : i0 + n] += band * 0.92


def add_ui_tick(buf_l: np.ndarray, buf_r: np.ndarray, t0: float, freq: float = 2100.0, amp: float = 0.13) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(int(0.045 * SR), N_SAMPLES - i0)
    if n <= 0:
        return
    lt = np.arange(n, dtype=np.float64) / SR
    env = np.exp(-lt / 0.0085)
    env[: min(24, n)] *= np.linspace(0.0, 1.0, min(24, n))
    sig = (np.sin(2.0 * math.pi * freq * lt) + 0.35 * np.sin(2.0 * math.pi * freq * 1.5 * lt)) * env * amp
    buf_l[i0 : i0 + n] += sig
    buf_r[i0 : i0 + n] += sig


def add_alarm_ping(buf_l: np.ndarray, buf_r: np.ndarray, t0: float, freq: float = 1480.0, amp: float = 0.11) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(int(0.18 * SR), N_SAMPLES - i0)
    if n <= 0:
        return
    lt = np.arange(n, dtype=np.float64) / SR
    env = np.exp(-lt / 0.055)
    env[: min(32, n)] *= np.linspace(0.0, 1.0, min(32, n))
    sig = np.sin(2.0 * math.pi * freq * lt) * env * amp
    buf_l[i0 : i0 + n] += sig
    buf_r[i0 : i0 + n] += sig * 0.88


def add_glitch_burst(buf_l: np.ndarray, buf_r: np.ndarray, t0: float, dur: float = 0.14, amp: float = 0.18, rng: np.random.Generator | None = None) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(int(dur * SR), N_SAMPLES - i0)
    if n <= 0:
        return
    if rng is None:
        rng = np.random.default_rng(7701)
    raw = rng.normal(0.0, 1.0, n)
    gate = (np.sin(np.linspace(0, 7 * math.pi, n)) > 0).astype(np.float64)
    band = (one_pole_lowpass(raw, 5500.0) - one_pole_lowpass(raw, 900.0)) * gate * amp
    buf_l[i0 : i0 + n] += band
    buf_r[i0 : i0 + n] -= band * 0.9


def add_chime(buf_l: np.ndarray, buf_r: np.ndarray, t0: float, base_freq: float = 1046.5, amp: float = 0.14) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(int(0.45 * SR), N_SAMPLES - i0)
    if n <= 0:
        return
    lt = np.arange(n, dtype=np.float64) / SR
    env = np.exp(-lt / 0.14)
    env[: min(48, n)] *= np.linspace(0.0, 1.0, min(48, n))
    sig = (0.60 * np.sin(2.0 * math.pi * base_freq * lt) + 0.25 * np.sin(2.0 * math.pi * (base_freq * 1.5) * lt) + 0.15 * np.sin(2.0 * math.pi * (base_freq * 2.0) * lt)) * env * amp
    buf_l[i0 : i0 + n] += sig
    buf_r[i0 : i0 + n] += sig


def generate_sfx(out_path: Path) -> None:
    rng = np.random.default_rng(7709)
    sfx_l = np.zeros(N_SAMPLES, dtype=np.float64)
    sfx_r = np.zeros(N_SAMPLES, dtype=np.float64)

    # Scene 1 (0.00 - 12.12s): Scroll-stop impact -> leaf disintegration -> reverse whoosh -> "Gone." heartbeat
    add_sub_thump(sfx_l, sfx_r, 0.02, amp=0.64, f_start=128.0, f_end=34.0, dur=0.28)
    add_whoosh(sfx_l, sfx_r, 0.02, dur=0.35, amp=0.24, rng=rng)
    add_ui_tick(sfx_l, sfx_r, 4.16, freq=1850.0, amp=0.10)  # "Every tree"
    add_ui_tick(sfx_l, sfx_r, 5.15, freq=2050.0, amp=0.10)  # "Every blade"
    add_ui_tick(sfx_l, sfx_r, 6.14, freq=2250.0, amp=0.10)  # "Every flower"
    add_whoosh(sfx_l, sfx_r, 6.68, dur=0.40, amp=0.28, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 7.10, amp=0.66, f_start=118.0, f_end=30.0, dur=0.30)
    add_heartbeat(sfx_l, sfx_r, 7.14, amp=0.42)
    add_sub_thump(sfx_l, sfx_r, 9.00, amp=0.48, f_start=110.0, f_end=36.0, dur=0.24)

    # Scene 2 (12.12 - 25.93s): Food chain collapses
    add_whoosh(sfx_l, sfx_r, 11.90, dur=0.32, amp=0.24, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 12.12, amp=0.58, f_start=118.0, f_end=35.0, dur=0.26)
    add_ui_tick(sfx_l, sfx_r, 15.42, freq=1800.0, amp=0.11)  # Herbivores
    add_ui_tick(sfx_l, sfx_r, 17.88, freq=1950.0, amp=0.11)  # Cows
    add_ui_tick(sfx_l, sfx_r, 22.16, freq=1600.0, amp=0.12)  # Collapse
    add_sub_thump(sfx_l, sfx_r, 23.70, amp=0.50, f_start=105.0, f_end=34.0, dur=0.24)  # Predators

    # Scene 3 (25.93 - 41.96s): Oxygen crisis + electronic monitor pings + slow heartbeat
    add_whoosh(sfx_l, sfx_r, 25.72, dur=0.32, amp=0.24, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 25.93, amp=0.56, f_start=115.0, f_end=34.0, dur=0.26)
    for hb_t in (28.0, 30.2, 32.4, 34.6, 36.8, 39.0):
        add_heartbeat(sfx_l, sfx_r, hb_t, amp=0.22)
    add_alarm_ping(sfx_l, sfx_r, 31.02, freq=1520.0, amp=0.10)
    add_alarm_ping(sfx_l, sfx_r, 34.04, freq=1320.0, amp=0.12)
    add_alarm_ping(sfx_l, sfx_r, 39.18, freq=1640.0, amp=0.11)

    # Scene 4 (41.96 - 58.97s): Oceans die (aquatic sweep + abyssal rumble)
    add_whoosh(sfx_l, sfx_r, 41.74, dur=0.34, amp=0.24, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 41.96, amp=0.58, f_start=102.0, f_end=32.0, dur=0.30)
    add_ui_tick(sfx_l, sfx_r, 45.12, freq=2200.0, amp=0.11)  # Phytoplankton
    add_ui_tick(sfx_l, sfx_r, 49.38, freq=2000.0, amp=0.11)  # Marine food webs
    add_sub_thump(sfx_l, sfx_r, 54.32, amp=0.54, f_start=98.0, f_end=30.0, dur=0.28)  # Catastrophic collapse

    # Scene 5 (58.97 - 77.46s): Civilization collapses (broadcast glitch + impacts)
    add_glitch_burst(sfx_l, sfx_r, 58.92, dur=0.16, amp=0.20, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 58.97, amp=0.60, f_start=124.0, f_end=34.0, dur=0.26)
    add_ui_tick(sfx_l, sfx_r, 61.80, freq=2100.0, amp=0.12)  # Crops
    add_ui_tick(sfx_l, sfx_r, 62.86, freq=1950.0, amp=0.12)  # Livestock
    add_glitch_burst(sfx_l, sfx_r, 65.62, dur=0.11, amp=0.14, rng=rng)
    add_ui_tick(sfx_l, sfx_r, 70.24, freq=1850.0, amp=0.11)  # Cotton/timber
    add_sub_thump(sfx_l, sfx_r, 75.00, amp=0.55, f_start=118.0, f_end=34.0, dur=0.26)

    # Scene 6 (77.46 - 96.42s): Earth without green (dust wind + climax impact)
    add_whoosh(sfx_l, sfx_r, 77.22, dur=0.38, amp=0.26, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 77.46, amp=0.60, f_start=116.0, f_end=32.0, dur=0.30)
    add_ui_tick(sfx_l, sfx_r, 78.64, freq=1750.0, amp=0.11)  # CO2
    add_ui_tick(sfx_l, sfx_r, 85.26, freq=1600.0, amp=0.11)  # Ecosystems unravel
    add_ui_tick(sfx_l, sfx_r, 89.72, freq=1500.0, amp=0.11)  # Roots disappeared
    add_sub_thump(sfx_l, sfx_r, 92.44, amp=0.62, f_start=122.0, f_end=30.0, dur=0.34)

    # Scene 7 (96.42 - 116.18s): Blackout -> Seedling shimmer -> Final bass hit on closing card
    add_whoosh(sfx_l, sfx_r, 96.42, dur=0.40, amp=0.18, rng=rng)
    add_chime(sfx_l, sfx_r, 97.78, base_freq=1046.5, amp=0.14)  # Seedling emerges
    add_chime(sfx_l, sfx_r, 108.18, base_freq=1174.6, amp=0.12)  # Tree
    add_sub_thump(sfx_l, sfx_r, 113.55, amp=0.64, f_start=110.0, f_end=32.0, dur=0.36)  # NO PLANTS. NO FUTURE.
    add_chime(sfx_l, sfx_r, 113.58, base_freq=880.0, amp=0.16)

    write_stereo_wav(out_path, sfx_l, sfx_r)


def mix_and_master(vo_path: Path, bgm_path: Path, sfx_path: Path, master_path: Path) -> None:
    """Sidechain-duck BGM under VO, layer SFX, and master to -14.2 LUFS / TP <= -0.6 dBFS."""
    raw_mix = master_path.with_suffix(".raw.wav")
    fc = (
        f"[0:a]apad=whole_dur={DURATION:.3f},pan=stereo|c0=c0|c1=c0,asplit=2[vo_sc][vo_mix];"
        "[1:a]volume=0.32[bgm_in];"
        "[bgm_in][vo_sc]sidechaincompress=threshold=0.025:ratio=5:attack=40:release=250:makeup=1[bgm_ducked];"
        "[2:a]volume=0.62[sfx_in];"
        "[vo_mix][bgm_ducked][sfx_in]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.92:attack=2:release=50[out]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(vo_path),
            "-i", str(bgm_path),
            "-i", str(sfx_path),
            "-filter_complex", fc,
            "-map", "[out]",
            "-ar", "48000", "-ac", "2",
            str(raw_mix),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    probe = subprocess.run(
        [
            "ffmpeg", "-i", str(raw_mix),
            "-af", "loudnorm=I=-14.2:TP=-0.6:LRA=3.0:print_format=json",
            "-f", "null", "-",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    match = re.search(r"\{[\s\S]*\}", probe.stderr)
    if not match:
        raise RuntimeError(f"Could not parse loudnorm JSON from ffmpeg stderr:\n{probe.stderr}")
    stats = json.loads(match.group(0))
    ln_filter = (
        f"loudnorm=I=-14.2:TP=-0.6:LRA=3.0:linear=true:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}"
    )
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(raw_mix),
            "-af", ln_filter,
            "-ar", "48000", "-ac", "2",
            str(master_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    raw_mix.unlink(missing_ok=True)


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent
    audio_dir = base / "assets" / "audio"
    bgm = audio_dir / "bgm.wav"
    sfx = audio_dir / "sfx.wav"
    master = audio_dir / "master.wav"
    vo = base / "assets" / "voice" / "narration.wav"

    generate_bgm(bgm)
    generate_sfx(sfx)
    mix_and_master(vo, bgm, sfx, master)
    print("Generated:", bgm, sfx, master)
