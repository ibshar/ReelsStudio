---
trigger: model_decision
description: Optional TED-Ed-inspired animated storytelling explainer style sheet (hand-inked foreground characters, lineless painterly backgrounds, act-based tonal palettes, playful kinetic display lettering, hard/match-cut transitions, modular acoustic score, and diegetic foley), extracted from Style Reference/TedEd_Sample_1.mp4 and TedEd_Sample_2.mp4. Apply only when the user selects this style.
---

# ReelsStudio Style Sheet: TED-Ed Animated Explainer (`reel-style-teded.md`)

> **Selection Status**: **Optional style** (default workspace style is [reel-style.md](file:///home/summaiya/Programs/repo/ReelsStudio/.agents/rules/reel-style.md)). Apply this sheet when the user chooses **`reel-style-teded.md`** (or "TED-Ed style"). All ReelsStudio isolation, safe `Export/` naming, and HyperFrames technical contract rules still apply.

Extracted quantitatively and visually from `Style Reference/TedEd_Sample_1.mp4` (`1920×1080`, `23.976 fps`, `363.2s`, *Rabies* — narrative science thriller) and `Style Reference/TedEd_Sample_2.mp4` (`1920×1080`, `23.976 fps`, `389.8s`, *Influenza A / H5N1* — conceptual biology explainer).

---

## 1. Format & Target Specs

- **Reference Master**: `16:9` (`1920×1080`), `23.976 fps` (`24000/1001`), stereo AAC `44.1 kHz`.
- **ReelsStudio Delivery Targets**:
  - **Vertical Reel (Default for ReelsStudio)**: `1080×1920` (9:16 portrait), `24 fps` or `30 fps` (stepped `12 fps` "on twos" feel inside character loops where fitting).
  - **Landscape Explainer (Optional if requested)**: `1920×1080` (16:9), `24 fps`.
- **Luminance & Saturation Profile** (measured across full samples):
  - **Mid-key painterly lighting** — **NO obsidian dark void or neon cyberpunk HUDs!**
  - Sample 1 (Narrative Thriller): luminance mean `0.40` (median `0.33`, `p10: 0.11`, `p90: 0.87`), saturation mean `0.43` (`p90: 0.91`).
  - Sample 2 (Biology Explainer): luminance mean `0.50` (median `0.50`, `p10: 0.13`, `p90: 0.87`), saturation mean `0.47` (`p90: 0.91`).
  - Keep most backgrounds warm, matte, and slightly desaturated (`sat ~0.20–0.45`) so hero props, characters, and amber-gold display text pop cleanly.

---

## 2. Visual Signature: Figure-Ground Ink Separation

The single most recognizable rule of this style is **strict linework separation** between foreground storytelling actors and painted backgrounds:

1. **Foreground Hero Layer (Inked Cartoon Vector)**
   - **Bold near-black ink outlines**: `#0d0a09` / `#180808`, **`4–8px`** stroke width at 1080p scale (`stroke-linecap: round`, `stroke-linejoin: round`).
   - **Organic tapered contours**: Slightly imperfect, expressive hand-drawn silhouettes — avoid sterile perfectly circular icons or rigid geometric boxes.
   - **Flat cel fills + minimal interior lines**: Solid matte color shapes with restrained crease/fold strokes and simple subtle two-tone shadow bands (no glossy 3D gradients or heavy neon outer glows).
   - **Expressive Comic Character Faces**: Tall oval white eyes with tiny dark dot pupils, heavy expressive eyelids/brows, simplified hands, and bold silhouette readability even at thumbnail size.

2. **Midground & Background Layer (Lineless Painterly Wash)**
   - **Zero black outlines** on skies, clouds, walls, trees, distant buildings, and atmospheric props.
   - **Gouache / dry-brush wash texture**: Layered soft organic shapes, misty atmospheric haze receding toward pale cream (`#e8e8c8`), sage paper (`#b8b8a8`), or cool slate (`#485858`).
   - **Radial soft glows only for microscopic depth**: Distant floating cells/particles may be lineless softly glowing radial spheres (`s2_140.jpg`), contrasting sharply against the bold black-inked hero microbe in the foreground.

3. **Foreground Framing Silhouette Anchors**
   - Anchor bottom corners with darker solid silhouetted framing elements (wooden fence, tall grass blades, railings, tree trunks, laboratory bench edge) to create immediate theatrical depth and 3-plane parallax.

4. **Whimsical Visual Metaphors & Anthropomorphism**
   - Translate abstract ideas into **memorable playful visual gags** (e.g., a grinning turquoise bullet-shaped virus carrying a briefcase rushing down a magenta speed-line corridor; a cheeky blue spiked microbe with oval eyes peeking over glowing host cells; a giant letter `"B"` acting as an architectural prop surrounded by quirky cartoon viruses).

5. **Bespoke Image Generation (`image-generator` / Nano Banana) Prompt Formula**
   - When generating scene art, explicitly prompt:
     > *"2D editorial cartoon illustration in the style of mid-century hand-inked educational animation: foreground subject with bold crisp dark ink outlines (#180808) and flat matte cel colors, set against a lineless painterly gouache watercolor background with soft atmospheric depth haze and muted matte tones. Dark silhouetted framing elements in bottom corners. Whimsical expressive proportions. NO embedded text, NO letters, NO watermarks, NO 3D render, NO neon glow."*
   - For title/concept card frames, generate or tint a **simplified low-contrast flat matte wash** so bold display text owns the frame.
   - For vertical `9:16` reels, compose hero subjects in the center `Y: 360–1420px` band with calmer painterly space top and bottom.

---

## 3. Act-Based Color Palette Tokens

Do **not** lock an entire video into one flat color scheme. Shift the **entire world palette** across narrative acts to signal emotional or conceptual turns — the palette shift itself acts as a cinematic cut.

### Palette A — Historical / Pastoral Opening
```css
:root {
  --ink: #180808;
  --sky-cream: #e8e8c8;
  --foliage-moss: #d8e8b8;
  --earth-olive: #584828;
  --wood-umber: #685828;
  --shadow-bark: #281808;
}
```

### Palette B — Suspense / Forest / Clinical Reality
```css
:root {
  --ink: #181818;
  --mist-slate: #485858;
  --pine-mid: #485848;
  --forest-deep: #283828;
  --teal-shadow: #283838;
  --paper-pale: #c8d8d8;
}
```

### Palette C — Macro Biology / Danger / Tension
```css
:root {
  --ink: #120606;
  --oxblood-deep: #380808;
  --wine-plum: #480818;
  --crimson-mid: #780828;
  --magenta-corridor: #782848;
  --coral-tissue: #d86878;
  --vermilion-alert: #c82808;
}
```

### Palette D — Title Card / Editorial Neutral & Display Accent
```css
:root {
  --bg-sage-paper: #b8b8a8;
  --bg-warm-stone: #c8c8b8;
  --bg-parchment: #d8d8c8;
  --type-amber-fill: #e8b838;   /* vivid marigold-amber hero lettering */
  --type-amber-alt: #f5a623;
  --type-stroke-red: #a82808;   /* crisp burnt-sienna/red keyline */
}
```

### Palette E — Documentary Memory / Historical Sepia
```css
:root {
  --ink: #1e120a;
  --umber-dark: #281818;
  --umber-warm: #382818;
  --rust-accent: #784838;
  --sepia-cream: #c8b8a8;
}
```

---

## 4. Typography & Caption Rules

- **NO Persistent Neon Karaoke Pills or Heavy HUD Subtitles**: The reference videos let illustrated storytelling breathe completely without floating bottom UI chrome.
- **Full-Frame Hero Concept / Title Cards (Signature Element)**:
  - Appear right when a core term, classification, or pivot is introduced (e.g., `"INFLUENZA A / SUBTYPE H5N1"`, `"ANTIGENIC SHIFT"`, giant structural letters `"A"`, `"B"`, `"C"`).
  - **Treatment**: Playful hand-cut mixed-case display lettering (combining bold uppercase with cheeky oversized lowercase `"e"`, `"i"`, `"c"`), **amber-gold fill (`#e8b838` / `#f5a623`)** with a crisp **burnt-red/sienna stroke (`#a82808`, `4–7px` via `paint-order: stroke fill`)**, zero heavy drop shadows, and slight organic per-letter tilt (`-3°` to `+3°`).
  - **Recommended HyperFrames-Safe Fonts**: `"Fredoka"` (weight 700), `"Bangers"`, `"Luckiest Guy"`, `"Oswald"` (heavy), or `"Montserrat"` (900) with subtle deterministic SVG/CSS letter rotation wobble.
  - **Backing Veil**: Dim the underlying illustration with a flat translucent palette wash (`opacity: 0.65–0.82` over the scene) so the title achieves instant high contrast while retaining visual continuity.
- **Vertical Reel Caption Adaptation (Optional for Sound-Off Feeds)**:
  - If captions are needed on 9:16 social feeds, keep them **minimal and editorial** in the lower safe band (`Y: 1480–1630px`): clean matte ivory (`#f5f0e6`) or amber-highlighted keywords with a crisp dark `#180808` stroke (`paint-order: stroke fill`) — **no glowing rounded black pills, no cyber HUD brackets, no progress bars unless explicitly requested**.
- **Typography Guards**: Keep all readable text `>= 28px`, keep per-letter transforms deterministic, and avoid unmapped OS fonts like `Impact`.

---

## 5. Pacing, Shot Length & Transition Grammar

Measured directly via `ffmpeg` scene-cut detection (`gt(scene,0.25/0.35)`):
- **Sample 1 (Narrative Story)**: `81–99` cuts / `363s` → **avg shot `3.6–4.4s`**, **median `2.65s`** (`p25: 1.4s`, `p75: 4.5s`).
- **Sample 2 (Conceptual Explainer)**: `46–64` cuts / `390s` → **avg shot `6.0–8.3s`**, **median `4.25–5.13s`** (`p25: 2.3–2.7s`, `p75: 6.9–8.7s`).
- **ReelsStudio Adaptation (45–90s Reels)**: Aim for **`2.2s–4.5s` avg shot length** (quick enough to retain attention, slow enough for illustrated detail and visual gags to land).

| Transition | Duration | When to Use | Implementation Spec |
| :--- | :--- | :--- | :--- |
| **TE1: Hard Beat Cut** *(Primary, ~75%+ of cuts)* | `0s` (1 frame) | Dialogue beats, story progression, gag setups | Instant cut locked to a completed sentence or musical beat. No flash, no fade. |
| **TE2: Action Match Cut + Whip Blur** | `0.04s–0.08s` | Impact moments, bite/snap/reveal pivots | Apply 1–2 frames of directional motion blur / rapid scale-snap (`scale: 1.0 → 1.18`) on the closing frame, hard-cutting into an extreme macro close-up of the consequence. |
| **TE3: Subject Continuity Backdrop Shift** | `0s` cut | Introducing a big title or scientific term | Keep the foreground character/prop anchored on screen while swapping the detailed room behind it for a flat solid matte wash (`#b8b8a8`, `#c82808`), leaving clean room for amber display text. |
| **TE4: Hard Tonal Palette Cut** | `0s` cut | Jumping from macro human world to micro cellular world (or past → present) | Snap abruptly between opposing palettes (e.g., cool clinical slate `#485858` → vivid crimson `#780828`). Let the hue contrast deliver the punch. |
| **TE5: Ghosted Double-Exposure Dissolve** | `0.40s–0.80s` | Memories, medical associations, foreshadowing | Overlay a muted silhouette/prop (e.g., syringe, clock, shadow) fading `opacity: 0 → 0.35 → 0` softly *behind* the foreground hero character. |
| **TE6: Tinted Veil Title Stomp** | `0.18s–0.28s` | Chapter concepts & scientific definitions | Smoothly wash a tinted veil over the live scene (`opacity: 0 → 0.72`), popping playful amber/red-outlined title lettering in with slight overshoot (`scale: 0.88 → 1.0`, `back.out(1.6)`). |

---

## 6. Animation & Motion Language

1. **Film Cadence & Optional Stepped "Boil"**:
   - Camera pans/parallax move smoothly at `24–30 fps`.
   - For subtle hand-drawn character charm, add gentle stepped micro-motion (`ease: "steps(2)"` or `"steps(3)"` every `0.16s–0.24s`) — eye blinks, ear twitches, subtle line-jitter on hero props or titles.
2. **3-Plane Parallax Drift**:
   - Never hold a completely dead frame longer than `0.4s–0.5s`. Apply gentle continuous horizontal trucks (`x: -30px → +30px`) or slow push-ins (`scale: 1.0 → 1.05`, `ease: "none"`) with foreground silhouettes moving fastest, hero character medium, and lineless painted background slowest.
3. **Expressive Squash & Stretch / Anticipation**:
   - Characters and anthropomorphic props lean back briefly before moving (`0.10s–0.15s`), exaggerate poses cleanly (`scaleX: 1.08, scaleY: 0.92` or `rotation: ±6°`), and settle with friendly spring easing (`back.out(1.4)`).
4. **Speed-Line Corridor Motion**:
   - For travel, rushing microbes, or frantic action, animate horizontal rounded capsule streaks across a saturated wine/magenta/indigo backdrop behind a bobbing foreground hero.
5. **Friendly Scientific Cutaways**:
   - Present mechanisms with playful cartoon clarity: glowing soft-gradient host cells, chunky inked receptors/spikes, bobbing viruses, giant letter blocks — zero sterile dashboards, zero stock spreadsheet charts.
6. **SVG GSAP Safety Rule**:
   - Wrap any translated SVG `<g transform="translate(...)">` inside a separate outer `<g>` and animate the inner `<g>` so GSAP never overwrites `translate`.

---

## 7. Sound Design & Audio Mix Specification

Measured directly from `TedEd_Sample_1.mp4` and `TedEd_Sample_2.mp4`:

### Loudness & Dynamic Range
- **Reference Long-Form Measurements**:
  - Sample 1: **`-16.4 LUFS`**, **LRA `4.9 LU`**, True Peak **`-0.4 dBFS`**.
  - Sample 2: **`-16.8 LUFS`**, **LRA `2.6 LU`**, True Peak **`0.0 dBFS`**.
- **ReelsStudio Delivery Target**:
  - **`-15.0` to `-14.2 LUFS`** integrated (slightly hotter for mobile feed competitiveness while preserving dynamic warmth)
  - **True Peak Ceiling**: **`-0.5 dBFS`** (never exceed `-0.3 dBFS`)
  - **Loudness Range (LRA)**: **`3.0–5.0 LU`** (allow organic story swells — less brick-walled than tech reels!)

### 3-Layer Story Audio Architecture
1. **Voiceover (Warm Storyteller — NOT Fast-Talk Hype)**:
   - **Measured Pacing**:
     - Sample 1 (narrative): **`134.5 WPM`**, median inter-phrase pause **`0.52s`**, dramatic pauses **`0.73–0.98s`**.
     - Sample 2 (measured biology): **`106.5 WPM`**, median pause **`0.54s`**, dramatic pauses **`0.63–1.00s`**.
   - **Reel Target**: **`135–160 WPM`** with articulate, warm, curious storytelling tone and natural **`0.35s–0.65s`** pauses (never aggressively stripped to frantic `220 WPM`).
   - **Processing**: Gentle `80 Hz` high-pass, warm `200–350 Hz` body intact, crisp but soft `2.5–4 kHz` intelligibility.

2. **Modular Score (Story-Driven, NOT a Flat Loop)**:
   - **Instrumentation**: Acoustic/hybrid palette — **pizzicato strings, marimba/kalimba, soft upright bass, warm chamber strings, light woodwinds, subtle bells/celesta, restrained sparse piano**.
   - **Mood Evolution**: Shift musical motif or instrumentation **every `10–25s`** (in reels, every major act!) to match the narrative turn:
     - *Hook / Mystery*: Suspended warm pad + sparse curious plucked notes.
     - *Science / Explanation*: Bouncy rhythmic pizzicato + marimba groove.
     - *Danger / Outbreak*: Tense low cello/bass drone + tight percussive pulse.
     - *Resolution / Hope*: Warm lifting major/add9 harmonic swell.
   - **Spectral Profile** (measured in quiet bed windows): Rich warm bass/low-mid cushion leaving upper mids uncluttered for voice:
     - Sub `20–80 Hz`: `6–14%`
     - Bass `80–200 Hz`: `20–29%`
     - Low-Mid `200–500 Hz`: `22–25%`
     - Mid `500 Hz–2 kHz`: `16–28%` (soft acoustic instruments only; duck gently under VO)
     - Presence `2–5 kHz`: `7–10%`
     - Air `5–11 kHz`: `~11%` (warm bowed shimmer, light brush percussion, natural foley highs)
   - **Ducking**: Sit **`-10 dB` to `-18 dB` below VO** during speech, swelling subtly (`+3–5 dB`) during dramatic visual pauses and scene turns.

3. **Diegetic Narrative Foley & Signature Audio Bookends**:
   - **Opening Bookend**: Warm ascending string/synth arpeggio + gentle chime/whoosh resolve right as narration opens (`0–6s` in long-form; tightened to **`0.6–1.4s`** in vertical reels).
   - **Literal Story Foley (Crucial Differentiator)**: Replace generic cyber-UI clicks with **action-matched real/cartoon foley** — animal growls/flaps, crisp footsteps, microscope clicks, page rustles, subtle bubbling/pops for cells/viruses, gentle wooden *tock*/*pop* on title cards, soft clock ticks or heartbeat for tension.
   - **Closing Bookend**: Sync one playful final SFX to the closing line/pun (e.g., wing flap, bat flutter, bell ding), followed by a crisp curious ascending marimba/synth chime sting (`1.2–2.0s`) and clean tail decay.

---

## 8. Execution Checklist (When Selected)

1. Confirm `reels/<reel-slug>/` is isolated per ReelsStudio rules (never overwrite root or existing reels).
2. Plan **3–5 distinct narrative acts**, assigning each act one of the **Palette A–E** color worlds so tonal cuts create natural momentum.
3. Generate or illustrate bespoke **inked foreground + lineless painterly background** visuals (copy `.jpg`s into `reels/<reel-slug>/assets/media/`), plus at least 1–2 **whimsical visual metaphors** and **amber-gold/burnt-red hero concept title cards**.
4. Pace voiceover at **`135–160 WPM`** with warm natural pauses (`0.35–0.65s`), build a **modular acoustic-style score** that shifts with the acts, and layer **diegetic story foley** + warm intro/outro chimes.
5. Mix to **`-15.0` to `-14.2 LUFS`** (`<= -0.3 dBFS` true peak, `LRA 3.0–5.0 LU`), verify with `ffmpeg -af ebur128=peak=true`.
6. Run `HYPERFRAMES_CHROME_SANDBOX=0 npx hyperframes check reels/<reel-slug>`, visually inspect snapshots across every act and title card, and render to a unique filename `Export/<ReelName>.mp4`.
