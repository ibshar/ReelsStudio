#!/usr/bin/env python3
"""Generate per-scene breaking-news documentary narration, stitch with tight pauses, and transcribe via Whisper."""

from __future__ import annotations

import argparse
import asyncio
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from audio_pipeline import normalize_audio_ffmpeg, synthesize_edge_tts, transcribe_faster_whisper, write_subtitles  # noqa: E402

SR = 48000

SCENES = [
    {
        "id": "scene1",
        "title": "THE HOOK",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "tempo": 1.28,
        "pre_silence": 0.22,
        "post_silence": 0.36,
        "text": (
            "Imagine waking up one morning... and Outlook stops working. "
            "Teams won't connect. Your files disappear from the cloud. "
            "And suddenly, businesses across the world come to a standstill. "
            "Sounds like a nightmare? Well, Microsoft's 2026 looked surprisingly close."
        ),
    },
    {
        "id": "scene2",
        "title": "JANUARY TO APRIL",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "tempo": 1.28,
        "pre_silence": 0.10,
        "post_silence": 0.36,
        "text": (
            "It started in January. "
            "Outlook, Defender and Purview suffered a major disruption in North America, generating around 15,000 Downdetector reports. "
            "February brought trouble to Azure's West US region, with cloud services disrupted for nearly 14 hours. "
            "And April? Microsoft 365, Outlook, Teams and even the Microsoft Store experienced problems."
        ),
    },
    {
        "id": "scene3",
        "title": "THE PROBLEMS KEEP COMING",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "tempo": 1.28,
        "pre_silence": 0.10,
        "post_silence": 0.38,
        "text": (
            "June brought email delivery failures across three major regions. "
            "In July, a network maintenance error disrupted SharePoint, OneDrive, Teams and Copilot Chat. "
            "Then came August and September. "
            "Authentication failures locked users out of multiple Microsoft services, with recovery taking more than 48 hours."
        ),
    },
    {
        "id": "scene4",
        "title": "NOVEMBER: THE BIG ONE",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "tempo": 1.26,
        "pre_silence": 0.10,
        "post_silence": 0.38,
        "text": (
            "But November 12 was on another level. "
            "Microsoft 365 suffered a massive global outage. "
            "Outlook, Exchange Online, Teams-related features, SharePoint and Copilot were affected. "
            "Downdetector recorded more than 7.4 million reports worldwide. "
            "The disruption lasted over 24 hours, affecting businesses and public services across the globe."
        ),
    },
    {
        "id": "scene5",
        "title": "DECEMBER: THE AIRLINE CONNECTION",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "tempo": 1.26,
        "pre_silence": 0.10,
        "post_silence": 0.40,
        "text": (
            "And then December happened. "
            "Azure suffered another major outage, this time affecting storage infrastructure across multiple regions. "
            "But here's where it gets serious. "
            "India's IndiGo reportedly cancelled 287 flights because of the disruption. "
            "Microsoft's investigation pointed to a failure involving its Azure Host Agent, not a cyberattack. "
            "And just days later, Microsoft 365 faced more network and sign-in problems."
        ),
    },
    {
        "id": "scene6",
        "title": "THE BIGGER QUESTION",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "tempo": 1.22,
        "pre_silence": 0.15,
        "post_silence": 2.40,
        "text": (
            "The real lesson? From Redmond to the world, businesses, governments and airlines run on Microsoft. "
            "Founded by Bill Gates and Paul Allen, and led today by CEO Satya Nadella, when this tech giant falters, everything feels it. "
            "Is the world too dependent on Microsoft? What do you think?"
        ),
    },
]


def read_mono_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        assert wf.getnchannels() == 1
        assert wf.getsampwidth() == 2
        assert wf.getframerate() == SR
        raw = wf.readframes(wf.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32767.0


def write_mono_wav(path: Path, samples: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(samples, -0.99, 0.99) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def retime_wav(src: Path, dst: Path, tempo: float) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(src),
            "-af",
            f"atempo={tempo:.3f},highpass=f=85",
            "-ar",
            str(SR),
            "-ac",
            "1",
            str(dst),
        ],
        check=True,
        capture_output=True,
        text=True,
    )


