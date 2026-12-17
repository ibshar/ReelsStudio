#!/usr/bin/env python3
"""Generate dark investigative documentary BGM + micro-SFX and master -14.2 LUFS audio."""

from __future__ import annotations

import array
import json
import math
import random
import subprocess
import wave
from pathlib import Path

REEL_DIR = Path(__file__).resolve().parent.parent
VOICE_DIR = REEL_DIR / "assets" / "voice"
AUDIO_DIR = REEL_DIR / "assets" / "audio"

SR = 48000
TWO_PI = 2.0 * math.pi


def write_stereo_wav(path: Path, left: list[float] | array.array, right: list[float] | array.array) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    n = len(left)
    interleaved = array.array("h", [0] * (2 * n))
    for i in range(n):
        lv = max(-1.0, min(1.0, left[i]))
        rv = max(-1.0, min(1.0, right[i]))
        interleaved[2 * i] = int(lv * 32767.0)
        interleaved[2 * i + 1] = int(rv * 32767.0)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(interleaved.tobytes())


def build_bgm(total_dur: float, scenes: list[dict]) -> Path:
    """Synthesize evolving dark documentary score: drone -> pulse -> tension -> haunting note -> silence."""
    n = int(round(total_dur * SR))
    left = array.array("f", [0.0] * n)
    right = array.array("f", [0.0] * n)

    # D minor / Phrygian investigative palette (120-450 Hz weight so 500Hz-4kHz stays clear for VO)
    # Scene timing boundaries
    s2 = scenes[1]["scene_start"]
    s3 = scenes[2]["scene_start"]
    s4 = scenes[3]["scene_start"]
    s5 = scenes[4]["scene_start"]
    s6 = scenes[5]["scene_start"]
    s7 = scenes[6]["scene_start"]
    cut_black = total_dur - 2.15  # Cut to darkness & silence before final ping

    bpm = 72.0
    beat_dur = 60.0 / bpm
    half_beat = beat_dur * 0.5

    # Low-pass filter state for smooth analog warmth
    lp_l = 0.0
    lp_r = 0.0

    # Precompute slow LFO phases
    for i in range(n):
        t = i / SR

        # Global music envelope: 0.45s fade in, smooth drop to complete silence before final ping
        if t < 0.45:
            env_global = t / 0.45
        elif t < cut_black - 0.8:
            env_global = 1.0
        elif t < cut_black:
            env_global = max(0.0, (cut_black - t) / 0.8)
        else:
            env_global = 0.0

        if env_global <= 0.0:
            continue

        # Harmonic root shifts subtly across scenes (D1=36.71, C1=32.70, Bb0=29.14, A0=27.50)
        if t < s2:
            f0 = 36.71  # D1
        elif t < s4:
            f0 = 36.71 if ((t - s2) % (beat_dur * 16)) < (beat_dur * 8) else 32.70
        elif t < s5:
            # Stats tension: D1 -> Bb0 -> C1 -> A0
            bar = int((t - s4) / (beat_dur * 4)) % 4
            f0 = [36.71, 29.14, 32.70, 27.50][bar]
        elif t < s6:
            # Human warmth relief: F1 / C1 gentle
            bar = int((t - s5) / (beat_dur * 4)) % 2
            f0 = 43.65 if bar == 0 else 32.70
        elif t < s7:
            bar = int((t - s6) / (beat_dur * 4)) % 2
            f0 = 36.71 if bar == 0 else 29.14
        else:
            f0 = 36.71  # Haunting D root

        # 1) Deep analog drone (sub + 2nd + 3rd harmonic + detuned fifth pad)
        lfo1 = 0.5 + 0.5 * math.sin(TWO_PI * 0.11 * t)
        lfo2 = 0.5 + 0.5 * math.cos(TWO_PI * 0.07 * t)
        drone_sub = math.sin(TWO_PI * f0 * t) * 0.42
        drone_oct = math.sin(TWO_PI * (f0 * 2.0) * t + 0.3 * math.sin(TWO_PI * 0.15 * t)) * (0.28 + 0.10 * lfo1)
        drone_fifth = math.sin(TWO_PI * (f0 * 3.0) * t) * (0.14 + 0.06 * lfo2)
        drone_minor = math.sin(TWO_PI * (f0 * 4.7568) * t) * (0.05 + 0.03 * lfo1)  # minor 3rd +2 oct

        pad_l = drone_sub + drone_oct + drone_fifth * 0.8 + drone_minor * 0.6
        pad_r = drone_sub + drone_oct * 0.96 + drone_fifth * 1.1 + drone_minor * 1.2

        # 2) Subtle electronic pulse (enters softly in Scene 2, builds in Scene 3-4, softens in 5, returns in 6, fades out in 7)
        pulse_amt = 0.0
        if s2 <= t < s3:
            pulse_amt = min(1.0, (t - s2) / 3.0) * 0.45
        elif s3 <= t < s4:
            pulse_amt = 0.65
        elif s4 <= t < s5:
            pulse_amt = 0.85  # Peak tension during stats
        elif s5 <= t < s6:
            pulse_amt = 0.28  # Softer during genuine human scenes
        elif s6 <= t < s7:
            pulse_amt = 0.72
        elif s7 <= t < s7 + 4.0:
            pulse_amt = max(0.0, 0.50 * (1.0 - (t - s7) / 4.0))

        pulse_sig = 0.0
        if pulse_amt > 0.001:
            pos_beat = t % half_beat
            step_idx = int(t / half_beat)
            accent = 1.0 if (step_idx % 4 == 0) else (0.55 if step_idx % 2 == 0 else 0.30)
            p_env = math.exp(-pos_beat * 14.0) * accent
            p_freq = f0 * (2.0 if step_idx % 4 == 0 else 3.0)
            pulse_sig = (math.sin(TWO_PI * p_freq * t) + 0.35 * math.sin(TWO_PI * p_freq * 2.0 * t)) * p_env * pulse_amt * 0.42

        # 3) Scene 4 & 6 high tension shimmer (subtle eerie D5/F5/A4 sine cluster, low gain)
        tension_amt = 0.0
        if s4 <= t < s5:
            tension_amt = 0.14 * min(1.0, (t - s4) / 2.0)
        elif s6 <= t < s7:
            tension_amt = 0.12 * min(1.0, (t - s6) / 2.5)

        shimmer = 0.0
        if tension_amt > 0.001:
            shimmer = (
                math.sin(TWO_PI * 293.66 * t) * 0.5
                + math.sin(TWO_PI * 349.23 * t + 0.4) * 0.35
                + math.sin(TWO_PI * 440.00 * t) * 0.25
            ) * tension_amt

        # 4) Haunting ambient ending note in Scene 7 (D4=293.66Hz + A4=440Hz hollow resonant bell)
        haunt_sig = 0.0
        if s7 + 1.5 <= t < cut_black:
            ht = t - (s7 + 1.5)
            h_env = min(1.0, ht / 1.8) * math.exp(-max(0.0, ht - 1.8) * 0.35)
            haunt_sig = (math.sin(TWO_PI * 293.66 * t) * 0.65 + math.sin(TWO_PI * 440.0 * t) * 0.30) * h_env * 0.22

        raw_l = (pad_l * 0.52 + pulse_sig * 0.95 + shimmer * 0.8 + haunt_sig * 0.9) * env_global
        raw_r = (pad_r * 0.52 + pulse_sig * 1.05 + shimmer * 1.15 + haunt_sig * 1.1) * env_global

        # Gentle 1-pole low-pass around ~650 Hz to keep voice band airy and clean
        alpha = 0.082
        lp_l = lp_l + alpha * (raw_l - lp_l)
        lp_r = lp_r + alpha * (raw_r - lp_r)

        left[i] = lp_l * 0.72
        right[i] = lp_r * 0.72

    out_path = AUDIO_DIR / "bgm.wav"
    write_stereo_wav(out_path, left, right)
    return out_path


