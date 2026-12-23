#!/usr/bin/env python3
"""Generate dark-navy tech-documentary BGM + timestamp-locked SFX stems, duck under VO, and master to -14.2 LUFS."""

from __future__ import annotations

import json
import math
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 48000
BASE_DIR = Path(__file__).resolve().parent.parent
TIMING_PATH = BASE_DIR / "assets" / "captions" / "scene_timing.json"
TIMING_DATA = json.loads(TIMING_PATH.read_text(encoding="utf-8"))
DURATION = float(TIMING_DATA["total_duration"])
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
    """Investigative tech-news score: tense dark-navy synth pads + 78 BPM pulse + climactic Nov/Dec swell."""
    t = np.arange(N_SAMPLES, dtype=np.float64) / SR
    rng = np.random.default_rng(202601)

    chords = [
        (0.00, 13.65, [65.41, 98.00, 130.81, 155.56, 196.00]),   # Cm9 suspense (Hook)
        (13.65, 34.49, [58.27, 87.31, 116.54, 138.59, 174.61]),  # Bbm9 urgent (Jan-Apr)
        (34.49, 52.03, [55.00, 82.41, 110.00, 130.81, 164.81]),  # Am7/E tension (Jun-Sep)
        (52.03, 72.22, [49.00, 73.42, 98.00, 116.54, 146.83]),   # Gm9 massive scale (Nov 7.4M)
        (72.22, 96.24, [51.91, 77.78, 103.83, 123.47, 155.56]),  # Abm/Eb crisis (Dec flights)
        (96.24, DURATION, [65.41, 98.00, 130.81, 146.83, 196.00]),  # Csus2 reflective outro
    ]

    pad_l = np.zeros(N_SAMPLES, dtype=np.float64)
    pad_r = np.zeros(N_SAMPLES, dtype=np.float64)

    for idx, (start, end, freqs) in enumerate(chords):
        i0 = max(0, int((start - 0.35) * SR))
        i1 = min(N_SAMPLES, int((end + 0.35) * SR))
        seg_t = t[i0:i1]
        env = np.ones_like(seg_t)
        fade_s = int(0.55 * SR)
        if len(env) > 2 * fade_s:
            env[:fade_s] = np.sin(np.linspace(0, math.pi / 2, fade_s)) ** 2
            env[-fade_s:] = np.cos(np.linspace(0, math.pi / 2, fade_s)) ** 2

        seg_l = np.zeros_like(seg_t)
        seg_r = np.zeros_like(seg_t)
        for k, f in enumerate(freqs):
            detune = 0.0034 * (1 if k % 2 == 0 else -1)
            vib = 0.12 * np.sin(2.0 * math.pi * 0.25 * seg_t + k * 0.8)
            ph_l = 2.0 * math.pi * (f * (1.0 - detune)) * seg_t + vib
            ph_r = 2.0 * math.pi * (f * (1.0 + detune)) * seg_t - vib
            osc_l = 0.70 * np.sin(ph_l) + 0.22 * np.sin(2.0 * ph_l) + 0.08 * np.sin(3.0 * ph_l)
            osc_r = 0.70 * np.sin(ph_r) + 0.22 * np.sin(2.0 * ph_r) + 0.08 * np.sin(3.0 * ph_r)
            w = 0.34 if k == 0 else 0.18
            seg_l += w * osc_l
            seg_r += w * osc_r

        intensity = 1.25 if idx in (3, 4) else (0.95 if idx == 5 else 1.0)
        pad_l[i0:i1] += seg_l * env * intensity
        pad_r[i0:i1] += seg_r * env * intensity

    # Dramatic tension dip right at "standstill." (8.30 - 9.20s)
    drop_mask = np.ones(N_SAMPLES, dtype=np.float64)
    d0, d1 = int(8.25 * SR), int(9.20 * SR)
    dip = 1.0 - 0.82 * np.sin(np.linspace(0, math.pi, d1 - d0)) ** 1.4
    drop_mask[d0:d1] = dip

    # Urgent 78 BPM newsroom sub-pulse (13.65s - 96.24s)
    bpm_freq = 78.0 / 60.0
    pulse_phase = (t * bpm_freq) % 1.0
    active_pulse = np.where((t >= 13.65) & (t <= 96.24), 1.0, 0.0)
    pulse_env = np.exp(-pulse_phase * 7.8) * active_pulse
    nov_dec_boost = 1.0 + 0.45 * np.exp(-((t - 68.0) / 16.0) ** 2)
    pulse_wave = np.sin(2.0 * math.pi * 65.41 * t) * pulse_env * nov_dec_boost * 0.24

    # Subtle pulsing analog arpeggio notes (low-passed warm synth) during timeline acts
    arp_l = np.zeros(N_SAMPLES, dtype=np.float64)
    arp_r = np.zeros(N_SAMPLES, dtype=np.float64)
    step = 60.0 / 78.0 / 2.0  # 8th-note steps (~0.3846s)
    arp_notes = [130.81, 155.56, 196.00, 155.56, 116.54, 146.83, 174.61, 146.83]
    nt = 13.65
    step_idx = 0
    while nt < 96.0:
        ni0 = int(nt * SR)
        n_dur = min(int(0.32 * SR), N_SAMPLES - ni0)
        if n_dur > 0:
            lt = np.arange(n_dur, dtype=np.float64) / SR
            nf = arp_notes[step_idx % len(arp_notes)]
            n_env = np.exp(-lt / 0.11)
            n_env[: min(40, n_dur)] *= np.linspace(0.0, 1.0, min(40, n_dur))
            note = (0.8 * np.sin(2.0 * math.pi * nf * lt) + 0.2 * np.sin(4.0 * math.pi * nf * lt)) * n_env * 0.11
            if step_idx % 2 == 0:
                arp_l[ni0 : ni0 + n_dur] += note * 0.9
                arp_r[ni0 : ni0 + n_dur] += note * 0.6
            else:
                arp_l[ni0 : ni0 + n_dur] += note * 0.6
                arp_r[ni0 : ni0 + n_dur] += note * 0.9
        nt += step
        step_idx += 1

    # Outro reflective resonant notes (96.24s - 112.8s)
    for n_idx, nt_out in enumerate(np.arange(96.40, 112.80, 0.95)):
        ni0 = int(nt_out * SR)
        n_dur = min(int(1.6 * SR), N_SAMPLES - ni0)
        if n_dur > 0:
            lt = np.arange(n_dur, dtype=np.float64) / SR
            nf = [196.00, 261.63, 293.66, 233.08][n_idx % 4]
            n_env = np.exp(-lt / 0.55)
            n_env[: min(64, n_dur)] *= np.linspace(0.0, 1.0, min(64, n_dur))
            note = np.sin(2.0 * math.pi * nf * lt) * n_env * 0.16
            arp_l[ni0 : ni0 + n_dur] += note * 0.85
            arp_r[ni0 : ni0 + n_dur] += note * 1.0

    # Deep sub-rumble texture during major outages (52.0 - 96.0s)
    rumble_noise = one_pole_lowpass(rng.normal(0.0, 0.14, N_SAMPLES), 110.0)
    rumble_env = np.where((t >= 52.0) & (t <= 96.0), 0.45, 0.0)
    rumble = rumble_noise * rumble_env

    raw_l = (pad_l + pulse_wave + arp_l + rumble) * drop_mask
    raw_r = (pad_r + pulse_wave + arp_r + rumble) * drop_mask

    # Keep spectral energy strictly <= 440 Hz so VO 500 Hz - 4 kHz stays crystal clear
    mix_l = one_pole_lowpass(raw_l, 440.0)
    mix_r = one_pole_lowpass(raw_r, 440.0)

    fi = int(0.42 * SR)
    fo = int(1.90 * SR)
    mix_l[:fi] *= np.linspace(0.0, 1.0, fi)
    mix_r[:fi] *= np.linspace(0.0, 1.0, fi)
    mix_l[-fo:] *= np.linspace(1.0, 0.0, fo)
    mix_r[-fo:] *= np.linspace(1.0, 0.0, fo)

    peak = max(np.max(np.abs(mix_l)), np.max(np.abs(mix_r)), 1e-6)
    scale = 0.30 / peak
    write_stereo_wav(out_path, mix_l * scale, mix_r * scale)


