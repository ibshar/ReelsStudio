---
trigger: always_on
description: Default ReelsStudio visual, transition, animation, typography, and sound design style sheet for every reel, supporting multiple distinct visual archetypes. Before creating a new video, always ask the user which style sheet to use (this file is the default).
---

# ReelsStudio Master Style Sheet (Vertical 9:16 Reels — DEFAULT)

> **Style Selection Rule (MANDATORY)**: This file (`reel-style.md`) is the **default** workspace style sheet. Whenever the user asks to create a new video (unless they already explicitly named a style in their prompt), **ask the user which style to use first** — listing `reel-style.md` **(default)** and `reel-style-teded.md` (and any other `reel-style-*.md` files in `.agents/rules/`). If the user chooses `reel-style-teded.md`, read and follow `.agents/rules/reel-style-teded.md` for visual identity, typography, transitions, animation cadence, pacing, and sound design instead of this sheet.

Every reel built with this default style MUST follow this unified style sheet. Target master output is **1080×1920 @ 30fps** (9:16 portrait), deterministic GSAP timelines, and **-14.2 LUFS** mastered stereo audio.

**Anti-Cookie-Cutter Rule (MANDATORY)**: Do NOT default every video to the same deep-navy cosmic starfield + cyan wireframe + perspective horizon grid + rounded karaoke pill template. Choose a visual archetype, color palette, background treatment, layout structure, and caption style tailored to the topic—and actively vary them across reels so each video feels bespoke.

---

## 1. Visual Archetypes & Color Palettes

Pick **one cohesive archetype** per reel based on topic and tone (or adapt tokens cleanly for the subject):

### Archetype A: Editorial Cinema / Documentary (Recommended for career, psychology, business, culture, essays)
- **Visual Signature**: Full-bleed 9:16 bespoke AI-generated photography/key-art (`image-generator` / Nano Banana) or `Raw Footage/` with slow Ken Burns drift (`scale: 1.0 → 1.08`), warm dark top/bottom gradient scrims, minimal documentary hairline rules, subtle warm dust motes (no neon HUD grids or starfields), numbered pill chapter mastheads, and **Condensed Punch** uppercase `Oswald` captions.
- **Palette Tokens**:
  ```css
  :root {
    --bg-obsidian: #0b0e0d;
    --bg-surface: rgba(11, 14, 13, 0.88);
    --ink-ivory: #f5f0e6;
    --ink-muted: rgba(245, 240, 230, 0.56);
    --accent-gold: #e8b84b;
    --accent-emerald: #34d399;
    --accent-coral: #fb7185;
  }
  ```

### Archetype B: Cosmic / Tech Data Explainer (For AI, physics, space, simulation topics — `Style Reference/Sample1,3,4`)
- **Visual Signature**: Deep cosmic void `#060712` with faint radial spotlight, drifting starfield/bokeh particles, side telemetry ruler rails, lower perspective horizon grid, glowing vector geometry, and **Karaoke Pill** captions.
- **Palette Tokens**:
  ```css
  :root {
    --bg-cosmic: #060712;
    --bg-cosmic-edge: #0c101d;
    --bg-spotlight: rgba(61, 84, 150, 0.18);
    --bg-pill: rgba(6, 7, 18, 0.88);
    --ink-primary: #ffffff;
    --ink-muted: #a1a3a8;
    --accent-amber: #ffbd40;
    --accent-cyan: #8fc4ee;
    --accent-violet: #b59bff;
    --accent-coral: #f26b8a;
  }
  ```

### Archetype C: Minimalist Editorial / Kinetic Data (For finance, paradoxes, productivity)
- **Visual Signature**: Clean matte charcoal, warm slate, or deep espresso surfaces with subtle film grain, large editorial charts/split comparisons, bold geometric typography, and high-contrast lower-third or condensed captions—zero HUD clutter or glowing sci-fi rings.

### Archetype D: Letterboxed Hook-Title Explainer (Mode B — `Sample 2`, for 16:9 physics/diagrams)
- **Top Black Bar (`Y: 0–540px`)**: Pure `#000000` with persistent 2–3 line centered hook title at `Y: 220px–470px` (`48–56px`).
- **16:9 Visual Viewport (`Y: 540px–1148px`, `1080×608px`)**: Crisp edge-to-edge 16:9 animated diagrams or generated scenes.
- **Bottom Black Bar (`Y: 1148px–1920px`)**: Progressive word-by-word karaoke captions at `Y: 1280px–1360px` (`46–52px`, active word `#fed501`).