def add_event(left: array.array, right: array.array, start_s: float, samples_l: list[float], samples_r: list[float] | None = None) -> None:
    if samples_r is None:
        samples_r = samples_l
    start_idx = int(round(start_s * SR))
    n = len(left)
    for k in range(len(samples_l)):
        idx = start_idx + k
        if 0 <= idx < n:
            left[idx] += samples_l[k]
            right[idx] += samples_r[k]


def make_notification_ping(amp: float = 0.26) -> list[float]:
    """Crisp glassy computer notification two-tone chime."""
    dur = 0.55
    m = int(dur * SR)
    out = []
    for i in range(m):
        t = i / SR
        tone1 = math.sin(TWO_PI * 1046.5 * t) * math.exp(-t * 14.0) * 0.65
        tone2 = 0.0
        if t >= 0.085:
            t2 = t - 0.085
            tone2 = (math.sin(TWO_PI * 1567.98 * t2) + 0.25 * math.sin(TWO_PI * 3135.96 * t2)) * math.exp(-t2 * 9.5) * 0.85
        out.append((tone1 + tone2) * amp)
    return out


def make_sub_hit(amp: float = 0.72, dur: float = 0.50) -> list[float]:
    """Deep cinematic sub-bass impact (115Hz -> 36Hz)."""
    m = int(dur * SR)
    out = []
    phase = 0.0
    for i in range(m):
        t = i / SR
        freq = 36.0 + 82.0 * math.exp(-t * 24.0)
        phase += TWO_PI * freq / SR
        env = min(1.0, t / 0.006) * math.exp(-t * 5.8)
        thump = math.sin(phase) + 0.22 * math.sin(phase * 2.0) * math.exp(-t * 18.0)
        out.append(thump * env * amp)
    return out


