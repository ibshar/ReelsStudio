#!/usr/bin/env python3
"""Generate or retime per-scene documentary narration, stitch with tight pauses, and transcribe via Whisper."""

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
        "tempo": 1.32,
        "pre_silence": 0.18,
        "post_silence": 0.45,
        "text": (
            "Imagine waking up tomorrow... and every single plant on Earth has disappeared. "
            "Every tree. Every blade of grass. Every flower. Gone. "
            "Sounds impossible? But what happens next could mean the end of life as we know it."
        ),
    },
    {
        "id": "scene2",
        "title": "THE FOOD CHAIN COLLAPSES",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "tempo": 1.32,
        "pre_silence": 0.10,
        "post_silence": 0.40,
        "text": (
            "Within days, the world's food system would begin collapsing. "
            "Herbivores would lose their primary food source. "
            "Cows, deer, rabbits and countless insects would struggle to survive. "
            "And when herbivores disappear, the predators that depend on them would be next."
        ),
    },
    {
        "id": "scene3",
        "title": "THE OXYGEN CRISIS",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "tempo": 1.32,
        "pre_silence": 0.10,
        "post_silence": 0.40,
        "text": (
            "But here's something even scarier. "
            "Plants and other photosynthetic organisms produce much of the oxygen we breathe. "
            "Without them, Earth's oxygen production would collapse. "
            "Don't worry, you wouldn't suffocate overnight. "
            "But over longer timescales, the balance of our atmosphere would become increasingly dangerous."
        ),
    },
    {
        "id": "scene4",
        "title": "THE OCEANS BEGIN TO DIE",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "tempo": 1.32,
        "pre_silence": 0.10,
        "post_silence": 0.40,
        "text": (
            "And the oceans wouldn't be spared. "
            "Tiny photosynthetic organisms called phytoplankton help produce a huge share of Earth's oxygen. "
            "They also form the foundation of marine food webs. "
            "Without photosynthetic life, ocean ecosystems would face catastrophic collapse. "
            "Fish, whales and countless marine species would be threatened."
        ),
    },
    {
        "id": "scene5",
        "title": "HUMAN CIVILIZATION COLLAPSES",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "tempo": 1.32,
        "pre_silence": 0.10,
        "post_silence": 0.40,
        "text": (
            "For humans, the consequences would be devastating. "
            "Crops would vanish. Livestock farming would collapse. "
            "Food shortages would trigger economic chaos, mass migration and conflict. "
            "Industries dependent on plants, from cotton to timber and medicines, would be severely disrupted. "
            "Modern civilization would face an unprecedented survival crisis."
        ),
    },
    {
        "id": "scene6",
        "title": "THE EARTH WITHOUT GREEN",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "tempo": 1.32,
        "pre_silence": 0.10,
        "post_silence": 0.45,
        "text": (
            "Without plants, carbon dioxide would also accumulate faster because one of Earth's biggest natural carbon sinks would be gone. "
            "Climate systems would change, ecosystems would unravel, and biodiversity would crash. "
            "Even the soil would suffer as roots disappeared and erosion increased. "
            "Earth wouldn't explode. It would slowly become a much harsher place to survive."
        ),
    },
    {
        "id": "scene7",
        "title": "THE EMOTIONAL ENDING",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "tempo": 1.22,
        "pre_silence": 0.20,
        "post_silence": 2.60,
        "text": (
            "Here's the truth: Plants aren't just part of nature. "
            "They're one of the foundations of life on Earth. "
            "They feed us, support ecosystems, regulate our climate and help maintain the air we breathe. "
            "So the next time you see a tree, remember... it's doing far more than just standing there. "
            "It's helping keep our planet alive."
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


def stitch_scenes(voice_dir: Path, use_existing_parts: bool) -> tuple[list[dict], float]:
    parts_dir = voice_dir / "parts"
    for p in parts_dir.glob("*.raw.mp3"):
        p.unlink(missing_ok=True)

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
    parser.add_argument("--retime-existing", action="store_true", help="Retime existing parts WAVs and run Whisper")
    args = parser.parse_args()

    base = Path(__file__).resolve().parent.parent
    voice_dir = base / "assets" / "voice"
    cap_dir = base / "assets" / "captions"
    cap_dir.mkdir(parents=True, exist_ok=True)
    narration_wav = voice_dir / "narration.wav"
    timing_path = cap_dir / "scene_timing.json"

    meta, total_dur = stitch_scenes(voice_dir, use_existing_parts=True)
    timing_path.write_text(
        json.dumps({"total_duration": round(total_dur, 3), "scenes": meta}, indent=2),
        encoding="utf-8",
    )
    print(f"Prepared narration.wav: {total_dur:.2f}s across {len(meta)} scenes")

    transcript = transcribe_faster_whisper(narration_wav, "base", "en", total_dur)
    out_json = cap_dir / "transcript.json"
    out_json.write_text(json.dumps(transcript, indent=2, ensure_ascii=False), encoding="utf-8")
    write_subtitles(transcript["segments"], out_json.with_suffix(".srt"), out_json.with_suffix(".vtt"))
    print(f"Wrote transcript to {out_json} ({len(transcript['segments'])} segments)")


if __name__ == "__main__":
    main()