---

## 2. Bespoke Image Generation & Scrim Rules (Nano Banana / `image-generator`)

When using `image-generator` (Nano Banana) for bespoke scene visuals:
1. **Prompt for Portrait Composition & Safe Contrast**:
   - Request vertical `9:16` (`1080×1920`) editorial photography or illustration with **NO text, NO words, NO logos, NO watermarks**.
   - Request **deep dark negative space** in the top `20%` and bottom `25%` so mastheads and captions maintain `>= WCAG AA` contrast cleanly.
2. **Copy Assets Into the Isolated Reel Folder**:
   - `image-generator` saves `.jpg` files to the conversation artifact directory. Copy them into `reels/<reel-slug>/assets/media/` and reference them relative to `index.html` (`src="assets/media/<file>.jpg"`).
3. **Scrim & Layering Contract (Critical for `hyperframes check`)**:
   - Place the dark gradient `.photo-tint` scrim **inside each scene's `.photo-wrap` behind the scene's `<svg>` UI overlay**—NEVER in a higher `backdrop-layer` above scene text (which causes `text_occluded` and `first_frame_empty`).
   - Add `data-layout-allow-overflow="true"` to `.photo-wrap` containers whose `<img>` uses Ken Burns `scale()` zoom so `hyperframes check` does not emit `container_overflow` notices.
4. **Quota Fallback**:
   - If `image-generator` hits a capacity/quota limit (`RESOURCE_EXHAUSTED` / HTTP 429) on some scenes, build matching atmospheric SVG/CSS scenes (warm bokeh, gradients, architectural silhouettes) using the exact same color palette. Give skyline/horizon silhouettes a solid ground base below the horizon so vertical gaps never stripe behind lower cards or captions.

---

## 3. Canvas Layout, Safe Zones & Structural Variety (1080×1920)

Maintain `90px` (`~8.3%`) horizontal safe margins (`max-width: 900px` centered) and keep critical UI clear of platform chrome (`Y < 160px` and `Y > 1680px`).

- **Full-Height Vertical Balance (Mandatory)**: Utilize the `1080×1920` frame across layered vertical bands without clustering everything in one half:
  - **Top Chapter / Masthead Zone (`Y: 175px–350px`, `data-layout-allow-safe-zone="true"`)**: Either a numbered pill badge + crisp headline (Editorial Cinema) or bold condensed stat badge + accent bar.
  - **Mid Visual Stage (`Y: 375px–1370px`)**: **Vary composition layouts across scenes** rather than repeating the same "top bar + center circle + 3 cards + bottom box" on every act:
    - *Photo-Forward Stagger*: Let center photography breathe (`Y: 460–900px`) with 2–3 staggered floating callout chips + lower ticker strip.
    - *Stacked Diagnostic Rows*: Top comparison pill + 3 full-width horizontal frosted-glass friction/advantage rows (`Y: 810–1360px`).
    - *Editorial Chart Hero*: Allocation split bar + large `460px`-tall compounding chart card + 3 compact output cards below.
    - *Horizon Trajectory + Dual Action Cards*: Rising skyline/horizon focal vector + 2 side-by-side action cards + full-width readiness bar.
  - **Caption Zone (`Y: 1455px–1625px`, `data-layout-allow-safe-zone="true"`)**: `1–4` words per beat, centered horizontally. Pick **one** caption treatment per reel:
    1. **Condensed Punch**: `"Oswald"`, `58–64px`, uppercase, tight leading (`1.06`), `#f5f0e6` / `#ffffff` with key words in `--accent-gold` / `--accent-amber` and crisp dark drop shadow (`0 6px 22px rgba(0,0,0,0.96)`).
    2. **Karaoke Pill**: `"Inter"`, `40–46px`, `font-weight: 700`, sentence case inside dark frosted pill (`border-radius: 12px`, `padding: 12px 26px`); spoken words `#ffffff`, upcoming words `#a1a3a8`.
  - **Bottom Margin / Progress (`Y: 1680px–1920px`, `data-layout-ignore="true"`)**: Subtle global progress rule (`Y: 1715–1725px`), hairline chrome or horizon depth, clear of platform UI.

