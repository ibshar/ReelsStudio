---
trigger: always_on
description: Mandatory ReelsStudio visual, transition, animation, typography, and sound design style sheet for every reel, derived from Style Reference/Sample1-4.mp4.
---

# ReelsStudio Master Style Sheet (Vertical 9:16 Reels)

Every reel built in this workspace MUST follow this unified style sheet (synthesized from `Style Reference/Sample1.mp4`–`Sample4.mp4`). Target master output is **1080×1920 @ 30fps** (9:16 portrait), deterministic GSAP timelines, and **-14.2 LUFS** mastered stereo audio.

---

## 1. Visual Identity & Color Tokens

Use a deep cosmic void ground with bioluminescent neon/amber highlights so white typography and vector geometry pop on mobile OLED screens.

```css
:root {
  /* Backgrounds */
  --bg-void: #000000;            /* Pure black for letterboxed mode */
  --bg-cosmic: #060712;          /* Deep midnight navy-black for full-bleed canvas */
  --bg-cosmic-edge: #0c101d;     /* Outer vignette stop */
  --bg-spotlight: rgba(61, 84, 150, 0.18); /* Subtle radial center glow */
  --bg-pill: rgba(0, 0, 0, 0.68);          /* Translucent caption pill */

  /* Ink & Typography */
  --ink-primary: #ffffff;        /* Primary text & active spoken words */
  --ink-muted: #a1a3a8;          /* Upcoming/inactive words in karaoke pills */

  /* Bioluminescent Accents */
  --accent-amber: #ffbd40;       /* Primary keyword, number & badge highlight */
  --accent-gold: #fed501;        /* High-punch karaoke active word (letterbox mode) */
  --accent-cyan: #8fc4ee;        /* Primary vector stroke / particle / wave glow */
  --accent-violet: #b59bff;      /* Secondary 3D/wireframe edge accent */
  --accent-coral: #f26b8a;       /* Contrast field / energy accent */

  /* Fonts */
  --font-display: "Impact", "Anton", "Bebas Neue", "Oswald", sans-serif;
  --font-body: "Inter", "Plus Jakarta Sans", system-ui, sans-serif;
}
```

- **Ambient Background Layer**: Always include subtle starfield/particle dust (`1–3px` dots at `0.25–0.75` opacity) + faint radial center spotlight (`radial-gradient(circle at 50% 48%, var(--bg-spotlight), var(--bg-cosmic) 68%)`), drifting slowly so no frame is ever dead-flat.
- **Glow Treatment**: Vector lines (`2–3px` stroke) and key nodes use subtle outer glow (`drop-shadow(0 0 8px rgba(143, 196, 238, 0.55))` or SVG `<feGaussianBlur>`), never muddy heavy blurs.

---

## 2. Canvas Layout & Safe Zones (1080×1920)

Maintain `90px` (`~8.3%`) horizontal safe margins (`max-width: 900px` centered) and keep critical UI clear of platform chrome (`Y < 160px` and `Y > 1680px`). Choose one of two layout modes:

### Mode A: Full-Bleed Cosmic Explainer (Default — Samples 1, 3, 4)
- **Full-Height Vertical Balance (Mandatory)**: Never cluster content only in the upper half (`Y < 1200px`) and leave the lower half empty. Center hero visuals at `X = 540` and populate the entire `1080×1920` canvas across layered vertical bands:
  - **Top Callout / Badge Zone (`Y: 185px–350px`)**: Bold condensed chapter/dimension/stat badge (`58–68px` uppercase `--font-display` in `--accent-amber` + expanding accent bar, `data-layout-allow-safe-zone="true"`), `2px` dark outline / heavy shadow (`0 6px 20px rgba(0,0,0,0.85)`).
  - **Upper & Mid Hero Visual Stage (`Y: 390px–1190px`)**: Multi-layered centerpiece geometry (neural cores, probability trees, orbital astrolabes, oscilloscopes, compasses) plus timeline scrubbers and telemetry/comparison cards.
  - **Lower Prop Console (`Y: 1200px–1405px`)**: Supporting animated props (e.g., spectrum equalizers, daily habit sequence strips, rule-breaker trigger cards, milestone beacons, `data-layout-allow-safe-zone="true"` when needed).
  - **Caption Zone (`Y: 1455px–1610px`)**: `1–4` words per beat, centered horizontally (`data-layout-allow-safe-zone="true"`). Pick **one** caption treatment per reel:
    1. **Condensed Punch (Sample 4)**: `--font-display`, `58–68px`, uppercase, tight leading (`1.05`), `#ffffff` with key numbers/words in `--accent-amber` and crisp dark drop shadow (`0 4px 16px rgba(0,0,0,0.9)`).
    2. **Karaoke Pill (Sample 3)**: `--font-body`, `40–46px`, `font-weight: 700`, sentence case inside `--bg-pill` (`border-radius: 12px`, `padding: 10px 22px`); spoken words `--ink-primary`, upcoming words `--ink-muted`.
  - **Bottom Ambient Horizon (`Y: 1640px–1920px`, `data-layout-ignore="true"`)**: Perspective floor grid, subtle global timeline progress bar, full-height side telemetry ruler rails (`X = 58` / `1022`), and multi-depth parallax bokeh/starfield so the bottom frame has visual depth without obstructing platform chrome.

