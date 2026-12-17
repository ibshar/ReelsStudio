#!/usr/bin/env python3
"""ReelsStudio audio pipeline: Edge TTS -> FFmpeg -> Whisper word-level captions."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
from pathlib import Path
from typing import Any


def format_timestamp(seconds: float, vtt: bool = False) -> str:
    """Format seconds as SRT (HH:MM:SS,mmm) or WebVTT (HH:MM:SS.mmm)."""
    total_ms = max(0, round(seconds * 1000))
    hours, rem = divmod(total_ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1_000)
    sep = "." if vtt else ","
    return f"{hours:02d}:{minutes:02d}:{secs:02d}{sep}{ms:03d}"


def write_subtitles(segments: list[dict[str, Any]], srt_path: Path, vtt_path: Path) -> None:
    """Write SRT and VTT files from Whisper segments."""
    srt_lines: list[str] = []
    vtt_lines: list[str] = ["WEBVTT", ""]

    for idx, seg in enumerate(segments, start=1):
        start = float(seg["start"])
        end = float(seg["end"])
        text = str(seg["text"]).strip()
        if not text:
            continue
        srt_lines.extend([str(idx), f"{format_timestamp(start)} --> {format_timestamp(end)}", text, ""])
        vtt_lines.extend([f"{format_timestamp(start, vtt=True)} --> {format_timestamp(end, vtt=True)}", text, ""])

    srt_path.parent.mkdir(parents=True, exist_ok=True)
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")
    vtt_path.write_text("\n".join(vtt_lines), encoding="utf-8")


async def synthesize_edge_tts(
    text: str,
    raw_mp3: Path,
    voice: str,
    rate: str,
    pitch: str,
) -> None:
    """Synthesize speech audio via Edge TTS."""
    import edge_tts

    raw_mp3.parent.mkdir(parents=True, exist_ok=True)
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await communicate.save(str(raw_mp3))


def normalize_audio_ffmpeg(input_audio: Path, output_audio: Path, sample_rate: int = 48000) -> float:
    """Convert and loudness-normalize audio with FFmpeg, then return duration in seconds."""
    output_audio.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(input_audio),
            "-af",
            "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-ar",
            str(sample_rate),
            "-ac",
            "1",
            str(output_audio),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(output_audio),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(probe.stdout.strip())


def transcribe_faster_whisper(
    audio_path: Path,
    model_name: str,
    language: str | None,
    duration: float | None,
) -> dict[str, Any]:
    """Transcribe audio with faster-whisper and return OpenAI-compatible JSON with word timestamps."""
    from faster_whisper import WhisperModel

    cpu_threads = min(8, os.cpu_count() or 4)
    model = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=cpu_threads)
    seg_iter, info = model.transcribe(
        str(audio_path),
        language=language,
        word_timestamps=True,
        vad_filter=True,
    )

    segments: list[dict[str, Any]] = []
    full_text_parts: list[str] = []
    for idx, seg in enumerate(seg_iter):
        words = [
            {
                "word": w.word,
                "start": round(float(w.start), 3),
                "end": round(float(w.end), 3),
                "probability": round(float(w.probability), 4),
            }
            for w in (seg.words or [])
        ]
        text = seg.text.strip()
        full_text_parts.append(text)
        segments.append(
            {
                "id": idx,
                "start": round(float(seg.start), 3),
                "end": round(float(seg.end), 3),
                "text": text,
                "words": words,
            }
        )

    return {
        "text": " ".join(full_text_parts).strip(),
        "language": info.language,
        "duration": round(duration if duration is not None else float(info.duration), 3),
        "segments": segments,
    }


def transcribe_openai_whisper(
    audio_path: Path,
    model_name: str,
    language: str | None,
    duration: float | None,
) -> dict[str, Any]:
    """Transcribe audio with openai-whisper and return JSON with word timestamps."""
    import whisper

    model = whisper.load_model(model_name, device="cpu")
    result = model.transcribe(
        str(audio_path),
        language=language,
        word_timestamps=True,
        fp16=False,
    )
    segments: list[dict[str, Any]] = []
    for idx, seg in enumerate(result.get("segments", [])):
        words = [
            {
                "word": w["word"],
                "start": round(float(w["start"]), 3),
                "end": round(float(w["end"]), 3),
                "probability": round(float(w.get("probability", 1.0)), 4),
            }
            for w in seg.get("words", [])
        ]
        segments.append(
            {
                "id": idx,
                "start": round(float(seg["start"]), 3),
                "end": round(float(seg["end"]), 3),
                "text": str(seg["text"]).strip(),
                "words": words,
            }
        )

    return {
        "text": str(result.get("text", "")).strip(),
        "language": result.get("language", language or "en"),
        "duration": round(duration or (segments[-1]["end"] if segments else 0.0), 3),
        "segments": segments,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="ReelsStudio Edge TTS + FFmpeg + Whisper pipeline")
    subparsers = parser.add_subparsers(dest="command", required=True)

    tts_p = subparsers.add_parser("tts", help="Generate voiceover with Edge TTS, normalize with FFmpeg, and transcribe with Whisper")
    tts_src = tts_p.add_mutually_exclusive_group(required=True)
    tts_src.add_argument("--text", help="Script text to speak")
    tts_src.add_argument("--text-file", type=Path, help="Path to UTF-8 script text file")
    tts_p.add_argument("--voice", default="en-US-AndrewMultilingualNeural", help="Edge TTS voice name")
    tts_p.add_argument("--rate", default="+0%", help="Edge TTS speaking rate (e.g. +10%%, -5%%)")
    tts_p.add_argument("--pitch", default="+0Hz", help="Edge TTS pitch adjustment")
    tts_p.add_argument("--out", type=Path, default=Path("assets/voice/narration.wav"), help="Normalized output audio path")
    tts_p.add_argument("--transcript-out", type=Path, default=Path("assets/captions/transcript.json"), help="Output Whisper JSON path")
    tts_p.add_argument("--model", default="base", help="Whisper model (e.g. base, small, large-v3-turbo)")
    tts_p.add_argument("--engine", choices=["faster-whisper", "openai-whisper"], default="faster-whisper")
    tts_p.add_argument("--language", default=None, help="Optional language code (e.g. en)")
    tts_p.add_argument("--skip-transcribe", action="store_true", help="Skip Whisper transcription")

    tr_p = subparsers.add_parser("transcribe", help="Transcribe an existing audio or video file with Whisper")
    tr_p.add_argument("input", type=Path, help="Input audio/video file")
    tr_p.add_argument("--out", type=Path, default=Path("assets/captions/transcript.json"), help="Output JSON path")
    tr_p.add_argument("--model", default="base", help="Whisper model (e.g. base, small, large-v3-turbo)")
    tr_p.add_argument("--engine", choices=["faster-whisper", "openai-whisper"], default="faster-whisper")
    tr_p.add_argument("--language", default=None, help="Optional language code (e.g. en)")

    args = parser.parse_args()

    if args.command == "tts":
        script_text = args.text if args.text is not None else args.text_file.read_text(encoding="utf-8").strip()
        raw_mp3 = args.out.with_suffix(".raw.mp3")
        asyncio.run(synthesize_edge_tts(script_text, raw_mp3, args.voice, args.rate, args.pitch))
        duration = normalize_audio_ffmpeg(raw_mp3, args.out)
        raw_mp3.unlink(missing_ok=True)
        print(f"Generated voiceover: {args.out} ({duration:.2f}s)")

        if not args.skip_transcribe:
            transcriber = transcribe_faster_whisper if args.engine == "faster-whisper" else transcribe_openai_whisper
            transcript = transcriber(args.out, args.model, args.language, duration)
            args.transcript_out.parent.mkdir(parents=True, exist_ok=True)
            args.transcript_out.write_text(json.dumps(transcript, indent=2, ensure_ascii=False), encoding="utf-8")
            write_subtitles(
                transcript["segments"],
                args.transcript_out.with_suffix(".srt"),
                args.transcript_out.with_suffix(".vtt"),
            )
            print(f"Wrote transcript + SRT/VTT: {args.transcript_out}")
    elif args.command == "transcribe":
        transcriber = transcribe_faster_whisper if args.engine == "faster-whisper" else transcribe_openai_whisper
        transcript = transcriber(args.input, args.model, args.language, None)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(transcript, indent=2, ensure_ascii=False), encoding="utf-8")
        write_subtitles(
            transcript["segments"],
            args.out.with_suffix(".srt"),
            args.out.with_suffix(".vtt"),
        )
        print(f"Wrote transcript + SRT/VTT: {args.out}")


if __name__ == "__main__":
    main()
