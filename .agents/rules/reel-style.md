
# ReelsStudio Master Style Sheet (Vertical 9:16 Reels — DEFAULT)

> **Style Selection Rule (MANDATORY)**: This file (`reel-style.md`) is the **default** workspace style sheet, distilled directly from the four reference videos in `Style Reference/` (`Sample1.mp4`, `Sample2.mp4`, `Sample3.mp4`, and `Sample4.mp4`). Whenever the user asks to create a new video (unless they already explicitly named a style in their prompt), **ask the user which style to use first** — listing `reel-style.md` **(default)** and `reel-style-teded.md` (and any other `reel-style-*.md` files in `.agents/rules/`). If the user chooses `reel-style-teded.md`, read and follow `.agents/rules/reel-style-teded.md` instead of this sheet.

Every reel built with this default style MUST target **1080×1920 @ 30fps** (9:16 portrait), deterministic GSAP timelines, and **`-14.2 LUFS`** mastered stereo audio (reference samples span **`-14.1` to `-14.4 LUFS`**).

**Anti-Cookie-Cutter Rule (MANDATORY)**: Do NOT force every video into a single visual template. Match one of the reference archetypes below to the video's subject and tone—and actively vary layout geometry, caption treatment, color tokens, and transition mechanics across scenes so every reel feels bespoke.

---

## 1. Reference Sample Baseline Metrics (Empirical Telemetry)

Measured directly from `Style Reference/Sample1.mp4`–`Sample4.mp4` (all `720×1280`, H.264, `30fps`, `yuv420p`, stereo AAC; scaled up `1.5×` to master **`1080×1920`**):

| Reference | Format / Genre | Duration | Avg Beat / Cut | Static Frames | Median Luma | Integrated Loudness | LRA | True Peak | Est. WPM |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Sample1.mp4`** | Flat Vector UI / CLI Tech Explainer | `28.5s` | `5.68s` (4 hard cuts) | `19.6%` | `26.7` (dark indigo) | `-14.2 LUFS` | `2.1 LU` | `-3.6 dBFS` | `~162` |
| **`Sample2.mp4`** | Full-Bleed Illustrated Narrative Fable | `178.7s` | `3.97s` (44 cuts) | `1.7%` | `97.7` (warm daylight) | `-14.4 LUFS` | `7.8 LU` | `-0.5 dBFS` | `~129` |
| **`Sample3.mp4`** | Cosmic 2.5D HUD Tech/AI Explainer | `95.3s` | `8.65s` (10 macro shifts) | `5.3%` | `14.7` (deep void) | `-14.2 LUFS` | `1.7 LU` | `-2.1 dBFS` | `~173` |
| **`Sample4.mp4`** | Letterboxed 1:1 Comic Science Explainer | `76.1s` | `2.81s` (26 panel cuts) | `78.8%` | `47.0` (`#000` bars) | `-14.1 LUFS` | `1.3 LU` | `-3.0 dBFS` | `~170` |

> Note: `Sample4.mp4` keeps static comic panels between brisk cuts (`78.8%` static). For ReelsStudio HyperFrames renders, keep either subtle camera drift (`scale: 1.0 → 1.05`) or fast panel cadence (`≤ 2.8s`) so storytelling always feels alive.

---

## 2. Visual Archetypes & Extracted Color Palettes

Pick **one cohesive archetype** per reel based on topic and tone:

### Archetype A: Cosmic 2.5D HUD Tech Explainer *(from `Sample3.mp4` — Best for AI, hardware, software architecture, systems)*
- **Visual Signature**:
  - Deep void background with subtle **warm amber-rust planetary nebula bokeh** centered in mid-frame and faint blue-slate dust wisps.
  - Persistent **subtle orthogonal coordinate grid** + left/right **vertical telemetry tick rulers** (`10, 15, 20, 25, 30, 35, 40`) in muted slate.
  - Delicate **curved orbital degree arcs** with perpendicular ticks, floating angle labels (`27.0°`, `47.9°`, `67.1°`), and tiny glowing violet endpoint dots.
  - **2.5D isometric hardware & glassmorphic UI mockups** (laptop on circular plinth, conveyor belt, exploded RAM internals, terminal cards, phone hub) connected by **glowing violet node beams** with traveling pulse dots.
  - **Floating rounded dark pill callout tags** with a colored indicator dot (`•`) and crisp `1px` diagonal hairline leader lines pointing at specific visual components (e.g. `• AI agent server`, `• 1 empty slot`, `• Windows · wiped`).
  - **Rejection overlays**: Bold diagonal red strike-through slash + muted red label (`reboot #3 this week`, `no bot`) over obsolete options.
  - **Top-stage editorial captions** with a **vector-editor selection bounding box** (border + translucent fill + square corner resize handles) framing the key spoken phrase, paired with a compact inline emoji/icon.
- **Palette Tokens**:
  ```css
  :root {
    --bg-void: #03080d;
    --bg-void-alt: #080d12;
    --nebula-warm: #534238;
    --nebula-mist: #284868;
    --grid-line: rgba(255, 255, 255, 0.05);
    --telemetry-ink: #504f54;
    --surface-card: rgba(14, 16, 24, 0.88);
    --pill-bg: rgba(69, 52, 45, 0.72);
    --ink-primary: #ffffff;
    --ink-muted: rgba(255, 255, 255, 0.48);
    --accent-violet: #9150c2;       /* selection box border & key ring */
    --accent-violet-fill: rgba(52, 30, 77, 0.72); /* selection box fill */
    --accent-beam: #9753bf;         /* glowing data lines / nodes */
    --accent-beam-hi: #b858d8;      /* bright pulse highlight */
    --accent-green: #34d399;        /* online status dot / active toggle */
    --accent-danger: #ef4444;       /* strike-through rejection slash */
  }
  ```

### Archetype B: Flat Vector UI / CLI Explainer *(from `Sample1.mp4` — Best for dev tools, commands, apps, quick product demos)*
- **Visual Signature**:
  - Matte **deep indigo canvas** (`#13142b`) sprinkled with tiny subtle drifting star/speck dots — zero heavy HUD grids or noisy textures.
  - Rounded flat-vector hero illustrations (clean geometric shapes, smiling mascot characters, dotted transfer arcs, floating pill badges for codes/tokens).
  - **Mockup windows**: Rounded macOS-style dark terminal windows (3 window-control dots in header bar, crisp `$ ` prompt, green/yellow/white syntax colors, animated typing cursor) and minimal browser download bar mockups.
  - **Interactive pill CTA finale**: Periwinkle rounded pill (`Follow`) morphing cleanly into a mint-green checkmark pill (`✓`).
  - **Bottom centered 2-line punch captions** with crisp white primary words and **hot pink/magenta** keyword highlights.
- **Palette Tokens**:
  ```css
  :root {
    --bg-indigo: #13142b;
    --bg-indigo-deep: #0f0d21;
    --chrome-bar: #2b2d48;
    --ink-primary: #ffffff;
    --ink-muted: #94a3b8;
    --accent-pink: #eb4d8b;         /* signature caption keyword highlight */
    --accent-periwinkle: #878cfd;   /* Follow CTA pill */
    --accent-mint: #4bc189;         /* success / checkmark / continents */
    --accent-globe: #474db1;        /* primary vector hero fill */
    --accent-amber: #fbbf24;        /* code / token / file badges */
  }
  ```

### Archetype C: Letterboxed 1:1 Comic-Strip Science Explainer *(from `Sample4.mp4` — Best for physics, mental models, bite-sized science)*
- **Visual Signature (Exact `1080×1920` Geometry)**:
  - **Pure black `#000000` top bar (`Y: 0–420px`)** with persistent centered 2-word uppercase hook title at **`Y: 339–378px`**: primary word `#ffffff`, accent word `#fa7307` (vibrant orange).
  - **Centered 1:1 Square Visual Panel (`1080×1078px`, `Y: 420–1498px`)**: Bold black-inked cel-shaded comic illustrations (`image-generator` with consistent character design, expressive poses, warm golden/wood tones contrasted with cool cyan/blue physics accents, comic motion lines, arrows, diagram callouts).
  - **Pure black `#000000` bottom bar (`Y: 1498–1920px`)**: Clean negative space (optional subtle progress bar at `Y: 1715px` clear of IG chrome).
  - **Single-word progressive captions** centered right over the panel (`Y: ~50%`), crisp bold white sans-serif with heavy black outline/stroke (`paint-order: stroke fill`, `stroke: #000000`).