### Mode B: Letterboxed Hook-Title Explainer (Sample 2 — for 16:9 physics/diagrams)
- **Top Black Bar (`Y: 0–540px`)**: Pure `--bg-void` with a persistent 2–3 line centered hook title at `Y: 220px–470px` (`--font-display` or heavy sans, `48–56px`, `--ink-primary`).
- **16:9 Visual Viewport (`Y: 540px–1148px`, `1080×608px`)**: Crisp edge-to-edge 16:9 animated diagrams or 3D renders.
- **Bottom Black Bar (`Y: 1148px–1920px`)**: Progressive word-by-word karaoke captions at `Y: 1280px–1360px` (`46–52px`, spoken `--ink-primary`, newly spoken active word `--accent-gold`).

---

## 3. Transition Grammar (GSAP & Cut Rules)

Match transition type to narrative beat; never use slow cheesy wipes or unmotivated 1s crossfades.

| Transition | Duration | When to Use | Implementation Spec |
| :--- | :--- | :--- | :--- |
| **T1: 1-Frame Exposure Flash** | `0.033s–0.12s` | Major reveals, dimension jumps, stat punches | Overlay `#ffffff` flashes `opacity: 0 → 0.25` in `1–2` frames (`0.033s–0.067s`) right at the cut, decaying to `0` over `0.10s` (`power2.out`). |
| **T2: Bloom Zoom Cross-Dissolve** | `0.30s–0.45s` | B-roll / cosmic scene shifts | Outgoing scales `1.0 → 1.18` (`power2.in`) as radial white bloom rises `0 → 0.85`; incoming enters `scale: 1.08 → 1.0` (`power3.out`) as bloom fades `0.85 → 0`. |
| **T3: Hard Beat Cut** | `0s` (1 frame) | 16:9 explainer diagram switches & rapid montage | Zero-overlap cut locked strictly to a phrase pause or audio transient. |
| **T4: Continuous 3D Dolly / Morph** | Continuous (`4s–30s+`) | Single-take particle/vector explainers | Keep camera drifting (`scale: 1.0 → 1.12`, subtle pan/orbit, `ease: "none"` or `power1.inOut`) and morph shapes continuously instead of cutting. |
| **T5: Beat-Locked Speed Montage** | `0.45s–0.55s` / shot | High-energy conceptual acceleration | Rapid `0.50s` cuts with symmetrical mirror/radial pulse and `scale(1.04)` punch-in on each hit. |

---

## 4. Animation & Motion Rules

1. **Zero Dead Frames**: Never hold a completely static frame longer than `0.40s`. Backgrounds, stars, particles, or hero vectors must keep subtle continuous motion (`2–4px` float, gentle rotation, or wave phase).
2. **Vector & Diagram Reveals**: Draw neon paths with `stroke-dashoffset` over `0.25s–0.45s` (`power2.out`), and morph geometric complexity progressively (`0D dot → 1D line → 2D square → 3D cube → higher-D`) over `0.40s–0.60s` (`power3.inOut`).
3. **Top Badge Pop**: Enter with `opacity: 0 → 1` and `scale: 0.88 → 1.0` in `0.16s` (`back.out(1.4)` or `power3.out`); exit in `0.12s` (`power2.in`).
4. **Caption Transitions**:
   - Phrase swap: `0.10s–0.15s` crossfade (`opacity: 0 → 1`, `y: 6px → 0`, `power2.out`), locked to Whisper word timestamps.
   - Word highlight flip: Instant (`0s–0.05s`) color change (`--ink-muted → --ink-primary` or `--ink-primary → --accent-amber`) at exact word `start` time.
5. **Outro Brand Pill**: In the final `2.0s–3.0s`, fade in a minimal channel badge (`rgba(20, 22, 34, 0.85)`, `1px solid rgba(255,255,255,0.12)`, `border-radius: 999px`) over `0.25s`.
6. **Multi-Prop Density & SVG/GSAP Guards**:
   - Pair every primary visual centerpiece with supporting animated props (timeline scrubbers, equalizer bars, mini sparklines, severity/entropy meters, orbiting satellites, scatter particles, milestone cards) to avoid sparse or overly simple scenes.
   - **SVG `transform` Wrapper Rule**: Never animate `x`, `y`, or `scale` on an SVG `<g>` that has an inline `transform="translate(...)"` attribute — GSAP overwrites it with `translate(0,0)`. Wrap with an outer `<g transform="translate(x, y)">` and animate an inner `<g id="...">`.
   - **Readable Type & Deterministic Fonts**: Keep all readable text `>= 28px` (or mark purely decorative elements with `data-layout-ignore="true"`), keep rotated SVG rings separate from horizontal text labels, and use HyperFrames-mapped font families (`"Oswald"`, `"League Gothic"`, `"Inter"`, `"Montserrat"`, `"Roboto"`) instead of unmapped OS fonts like `Impact`.

