#!/usr/bin/env python3
"""Generate dark-ambient BGM + timestamp-locked micro-SFX stems for nine-to-five-truth, duck under VO, and master to -14.2 LUFS."""

from __future__ import annotations

import json
import math
import re
import subprocess
import wave
from pathlib import Path
import numpy as np

SR = 48000
DURATION = 51.80
N_SAMPLES = int(SR * DURATION)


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
    """Warm dark-ambient synth bed + 76 BPM pulse, spectral weight strictly < 460 Hz."""
    t = np.arange(N_SAMPLES, dtype=np.float64) / SR
    rng = np.random.default_rng(925)

    # D minor / F major progression matching the 5 narrative acts
    chords = [
        (0.00, 11.45, [73.42, 110.00, 146.83, 174.61, 220.00]),   # Dm9 (The Trap Myth)
        (11.45, 22.50, [58.27, 87.31, 116.54, 174.61]),           # Bbmaj7 (3 Unfair Advantages)
        (22.50, 32.10, [55.00, 110.00, 164.81, 196.00]),          # Am7 (Why It Feels Like A Cage)
        (32.10, 42.25, [65.41, 98.00, 130.81, 196.00]),           # Csus2 (Silent Investor)
        (42.25, 51.80, [87.31, 110.00, 130.81, 174.61, 220.00]),  # Fmaj9 (Launchpad, Not Prison)
    ]

    pad_l = np.zeros(N_SAMPLES, dtype=np.float64)
    pad_r = np.zeros(N_SAMPLES, dtype=np.float64)

    for start, end, freqs in chords:
        i0 = max(0, int((start - 0.45) * SR))
        i1 = min(N_SAMPLES, int((end + 0.45) * SR))
        seg_t = t[i0:i1]
        env = np.ones_like(seg_t)
        fade_s = int(0.60 * SR)
        if len(env) > 2 * fade_s:
            env[:fade_s] = np.sin(np.linspace(0, math.pi / 2, fade_s)) ** 2
            env[-fade_s:] = np.cos(np.linspace(0, math.pi / 2, fade_s)) ** 2

        seg_l = np.zeros_like(seg_t)
        seg_r = np.zeros_like(seg_t)
        for k, f in enumerate(freqs):
            detune = 0.0030 * (1 if k % 2 == 0 else -1)
            vib = 0.13 * np.sin(2.0 * math.pi * 0.25 * seg_t + k * 0.8)
            phase_l = 2.0 * math.pi * (f * (1.0 - detune)) * seg_t + vib
            phase_r = 2.0 * math.pi * (f * (1.0 + detune)) * seg_t - vib
            osc_l = 0.74 * np.sin(phase_l) + 0.20 * np.sin(2.0 * phase_l) + 0.06 * np.sin(3.0 * phase_l)
            osc_r = 0.74 * np.sin(phase_r) + 0.20 * np.sin(2.0 * phase_r) + 0.06 * np.sin(3.0 * phase_r)
            weight = 0.30 if k == 0 else 0.20
            seg_l += weight * osc_l
            seg_r += weight * osc_r

        pad_l[i0:i1] += seg_l * env
        pad_r[i0:i1] += seg_r * env

    # Subtle 76 BPM clockwork pulse (1.2667 Hz)
    bpm_freq = 76.0 / 60.0
    pulse_phase = (t * bpm_freq) % 1.0
    pulse_env = np.exp(-pulse_phase * 7.6) * (0.45 + 0.55 * np.clip(t / 5.0, 0.0, 1.0))
    # Subtle uplift during Silent Investor -> Launchpad (32.1s - 49.5s)
    lift = 1.0 + 0.32 * np.exp(-((t - 40.5) / 6.5) ** 2)
    pulse_wave = np.sin(2.0 * math.pi * 62.0 * t) * pulse_env * lift * 0.19

    # Warm sub-440Hz arpeggio shimmer
    arp_notes = [146.83, 174.61, 220.00, 164.81]
    arp_step = (t * (bpm_freq * 2.0)).astype(int)
    arp_phase = (t * (bpm_freq * 2.0)) % 1.0
    arp_freqs = np.array([arp_notes[s % len(arp_notes)] for s in arp_step])
    arp_env = np.exp(-arp_phase * 5.2) * 0.085
    arp_wave = np.sin(2.0 * math.pi * np.cumsum(arp_freqs) / SR) * arp_env

    # Warm analog air floor strictly < 330 Hz
    air = rng.normal(0.0, 0.006, N_SAMPLES)
    air_lp = one_pole_lowpass(air, 330.0)

    mix_l = one_pole_lowpass(pad_l + pulse_wave + arp_wave * 1.05 + air_lp, 450.0)
    mix_r = one_pole_lowpass(pad_r + pulse_wave + arp_wave * 0.95 + air_lp, 450.0)

    # 0.45s fade-in and 2.00s outro fade-out
    fi = int(0.45 * SR)
    fo = int(2.00 * SR)
    mix_l[:fi] *= np.linspace(0.0, 1.0, fi)
    mix_r[:fi] *= np.linspace(0.0, 1.0, fi)
    mix_l[-fo:] *= np.linspace(1.0, 0.0, fo)
    mix_r[-fo:] *= np.linspace(1.0, 0.0, fo)

    peak = max(np.max(np.abs(mix_l)), np.max(np.abs(mix_r)), 1e-6)
    scale = 0.29 / peak
    write_stereo_wav(out_path, mix_l * scale, mix_r * scale)