---

## 4. Transition Grammar (GSAP & Cut Rules)

Match transition type to narrative beat; never use slow cheesy wipes or unmotivated 1s crossfades.

| Transition | Duration | When to Use | Implementation Spec |
| :--- | :--- | :--- | :--- |
| **T1: 1-Frame Exposure Flash** | `0.033s–0.12s` | Major reveals, stat punches, hard shifts | Overlay `#f5f0e6` / `#ffffff` flashes `opacity: 0 → 0.22–0.26` in `1–2` frames (`0.04s`) right at the cut, decaying to `0` over `0.11s` (`power2.out`). |
| **T2: Bloom Zoom Cross-Dissolve** | `0.30s–0.45s` | Tone shifts & payoff reveals | Radial warm/white bloom rises `0 → 0.44` over `0.18s–0.20s` pre-cut and fades `0.44 → 0` over `0.34s–0.36s` (`power3.out`). |
| **T3: Hard Beat Cut** | `0s` (1 frame) | Rapid explainers & montage cuts | Zero-overlap cut locked strictly to a phrase pause or audio transient. |
| **T4: Continuous Drift / Ken Burns** | Continuous (`4s–30s+`) | Photographic & atmospheric scenes | Keep camera drifting (`scale: 1.0 → 1.08`, gentle `x`/`y` pan, `ease: "none"`) so frames are never static. |
| **T5: Beat-Locked Speed Montage** | `0.45s–0.55s` / shot | High-energy conceptual acceleration | Rapid `0.50s` cuts with symmetrical punch-in (`scale: 1.04`) on each hit. |

---

## 5. Animation & Motion Rules

1. **Zero Dead Frames**: Never hold a completely static frame longer than `0.40s`. Photos, dust motes, bokeh, charts, or hero vectors must keep subtle continuous motion.
2. **Vector & Chart Reveals**: Draw paths/curves with `stroke-dashoffset` over `0.35s–4.5s`, and animate horizontal bars with `scaleX` (`transformOrigin: "left center"`).
3. **Top Badge Pop**: Enter with `opacity: 0 → 1` and `y: 12 → 0` (or `scale: 0.88 → 1.0`) in `0.18s–0.22s`; exit in `0.12s–0.14s`. Keep the final act's badge visible through the outro tail.
4. **Caption Transitions**:
   - Phrase swap: `0.09s–0.14s` entrance (`opacity: 0 → 1`, `y: 10px → 0`, `power2.out`), locked to Whisper word timestamps (corrected against the exact spoken script so Whisper homophone mishearings never appear on screen).
   - Word highlight flip: Instant (`0s`) color change at exact word `start` time.
5. **Outro Stamp / Brand Pill**: In the final `2.0s–3.0s`, fade in a minimal channel/takeaway stamp matching the reel's palette (`border-radius: 12px` or `999px`) over `0.25s`.
6. **SVG, Typography & Contrast Guards**:
   - **SVG `transform` Wrapper Rule**: Never animate `x`, `y`, or `scale` on an SVG `<g>` that has an inline `transform="translate(...)"` attribute — GSAP overwrites it with `translate(0,0)`. Wrap with an outer `<g transform="translate(x, y)">` and animate an inner `<g id="...">`.
   - **Readable Type & Deterministic Fonts**: Keep all readable text `>= 28px`, prevent left/right header strings inside cards from colliding, keep rotated SVG rings separate from horizontal labels, and use HyperFrames-mapped font families (`"Oswald"`, `"League Gothic"`, `"Inter"`, `"Montserrat"`, `"Roboto"`) instead of unmapped OS fonts like `Impact`.

---

## 6. Sound Design & Audio Mix Specification

Every reel MUST layer three distinct audio stems and hit the master loudness target:

### Master Loudness Target
- **Integrated Loudness**: **`-14.2 LUFS`** (acceptable window: `-14.0` to `-14.5 LUFS`)
- **True Peak Ceiling**: **`-0.5 dBFS`** (never exceed `-0.3 dBFS`)
- **Loudness Range (LRA)**: **`2.0–3.5 LU`** (tight compression/limiting for mobile playback)