- **Palette Tokens**:
  ```css
  :root {
    --bar-black: #000000;
    --ink-primary: #ffffff;
    --title-orange: #fa7307;        /* persistent top title accent */
    --comic-amber: #f8a858;
    --comic-gold: #f8b878;
    --comic-umber: #684838;
    --comic-cyan: #60a5fa;          /* physics / cold / contrast particles */
    --comic-outline: #0b0b0c;
  }
  ```

### Archetype D: Full-Bleed Illustrated Narrative Fable *(from `Sample2.mp4` — Best for stories, life lessons, allegories, moral twists)*
- **Visual Signature**:
  - Full-bleed `9:16` warm cel-shaded cartoon/illustrated storytelling frames with **strong character consistency** across shots.
  - **Tonal Act Color Arc**: Warm sunlit golden-hour palette (`#e8a878`, `#e89858`, `#884828`) for the dream/prosperity act → cool desaturated hospital/storm hues (`#283838`, `#312618`) for the emotional twist and finale.
  - Subtle continuous character/camera motion (`scale: 1.0 → 1.06`, pan drift) so nearly zero frames sit completely static (`1.7%`).
  - Minimal bottom-centered sentence-case captions (`1` short line of `3–6` words, crisp white fill with thick black outline/drop shadow — no pill, no box).
- **Palette Tokens**:
  ```css
  :root {
    --bg-warm-dark: #312618;
    --act1-gold: #e8a878;
    --act1-amber: #e89858;
    --act1-sienna: #884828;
    --act2-slate: #283838;
    --ink-primary: #ffffff;
    --caption-stroke: #0a0a0a;
  }
  ```

### Archetype E: Editorial Cinema / Photo Documentary *(Optional versatility archetype for career, psychology, business, essays using `image-generator` or `Raw Footage/`)*
- **Visual Signature**: Full-bleed `9:16` editorial photography with slow Ken Burns drift (`scale: 1.0 → 1.08`), warm dark top/bottom gradient scrims, minimal documentary hairline rules, subtle dust motes, numbered pill chapter mastheads, and **Condensed Punch** uppercase `"Oswald"` captions (`#f5f0e6` ivory + `#e8b84b` gold accent, `#0b0e0d` obsidian base, `#34d399` emerald, `#fb7185` coral).

---

## 3. Signature Effects, UI Components & Motion Grammar

Extracted directly from `Sample1`–`Sample4` to recreate their crisp, high-retention polish inside HyperFrames:

1. **Vector Selection-Box Caption Highlight (`Sample3` signature)**:
   - Wrap the emphasized word/phrase in a `<span>` styled with `border: 2px solid #9150c2`, `background: rgba(52, 30, 77, 0.72)`, `padding: 2px 10px`, plus 4 tiny `6px×6px` solid square corner handles (`#c084fc`) or top-left indicator dot.
   - Animate handle/box appearance instantaneously (`0.06s–0.10s`, `power2.out`) on the active word timestamp while keeping upcoming words dimmed (`opacity: 0.42–0.55`).
2. **Telemetry Grid, Ruler Rails & Orbital Degree Arcs (`Sample3` background layer)**:
   - Faint full-bleed `1px` orthogonal grid (`opacity: 0.04–0.07`).
   - Left/right edge ruler strips (`X: 0–48px` and `1032–1080px`) with short horizontal ticks and numbered monospace markers (`10, 15, 20, 25, 30, 35, 40`) in `#504f54` (`data-layout-ignore="true"`).
   - 1–2 subtle diagonal/curved SVG degree arcs with perpendicular ticks, small angle readouts (`27.0°`, `47.9°`), and glowing `#9150c2` dots that slowly drift (`rotation` or `stroke-dashoffset`).