def add_sub_thump(buf_l: np.ndarray, buf_r: np.ndarray, t0: float, amp: float = 0.62, f_start: float = 125.0, f_end: float = 34.0, dur: float = 0.28) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(int(dur * SR), N_SAMPLES - i0)
    if n <= 0:
        return
    lt = np.arange(n, dtype=np.float64) / SR
    freq = f_end + (f_start - f_end) * np.exp(-lt / 0.045)
    phase = 2.0 * math.pi * np.cumsum(freq) / SR
    env = np.exp(-lt / (dur * 0.35))
    env[: min(64, n)] *= np.linspace(0.0, 1.0, min(64, n))
    sig = np.sin(phase) * env * amp
    buf_l[i0 : i0 + n] += sig
    buf_r[i0 : i0 + n] += sig


def add_heartbeat(buf_l: np.ndarray, buf_r: np.ndarray, t0: float, amp: float = 0.44) -> None:
    add_sub_thump(buf_l, buf_r, t0, amp=amp, f_start=92.0, f_end=36.0, dur=0.17)
    add_sub_thump(buf_l, buf_r, t0 + 0.21, amp=amp * 0.72, f_start=84.0, f_end=34.0, dur=0.17)


def add_whoosh(buf_l: np.ndarray, buf_r: np.ndarray, t0: float, dur: float = 0.34, amp: float = 0.25, reverse: bool = False, rng: np.random.Generator | None = None) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(int(dur * SR), N_SAMPLES - i0)
    if n <= 0:
        return
    if rng is None:
        rng = np.random.default_rng(202609)
    noise = rng.normal(0.0, 1.0, n)
    lt = np.linspace(0.0, 1.0, n)
    env = ((lt ** 2.3) * np.exp(-(1.0 - lt) * 1.1)) if reverse else (np.sin(lt * math.pi) ** 1.3)
    band = (one_pole_lowpass(noise, 4800.0) - one_pole_lowpass(noise, 400.0)) * env * amp
    buf_l[i0 : i0 + n] += band * 1.06
    buf_r[i0 : i0 + n] += band * 0.94


