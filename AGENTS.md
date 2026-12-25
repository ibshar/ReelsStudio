# HyperFrames Composition Project

This folder is a [HyperFrames](https://hyperframes.heygen.com) video: HTML, CSS and seekable
animations (GSAP by default) that the `hyperframes` CLI previews in the browser and renders to
MP4.

## Skills — read these first

**Invoke the relevant skill before writing or modifying compositions.** Skills encode framework-specific patterns (e.g., `window.__timelines` registration, `data-*` attribute semantics, shader-compatible CSS rules) that generic web docs don't cover, so compositions written without them break.

**Doing anything with HyperFrames?** Start at `/hyperframes`. Make any video by asking for it; the `/hyperframes` skill carries the contract and the references (each kind of film, story, motion, look, sound, review, captions, overlays). Read it first, especially when there's no project context to orient you.

- `/hyperframes` — read first for any request to make, edit, animate or render a video, motion graphic, captions or overlays. Holds the render contract and the work loop.
- `/hyperframes-cli` — the CLI by job: scaffold, check, look at frames, edit the timeline, preview, render, publish, project history.
- `/hyperframes-registry` — ready-made blocks and components installed as editable source. Search it before hand-building any named visual.
- `/media-use` — get or make any media (music, sound effects, images, voiceover, avatar and generated video, transcripts, cutouts, colour grades) and mix placed audio.
- `/reverse-any-video` — rebuild any video file as an editable HyperFrames project and check it against the original frame by frame (HyperFrames Pro).
- `/style-sampling` — make a new episode on your topic in one of five proven styles (HyperFrames Pro).
- `/figma` — bring a Figma design, frame, logo or brand into a video.
- `/slideshow` — a presentation or pitch deck. Output is a navigable deck, not a rendered MP4.
- `/remotion-to-hyperframes` — bring existing video code or footage into HyperFrames (Remotion first; also Motion Canvas, Lottie, Three.js, canvas, or renders from other tools) and verify it frame by frame against the original.
- `/agent-wrapped` — a personal Wrapped film from your Claude Code, Codex or ChatGPT history.

**Changing how real footage or images look or reveal?** Load `/media-use` and read its `references/media-treatments.md` before editing, even when the request only says dark, flat, boring, retro, private, or “make the reveal cooler.” It governs how footage is treated, never whether media may be used. Use canonical media treatments and seek-safe motion; do not improvise equivalent CSS/SVG filters or overlays.

> **Tailwind v4 projects** (`hyperframes init --tailwind`): see `hyperframes-cli/references/init-and-scaffold.md` (Tailwind).

> Follow the loaded skill’s launcher instructions for every CLI command below.
>
> **Using a HyperFrames plugin?** Load skills from that installed bundle and follow
> its `hyperframes/references/plugin-installation.md` execution rules. The person updates
> the plugin through its plugin manager; the standalone commands below do not apply.
>
> **Standalone skill missing or stale?** Installing and updating skills is the person's step:
> tell them which skill is missing or stale, and do not run the install yourself. For the user:
> `npx hyperframes skills update <name>` installs/refreshes that skill, and bare
> `npx hyperframes skills update` refreshes the core set plus everything already installed —
> neither pulls the full set. Newly installed skills load in a new agent session.

## Commands

```bash
npm run dev          # human-operated foreground preview (blocks until stopped)
HYPERFRAMES_CHROME_SANDBOX=0 npx hyperframes preview --background reels/<reel-slug>  # agent-safe persistent Studio preview for a reel
npx hyperframes preview --status      # verify the persistent preview is listening
npx hyperframes preview --stop        # stop it when review is finished
npx hyperframes memory --json         # what the person asked agents to remember, on every project
HYPERFRAMES_CHROME_SANDBOX=0 npx hyperframes check reels/<reel-slug>        # lint + runtime + layout + motion + contrast (one command)
HYPERFRAMES_CHROME_SANDBOX=0 npx hyperframes snapshot reels/<reel-slug> --at 1,3,5  # PNG frames at those seconds, to look at before rendering
HYPERFRAMES_CHROME_SANDBOX=0 npx hyperframes render reels/<reel-slug> -o Export/<ReelName>.mp4 --gpu --browser-gpu  # render using GPU encoding + browser GPU when available (drop --gpu / use --no-browser-gpu to fall back)
npm run share        # share a rendered video for review and get a link
npx hyperframes lint --verbose  # include info-level findings
npx hyperframes lint --json     # machine-readable output for CI
npx hyperframes docs <topic> # reference docs in terminal
```

> **Agents must use `npx hyperframes preview --background` for Studio handoff.** It opens
> Studio the first time for this folder; after that, give the person the link. Do not rely
> on a shell/tool `run_in_background` wrapper around `npm run dev`: that foreground process
> remains owned by the invoking session and can disappear while the browser stays open,
> leaving refreshes at `ERR_CONNECTION_TIMED_OUT`. Verify with `preview --status`. The desktop
> app can't edit the project while this preview runs, so `npx hyperframes open` stops it first.
> If you hand the project to the app another way, run `preview --stop` before you do. Otherwise keep it
> alive through review, and stop it explicitly with `preview --stop` afterward.

> **Back from the desktop app.** Once this project was opened in the HyperFrames desktop app, run `npx hyperframes catch-up` before your next change here: it lists what the person asked Framey in the app and which files changed since.

> **Pinned CLI version.** These scripts pin an exact `hyperframes@X.Y.Z` so this project re-renders identically over time. Weeks later that pin lags fixes shipped since. With standalone skills, run the installed launcher with `--cli-version latest upgrade --project . --check` to see the delta. Repeat without `--check` to rewrite the pins. Plugin workflows keep their bundled CLI.

## Documentation

**For quick reference**, use the local CLI docs command (no network required):

```bash
npx hyperframes docs <topic>
```

Topics: `data-attributes`, `gsap`, `compositions`, `rendering`, `examples`, `troubleshooting`

**For full documentation**, discover pages via the machine-readable index — do NOT guess URLs:

```
https://hyperframes.heygen.com/llms.txt
```

## Per-Reel Project Isolation & Export Rules (MANDATORY)

This workspace generates multiple Instagram Reels from individual prompts. **Never overwrite existing reels, root shared tooling, or previous exports.**

1. **Create a dedicated folder per video prompt**:
   - Place every new reel inside `reels/<reel-slug>/` using a descriptive kebab-case slug (e.g. `reels/quantum-entanglement/`).
   - If `reels/<reel-slug>/` already exists and the prompt is for a *new* video (not editing that reel), choose a distinct slug (e.g. append `-2` or a date/topic qualifier).
   - Keep all reel-specific files inside `reels/<reel-slug>/`:
     - `reels/<reel-slug>/index.html` — main `1080×1920` composition (root timeline)
     - `reels/<reel-slug>/compositions/` — sub-compositions referenced via `data-composition-src`
     - `reels/<reel-slug>/assets/` — reel-specific `voice/`, `audio/`, `captions/transcript.json`, and `media/`
     - `reels/<reel-slug>/meta.json` & `reels/<reel-slug>/hyperframes.json`
     - `reels/<reel-slug>/scripts/` — any reel-specific generator scripts (do not put reel-specific generators in root `scripts/`)
   - Do **not** place new reel-specific compositions, voiceovers, transcripts, or generated scripts in the workspace root (`index.html`, `compositions/`, `assets/voice/`, `assets/captions/`, `scripts/`).

2. **Reuse common workspace resources**:
   - Use the shared Python environment (`.venv/`) and shared `node_modules/` / `hyperframes` CLI from the workspace root.
   - Use the shared `scripts/audio_pipeline.py` CLI by passing reel-specific paths:
     ```bash
     .venv/bin/python scripts/audio_pipeline.py tts \
       --text "..." \
       --out reels/<reel-slug>/assets/voice/narration.wav \
       --transcript-out reels/<reel-slug>/assets/captions/transcript.json
     ```
   - Reuse shared assets and references at the root: `Style Reference/`, `Raw Footage/`, and any shared assets under `assets/shared/` (never duplicate large shared libraries unnecessarily).
   - **Ask Which Style to Use First (MANDATORY)**: Whenever asked to create a new video (unless the user already specified a style in their prompt), ask the user which style sheet to use before building:
     - `.agents/rules/reel-style.md` — **Default** (Editorial Cinema, Cosmic Data Explainer, Minimalist Data, or Letterboxed; `-14.2 LUFS`).
     - `.agents/rules/reel-style-teded.md` — **TED-Ed Animated Explainer** (hand-inked foreground characters, lineless painterly backgrounds, act-based tonal palettes, playful amber/red kinetic display lettering, hard/match cuts, modular acoustic score & diegetic foley; `-15.0` to `-14.2 LUFS`).
     - *(Or any additional `.agents/rules/reel-style-*.md` file present.)*
     Once confirmed, read and follow the selected style sheet. If the user says "default" or leaves it unspecified after being asked, use `.agents/rules/reel-style.md`.

3. **Run HyperFrames commands against `reels/<reel-slug>`**:
   - Always pass the reel folder path (`reels/<reel-slug>`) to `hyperframes check`, `snapshot`, `preview`, and `render` instead of running root `npm run render` (which targets root `.` and `Export/output.mp4`).

4. **Name and export safely to `Export/` (never overwrite)**:
   - Give every rendered video a clear, descriptive filename in `Export/` (e.g. `Export/QuantumEntanglement.mp4` or `Export/quantum-entanglement.mp4`; never generic `Export/output.mp4`).
   - Before rendering, check `Export/` for an existing file with that name. If `Export/<ReelName>.mp4` already exists, increment or suffix it (e.g. `Export/<ReelName>_v2.mp4`, `_v3.mp4`, or `Export/<ReelName>_YYYYMMDD-HHMMSS.mp4`) so an existing export is **never** overwritten.

## Workspace & Reel Project Structure

- `reels/<reel-slug>/` — isolated folder for each generated reel (`index.html`, `compositions/`, `assets/`, `meta.json`, `hyperframes.json`, optional `scripts/`)
- `scripts/audio_pipeline.py` — shared Edge TTS + FFmpeg + Whisper pipeline
- `Style Reference/` — shared visual/motion/sound reference videos
- `Raw Footage/` — shared source footage pool
- `assets/shared/` — shared reusable fonts, SFX, BGM beds, or brand assets (when present)
- `Export/` — final named MP4 outputs (never overwrite existing files)
- `.agents/rules/reel-style.md` — **default** ReelsStudio style sheet (Editorial Cinema / Cosmic / Minimalist / Letterboxed)
- `.agents/rules/reel-style-teded.md` — optional TED-Ed-inspired animated storytelling style sheet

## Linting — ALWAYS RUN AFTER CHANGES

After creating or editing any `.html` composition, **always** run the full check before considering the task complete:

```bash
npx hyperframes check
```

Fix all errors before presenting the result. Warnings should be reviewed before rendering.

Then look at what you changed: `npx hyperframes snapshot --at <seconds>` (or `--range START,END`, `--composition <id>`) at the moments you edited, and read the frames before you reply. A passing check does not show how it looks.

## Key Rules

1. Every timed element needs `data-start` and a duration. `data-start` is what marks it as timed; `data-track-index` is an optional Studio display lane the render never reads
2. Give timed visual elements `class="clip"`. The framework keys visibility off `data-start`, not the class, but the shared `.clip` CSS is what gives a scene its full-frame box, and `lint` warns without it
3. Register one paused root timeline per composition on `window.__timelines`:
   ```js
   window.__timelines = window.__timelines || {};
   window.__timelines["composition-id"] = gsap.timeline({ paused: true });
   ```
   Scene timelines manually added to this root must not be paused. A paused
   child does not advance when the root is seeked. The runtime activates
   registered composition siblings, not arbitrary nested scene timelines.
4. A video with sound keeps it on the `<video>` (`data-has-audio="true"`, no `muted`). Use a separate `<audio>` for music, voiceover, replacement audio, J/L cuts, or audio detached in Studio. Silent footage and b-roll: `muted`.
5. Sub-compositions use `data-composition-src="compositions/file.html"` to reference other HTML files
6. Only deterministic logic — no `Date.now()`, no `Math.random()`, no network fetches
7. **Full-height 9:16 framing & Visual Originality (anti-cookie-cutter)** (per `.agents/rules/reel-style.md`): Do NOT default every reel to the same cosmic starfield/cyan-wireframe/perspective-grid template. Choose an aesthetic archetype, palette, caption style, and per-scene layout structure suited to the topic (Editorial Cinema with bespoke imagery, Minimalist Data/Charts, Cosmic Explainer, or Letterboxed) while utilizing the full `1080×1920` frame (`Y: 175–350` masthead/badge, `Y: 375–1370` varied mid-stage visuals, `Y: 1455–1625` captions, `Y: 1680–1920` progress bar/margin).
8. **SVG GSAP & Font Guards**: Never animate `x`/`y`/`scale` on an SVG `<g>` that already has `transform="translate(...)"` (wrap with an outer `<g transform="...">` and animate the inner `<g>`), keep readable text `>= 28px`, prevent header labels inside cards from colliding, keep rotating SVG rings separate from horizontal labels, and use HyperFrames-mapped font families (`"Oswald"`, `"League Gothic"`, `"Inter"`) rather than unmapped OS fonts like `Impact`.
9. **Generated Scene Visuals & Scrim Layering (`image-generator` / Nano Banana)**: When generating bespoke `9:16` scene images via `image-generator`, prompt for no embedded text/watermarks and dark top/bottom negative space, copy the resulting `.jpg` files into `reels/<reel-slug>/assets/media/` (referenced relative to `index.html`), mark Ken Burns `.photo-wrap` containers with `data-layout-allow-overflow="true"`, and place dark gradient scrims inside each scene behind its `<svg>` UI overlay (never in a higher `backdrop-layer` over scene text). If image generation hits quota limits (`RESOURCE_EXHAUSTED`), seamlessly match remaining scenes with cohesive palette-aligned atmospheric SVG/CSS backdrops. Keep `AGENTS.md` and `CLAUDE.md` synchronized.
10. **Outro CTA & Copy-Paste Instagram Description (MANDATORY)**: For every Instagram Reel, **always** include a clear **like, share, and subscribe** call-to-action toward the end of the video (displayed cleanly in the outro stamp/overlay during the closing seconds, and naturally echoed in the closing voiceover line when writing the script). After rendering, **always** provide a ready-to-copy-paste **Instagram Reel description** (hook line, concise summary, like/share/subscribe CTA, and relevant hashtags) in your final response (and save it to `reels/<reel-slug>/caption.txt`).
11. **Environment & Dependency Preflight Check (MANDATORY)**: Before building, previewing, transcribing, or rendering on a machine, verify that all required dependencies are installed and working:
    - **Node.js & HyperFrames**: `node_modules/hyperframes` installed and `npx hyperframes doctor` passing (on Windows PowerShell, use `npm.cmd` / `npx.cmd` if `.ps1` execution policy blocks `npm`/`npx`).
    - **FFmpeg & FFprobe**: both `ffmpeg` and `ffprobe` available on `PATH`.
    - **Python & `.venv`**: system `python`/`python3` installed and the project virtual environment present (`.venv\Scripts\python.exe` on Windows, `.venv/bin/python` on Linux/macOS — invoked cross-platform via `node scripts/run_python.mjs`).
    - **Whisper & Edge TTS (inside `.venv`)**: `edge_tts`, `faster_whisper`, `whisper` (`openai-whisper`), `av`, and CPU-only `torch` importable inside `.venv`.
    - **If anything is missing**: **inform the user clearly what is missing** and install it (e.g. `npm install` for HyperFrames/Node deps; OS package manager such as `winget`/`apt`/`brew` for Python or FFmpeg; create `.venv`, install CPU-only `torch` via `--index-url https://download.pytorch.org/whl/cpu`, then install `requirements.txt`), and re-verify before continuing. If a system-level install requires admin privileges or interactive approval, ask the user before proceeding or report the exact command.
12. **Prefer GPU Acceleration When Available for Rendering**: Before rendering with `hyperframes render` (or FFmpeg encoding), check whether a supported GPU and hardware encoder are available (e.g., `nvidia-smi` / FFmpeg encoders such as `h264_nvenc`, `h264_amf`, `h264_qsv`, or `h264_videotoolbox`). When available, pass `--gpu --browser-gpu` to `hyperframes render` (or use the corresponding hardware encoder flag in standalone FFmpeg commands; note `hls` format does not support GPU encoding). If no compatible GPU/hardware encoder is available—or if GPU capture/encoding fails—fall back cleanly to CPU/software encoding (omit `--gpu`, and pass `--no-browser-gpu` only if browser GPU capture fails) and note the fallback in your final summary.