3. **Callout Pills + Hairline Leader Lines (`Sample3`)**:
   - Rounded pill (`border-radius: 999px`, `padding: 10px 20px`, frosted dark fill, `1px` subtle border) with a `10px` colored status dot (`•`).
   - Connect to the target hardware/diagram area with a crisp `1px` hairline SVG `<line>` drawn via `stroke-dashoffset` (`0.18s–0.28s`).
4. **Glowing Hub-and-Spoke Data Beams (`Sample3`)**:
   - Outer soft-glow SVG path (`stroke: #9753bf`, `stroke-width: 8`, `opacity: 0.28`) layered under a crisp core path (`stroke: #e9d5ff`, `stroke-width: 2`), with small circular pulse dots traveling continuously along the path.
5. **Glassmorphic Telemetry Footer Cards & Gauges (`Sample3`)**:
   - Low-profile dark translucent cards (`border: 1px solid rgba(255,255,255,0.12)`, `border-radius: 16px`) showing live ticking readouts (`UPTIME 31d 04:12:19`, `06:00` clock, radial speedometer gauge with rotating needle, or toggle switch sliding cleanly on beat).
6. **Animated Terminal & Browser Mockups (`Sample1` & `Sample3`)**:
   - Rounded dark window (`border-radius: 16–20px`) with subtle header bar (`#2b2d48`) and 3 macOS dots (`#ff5f57`, `#febc2e`, `#28c840` or muted slate).
   - Type commands deterministically character-by-character using a `stepped` GSAP reveal, with a blinking solid block cursor (`#ffffff` / `#eb4d8b`).
   - Float extracted tokens/random words upward as amber pill chips (`border-radius: 999px`) on reveal.
7. **Motion-Blur Tag Swaps & Strike-Through Rejections (`Sample3`)**:
   - When swapping a callout pill's label, slide horizontally with brief subtle opacity dip (`0.14s`) or crisp crossfade.
   - To dismiss a bad alternative, draw a crisp diagonal red slash (`stroke: #ef4444`, `stroke-width: 6`) via `stroke-dashoffset` over `0.18s` while dimming the underlying card (`opacity: 0.35`).
8. **Pill CTA Morph (`Sample1` outro)**:
   - Rounded `Follow` pill (`#878cfd`) morphs cleanly on click/chime beat into `#4bc189` checkmark badge (`✓`). Pair with our workspace Outro CTA rule (like, share, and subscribe/follow).

---

## 4. Canvas Layout, Safe Zones & Caption Placement (1080×1920)

Maintain `90px` (`~8.3%`) horizontal safe margins (`max-width: 900px` centered) and keep critical UI clear of platform chrome (`Y < 160px` and `Y > 1680px`).

### Caption Archetype Matrix (Pick ONE per reel — matches reference video!)

| Caption Style | Best Archetype | Vertical Zone (`1080×1920`) | Words / Beat | Typography & Treatment |
| :--- | :--- | :---: | :---: | :--- |
| **A. Selection-Box Top** *(Sample 3)* | Cosmic 2.5D HUD Tech | **`Y: 180–340px`** *(top stage!)* | `3–6` words | `"Inter"` `52–60px` bold, sentence case; context words muted (`#ffffff` at `0.55`), active key phrase inside `#9150c2` selection box with corner handles + inline emoji. |
| **B. Pink-Accent Bottom** *(Sample 1)* | Flat Vector UI / CLI | **`Y: 1460–1640px`** | `2–4` words (1–2 lines) | `"Inter"` / `"Montserrat"` `58–66px` extrabold, white `#ffffff` with hot pink `#eb4d8b` keyword accent and crisp soft drop shadow (`0 6px 20px rgba(0,0,0,0.85)`). |
| **C. Single-Word Center** *(Sample 4)* | Letterboxed 1:1 Comic | **`Y: 930–990px`** *(center of panel)* | `1` word | `"Inter"` / `"Montserrat"` `54–62px` extrabold, `#ffffff` fill with heavy black outline (`paint-order: stroke fill`, `8px #000`). |
| **D. Clean Story Bottom** *(Sample 2)* | Illustrated Narrative Fable | **`Y: 1460–1620px`** | `3–6` words (1–2 lines) | `"Inter"` `46–52px` bold, sentence case, `#ffffff` with dark stroke/shadow, no pill background. |
| **E. Condensed Punch** *(Editorial)* | Photo Documentary | **`Y: 1455–1625px`** | `1–4` words | `"Oswald"` `58–64px` uppercase, tight leading (`1.06`), `#f5f0e6` with `#e8b84b` accent word. |