---

## 5. Sound Design & Audio Mix Specification

Every reel MUST layer three distinct audio stems and hit the master loudness target:

### Master Loudness Target
- **Integrated Loudness**: **`-14.2 LUFS`** (acceptable window: `-14.0` to `-14.5 LUFS`)
- **True Peak Ceiling**: **`-0.5 dBFS`** (never exceed `-0.3 dBFS`)
- **Loudness Range (LRA)**: **`2.0–3.5 LU`** (tight compression/limiting for mobile playback)

### 3-Layer Stem Rules
1. **Voiceover (Hero Stem)**:
   - **Active Median Level**: `-16.5` to `-17.5 dBFS` (clean `85 Hz` high-pass, crisp `2–4 kHz` presence).
   - **Delivery Pacing**: `190–230 WPM` for energetic explainers; `145–160 WPM` for poetic/cinematic hooks.
   - **Pause Discipline**: Keep inter-phrase gaps tight at **`0.30s–0.42s`**; eliminate dead air `> 0.50s` unless paired with an intentional riser/drop.
2. **Music Bed (BGM Stem)**:
   - **Timbre & Groove**: Dark ambient electronic, warm analog synth pad, or subtle pulsing arpeggio at **`60–84 BPM`**. Keep spectral weight in **`120–500 Hz` (`65–85%`)** and **`20–120 Hz` (`15–30%`)** so **`500 Hz–4 kHz`** stays uncluttered for voice.
   - **Level & Ducking**: Sit **`-10 dB` to `-17 dB` below voiceover** (`-26` to `-34 dBFS` in pauses), ducked cleanly during speech (`attack ~40ms`, `release ~250ms`), with `0.5s` fade-in and `1.5s–2.0s` outro fade-out.
3. **Micro-SFX Punctuation Layer**:
   - **Opening Scroll-Stop Hit (`t = 0.0s–0.55s`)**: Mandatory sub-bass thump + crisp air whoosh within the first `0.5s` of every reel.
   - **Sub-Bass Thump / Impact (`20–140 Hz`, `150–300ms` decay)**: Place on `T1` flash cuts, `T3` hard cuts, and major dimensional/stat reveals.
   - **Airy Whoosh / Riser (`400 Hz → 8 kHz` swept noise, `200–400ms`)**: Anticipate `T2` bloom dissolves (`-0.15s` pre-cut) and fast camera dollies.
   - **UI Tick / Pop (`1–4 kHz`, `<50ms`, `-18` to `-22 dBFS`)**: Tactile punctuation for counter ticks, top badge pops, and keyword flashes.

---

## 6. Per-Reel Isolation & HyperFrames Execution Checklist

- **Dedicated Reel Folder**: Create an isolated folder `reels/<reel-slug>/` for every new video prompt (`index.html`, `compositions/`, `assets/`, `meta.json`, `hyperframes.json`, and any reel-specific `scripts/`). Reuse shared workspace tools (`.venv/`, `node_modules/`, `scripts/audio_pipeline.py`, `Style Reference/`, `Raw Footage/`, `assets/shared/`) without modifying or overwriting other reels.
- **Composition**: Build at `1080×1920` (`data-width="1080" data-height="1920"`) with GSAP `window.__timelines` and deterministic timing driven by `reels/<reel-slug>/assets/captions/transcript.json`.
- **Audio Pipeline**: Generate and normalize raw voiceover via `.venv/bin/python scripts/audio_pipeline.py tts --out reels/<reel-slug>/assets/voice/narration.wav --transcript-out reels/<reel-slug>/assets/captions/transcript.json`, mix BGM + SFX + VO inside `reels/<reel-slug>/assets/audio/`, and verify final render with `ffmpeg -af ebur128=peak=true` to confirm `-14.0` to `-14.5 LUFS` and `<= -0.3 dBFS` true peak.
- **Verify & Render Without Overwriting**:
  - Run `HYPERFRAMES_CHROME_SANDBOX=0 npx hyperframes check reels/<reel-slug>` and inspect `HYPERFRAMES_CHROME_SANDBOX=0 npx hyperframes snapshot reels/<reel-slug> --at ...` frames first.
  - Check `Export/` before rendering and pick a unique descriptive filename `Export/<ReelName>.mp4` (if `<ReelName>.mp4` exists, suffix `_v2`, `_v3`, or `_YYYYMMDD-HHMMSS` — never overwrite an existing video or render to generic `Export/output.mp4`).
  - Render via `HYPERFRAMES_CHROME_SANDBOX=0 npx hyperframes render reels/<reel-slug> -o Export/<ReelName>.mp4`.