def make_whoosh(rng: random.Random, dur: float = 0.32, amp: float = 0.24, reverse: bool = False) -> list[float]:
    """Swept airy transition whoosh."""
    m = int(dur * SR)
    out = []
    lp = 0.0
    prev = 0.0
    for i in range(m):
        u = i / m
        env = math.sin(math.pi * u) ** 1.4
        if reverse:
            env = (u ** 1.8) * (1.0 if u < 0.92 else (1.0 - u) / 0.08)
        wn = rng.uniform(-1.0, 1.0)
        # Band-limited airy sweep
        alpha = 0.12 + 0.35 * u
        lp = lp + alpha * (wn - lp)
        hp = lp - prev
        prev = lp * 0.85
        out.append(hp * env * amp)
    return out


def make_static_glitch(rng: random.Random, dur: float = 0.24, amp: float = 0.22) -> tuple[list[float], list[float]]:
    """Digital glitch / static burst with stereo bit-stutter."""
    m = int(dur * SR)
    out_l, out_r = [], []
    hold_l = 0.0
    hold_r = 0.0
    step = 18
    for i in range(m):
        t = i / SR
        u = i / m
        env = math.sin(math.pi * u) * (0.4 + 0.6 * (1.0 if (i // 700) % 2 == 0 else 0.25))
        if i % step == 0:
            hold_l = rng.uniform(-1.0, 1.0)
            hold_r = rng.uniform(-1.0, 1.0)
        buzz = math.sin(TWO_PI * 185.0 * t) * 0.35
        out_l.append((hold_l * 0.65 + buzz) * env * amp)
        out_r.append((hold_r * 0.65 + buzz) * env * amp)
    return out_l, out_r


def make_ui_tick(amp: float = 0.14, freq: float = 2200.0) -> list[float]:
    """Crisp short UI tick / counter lock."""
    dur = 0.045
    m = int(dur * SR)
    out = []
    for i in range(m):
        t = i / SR
        env = min(1.0, t / 0.002) * math.exp(-t * 95.0)
        out.append(math.sin(TWO_PI * freq * t) * env * amp)
    return out


def make_stat_chime(amp: float = 0.20) -> list[float]:
    """Investigative data visualization chime (D5 + A5 soft pulse)."""
    dur = 0.42
    m = int(dur * SR)
    out = []
    for i in range(m):
        t = i / SR
        env = min(1.0, t / 0.005) * math.exp(-t * 8.5)
        sig = math.sin(TWO_PI * 587.33 * t) * 0.65 + math.sin(TWO_PI * 880.0 * t) * 0.35
        out.append(sig * env * amp)
    return out


def build_sfx(total_dur: float, scenes: list[dict]) -> Path:
    rng = random.Random(2025051)
    n = int(round(total_dur * SR))
    left = array.array("f", [0.0] * n)
    right = array.array("f", [0.0] * n)

    s2 = scenes[1]["scene_start"]
    s3 = scenes[2]["scene_start"]
    s4 = scenes[3]["scene_start"]
    s5 = scenes[4]["scene_start"]
    s6 = scenes[5]["scene_start"]
    s7 = scenes[6]["scene_start"]

    # Scene 1: Faint notification sound on black open + scroll-stop sub hit + question hit + static
    add_event(left, right, 0.22, make_notification_ping(0.19))
    add_event(left, right, 0.45, make_sub_hit(0.45, 0.40))
    # Subtle ticks on appearing comments
    for tc in [2.90, 3.60, 4.30]:
        add_event(left, right, tc, make_ui_tick(0.10, 1950.0))
    # Deep cinematic bass hit when "WHAT IF THE INTERNET ISN'T HUMAN ANYMORE?" appears + subtle digital static
    add_event(left, right, 5.85, make_sub_hit(0.78, 0.60))
    gl_l, gl_r = make_static_glitch(rng, 0.85, 0.09)
    add_event(left, right, 6.05, gl_l, gl_r)

    # Scene 2: Whoosh + sub hit + 3 word pops + glitch wipe out
    add_event(left, right, s2 - 0.14, make_whoosh(rng, 0.30, 0.24))
    add_event(left, right, s2, make_sub_hit(0.55, 0.42))
    for tw in [s2 + 3.2, s2 + 6.4, s2 + 9.2]:
        add_event(left, right, tw, make_ui_tick(0.14, 2400.0))
    gl2_l, gl2_r = make_static_glitch(rng, 0.28, 0.24)
    add_event(left, right, s3 - 0.16, gl2_l, gl2_r)

    # Scene 3: Investigative montage hits
    add_event(left, right, s3, make_sub_hit(0.50, 0.36))
    for offset in [2.5, 5.6, 8.6, 11.4, 14.0]:
        add_event(left, right, s3 + offset, make_ui_tick(0.14, 2100.0))
    add_event(left, right, s4 - 0.16, make_whoosh(rng, 0.30, 0.24, reverse=True))

    # Scene 4: Evidence newsroom + 51% & 35% stat locks
    add_event(left, right, s4, make_sub_hit(0.62, 0.45))
    add_event(left, right, s4 + 4.8, make_stat_chime(0.22))
    add_event(left, right, s4 + 4.8, make_sub_hit(0.45, 0.35))
    add_event(left, right, s4 + 12.6, make_stat_chime(0.22))
    add_event(left, right, s4 + 12.6, make_sub_hit(0.45, 0.35))

    # Scene 5: Human contrast shift
    add_event(left, right, s5 - 0.14, make_whoosh(rng, 0.34, 0.20))
    add_event(left, right, s5 + 5.2, make_ui_tick(0.11, 1800.0))
    add_event(left, right, s5 + 11.0, make_ui_tick(0.11, 1800.0))

    # Scene 6: Future danger riser + wall reveal hit
    add_event(left, right, s6 - 0.18, make_whoosh(rng, 0.36, 0.25, reverse=True))
    add_event(left, right, s6, make_sub_hit(0.58, 0.45))
    add_event(left, right, s6 + 10.5, make_sub_hit(0.52, 0.48))

    # Scene 7: Return to phone -> freeze -> glitch -> complete darkness -> single notification ping -> silence
    add_event(left, right, s7 - 0.12, make_whoosh(rng, 0.28, 0.18))
    add_event(left, right, s7 + 2.2, make_ui_tick(0.10, 1750.0))
    gl7_l, gl7_r = make_static_glitch(rng, 0.22, 0.22)
    add_event(left, right, total_dur - 2.35, gl7_l, gl7_r)
    # Single crisp notification sound in the final darkness, followed by silence
    add_event(left, right, total_dur - 1.30, make_notification_ping(0.24))

    out_path = AUDIO_DIR / "sfx.wav"
    write_stereo_wav(out_path, left, right)
    return out_path


def mix_master(vo_wav: Path, bgm_wav: Path, sfx_wav: Path, out_wav: Path, total_dur: float) -> None:
    """Sidechain-duck BGM under voiceover, mix all 3 stems, and master to -14.2 LUFS / -0.5 dBFS."""
    raw_mix = AUDIO_DIR / "master_raw.wav"
    # Convert mono VO to stereo, duck BGM against VO, mix VO + ducked BGM + SFX
    fc = (
        "[0:a]aformat=channel_layouts=stereo,volume=1.05,asplit=2[vo_out][vo_sc];"
        "[1:a]volume=0.38[bgm_pre];"
        "[bgm_pre][vo_sc]sidechaincompress=threshold=0.025:ratio=4.5:attack=40:release=260:makeup=1.0[bgm_ducked];"
        "[2:a]volume=0.90[sfx];"
        "[vo_out][bgm_ducked][sfx]amix=inputs=3:duration=longest:normalize=0,"
        "alimiter=limit=0.94:attack=3:release=50"
    )
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(vo_wav),
            "-i", str(bgm_wav),
            "-i", str(sfx_wav),
            "-filter_complex", fc,
            "-ar", "48000", "-ac", "2", "-t", f"{total_dur:.3f}",
            str(raw_mix),
        ],
        check=True,
        capture_output=True,
    )

    # Two-pass or accurate loudnorm to -14.2 LUFS, TP -0.5 dBFS, LRA 3.0
    probe = subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_mix),
            "-af", "loudnorm=I=-14.2:TP=-0.5:LRA=3.0:print_format=json",
            "-f", "null", "-",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    # Parse loudnorm JSON block from stderr
    stderr = probe.stderr
    json_start = stderr.rfind("{")
    json_end = stderr.rfind("}") + 1
    stats = json.loads(stderr[json_start:json_end])

    ln_filter = (
        f"loudnorm=I=-14.2:TP=-0.5:LRA=3.0:"
        f"measured_I={stats['input_i']}:"
        f"measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:"
        f"measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_mix),
            "-af", ln_filter,
            "-ar", "48000", "-ac", "2", "-t", f"{total_dur:.3f}",
            str(out_wav),
        ],
        check=True,
        capture_output=True,
    )
    raw_mix.unlink(missing_ok=True)


def main() -> None:
    timings = json.loads((VOICE_DIR / "scene_timings.json").read_text(encoding="utf-8"))
    total_dur = float(timings["total_duration"])
    scenes = timings["scenes"]

    bgm_wav = build_bgm(total_dur, scenes)
    sfx_wav = build_sfx(total_dur, scenes)
    master_wav = AUDIO_DIR / "master.wav"
    mix_master(VOICE_DIR / "narration.wav", bgm_wav, sfx_wav, master_wav, total_dur)

    # Verify EBU R128 loudness
    res = subprocess.run(
        ["ffmpeg", "-i", str(master_wav), "-af", "ebur128=peak=true", "-f", "null", "-"],
        check=True,
        capture_output=True,
        text=True,
    )
    summary_lines = [ln for ln in res.stderr.splitlines() if "I:" in ln or "Peak:" in ln or "LRA:" in ln][-8:]
    print("\n".join(summary_lines))


if __name__ == "__main__":
    main()