### Mid Visual Stage (`Y: 360–1420px`) — Structural Variety
Never repeat the exact same card layout back-to-back. Cycle through varied compositions:
- **Hero Stage on Plinth**: Centered 2.5D hardware/device (`Y: 500–1180px`) + orbital cards + bottom uptime/telemetry strip.
- **Exploded Architecture / Stack**: Tilted device layers or vertical component blocks popping upward (`scaleY` / `y` stagger) + 1 leader-line callout pill.
- **Hub-and-Spoke Network**: Central phone/hub (`Y: 620–1240px`) + 4 corner node cards wired via glowing violet beams.
- **Slanted Timeline Rail**: Horizontal dotted timeline (`06:00`, `08:00`, `12:00`) with rising marker stems + stacked code/command log card below.
- **Terminal / Browser Focus**: Centered `900×520px` crisp code or download window (`Y: 660–1180px`) with animated typing & floating amber pill badges.
- **Comparison / Rejection Split**: Clean table/status card + bold diagonal red strike-through slash over rejected path.

---

## 5. Transition Grammar (Measured Curves from Samples)

Match transition type to narrative beat; never use slow linear crossfades or cheesy wipes.

| Transition | Measured Signature | Duration | When to Use | Implementation Spec |
| :--- | :--- | :---: | :--- | :--- |
| **T1: 1-Frame Hard Beat Cut** *(Sample 1 & 4)* | `diff: 0 → 26–35 → 0` in 1 frame | `0.033s` | CLI swaps, comic panel storytelling, crisp phrase cuts | Zero-overlap cut locked tightly to a phrase pause or audio transient. |
| **T2: 2–3 Frame Luma Bloom Whip** *(Sample 3)* | `luma: 26 → 34 → 48 → 29` | `0.08s–0.13s` | Major section jumps in Cosmic HUD explainers | Brief subtle radial/white bloom overlay (`opacity: 0 → 0.24 → 0`) peaking right across the cut (`power2.out`). |
| **T3: Smooth Eased Card/Camera Dolly** *(Sample 3)* | `diff` ramps `1 → 17 → 8` | `0.38s–0.58s` | Sliding between adjacent devices/cards in one continuous space | `x`/`y` + subtle `scale` push using `power3.inOut` so scenes feel connected on a single infinite canvas. |
| **T4: 3-Frame Pop-In Entrance** *(Sample 1 & 3)* | `diff: 17.6 → 9.1 → 4.1 → 0.4` | `0.10s–0.15s` | Callout pills, telemetry cards, badge reveals, strike overlays | `opacity: 0 → 1`, `scale: 0.90 → 1.0` (or `y: 16 → 0`), `power3.out`. |
| **T5: Continuous Camera Drift** *(Sample 2)* | `avg diff ~17`, `1.7%` static | Continuous | Illustrated fables & photo documentary scenes | Slow `scale: 1.0 → 1.07` + gentle `x`/`y` pan (`ease: "none"`), zero dead frames. |

---

## 6. Animation, SVG & Contrast Guards

