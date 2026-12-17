#!/usr/bin/env python3
"""Generate rich full-height 1080x1920 HyperFrames composition for 'What happens when AI predicts my 2027?'."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

TOTAL_DURATION = 46.50

HIGHLIGHT_TOKENS = {
    "ai",
    "search",
    "message",
    "habit",
    "three",
    "years",
    "predict",
    "2027",
    "10,000",
    "10",
    "000",
    "futures",
    "82%",
    "82",
    "loop",
    "screen",
    "time",
    "burnout",
    "goals",
    "chilling",
    "choosing",
    "autopilot",
    "counter-experiment",
    "counter",
    "predicted",
    "distraction",
    "opposite",
    "move",
    "94%",
    "94",
    "collapsed",
    "pure",
    "noise",
    "destiny",
    "defaults",
    "break",
    "one",
    "algorithm",
    "blind",
}


def clean_token(word: str) -> str:
    return re.sub(r"^[^\w]+|[^\w%-]+$", "", word.lower())


def group_caption_beats(transcript: dict[str, Any]) -> list[dict[str, Any]]:
    """Group Whisper words into tight 1-3 word non-overlapping caption beats."""
    all_words: list[dict[str, Any]] = []
    for seg in transcript["segments"]:
        for w in seg["words"]:
            text = w["word"].strip()
            if not text:
                continue
            if all_words and (text.startswith((",", "%", "-")) or text in {"%", ","}):
                all_words[-1]["text"] += text
                all_words[-1]["end"] = float(w["end"])
            else:
                all_words.append(
                    {
                        "text": text,
                        "start": float(w["start"]),
                        "end": float(w["end"]),
                    }
                )

    beats: list[dict[str, Any]] = []
    buf: list[dict[str, Any]] = []

    for i, w in enumerate(all_words):
        buf.append(w)
        chars = sum(len(x["text"]) + 1 for x in buf)
        ends_punct = w["text"].endswith((".", ",", "—", "!", "?"))
        next_gap = (all_words[i + 1]["start"] - w["end"]) if i + 1 < len(all_words) else 1.0

        should_flush = False
        if len(buf) >= 3:
            should_flush = True
        elif len(buf) >= 2 and (ends_punct or next_gap > 0.24 or chars >= 16):
            should_flush = True
        elif chars >= 20:
            should_flush = True

        if should_flush:
            beats.append({"words": buf})
            buf = []

    if buf:
        if len(buf) == 1 and beats and len(beats[-1]["words"]) < 3:
            beats[-1]["words"].extend(buf)
        else:
            beats.append({"words": buf})

    out: list[dict[str, Any]] = []
    for idx, b in enumerate(beats):
        w_start = b["words"][0]["start"]
        w_end = b["words"][-1]["end"]
        next_start = beats[idx + 1]["words"][0]["start"] if idx + 1 < len(beats) else 43.62
        disp_end = min(w_end + 0.16, next_start - 0.03)
        if disp_end <= w_start:
            disp_end = max(w_start + 0.10, next_start - 0.01)
        out.append(
            {
                "id": idx,
                "start": round(w_start, 3),
                "end": round(disp_end, 3),
                "words": [
                    {
                        "text": x["text"],
                        "start": round(x["start"], 3),
                        "end": round(x["end"], 3),
                        "accent": clean_token(x["text"]) in HIGHLIGHT_TOKENS,
                    }
                    for x in b["words"]
                ],
            }
        )
    return out


def build_index_html() -> str:
    return f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>What Happens When AI Predicts My 2027?</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: #060712;
        font-family: "Inter", sans-serif;
      }}
      #root {{
        position: relative;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: radial-gradient(circle at 50% 48%, rgba(61, 84, 150, 0.24) 0%, #060712 62%, #0c101d 100%);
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

      <div id="backdrop-layer" class="clip" data-composition-id="backdrop" data-composition-src="compositions/backdrop.html" data-start="0" data-duration="{TOTAL_DURATION:.2f}" data-track-index="1"></div>
      <div id="scene1-layer" class="clip" data-composition-id="scene1" data-composition-src="compositions/scene1.html" data-start="0" data-duration="6.90" data-track-index="2"></div>
      <div id="scene2-layer" class="clip" data-composition-id="scene2" data-composition-src="compositions/scene2.html" data-start="6.95" data-duration="10.00" data-track-index="2"></div>
      <div id="scene3-layer" class="clip" data-composition-id="scene3" data-composition-src="compositions/scene3.html" data-start="17.00" data-duration="7.00" data-track-index="2"></div>
      <div id="scene4-layer" class="clip" data-composition-id="scene4" data-composition-src="compositions/scene4.html" data-start="24.05" data-duration="10.65" data-track-index="2"></div>
      <div id="scene5-layer" class="clip" data-composition-id="scene5" data-composition-src="compositions/scene5.html" data-start="34.75" data-duration="11.75" data-track-index="2"></div>
      <div id="badges-layer" class="clip" data-composition-id="badges" data-composition-src="compositions/badges.html" data-start="0" data-duration="43.65" data-track-index="3"></div>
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


def build_backdrop_html() -> str:
    return f"""<template id="backdrop-template">
  <div data-composition-id="backdrop" data-width="1080" data-height="1920" data-duration="{TOTAL_DURATION:.2f}">
    <svg id="ambient-stars" viewBox="0 0 1080 1920" width="1080" height="1920" data-layout-allow-overflow="true"></svg>
    <svg id="hud-frame" viewBox="0 0 1080 1920" width="1080" height="1920" data-layout-ignore="true">
      <defs>
        <linearGradient id="spineGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#8fc4ee" stop-opacity="0" />
          <stop offset="25%" stop-color="#8fc4ee" stop-opacity="0.18" />
          <stop offset="75%" stop-color="#b59bff" stop-opacity="0.18" />
          <stop offset="100%" stop-color="#ffbd40" stop-opacity="0" />
        </linearGradient>
        <linearGradient id="gridGlow" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#8fc4ee" stop-opacity="0.02" />
          <stop offset="100%" stop-color="#8fc4ee" stop-opacity="0.18" />
        </linearGradient>
      </defs>

      <!-- Full-Height Vertical Axis & Side Telemetry Rails -->
      <line x1="540" y1="150" x2="540" y2="1800" stroke="url(#spineGrad)" stroke-width="1.5" stroke-dasharray="6 12" />
      <g id="side-rails" stroke="rgba(143, 196, 238, 0.16)" stroke-width="1.5" fill="none">
        <line x1="58" y1="360" x2="58" y2="1430" />
        <line x1="1022" y1="360" x2="1022" y2="1430" />
        <path d="M 88 395 L 88 355 L 130 355" stroke="rgba(143, 196, 238, 0.30)" stroke-width="2" />
        <path d="M 992 395 L 992 355 L 950 355" stroke="rgba(143, 196, 238, 0.30)" stroke-width="2" />
        <path d="M 88 1385 L 88 1425 L 130 1425" stroke="rgba(143, 196, 238, 0.30)" stroke-width="2" />
        <path d="M 992 1385 L 992 1425 L 950 1425" stroke="rgba(143, 196, 238, 0.30)" stroke-width="2" />
      </g>

      <!-- Top Subtle Header Telemetry Line -->
      <line x1="160" y1="165" x2="920" y2="165" stroke="rgba(143, 196, 238, 0.14)" stroke-width="1" stroke-dasharray="4 10" />
      <circle cx="160" cy="165" r="3" fill="#8fc4ee" opacity="0.45" />
      <circle cx="920" cy="165" r="3" fill="#ffbd40" opacity="0.45" />

      <!-- Center Ambient Orbital Halo -->
      <g id="ambient-orbit" transform="translate(540, 890)">
        <circle r="430" fill="none" stroke="rgba(181, 155, 255, 0.09)" stroke-width="1.5" stroke-dasharray="4 14" />
        <circle r="350" fill="none" stroke="rgba(143, 196, 238, 0.07)" stroke-width="1" />
      </g>

      <!-- Lower Perspective Horizon Grid (Fills Y: 1620..1920 cleanly) -->
      <g id="lower-perspective" stroke="url(#gridGlow)" stroke-width="1.5" fill="none">
        <line x1="90" y1="1645" x2="990" y2="1645" />
        <line x1="60" y1="1700" x2="1020" y2="1700" />
        <line x1="20" y1="1770" x2="1060" y2="1770" />
        <line x1="0" y1="1855" x2="1080" y2="1855" />
        <line x1="540" y1="1645" x2="540" y2="1920" />
        <line x1="420" y1="1645" x2="260" y2="1920" />
        <line x1="660" y1="1645" x2="820" y2="1920" />
        <line x1="300" y1="1645" x2="40" y2="1920" />
        <line x1="780" y1="1645" x2="1040" y2="1920" />
      </g>

      <!-- Bottom Subtle Timeline Progress Sweep -->
      <rect x="140" y="1715" width="800" height="4" rx="2" fill="rgba(255, 255, 255, 0.08)" />
      <rect id="global-progress" x="140" y="1715" width="800" height="4" rx="2" fill="rgba(143, 196, 238, 0.55)" />
    </svg>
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
        const starsSvg = document.querySelector('[data-composition-id="backdrop"] #ambient-stars');
        const rails = document.querySelector('[data-composition-id="backdrop"] #side-rails');
        const rng = createRng(20270202);
        const palette = ["#8fc4ee", "#8fc4ee", "#b59bff", "#ffbd40"];

        // Multi-depth cosmic dust + glowing bokeh orbs across full 1080x1920 canvas
        for (let i = 0; i < 110; i++) {{
          const c = document.createElementNS(svgNS, "circle");
          const cx = 30 + Math.round(rng() * 1020);
          const cy = 40 + Math.round(rng() * 1840);
          const isBokeh = i % 11 === 0;
          const r = isBokeh ? (4.5 + rng() * 5.0).toFixed(1) : (1.1 + rng() * 2.3).toFixed(2);
          const baseOp = isBokeh ? (0.08 + rng() * 0.12) : (0.20 + rng() * 0.48);
          const driftY = isBokeh ? (-55 - rng() * 45) : (-26 - rng() * 48);
          c.setAttribute("cx", cx);
          c.setAttribute("cy", cy);
          c.setAttribute("r", r);
          c.setAttribute("fill", palette[i % palette.length]);
          c.setAttribute("opacity", baseOp.toFixed(2));
          starsSvg.appendChild(c);
          tl.to(c, {{ y: driftY, opacity: Math.min(0.88, baseOp + 0.22), duration: {TOTAL_DURATION:.2f}, ease: "none" }}, 0);
        }}

        // Side ruler ticks
        for (let k = 0; k < 22; k++) {{
          const yPos = 390 + k * 48;
          const w = k % 4 === 0 ? 18 : 9;
          const lTick = document.createElementNS(svgNS, "line");
          lTick.setAttribute("x1", 58);
          lTick.setAttribute("y1", yPos);
          lTick.setAttribute("x2", 58 + w);
          lTick.setAttribute("y2", yPos);
          rails.appendChild(lTick);

          const rTick = document.createElementNS(svgNS, "line");
          rTick.setAttribute("x1", 1022 - w);
          rTick.setAttribute("y1", yPos);
          rTick.setAttribute("x2", 1022);
          rTick.setAttribute("y2", yPos);
          rails.appendChild(rTick);
        }}

        tl.to('[data-composition-id="backdrop"] #ambient-orbit', {{
          rotation: 52,
          transformOrigin: "50% 50%",
          duration: {TOTAL_DURATION:.2f},
          ease: "none"
        }}, 0);

        tl.fromTo('[data-composition-id="backdrop"] #global-progress',
          {{ scaleX: 0.01, transformOrigin: "left center" }},
          {{ scaleX: 1, duration: {TOTAL_DURATION:.2f}, ease: "none" }},
          0
        );

        window.__timelines = window.__timelines || {{}};
        window.__timelines["backdrop"] = tl;
      }})();
    </script>
  </div>
