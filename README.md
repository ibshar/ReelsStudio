# ReelsStudio Video Engine

Vertical (1080×1920) video production workspace powered by:

1. **HyperFrames (`hyperframes`)** — HTML/CSS/GSAP video-as-code compositions, studio preview, linting, and MP4 rendering
2. **FFmpeg & FFprobe** — Media transcoding, audio loudness normalization (`-16 LUFS`), probing, and encoding (`~/.local/bin/ffmpeg`, `~/.local/bin/ffprobe`)
3. **Whisper (`faster-whisper` + `openai-whisper`)** — Word-level speech transcription and `.json` / `.srt` / `.vtt` caption generation (`.venv/`)
4. **Edge TTS (`edge-tts`)** — Neural voiceover synthesis (`.venv/`)

## Workspace Layout

- `index.html` — Root 1080×1920 portrait HyperFrames composition
- `compositions/` — Sub-compositions (`data-composition-src`)
- `assets/voice/` — Generated or imported voiceover tracks
- `assets/captions/` — Whisper transcripts (`transcript.json`, `.srt`, `.vtt`)
- `Raw Footage/` — Source video/audio clips
- `Style Reference/` — Visual/motion references
- `Export/` — Rendered MP4/WebM exports
- `scripts/audio_pipeline.py` — Unified Edge TTS → FFmpeg → Whisper CLI

## Quick Commands

```bash
# 1. Check HyperFrames & FFmpeg environment
npm run doctor

# 2. Generate voiceover (Edge TTS) + normalize (FFmpeg) + transcribe (Whisper)
npm run tts -- --text "Three things nobody tells you about editing Reels." \
  --voice en-US-AndrewMultilingualNeural \
  --out assets/voice/narration.wav \
  --transcript-out assets/captions/transcript.json

# Or transcribe an existing video/audio file
npm run transcribe -- "Raw Footage/clip.mp4" --out assets/captions/clip.json

# 3. Validate composition & preview in Studio
npm run check
npm run dev

# 4. Render final 1080x1920 MP4 to Export/
npm run render
```

## Optional: Standalone Agent Skills

If you want HyperFrames' standalone authoring skills installed globally for AI coding agents, run:

```bash
npx hyperframes skills update
```
