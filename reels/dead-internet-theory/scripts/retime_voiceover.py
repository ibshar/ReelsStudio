#!/usr/bin/env python3
"""Slice and retime narration.wav to exact documentary scene pacing (100-110s) and re-transcribe."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REEL_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = REEL_DIR.parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))
from audio_pipeline import transcribe_faster_whisper, write_subtitles  # noqa: E402

VOICE_DIR = REEL_DIR / "assets" / "voice"
CAP_DIR = REEL_DIR / "assets" / "captions"

# Exact cuts from the initial 112.47s narration.wav
SLICES = [
    {"id": "scene1", "src_start": 0.42, "src_end": 5.65, "tempo": 1.02, "lead_in": 0.85, "tail_pad": 2.40},
    {"id": "scene2", "src_start": 5.85, "src_end": 20.65, "tempo": 1.09, "lead_in": 0.30, "tail_pad": 0.40},
    {"id": "scene3", "src_start": 20.85, "src_end": 37.98, "tempo": 1.09, "lead_in": 0.30, "tail_pad": 0.38},
    {"id": "scene4", "src_start": 38.18, "src_end": 59.68, "tempo": 1.09, "lead_in": 0.30, "tail_pad": 0.40},
    {"id": "scene5", "src_start": 59.82, "src_end": 81.10, "tempo": 1.09, "lead_in": 0.30, "tail_pad": 0.38},
    {"id": "scene6", "src_start": 81.20, "src_end": 99.78, "tempo": 1.09, "lead_in": 0.30, "tail_pad": 0.40},
    {"id": "scene7", "src_start": 99.92, "src_end": 110.30, "tempo": 1.04, "lead_in": 0.30, "tail_pad": 2.30},
]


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


def main() -> None:
    src_wav = VOICE_DIR / "narration.wav"
    orig_wav = VOICE_DIR / "narration_untrimmed.wav"
    if not orig_wav.exists():
        src_wav.replace(orig_wav)

    tmp_dir = VOICE_DIR / "_slices"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    cursor = 0.0
    timings = []
    inputs = []
    filter_parts = []
    mix_labels = []

    for idx, s in enumerate(SLICES):
        clip_wav = tmp_dir / f"{s['id']}.wav"
        dur_raw = s["src_end"] - s["src_start"]
        af = (
            f"atrim=start={s['src_start']:.3f}:end={s['src_end']:.3f},"
            f"asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d=0.020,"
            f"afade=t=out:st={max(0.05, dur_raw - 0.025):.3f}:d=0.025,"
            f"atempo={s['tempo']:.3f}"
        )
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(orig_wav), "-af", af, "-ar", "48000", "-ac", "1", str(clip_wav)],
            check=True,
            capture_output=True,
        )
        clip_dur = probe_duration(clip_wav)

        scene_start = round(cursor, 3)
        vo_start = round(scene_start + s["lead_in"], 3)
        vo_end = round(vo_start + clip_dur, 3)
        scene_end = round(vo_end + s["tail_pad"], 3)
        cursor = scene_end

        delay_ms = round(vo_start * 1000)
        inputs.extend(["-i", str(clip_wav)])
        lbl = f"s{idx}"
        filter_parts.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms}[{lbl}]")
        mix_labels.append(f"[{lbl}]")

        timings.append({
            "id": s["id"],
            "scene_start": scene_start,
            "vo_start": vo_start,
            "vo_end": vo_end,
            "scene_end": scene_end,
            "duration": round(scene_end - scene_start, 3),
        })

    total_dur = round(cursor, 3)
    filter_complex = (
        ";".join(filter_parts)
        + f";{''.join(mix_labels)}amix=inputs={len(SLICES)}:duration=longest:normalize=0,"
        + f"apad=whole_dur={total_dur:.3f},"
        + "loudnorm=I=-16.5:TP=-1.5:LRA=9"
    )
    subprocess.run(
        ["ffmpeg", "-y", *inputs, "-filter_complex", filter_complex, "-ar", "48000", "-ac", "1", "-t", f"{total_dur:.3f}", str(src_wav)],
        check=True,
        capture_output=True,
    )
    final_dur = probe_duration(src_wav)
    print(f"Retimed narration.wav duration: {final_dur:.3f}s")

    meta = {"total_duration": round(final_dur, 3), "scenes": timings}
    (VOICE_DIR / "scene_timings.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=2))

    transcript = transcribe_faster_whisper(src_wav, "base", "en", final_dur)
    t_path = CAP_DIR / "transcript.json"
    t_path.write_text(json.dumps(transcript, indent=2, ensure_ascii=False), encoding="utf-8")
    write_subtitles(transcript["segments"], t_path.with_suffix(".srt"), t_path.with_suffix(".vtt"))
    print(f"Wrote {t_path} ({len(transcript['segments'])} segments)")


if __name__ == "__main__":
    main()