def add_ui_tick(buf_l: np.ndarray, buf_r: np.ndarray, t0: float, freq: float = 2150.0, amp: float = 0.13) -> None:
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


def add_alarm_ping(buf_l: np.ndarray, buf_r: np.ndarray, t0: float, freq: float = 1520.0, amp: float = 0.12) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(int(0.20 * SR), N_SAMPLES - i0)
    if n <= 0:
        return
    lt = np.arange(n, dtype=np.float64) / SR
    env = np.exp(-lt / 0.06)
    env[: min(32, n)] *= np.linspace(0.0, 1.0, min(32, n))
    sig = np.sin(2.0 * math.pi * freq * lt) * env * amp
    buf_l[i0 : i0 + n] += sig
    buf_r[i0 : i0 + n] += sig * 0.88


def add_glitch_burst(buf_l: np.ndarray, buf_r: np.ndarray, t0: float, dur: float = 0.14, amp: float = 0.17, rng: np.random.Generator | None = None) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(int(dur * SR), N_SAMPLES - i0)
    if n <= 0:
        return
    if rng is None:
        rng = np.random.default_rng(202609)
    raw = rng.normal(0.0, 1.0, n)
    gate = (np.sin(np.linspace(0, 7 * math.pi, n)) > 0).astype(np.float64)
    band = (one_pole_lowpass(raw, 5500.0) - one_pole_lowpass(raw, 900.0)) * gate * amp
    buf_l[i0 : i0 + n] += band
    buf_r[i0 : i0 + n] -= band * 0.9