async def generate_parts(voice_dir: Path) -> None:
    parts_dir = voice_dir / "parts"
    parts_dir.mkdir(parents=True, exist_ok=True)
    for sc in SCENES:
        raw_mp3 = parts_dir / f"{sc['id']}.raw.mp3"
        out_wav = parts_dir / f"{sc['id']}.wav"
        if out_wav.exists() and out_wav.stat().st_size > 10000:
            print(f"Skipping existing {sc['id']}")
            continue
        for attempt in range(1, 5):
            try:
                await synthesize_edge_tts(sc["text"], raw_mp3, sc["voice"], sc["rate"], sc["pitch"])
                normalize_audio_ffmpeg(raw_mp3, out_wav, sample_rate=SR)
                raw_mp3.unlink(missing_ok=True)
                print(f"Synthesized {sc['id']} (attempt {attempt})", flush=True)
                break
            except Exception as exc:
                raw_mp3.unlink(missing_ok=True)
                if attempt == 4:
                    raise
                print(f"Retrying {sc['id']} after error: {exc}", flush=True)
                await asyncio.sleep(2.0 * attempt)


def stitch_scenes(voice_dir: Path) -> tuple[list[dict], float]:
    parts_dir = voice_dir / "parts"
    meta = []
    cursor = 0.0
    stitched: list[np.ndarray] = []

    for sc in SCENES:
        orig_wav = parts_dir / f"{sc['id']}.wav"
        fast_wav = parts_dir / f"{sc['id']}.fast.wav"
        retime_wav(orig_wav, fast_wav, sc["tempo"])
        samples = read_mono_wav(fast_wav)
        fast_wav.unlink(missing_ok=True)

        thresh = 0.008
        nz = np.where(np.abs(samples) > thresh)[0]
        if len(nz) > 0:
            i0 = max(0, int(nz[0]) - int(0.025 * SR))
            i1 = min(len(samples), int(nz[-1]) + int(0.06 * SR))
            samples = samples[i0:i1]
            fade = min(int(0.01 * SR), len(samples) // 4)
            if fade > 0:
                samples[:fade] *= np.linspace(0.0, 1.0, fade)
                samples[-fade:] *= np.linspace(1.0, 0.0, fade)

        pre_n = int(round(sc["pre_silence"] * SR))
        post_n = int(round(sc["post_silence"] * SR))

        scene_start = round(cursor, 3)
        speech_start = round(cursor + pre_n / SR, 3)
        speech_end = round(speech_start + len(samples) / SR, 3)
        scene_end = round(speech_end + post_n / SR, 3)

        stitched.append(np.zeros(pre_n, dtype=np.float64))
        stitched.append(samples)
        stitched.append(np.zeros(post_n, dtype=np.float64))

        meta.append(
            {
                "id": sc["id"],
                "title": sc["title"],
                "start": scene_start,
                "end": scene_end,
                "duration": round(scene_end - scene_start, 3),
                "speech_start": speech_start,
                "speech_end": speech_end,
                "text": sc["text"],
            }
        )
        cursor = scene_end

    combined = np.concatenate(stitched)
    raw_combined = voice_dir / "narration.raw.wav"
    final_wav = voice_dir / "narration.wav"
    write_mono_wav(raw_combined, combined)
    total_dur = normalize_audio_ffmpeg(raw_combined, final_wav, sample_rate=SR)
    raw_combined.unlink(missing_ok=True)
    return meta, total_dur


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tts-only", action="store_true", help="Only synthesize per-scene TTS WAV parts (requires network)")
    parser.add_argument("--stitch-and-transcribe", action="store_true", help="Retime, stitch, normalize, and transcribe locally")
    args = parser.parse_args()

    base = Path(__file__).resolve().parent.parent
    voice_dir = base / "assets" / "voice"
    cap_dir = base / "assets" / "captions"
    cap_dir.mkdir(parents=True, exist_ok=True)
    narration_wav = voice_dir / "narration.wav"
    timing_path = cap_dir / "scene_timing.json"

    if args.tts_only or (not args.stitch_and_transcribe):
        asyncio.run(generate_parts(voice_dir))

    if args.stitch_and_transcribe or (not args.tts_only):
        meta, total_dur = stitch_scenes(voice_dir)
        timing_path.write_text(
            json.dumps({"total_duration": round(total_dur, 3), "scenes": meta}, indent=2),
            encoding="utf-8",
        )
        print(f"Stitched narration.wav: {total_dur:.3f}s")
        for m in meta:
            print(f"  {m['id']}: {m['start']:.2f}s - {m['end']:.2f}s (dur {m['duration']:.2f}s)")

        transcript = transcribe_faster_whisper(narration_wav, "base", "en", total_dur)
        t_path = cap_dir / "transcript.json"
        t_path.write_text(json.dumps(transcript, indent=2, ensure_ascii=False), encoding="utf-8")
        write_subtitles(transcript["segments"], t_path.with_suffix(".srt"), t_path.with_suffix(".vtt"))
        print(f"Wrote transcript to {t_path}")


if __name__ == "__main__":
    main()