</template>
"""


def build_badges_html() -> str:
    return """<template id="badges-template">
  <div data-composition-id="badges" data-width="1080" data-height="1920" data-duration="43.65">
    <div class="badge-stage" data-layout-allow-safe-zone="true">
      <div id="badge-1" class="top-badge">
        <span class="badge-kicker">INPUT · 1,095 DAYS OF DATA</span>
        <span class="badge-title">PREDICTING MY 2027</span>
        <div class="badge-bar"></div>
      </div>
      <div id="badge-2" class="top-badge">
        <span class="badge-kicker">10,000 FUTURES SIMULATED</span>
        <span class="badge-title">82% SAME LOOP</span>
        <div class="badge-bar"></div>
      </div>
      <div id="badge-3" class="top-badge">
        <span class="badge-kicker">BEHAVIORAL MIRROR</span>
        <span class="badge-title">AUTOPILOT VS CHOICE</span>
        <div class="badge-bar"></div>
      </div>
      <div id="badge-4" class="top-badge">
        <span class="badge-kicker">COUNTER-EXPERIMENT</span>
        <span class="badge-title">94% TO PURE NOISE</span>
        <div class="badge-bar"></div>
      </div>
      <div id="badge-5" class="top-badge">
        <span class="badge-kicker">THE REAL INSIGHT</span>
        <span class="badge-title">2027 · UNWRITTEN</span>
        <div class="badge-bar"></div>
      </div>
    </div>
    <style>
      [data-composition-id="badges"] .badge-stage {
        position: absolute;
        top: 190px;
        left: 90px;
        width: 900px;
        height: 150px;
        display: flex;
        align-items: center;
        justify-content: center;
      }
      [data-composition-id="badges"] .top-badge {
        position: absolute;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 8px;
        text-align: center;
        opacity: 0;
        visibility: hidden;
        max-width: 860px;
      }
      [data-composition-id="badges"] .badge-kicker {
        font-family: "Inter", sans-serif;
        font-size: 28px;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: #8fc4ee;
        text-shadow: 0 4px 14px rgba(0, 0, 0, 0.94);
      }
      [data-composition-id="badges"] .badge-title {
        font-family: "Oswald", "League Gothic", "Inter", sans-serif;
        font-size: 66px;
        font-weight: 700;
        letter-spacing: 0.04em;
        line-height: 1.04;
        text-transform: uppercase;
        color: #ffbd40;
        text-shadow: 0 6px 22px rgba(0, 0, 0, 0.96);
      }
      [data-composition-id="badges"] .badge-bar {
        width: 240px;
        height: 3px;
        border-radius: 2px;
        background: linear-gradient(90deg, rgba(143, 196, 238, 0), #8fc4ee, #ffbd40, rgba(255, 189, 64, 0));
      }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {
        const tl = gsap.timeline({ paused: true });
        function showBadge(sel, start, end) {
          const el = '[data-composition-id="badges"] ' + sel;
          const bar = el + ' .badge-bar';
          tl.set(el, { visibility: "visible", opacity: 0, scale: 0.88, y: 10 }, start);
          tl.to(el, { opacity: 1, scale: 1, y: 0, duration: 0.18, ease: "back.out(1.4)" }, start);
          tl.fromTo(bar, { scaleX: 0.1, transformOrigin: "center center" }, { scaleX: 1, duration: 0.35, ease: "power2.out" }, start + 0.05);
          tl.to(el, { opacity: 0, scale: 0.96, y: -6, duration: 0.12, ease: "power2.in" }, end - 0.12);
          tl.set(el, { visibility: "hidden" }, end);
        }
        showBadge("#badge-1", 0.05, 6.85);
        showBadge("#badge-2", 6.95, 16.90);
        showBadge("#badge-3", 17.00, 23.95);
        showBadge("#badge-4", 24.05, 34.65);
        showBadge("#badge-5", 34.75, 43.60);
        window.__timelines = window.__timelines || {};
        window.__timelines["badges"] = tl;
      })();
    </script>
  </div>
</template>
"""


def build_transitions_html() -> str:
    return f"""<template id="transitions-template">
  <div data-composition-id="transitions" data-width="1080" data-height="1920" data-duration="{TOTAL_DURATION:.2f}">
    <div id="bloom-overlay"></div>
    <div id="flash-overlay"></div>
    <style>
      [data-composition-id="transitions"] #bloom-overlay {{
        position: absolute;
        inset: 0;
        background: radial-gradient(circle at 50% 48%, rgba(220, 244, 255, 0.95) 0%, rgba(143, 196, 238, 0.65) 36%, rgba(6, 7, 18, 0) 76%);
        opacity: 0;
      }}
      [data-composition-id="transitions"] #flash-overlay {{
        position: absolute;
        inset: 0;
        background: #ffffff;
        opacity: 0;
      }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        const flashEl = '[data-composition-id="transitions"] #flash-overlay';
        const bloomEl = '[data-composition-id="transitions"] #bloom-overlay';

        function triggerFlash(t, peak) {{
          tl.to(flashEl, {{ opacity: peak, duration: 0.04, ease: "none" }}, t);
          tl.to(flashEl, {{ opacity: 0, duration: 0.11, ease: "power2.out" }}, t + 0.04);
        }}

        triggerFlash(6.95, 0.25);
        triggerFlash(10.86, 0.22);
        triggerFlash(17.00, 0.24);
        triggerFlash(28.50, 0.22);
        triggerFlash(40.26, 0.28);

        tl.to(bloomEl, {{ opacity: 0.42, duration: 0.18, ease: "power2.in" }}, 23.87);
        tl.to(bloomEl, {{ opacity: 0, duration: 0.34, ease: "power3.out" }}, 24.05);

        tl.to(bloomEl, {{ opacity: 0.50, duration: 0.22, ease: "power2.in" }}, 34.53);
        tl.to(bloomEl, {{ opacity: 0, duration: 0.38, ease: "power3.out" }}, 34.75);

        window.__timelines = window.__timelines || {{}};
        window.__timelines["transitions"] = tl;
      }})();
    </script>
  </div>
