#!/usr/bin/env python3
"""Build 1080x1920 HyperFrames composition for 'What If All Plants on Earth Died?'."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

TOTAL_DURATION = 116.18

# Exact Whisper transcript fixes against verified spoken script
WORD_FIXES = {
    21: "Sounds",
    124: "wouldn't",
    142: "form",
}

WORD_MERGES = [
    (22, 23, "impossible?"),
    (110, 111, "timescales,"),
]

PUNCT_AFTER = {
    3: "tomorrow...",
    11: "disappeared.",
    13: "tree.",
    17: "grass.",
    19: "flower.",
    20: "Gone.",
    46: "collapsing.",
    53: "source.",
    54: "Cows,",
    55: "deer,",
    56: "rabbits,",
    176: "vanish.",
    194: "plants,",
    238: "unravel,",
    269: "truth:",
    308: "remember...",
}

HIGHLIGHT_TOKENS = {
    "plant", "earth", "disappeared", "tree", "grass", "flower", "gone",
    "impossible", "end", "life", "collapsing", "herbivores", "food",
    "cows", "deer", "rabbits", "insects", "survive", "predators", "next",
    "scarier", "photosynthetic", "oxygen", "breathe", "collapse", "suffocate",
    "overnight", "atmosphere", "dangerous", "oceans", "spared", "phytoplankton",
    "marine", "catastrophic", "fish", "whales", "threatened", "humans",
    "devastating", "crops", "vanish", "livestock", "shortages", "economic",
    "chaos", "migration", "conflict", "cotton", "timber", "medicines",
    "disrupted", "civilization", "survival", "crisis", "carbon", "dioxide",
    "sinks", "climate", "unravel", "biodiversity", "crash", "soil", "roots",
    "erosion", "explode", "harsher", "truth", "foundations", "regulate",
    "alive", "seedling",
}


def clean_token(word: str) -> str:
    return re.sub(r"^[^\w]+|[^\w%-]+$", "", word.lower())


def build_caption_beats(transcript: dict[str, Any]) -> list[dict[str, Any]]:
    raw_words = [w for seg in transcript["segments"] for w in seg["words"]]
    merge_map: dict[int, tuple[int, str]] = {}
    skip_indices: set[int] = set()
    for s_idx, e_idx, rep in WORD_MERGES:
        merge_map[s_idx] = (e_idx, rep)
        for k in range(s_idx + 1, e_idx + 1):
            skip_indices.add(k)

    all_words: list[dict[str, Any]] = []
    for idx, w in enumerate(raw_words):
        if idx in skip_indices:
            continue
        if idx in merge_map:
            e_idx, rep = merge_map[idx]
            start_t = float(w["start"])
            end_t = float(raw_words[e_idx]["end"])
            text = rep
        else:
            start_t = float(w["start"])
            end_t = float(w["end"])
            text = WORD_FIXES.get(idx, w["word"].strip())
            if idx in PUNCT_AFTER:
                text = PUNCT_AFTER[idx]

        # Ensure end >= start + 0.06 for rapid Whisper tokens (e.g. whales)
        if end_t <= start_t + 0.05:
            end_t = start_t + 0.14

        all_words.append({"text": text, "start": start_t, "end": end_t})

    beats: list[dict[str, Any]] = []
    buf: list[dict[str, Any]] = []
    for i, w in enumerate(all_words):
        buf.append(w)
        chars = sum(len(x["text"]) + 1 for x in buf)
        ends_punct = w["text"].endswith((".", ",", ":", "?", "..."))
        next_gap = (all_words[i + 1]["start"] - w["end"]) if i + 1 < len(all_words) else 1.0

        should_flush = False
        if len(buf) >= 3:
            should_flush = True
        elif len(buf) >= 2 and (ends_punct or next_gap > 0.24 or chars >= 17):
            should_flush = True
        elif len(buf) == 1 and w["text"] in ("Gone.", "Wait.", "Fish,") and next_gap > 0.30:
            should_flush = True
        elif chars >= 22:
            should_flush = True

        if should_flush:
            beats.append({"words": buf})
            buf = []

    if buf:
        beats.append({"words": buf})

    formatted: list[dict[str, Any]] = []
    for idx, beat in enumerate(beats):
        ws = beat["words"]
        b_start = max(0.0, round(ws[0]["start"], 2))
        if idx + 1 < len(beats):
            next_start = round(beats[idx + 1]["words"][0]["start"], 2)
            b_end = round(min(ws[-1]["end"] + 0.16, max(ws[-1]["end"] + 0.02, next_start - 0.03)), 2)
        else:
            b_end = round(min(113.45, ws[-1]["end"] + 0.18), 2)

        formatted.append(
            {
                "id": idx,
                "start": b_start,
                "end": max(b_start + 0.15, b_end),
                "words": [
                    {
                        "text": x["text"],
                        "start": round(x["start"], 2),
                        "end": round(x["end"], 2),
                        "accent": clean_token(x["text"]) in HIGHLIGHT_TOKENS,
                    }
                    for x in ws
                ],
            }
        )
    return formatted


def write_index(root_dir: Path, scenes: list[dict[str, Any]]) -> None:
    scene_divs = []
    for idx, sc in enumerate(scenes, start=1):
        start = round(sc["start"], 2)
        # Tiny 0.02s margin before next cut avoids overlap warnings while transitions bridge cleanly
        dur = round(sc["duration"] - (0.02 if idx < len(scenes) else 0.0), 2)
        scene_divs.append(
            f'      <div id="{sc["id"]}-layer" class="clip" data-composition-id="{sc["id"]}" '
            f'data-composition-src="compositions/{sc["id"]}.html" data-start="{start:.2f}" '
            f'data-duration="{dur:.2f}" data-track-index="1"></div>'
        )
    scenes_block = "\n".join(scene_divs)

    html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>What If All Plants on Earth Died?</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: #080a09;
        font-family: "Inter", sans-serif;
      }}
      #root {{
        position: relative;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: #080a09;
      }}
      .clip {{
        position: absolute;
        inset: 0;
        width: 1080px;
        height: 1920px;
        pointer-events: none;
      }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL_DURATION:.2f}" data-width="1080" data-height="1920" data-fps="30">
      <audio id="master-audio" src="assets/audio/master.wav" data-start="0" data-duration="{TOTAL_DURATION:.2f}" data-volume="1" data-track-index="0"></audio>

{scenes_block}
      <div id="backdrop-layer" class="clip" data-composition-id="backdrop" data-composition-src="compositions/backdrop.html" data-start="0" data-duration="{TOTAL_DURATION:.2f}" data-track-index="2"></div>
      <div id="badges-layer" class="clip" data-composition-id="badges" data-composition-src="compositions/badges.html" data-start="0" data-duration="{TOTAL_DURATION:.2f}" data-track-index="3"></div>
      <div id="captions-layer" class="clip" data-track-kind="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL_DURATION:.2f}" data-track-index="4"></div>
      <div id="transitions-layer" class="clip" data-composition-id="transitions" data-composition-src="compositions/transitions.html" data-start="0" data-duration="{TOTAL_DURATION:.2f}" data-track-index="5"></div>

      <script>
        const tl = gsap.timeline({{ paused: true }});
        tl.to("#root", {{ opacity: 1, duration: {TOTAL_DURATION:.2f} }}, 0);
        window.__timelines = window.__timelines || {{}};
        window.__timelines["main"] = tl;
        tl.seek(0);
      </script>
    </div>
  </body>
</html>
"""
    (root_dir / "index.html").write_text(html, encoding="utf-8")