def add_chime(buf_l: np.ndarray, buf_r: np.ndarray, t0: float, base_freq: float = 987.77, amp: float = 0.13) -> None:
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
    rng = np.random.default_rng(202609)
    sfx_l = np.zeros(N_SAMPLES, dtype=np.float64)
    sfx_r = np.zeros(N_SAMPLES, dtype=np.float64)

    # Mandatory Opening Scroll-Stop Hit (0.00s - 0.55s)
    add_sub_thump(sfx_l, sfx_r, 0.04, amp=0.68, f_start=135.0, f_end=34.0, dur=0.30)
    add_whoosh(sfx_l, sfx_r, 0.02, dur=0.34, amp=0.28, reverse=False, rng=rng)
    add_heartbeat(sfx_l, sfx_r, 0.28, amp=0.40)

    # Scene 1: Hook ("Outlook", "Teams", "disappear", "standstill", "2026")
    add_alarm_ping(sfx_l, sfx_r, 1.94, freq=1480.0, amp=0.13)
    add_alarm_ping(sfx_l, sfx_r, 3.24, freq=1240.0, amp=0.13)
    add_glitch_burst(sfx_l, sfx_r, 4.54, dur=0.15, amp=0.18, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 8.36, amp=0.72, f_start=120.0, f_end=32.0, dur=0.35)
    add_whoosh(sfx_l, sfx_r, 10.50, dur=0.30, amp=0.24, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 10.80, amp=0.66, f_start=130.0, f_end=36.0, dur=0.30)

    # Scene 2: Jan-Apr (13.65s - 34.49s)
    add_whoosh(sfx_l, sfx_r, 13.45, dur=0.28, amp=0.24, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 13.65, amp=0.58, f_start=115.0, f_end=36.0, dur=0.26)
    add_ui_tick(sfx_l, sfx_r, 14.24, freq=2200.0, amp=0.14)
    for k in range(4):
        add_ui_tick(sfx_l, sfx_r, 19.72 + k * 0.14, freq=1850.0 + k * 140.0, amp=0.11)
    add_alarm_ping(sfx_l, sfx_r, 20.30, freq=1600.0, amp=0.12)
    add_whoosh(sfx_l, sfx_r, 22.02, dur=0.30, amp=0.22, reverse=False, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 26.88, amp=0.50, f_start=105.0, f_end=38.0, dur=0.22)
    add_glitch_burst(sfx_l, sfx_r, 28.22, dur=0.14, amp=0.17, rng=rng)
    add_ui_tick(sfx_l, sfx_r, 29.00, freq=1950.0, amp=0.12)
    add_ui_tick(sfx_l, sfx_r, 30.18, freq=2100.0, amp=0.12)
    add_ui_tick(sfx_l, sfx_r, 31.36, freq=2250.0, amp=0.12)

    # Scene 3: Jun-Sep (34.49s - 52.03s)
    add_whoosh(sfx_l, sfx_r, 34.28, dur=0.28, amp=0.24, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 34.49, amp=0.56, f_start=115.0, f_end=36.0, dur=0.26)
    for k in range(3):
        add_ui_tick(sfx_l, sfx_r, 35.04 + k * 0.36, freq=2050.0, amp=0.11)
    add_glitch_burst(sfx_l, sfx_r, 38.94, dur=0.14, amp=0.16, rng=rng)
    add_ui_tick(sfx_l, sfx_r, 40.50, freq=1850.0, amp=0.11)
    add_ui_tick(sfx_l, sfx_r, 41.34, freq=1950.0, amp=0.11)
    add_ui_tick(sfx_l, sfx_r, 42.06, freq=2050.0, amp=0.11)
    add_ui_tick(sfx_l, sfx_r, 42.72, freq=2150.0, amp=0.11)
    add_alarm_ping(sfx_l, sfx_r, 45.72, freq=1540.0, amp=0.13)
    for k in range(5):
        add_ui_tick(sfx_l, sfx_r, 49.56 + k * 0.32, freq=2400.0, amp=0.10)
    add_alarm_ping(sfx_l, sfx_r, 50.74, freq=1720.0, amp=0.14)

    # Scene 4: November 12 - The Big One (52.03s - 72.22s)
    add_whoosh(sfx_l, sfx_r, 51.80, dur=0.34, amp=0.28, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 52.03, amp=0.72, f_start=135.0, f_end=32.0, dur=0.34)
    add_sub_thump(sfx_l, sfx_r, 56.14, amp=0.60, f_start=110.0, f_end=35.0, dur=0.26)
    add_ui_tick(sfx_l, sfx_r, 57.76, freq=1900.0, amp=0.11)
    add_ui_tick(sfx_l, sfx_r, 58.30, freq=2000.0, amp=0.11)
    add_ui_tick(sfx_l, sfx_r, 59.46, freq=2100.0, amp=0.11)
    add_ui_tick(sfx_l, sfx_r, 60.64, freq=2200.0, amp=0.11)
    add_sub_thump(sfx_l, sfx_r, 64.04, amp=0.74, f_start=135.0, f_end=32.0, dur=0.35)
    for k in range(6):
        add_alarm_ping(sfx_l, sfx_r, 64.08 + k * 0.14, freq=1420.0 + k * 90.0, amp=0.09)
    add_alarm_ping(sfx_l, sfx_r, 67.62, freq=1640.0, amp=0.13)

    # Scene 5: December - Airline Connection (72.22s - 96.24s)
    add_whoosh(sfx_l, sfx_r, 72.00, dur=0.30, amp=0.25, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 72.22, amp=0.62, f_start=120.0, f_end=34.0, dur=0.28)
    add_alarm_ping(sfx_l, sfx_r, 74.86, freq=1480.0, amp=0.12)
    add_chime(sfx_l, sfx_r, 80.55, base_freq=880.0, amp=0.11)  # Airport chime before IndiGo
    add_sub_thump(sfx_l, sfx_r, 82.26, amp=0.70, f_start=130.0, f_end=32.0, dur=0.32)
    for k in range(5):
        add_ui_tick(sfx_l, sfx_r, 82.30 + k * 0.18, freq=1750.0, amp=0.12)
    add_ui_tick(sfx_l, sfx_r, 88.36, freq=2200.0, amp=0.12)
    add_glitch_burst(sfx_l, sfx_r, 92.26, dur=0.15, amp=0.16, rng=rng)

    # Scene 6: The Bigger Question (96.24s - 115.12s)
    add_whoosh(sfx_l, sfx_r, 96.02, dur=0.38, amp=0.26, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 96.24, amp=0.64, f_start=110.0, f_end=34.0, dur=0.36)
    add_chime(sfx_l, sfx_r, 97.48, base_freq=783.99, amp=0.11)
    add_ui_tick(sfx_l, sfx_r, 102.50, freq=2000.0, amp=0.12)
    add_ui_tick(sfx_l, sfx_r, 104.68, freq=2200.0, amp=0.12)
    add_sub_thump(sfx_l, sfx_r, 107.66, amp=0.58, f_start=105.0, f_end=34.0, dur=0.30)
    add_whoosh(sfx_l, sfx_r, 109.45, dur=0.34, amp=0.22, reverse=True, rng=rng)
    add_sub_thump(sfx_l, sfx_r, 111.22, amp=0.68, f_start=120.0, f_end=32.0, dur=0.38)
    add_chime(sfx_l, sfx_r, 112.60, base_freq=1046.5, amp=0.13)

    write_stereo_wav(out_path, sfx_l, sfx_r)


