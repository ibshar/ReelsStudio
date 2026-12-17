#!/usr/bin/env python3
"""Build single-pass Edge TTS voiceover, insert documentary pauses, and emit Whisper transcript."""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from pathlib import Path

import edge_tts

REEL_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = REEL_DIR.parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))
from audio_pipeline import transcribe_faster_whisper, write_subtitles  # noqa: E402

VOICE_DIR = REEL_DIR / "assets" / "voice"
CAP_DIR = REEL_DIR / "assets" / "captions"

VOICE = "en-US-AndrewMultilingualNeural"
RATE = "+18%"
PITCH = "-5Hz"

FULL_TEXT = (
    "Here's a disturbing thought... "
    "What if most of the people you're interacting with on the internet aren't actually people? ... "
    "This idea is called the Dead Internet Theory. "
    "It suggests that a growing portion of the internet is no longer driven by real people, "
    "but by bots, automated accounts, and AI-generated content. "
    "According to its more extreme version, much of what we see online is artificial. ... "
    "And honestly, there's a reason this theory feels increasingly believable. "
    "Think about it. "
    "You see hundreds of comments repeating the same opinions. "
    "Fake-looking accounts promoting products. "
    "Websites filled with generic AI articles. "
    "And videos generating thousands of interactions through automated engagement. ... "
    "But here's where things get interesting. "
    "According to Thales' 2025 Imperva Bad Bot Report, automated traffic accounted for 51 percent of global web traffic in 2024. "
    "And research from the Internet Archive, Stanford, and Imperial College London found that by mid-2025, "
    "roughly 35 percent of newly published websites were classified as AI-generated or AI-assisted. ... "
    "So, are we already living in a dead internet? "
    "Not exactly. "
    "Search engines need bots. Websites use automation. "
    "And AI-generated content doesn't automatically mean fake information or fake people. "
    "There is no conclusive evidence that the majority of online conversations are secretly controlled by bots, "
    "or that one coordinated operation is manufacturing the entire internet. ... "
    "The real danger might not be that AI replaces every human online. "
    "It's that AI makes producing fake content, fake engagement, and convincing fake identities incredibly cheap and easy. "
    "And as AI agents become more capable, telling whether you're interacting with a human or a machine could become increasingly difficult. ... "
    "Maybe the internet isn't dead yet. "
    "Maybe it's just becoming harder to tell who's actually alive on the other side of the screen. "
    "So here's a question... "
    "The last comment you read today... "
    "was it written by a human?"
)


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    )
    return float(out.strip())


async def synth_single(out_mp3: Path) -> None:
    voices = [VOICE, "en-US-ChristopherNeural"]
    last_err = None
    for v in voices:
        for attempt in range(3):
            try:
                comm = edge_tts.Communicate(text=FULL_TEXT, voice=v, rate=RATE, pitch=PITCH)
                await comm.save(str(out_mp3))
                return
            except Exception as exc:
                last_err = exc
                await asyncio.sleep(2.0 * (attempt + 1))
    raise RuntimeError(f"Edge TTS failed: {last_err}")


def main() -> None:
    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    CAP_DIR.mkdir(parents=True, exist_ok=True)

    raw_mp3 = VOICE_DIR / "narration.raw.mp3"
    base_wav = VOICE_DIR / "narration_base.wav"
    final_wav = VOICE_DIR / "narration.wav"

    asyncio.run(synth_single(raw_mp3))

    # Convert to clean 48kHz mono WAV (highpass 80Hz, trim leading/trailing dead air)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(raw_mp3),
            "-af",
            "silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,highpass=f=80",
            "-ar",
            "48000",
            "-ac",
            "1",
            str(base_wav),
        ],
        check=True,
        capture_output=True,
    )
    raw_mp3.unlink(missing_ok=True)
    speech_dur = probe_duration(base_wav)
    print(f"Base speech duration: {speech_dur:.3f}s")

    # Add 0.85s opening black+notification lead-in and 2.30s closing freeze+glitch+ping tail
    lead_in = 0.85
    tail_pad = 2.30
    total_dur = round(lead_in + speech_dur + tail_pad, 3)

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(base_wav),
            "-af",
            f"adelay={round(lead_in * 1000)}|{round(lead_in * 1000)},apad=whole_dur={total_dur:.3f},loudnorm=I=-16.5:TP=-1.5:LRA=9",
            "-ar",
            "48000",
            "-ac",
            "1",
            "-t",
            f"{total_dur:.3f}",
            str(final_wav),
        ],
        check=True,
        capture_output=True,
    )
    base_wav.unlink(missing_ok=True)
    final_dur = probe_duration(final_wav)
    print(f"Final narration.wav duration: {final_dur:.3f}s")

    transcript = transcribe_faster_whisper(final_wav, "base", "en", final_dur)
    t_path = CAP_DIR / "transcript.json"
    t_path.write_text(json.dumps(transcript, indent=2, ensure_ascii=False), encoding="utf-8")
    write_subtitles(transcript["segments"], t_path.with_suffix(".srt"), t_path.with_suffix(".vtt"))
    print(f"Wrote {t_path} ({len(transcript['segments'])} segments)")


if __name__ == "__main__":
    main()