def write_backdrop(comp_dir: Path) -> None:
    html = f"""<template id="backdrop-template">
  <div data-composition-id="backdrop" data-width="1080" data-height="1920" data-duration="{TOTAL_DURATION:.2f}">
    <svg id="doc-chrome" viewBox="0 0 1080 1920" width="1080" height="1920" data-layout-ignore="true">
      <line x1="90" y1="156" x2="990" y2="156" stroke="rgba(245, 240, 230, 0.16)" stroke-width="1.5" />
      <line x1="90" y1="1688" x2="990" y2="1688" stroke="rgba(245, 240, 230, 0.16)" stroke-width="1.5" />
      <rect x="90" y="1720" width="900" height="5" rx="2.5" fill="rgba(245, 240, 230, 0.12)" />
      <rect id="doc-progress" x="90" y="1720" width="900" height="5" rx="2.5" fill="#34d399" />
    </svg>
    <svg id="ash-motes" viewBox="0 0 1080 1920" width="1080" height="1920" data-layout-allow-overflow="true"></svg>
    <style>
      [data-composition-id="backdrop"] svg {{
        position: absolute;
        inset: 0;
        width: 1080px;
        height: 1920px;
        pointer-events: none;
      }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        function createRng(seed) {{
          let s = seed >>> 0;
          return function () {{
            s += 0x6d2b79f5;
            let t = Math.imul(s ^ (s >>> 15), 1 | s);
            t ^= t + Math.imul(t ^ (t >>> 7), 61 | t);
            return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
          }};
        }}
        const svgNS = "http://www.w3.org/2000/svg";
        const tl = gsap.timeline({{ paused: true }});
        const dustSvg = document.querySelector('[data-composition-id="backdrop"] #ash-motes');
        const rng = createRng(91042);

        for (let i = 0; i < 38; i++) {{
          const c = document.createElementNS(svgNS, "circle");
          const cx = 80 + Math.round(rng() * 920);
          const cy = 190 + Math.round(rng() * 1450);
          const r = (1.1 + rng() * 2.0).toFixed(2);
          c.setAttribute("cx", cx);
          c.setAttribute("cy", cy);
          c.setAttribute("r", r);
          c.setAttribute("fill", i % 4 === 0 ? "#e8b84b" : "#f5f0e6");
          c.setAttribute("opacity", (0.14 + rng() * 0.24).toFixed(2));
          dustSvg.appendChild(c);
          tl.to(c, {{ y: -45 - rng() * 60, x: (rng() - 0.5) * 40, duration: {TOTAL_DURATION:.2f}, ease: "none" }}, 0);
        }}

        const prog = '[data-composition-id="backdrop"] #doc-progress';
        tl.fromTo(prog, {{ scaleX: 0.008, transformOrigin: "left center" }}, {{ scaleX: 1, duration: {TOTAL_DURATION:.2f}, ease: "none" }}, 0);
        // Progress color shifts from emerald -> crimson collapse -> burnt amber -> hopeful emerald
        tl.to(prog, {{ fill: "#fb7185", duration: 0.4 }}, 7.12);
        tl.to(prog, {{ fill: "#f59e0b", duration: 0.4 }}, 77.46);
        tl.to(prog, {{ fill: "#34d399", duration: 0.6 }}, 97.80);

        window.__timelines = window.__timelines || {{}};
        window.__timelines["backdrop"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (comp_dir / "backdrop.html").write_text(html, encoding="utf-8")


def write_badges(comp_dir: Path, scenes: list[dict[str, Any]]) -> None:
    specs = [
        ("badge-1", "01 · THOUGHT EXPERIMENT", "WHAT IF ALL PLANTS DIED?", "#34d399", "rgba(52,211,153,0.16)", "rgba(52,211,153,0.58)"),
        ("badge-2", "02 · DAY 1 TO 14", "THE FOOD CHAIN COLLAPSES", "#fb7185", "rgba(251,113,133,0.16)", "rgba(251,113,133,0.58)"),
        ("badge-3", "03 · ATMOSPHERE", "THE OXYGEN CRISIS", "#e8b84b", "rgba(232,184,75,0.16)", "rgba(232,184,75,0.58)"),
        ("badge-4", "04 · HYDROSPHERE", "THE OCEANS BEGIN TO DIE", "#38bdf8", "rgba(56,189,248,0.16)", "rgba(56,189,248,0.58)"),
        ("badge-5", "05 · SOCIETY", "CIVILIZATION COLLAPSES", "#fb7185", "rgba(251,113,133,0.16)", "rgba(251,113,133,0.58)"),
        ("badge-6", "06 · BIOSPHERE", "EARTH WITHOUT GREEN", "#f59e0b", "rgba(245,158,11,0.16)", "rgba(245,158,11,0.58)"),
        ("badge-7", "07 · THE FOUNDATION", "NO PLANTS. NO FUTURE.", "#34d399", "rgba(52,211,153,0.16)", "rgba(52,211,153,0.58)"),
    ]

    badges_html = []
    for (bid, pill, title, col, bg, brd), sc in zip(specs, scenes):
        badges_html.append(
            f"""      <div id="{bid}" class="chapter-header">
        <div class="chapter-pill" style="color:{col};background:{bg};border-color:{brd};">{pill}</div>
        <div class="chapter-title">{title}</div>
      </div>"""
        )

    anim_lines = []
    for idx, sc in enumerate(scenes, start=1):
        bid = f"#badge-{idx}"
        st = round(sc["start"] + 0.05, 2)
        en = round(sc["end"] - 0.06, 2)
        if idx < len(scenes):
            anim_lines.append(f'        showBadge("{bid}", {st:.2f}, {en:.2f});')
        else:
            # Keep final badge visible until right before closing title card (113.4s)
            anim_lines.append(
                f'        showBadge("{bid}", {st:.2f}, 113.30);'
            )

    html = f"""<template id="badges-template">
  <div data-composition-id="badges" data-width="1080" data-height="1920" data-duration="{TOTAL_DURATION:.2f}">
    <div class="badge-stage" data-layout-allow-safe-zone="true">
{chr(10).join(badges_html)}
    </div>
    <style>
      [data-composition-id="badges"] .badge-stage {{
        position: absolute;
        top: 182px;
        left: 90px;
        width: 900px;
        height: 155px;
        display: flex;
        align-items: center;
        justify-content: center;
      }}
      [data-composition-id="badges"] .chapter-header {{
        position: absolute;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 12px;
        text-align: center;
        opacity: 0;
        visibility: hidden;
        max-width: 890px;
      }}
      [data-composition-id="badges"] .chapter-pill {{
        padding: 7px 24px;
        border-radius: 999px;
        border-width: 1.5px;
        border-style: solid;
        font-family: "Inter", sans-serif;
        font-size: 28px;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
      }}
      [data-composition-id="badges"] .chapter-title {{
        font-family: "Oswald", "League Gothic", "Inter", sans-serif;
        font-size: 62px;
        font-weight: 700;
        letter-spacing: 0.03em;
        line-height: 1.04;
        text-transform: uppercase;
        color: #f5f0e6;
        text-shadow: 0 6px 24px rgba(0, 0, 0, 0.96);
      }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        function showBadge(sel, start, end) {{
          const el = '[data-composition-id="badges"] ' + sel;
          tl.set(el, {{ visibility: "visible", opacity: 0, y: 12 }}, start);
          tl.to(el, {{ opacity: 1, y: 0, duration: 0.22, ease: "power3.out" }}, start);
          tl.to(el, {{ opacity: 0, y: -8, duration: 0.14, ease: "power2.in" }}, end - 0.14);
          tl.set(el, {{ visibility: "hidden" }}, end);
        }}
{chr(10).join(anim_lines)}
        window.__timelines = window.__timelines || {{}};
        window.__timelines["badges"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (comp_dir / "badges.html").write_text(html, encoding="utf-8")


def write_scene1(comp_dir: Path, sc: dict[str, Any]) -> None:
    """Scene 1 (0.00 - 12.10s): Lush forest -> disintegrating leaf -> dead earth + green-to-brown Earth globe."""
    dur = round(sc["duration"] - 0.02, 2)
    html = f"""<template id="scene1-template">
  <div data-composition-id="scene1" data-width="1080" data-height="1920" data-duration="{dur:.2f}">
    <!-- Shot A: Vibrant Rainforest Canopy (0.00 - 7.12s) -->
    <div id="s1-lush-wrap" class="photo-wrap" data-layout-allow-overflow="true">
      <img id="s1-lush-img" class="photo-img" src="assets/media/s1_lush_forest.jpg" alt="" />
      <div id="s1-desat-wash"></div>
      <div class="photo-tint"></div>
    </div>

    <!-- Shot B: Dead Barren Forest Ash (7.12 - {dur:.2f}s) -->
    <div id="s1-dead-wrap" class="photo-wrap" data-layout-allow-overflow="true" style="opacity:0;visibility:hidden;">
      <img id="s1-dead-img" class="photo-img" src="assets/media/s1_dead_earth.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <defs>
        <radialGradient id="s1-globe-grad" cx="38%" cy="35%" r="65%">
          <stop offset="0%" stop-color="#1e40af" />
          <stop offset="65%" stop-color="#0f2557" />
          <stop offset="100%" stop-color="#050a18" />
        </radialGradient>
        <clipPath id="s1-globe-clip">
          <circle cx="0" cy="0" r="182" />
        </clipPath>
      </defs>

      <!-- Top Biosphere Monitor Strip (Y: 375..445) -->
      <g transform="translate(90, 375)" data-layout-allow-safe-zone="true">
        <rect width="900" height="68" rx="14" fill="rgba(8, 12, 10, 0.84)" stroke="rgba(52, 211, 153, 0.45)" stroke-width="1.5" />
        <text x="28" y="44" class="lbl-sm" fill="#34d399">GLOBAL FLORA INDEX</text>
        <text id="s1-status-txt" x="872" y="44" text-anchor="end" class="lbl-sm" fill="#34d399">100% THRIVING</text>
      </g>

      <!-- Hero Macro Leaf Vector Turning Grey & Fracturing (Y: 500..1080, 0.4s - 7.1s) -->
      <g transform="translate(540, 815)">
        <g id="s1-leaf-group" opacity="0">
          <!-- Leaf body -->
          <path id="s1-leaf-fill" d="M 0,-230 C 140,-150 185,40 0,210 C -185,40 -140,-150 0,-230 Z" fill="rgba(34, 197, 94, 0.82)" stroke="#86efac" stroke-width="4" />
          <!-- Ash grey overlay leaf -->
          <path id="s1-leaf-grey" d="M 0,-230 C 140,-150 185,40 0,210 C -185,40 -140,-150 0,-230 Z" fill="rgba(120, 113, 108, 0.92)" stroke="#d6d3d1" stroke-width="3" opacity="0" />
          <!-- Veins -->
          <path d="M 0,-200 L 0,245 M 0,-95 L 85,-145 M 0,-20 L 110,-75 M 0,65 L 95,10 M 0,-95 L -85,-145 M 0,-20 L -110,-75 M 0,65 L -95,10" stroke="rgba(245,240,230,0.65)" stroke-width="3" fill="none" stroke-linecap="round" />
          <!-- Fracture Cracks -->
          <path id="s1-crack-1" d="M -95,-70 L -20,-35 L 35,-80 L 105,-20" stroke="#1c1917" stroke-width="5" fill="none" stroke-linecap="round" />
          <path id="s1-crack-2" d="M -110,35 L -30,5 L 15,75 L 85,40" stroke="#1c1917" stroke-width="5" fill="none" stroke-linecap="round" />
        </g>
      </g>

      <!-- Rapid Extinction Chips (Y: 1120..1235) -->
      <g id="s1-chips" transform="translate(90, 1130)" data-layout-allow-safe-zone="true">
        <g id="s1-c1" opacity="0">
          <rect x="0" y="0" width="284" height="94" rx="14" fill="rgba(14, 16, 15, 0.90)" stroke="#fb7185" stroke-width="2" />
          <text x="142" y="42" text-anchor="middle" class="chip-k" fill="#fb7185">TREES</text>
          <text x="142" y="78" text-anchor="middle" class="chip-v" fill="#f5f0e6">VANISHED</text>
        </g>
        <g id="s1-c2" opacity="0">
          <rect x="308" y="0" width="284" height="94" rx="14" fill="rgba(14, 16, 15, 0.90)" stroke="#fb7185" stroke-width="2" />
          <text x="450" y="42" text-anchor="middle" class="chip-k" fill="#fb7185">GRASS</text>
          <text x="450" y="78" text-anchor="middle" class="chip-v" fill="#f5f0e6">VANISHED</text>
        </g>
        <g id="s1-c3" opacity="0">
          <rect x="616" y="0" width="284" height="94" rx="14" fill="rgba(14, 16, 15, 0.90)" stroke="#fb7185" stroke-width="2" />
          <text x="758" y="42" text-anchor="middle" class="chip-k" fill="#fb7185">FLOWERS</text>
          <text x="758" y="78" text-anchor="middle" class="chip-v" fill="#f5f0e6">GONE</text>
        </g>
      </g>

      <!-- Smash-Cut 3D Earth Globe Turning Green -> Brown (7.12s - {dur:.2f}s, Y: 520..1040) -->
      <g transform="translate(540, 750)">
        <g id="s1-earth-group" opacity="0" visibility="hidden">
          <circle cx="0" cy="0" r="212" fill="rgba(251, 113, 133, 0.14)" />
          <circle cx="0" cy="0" r="182" fill="url(#s1-globe-grad)" stroke="rgba(245, 240, 230, 0.35)" stroke-width="2.5" />
          <g clip-path="url(#s1-globe-clip)">
            <!-- Brown Dead Continents Base -->
            <g id="s1-brown-land">
              <path d="M -135,-110 C -70,-130 -15,-85 -25,-20 C -55,20 -115,35 -140,-15 Z" fill="#78553a" />
              <path d="M -90,35 C -30,25 5,80 -10,155 C -55,170 -95,120 -105,70 Z" fill="#6b4a31" />
              <path d="M 35,-125 C 120,-135 165,-65 140,15 C 95,35 45,10 30,-55 Z" fill="#7c593c" />
              <path d="M 45,45 C 110,35 155,95 120,150 C 75,165 35,125 45,45 Z" fill="#68462e" />
            </g>
            <!-- Green Continents Fading Out -->
            <g id="s1-green-land">
              <path d="M -135,-110 C -70,-130 -15,-85 -25,-20 C -55,20 -115,35 -140,-15 Z" fill="#22c55e" />
              <path d="M -90,35 C -30,25 5,80 -10,155 C -55,170 -95,120 -105,70 Z" fill="#16a34a" />
              <path d="M 35,-125 C 120,-135 165,-65 140,15 C 95,35 45,10 30,-55 Z" fill="#22c55e" />
              <path d="M 45,45 C 110,35 155,95 120,150 C 75,165 35,125 45,45 Z" fill="#15803d" />
            </g>
            <!-- 3D Sphere Shading Highlight & Rim -->
            <ellipse cx="-65" cy="-70" rx="140" ry="125" fill="rgba(255,255,255,0.09)" />
            <circle cx="45" cy="40" r="182" fill="none" stroke="rgba(0,0,0,0.45)" stroke-width="45" />
          </g>
          <text x="0" y="232" text-anchor="middle" class="earth-cap" fill="#fb7185">VEGETATION: 0.0%</text>
        </g>
      </g>

      <!-- Bottom Extinction Bar (Y: 1265..1375) -->
      <g transform="translate(90, 1265)" data-layout-allow-safe-zone="true">
        <rect width="900" height="96" rx="16" fill="rgba(10, 12, 11, 0.90)" stroke="rgba(245, 240, 230, 0.22)" stroke-width="1.5" />
        <text x="30" y="40" class="lbl-sm" fill="#e8b84b">PHOTOSYNTHETIC BIOMASS</text>
        <text id="s1-bio-pct" x="870" y="40" text-anchor="end" class="lbl-sm" fill="#34d399">100%</text>
        <rect x="30" y="58" width="840" height="18" rx="9" fill="rgba(245, 240, 230, 0.12)" />
        <rect id="s1-bio-bar" x="30" y="58" width="840" height="18" rx="9" fill="#34d399" />
      </g>
    </svg>

    <style>
      [data-composition-id="scene1"] .photo-wrap {{
        position: absolute;
        inset: 0;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
      }}
      [data-composition-id="scene1"] .photo-img {{
        width: 1080px;
        height: 1920px;
        object-fit: cover;
        transform-origin: center center;
      }}
      [data-composition-id="scene1"] #s1-desat-wash {{
        position: absolute;
        inset: 0;
        background: rgba(65, 62, 58, 0.72);
        opacity: 0;
      }}
      [data-composition-id="scene1"] .photo-tint {{
        position: absolute;
        inset: 0;
        background: linear-gradient(180deg, rgba(8,10,9,0.88) 0%, rgba(8,10,9,0.34) 22%, rgba(8,10,9,0.18) 46%, rgba(8,10,9,0.38) 68%, rgba(8,10,9,0.92) 84%, rgba(8,10,9,0.98) 100%);
      }}
      [data-composition-id="scene1"] svg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
      [data-composition-id="scene1"] .lbl-sm {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.04em; }}
      [data-composition-id="scene1"] .chip-k {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.06em; }}
      [data-composition-id="scene1"] .chip-v {{ font-family: "Oswald", "Inter", sans-serif; font-size: 34px; font-weight: 700; letter-spacing: 0.04em; }}
      [data-composition-id="scene1"] .earth-cap {{ font-family: "Oswald", "Inter", sans-serif; font-size: 40px; font-weight: 700; letter-spacing: 0.08em; }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        const q = (s) => '[data-composition-id="scene1"] ' + s;

        tl.fromTo(q("#s1-lush-img"), {{ scale: 1.0 }}, {{ scale: 1.12, duration: 7.12, ease: "none" }}, 0);
        tl.fromTo(q("#s1-leaf-group"), {{ opacity: 0, scale: 0.85 }}, {{ opacity: 1, scale: 1.0, duration: 0.6, ease: "power2.out" }}, 0.35);
        tl.to(q("#s1-leaf-group"), {{ scale: 1.08, duration: 3.4, ease: "none" }}, 0.95);

        // 4.16s - 6.8s: Leaf turns grey, cracks appear, chips pop
        tl.to(q("#s1-leaf-grey"), {{ opacity: 1, duration: 1.6, ease: "power2.inOut" }}, 4.15);
        tl.to(q("#s1-desat-wash"), {{ opacity: 1, duration: 2.2, ease: "power1.inOut" }}, 4.15);
        tl.fromTo(q("#s1-crack-1"), {{ strokeDasharray: 260, strokeDashoffset: 260 }}, {{ strokeDashoffset: 0, duration: 0.55, ease: "power2.out" }}, 4.30);
        tl.fromTo(q("#s1-crack-2"), {{ strokeDasharray: 260, strokeDashoffset: 260 }}, {{ strokeDashoffset: 0, duration: 0.55, ease: "power2.out" }}, 5.20);

        tl.fromTo(q("#s1-c1"), {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.25, ease: "back.out(1.4)" }}, 4.16);
        tl.fromTo(q("#s1-c2"), {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.25, ease: "back.out(1.4)" }}, 5.20);
        tl.fromTo(q("#s1-c3"), {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.25, ease: "back.out(1.4)" }}, 6.14);

        // Leaf disintegrates right at 7.05s
        tl.to(q("#s1-leaf-group"), {{ opacity: 0, scale: 1.24, duration: 0.25, ease: "power3.in" }}, 6.88);

        // Smash cut at 7.12s ("Gone.") to dead wasteland + green-to-brown Earth globe
        tl.set(q("#s1-lush-wrap"), {{ opacity: 0, visibility: "hidden" }}, 7.12);
        tl.set(q("#s1-dead-wrap"), {{ opacity: 1, visibility: "visible" }}, 7.12);
        tl.fromTo(q("#s1-dead-img"), {{ scale: 1.08 }}, {{ scale: 1.0, duration: 5.0, ease: "none" }}, 7.12);

        tl.set(q("#s1-earth-group"), {{ visibility: "visible", opacity: 0, scale: 0.90 }}, 7.12);
        tl.to(q("#s1-earth-group"), {{ opacity: 1, scale: 1.0, duration: 0.35, ease: "power3.out" }}, 7.12);
        tl.to(q("#s1-green-land"), {{ opacity: 0, duration: 1.5, ease: "power2.inOut" }}, 7.18);
        tl.to(q("#s1-bio-bar"), {{ scaleX: 0.02, transformOrigin: "left center", fill: "#fb7185", duration: 2.4, ease: "power2.inOut" }}, 7.12);

        tl.to(q("#s1-status-txt"), {{
          duration: 0.1,
          onComplete: () => {{
            const s = document.querySelector(q("#s1-status-txt"));
            const b = document.querySelector(q("#s1-bio-pct"));
            if (s) {{ s.textContent = "0% · COLLAPSED"; s.setAttribute("fill", "#fb7185"); }}
            if (b) {{ b.textContent = "0%"; b.setAttribute("fill", "#fb7185"); }}
          }},
          onReverseComplete: () => {{
            const s = document.querySelector(q("#s1-status-txt"));
            const b = document.querySelector(q("#s1-bio-pct"));
            if (s) {{ s.textContent = "100% THRIVING"; s.setAttribute("fill", "#34d399"); }}
            if (b) {{ b.textContent = "100%"; b.setAttribute("fill", "#34d399"); }}
          }}
        }}, 7.12);

        window.__timelines = window.__timelines || {{}};
        window.__timelines["scene1"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (comp_dir / "scene1.html").write_text(html, encoding="utf-8")


def write_scene2(comp_dir: Path, sc: dict[str, Any]) -> None:
    """Scene 2 (12.12 - 25.91s): Drought pasture + 3D-perspective Food Chain Pyramid collapse."""
    dur = round(sc["duration"] - 0.02, 2)
    t_off = sc["start"]
    t_herb = round(15.42 - t_off, 2)
    t_cows = round(17.88 - t_off, 2)
    t_pred = round(22.16 - t_off, 2)
    t_next = round(23.70 - t_off, 2)

    html = f"""<template id="scene2-template">
  <div data-composition-id="scene2" data-width="1080" data-height="1920" data-duration="{dur:.2f}">
    <div class="photo-wrap" data-layout-allow-overflow="true">
      <img id="s2-photo" src="assets/media/s2_drought_pasture.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <!-- Top Timeline Strip (Y: 375..445) -->
      <g transform="translate(90, 375)" data-layout-allow-safe-zone="true">
        <rect width="900" height="68" rx="14" fill="rgba(12, 10, 10, 0.86)" stroke="rgba(251, 113, 133, 0.45)" stroke-width="1.5" />
        <text x="28" y="44" class="lbl-sm" fill="#fb7185">TROPHIC CASCADE</text>
        <text x="872" y="44" text-anchor="end" class="lbl-sm" fill="#f5f0e6">WITHIN DAYS → WEEKS</text>
      </g>

      <!-- 3D-Perspective Food Chain Collapse Diagram (Y: 500..1180) -->
      <g transform="translate(90, 500)" data-layout-allow-safe-zone="true">
        <!-- Tier 3: Predators (Top) -->
        <g id="s2-tier-3" opacity="0">
          <polygon points="180,0 720,0 760,128 140,128" fill="rgba(18, 18, 22, 0.90)" stroke="#e8b84b" stroke-width="2.5" />
          <text x="450" y="54" text-anchor="middle" class="tier-k" fill="#e8b84b">LEVEL 03 · PREDATORS</text>
          <text id="s2-t3-sub" x="450" y="98" text-anchor="middle" class="tier-v" fill="#f5f0e6">WOLVES · BIG CATS · RAPTORS</text>
        </g>

        <!-- Red Warning Connector 2 -> 3 -->
        <path id="s2-conn-2" d="M 450,245 L 450,136" stroke="#fb7185" stroke-width="5" stroke-dasharray="10 8" fill="none" />
        <polygon id="s2-arr-2" points="450,128 436,154 464,154" fill="#fb7185" opacity="0" />

        <!-- Tier 2: Herbivores (Middle) -->
        <g id="s2-tier-2" opacity="0">
          <polygon points="110,250 790,250 835,382 65,382" fill="rgba(18, 18, 22, 0.90)" stroke="#f59e0b" stroke-width="2.5" />
          <text x="450" y="304" text-anchor="middle" class="tier-k" fill="#f59e0b">LEVEL 02 · HERBIVORES</text>
          <text id="s2-t2-sub" x="450" y="348" text-anchor="middle" class="tier-v" fill="#f5f0e6">COWS · DEER · RABBITS · INSECTS</text>
        </g>

        <!-- Red Warning Connector 1 -> 2 -->
        <path id="s2-conn-1" d="M 450,500 L 450,390" stroke="#fb7185" stroke-width="5" stroke-dasharray="10 8" fill="none" />
        <polygon id="s2-arr-1" points="450,382 436,408 464,408" fill="#fb7185" opacity="0" />

        <!-- Tier 1: Plants Foundation (Bottom) -->
        <g id="s2-tier-1" opacity="0">
          <polygon id="s2-t1-poly" points="40,505 860,505 900,640 0,640" fill="rgba(22, 32, 24, 0.92)" stroke="#fb7185" stroke-width="3" />
          <text x="450" y="560" text-anchor="middle" class="tier-k" fill="#fb7185">LEVEL 01 · PRIMARY PRODUCERS (PLANTS)</text>
          <text id="s2-t1-sub" x="450" y="606" text-anchor="middle" class="tier-v" fill="#fb7185">0% AVAILABLE — FOUNDATION LOST</text>
        </g>
      </g>

      <!-- Lower Diagnostic Strip (Y: 1230..1365) -->
      <g transform="translate(90, 1230)" data-layout-allow-safe-zone="true">
        <g id="s2-lower" opacity="0">
          <rect width="900" height="122" rx="16" fill="rgba(12, 10, 10, 0.90)" stroke="rgba(251, 113, 133, 0.45)" stroke-width="2" />
          <text x="30" y="48" class="lbl-sm" fill="#e8b84b">FOOD WEB INTEGRITY</text>
          <text id="s2-web-txt" x="870" y="48" text-anchor="end" class="lbl-sm" fill="#fb7185">CASCADING FAILURE</text>
          <rect x="30" y="74" width="840" height="20" rx="10" fill="rgba(245, 240, 230, 0.10)" />
          <rect id="s2-web-bar" x="30" y="74" width="840" height="20" rx="10" fill="#fb7185" />
        </g>
      </g>
    </svg>

    <style>
      [data-composition-id="scene2"] .photo-wrap {{ position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden; }}
      [data-composition-id="scene2"] #s2-photo {{ width: 1080px; height: 1920px; object-fit: cover; transform-origin: center center; }}
      [data-composition-id="scene2"] .photo-tint {{
        position: absolute; inset: 0;
        background: linear-gradient(180deg, rgba(10,10,10,0.88) 0%, rgba(10,10,10,0.42) 24%, rgba(10,10,10,0.28) 50%, rgba(10,10,10,0.46) 68%, rgba(10,10,10,0.92) 84%, rgba(10,10,10,0.98) 100%);
      }}
      [data-composition-id="scene2"] svg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
      [data-composition-id="scene2"] .lbl-sm {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.04em; }}
      [data-composition-id="scene2"] .tier-k {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.06em; }}
      [data-composition-id="scene2"] .tier-v {{ font-family: "Oswald", "Inter", sans-serif; font-size: 32px; font-weight: 700; letter-spacing: 0.04em; }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        const q = (s) => '[data-composition-id="scene2"] ' + s;

        tl.fromTo(q("#s2-photo"), {{ scale: 1.0, x: 0 }}, {{ scale: 1.09, x: -18, duration: {dur:.2f}, ease: "none" }}, 0);
        tl.fromTo(q("#s2-tier-1"), {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, 0.30);
        tl.fromTo(q("#s2-tier-2"), {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, 0.55);
        tl.fromTo(q("#s2-tier-3"), {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, 0.80);
        tl.fromTo(q("#s2-lower"), {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, 0.45);
        tl.fromTo(q("#s2-web-bar"), {{ scaleX: 0.85, transformOrigin: "left center" }}, {{ scaleX: 0.05, duration: 11.2, ease: "power1.inOut" }}, 0.60);

        // Red connector 1 -> 2 ("Herbivores would lose their primary food source")
        tl.fromTo(q("#s2-conn-1"), {{ strokeDashoffset: 120 }}, {{ strokeDashoffset: 0, duration: 0.5, ease: "power2.out" }}, {t_herb:.2f});
        tl.to(q("#s2-arr-1"), {{ opacity: 1, duration: 0.2 }}, {t_herb:.2f});
        tl.to(q("#s2-tier-2"), {{ opacity: 0.65, duration: 0.4 }}, {t_cows:.2f});

        // Red connector 2 -> 3 ("When herbivores disappear, predators are next")
        tl.fromTo(q("#s2-conn-2"), {{ strokeDashoffset: 120 }}, {{ strokeDashoffset: 0, duration: 0.5, ease: "power2.out" }}, {t_pred:.2f});
        tl.to(q("#s2-arr-2"), {{ opacity: 1, duration: 0.2 }}, {t_pred:.2f});
        tl.to(q("#s2-tier-3"), {{ opacity: 0.52, duration: 0.4 }}, {t_next:.2f});
        tl.to(q("#s2-t2-sub"), {{
          duration: 0.1,
          onComplete: () => {{
            const e2 = document.querySelector(q("#s2-t2-sub"));
            if (e2) {{ e2.textContent = "STARVATION & COLLAPSE"; e2.setAttribute("fill", "#fb7185"); }}
          }},
          onReverseComplete: () => {{
            const e2 = document.querySelector(q("#s2-t2-sub"));
            if (e2) {{ e2.textContent = "COWS · DEER · RABBITS · INSECTS"; e2.setAttribute("fill", "#f5f0e6"); }}
          }}
        }}, {t_pred:.2f});
        tl.to(q("#s2-t3-sub"), {{
          duration: 0.1,
          onComplete: () => {{
            const e3 = document.querySelector(q("#s2-t3-sub"));
            if (e3) {{ e3.textContent = "PREY DEPLETED · EXTINCTION RISK"; e3.setAttribute("fill", "#fb7185"); }}
          }},
          onReverseComplete: () => {{
            const e3 = document.querySelector(q("#s2-t3-sub"));
            if (e3) {{ e3.textContent = "WOLVES · BIG CATS · RAPTORS"; e3.setAttribute("fill", "#f5f0e6"); }}
          }}
        }}, {t_next:.2f});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["scene2"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (comp_dir / "scene2.html").write_text(html, encoding="utf-8")


def write_scene3(comp_dir: Path, sc: dict[str, Any]) -> None:
    """Scene 3 (25.93 - 41.94s): Hazy futuristic city + Photosynthesis O2 cross-section + O2 monitor."""
    dur = round(sc["duration"] - 0.02, 2)
    t_off = sc["start"]
    t_o2_stop = round(33.12 - t_off, 2)
    t_truth = round(34.86 - t_off, 2)
    t_danger = round(39.18 - t_off, 2)

    html = f"""<template id="scene3-template">
  <div data-composition-id="scene3" data-width="1080" data-height="1920" data-duration="{dur:.2f}">
    <div class="photo-wrap" data-layout-allow-overflow="true">
      <img id="s3-photo" src="assets/media/s3_hazy_city.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <!-- Atmospheric Cross-Section Card (Y: 385..820) -->
      <g transform="translate(90, 385)" data-layout-allow-safe-zone="true">
        <rect width="900" height="420" rx="20" fill="rgba(10, 12, 16, 0.88)" stroke="rgba(232, 184, 75, 0.42)" stroke-width="2" />
        <text x="32" y="48" class="lbl-sm" fill="#e8b84b">PHOTOSYNTHESIS O₂ PRODUCTION</text>
        <text id="s3-prod-state" x="868" y="48" text-anchor="end" class="lbl-sm" fill="#34d399">ACTIVE</text>

        <!-- Atmospheric Horizon & O2 Particle Emitter Container -->
        <line x1="32" y1="340" x2="868" y2="340" stroke="rgba(245, 240, 230, 0.25)" stroke-width="2" />
        <text x="32" y="384" class="lbl-xs" fill="#a1a3a8">EARTH SURFACE</text>
        <text x="868" y="384" text-anchor="end" class="lbl-xs" fill="#38bdf8">O₂ ATMOSPHERE</text>

        <!-- O2 Particles (generated deterministically by JS) -->
        <g id="s3-o2-particles" data-layout-ignore="true"></g>

        <!-- Red Warning X Overlay when photosynthesis halts -->
        <g id="s3-halt-banner" opacity="0">
          <rect x="210" y="155" width="480" height="78" rx="14" fill="rgba(127, 29, 29, 0.92)" stroke="#fb7185" stroke-width="2.5" />
          <text x="450" y="206" text-anchor="middle" class="alert-txt" fill="#ffffff">O₂ PRODUCTION: HALTED</text>
        </g>
      </g>

      <!-- Scientific Nuance Card (Y: 855..1045) -->
      <g transform="translate(90, 855)" data-layout-allow-safe-zone="true">
        <g id="s3-nuance" opacity="0">
          <rect width="900" height="170" rx="18" fill="rgba(12, 14, 18, 0.90)" stroke="#38bdf8" stroke-width="2" />
          <text x="32" y="54" class="lbl-sm" fill="#38bdf8">SCIENTIFIC REALITY CHECK</text>
          <text x="32" y="102" class="card-main" fill="#f5f0e6">Existing 21% O₂ reserves last centuries</text>
          <text x="32" y="142" class="card-sub" fill="#e8b84b">No instant suffocation — slow atmospheric shift</text>
        </g>
      </g>

      <!-- Oxygen Monitor Console (Y: 1085..1365) -->
      <g transform="translate(90, 1085)" data-layout-allow-safe-zone="true">
        <g id="s3-monitor" opacity="0">
          <rect width="900" height="260" rx="20" fill="rgba(10, 12, 16, 0.92)" stroke="#fb7185" stroke-width="2" />
          <text x="32" y="52" class="lbl-sm" fill="#f5f0e6">ATMOSPHERIC MONITOR</text>
          <text id="s3-mon-state" x="868" y="52" text-anchor="end" class="lbl-sm" fill="#e8b84b">DECLINING TREND</text>

          <!-- Pulse Waveform -->
          <path id="s3-wave" d="M 32,155 L 150,155 L 185,110 L 220,195 L 255,155 L 390,155 L 425,115 L 460,192 L 495,155 L 630,155 L 665,120 L 700,188 L 735,155 L 868,155" stroke="#fb7185" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round" />

          <text x="32" y="226" class="lbl-xs" fill="#a1a3a8">O₂ INPUT: 0 GT/YR</text>
          <text x="868" y="226" text-anchor="end" class="lbl-xs" fill="#fb7185">LONG-TERM BALANCE: CRITICAL</text>
        </g>
      </g>
    </svg>

    <style>
      [data-composition-id="scene3"] .photo-wrap {{ position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden; }}
      [data-composition-id="scene3"] #s3-photo {{ width: 1080px; height: 1920px; object-fit: cover; transform-origin: center center; }}
      [data-composition-id="scene3"] .photo-tint {{
        position: absolute; inset: 0;
        background: linear-gradient(180deg, rgba(10,12,16,0.88) 0%, rgba(10,12,16,0.40) 24%, rgba(10,12,16,0.28) 50%, rgba(10,12,16,0.46) 68%, rgba(10,12,16,0.92) 84%, rgba(10,12,16,0.98) 100%);
      }}
      [data-composition-id="scene3"] svg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
      [data-composition-id="scene3"] .lbl-sm {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.04em; }}
      [data-composition-id="scene3"] .lbl-xs {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 700; }}
      [data-composition-id="scene3"] .alert-txt {{ font-family: "Oswald", "Inter", sans-serif; font-size: 38px; font-weight: 700; letter-spacing: 0.05em; }}
      [data-composition-id="scene3"] .card-main {{ font-family: "Inter", sans-serif; font-size: 34px; font-weight: 800; }}
      [data-composition-id="scene3"] .card-sub {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 600; }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const svgNS = "http://www.w3.org/2000/svg";
        const q = (s) => '[data-composition-id="scene3"] ' + s;
        const pGrp = document.querySelector(q("#s3-o2-particles"));
        const tl = gsap.timeline({{ paused: true }});

        tl.fromTo(q("#s3-photo"), {{ scale: 1.0 }}, {{ scale: 1.08, y: -16, duration: {dur:.2f}, ease: "none" }}, 0);

        // 18 rising O2 bubbles with labels that halt at t_o2_stop
        for (let i = 0; i < 18; i++) {{
          const px = 75 + ((i * 46) % 760);
          const g = document.createElementNS(svgNS, "g");
          const c = document.createElementNS(svgNS, "circle");
          c.setAttribute("cx", px);
          c.setAttribute("cy", 315);
          c.setAttribute("r", 26);
          c.setAttribute("fill", "rgba(56, 189, 248, 0.25)");
          c.setAttribute("stroke", "#38bdf8");
          c.setAttribute("stroke-width", "2");
          g.appendChild(c);
          const t = document.createElementNS(svgNS, "text");
          t.setAttribute("x", px);
          t.setAttribute("y", 325);
          t.setAttribute("text-anchor", "middle");
          t.setAttribute("font-family", "Inter, sans-serif");
          t.setAttribute("font-size", "28");
          t.setAttribute("font-weight", "800");
          t.setAttribute("fill", "#e0f2fe");
          t.textContent = "O₂";
          g.appendChild(t);
          pGrp.appendChild(g);

          const st = 0.2 + (i % 6) * 0.65;
          tl.set(g, {{ opacity: 0 }}, 0);
          tl.fromTo(g, {{ y: 0, opacity: 0 }}, {{ y: -55, opacity: 0.92, duration: 0.5, ease: "power1.out" }}, st);
          tl.to(g, {{ y: -210, opacity: 0, duration: 2.3, ease: "power1.in" }}, st + 0.5);
          tl.to(g, {{ opacity: 0, duration: 0.3 }}, {t_o2_stop:.2f});
        }}

        tl.fromTo(q("#s3-halt-banner"), {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.4)" }}, {t_o2_stop:.2f});
        tl.to(q("#s3-prod-state"), {{
          duration: 0.1,
          onComplete: () => {{
            const e = document.querySelector(q("#s3-prod-state"));
            if (e) {{ e.textContent = "COLLAPSED"; e.setAttribute("fill", "#fb7185"); }}
          }},
          onReverseComplete: () => {{
            const e = document.querySelector(q("#s3-prod-state"));
            if (e) {{ e.textContent = "ACTIVE"; e.setAttribute("fill", "#34d399"); }}
          }}
        }}, {t_o2_stop:.2f});

        tl.fromTo(q("#s3-nuance"), {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.38, ease: "power3.out" }}, {t_truth:.2f});
        tl.fromTo(q("#s3-monitor"), {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.38, ease: "power3.out" }}, 1.80);
        tl.fromTo(q("#s3-wave"), {{ strokeDasharray: 1100, strokeDashoffset: 1100 }}, {{ strokeDashoffset: 0, duration: 3.2, ease: "none" }}, 2.00);
        tl.to(q("#s3-mon-state"), {{
          duration: 0.1,
          onComplete: () => {{
            const e = document.querySelector(q("#s3-mon-state"));
            if (e) {{ e.textContent = "DANGEROUS SHIFT"; e.setAttribute("fill", "#fb7185"); }}
          }},
          onReverseComplete: () => {{
            const e = document.querySelector(q("#s3-mon-state"));
            if (e) {{ e.textContent = "DECLINING TREND"; e.setAttribute("fill", "#e8b84b"); }}
          }}
        }}, {t_danger:.2f});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["scene3"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (comp_dir / "scene3.html").write_text(html, encoding="utf-8")


def write_scene4(comp_dir: Path, sc: dict[str, Any]) -> None:
    """Scene 4 (41.96 - 58.95s): Vibrant coral reef grading to lifeless grey + microscopic phytoplankton collapse."""
    dur = round(sc["duration"] - 0.02, 2)
    t_off = sc["start"]
    t_phyto = round(45.12 - t_off, 2)
    t_web = round(49.38 - t_off, 2)
    t_die = round(53.04 - t_off, 2)
    t_fish = round(55.80 - t_off, 2)

    html = f"""<template id="scene4-template">
  <div data-composition-id="scene4" data-width="1080" data-height="1920" data-duration="{dur:.2f}">
    <div class="photo-wrap" data-layout-allow-overflow="true">
      <img id="s4-photo" src="assets/media/s4_coral_reef.jpg" alt="" />
      <div id="s4-abyss-grey"></div>
      <div class="photo-tint"></div>
    </div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <defs>
        <radialGradient id="s4-scope-bg" cx="50%" cy="50%" r="55%">
          <stop offset="0%" stop-color="rgba(14, 58, 76, 0.92)" />
          <stop offset="100%" stop-color="rgba(6, 16, 24, 0.96)" />
        </radialGradient>
      </defs>

      <!-- Microscopic Phytoplankton Magnifier Lens (Y: 420..880) -->
      <g transform="translate(540, 655)">
        <g id="s4-scope-group" opacity="0">
          <circle cx="0" cy="0" r="222" fill="url(#s4-scope-bg)" stroke="#38bdf8" stroke-width="4" />
          <circle cx="0" cy="0" r="196" fill="none" stroke="rgba(56, 189, 248, 0.30)" stroke-width="2" stroke-dasharray="12 10" />
          <!-- Microscopic Phytoplankton Cells (dissolve at t_die) -->
          <g id="s4-cells"></g>
          <text x="0" y="-145" text-anchor="middle" class="scope-lbl" fill="#38bdf8">PHYTOPLANKTON</text>
          <text id="s4-scope-stat" x="0" y="165" text-anchor="middle" class="scope-lbl" fill="#34d399">ACTIVE O₂ SHARE</text>
        </g>
      </g>

      <!-- Marine Food Web Cascade Rows (Y: 965..1365) -->
      <g transform="translate(90, 965)" data-layout-allow-safe-zone="true">
        <g id="s4-row-1" opacity="0">
          <rect x="0" y="0" width="900" height="114" rx="16" fill="rgba(8, 16, 22, 0.90)" stroke="#38bdf8" stroke-width="2" />
          <text x="30" y="48" class="row-k" fill="#38bdf8">01 · MICROSCOPIC BASE</text>
          <text id="s4-r1-st" x="870" y="48" text-anchor="end" class="row-k" fill="#34d399">PRODUCING O₂</text>
          <text x="30" y="90" class="row-v" fill="#f5f0e6">Photosynthetic algae &amp; phytoplankton</text>
        </g>

        <g id="s4-row-2" opacity="0">
          <rect x="0" y="132" width="900" height="114" rx="16" fill="rgba(8, 16, 22, 0.90)" stroke="#e8b84b" stroke-width="2" />
          <text x="30" y="180" class="row-k" fill="#e8b84b">02 · MARINE FOOD WEBS</text>
          <text id="s4-r2-st" x="870" y="180" text-anchor="end" class="row-k" fill="#e8b84b">AT RISK</text>
          <text x="30" y="222" class="row-v" fill="#f5f0e6">Krill, reef fish &amp; pelagic schools</text>
        </g>

        <g id="s4-row-3" opacity="0">
          <rect x="0" y="264" width="900" height="114" rx="16" fill="rgba(8, 16, 22, 0.90)" stroke="#fb7185" stroke-width="2" />
          <text x="30" y="312" class="row-k" fill="#fb7185">03 · APEX OCEAN LIFE</text>
          <text id="s4-r3-st" x="870" y="312" text-anchor="end" class="row-k" fill="#fb7185">THREATENED</text>
          <text x="30" y="354" class="row-v" fill="#f5f0e6">Whales, sharks &amp; ocean ecosystems</text>
        </g>
      </g>
    </svg>

    <style>
      [data-composition-id="scene4"] .photo-wrap {{ position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden; }}
      [data-composition-id="scene4"] #s4-photo {{ width: 1080px; height: 1920px; object-fit: cover; transform-origin: center center; }}
      [data-composition-id="scene4"] #s4-abyss-grey {{
        position: absolute; inset: 0;
        background: rgba(24, 28, 32, 0.84);
        opacity: 0;
      }}
      [data-composition-id="scene4"] .photo-tint {{
        position: absolute; inset: 0;
        background: linear-gradient(180deg, rgba(6,12,18,0.88) 0%, rgba(6,12,18,0.34) 22%, rgba(6,12,18,0.18) 46%, rgba(6,12,18,0.40) 68%, rgba(6,12,18,0.92) 84%, rgba(6,12,18,0.98) 100%);
      }}
      [data-composition-id="scene4"] svg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
      [data-composition-id="scene4"] .scope-lbl {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.06em; }}
      [data-composition-id="scene4"] .row-k {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.04em; }}
      [data-composition-id="scene4"] .row-v {{ font-family: "Inter", sans-serif; font-size: 30px; font-weight: 600; }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const svgNS = "http://www.w3.org/2000/svg";
        const q = (s) => '[data-composition-id="scene4"] ' + s;
        const cellsGrp = document.querySelector(q("#s4-cells"));
        const tl = gsap.timeline({{ paused: true }});

        tl.fromTo(q("#s4-photo"), {{ scale: 1.0 }}, {{ scale: 1.10, duration: {dur:.2f}, ease: "none" }}, 0);

        const coords = [[-85,-55,28],[15,-75,22],[90,-35,26],[-45,35,30],[55,48,24],[-110,15,18],[0,-10,34]];
        coords.forEach(([cx, cy, r], i) => {{
          const g = document.createElementNS(svgNS, "g");
          const c = document.createElementNS(svgNS, "circle");
          c.setAttribute("cx", cx);
          c.setAttribute("cy", cy);
          c.setAttribute("r", r);
          c.setAttribute("fill", "rgba(52, 211, 153, 0.35)");
          c.setAttribute("stroke", "#34d399");
          c.setAttribute("stroke-width", "2.5");
          g.appendChild(c);
          const core = document.createElementNS(svgNS, "circle");
          core.setAttribute("cx", cx);
          core.setAttribute("cy", cy);
          core.setAttribute("r", Math.round(r * 0.4));
          core.setAttribute("fill", "#38bdf8");
          g.appendChild(core);
          cellsGrp.appendChild(g);
          tl.to(g, {{ x: (i % 2 === 0 ? 12 : -12), y: (i % 3 === 0 ? -10 : 10), duration: 7.0, ease: "sine.inOut" }}, 0.8);
          tl.to(g, {{ opacity: 0, scale: 0.4, duration: 0.7, ease: "power2.in" }}, {t_die:.2f} + i * 0.12);
        }});

        tl.fromTo(q("#s4-scope-group"), {{ opacity: 0, scale: 0.86 }}, {{ opacity: 1, scale: 1.0, duration: 0.45, ease: "back.out(1.2)" }}, {t_phyto:.2f});
        tl.fromTo(q("#s4-row-1"), {{ opacity: 0, x: -24 }}, {{ opacity: 1, x: 0, duration: 0.32, ease: "power3.out" }}, {t_phyto:.2f});
        tl.fromTo(q("#s4-row-2"), {{ opacity: 0, x: -24 }}, {{ opacity: 1, x: 0, duration: 0.32, ease: "power3.out" }}, {t_web:.2f});
        tl.fromTo(q("#s4-row-3"), {{ opacity: 0, x: -24 }}, {{ opacity: 1, x: 0, duration: 0.32, ease: "power3.out" }}, {t_fish:.2f});

        // Ocean transitions to dark lifeless grey
        tl.to(q("#s4-abyss-grey"), {{ opacity: 1, duration: 3.4, ease: "power1.inOut" }}, {t_die:.2f});
        tl.to(q("#s4-scope-stat"), {{
          duration: 0.1,
          onComplete: () => {{
            const s = document.querySelector(q("#s4-scope-stat"));
            const r1 = document.querySelector(q("#s4-r1-st"));
            if (s) {{ s.textContent = "0% · COLLAPSED"; s.setAttribute("fill", "#fb7185"); }}
            if (r1) {{ r1.textContent = "WIPED OUT"; r1.setAttribute("fill", "#fb7185"); }}
          }},
          onReverseComplete: () => {{
            const s = document.querySelector(q("#s4-scope-stat"));
            const r1 = document.querySelector(q("#s4-r1-st"));
            if (s) {{ s.textContent = "ACTIVE O₂ SHARE"; s.setAttribute("fill", "#34d399"); }}
            if (r1) {{ r1.textContent = "PRODUCING O₂"; r1.setAttribute("fill", "#34d399"); }}
          }}
        }}, {t_die:.2f});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["scene4"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (comp_dir / "scene4.html").write_text(html, encoding="utf-8")


def write_scene5(comp_dir: Path, sc: dict[str, Any]) -> None:
    """Scene 5 (58.97 - 77.44s): Abandoned street + Emergency broadcast + 4-sector civilization grid."""
    dur = round(sc["duration"] - 0.02, 2)
    t_off = sc["start"]
    t_crops = round(61.80 - t_off, 2)
    t_live = round(62.86 - t_off, 2)
    t_chaos = round(64.64 - t_off, 2)
    t_ind = round(68.78 - t_off, 2)
    t_crisis = round(73.50 - t_off, 2)

    html = f"""<template id="scene5-template">
  <div data-composition-id="scene5" data-width="1080" data-height="1920" data-duration="{dur:.2f}">
    <div class="photo-wrap" data-layout-allow-overflow="true">
      <img id="s5-photo" src="assets/media/s5_abandoned_city.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <!-- Emergency Broadcast Ticker (Y: 375..455) -->
      <g transform="translate(90, 375)" data-layout-allow-safe-zone="true">
        <rect width="900" height="74" rx="14" fill="rgba(127, 29, 29, 0.90)" stroke="#fb7185" stroke-width="2" />
        <circle id="s5-rec-dot" cx="38" cy="37" r="10" fill="#fb7185" />
        <text x="64" y="47" class="lbl-sm" fill="#ffffff">EMERGENCY BROADCAST · GLOBAL SUPPLY SHOCK</text>
      </g>

      <!-- 2x2 Dependency Collapse Grid (Y: 540..1020) -->
      <g transform="translate(90, 540)" data-layout-allow-safe-zone="true">
        <g id="s5-card-1" opacity="0">
          <rect x="0" y="0" width="435" height="215" rx="18" fill="rgba(12, 12, 14, 0.90)" stroke="#fb7185" stroke-width="2" />
          <text x="28" y="54" class="lbl-sm" fill="#fb7185">01 · CROPS</text>
          <text x="28" y="114" class="big-stat" fill="#f5f0e6">HARVEST: 0%</text>
          <text x="28" y="168" class="sub-txt" fill="#a1a3a8">Wheat, rice &amp; corn vanish</text>
        </g>

        <g id="s5-card-2" opacity="0">
          <rect x="465" y="0" width="435" height="215" rx="18" fill="rgba(12, 12, 14, 0.90)" stroke="#fb7185" stroke-width="2" />
          <text x="493" y="54" class="lbl-sm" fill="#fb7185">02 · LIVESTOCK</text>
          <text x="493" y="114" class="big-stat" fill="#f5f0e6">COLLAPSED</text>
          <text x="493" y="168" class="sub-txt" fill="#a1a3a8">Zero feed for global herds</text>
        </g>

        <g id="s5-card-3" opacity="0">
          <rect x="0" y="245" width="435" height="215" rx="18" fill="rgba(12, 12, 14, 0.90)" stroke="#e8b84b" stroke-width="2" />
          <text x="28" y="299" class="lbl-sm" fill="#e8b84b">03 · MATERIALS</text>
          <text x="28" y="359" class="big-stat" fill="#f5f0e6">COTTON &amp; TIMBER</text>
          <text x="28" y="413" class="sub-txt" fill="#a1a3a8">Supply chains severed</text>
        </g>

        <g id="s5-card-4" opacity="0">
          <rect x="465" y="245" width="435" height="215" rx="18" fill="rgba(12, 12, 14, 0.90)" stroke="#e8b84b" stroke-width="2" />
          <text x="493" y="299" class="lbl-sm" fill="#e8b84b">04 · HEALTH</text>
          <text x="493" y="359" class="big-stat" fill="#f5f0e6">MEDICINES</text>
          <text x="493" y="413" class="sub-txt" fill="#a1a3a8">Plant-derived drugs halted</text>
        </g>
      </g>

      <!-- Societal Stability Meter (Y: 1170..1360) -->
      <g transform="translate(90, 1170)" data-layout-allow-safe-zone="true">
        <g id="s5-meter" opacity="0">
          <rect width="900" height="175" rx="18" fill="rgba(12, 12, 14, 0.92)" stroke="rgba(251, 113, 133, 0.55)" stroke-width="2" />
          <text x="32" y="54" class="lbl-sm" fill="#f5f0e6">ECONOMIC &amp; SOCIAL STABILITY</text>
          <text id="s5-stab-txt" x="868" y="54" text-anchor="end" class="lbl-sm" fill="#fb7185">MASS MIGRATION</text>
          <rect x="32" y="84" width="836" height="22" rx="11" fill="rgba(245, 240, 230, 0.12)" />
          <rect id="s5-stab-bar" x="32" y="84" width="836" height="22" rx="11" fill="#fb7185" />
          <text x="32" y="146" class="sub-txt" fill="#d1d5db">Food shortages → Economic chaos &amp; conflict</text>
        </g>
      </g>
    </svg>

    <style>
      [data-composition-id="scene5"] .photo-wrap {{ position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden; }}
      [data-composition-id="scene5"] #s5-photo {{ width: 1080px; height: 1920px; object-fit: cover; transform-origin: center center; }}
      [data-composition-id="scene5"] .photo-tint {{
        position: absolute; inset: 0;
        background: linear-gradient(180deg, rgba(10,10,12,0.90) 0%, rgba(10,10,12,0.44) 24%, rgba(10,10,12,0.28) 50%, rgba(10,10,12,0.48) 68%, rgba(10,10,12,0.92) 84%, rgba(10,10,12,0.98) 100%);
      }}
      [data-composition-id="scene5"] svg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
      [data-composition-id="scene5"] .lbl-sm {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.04em; }}
      [data-composition-id="scene5"] .big-stat {{ font-family: "Oswald", "Inter", sans-serif; font-size: 42px; font-weight: 700; letter-spacing: 0.03em; }}
      [data-composition-id="scene5"] .sub-txt {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 500; }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        const q = (s) => '[data-composition-id="scene5"] ' + s;

        tl.fromTo(q("#s5-photo"), {{ scale: 1.0 }}, {{ scale: 1.08, x: 16, duration: {dur:.2f}, ease: "none" }}, 0);
        // Flickering emergency dot
        for (let t = 0.2; t < {dur:.2f} - 0.5; t += 1.0) {{
          tl.to(q("#s5-rec-dot"), {{ opacity: 0.2, duration: 0.35 }}, t);
          tl.to(q("#s5-rec-dot"), {{ opacity: 1.0, duration: 0.35 }}, t + 0.5);
        }}

        tl.fromTo(q("#s5-card-1"), {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.30, ease: "back.out(1.3)" }}, {t_crops:.2f});
        tl.fromTo(q("#s5-card-2"), {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.30, ease: "back.out(1.3)" }}, {t_live:.2f});
        tl.fromTo(q("#s5-meter"), {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, {t_chaos:.2f});
        tl.fromTo(q("#s5-stab-bar"), {{ scaleX: 0.72, transformOrigin: "left center" }}, {{ scaleX: 0.12, duration: 8.5, ease: "power1.inOut" }}, {t_chaos:.2f});
        tl.fromTo(q("#s5-card-3"), {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.30, ease: "back.out(1.3)" }}, {t_ind:.2f});
        tl.fromTo(q("#s5-card-4"), {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.30, ease: "back.out(1.3)" }}, {t_ind + 1.1:.2f});
        tl.to(q("#s5-stab-txt"), {{
          duration: 0.1,
          onComplete: () => {{
            const e = document.querySelector(q("#s5-stab-txt"));
            if (e) e.textContent = "SURVIVAL CRISIS";
          }},
          onReverseComplete: () => {{
            const e = document.querySelector(q("#s5-stab-txt"));
            if (e) e.textContent = "MASS MIGRATION";
          }}
        }}, {t_crisis:.2f});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["scene5"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (comp_dir / "scene5.html").write_text(html, encoding="utf-8")


def write_scene6(comp_dir: Path, sc: dict[str, Any]) -> None:
    """Scene 6 (77.46 - 96.40s): Scorched orange wasteland + CO2 Earth ring + 3D Soil Root Erosion Cutaway."""
    dur = round(sc["duration"] - 0.02, 2)
    t_off = sc["start"]
    t_clim = round(83.02 - t_off, 2)
    t_soil = round(88.34 - t_off, 2)
    t_harsh = round(92.44 - t_off, 2)

    html = f"""<template id="scene6-template">
  <div data-composition-id="scene6" data-width="1080" data-height="1920" data-duration="{dur:.2f}">
    <div class="photo-wrap" data-layout-allow-overflow="true">
      <img id="s6-photo" src="assets/media/s6_orange_wasteland.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <!-- CO2 Carbon Sink Loss Card (Y: 385..825) -->
      <g transform="translate(90, 385)" data-layout-allow-safe-zone="true">
        <rect width="900" height="425" rx="20" fill="rgba(16, 10, 8, 0.88)" stroke="rgba(245, 158, 11, 0.50)" stroke-width="2" />
        <text x="32" y="48" class="lbl-sm" fill="#f59e0b">CARBON SINK LOSS · CO₂ BUILDUP</text>
        <text id="s6-co2-stat" x="868" y="48" text-anchor="end" class="lbl-sm" fill="#fb7185">RISING</text>

        <!-- Earth + Thickening Heat-Trap CO2 Ring -->
        <g transform="translate(220, 235)">
          <circle id="s6-co2-halo" cx="0" cy="0" r="142" fill="none" stroke="rgba(245, 158, 11, 0.35)" stroke-width="18" />
          <circle cx="0" cy="0" r="102" fill="#431407" stroke="#f59e0b" stroke-width="3" />
          <path d="M -60,-40 C -20,-65 25,-30 10,15 C -15,40 -55,20 -60,-40 Z" fill="#9a3412" />
          <path d="M 30,-50 C 75,-45 85,15 55,50 C 25,55 15,15 30,-50 Z" fill="#7c2d12" />
          <g id="s6-co2-dots"></g>
        </g>

        <!-- Right Telemetry Bars -->
        <text x="440" y="138" class="lbl-xs" fill="#f5f0e6">CO₂ ACCUMULATION</text>
        <rect x="440" y="156" width="420" height="20" rx="10" fill="rgba(245, 240, 230, 0.12)" />
        <rect id="s6-co2-bar" x="440" y="156" width="420" height="20" rx="10" fill="#f59e0b" />

        <text x="440" y="232" class="lbl-xs" fill="#f5f0e6">CLIMATE &amp; BIODIVERSITY</text>
        <rect x="440" y="250" width="420" height="20" rx="10" fill="rgba(245, 240, 230, 0.12)" />
        <rect id="s6-bio-bar" x="440" y="250" width="420" height="20" rx="10" fill="#fb7185" />

        <text id="s6-note" x="440" y="330" class="lbl-xs" fill="#e8b84b">Natural carbon sinks: GONE</text>
      </g>

      <!-- 3D Soil & Root Erosion Cutaway Card (Y: 865..1345) -->
      <g transform="translate(90, 865)" data-layout-allow-safe-zone="true">
        <g id="s6-soil-card" opacity="0">
          <rect width="900" height="465" rx="20" fill="rgba(16, 10, 8, 0.90)" stroke="rgba(251, 113, 133, 0.45)" stroke-width="2" />
          <text x="32" y="48" class="lbl-sm" fill="#fb7185">3D SOIL CUTAWAY · ROOT EROSION</text>
          <text id="s6-soil-stat" x="868" y="48" text-anchor="end" class="lbl-sm" fill="#e8b84b">ANCHOR LOST</text>

          <!-- Topsoil & Subsoil Strata -->
          <polygon points="60,120 840,120 868,175 32,175" fill="#573923" stroke="#926341" stroke-width="2" />
          <rect x="32" y="175" width="836" height="190" rx="6" fill="#2d1a0f" stroke="#573923" stroke-width="2" />

          <!-- Branching Tree Roots That Retract / Disappear -->
          <g id="s6-roots">
            <path d="M 450,145 L 450,245 M 450,185 L 330,260 M 450,205 L 575,275 M 330,260 L 250,320 M 450,245 L 420,335 M 575,275 L 650,330" stroke="#d97706" stroke-width="6" fill="none" stroke-linecap="round" />
          </g>

          <!-- Topsoil Fracture Lines + Wind Dust -->
          <path id="s6-soil-crack" d="M 180,145 L 310,160 L 450,140 L 620,162 L 750,142" stroke="#1c1917" stroke-width="4" fill="none" />
          <text x="32" y="418" class="lbl-xs" fill="#f5f0e6">Roots vanish → Topsoil fractures &amp; erodes into dust</text>
        </g>
      </g>
    </svg>

    <style>
      [data-composition-id="scene6"] .photo-wrap {{ position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden; }}
      [data-composition-id="scene6"] #s6-photo {{ width: 1080px; height: 1920px; object-fit: cover; transform-origin: center center; }}
      [data-composition-id="scene6"] .photo-tint {{
        position: absolute; inset: 0;
        background: linear-gradient(180deg, rgba(16,10,8,0.88) 0%, rgba(16,10,8,0.42) 24%, rgba(16,10,8,0.28) 50%, rgba(16,10,8,0.48) 68%, rgba(16,10,8,0.92) 84%, rgba(16,10,8,0.98) 100%);
      }}
      [data-composition-id="scene6"] svg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
      [data-composition-id="scene6"] .lbl-sm {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.04em; }}
      [data-composition-id="scene6"] .lbl-xs {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 600; }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const svgNS = "http://www.w3.org/2000/svg";
        const q = (s) => '[data-composition-id="scene6"] ' + s;
        const dotsGrp = document.querySelector(q("#s6-co2-dots"));
        const tl = gsap.timeline({{ paused: true }});

        // Cinematic pullback on desert wasteland
        tl.fromTo(q("#s6-photo"), {{ scale: 1.10 }}, {{ scale: 1.0, duration: {dur:.2f}, ease: "none" }}, 0);

        for (let i = 0; i < 14; i++) {{
          const ang = (i / 14) * Math.PI * 2;
          const r = 135 + (i % 2) * 18;
          const c = document.createElementNS(svgNS, "circle");
          c.setAttribute("cx", Math.round(Math.cos(ang) * r));
          c.setAttribute("cy", Math.round(Math.sin(ang) * r));
          c.setAttribute("r", 8);
          c.setAttribute("fill", "#fb923c");
          c.setAttribute("opacity", "0");
          dotsGrp.appendChild(c);
          tl.to(c, {{ opacity: 0.92, duration: 0.6 }}, 0.4 + i * 0.35);
        }}

        tl.fromTo(q("#s6-co2-bar"), {{ scaleX: 0.25, transformOrigin: "left center" }}, {{ scaleX: 1.0, duration: 8.0, ease: "power1.inOut" }}, 0.5);
        tl.fromTo(q("#s6-bio-bar"), {{ scaleX: 0.78, transformOrigin: "left center" }}, {{ scaleX: 0.14, duration: 7.5, ease: "power1.inOut" }}, {t_clim:.2f});
        tl.to(q("#s6-co2-halo"), {{ strokeWidth: 32, stroke: "rgba(251, 113, 133, 0.55)", duration: 6.0 }}, 2.0);

        tl.fromTo(q("#s6-soil-card"), {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 1.4);
        // Roots disappear & soil cracks when narrator reaches soil/roots
        tl.to(q("#s6-roots"), {{ opacity: 0, y: -12, duration: 1.4, ease: "power2.in" }}, {t_soil:.2f});
        tl.fromTo(q("#s6-soil-crack"), {{ strokeDasharray: 650, strokeDashoffset: 650 }}, {{ strokeDashoffset: 0, duration: 1.2, ease: "power2.out" }}, {t_soil + 0.3:.2f});

        tl.to(q("#s6-co2-stat"), {{
          duration: 0.1,
          onComplete: () => {{
            const n = document.querySelector(q("#s6-note"));
            if (n) n.textContent = "Harsher, uninhabitable climate";
          }},
          onReverseComplete: () => {{
            const n = document.querySelector(q("#s6-note"));
            if (n) n.textContent = "Natural carbon sinks: GONE";
          }}
        }}, {t_harsh:.2f});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["scene6"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (comp_dir / "scene6.html").write_text(html, encoding="utf-8")


def write_scene7(comp_dir: Path, sc: dict[str, Any]) -> None:
    """Scene 7 (96.42 - 116.18s): Dark -> Seedling through cracked soil -> Sunlit forest -> NO PLANTS. NO FUTURE."""
    dur = round(sc["duration"], 2)
    t_off = sc["start"]
    t_seed = round(97.78 - t_off, 2)
    t_forest = round(107.40 - t_off, 2)
    t_final = round(113.55 - t_off, 2)

    html = f"""<template id="scene7-template">
  <div data-composition-id="scene7" data-width="1080" data-height="1920" data-duration="{dur:.2f}">
    <!-- Shot A: Tiny Green Seedling in Cracked Soil -->
    <div id="s7-seed-wrap" class="photo-wrap" data-layout-allow-overflow="true" style="opacity:0;">
      <img id="s7-seed-img" class="photo-img" src="assets/media/s7_seedling_hope.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <!-- Shot B: Thriving Sunlit Forest Valley -->
    <div id="s7-forest-wrap" class="photo-wrap" data-layout-allow-overflow="true" style="opacity:0;">
      <img id="s7-forest-img" class="photo-img" src="assets/media/s7_sunlit_forest.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <!-- Final Emotional End Card Backdrop (113.55s - end) -->
    <div id="s7-end-scrim"></div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <!-- Hopeful Pillars Strip (Y: 385..475, outer wrapper keeps translate intact) -->
      <g transform="translate(90, 385)" data-layout-allow-safe-zone="true">
        <g id="s7-pillars" opacity="0">
          <rect width="900" height="84" rx="14" fill="rgba(8, 14, 11, 0.84)" stroke="rgba(52, 211, 153, 0.48)" stroke-width="1.5" />
          <text x="150" y="53" text-anchor="middle" class="pil-txt" fill="#34d399">FOOD</text>
          <text x="450" y="53" text-anchor="middle" class="pil-txt" fill="#e8b84b">CLIMATE</text>
          <text x="750" y="53" text-anchor="middle" class="pil-txt" fill="#38bdf8">OXYGEN</text>
        </g>
      </g>

      <!-- Closing Emotional End Card (Y: 680..1240, outer wrapper keeps translate intact) -->
      <g transform="translate(540, 930)" data-layout-allow-safe-zone="true">
        <g id="s7-closing" opacity="0">
          <rect x="-410" y="-235" width="820" height="470" rx="28" fill="rgba(8, 14, 11, 0.90)" stroke="rgba(52, 211, 153, 0.65)" stroke-width="2.5" />
          <text x="0" y="-92" text-anchor="middle" class="end-hero" fill="#f5f0e6">NO PLANTS.</text>
          <text x="0" y="-8" text-anchor="middle" class="end-hero" fill="#34d399">NO FUTURE.</text>
          <line x1="-180" y1="36" x2="180" y2="36" stroke="rgba(232, 184, 75, 0.6)" stroke-width="2" />
          <text x="0" y="102" text-anchor="middle" class="end-sub" fill="#e8b84b">Protect the green. Protect life.</text>
          <rect x="-360" y="142" width="720" height="58" rx="29" fill="rgba(52, 211, 153, 0.16)" stroke="#34d399" stroke-width="1.5" />
          <text x="0" y="181" text-anchor="middle" class="end-cta" fill="#f5f0e6">FOLLOW FOR MORE MIND-BENDING SCIENCE</text>
        </g>
      </g>
    </svg>

    <style>
      [data-composition-id="scene7"] .photo-wrap {{ position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden; }}
      [data-composition-id="scene7"] .photo-img {{ width: 1080px; height: 1920px; object-fit: cover; transform-origin: center center; }}
      [data-composition-id="scene7"] .photo-tint {{
        position: absolute; inset: 0;
        background: linear-gradient(180deg, rgba(6,10,8,0.88) 0%, rgba(6,10,8,0.34) 22%, rgba(6,10,8,0.14) 46%, rgba(6,10,8,0.36) 68%, rgba(6,10,8,0.92) 84%, rgba(6,10,8,0.98) 100%);
      }}
      [data-composition-id="scene7"] #s7-end-scrim {{
        position: absolute; inset: 0;
        background: radial-gradient(circle at 50% 48%, rgba(16, 42, 30, 0.52) 0%, rgba(6, 10, 8, 0.88) 78%);
        opacity: 0;
      }}
      [data-composition-id="scene7"] svg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
      [data-composition-id="scene7"] .pil-txt {{ font-family: "Oswald", "Inter", sans-serif; font-size: 36px; font-weight: 700; letter-spacing: 0.08em; }}
      [data-composition-id="scene7"] .end-hero {{ font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 86px; font-weight: 700; letter-spacing: 0.04em; }}
      [data-composition-id="scene7"] .end-sub {{ font-family: "Inter", sans-serif; font-size: 38px; font-weight: 700; }}
      [data-composition-id="scene7"] .end-cta {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.06em; }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        const q = (s) => '[data-composition-id="scene7"] ' + s;

        // Completely dark start (0..t_seed), then seedling emerges into sunbeam
        tl.to(q("#s7-seed-wrap"), {{ opacity: 1, duration: 0.85, ease: "power2.out" }}, {t_seed:.2f});
        tl.fromTo(q("#s7-seed-img"), {{ scale: 1.0 }}, {{ scale: 1.09, duration: 10.5, ease: "none" }}, {t_seed:.2f});
        tl.fromTo(q("#s7-pillars"), {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 5.20);

        // Transition to sunlit emerald forest valley
        tl.to(q("#s7-forest-wrap"), {{ opacity: 1, duration: 1.1, ease: "power2.inOut" }}, {t_forest:.2f});
        tl.fromTo(q("#s7-forest-img"), {{ scale: 1.0 }}, {{ scale: 1.07, duration: 8.5, ease: "none" }}, {t_forest:.2f});

        // Final title card at t_final
        tl.to(q("#s7-pillars"), {{ opacity: 0, duration: 0.25 }}, {t_final - 0.15:.2f});
        tl.to(q("#s7-end-scrim"), {{ opacity: 1, duration: 0.45, ease: "power2.out" }}, {t_final:.2f});
        tl.fromTo(q("#s7-closing"), {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1.0, duration: 0.45, ease: "back.out(1.2)" }}, {t_final:.2f});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["scene7"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (comp_dir / "scene7.html").write_text(html, encoding="utf-8")


def write_captions(comp_dir: Path, beats: list[dict[str, Any]]) -> None:
    beats_json = json.dumps(beats, ensure_ascii=False)
    html = f"""<template id="captions-template">
  <div data-composition-id="captions" data-width="1080" data-height="1920" data-duration="{TOTAL_DURATION:.2f}">
    <div id="caption-stage" data-layout-allow-safe-zone="true"></div>
    <style>
      [data-composition-id="captions"] #caption-stage {{
        position: absolute;
        top: 1455px;
        left: 90px;
        width: 900px;
        height: 170px;
        display: flex;
        align-items: center;
        justify-content: center;
      }}
      [data-composition-id="captions"] .caption-line {{
        position: absolute;
        max-width: 880px;
        text-align: center;
        opacity: 0;
        visibility: hidden;
      }}
      [data-composition-id="captions"] .cap-word {{
        display: inline-block;
        font-family: "Oswald", "League Gothic", "Inter", sans-serif;
        font-size: 62px;
        font-weight: 700;
        line-height: 1.08;
        letter-spacing: 0.03em;
        text-transform: uppercase;
        margin: 0 9px;
        color: rgba(245, 240, 230, 0.56);
        text-shadow: 0 6px 24px rgba(0, 0, 0, 0.96);
      }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const CAPTION_BEATS = {beats_json};
        const tl = gsap.timeline({{ paused: true }});
        const stage = document.querySelector('[data-composition-id="captions"] #caption-stage');

        CAPTION_BEATS.forEach((beat) => {{
          const line = document.createElement("div");
          line.className = "caption-line";
          const spans = beat.words.map((w) => {{
            const sp = document.createElement("span");
            sp.className = "cap-word";
            sp.textContent = w.text;
            line.appendChild(sp);
            return {{ el: sp, word: w }};
          }});
          stage.appendChild(line);

          tl.set(line, {{ visibility: "visible", opacity: 0, y: 10 }}, beat.start);
          tl.to(line, {{ opacity: 1, y: 0, duration: 0.09, ease: "power2.out" }}, beat.start);
          spans.forEach(({{ el, word }}) => {{
            tl.set(el, {{ color: word.accent ? "#e8b84b" : "#f5f0e6" }}, word.start);
          }});
          const fadeOutAt = Math.max(beat.start + 0.09, beat.end - 0.07);
          tl.to(line, {{ opacity: 0, y: -4, duration: 0.07, ease: "power2.in" }}, fadeOutAt);
          tl.set(line, {{ visibility: "hidden" }}, beat.end);
        }});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["captions"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (comp_dir / "captions.html").write_text(html, encoding="utf-8")


def write_transitions(comp_dir: Path, scenes: list[dict[str, Any]]) -> None:
    s2 = round(scenes[1]["start"], 2)
    s3 = round(scenes[2]["start"], 2)
    s4 = round(scenes[3]["start"], 2)
    s5 = round(scenes[4]["start"], 2)
    s6 = round(scenes[5]["start"], 2)
    s7 = round(scenes[6]["start"], 2)

    html = f"""<template id="transitions-template">
  <div data-composition-id="transitions" data-width="1080" data-height="1920" data-duration="{TOTAL_DURATION:.2f}">
    <div id="bloom-overlay"></div>
    <div id="flash-overlay"></div>
    <div id="glitch-bar"></div>
    <style>
      [data-composition-id="transitions"] #bloom-overlay {{
        position: absolute; inset: 0;
        background: radial-gradient(circle at 50% 50%, rgba(255, 229, 153, 0.90) 0%, rgba(232, 184, 75, 0.45) 38%, rgba(8, 10, 9, 0) 76%);
        opacity: 0;
      }}
      [data-composition-id="transitions"] #flash-overlay {{
        position: absolute; inset: 0;
        background: #f5f0e6;
        opacity: 0;
      }}
      [data-composition-id="transitions"] #glitch-bar {{
        position: absolute;
        left: 0; width: 1080px; top: 640px; height: 95px;
        background: rgba(251, 113, 133, 0.42);
        opacity: 0;
      }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        const flashEl = '[data-composition-id="transitions"] #flash-overlay';
        const bloomEl = '[data-composition-id="transitions"] #bloom-overlay';
        const glitchEl = '[data-composition-id="transitions"] #glitch-bar';

        function flash(t, peak) {{
          tl.to(flashEl, {{ opacity: peak, duration: 0.04, ease: "none" }}, t);
          tl.to(flashEl, {{ opacity: 0, duration: 0.12, ease: "power2.out" }}, t + 0.04);
        }}

        // T1 flashes on "Gone." smash cut and major scene impacts
        flash(7.12, 0.28);
        flash({s2:.2f}, 0.22);
        flash({s3:.2f}, 0.22);
        flash({s4:.2f}, 0.22);

        // Broadcast glitch flash into Scene 5
        flash({s5:.2f}, 0.24);
        tl.set(glitchEl, {{ opacity: 0.75, y: 0 }}, {s5 - 0.04:.2f});
        tl.set(glitchEl, {{ y: -240, opacity: 0.55 }}, {s5:.2f});
        tl.set(glitchEl, {{ opacity: 0 }}, {s5 + 0.08:.2f});

        flash({s6:.2f}, 0.24);

        // T2 warm bloom on Scene 7 sunrise & closing title hit
        tl.to(bloomEl, {{ opacity: 0.44, duration: 0.22, ease: "power2.in" }}, {s7 + 1.15:.2f});
        tl.to(bloomEl, {{ opacity: 0, duration: 0.45, ease: "power3.out" }}, {s7 + 1.37:.2f});
        flash(113.55, 0.24);

        window.__timelines = window.__timelines || {{}};
        window.__timelines["transitions"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (comp_dir / "transitions.html").write_text(html, encoding="utf-8")


def main() -> None:
    root_dir = Path(__file__).resolve().parent.parent
    comp_dir = root_dir / "compositions"
    comp_dir.mkdir(parents=True, exist_ok=True)

    timing = json.loads((root_dir / "assets" / "captions" / "scene_timing.json").read_text(encoding="utf-8"))
    scenes = timing["scenes"]
    transcript = json.loads((root_dir / "assets" / "captions" / "transcript.json").read_text(encoding="utf-8"))
    beats = build_caption_beats(transcript)

    write_index(root_dir, scenes)
    write_backdrop(comp_dir)
    write_badges(comp_dir, scenes)
    write_scene1(comp_dir, scenes[0])
    write_scene2(comp_dir, scenes[1])
    write_scene3(comp_dir, scenes[2])
    write_scene4(comp_dir, scenes[3])
    write_scene5(comp_dir, scenes[4])
    write_scene6(comp_dir, scenes[5])
    write_scene7(comp_dir, scenes[6])
    write_captions(comp_dir, beats)
    write_transitions(comp_dir, scenes)
    print(f"Built HyperFrames composition in {root_dir} ({len(scenes)} scenes, {len(beats)} caption beats)")


if __name__ == "__main__":
    main()