</template>
"""


def build_scene1_html() -> str:
    return """<template id="scene1-template">
  <div data-composition-id="scene1" data-width="1080" data-height="1920" data-duration="6.90">
    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <defs>
        <radialGradient id="coreGlow1" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#8fc4ee" stop-opacity="0.38" />
          <stop offset="55%" stop-color="#b59bff" stop-opacity="0.14" />
          <stop offset="100%" stop-color="#060712" stop-opacity="0" />
        </radialGradient>
      </defs>

      <!-- Upper Prop: 3-Year Timeline Scrubber (Y: 385..470) -->
      <g id="s1-timeline" transform="translate(120, 415)" data-layout-allow-safe-zone="true">
        <line x1="0" y1="24" x2="840" y2="24" stroke="rgba(143, 196, 238, 0.30)" stroke-width="3" />
        <line id="s1-time-fill" x1="0" y1="24" x2="840" y2="24" stroke="#8fc4ee" stroke-width="4" class="glow-cyan" />
        <circle cx="0" cy="24" r="9" fill="#8fc4ee" />
        <circle cx="280" cy="24" r="9" fill="#b59bff" />
        <circle cx="560" cy="24" r="9" fill="#f26b8a" />
        <circle cx="840" cy="24" r="12" fill="#ffbd40" class="glow-amber" />
        <text x="0" y="-8" class="tl-yr" fill="#8fc4ee">2024</text>
        <text x="280" y="-8" text-anchor="middle" class="tl-yr" fill="#b59bff">2025</text>
        <text x="560" y="-8" text-anchor="middle" class="tl-yr" fill="#f26b8a">2026</text>
        <text x="840" y="-8" text-anchor="end" class="tl-yr" fill="#ffbd40">2027</text>
      </g>

      <!-- Center Hero: Neural Core + Hex Prism + Orbital Satellites (X: 540, Y: 845) -->
      <g transform="translate(540, 845)">
        <circle r="320" fill="url(#coreGlow1)" />
        <g id="s1-ring-outer">
          <circle r="270" fill="none" stroke="rgba(143, 196, 238, 0.25)" stroke-width="2" stroke-dasharray="10 10" />
          <circle cx="0" cy="-270" r="8" fill="#8fc4ee" class="glow-cyan" />
          <circle cx="0" cy="270" r="8" fill="#ffbd40" class="glow-amber" />
          <polygon points="0,-215 186,-107 186,107 0,215 -186,107 -186,-107" fill="none" stroke="rgba(181, 155, 255, 0.34)" stroke-width="2" />
        </g>
        <g id="s1-ring-inner">
          <circle r="150" fill="rgba(12, 16, 29, 0.90)" stroke="#8fc4ee" stroke-width="3.5" class="glow-cyan" />
          <circle r="172" fill="none" stroke="#ffbd40" stroke-width="2.5" stroke-dasharray="28 18" opacity="0.78" />
        </g>
        <text x="0" y="-44" text-anchor="middle" class="lbl-small" fill="#8fc4ee">SIMULATION</text>
        <text id="s1-year-text" x="0" y="42" text-anchor="middle" class="year-hero">2027</text>
      </g>

      <!-- Curved Ingestion Conduits from 4 Prop Cards into Core -->
      <g fill="none" stroke-width="2.5" opacity="0.72" data-layout-ignore="true">
        <path d="M 275 615 Q 370 695 435 745" stroke="#8fc4ee" />
        <path d="M 805 615 Q 710 695 645 745" stroke="#b59bff" />
        <path d="M 275 1075 Q 370 995 435 945" stroke="#f26b8a" />
        <path d="M 805 1075 Q 710 995 645 945" stroke="#ffbd40" />
      </g>

      <!-- Dual Wave Streaming Data Pulses -->
      <circle id="s1-pulse-1a" cx="275" cy="615" r="9" fill="#8fc4ee" class="glow-cyan" opacity="0" />
      <circle id="s1-pulse-2a" cx="805" cy="615" r="9" fill="#b59bff" class="glow-cyan" opacity="0" />
      <circle id="s1-pulse-3a" cx="275" cy="1075" r="9" fill="#f26b8a" class="glow-amber" opacity="0" />
      <circle id="s1-pulse-4a" cx="805" cy="1075" r="9" fill="#ffbd40" class="glow-amber" opacity="0" />

      <!-- 4 Behavioral Input Cards with Mini Sparkline Props -->
      <g id="s1-card-1" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="105" y="505" width="320" height="110" rx="16" fill="rgba(12, 16, 29, 0.92)" stroke="#8fc4ee" stroke-width="2" />
        <text x="135" y="552" class="card-title" fill="#8fc4ee">SEARCHES</text>
        <path d="M 135 592 L 175 578 L 215 588 L 255 568 L 295 582 L 335 564 L 395 572" fill="none" stroke="#8fc4ee" stroke-width="2.5" />
      </g>

      <g id="s1-card-2" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="655" y="505" width="320" height="110" rx="16" fill="rgba(12, 16, 29, 0.92)" stroke="#b59bff" stroke-width="2" />
        <text x="685" y="552" class="card-title" fill="#b59bff">MESSAGES</text>
        <rect x="685" y="574" width="120" height="10" rx="5" fill="#b59bff" opacity="0.7" />
        <rect x="818" y="574" width="75" height="10" rx="5" fill="#ffffff" opacity="0.4" />
        <rect x="905" y="574" width="42" height="10" rx="5" fill="#ffbd40" opacity="0.75" />
      </g>

      <g id="s1-card-3" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="105" y="1075" width="320" height="110" rx="16" fill="rgba(12, 16, 29, 0.92)" stroke="#f26b8a" stroke-width="2" />
        <text x="135" y="1122" class="card-title" fill="#f26b8a">HABITS</text>
        <path d="M 135 1160 Q 175 1138 215 1160 T 295 1160 T 375 1160" fill="none" stroke="#f26b8a" stroke-width="2.5" />
      </g>

      <g id="s1-card-4" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="655" y="1075" width="320" height="110" rx="16" fill="rgba(12, 16, 29, 0.92)" stroke="#ffbd40" stroke-width="2" />
        <text x="685" y="1122" class="card-title" fill="#ffbd40">3 YEARS</text>
        <rect x="685" y="1148" width="260" height="12" rx="6" fill="rgba(255, 255, 255, 0.12)" />
        <rect x="685" y="1148" width="215" height="12" rx="6" fill="#ffbd40" />
      </g>

      <!-- Lower Prop Stage: AI Neural Spectrum Equalizer & Telemetry Console (Y: 1225..1395) -->
      <g transform="translate(105, 1225)" data-layout-allow-safe-zone="true">
        <g id="s1-bottom-console" opacity="0">
          <rect width="870" height="160" rx="18" fill="rgba(12, 16, 29, 0.88)" stroke="rgba(143, 196, 238, 0.35)" stroke-width="2" />
          <text x="32" y="48" class="card-title" fill="#ffffff">PATTERN INGESTION</text>
          <text id="s1-status-pct" x="838" y="48" text-anchor="end" class="card-title" fill="#ffbd40">99.4% SYNC</text>
          <g id="s1-eq-bars" transform="translate(32, 72)"></g>
        </g>
      </g>
    </svg>
    <style>
      [data-composition-id="scene1"] svg { position: absolute; inset: 0; width: 1080px; height: 1920px; }
      [data-composition-id="scene1"] .tl-yr { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.08em; }
      [data-composition-id="scene1"] .lbl-small { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 700; letter-spacing: 0.10em; }
      [data-composition-id="scene1"] .year-hero { font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 86px; font-weight: 700; fill: #ffffff; letter-spacing: 0.06em; }
      [data-composition-id="scene1"] .card-title { font-family: "Inter", sans-serif; font-size: 30px; font-weight: 800; letter-spacing: 0.08em; }
      [data-composition-id="scene1"] .glow-cyan { filter: drop-shadow(0 0 9px rgba(143, 196, 238, 0.60)); }
      [data-composition-id="scene1"] .glow-amber { filter: drop-shadow(0 0 10px rgba(255, 189, 64, 0.65)); }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {
        function createRng(seed) {
          let s = seed >>> 0;
          return function () {
            s += 0x6d2b79f5;
            let t = Math.imul(s ^ (s >>> 15), 1 | s);
            t ^= t + Math.imul(t ^ (t >>> 7), 61 | t);
            return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
          };
        }
        const svgNS = "http://www.w3.org/2000/svg";
        const eqGroup = document.querySelector('[data-composition-id="scene1"] #s1-eq-bars');
        const rng = createRng(1012027);
        const barColors = ["#8fc4ee", "#b59bff", "#f26b8a", "#ffbd40"];
        const eqBars = [];
        for (let i = 0; i < 24; i++) {
          const r = document.createElementNS(svgNS, "rect");
          const h = 18 + Math.round(rng() * 44);
          r.setAttribute("x", i * 34);
          r.setAttribute("y", 62 - h);
          r.setAttribute("width", 22);
          r.setAttribute("height", h);
          r.setAttribute("rx", 4);
          r.setAttribute("fill", barColors[i % barColors.length]);
          r.setAttribute("opacity", "0.78");
          eqGroup.appendChild(r);
          eqBars.push({ el: r, baseH: h, phase: rng() * 2.5 });
        }

        const tl = gsap.timeline({ paused: true });
        const q = (s) => '[data-composition-id="scene1"] ' + s;

        tl.fromTo(q("#s1-time-fill"), { scaleX: 0.05, transformOrigin: "left center" }, { scaleX: 1, duration: 5.8, ease: "power1.inOut" }, 0.1);
        tl.to(q("#s1-ring-outer"), { rotation: 54, scale: 1.05, transformOrigin: "50% 50%", duration: 6.90, ease: "none" }, 0);
        tl.to(q("#s1-ring-inner"), { rotation: -36, transformOrigin: "50% 50%", duration: 6.90, ease: "none" }, 0);

        tl.fromTo(q("#s1-card-1"), { opacity: 0, x: -24 }, { opacity: 1, x: 0, duration: 0.30, ease: "power3.out" }, 0.90);
        tl.fromTo(q("#s1-card-2"), { opacity: 0, x: 24 }, { opacity: 1, x: 0, duration: 0.30, ease: "power3.out" }, 1.65);
        tl.fromTo(q("#s1-card-3"), { opacity: 0, x: -24 }, { opacity: 1, x: 0, duration: 0.30, ease: "power3.out" }, 2.45);
        tl.fromTo(q("#s1-card-4"), { opacity: 0, x: 24 }, { opacity: 1, x: 0, duration: 0.30, ease: "power3.out" }, 3.55);

        tl.fromTo(q("#s1-bottom-console"), { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 0.35);

        // Animate equalizer bars continuously in waves
        eqBars.forEach((b, idx) => {
          tl.to(b.el, {
            scaleY: 0.35 + (idx % 3) * 0.45,
            transformOrigin: "bottom center",
            duration: 1.4,
            repeat: 4,
            yoyo: true,
            ease: "sine.inOut"
          }, (idx % 6) * 0.12);
        });

        tl.set(q("#s1-pulse-1a"), { opacity: 1, x: 0, y: 0 }, 1.15);
        tl.to(q("#s1-pulse-1a"), { x: 165, y: 130, opacity: 0, duration: 0.95, ease: "power2.in" }, 1.15);

        tl.set(q("#s1-pulse-2a"), { opacity: 1, x: 0, y: 0 }, 1.85);
        tl.to(q("#s1-pulse-2a"), { x: -165, y: 130, opacity: 0, duration: 0.95, ease: "power2.in" }, 1.85);

        tl.set(q("#s1-pulse-3a"), { opacity: 1, x: 0, y: 0 }, 2.65);
        tl.to(q("#s1-pulse-3a"), { x: 165, y: -130, opacity: 0, duration: 0.95, ease: "power2.in" }, 2.65);

        tl.set(q("#s1-pulse-4a"), { opacity: 1, x: 0, y: 0 }, 3.85);
        tl.to(q("#s1-pulse-4a"), { x: -165, y: -130, opacity: 0, duration: 0.95, ease: "power2.in" }, 3.85);

        tl.to(q("#s1-ring-inner"), { scale: 1.12, transformOrigin: "50% 50%", duration: 0.28, ease: "back.out(1.6)" }, 5.70);
        tl.set(q("#s1-year-text"), { fill: "#ffbd40" }, 5.78);

        window.__timelines = window.__timelines || {};
        window.__timelines["scene1"] = tl;
      })();
    </script>
  </div>
</template>
"""


def build_scene2_html() -> str:
    return """<template id="scene2-template">
  <div data-composition-id="scene2" data-width="1080" data-height="1920" data-duration="10.00">
    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <!-- Phase A: Full-Height 14-Branch Monte Carlo Probability Tree (Y: 410..1385) -->
      <g id="s2-tree">
        <g stroke-width="2.5" fill="none" data-layout-ignore="true">
          <path d="M 540 1160 C 540 940 220 800 130 510" stroke="#8fc4ee" class="glow-cyan" />
          <path d="M 540 1160 C 540 940 270 770 205 470" stroke="#8fc4ee" />
          <path d="M 540 1160 C 540 920 330 740 290 445" stroke="#b59bff" />
          <path d="M 540 1160 C 540 900 395 720 375 430" stroke="#8fc4ee" />
          <path d="M 540 1160 C 540 890 465 710 460 420" stroke="#b59bff" />
          <path d="M 540 1160 C 540 885 540 700 540 415" stroke="#8fc4ee" class="glow-cyan" />
          <path d="M 540 1160 C 540 890 615 710 620 420" stroke="#b59bff" />
          <path d="M 540 1160 C 540 900 685 720 705 430" stroke="#8fc4ee" />
          <path d="M 540 1160 C 540 920 750 740 790 445" stroke="#b59bff" />
          <path d="M 540 1160 C 540 940 810 770 875 470" stroke="#f26b8a" />
          <path d="M 540 1160 C 540 940 860 800 950 510" stroke="#ffbd40" class="glow-amber" />
        </g>

        <!-- Endpoint Probability Nodes -->
        <g id="s2-tree-nodes">
          <circle cx="130" cy="510" r="10" fill="#8fc4ee" />
          <circle cx="205" cy="470" r="10" fill="#8fc4ee" />
          <circle cx="290" cy="445" r="10" fill="#b59bff" />
          <circle cx="375" cy="430" r="10" fill="#8fc4ee" />
          <circle cx="460" cy="420" r="10" fill="#b59bff" />
          <circle cx="540" cy="415" r="12" fill="#8fc4ee" class="glow-cyan" />
          <circle cx="620" cy="420" r="10" fill="#b59bff" />
          <circle cx="705" cy="430" r="10" fill="#8fc4ee" />
          <circle cx="790" cy="445" r="10" fill="#b59bff" />
          <circle cx="875" cy="470" r="10" fill="#f26b8a" />
          <circle cx="950" cy="510" r="13" fill="#ffbd40" class="glow-amber" />
        </g>

        <!-- Origin Core -->
        <circle cx="540" cy="1160" r="24" fill="rgba(143, 196, 238, 0.20)" stroke="#8fc4ee" stroke-width="2" />
        <circle cx="540" cy="1160" r="12" fill="#ffffff" class="glow-cyan" />

        <!-- Lower Simulation Console Prop (Y: 1235..1385) -->
        <g transform="translate(110, 1235)" data-layout-allow-safe-zone="true">
          <rect width="860" height="145" rx="18" fill="rgba(12, 16, 29, 0.90)" stroke="rgba(143, 196, 238, 0.35)" stroke-width="2" />
          <text x="32" y="54" class="hud-lbl" fill="#8fc4ee">10,000 FUTURES</text>
          <text x="828" y="54" text-anchor="end" class="hud-lbl" fill="#ffbd40">3.0 SEC</text>
          <rect x="32" y="84" width="796" height="22" rx="11" fill="rgba(255, 255, 255, 0.10)" />
          <rect id="s2-sim-bar" x="32" y="84" width="796" height="22" rx="11" fill="#8fc4ee" />
        </g>
      </g>

      <!-- Phase B: 82% Convergence Vortex + Telemetry Cards (Y: 420..1395) -->
      <g id="s2-loop-group" opacity="0">
        <g transform="translate(540, 685)">
          <circle r="245" fill="none" stroke="rgba(181, 155, 255, 0.18)" stroke-width="2" stroke-dasharray="6 10" />
          <circle r="200" fill="rgba(12, 16, 29, 0.88)" stroke="rgba(242, 107, 138, 0.25)" stroke-width="18" />
          <g id="s2-loop-spinner">
            <circle r="200" fill="none" stroke="#f26b8a" stroke-width="18" stroke-dasharray="1030 225" stroke-linecap="round" class="glow-coral" />
            <circle r="154" fill="none" stroke="#8fc4ee" stroke-width="2.5" stroke-dasharray="10 10" opacity="0.7" />
            <circle cx="0" cy="-200" r="12" fill="#ffffff" stroke="#f26b8a" stroke-width="4" />
            <circle cx="173" cy="100" r="9" fill="#ffbd40" />
            <circle cx="-173" cy="100" r="9" fill="#8fc4ee" />
          </g>
          <text x="0" y="18" text-anchor="middle" class="pct-hero">82%</text>
          <text x="0" y="72" text-anchor="middle" class="hud-lbl" fill="#f26b8a">SAME LOOP</text>
        </g>

        <!-- 3 Rich Telemetry Cards with Animated Severity Bars (Y: 970..1385) -->
        <g id="s2-stat-1" opacity="0" data-layout-allow-safe-zone="true">
          <rect x="110" y="975" width="860" height="118" rx="16" fill="rgba(12, 16, 29, 0.92)" stroke="rgba(143, 196, 238, 0.45)" stroke-width="2" />
          <text x="145" y="1024" class="stat-txt">SCREEN TIME</text>
          <text x="935" y="1024" text-anchor="end" class="stat-val" fill="#f26b8a">+34% YR/YR</text>
          <rect x="145" y="1048" width="790" height="16" rx="8" fill="rgba(255, 255, 255, 0.10)" />
          <rect id="s2-m1" x="145" y="1048" width="610" height="16" rx="8" fill="#8fc4ee" />
        </g>

        <g id="s2-stat-2" opacity="0" data-layout-allow-safe-zone="true">
          <rect x="110" y="1115" width="860" height="118" rx="16" fill="rgba(12, 16, 29, 0.92)" stroke="rgba(242, 107, 138, 0.55)" stroke-width="2" />
          <text x="145" y="1164" class="stat-txt">BURNOUT RISK</text>
          <text x="935" y="1164" text-anchor="end" class="stat-val" fill="#f26b8a">CRITICAL · 88%</text>
          <rect x="145" y="1188" width="790" height="16" rx="8" fill="rgba(255, 255, 255, 0.10)" />
          <rect id="s2-m2" x="145" y="1188" width="695" height="16" rx="8" fill="#f26b8a" />
        </g>

        <g id="s2-stat-3" opacity="0" data-layout-allow-safe-zone="true">
          <rect x="110" y="1255" width="860" height="118" rx="16" fill="rgba(12, 16, 29, 0.92)" stroke="rgba(255, 189, 64, 0.55)" stroke-width="2" />
          <text x="145" y="1304" class="stat-txt">CORE GOALS</text>
          <text x="935" y="1304" text-anchor="end" class="stat-val" fill="#ffbd40">PUSHED TO 2028</text>
          <rect x="145" y="1328" width="790" height="16" rx="8" fill="rgba(255, 255, 255, 0.10)" />
          <rect id="s2-m3" x="145" y="1328" width="540" height="16" rx="8" fill="#ffbd40" />
        </g>
      </g>
    </svg>
    <style>
      [data-composition-id="scene2"] svg { position: absolute; inset: 0; width: 1080px; height: 1920px; }
      [data-composition-id="scene2"] .hud-lbl { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.12em; }
      [data-composition-id="scene2"] .pct-hero { font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 118px; font-weight: 700; fill: #ffffff; }
      [data-composition-id="scene2"] .stat-txt { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; fill: #ffffff; letter-spacing: 0.08em; }
      [data-composition-id="scene2"] .stat-val { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.06em; }
      [data-composition-id="scene2"] .glow-cyan { filter: drop-shadow(0 0 8px rgba(143, 196, 238, 0.55)); }
      [data-composition-id="scene2"] .glow-amber { filter: drop-shadow(0 0 10px rgba(255, 189, 64, 0.65)); }
      [data-composition-id="scene2"] .glow-coral { filter: drop-shadow(0 0 12px rgba(242, 107, 138, 0.58)); }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {
        const tl = gsap.timeline({ paused: true });
        const q = (s) => '[data-composition-id="scene2"] ' + s;

        tl.fromTo(q("#s2-tree"), { opacity: 0, scale: 0.90, transformOrigin: "540px 1160px" }, { opacity: 1, scale: 1.03, duration: 3.6, ease: "power2.out" }, 0);
        tl.fromTo(q("#s2-sim-bar"), { scaleX: 0.04, transformOrigin: "left center" }, { scaleX: 1, duration: 3.2, ease: "power2.out" }, 0.15);
        tl.to(q("#s2-tree-nodes"), { y: -10, duration: 3.4, ease: "sine.inOut" }, 0.2);
        tl.to(q("#s2-tree"), { opacity: 0, scale: 0.92, duration: 0.28, ease: "power2.in" }, 3.65);

        tl.fromTo(q("#s2-loop-group"), { opacity: 0, scale: 0.92, transformOrigin: "540px 685px" }, { opacity: 1, scale: 1, duration: 0.34, ease: "back.out(1.3)" }, 3.91);
        tl.to(q("#s2-loop-spinner"), { rotation: 185, transformOrigin: "50% 50%", duration: 6.09, ease: "none" }, 3.91);

        tl.fromTo(q("#s2-stat-1"), { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.28, ease: "power3.out" }, 6.45);
        tl.fromTo(q("#s2-m1"), { scaleX: 0.05, transformOrigin: "left center" }, { scaleX: 1, duration: 0.65, ease: "power2.out" }, 6.55);

        tl.fromTo(q("#s2-stat-2"), { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.28, ease: "power3.out" }, 7.68);
        tl.fromTo(q("#s2-m2"), { scaleX: 0.05, transformOrigin: "left center" }, { scaleX: 1, duration: 0.65, ease: "power2.out" }, 7.78);

        tl.fromTo(q("#s2-stat-3"), { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.28, ease: "power3.out" }, 8.74);
        tl.fromTo(q("#s2-m3"), { scaleX: 0.05, transformOrigin: "left center" }, { scaleX: 1, duration: 0.65, ease: "power2.out" }, 8.84);

        window.__timelines = window.__timelines || {};
        window.__timelines["scene2"] = tl;
      })();
    </script>
  </div>
</template>
"""


def build_scene3_html() -> str:
    return """<template id="scene3-template">
  <div data-composition-id="scene3" data-width="1080" data-height="1920" data-duration="7.00">
    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <defs>
        <linearGradient id="radarSweep" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#8fc4ee" stop-opacity="0.34" />
          <stop offset="100%" stop-color="#8fc4ee" stop-opacity="0" />
        </linearGradient>
      </defs>

      <!-- Upper-Center Hero Astrolabe (X: 540, Y: 700) -->
      <g transform="translate(540, 700)">
        <text id="s3-lock-tag" x="0" y="-280" text-anchor="middle" class="hud-lbl" fill="#f26b8a" data-layout-allow-safe-zone="true">TRACK LOCKED · AUTOPILOT</text>

        <!-- Outer Autopilot Gear Ring -->
        <circle r="235" fill="rgba(12, 16, 29, 0.78)" stroke="rgba(242, 107, 138, 0.35)" stroke-width="3" />
        <g id="s3-outer-gear">
          <circle r="235" fill="none" stroke="#f26b8a" stroke-width="7" stroke-dasharray="26 16" class="glow-coral" />
          <circle cx="0" cy="-235" r="14" fill="#f26b8a" stroke="#ffffff" stroke-width="3" />
          <circle cx="0" cy="235" r="10" fill="#8fc4ee" />
          <circle cx="235" cy="0" r="8" fill="#ffbd40" />
          <circle cx="-235" cy="0" r="8" fill="#b59bff" />
        </g>

        <!-- Rotating Scanner Wedge & Reticle -->
        <g id="s3-scanner">
          <path d="M 0 0 L 0 -175 A 175 175 0 0 1 151 -87 Z" fill="url(#radarSweep)" />
          <circle r="168" fill="none" stroke="#8fc4ee" stroke-width="2.5" stroke-dasharray="14 10" opacity="0.80" />
          <line x1="-190" y1="0" x2="190" y2="0" stroke="rgba(143, 196, 238, 0.32)" stroke-width="1.5" />
          <line x1="0" y1="-190" x2="0" y2="190" stroke="rgba(143, 196, 238, 0.32)" stroke-width="1.5" />
        </g>

        <!-- Inner Conscious Choice Octahedron -->
        <g id="s3-choice-prism">
          <polygon points="0,-96 86,0 0,96 -86,0" fill="rgba(181, 155, 255, 0.18)" stroke="#b59bff" stroke-width="3.5" class="glow-cyan" />
          <polygon points="0,-58 52,0 0,58 -52,0" fill="none" stroke="#ffbd40" stroke-width="2" />
          <circle r="20" fill="#ffbd40" class="glow-amber" />
        </g>
      </g>

      <!-- Mid Prop: Comparison Bars Card (Y: 985..1185) -->
      <g transform="translate(105, 985)" data-layout-allow-safe-zone="true">
        <rect width="870" height="190" rx="18" fill="rgba(12, 16, 29, 0.90)" stroke="rgba(181, 155, 255, 0.30)" stroke-width="2" />
        <text x="34" y="54" class="bar-lbl" fill="#ffbd40">CONSCIOUS CHOICE</text>
        <text x="836" y="54" text-anchor="end" class="bar-lbl" fill="#ffbd40">18%</text>
        <rect x="34" y="70" width="802" height="20" rx="10" fill="rgba(255, 255, 255, 0.10)" />
        <rect id="s3-bar-choice" x="34" y="70" width="144" height="20" rx="10" fill="#ffbd40" />

        <text x="34" y="132" class="bar-lbl" fill="#f26b8a">DAILY AUTOPILOT</text>
        <text x="836" y="132" text-anchor="end" class="bar-lbl" fill="#f26b8a">82%</text>
        <rect x="34" y="148" width="802" height="20" rx="10" fill="rgba(255, 255, 255, 0.10)" />
        <rect id="s3-bar-auto" x="34" y="148" width="658" height="20" rx="10" fill="#f26b8a" />
      </g>

      <!-- Lower Prop: Daily Autopilot Cycle Strip (Y: 1210..1380) -->
      <g transform="translate(105, 1210)" data-layout-allow-safe-zone="true">
        <g id="s3-loop-strip" opacity="0">
          <rect width="870" height="165" rx="18" fill="rgba(12, 16, 29, 0.88)" stroke="rgba(242, 107, 138, 0.40)" stroke-width="2" />
          <text x="435" y="46" text-anchor="middle" class="bar-lbl" fill="#8fc4ee">REPEAT DAILY SEQUENCE</text>

          <g transform="translate(34, 72)">
            <rect x="0" y="0" width="180" height="62" rx="12" fill="rgba(143, 196, 238, 0.12)" stroke="#8fc4ee" stroke-width="1.5" />
            <text x="90" y="41" text-anchor="middle" class="step-lbl" fill="#ffffff">SCROLL</text>

            <path d="M 192 31 L 218 31" stroke="#ffbd40" stroke-width="3" />

            <rect x="230" y="0" width="180" height="62" rx="12" fill="rgba(181, 155, 255, 0.12)" stroke="#b59bff" stroke-width="1.5" />
            <text x="320" y="41" text-anchor="middle" class="step-lbl" fill="#ffffff">DISTRACT</text>

            <path d="M 422 31 L 448 31" stroke="#ffbd40" stroke-width="3" />

            <rect x="460" y="0" width="180" height="62" rx="12" fill="rgba(242, 107, 138, 0.14)" stroke="#f26b8a" stroke-width="1.5" />
            <text x="550" y="41" text-anchor="middle" class="step-lbl" fill="#ffffff">DELAY</text>

            <path d="M 652 31 L 678 31" stroke="#f26b8a" stroke-width="3" />

            <rect x="690" y="0" width="112" height="62" rx="12" fill="rgba(255, 189, 64, 0.16)" stroke="#ffbd40" stroke-width="2" />
            <text x="746" y="41" text-anchor="middle" class="step-lbl" fill="#ffbd40">2027</text>
          </g>
        </g>
      </g>
    </svg>
    <style>
      [data-composition-id="scene3"] svg { position: absolute; inset: 0; width: 1080px; height: 1920px; }
      [data-composition-id="scene3"] .hud-lbl { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.12em; }
      [data-composition-id="scene3"] .bar-lbl { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.08em; }
      [data-composition-id="scene3"] .step-lbl { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.06em; }
      [data-composition-id="scene3"] .glow-cyan { filter: drop-shadow(0 0 9px rgba(143, 196, 238, 0.55)); }
      [data-composition-id="scene3"] .glow-amber { filter: drop-shadow(0 0 10px rgba(255, 189, 64, 0.65)); }
      [data-composition-id="scene3"] .glow-coral { filter: drop-shadow(0 0 10px rgba(242, 107, 138, 0.60)); }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {
        const tl = gsap.timeline({ paused: true });
        const q = (s) => '[data-composition-id="scene3"] ' + s;

        tl.to(q("#s3-outer-gear"), { rotation: 130, transformOrigin: "50% 50%", duration: 7.00, ease: "none" }, 0);
        tl.to(q("#s3-scanner"), { rotation: -145, transformOrigin: "50% 50%", duration: 7.00, ease: "none" }, 0);
        tl.fromTo(q("#s3-choice-prism"), { scale: 0.85, transformOrigin: "50% 50%" }, { scale: 1.08, duration: 2.8, ease: "power2.out" }, 0);
        tl.to(q("#s3-choice-prism"), { scale: 0.72, opacity: 0.45, duration: 0.45, ease: "power2.inOut" }, 3.0);

        tl.fromTo(q("#s3-bar-choice"), { scaleX: 0.05, transformOrigin: "left center" }, { scaleX: 1, duration: 0.65, ease: "power3.out" }, 0.35);
        tl.fromTo(q("#s3-bar-auto"), { scaleX: 0.05, transformOrigin: "left center" }, { scaleX: 1, duration: 0.85, ease: "power3.out" }, 4.90);
        tl.fromTo(q("#s3-loop-strip"), { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 1.25);
        tl.fromTo(q("#s3-lock-tag"), { opacity: 0.40 }, { opacity: 1, duration: 0.25 }, 5.30);

        window.__timelines = window.__timelines || {};
        window.__timelines["scene3"] = tl;
      })();
    </script>
  </div>
</template>
"""


def build_scene4_html() -> str:
    return """<template id="scene4-template">
  <div data-composition-id="scene4" data-width="1080" data-height="1920" data-duration="10.65">
    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <!-- Top Confidence Meter Header Card (Y: 390..565) -->
      <g transform="translate(105, 395)" data-layout-allow-safe-zone="true">
        <rect width="870" height="165" rx="18" fill="rgba(12, 16, 29, 0.92)" stroke="rgba(143, 196, 238, 0.42)" stroke-width="2" />
        <text x="34" y="54" class="hud-lbl" fill="#8fc4ee">AI CONFIDENCE</text>
        <text id="s4-pct-hi" x="836" y="60" text-anchor="end" class="pct-med" fill="#8fc4ee">94%</text>
        <text id="s4-pct-lo" x="836" y="60" text-anchor="end" class="pct-med" fill="#ffbd40" opacity="0">12% NOISE</text>

        <rect x="34" y="88" width="802" height="24" rx="12" fill="rgba(255, 255, 255, 0.10)" />
        <rect id="s4-conf-bar" x="34" y="88" width="754" height="24" rx="12" fill="#8fc4ee" />
        <rect id="s4-conf-drop" x="34" y="88" width="96" height="24" rx="12" fill="#ffbd40" opacity="0" />

        <text x="34" y="144" class="wk-lbl" fill="#a1a3a8">WK 1</text>
        <text x="295" y="144" class="wk-lbl" fill="#a1a3a8">WK 2</text>
        <text x="555" y="144" class="wk-lbl" fill="#a1a3a8">WK 3</text>
        <text x="836" y="144" text-anchor="end" class="wk-lbl" fill="#ffbd40">WK 4</text>
      </g>

      <!-- Center Signal Oscilloscope Chart (Y: 590..1045) -->
      <g transform="translate(105, 590)" data-layout-allow-safe-zone="true">
        <rect width="870" height="450" rx="20" fill="rgba(12, 16, 29, 0.82)" stroke="rgba(181, 155, 255, 0.30)" stroke-width="2" />
        <line x1="35" y1="225" x2="835" y2="225" stroke="rgba(255, 255, 255, 0.12)" stroke-width="1.5" stroke-dasharray="6 8" />
        <line x1="35" y1="115" x2="835" y2="115" stroke="rgba(255, 255, 255, 0.06)" stroke-width="1" />
        <line x1="35" y1="335" x2="835" y2="335" stroke="rgba(255, 255, 255, 0.06)" stroke-width="1" />

        <!-- Smooth Predictable Pattern -->
        <path id="s4-pred-wave" d="M 35 225 Q 130 95 225 225 T 415 225 T 605 225 T 795 225" fill="none" stroke="#8fc4ee" stroke-width="5" class="glow-cyan" />

        <!-- Amber Opposite-Move Intervention Spikes -->
        <g id="s4-interventions" opacity="0">
          <line x1="225" y1="75" x2="225" y2="380" stroke="rgba(255, 189, 64, 0.25)" stroke-width="2" stroke-dasharray="4 6" />
          <line x1="415" y1="65" x2="415" y2="380" stroke="rgba(255, 189, 64, 0.25)" stroke-width="2" stroke-dasharray="4 6" />
          <line x1="605" y1="75" x2="605" y2="380" stroke="rgba(255, 189, 64, 0.25)" stroke-width="2" stroke-dasharray="4 6" />
          <path d="M 190 225 L 225 85 L 260 225" fill="none" stroke="#ffbd40" stroke-width="5.5" class="glow-amber" />
          <path d="M 380 225 L 415 68 L 450 225" fill="none" stroke="#ffbd40" stroke-width="5.5" class="glow-amber" />
          <path d="M 570 225 L 605 82 L 640 225" fill="none" stroke="#ffbd40" stroke-width="5.5" class="glow-amber" />
          <circle cx="225" cy="85" r="10" fill="#ffbd40" />
          <circle cx="415" cy="68" r="10" fill="#ffbd40" />
          <circle cx="605" cy="82" r="10" fill="#ffbd40" />
          <text x="435" y="48" text-anchor="middle" class="hud-lbl" fill="#ffbd40">OPPOSITE MOVES</text>
        </g>

        <!-- Pure Noise Scatter & Chaotic Signal -->
        <g id="s4-noise-group" opacity="0">
          <path d="M 35 225 L 95 145 L 150 315 L 205 115 L 260 350 L 320 165 L 375 310 L 435 95 L 490 345 L 550 140 L 605 315 L 665 115 L 725 330 L 785 160 L 835 250" fill="none" stroke="#f26b8a" stroke-width="4.5" class="glow-coral" />
          <g id="s4-noise-dots"></g>
          <text x="435" y="415" text-anchor="middle" class="hud-lbl" fill="#f26b8a">PURE NOISE</text>
        </g>
      </g>

      <!-- Lower Stage: 3 Rule-Breaker Intervention Props + Entropy Bar (Y: 1070..1395) -->
      <g transform="translate(105, 1070)" data-layout-allow-safe-zone="true">
        <g id="s4-rule-1" opacity="0">
          <rect x="0" y="0" width="870" height="84" rx="14" fill="rgba(12, 16, 29, 0.90)" stroke="rgba(143, 196, 238, 0.40)" stroke-width="2" />
          <text x="30" y="52" class="hud-lbl" fill="#8fc4ee">01 · DISTRACTION DETECTED</text>
          <text x="840" y="52" text-anchor="end" class="hud-lbl" fill="#ffbd40">BLOCKED</text>
        </g>
        <g id="s4-rule-2" opacity="0">
          <rect x="0" y="102" width="870" height="84" rx="14" fill="rgba(12, 16, 29, 0.90)" stroke="rgba(255, 189, 64, 0.48)" stroke-width="2" />
          <text x="30" y="154" class="hud-lbl" fill="#ffffff">02 · OPPOSITE MOVE</text>
          <text x="840" y="154" text-anchor="end" class="hud-lbl" fill="#ffbd40">FORCED</text>
        </g>
        <g id="s4-rule-3" opacity="0">
          <rect x="0" y="204" width="870" height="106" rx="14" fill="rgba(12, 16, 29, 0.90)" stroke="rgba(242, 107, 138, 0.50)" stroke-width="2" />
          <text x="30" y="248" class="hud-lbl" fill="#f26b8a">MODEL ENTROPY</text>
          <text x="840" y="248" text-anchor="end" class="hud-lbl" fill="#ffbd40">88% UNPREDICTABLE</text>
          <rect x="30" y="268" width="810" height="18" rx="9" fill="rgba(255, 255, 255, 0.10)" />
          <rect id="s4-entropy-bar" x="30" y="268" width="712" height="18" rx="9" fill="#ffbd40" />
        </g>
      </g>
    </svg>
    <style>
      [data-composition-id="scene4"] svg { position: absolute; inset: 0; width: 1080px; height: 1920px; }
      [data-composition-id="scene4"] .hud-lbl { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.08em; }
      [data-composition-id="scene4"] .wk-lbl { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 700; letter-spacing: 0.08em; }
      [data-composition-id="scene4"] .pct-med { font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 48px; font-weight: 700; letter-spacing: 0.04em; }
      [data-composition-id="scene4"] .glow-cyan { filter: drop-shadow(0 0 8px rgba(143, 196, 238, 0.60)); }
      [data-composition-id="scene4"] .glow-amber { filter: drop-shadow(0 0 10px rgba(255, 189, 64, 0.70)); }
      [data-composition-id="scene4"] .glow-coral { filter: drop-shadow(0 0 10px rgba(242, 107, 138, 0.60)); }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {
        function createRng(seed) {
          let s = seed >>> 0;
          return function () {
            s += 0x6d2b79f5;
            let t = Math.imul(s ^ (s >>> 15), 1 | s);
            t ^= t + Math.imul(t ^ (t >>> 7), 61 | t);
            return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
          };
        }
        const svgNS = "http://www.w3.org/2000/svg";
        const dotsGroup = document.querySelector('[data-composition-id="scene4"] #s4-noise-dots');
        const rng = createRng(4042027);
        const colors = ["#ffbd40", "#f26b8a", "#b59bff", "#8fc4ee"];
        for (let i = 0; i < 48; i++) {
          const c = document.createElementNS(svgNS, "circle");
          c.setAttribute("cx", Math.round(55 + rng() * 760));
          c.setAttribute("cy", Math.round(75 + rng() * 290));
          c.setAttribute("r", (3 + rng() * 5).toFixed(1));
          c.setAttribute("fill", colors[i % colors.length]);
          c.setAttribute("opacity", "0.88");
          dotsGroup.appendChild(c);
        }

        const tl = gsap.timeline({ paused: true });
        const q = (s) => '[data-composition-id="scene4"] ' + s;

        tl.fromTo(q("#s4-pred-wave"), { x: -20, opacity: 0.45 }, { x: 18, opacity: 1, duration: 8.2, ease: "none" }, 0);
        tl.fromTo(q("#s4-conf-bar"), { scaleX: 0.2, transformOrigin: "left center" }, { scaleX: 1, duration: 0.6, ease: "power2.out" }, 0.2);

        tl.fromTo(q("#s4-rule-1"), { opacity: 0, x: -18 }, { opacity: 1, x: 0, duration: 0.30, ease: "power3.out" }, 2.15);
        tl.fromTo(q("#s4-interventions"), { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.4)" }, 4.45);
        tl.fromTo(q("#s4-rule-2"), { opacity: 0, x: -18 }, { opacity: 1, x: 0, duration: 0.30, ease: "power3.out" }, 4.55);

        tl.to(q("#s4-conf-bar"), { scaleX: 0.13, opacity: 0.2, transformOrigin: "left center", duration: 0.75, ease: "power3.inOut" }, 8.65);
        tl.to(q("#s4-conf-drop"), { opacity: 1, duration: 0.35 }, 9.05);
        tl.to(q("#s4-pct-hi"), { opacity: 0, duration: 0.2 }, 8.95);
        tl.to(q("#s4-pct-lo"), { opacity: 1, duration: 0.25 }, 9.10);

        tl.to(q("#s4-pred-wave"), { opacity: 0.14, duration: 0.45 }, 8.90);
        tl.to(q("#s4-interventions"), { opacity: 0.18, duration: 0.40 }, 8.90);
        tl.fromTo(q("#s4-noise-group"), { opacity: 0, scale: 0.96, transformOrigin: "540px 815px" }, { opacity: 1, scale: 1, duration: 0.45, ease: "power2.out" }, 9.00);
        tl.fromTo(q("#s4-rule-3"), { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.32, ease: "power3.out" }, 8.95);
        tl.fromTo(q("#s4-entropy-bar"), { scaleX: 0.1, transformOrigin: "left center" }, { scaleX: 1, duration: 0.75, ease: "power3.out" }, 9.05);
        tl.to(q("#s4-noise-dots"), { y: -14, duration: 1.60, ease: "none" }, 9.05);

        window.__timelines = window.__timelines || {};
        window.__timelines["scene4"] = tl;
      })();
    </script>
  </div>
</template>
"""


def build_scene5_html() -> str:
    return """<template id="scene5-template">
  <div data-composition-id="scene5" data-width="1080" data-height="1920" data-duration="11.75">
    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <defs>
        <radialGradient id="horizonGlow5" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#ffbd40" stop-opacity="0.34" />
          <stop offset="50%" stop-color="#8fc4ee" stop-opacity="0.16" />
          <stop offset="100%" stop-color="#060712" stop-opacity="0" />
        </radialGradient>
      </defs>

      <!-- Upper-Center Hero Compass & Loop Break (X: 540, Y: 685) -->
      <g transform="translate(540, 685)">
        <circle id="s5-aura" r="320" fill="url(#horizonGlow5)" opacity="0.38" />

        <!-- Algorithm Iris (dims when it goes blind) -->
        <g id="s5-iris">
          <circle r="245" fill="none" stroke="rgba(143, 196, 238, 0.35)" stroke-width="2" stroke-dasharray="10 12" />
          <circle r="185" fill="none" stroke="#f26b8a" stroke-width="12" stroke-dasharray="980 165" class="glow-coral" />
          <circle cx="0" cy="-185" r="10" fill="#f26b8a" />
          <circle cx="185" cy="0" r="10" fill="#8fc4ee" />
        </g>
        <text id="s5-defaults-lbl" x="0" y="285" text-anchor="middle" class="hud-lbl" fill="#f26b8a" data-layout-allow-safe-zone="true">DEFAULTS EXPOSED</text>

        <!-- Amber Break / Open Trajectory -->
        <g id="s5-breakout" opacity="0">
          <g transform="translate(0, -45)">
            <path d="M 0 0 L 0 -245" stroke="#ffbd40" stroke-width="8" stroke-linecap="round" class="glow-amber" />
            <polygon points="0,-280 -22,-228 22,-228" fill="#ffbd40" class="glow-amber" />
            <path d="M -210 130 Q 0 20 210 130" fill="none" stroke="rgba(143, 196, 238, 0.50)" stroke-width="2.5" stroke-dasharray="8 8" />
            <circle r="128" fill="none" stroke="#8fc4ee" stroke-width="3" stroke-dasharray="16 10" class="glow-cyan" />
            <circle r="26" fill="#ffffff" stroke="#ffbd40" stroke-width="5" class="glow-amber" />
          </g>
          <text x="0" y="185" text-anchor="middle" class="year-final" data-layout-allow-safe-zone="true">2027</text>
          <text x="0" y="242" text-anchor="middle" class="hud-lbl" fill="#8fc4ee" data-layout-allow-safe-zone="true">OPEN PATH</text>
        </g>
      </g>

      <!-- Lower Stage: 3 Action Milestone Props (Y: 1030..1385) -->
      <g transform="translate(105, 1035)" data-layout-allow-safe-zone="true">
        <g id="s5-card-1">
          <rect x="0" y="0" width="870" height="96" rx="16" fill="rgba(12, 16, 29, 0.90)" stroke="rgba(242, 107, 138, 0.40)" stroke-width="2" />
          <text x="34" y="58" class="hud-lbl" fill="#ffffff">DESTINY</text>
          <text x="836" y="58" text-anchor="end" class="hud-lbl" fill="#f26b8a">NOT WRITTEN</text>
        </g>

        <g id="s5-card-2" opacity="0">
          <rect x="0" y="118" width="870" height="96" rx="16" fill="rgba(12, 16, 29, 0.90)" stroke="rgba(255, 189, 64, 0.55)" stroke-width="2" />
          <text x="34" y="176" class="hud-lbl" fill="#ffbd40">ONE LOOP BROKEN</text>
          <text x="836" y="176" text-anchor="end" class="hud-lbl" fill="#ffffff">TODAY</text>
        </g>

        <g id="s5-card-3" opacity="0">
          <rect x="0" y="236" width="870" height="96" rx="16" fill="rgba(12, 16, 29, 0.92)" stroke="rgba(143, 196, 238, 0.55)" stroke-width="2" />
          <text x="34" y="294" class="hud-lbl" fill="#8fc4ee">ALGORITHM STATUS</text>
          <text x="836" y="294" text-anchor="end" class="hud-lbl" fill="#ffbd40">BLIND · 0%</text>
        </g>
      </g>
    </svg>
    <style>
      [data-composition-id="scene5"] svg { position: absolute; inset: 0; width: 1080px; height: 1920px; }
      [data-composition-id="scene5"] .hud-lbl { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.12em; }
      [data-composition-id="scene5"] .year-final { font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 92px; font-weight: 700; fill: #ffbd40; letter-spacing: 0.08em; }
      [data-composition-id="scene5"] .glow-cyan { filter: drop-shadow(0 0 10px rgba(143, 196, 238, 0.65)); }
      [data-composition-id="scene5"] .glow-amber { filter: drop-shadow(0 0 14px rgba(255, 189, 64, 0.78)); }
      [data-composition-id="scene5"] .glow-coral { filter: drop-shadow(0 0 10px rgba(242, 107, 138, 0.55)); }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {
        const tl = gsap.timeline({ paused: true });
        const q = (s) => '[data-composition-id="scene5"] ' + s;

        tl.to(q("#s5-iris"), { rotation: 95, transformOrigin: "50% 50%", duration: 6.2, ease: "none" }, 0);
        tl.fromTo(q("#s5-card-1"), { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 1.80);

        tl.to(q("#s5-iris"), { opacity: 0.14, scale: 1.15, transformOrigin: "50% 50%", duration: 0.95, ease: "power2.out" }, 5.50);
        tl.to(q("#s5-defaults-lbl"), { opacity: 0, duration: 0.30, ease: "power2.in" }, 5.30);
        tl.fromTo(q("#s5-breakout"), { opacity: 0, scale: 0.75, transformOrigin: "50% 50%" }, { opacity: 1, scale: 1.0, duration: 0.55, ease: "back.out(1.4)" }, 5.50);
        tl.fromTo(q("#s5-card-2"), { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.32, ease: "power3.out" }, 5.55);
        tl.fromTo(q("#s5-card-3"), { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.32, ease: "power3.out" }, 7.15);

        tl.to(q("#s5-aura"), { opacity: 0.88, scale: 1.16, transformOrigin: "50% 50%", duration: 1.2, ease: "power2.out" }, 5.50);
        tl.to(q("#s5-breakout"), { scale: 1.06, transformOrigin: "50% 50%", duration: 5.7, ease: "none" }, 6.05);

        window.__timelines = window.__timelines || {};
        window.__timelines["scene5"] = tl;
      })();
    </script>
  </div>
</template>
"""


def build_captions_html(beats: list[dict[str, Any]]) -> str:
    beats_json = json.dumps(beats, ensure_ascii=False)
    return f"""<template id="captions-template">
  <div data-composition-id="captions" data-width="1080" data-height="1920" data-duration="{TOTAL_DURATION:.2f}">
    <div id="caption-stage" data-layout-allow-safe-zone="true"></div>
    <div id="outro-wrap" data-layout-allow-safe-zone="true">
      <div id="outro-pill">2027 · BREAK ONE LOOP</div>
    </div>
    <style>
      [data-composition-id="captions"] #caption-stage {{
        position: absolute;
        top: 1455px;
        left: 90px;
        width: 900px;
        height: 150px;
        display: flex;
        align-items: center;
        justify-content: center;
      }}
      [data-composition-id="captions"] .caption-pill {{
        position: absolute;
        max-width: 860px;
        padding: 14px 28px;
        border-radius: 14px;
        background: rgba(6, 7, 18, 0.88);
        border: 1px solid rgba(143, 196, 238, 0.28);
        box-shadow: 0 12px 34px rgba(0, 0, 0, 0.78);
        text-align: center;
        opacity: 0;
        visibility: hidden;
      }}
      [data-composition-id="captions"] .cap-word {{
        display: inline-block;
        font-family: "Inter", sans-serif;
        font-size: 42px;
        font-weight: 700;
        line-height: 1.22;
        margin: 0 6px;
        color: #a1a3a8;
      }}
      [data-composition-id="captions"] #outro-wrap {{
        position: absolute;
        top: 1465px;
        left: 90px;
        width: 900px;
        height: 120px;
        display: flex;
        align-items: center;
        justify-content: center;
      }}
      [data-composition-id="captions"] #outro-pill {{
        padding: 16px 34px;
        border-radius: 999px;
        background: rgba(20, 22, 34, 0.90);
        border: 1px solid rgba(255, 189, 64, 0.35);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.70);
        font-family: "Inter", sans-serif;
        font-size: 30px;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #ffffff;
        white-space: nowrap;
        opacity: 0;
        visibility: hidden;
      }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const CAPTION_BEATS = {beats_json};
        const tl = gsap.timeline({{ paused: true }});
        const stage = document.querySelector('[data-composition-id="captions"] #caption-stage');

        CAPTION_BEATS.forEach((beat) => {{
          const pill = document.createElement("div");
          pill.className = "caption-pill";
          const spans = beat.words.map((w) => {{
            const sp = document.createElement("span");
            sp.className = "cap-word";
            sp.textContent = w.text;
            pill.appendChild(sp);
            return {{ el: sp, word: w }};
          }});
          stage.appendChild(pill);

          tl.set(pill, {{ visibility: "visible", opacity: 0, y: 8 }}, beat.start);
          tl.to(pill, {{ opacity: 1, y: 0, duration: 0.09, ease: "power2.out" }}, beat.start);
          spans.forEach(({{ el, word }}) => {{
            tl.set(el, {{ color: word.accent ? "#ffbd40" : "#ffffff" }}, word.start);
          }});
          const fadeOutAt = Math.max(beat.start + 0.09, beat.end - 0.07);
          tl.to(pill, {{ opacity: 0, y: -4, duration: 0.07, ease: "power2.in" }}, fadeOutAt);
          tl.set(pill, {{ visibility: "hidden" }}, beat.end);
        }});

        const outro = '[data-composition-id="captions"] #outro-pill';
        tl.set(outro, {{ visibility: "visible", opacity: 0, y: 10 }}, 43.65);
        tl.to(outro, {{ opacity: 1, y: 0, duration: 0.25, ease: "power2.out" }}, 43.65);

        window.__timelines = window.__timelines || {{}};
        window.__timelines["captions"] = tl;
      }})();
    </script>
  </div>