def add_sub_thump(
    buf_l: np.ndarray,
    buf_r: np.ndarray,
    t0: float,
    amp: float = 0.60,
    f_start: float = 120.0,
    f_end: float = 36.0,
    dur: float = 0.26,
) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(int(dur * SR), N_SAMPLES - i0)
    if n <= 0:
        return
    lt = np.arange(n, dtype=np.float64) / SR
    freq = f_end + (f_start - f_end) * np.exp(-lt / 0.042)
    phase = 2.0 * math.pi * np.cumsum(freq) / SR
    env = np.exp(-lt / (dur * 0.34))
    env[: min(64, n)] *= np.linspace(0.0, 1.0, min(64, n))
    sig = np.sin(phase) * env * amp
    buf_l[i0 : i0 + n] += sig
    buf_r[i0 : i0 + n] += sig


def add_whoosh(
    buf_l: np.ndarray,
    buf_r: np.ndarray,
    t0: float,
    dur: float = 0.32,
    amp: float = 0.24,
    reverse: bool = False,
    rng: np.random.Generator | None = None,
) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(int(dur * SR), N_SAMPLES - i0)
    if n <= 0:
        return
    if rng is None:
        rng = np.random.default_rng(925)
    noise = rng.normal(0.0, 1.0, n)
    lt = np.linspace(0.0, 1.0, n)
    if reverse:
        env = (lt ** 2.1) * np.exp(-(1.0 - lt) * 1.1)
    else:
        env = np.sin(lt * math.pi) ** 1.4
    lp_hi = one_pole_lowpass(noise, 4400.0)
    lp_lo = one_pole_lowpass(noise, 420.0)
    band = (lp_hi - lp_lo) * env * amp
    buf_l[i0 : i0 + n] += band * 1.06
    buf_r[i0 : i0 + n] += band * 0.94


def add_ui_tick(
    buf_l: np.ndarray,
    buf_r: np.ndarray,
    t0: float,
    freq: float = 2100.0,
    amp: float = 0.13,
) -> None:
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


def add_data_chime(
    buf_l: np.ndarray,
    buf_r: np.ndarray,
    t0: float,
    base_freq: float = 1320.0,
    amp: float = 0.14,
) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(int(0.28 * SR), N_SAMPLES - i0)
    if n <= 0:
        return
    lt = np.arange(n, dtype=np.float64) / SR
    env = np.exp(-lt / 0.09)
    env[: min(36, n)] *= np.linspace(0.0, 1.0, min(36, n))
    sig = (
        0.55 * np.sin(2.0 * math.pi * base_freq * lt)
        + 0.30 * np.sin(2.0 * math.pi * (base_freq * 1.5) * lt)
        + 0.15 * np.sin(2.0 * math.pi * (base_freq * 2.0) * lt)
    ) * env * amp
    buf_l[i0 : i0 + n] += sig
    buf_r[i0 : i0 + n] += sig