1. **Zero Dead Frames (for dynamic archetypes)**: On Archetypes A, B, D, and E, never hold a completely static frame longer than `0.40s` — keep dust specks, glowing pulse dots, blinking cursors, needles, or slow camera drift running continuously. (On Archetype C comic panels, keep panel cuts `≤ 2.8s` or add subtle `scale: 1.0 → 1.04` drift.)
2. **Vector Path & Bar Reveals**: Draw leader lines, orbital arcs, beams, and red rejection slashes via `stroke-dashoffset` (`0.18s–0.45s`); animate progress/meters with `scaleX` (`transformOrigin: "left center"`).
3. **SVG `transform` Wrapper Rule**: Never animate `x`, `y`, or `scale` on an SVG `<g>` that already has `transform="translate(...)"` — GSAP overwrites it with `translate(0,0)`. Always wrap with an outer `<g transform="translate(x, y)">` and animate an inner `<g id="...">`.
4. **Typography & Readability Guards**:
   - Keep all readable text **`>= 28px`** on `1080×1920`.
   - Use HyperFrames-mapped font families (`"Inter"`, `"Oswald"`, `"League Gothic"`, `"Montserrat"`, `"Roboto"`) — never unmapped OS fonts like `Impact`.
   - Prevent left/right card header strings from colliding; keep rotating SVG rings separate from horizontal labels.
   - Caption highlight swaps are instant (`0s` flip) at exact Whisper word `start` timestamps (corrected against the exact spoken script so homophone mishearings never appear).
5. **Bespoke Image Generation & Scrim Rules (`image-generator` / Nano Banana)**:
   - Prompt for exact target aspect ratio (`9:16` for Archetypes D/E, `1:1` for Archetype C) with **NO text, NO words, NO logos, NO watermarks**.
   - For full-bleed `9:16` scenes, request deep dark negative space in the top `20%` and bottom `25%` so mastheads and captions maintain `>= WCAG AA` contrast.
   - Copy generated `.jpg` files into `reels/<reel-slug>/assets/media/` and reference relative to `index.html` (`src="assets/media/<file>.jpg"`).
   - Place dark gradient `.photo-tint` scrims **inside each scene's `.photo-wrap` behind the `<svg>` UI overlay** — never in a higher layer above scene text (avoids `text_occluded` / `first_frame_empty`).
   - Add `data-layout-allow-overflow="true"` to `.photo-wrap` containers using Ken Burns `scale()` zoom.
   - If `image-generator` hits quota (`RESOURCE_EXHAUSTED` / HTTP 429), match remaining scenes seamlessly with cohesive palette-aligned atmospheric SVG/CSS backdrops.

---

## 7. Sound Design & Audio Mix Specification (Empirical Profile)

Every reel MUST layer three distinct audio stems and hit the master loudness target verified across all four reference videos:

### Master Loudness Target
- **Integrated Loudness**: **`-14.2 LUFS`** (reference range: **`-14.1` to `-14.4 LUFS`**; acceptable window `-14.0` to `-14.5 LUFS`)
- **True Peak Ceiling**: **`-0.5 dBFS`** (samples sit between `-3.6` and `-0.5 dBFS`; never exceed `-0.3 dBFS`)
- **Loudness Range (LRA)**:
  - **Tech / Educational / Explainer (Archetypes A, B, C)**: **`1.3–2.2 LU`** (tight mobile-ready compression/limiting)
  - **Emotional Narrative Fable / Documentary (Archetypes D, E)**: **`4.0–7.8 LU`** (wider cinematic swell between quiet setup and climax)

### Empirical Spectral Energy Balance (Full Mix)
- `20–120 Hz` (sub/weight): **`2–10%`** (lean low end so phone speakers stay clean)
- `120–500 Hz` (body/warmth): **`58–72%`** (primary voice + warm pad foundation)
- `500 Hz–2 kHz` (articulation/mid): **`18–34%`** (higher `~34%` in dense tech explainers like `Sample3`)
- `2–4 kHz` (presence/clarity): **`2–6%`**
- `4–8 kHz` (air/crispness): **`1–4.5%`**

### 3-Layer Stem Rules
1. **Voiceover (Hero Stem)**:
   - **Active Median Level**: **`-17.3` to `-18.8 dBFS`** for explainers (`-20.9 dBFS` dynamic baseline for emotional fables), clean `85 Hz` high-pass, crisp `2–4 kHz` presence.
   - **Delivery Pacing**:
     - Fast tech / science explainers (Archetypes A, B, C): **`162–175 WPM`** (up to `195 WPM` for hype hooks).
     - Emotional storytelling fables (Archetype D): **`125–145 WPM`** with intentional dramatic beats.
   - **Pause Discipline**: Tight **`0.15s–0.30s`** gaps in explainers (`pct_silent < 7%`); `0.25s–0.55s` in dramatic fables.