</template>
"""


def main() -> None:
    transcript = json.loads(Path("assets/captions/transcript.json").read_text(encoding="utf-8"))
    beats = group_caption_beats(transcript)

    Path("index.html").write_text(build_index_html(), encoding="utf-8")
    comp_dir = Path("compositions")
    comp_dir.mkdir(parents=True, exist_ok=True)
    (comp_dir / "backdrop.html").write_text(build_backdrop_html(), encoding="utf-8")
    (comp_dir / "badges.html").write_text(build_badges_html(), encoding="utf-8")
    (comp_dir / "transitions.html").write_text(build_transitions_html(), encoding="utf-8")
    (comp_dir / "scene1.html").write_text(build_scene1_html(), encoding="utf-8")
    (comp_dir / "scene2.html").write_text(build_scene2_html(), encoding="utf-8")
    (comp_dir / "scene3.html").write_text(build_scene3_html(), encoding="utf-8")
    (comp_dir / "scene4.html").write_text(build_scene4_html(), encoding="utf-8")
    (comp_dir / "scene5.html").write_text(build_scene5_html(), encoding="utf-8")
    (comp_dir / "captions.html").write_text(build_captions_html(beats), encoding="utf-8")
    print(f"Wrote index.html and 9 compositions ({len(beats)} caption beats).")


if __name__ == "__main__":
    main()