def mix_and_master(vo_path: Path, bgm_path: Path, sfx_path: Path, out_master: Path) -> None:
    """Mix VO + ducked BGM + SFX and two-pass loudnorm to -14.2 LUFS / -0.5 dBFS TP."""
    pre_mix = out_master.with_name("master_pre.wav")
    fc = (
        f"[0:a]pan=stereo|c0=c0|c1=c0,apad=whole_dur={DURATION:.3f},atrim=0:{DURATION:.3f},volume=1.05,asplit=2[vo_sc][vo_mix];"
        f"[1:a]atrim=0:{DURATION:.3f},volume=0.82[bgm_raw];"
        f"[bgm_raw][vo_sc]sidechaincompress=threshold=0.025:ratio=4.5:attack=40:release=250:makeup=1[bgm_duck];"
        f"[2:a]atrim=0:{DURATION:.3f},volume=0.92[sfx_trim];"
        f"[vo_mix][bgm_duck][sfx_trim]amix=inputs=3:normalize=0:duration=first,"
        f"acompressor=threshold=-14dB:ratio=2.4:attack=10:release=140:makeup=1.5[pre]"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(vo_path),
            "-i",
            str(bgm_path),
            "-i",
            str(sfx_path),
            "-filter_complex",
            fc,
            "-map",
            "[pre]",
            "-ar",
            str(SR),
            "-ac",
            "2",
            str(pre_mix),
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    measure = subprocess.run(
        [
            "ffmpeg",
            "-i",
            str(pre_mix),
            "-af",
            "loudnorm=I=-14.2:TP=-0.5:LRA=3.0:print_format=json",
            "-f",
            "null",
            "-",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", measure.stderr, re.S)
    if not m:
        raise RuntimeError(f"Failed to parse loudnorm stats:\n{measure.stderr}")
    stats = json.loads(m.group(0))

    ln_filter = (
        f"loudnorm=I=-14.2:TP=-0.5:LRA=3.0:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true:print_format=summary"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(pre_mix),
            "-af",
            ln_filter,
            "-ar",
            str(SR),
            "-ac",
            "2",
            str(out_master),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    pre_mix.unlink(missing_ok=True)

    check = subprocess.run(
        ["ffmpeg", "-i", str(out_master), "-af", "ebur128=peak=true", "-f", "null", "-"],
        check=True,
        capture_output=True,
        text=True,
    )
    tail = "\n".join(check.stderr.splitlines()[-16:])
    print("Master EBU R128 verification:\n" + tail)


def main() -> None:
    audio_dir = BASE_DIR / "assets" / "audio"
    vo_path = BASE_DIR / "assets" / "voice" / "narration.wav"
    bgm_path = audio_dir / "bgm.wav"
    sfx_path = audio_dir / "sfx.wav"
    master_path = audio_dir / "master.wav"

    print(f"Generating BGM ({DURATION:.3f}s)...")
    generate_bgm(bgm_path)
    print("Generating timestamp-locked SFX...")
    generate_sfx(sfx_path)
    print("Mixing & mastering to -14.2 LUFS...")
    mix_and_master(vo_path, bgm_path, sfx_path, master_path)
    print(f"Done: {master_path}")


if __name__ == "__main__":
    main()