def generate_sfx(out_path: Path) -> None:
    rng = np.random.default_rng(909)
    sfx_l = np.zeros(N_SAMPLES, dtype=np.float64)
    sfx_r = np.zeros(N_SAMPLES, dtype=np.float64)

    # 1. Mandatory Opening Scroll-Stop Hit (0.0s - 0.45s)
    add_sub_thump(sfx_l, sfx_r, 0.02, amp=0.60, f_start=124.0, f_end=35.0, dur=0.26)
    add_whoosh(sfx_l, sfx_r, 0.02, dur=0.34, amp=0.24, rng=rng)
    add_data_chime(sfx_l, sfx_r, 0.08, base_freq=1568.0, amp=0.11)

    # Scene 1 card pops: "trap" (2.90), "hours" (4.06), "dream" (5.80), "Monday" (7.72), "real math" (10.52)
    add_ui_tick(sfx_l, sfx_r, 2.90, freq=1850.0, amp=0.11)
    add_ui_tick(sfx_l, sfx_r, 4.06, freq=2100.0, amp=0.10)
    add_ui_tick(sfx_l, sfx_r, 5.80, freq=2350.0, amp=0.10)
    add_ui_tick(sfx_l, sfx_r, 7.72, freq=1950.0, amp=0.10)
    add_data_chime(sfx_l, sfx_r, 10.52, base_freq=1760.0, amp=0.12)

    # 2. Scene 2 Cut: 3 Unfair Advantages (11.45s)
    add_whoosh(sfx_l, sfx_r, 11.24, dur=0.30, amp=0.22, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 11.45, amp=0.56, f_start=118.0, f_end=36.0, dur=0.25)
    add_ui_tick(sfx_l, sfx_r, 13.30, freq=2400.0, amp=0.11)
    add_ui_tick(sfx_l, sfx_r, 15.60, freq=2200.0, amp=0.11)
    add_ui_tick(sfx_l, sfx_r, 18.16, freq=2500.0, amp=0.11)
    add_data_chime(sfx_l, sfx_r, 20.96, base_freq=1648.0, amp=0.12)

    # 3. Scene 3 Cut: Why It Feels Like A Cage (22.50s)
    add_whoosh(sfx_l, sfx_r, 22.30, dur=0.28, amp=0.20, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 22.50, amp=0.56, f_start=112.0, f_end=34.0, dur=0.26)
    add_ui_tick(sfx_l, sfx_r, 27.14, freq=1850.0, amp=0.11)
    add_ui_tick(sfx_l, sfx_r, 28.74, freq=1680.0, amp=0.11)
    add_ui_tick(sfx_l, sfx_r, 30.58, freq=1500.0, amp=0.11)

    # 4. Scene 4 Cut: Silent Investor (32.10s)
    add_whoosh(sfx_l, sfx_r, 31.88, dur=0.32, amp=0.22, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 32.10, amp=0.58, f_start=125.0, f_end=36.0, dur=0.26)
    add_data_chime(sfx_l, sfx_r, 35.24, base_freq=1975.0, amp=0.13)
    add_ui_tick(sfx_l, sfx_r, 37.68, freq=2400.0, amp=0.11)
    add_ui_tick(sfx_l, sfx_r, 39.00, freq=2650.0, amp=0.11)
    add_data_chime(sfx_l, sfx_r, 40.32, base_freq=2093.0, amp=0.12)

    # 5. Scene 5 Cut: Launchpad, Not Prison (42.25s)
    add_whoosh(sfx_l, sfx_r, 42.02, dur=0.34, amp=0.24, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 42.25, amp=0.60, f_start=128.0, f_end=34.0, dur=0.28)
    add_sub_thump(sfx_l, sfx_r, 45.16, amp=0.52, f_start=118.0, f_end=38.0, dur=0.24)
    add_data_chime(sfx_l, sfx_r, 45.20, base_freq=1975.0, amp=0.14)
    add_ui_tick(sfx_l, sfx_r, 48.54, freq=2600.0, amp=0.12)
    add_data_chime(sfx_l, sfx_r, 49.55, base_freq=1568.0, amp=0.14)

    write_stereo_wav(out_path, sfx_l, sfx_r)


def mix_and_master(vo_path: Path, bgm_path: Path, sfx_path: Path, master_path: Path) -> None:
    """Sidechain-duck BGM under VO, layer SFX, and master to -14.2 LUFS / TP <= -0.6 dBFS."""
    raw_mix = master_path.with_suffix(".raw.wav")
    fc = (
        f"[0:a]apad=whole_dur={DURATION},pan=stereo|c0=c0|c1=c0,asplit=2[vo_sc][vo_mix];"
        "[1:a]volume=0.34[bgm_in];"
        "[bgm_in][vo_sc]sidechaincompress=threshold=0.025:ratio=5:attack=40:release=250:makeup=1[bgm_ducked];"
        "[2:a]volume=0.64[sfx_in];"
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