### 3-Layer Stem Rules
1. **Voiceover (Hero Stem)**:
   - **Active Median Level**: `-16.5` to `-17.5 dBFS` (clean `85 Hz` high-pass, crisp `2–4 kHz` presence).
   - **Delivery Pacing**: `185–230 WPM` for energetic explainers; `145–160 WPM` for poetic/cinematic hooks.
   - **Pause Discipline**: Keep inter-phrase gaps tight at **`0.30s–0.45s`**; eliminate dead air `> 0.55s` unless paired with an intentional riser/transition.
2. **Music Bed (BGM Stem)**:
   - **Timbre & Groove**: Dark ambient electronic, warm analog synth pad, or subtle pulsing arpeggio at **`60–84 BPM`**. Keep spectral weight in **`120–500 Hz` (`65–85%`)** and **`20–120 Hz` (`15–30%`)** so **`500 Hz–4 kHz`** stays uncluttered for voice.
   - **Level & Ducking**: Sit **`-10 dB` to `-17 dB` below voiceover** (`-26` to `-34 dBFS` in pauses), ducked cleanly during speech (`attack ~40ms`, `release ~250ms`), with `0.45s` fade-in and `1.5s–2.0s` outro fade-out.
3. **Micro-SFX Punctuation Layer**:
   - **Opening Scroll-Stop Hit (`t = 0.0s–0.55s`)**: Mandatory sub-bass thump + crisp air whoosh within the first `0.5s` of every reel.
   - **Sub-Bass Thump / Impact (`20–140 Hz`, `150–300ms` decay)**: Place on `T1` flash cuts, `T3` hard cuts, and major reveals.
   - **Airy Whoosh / Riser (`400 Hz → 8 kHz` swept noise, `200–400ms`)**: Anticipate `T2` bloom dissolves (`-0.15s` pre-cut) and scene transitions.
   - **UI Tick / Chime (`1–4 kHz`, `<50ms`–`280ms`, `-18` to `-22 dBFS`)**: Tactile punctuation for card pops, badge changes, and key insights.

---

## 7. Per-Reel Isolation & HyperFrames Execution Checklist

- **Dedicated Reel Folder**: Create an isolated folder `reels/<reel-slug>/` for every new video prompt (`index.html`, `compositions/`, `assets/`, `meta.json`, `hyperframes.json`, and any reel-specific `scripts/`). Reuse shared workspace tools (`.venv/`, `node_modules/`, `scripts/audio_pipeline.py`, `Style Reference/`, `Raw Footage/`, `assets/shared/`) without modifying or overwriting other reels.
- **Composition**: Build at `1080×1920` (`data-width="1080" data-height="1920"`) with GSAP `window.__timelines` and deterministic timing driven by `reels/<reel-slug>/assets/captions/transcript.json`.
- **Audio Pipeline**: Generate and normalize raw voiceover via `.venv/bin/python scripts/audio_pipeline.py tts --out reels/<reel-slug>/assets/voice/narration.wav --transcript-out reels/<reel-slug>/assets/captions/transcript.json` (run `tts --skip-transcribe` with network access if needed, then `transcribe` locally), mix BGM + SFX + VO inside `reels/<reel-slug>/assets/audio/`, and verify final render with `ffmpeg -af ebur128=peak=true` to confirm `-14.0` to `-14.5 LUFS` and `<= -0.3 dBFS` true peak.
- **Verify & Render Without Overwriting**:
  - Run `HYPERFRAMES_CHROME_SANDBOX=0 npx hyperframes check reels/<reel-slug>` and inspect `HYPERFRAMES_CHROME_SANDBOX=0 npx hyperframes snapshot reels/<reel-slug> --at ...` frames across every scene before rendering.
  - Check `Export/` before rendering and pick a unique descriptive filename `Export/<ReelName>.mp4` (if `<ReelName>.mp4` exists, suffix `_v2`, `_v3`, or `_YYYYMMDD-HHMMSS` — never overwrite an existing video or render to generic `Export/output.mp4`).
  - Render via `HYPERFRAMES_CHROME_SANDBOX=0 npx hyperframes render reels/<reel-slug> -o Export/<ReelName>.mp4`.