2. **Music Bed (BGM Stem)**:
   - **Timbre**: Clean minimalist pulsing synth/arpeggio for Archetypes A & B; warm upbeat lo-fi/marimba pulse for Archetype C; emotional piano/strings swell for Archetype D.
   - **Pocket & Ducking**: Keep BGM energy primarily in `20–500 Hz` (`50–71%` in pause spectra) so voiceover mids stay unmasked; sit **`-10 dB` to `-17 dB` below voice**, sidechain-ducked during speech (`attack ~40ms`, `release ~250ms`), `0.45s` fade-in, `1.5s–2.0s` outro fade-out.
3. **Micro-SFX Punctuation Layer**:
   - **Opening Scroll-Stop Hit (`t = 0.0s–0.50s`)**: Subtle sub-bass thump + crisp air whoosh inside the first `0.5s`.
   - **Keyboard Ticks / Mechanical Clicks (`Sample1`, `Sample3`)**: Soft crisp typing bursts locked to terminal reveals.
   - **UI Pop / Chime (`1–4 kHz`, `40–220ms`, `-18` to `-22 dBFS`)**: On callout pill pops, token badges, toggle flips, and CTA `Follow → ✓` checkmark confirmation.
   - **Whip Whoosh (`400 Hz → 6 kHz`, `150–300ms`)**: Anticipate `T2` bloom whips and `T3` card dollies (`-0.12s` pre-cut).
   - **Low Rejection Thud / Buzz (`Sample3`)**: Subtle low hit synced with diagonal red strike-through overlays.

---

## 8. Per-Reel Isolation & HyperFrames Execution Checklist

- **Dedicated Reel Folder**: Create `reels/<reel-slug>/` for every new video (`index.html`, `compositions/`, `assets/`, `meta.json`, `hyperframes.json`, optional `scripts/`). Reuse shared workspace resources (`.venv/`, `node_modules/`, `scripts/audio_pipeline.py`, `Style Reference/`, `Raw Footage/`, `assets/shared/`).
- **Composition**: Build at `1080×1920` (`data-width="1080" data-height="1920"`) with paused root GSAP timeline registered on `window.__timelines` and deterministic timing driven by `reels/<reel-slug>/assets/captions/transcript.json`.
- **Audio Pipeline**: Generate raw voiceover via `.venv/bin/python scripts/audio_pipeline.py tts --out reels/<reel-slug>/assets/voice/narration.wav --transcript-out reels/<reel-slug>/assets/captions/transcript.json`, mix BGM + SFX + VO inside `reels/<reel-slug>/assets/audio/`, and verify final render with `ffmpeg -af ebur128=peak=true` (`-14.0` to `-14.5 LUFS`, true peak `<= -0.3 dBFS`).
- **Outro CTA**: Always include a clear **like, share, and subscribe/follow** call-to-action in the closing seconds (and naturally echo it in the closing VO line), and save a ready-to-copy-paste Instagram caption to `reels/<reel-slug>/caption.txt`.
- **Verify & Render Without Overwriting**:
  - Run `HYPERFRAMES_CHROME_SANDBOX=0 npx hyperframes check reels/<reel-slug>` and inspect `HYPERFRAMES_CHROME_SANDBOX=0 npx hyperframes snapshot reels/<reel-slug> --at ...` frames across every scene before rendering.
  - Check `Export/` for an existing file with the target name; increment/suffix (`_v2`, `_v3`, or timestamp) so previous exports are **never** overwritten.
  - Render via `HYPERFRAMES_CHROME_SANDBOX=0 npx hyperframes render reels/<reel-slug> -o Export/<ReelName>.mp4 --gpu --browser-gpu` (drop GPU flags if unavailable).
