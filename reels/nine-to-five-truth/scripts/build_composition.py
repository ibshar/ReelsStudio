#!/usr/bin/env python3
"""Generate distinct editorial-cinema 1080x1920 HyperFrames composition for 'Is Having a 9-to-5 Job Really a Bad Thing?'."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

TOTAL_DURATION = 51.80

WORD_FIXES = {
    13: "fund",
    28: "real",
    76: "capped",
    105: "kills",
    120: "isn't",
}

WORD_MERGES = [
    (4, 6, "9-to-5"),
    (40, 41, "client-chasing"),
    (93, 95, "9-to-5"),
    (117, 119, "9-to-5"),
    (126, 127, "launchpad,"),
]

HIGHLIGHT_TOKENS = {
    "9-to-5",
    "trap",
    "hours",
    "fund",
    "dream",
    "monday",
    "bleak",
    "real",
    "math",
    "three",
    "unfair",
    "advantages",
    "zero",
    "client-chasing",
    "chaos",
    "guaranteed",
    "cash",
    "flow",
    "log",
    "off",
    "cage",
    "schedule",
    "autonomy",
    "capped",
    "upside",
    "40",
    "own",
    "smart",
    "builders",
    "silent",
    "investor",
    "salary",
    "rent",
    "kills",
    "panic",
    "side",
    "bets",
    "broke",
    "life",
    "sentence",
    "launchpad",
    "dollar",
    "leverage",
    "after",
}

PUNCT_AFTER = {
    9: "trap.",
    16: "dream,",
    20: "Monday.",
    22: "bleak...",
    29: "math.",
    38: "advantages:",
    42: "chaos,",
    48: "weeks,",
    57: "off.",
    65: "cage?",
    71: "schedule.",
    75: "autonomy,",
    77: "upside,",
    86: "own.",
    99: "investor.",
    104: "rent,",
    107: "panic,",
    115: "broke.",
    123: "sentence.",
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

        if idx == 30:
            start_t = 11.66
        elif idx == 58:
            start_t = 22.64
        elif idx == 87:
            start_t = 32.20
        elif idx == 116:
            start_t = 42.36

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
            b_end = round(ws[-1]["end"] + 0.22, 2)

        formatted.append(
            {
                "id": idx,
                "start": b_start,
                "end": b_end,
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


def write_index(root_dir: Path) -> None:
    html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>Is Having a 9-to-5 Job Really a Bad Thing?</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: #0b0e0d;
        font-family: "Inter", sans-serif;
      }}
      #root {{
        position: relative;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: #0b0e0d;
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

      <div id="scene1-layer" class="clip" data-composition-id="scene1" data-composition-src="compositions/scene1.html" data-start="0" data-duration="11.40" data-track-index="1"></div>
      <div id="scene2-layer" class="clip" data-composition-id="scene2" data-composition-src="compositions/scene2.html" data-start="11.45" data-duration="11.00" data-track-index="1"></div>
      <div id="scene3-layer" class="clip" data-composition-id="scene3" data-composition-src="compositions/scene3.html" data-start="22.50" data-duration="9.55" data-track-index="1"></div>
      <div id="scene4-layer" class="clip" data-composition-id="scene4" data-composition-src="compositions/scene4.html" data-start="32.10" data-duration="10.10" data-track-index="1"></div>
      <div id="scene5-layer" class="clip" data-composition-id="scene5" data-composition-src="compositions/scene5.html" data-start="42.25" data-duration="9.55" data-track-index="1"></div>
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
    """Editorial cinema vignette overlay, subtle warm film dust, and clean bottom progress bar."""
    html = f"""<template id="backdrop-template">
  <div data-composition-id="backdrop" data-width="1080" data-height="1920" data-duration="{TOTAL_DURATION:.2f}">
    <svg id="editorial-chrome" viewBox="0 0 1080 1920" width="1080" height="1920" data-layout-ignore="true">
      <!-- Subtle Documentary Letterbox Hairlines -->
      <line x1="90" y1="156" x2="990" y2="156" stroke="rgba(245, 240, 230, 0.16)" stroke-width="1.5" />
      <line x1="90" y1="1688" x2="990" y2="1688" stroke="rgba(245, 240, 230, 0.16)" stroke-width="1.5" />

      <!-- Warm Editorial Gold Progress Rule -->
      <rect x="90" y="1720" width="900" height="5" rx="2.5" fill="rgba(245, 240, 230, 0.12)" />
      <rect id="editorial-progress" x="90" y="1720" width="900" height="5" rx="2.5" fill="#e8b84b" />
    </svg>
    <svg id="film-dust" viewBox="0 0 1080 1920" width="1080" height="1920" data-layout-allow-overflow="true"></svg>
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
        const dustSvg = document.querySelector('[data-composition-id="backdrop"] #film-dust');
        const rng = createRng(40495);

        for (let i = 0; i < 36; i++) {{
          const c = document.createElementNS(svgNS, "circle");
          const cx = 70 + Math.round(rng() * 940);
          const cy = 180 + Math.round(rng() * 1450);
          const r = (1.0 + rng() * 1.8).toFixed(2);
          const op = (0.12 + rng() * 0.24).toFixed(2);
          c.setAttribute("cx", cx);
          c.setAttribute("cy", cy);
          c.setAttribute("r", r);
          c.setAttribute("fill", i % 3 === 0 ? "#e8b84b" : "#f5f0e6");
          c.setAttribute("opacity", op);
          dustSvg.appendChild(c);
          tl.to(c, {{ y: -35 - rng() * 45, x: (rng() - 0.5) * 28, duration: {TOTAL_DURATION:.2f}, ease: "none" }}, 0);
        }}

        tl.fromTo('[data-composition-id="backdrop"] #editorial-progress',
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
    (comp_dir / "backdrop.html").write_text(html, encoding="utf-8")


def write_badges(comp_dir: Path) -> None:
    """Editorial magazine chapter mastheads."""
    html = f"""<template id="badges-template">
  <div data-composition-id="badges" data-width="1080" data-height="1920" data-duration="{TOTAL_DURATION:.2f}">
    <div class="badge-stage" data-layout-allow-safe-zone="true">
      <div id="badge-1" class="chapter-header">
        <div class="chapter-pill">01 · THE INTERNET MYTH</div>
        <div class="chapter-title">IS A 9-TO-5 REALLY A TRAP?</div>
      </div>
      <div id="badge-2" class="chapter-header">
        <div class="chapter-pill">02 · THE HIDDEN MATH</div>
        <div class="chapter-title">3 UNFAIR ADVANTAGES</div>
      </div>
      <div id="badge-3" class="chapter-header">
        <div class="chapter-pill">03 · THE REAL CULPRIT</div>
        <div class="chapter-title">WHY IT FEELS LIKE A CAGE</div>
      </div>
      <div id="badge-4" class="chapter-header">
        <div class="chapter-pill">04 · THE ASYMMETRIC PLAY</div>
        <div class="chapter-title">YOUR SILENT INVESTOR</div>
      </div>
      <div id="badge-5" class="chapter-header">
        <div class="chapter-pill">05 · THE VERDICT</div>
        <div class="chapter-title">LAUNCHPAD, NOT PRISON</div>
      </div>
    </div>
    <style>
      [data-composition-id="badges"] .badge-stage {{
        position: absolute;
        top: 184px;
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
        max-width: 880px;
      }}
      [data-composition-id="badges"] .chapter-pill {{
        padding: 7px 22px;
        border-radius: 999px;
        background: rgba(232, 184, 75, 0.16);
        border: 1.5px solid rgba(232, 184, 75, 0.58);
        font-family: "Inter", sans-serif;
        font-size: 28px;
        font-weight: 700;
        letter-spacing: 0.12em;
        color: #e8b84b;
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
        showBadge("#badge-1", 0.05, 11.35);
        showBadge("#badge-2", 11.45, 22.40);
        showBadge("#badge-3", 22.50, 32.00);
        showBadge("#badge-4", 32.10, 42.15);

        const b5 = '[data-composition-id="badges"] #badge-5';
        tl.set(b5, {{ visibility: "visible", opacity: 0, y: 12 }}, 42.25);
        tl.to(b5, {{ opacity: 1, y: 0, duration: 0.22, ease: "power3.out" }}, 42.25);

        window.__timelines = window.__timelines || {{}};
        window.__timelines["badges"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (comp_dir / "badges.html").write_text(html, encoding="utf-8")


def write_scene1(comp_dir: Path) -> None:
    """Scene 1 (0.00 - 11.40s): Office tower photo + floating myth chips + weekly ticker."""
    html = """<template id="scene1-template">
  <div data-composition-id="scene1" data-width="1080" data-height="1920" data-duration="11.40">
    <div class="photo-wrap" data-layout-allow-overflow="true">
      <img id="s1-photo" src="assets/media/scene1_trap.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <!-- Top Editorial Weekly Ticker (Y: 375..450) -->
      <g transform="translate(90, 375)" data-layout-allow-safe-zone="true">
        <rect width="900" height="68" rx="14" fill="rgba(11, 14, 13, 0.80)" stroke="rgba(245, 240, 230, 0.20)" stroke-width="1.5" />
        <text x="28" y="44" class="lbl-sm" fill="#e8b84b">MON – FRI</text>
        <text x="215" y="44" class="lbl-sm" fill="#f5f0e6">9:00 AM → 5:00 PM</text>
        <rect id="s1-week-bar" x="595" y="25" width="275" height="18" rx="9" fill="rgba(251, 113, 133, 0.25)" />
        <rect id="s1-week-fill" x="595" y="25" width="275" height="18" rx="9" fill="#fb7185" />
      </g>

      <!-- Staggered Editorial Callout Chips Letting Tower Photography Breathe (Y: 500..1150) -->
      <g id="s1-chip-1" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="90" y="545" width="420" height="118" rx="16" fill="rgba(14, 18, 16, 0.88)" stroke="#fb7185" stroke-width="2" />
        <text x="120" y="595" class="chip-kicker" fill="#fb7185">CRITIC CLAIM #1</text>
        <text x="120" y="638" class="chip-val" fill="#f5f0e6">Trading hours for pay</text>
      </g>

      <g id="s1-chip-2" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="570" y="730" width="420" height="118" rx="16" fill="rgba(14, 18, 16, 0.88)" stroke="#e8b84b" stroke-width="2" />
        <text x="600" y="780" class="chip-kicker" fill="#e8b84b">CRITIC CLAIM #2</text>
        <text x="600" y="823" class="chip-val" fill="#f5f0e6">Funding their dream</text>
      </g>

      <g id="s1-chip-3" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="90" y="925" width="465" height="118" rx="16" fill="rgba(14, 18, 16, 0.90)" stroke="#34d399" stroke-width="2" />
        <text x="120" y="975" class="chip-kicker" fill="#34d399">UNTIL YOU CHECK</text>
        <text x="120" y="1018" class="chip-val" fill="#f5f0e6">The real math behind it</text>
      </g>

      <!-- Lower Editorial Verdict Bar (Y: 1215..1365) -->
      <g transform="translate(90, 1215)" data-layout-allow-safe-zone="true">
        <g id="s1-lower-bar" opacity="0">
          <rect width="900" height="145" rx="18" fill="rgba(11, 14, 13, 0.90)" stroke="rgba(232, 184, 75, 0.35)" stroke-width="2" />
          <text x="32" y="54" class="chip-kicker" fill="#e8b84b">SOCIAL MEDIA NARRATIVE</text>
          <text id="s1-narr-state" x="868" y="54" text-anchor="end" class="chip-kicker" fill="#fb7185">SOUNDS BLEAK</text>
          <rect x="32" y="84" width="836" height="20" rx="10" fill="rgba(245, 240, 230, 0.10)" />
          <rect id="s1-tension-bar" x="32" y="84" width="640" height="20" rx="10" fill="#fb7185" />
        </g>
      </g>
    </svg>
    <style>
      [data-composition-id="scene1"] .photo-wrap {
        position: absolute;
        inset: 0;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
      }
      [data-composition-id="scene1"] #s1-photo {
        width: 1080px;
        height: 1920px;
        object-fit: cover;
        transform-origin: center center;
      }
      [data-composition-id="scene1"] .photo-tint {
        position: absolute;
        inset: 0;
        background: linear-gradient(180deg, rgba(11, 14, 13, 0.86) 0%, rgba(11, 14, 13, 0.36) 22%, rgba(11, 14, 13, 0.16) 44%, rgba(11, 14, 13, 0.32) 66%, rgba(11, 14, 13, 0.92) 82%, rgba(11, 14, 13, 0.98) 100%);
      }
      [data-composition-id="scene1"] svg { position: absolute; inset: 0; width: 1080px; height: 1920px; }
      [data-composition-id="scene1"] .lbl-sm { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 700; }
      [data-composition-id="scene1"] .chip-kicker { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.06em; }
      [data-composition-id="scene1"] .chip-val { font-family: "Inter", sans-serif; font-size: 30px; font-weight: 600; }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {
        const tl = gsap.timeline({ paused: true });
        const q = (s) => '[data-composition-id="scene1"] ' + s;

        tl.fromTo(q("#s1-photo"), { scale: 1.0, y: 0 }, { scale: 1.08, y: -24, duration: 11.40, ease: "none" }, 0);
        tl.fromTo(q("#s1-week-fill"), { scaleX: 0.12, transformOrigin: "left center" }, { scaleX: 1, duration: 7.8, ease: "power1.inOut" }, 0.3);

        tl.fromTo(q("#s1-lower-bar"), { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 0.35);
        tl.fromTo(q("#s1-chip-1"), { opacity: 0, x: -30 }, { opacity: 1, x: 0, duration: 0.35, ease: "power3.out" }, 3.20);
        tl.fromTo(q("#s1-chip-2"), { opacity: 0, x: 30 }, { opacity: 1, x: 0, duration: 0.35, ease: "power3.out" }, 4.85);
        tl.fromTo(q("#s1-chip-3"), { opacity: 0, x: -30 }, { opacity: 1, x: 0, duration: 0.38, ease: "back.out(1.3)" }, 9.45);

        tl.to(q("#s1-tension-bar"), { fill: "#34d399", width: 836, duration: 0.65, ease: "power2.out" }, 9.65);
        tl.to(q("#s1-narr-state"), {
          duration: 0.2,
          onComplete: () => {
            const el = document.querySelector(q("#s1-narr-state"));
            if (el) { el.textContent = "CHECK THE MATH"; el.setAttribute("fill", "#34d399"); }
          },
          onReverseComplete: () => {
            const el = document.querySelector(q("#s1-narr-state"));
            if (el) { el.textContent = "SOUNDS BLEAK"; el.setAttribute("fill", "#fb7185"); }
          }
        }, 9.65);

        window.__timelines = window.__timelines || {};
        window.__timelines["scene1"] = tl;
      })();
    </script>
  </div>
</template>
"""
    (comp_dir / "scene1.html").write_text(html, encoding="utf-8")


def write_scene2(comp_dir: Path) -> None:
    """Scene 2 (11.45 - 22.45s): Luxury watch/desk photo + payday ribbon + 3 advantage strips."""
    html = """<template id="scene2-template">
  <div data-composition-id="scene2" data-width="1080" data-height="1920" data-duration="11.00">
    <div class="photo-wrap" data-layout-allow-overflow="true">
      <img id="s2-photo" src="assets/media/scene2_stability.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <!-- Upper-Mid Payday Cadence Strip (Y: 375..465, leaves lamp & watch visible below) -->
      <g transform="translate(90, 375)" data-layout-allow-safe-zone="true">
        <rect width="900" height="84" rx="14" fill="rgba(11, 14, 13, 0.80)" stroke="rgba(52, 211, 153, 0.35)" stroke-width="1.5" />
        <text x="28" y="34" class="lbl-sm" fill="#34d399">BI-WEEKLY DEPOSIT</text>
        <text x="485" y="34" text-anchor="middle" class="lbl-sm" fill="#e8b84b">DAY 14 · PAID</text>
        <text x="872" y="34" text-anchor="end" class="lbl-sm" fill="#e8b84b">DAY 28 · PAID</text>
        <rect x="28" y="52" width="844" height="12" rx="6" fill="rgba(245, 240, 230, 0.14)" />
        <rect id="s2-pay-bar" x="28" y="52" width="844" height="12" rx="6" fill="#34d399" />
      </g>

      <!-- 3 Frosted-Emerald Editorial Advantage Rows in Lower Desk Zone (Y: 965..1370) -->
      <g id="s2-adv-1" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="90" y="965" width="900" height="118" rx="16" fill="rgba(11, 14, 13, 0.88)" stroke="#34d399" stroke-width="2" />
        <text x="124" y="1016" class="row-num" fill="#34d399">01</text>
        <text x="200" y="1014" class="row-title" fill="#f5f0e6">ZERO CLIENT-CHASING CHAOS</text>
        <text x="200" y="1056" class="row-sub" fill="#d1d5db">Steady pipeline without cold outreach</text>
      </g>

      <g id="s2-adv-2" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="90" y="1105" width="900" height="118" rx="16" fill="rgba(11, 14, 13, 0.88)" stroke="#e8b84b" stroke-width="2" />
        <text x="124" y="1156" class="row-num" fill="#e8b84b">02</text>
        <text x="200" y="1154" class="row-title" fill="#f5f0e6">GUARANTEED CASH FLOW</text>
        <text x="200" y="1196" class="row-sub" fill="#d1d5db">Predictable income every two weeks</text>
      </g>

      <g id="s2-adv-3" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="90" y="1245" width="900" height="118" rx="16" fill="rgba(11, 14, 13, 0.88)" stroke="#a7f3d0" stroke-width="2" />
        <text x="124" y="1296" class="row-num" fill="#a7f3d0">03</text>
        <text x="200" y="1294" class="row-title" fill="#f5f0e6">TRUE BRAIN LOG-OFF</text>
        <text x="200" y="1336" class="row-sub" fill="#d1d5db">Protected nights to think and recover</text>
      </g>
    </svg>
    <style>
      [data-composition-id="scene2"] .photo-wrap {
        position: absolute;
        inset: 0;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
      }
      [data-composition-id="scene2"] #s2-photo {
        width: 1080px;
        height: 1920px;
        object-fit: cover;
        transform-origin: center center;
      }
      [data-composition-id="scene2"] .photo-tint {
        position: absolute;
        inset: 0;
        background: linear-gradient(180deg, rgba(11, 14, 13, 0.86) 0%, rgba(11, 14, 13, 0.34) 22%, rgba(11, 14, 13, 0.12) 44%, rgba(11, 14, 13, 0.32) 66%, rgba(11, 14, 13, 0.92) 82%, rgba(11, 14, 13, 0.98) 100%);
      }
      [data-composition-id="scene2"] svg { position: absolute; inset: 0; width: 1080px; height: 1920px; }
      [data-composition-id="scene2"] .lbl-sm { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 700; }
      [data-composition-id="scene2"] .row-num { font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 50px; font-weight: 700; }
      [data-composition-id="scene2"] .row-title { font-family: "Inter", sans-serif; font-size: 30px; font-weight: 800; letter-spacing: 0.03em; }
      [data-composition-id="scene2"] .row-sub { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 500; }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {
        const tl = gsap.timeline({ paused: true });
        const q = (s) => '[data-composition-id="scene2"] ' + s;

        tl.fromTo(q("#s2-photo"), { scale: 1.07, y: -12 }, { scale: 1.0, y: 12, duration: 11.00, ease: "none" }, 0);
        tl.fromTo(q("#s2-pay-bar"), { scaleX: 0.08, transformOrigin: "left center" }, { scaleX: 1, duration: 8.5, ease: "power1.inOut" }, 0.3);

        tl.fromTo(q("#s2-adv-1"), { opacity: 0, y: 22 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 3.75);
        tl.fromTo(q("#s2-adv-2"), { opacity: 0, y: 22 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 6.05);
        tl.fromTo(q("#s2-adv-3"), { opacity: 0, y: 22 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 8.60);

        window.__timelines = window.__timelines || {};
        window.__timelines["scene2"] = tl;
      })();
    </script>
  </div>
</template>
"""
    (comp_dir / "scene2.html").write_text(html, encoding="utf-8")


def write_scene3(comp_dir: Path) -> None:
    """Scene 3 (22.50 - 32.05s): Blind-shadow wall photo + diagnostic split + 3 friction bars."""
    html = """<template id="scene3-template">
  <div data-composition-id="scene3" data-width="1080" data-height="1920" data-duration="9.55">
    <div class="photo-wrap" data-layout-allow-overflow="true">
      <img id="s3-photo" src="assets/media/scene3_cage.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <!-- Top Diagnostic Comparison Banner (Y: 375..465) -->
      <g transform="translate(90, 375)" data-layout-allow-safe-zone="true">
        <rect width="900" height="84" rx="14" fill="rgba(11, 14, 13, 0.86)" stroke="rgba(251, 113, 133, 0.45)" stroke-width="1.5" />
        <rect x="16" y="16" width="290" height="52" rx="10" fill="rgba(52, 211, 153, 0.18)" stroke="#34d399" stroke-width="1.5" />
        <text x="161" y="51" text-anchor="middle" class="lbl-sm" fill="#34d399">SCHEDULE: OK</text>
        <text x="610" y="51" text-anchor="middle" class="lbl-sm" fill="#fb7185">OWNERSHIP: LOCKED AT 0%</text>
      </g>

      <!-- 3 Clean Diagnostic Friction Meters (Y: 810..1335, keeping upper diagonal light shadow clear!) -->
      <g id="s3-row-1" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="90" y="810" width="900" height="155" rx="18" fill="rgba(11, 14, 13, 0.88)" stroke="#fb7185" stroke-width="2" />
        <text x="124" y="864" class="row-title" fill="#fb7185">01 · ZERO AUTONOMY</text>
        <text x="956" y="864" text-anchor="end" class="row-sub" fill="#f5f0e6">No control over time</text>
        <rect x="124" y="896" width="832" height="24" rx="12" fill="rgba(245, 240, 230, 0.10)" />
        <rect id="s3-bar-1" x="124" y="896" width="130" height="24" rx="12" fill="#fb7185" />
      </g>

      <g id="s3-row-2" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="90" y="995" width="900" height="155" rx="18" fill="rgba(11, 14, 13, 0.88)" stroke="#e8b84b" stroke-width="2" />
        <text x="124" y="1049" class="row-title" fill="#e8b84b">02 · CAPPED UPSIDE</text>
        <text x="956" y="1049" text-anchor="end" class="row-sub" fill="#f5f0e6">Flat wage ceiling</text>
        <line x1="124" y1="1086" x2="956" y2="1086" stroke="#fb7185" stroke-width="3" stroke-dasharray="10 8" />
        <path d="M 124 1122 L 420 1098 L 956 1098" fill="none" stroke="#e8b84b" stroke-width="5" />
      </g>

      <g id="s3-row-3" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="90" y="1180" width="900" height="155" rx="18" fill="rgba(11, 14, 13, 0.88)" stroke="#f5f0e6" stroke-width="1.5" />
        <text x="124" y="1234" class="row-title" fill="#f5f0e6">03 · NO OWNERSHIP</text>
        <text x="956" y="1234" text-anchor="end" class="row-title" fill="#fb7185">40 HRS · 0% EQUITY</text>
        <rect x="124" y="1266" width="832" height="24" rx="12" fill="rgba(251, 113, 133, 0.22)" />
        <rect x="124" y="1266" width="832" height="24" rx="12" fill="none" stroke="#fb7185" stroke-width="2" />
      </g>
    </svg>
    <style>
      [data-composition-id="scene3"] .photo-wrap {
        position: absolute;
        inset: 0;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
      }
      [data-composition-id="scene3"] #s3-photo {
        width: 1080px;
        height: 1920px;
        object-fit: cover;
        transform-origin: center center;
      }
      [data-composition-id="scene3"] .photo-tint {
        position: absolute;
        inset: 0;
        background: linear-gradient(180deg, rgba(11, 14, 13, 0.86) 0%, rgba(11, 14, 13, 0.36) 22%, rgba(11, 14, 13, 0.16) 44%, rgba(11, 14, 13, 0.32) 66%, rgba(11, 14, 13, 0.92) 82%, rgba(11, 14, 13, 0.98) 100%);
      }
      [data-composition-id="scene3"] svg { position: absolute; inset: 0; width: 1080px; height: 1920px; }
      [data-composition-id="scene3"] .lbl-sm { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; }
      [data-composition-id="scene3"] .row-title { font-family: "Inter", sans-serif; font-size: 32px; font-weight: 800; letter-spacing: 0.04em; }
      [data-composition-id="scene3"] .row-sub { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 600; }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {
        const tl = gsap.timeline({ paused: true });
        const q = (s) => '[data-composition-id="scene3"] ' + s;

        tl.fromTo(q("#s3-photo"), { scale: 1.02, x: -10 }, { scale: 1.09, x: 14, duration: 9.55, ease: "none" }, 0);
        tl.fromTo(q("#s3-row-1"), { opacity: 0, x: -28 }, { opacity: 1, x: 0, duration: 0.34, ease: "power3.out" }, 4.45);
        tl.fromTo(q("#s3-row-2"), { opacity: 0, x: 28 }, { opacity: 1, x: 0, duration: 0.34, ease: "power3.out" }, 6.05);
        tl.fromTo(q("#s3-row-3"), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.34, ease: "power3.out" }, 7.85);

        window.__timelines = window.__timelines || {};
        window.__timelines["scene3"] = tl;
      })();
    </script>
  </div>
</template>
"""
    (comp_dir / "scene3.html").write_text(html, encoding="utf-8")


def write_scene4(comp_dir: Path) -> None:
    """Scene 4 (32.10 - 42.20s): Warm bokeh studio atmosphere + capital split + compounding chart."""
    html = """<template id="scene4-template">
  <div data-composition-id="scene4" data-width="1080" data-height="1920" data-duration="10.10">
    <!-- Painterly Warm Editorial Studio Atmosphere (Blurred City Bokeh + Golden Desk Rim Light) -->
    <svg id="s4-atmos" viewBox="0 0 1080 1920" width="1080" height="1920" data-layout-ignore="true">
      <defs>
        <linearGradient id="s4Bg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#0d1310" />
          <stop offset="48%" stop-color="#17241d" />
          <stop offset="100%" stop-color="#0b0e0d" />
        </linearGradient>
        <radialGradient id="s4Lamp" cx="72%" cy="34%" r="48%">
          <stop offset="0%" stop-color="#e8b84b" stop-opacity="0.34" />
          <stop offset="55%" stop-color="#34d399" stop-opacity="0.10" />
          <stop offset="100%" stop-color="#0b0e0d" stop-opacity="0" />
        </radialGradient>
        <filter id="s4Blur">
          <feGaussianBlur stdDeviation="24" />
        </filter>
      </defs>
      <rect width="1080" height="1920" fill="url(#s4Bg)" />
      <rect width="1080" height="1920" fill="url(#s4Lamp)" />
      <g id="s4-bokeh" filter="url(#s4Blur)">
        <circle cx="210" cy="560" r="68" fill="#e8b84b" opacity="0.20" />
        <circle cx="830" cy="490" r="95" fill="#e8b84b" opacity="0.22" />
        <circle cx="660" cy="760" r="78" fill="#34d399" opacity="0.18" />
        <circle cx="320" cy="860" r="62" fill="#34d399" opacity="0.15" />
      </g>
    </svg>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <!-- Capital Split Header Bar (Y: 380..485) -->
      <g transform="translate(90, 380)" data-layout-allow-safe-zone="true">
        <text x="0" y="24" class="lbl-sm" fill="#e8b84b">SALARY ALLOCATION · SILENT INVESTOR MODEL</text>
        <rect x="0" y="44" width="900" height="50" rx="12" fill="rgba(245, 240, 230, 0.08)" />
        <rect id="s4-rent-bar" x="0" y="44" width="560" height="50" rx="12" fill="#34d399" opacity="0.90" />
        <rect id="s4-bet-bar" x="568" y="44" width="332" height="50" rx="12" fill="#e8b84b" />
        <text x="280" y="79" text-anchor="middle" class="lbl-sm" fill="#0b0e0d">RENT &amp; BILLS COVERED</text>
        <text x="734" y="79" text-anchor="middle" class="lbl-sm" fill="#0b0e0d">SIDE BETS</text>
      </g>

      <!-- Large Editorial Compounding Chart Card (Y: 525..990) -->
      <g transform="translate(90, 525)" data-layout-allow-safe-zone="true">
        <rect width="900" height="465" rx="22" fill="rgba(11, 14, 13, 0.84)" stroke="rgba(232, 184, 75, 0.42)" stroke-width="2" />
        <text x="36" y="56" class="card-title" fill="#f5f0e6">COMPOUNDING CURVE</text>
        <text x="864" y="56" text-anchor="end" class="card-title" fill="#34d399">ZERO PANIC</text>
        <line x1="36" y1="145" x2="864" y2="145" stroke="rgba(245,240,230,0.08)" stroke-width="1.5" />
        <line x1="36" y1="245" x2="864" y2="245" stroke="rgba(245,240,230,0.08)" stroke-width="1.5" />
        <line x1="36" y1="345" x2="864" y2="345" stroke="rgba(245,240,230,0.14)" stroke-width="1.5" />
        <line x1="36" y1="315" x2="864" y2="315" stroke="#34d399" stroke-width="4" stroke-dasharray="10 8" />
        <text x="36" y="395" class="lbl-sm" fill="#34d399">BASE SALARY FLOOR (RENT SECURED)</text>
        <path id="s4-curve" d="M 36 335 C 280 330, 520 280, 864 108" fill="none" stroke="#e8b84b" stroke-width="7" stroke-linecap="round" class="glow-gold" />
        <circle id="s4-tip" cx="864" cy="108" r="12" fill="#e8b84b" class="glow-gold" opacity="0" />
      </g>

      <!-- 3 Clean Investor Output Cards (Y: 1030..1360) -->
      <g id="s4-card-1" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="90" y="1030" width="282" height="330" rx="18" fill="rgba(11, 14, 13, 0.88)" stroke="#34d399" stroke-width="2" />
        <text x="120" y="1086" class="card-title" fill="#34d399">PAYS RENT</text>
        <text x="120" y="1142" class="card-sub" fill="#f5f0e6">Living costs</text>
        <text x="120" y="1184" class="card-sub" fill="#f5f0e6">handled</text>
        <rect x="120" y="1285" width="222" height="14" rx="7" fill="#34d399" />
      </g>

      <g id="s4-card-2" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="399" y="1030" width="282" height="330" rx="18" fill="rgba(11, 14, 13, 0.88)" stroke="#f5f0e6" stroke-width="1.5" />
        <text x="429" y="1086" class="card-title" fill="#f5f0e6">KILLS PANIC</text>
        <text x="429" y="1142" class="card-sub" fill="#d1d5db">Zero forced</text>
        <text x="429" y="1184" class="card-sub" fill="#d1d5db">bad decisions</text>
        <text x="429" y="1302" class="hero-stat" fill="#34d399">0%</text>
      </g>

      <g id="s4-card-3" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="708" y="1030" width="282" height="330" rx="18" fill="rgba(11, 14, 13, 0.88)" stroke="#e8b84b" stroke-width="2" />
        <text x="738" y="1086" class="card-title" fill="#e8b84b">SIDE BETS</text>
        <text x="738" y="1142" class="card-sub" fill="#f5f0e6">Funded with</text>
        <text x="738" y="1184" class="card-sub" fill="#f5f0e6">zero ruin</text>
        <path d="M 738 1308 Q 830 1300 945 1235" fill="none" stroke="#e8b84b" stroke-width="6" stroke-linecap="round" />
      </g>
    </svg>
    <style>
      [data-composition-id="scene4"] svg { position: absolute; inset: 0; width: 1080px; height: 1920px; }
      [data-composition-id="scene4"] .lbl-sm { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; }
      [data-composition-id="scene4"] .card-title { font-family: "Inter", sans-serif; font-size: 30px; font-weight: 800; letter-spacing: 0.04em; }
      [data-composition-id="scene4"] .card-sub { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 500; }
      [data-composition-id="scene4"] .hero-stat { font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 62px; font-weight: 700; }
      [data-composition-id="scene4"] .glow-gold { filter: drop-shadow(0 0 10px rgba(232, 184, 75, 0.60)); }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {
        const tl = gsap.timeline({ paused: true });
        const q = (s) => '[data-composition-id="scene4"] ' + s;

        tl.to(q("#s4-bokeh"), { y: -26, duration: 10.10, ease: "none" }, 0);
        tl.fromTo(q("#s4-rent-bar"), { scaleX: 0.1, transformOrigin: "left center" }, { scaleX: 1, duration: 1.1, ease: "power2.out" }, 0.25);
        tl.fromTo(q("#s4-bet-bar"), { scaleX: 0.05, transformOrigin: "left center" }, { scaleX: 1, duration: 1.3, ease: "power2.out" }, 0.65);

        tl.fromTo(q("#s4-curve"), { strokeDasharray: 1000, strokeDashoffset: 1000 }, { strokeDashoffset: 0, duration: 4.5, ease: "power2.out" }, 3.4);
        tl.to(q("#s4-tip"), { opacity: 1, duration: 0.3 }, 7.7);

        tl.fromTo(q("#s4-card-1"), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.34, ease: "back.out(1.3)" }, 4.45);
        tl.fromTo(q("#s4-card-2"), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.34, ease: "back.out(1.3)" }, 5.90);
        tl.fromTo(q("#s4-card-3"), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.34, ease: "back.out(1.3)" }, 7.60);

        window.__timelines = window.__timelines || {};
        window.__timelines["scene4"] = tl;
      })();
    </script>
  </div>
</template>
"""
    (comp_dir / "scene4.html").write_text(html, encoding="utf-8")


def write_scene5(comp_dir: Path) -> None:
    """Scene 5 (42.25 - 51.80s): Golden sunrise architectural skyline + evening leverage + action cards."""
    html = """<template id="scene5-template">
  <div data-composition-id="scene5" data-width="1080" data-height="1920" data-duration="9.55">
    <!-- Atmospheric Golden-Hour Sunrise Skyline Backdrop -->
    <svg id="s5-sky" viewBox="0 0 1080 1920" width="1080" height="1920" data-layout-ignore="true">
      <defs>
        <linearGradient id="s5SkyGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#0b0e0d" />
          <stop offset="36%" stop-color="#192820" />
          <stop offset="62%" stop-color="#5a4320" />
          <stop offset="100%" stop-color="#0b0e0d" />
        </linearGradient>
        <radialGradient id="s5Sun" cx="50%" cy="54%" r="44%">
          <stop offset="0%" stop-color="#ffe599" stop-opacity="0.52" />
          <stop offset="45%" stop-color="#e8b84b" stop-opacity="0.22" />
          <stop offset="100%" stop-color="#0b0e0d" stop-opacity="0" />
        </radialGradient>
        <linearGradient id="s5TowerGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#141c18" />
          <stop offset="100%" stop-color="#0b0e0d" />
        </linearGradient>
      </defs>
      <rect width="1080" height="1920" fill="url(#s5SkyGrad)" />
      <rect id="s5-sun-glow" width="1080" height="1920" fill="url(#s5Sun)" />
      <g id="s5-skyline" fill="url(#s5TowerGrad)" opacity="0.96">
        <rect x="0" y="900" width="120" height="220" />
        <rect x="130" y="830" width="140" height="290" />
        <rect x="285" y="880" width="110" height="240" />
        <rect x="410" y="790" width="150" height="330" />
        <rect x="575" y="845" width="130" height="275" />
        <rect x="720" y="805" width="155" height="315" />
        <rect x="890" y="870" width="190" height="250" />
        <rect x="0" y="975" width="1080" height="945" fill="#0b0e0d" />
      </g>
    </svg>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <!-- After-Hours Leverage Header Strip (Y: 380..470) -->
      <g transform="translate(90, 380)" data-layout-allow-safe-zone="true">
        <text x="0" y="24" class="lbl-sm" fill="#e8b84b">AFTER HOURS · 5:00 PM → 9:00 PM</text>
        <g id="s5-blocks" transform="translate(0, 42)"></g>
      </g>

      <!-- Upward Launchpad Trajectory Rising Over Skyline (X: 540, Y: 530..930) -->
      <g transform="translate(540, 740)">
        <path d="M -220 120 Q 0 58 220 120" fill="none" stroke="#34d399" stroke-width="5" />
        <path id="s5-arrow" d="M 0 92 L 0 -175" fill="none" stroke="#e8b84b" stroke-width="9" stroke-linecap="round" class="glow-gold" />
        <polygon id="s5-tip" points="0,-212 -26,-152 26,-152" fill="#e8b84b" class="glow-gold" />
        <rect x="-200" y="132" width="400" height="60" rx="12" fill="rgba(11, 14, 13, 0.90)" stroke="#e8b84b" stroke-width="2" />
        <text x="0" y="173" text-anchor="middle" class="hero-tag">YOUR LAUNCHPAD</text>
      </g>

      <!-- Dual Action Cards (Y: 985..1175) -->
      <g id="s5-act-1" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="90" y="985" width="430" height="190" rx="18" fill="rgba(11, 14, 13, 0.88)" stroke="#34d399" stroke-width="2" />
        <text x="124" y="1042" class="card-title" fill="#34d399">1 · KEEP SURPLUS</text>
        <text x="124" y="1090" class="card-sub" fill="#f5f0e6">Stop spending every</text>
        <text x="124" y="1132" class="card-sub" fill="#f5f0e6">dollar you earn</text>
      </g>

      <g id="s5-act-2" opacity="0" data-layout-allow-safe-zone="true">
        <rect x="560" y="985" width="430" height="190" rx="18" fill="rgba(11, 14, 13, 0.88)" stroke="#e8b84b" stroke-width="2" />
        <text x="594" y="1042" class="card-title" fill="#e8b84b">2 · BUILD LEVERAGE</text>
        <text x="594" y="1090" class="card-sub" fill="#f5f0e6">Compound assets</text>
        <text x="594" y="1132" class="card-sub" fill="#f5f0e6">after hours</text>
      </g>

      <!-- Lower Readiness Bar (Y: 1215..1360) -->
      <g transform="translate(90, 1215)" data-layout-allow-safe-zone="true">
        <g id="s5-console" opacity="0">
          <rect width="900" height="145" rx="18" fill="rgba(11, 14, 13, 0.90)" stroke="rgba(232, 184, 75, 0.45)" stroke-width="2" />
          <text x="32" y="54" class="card-title" fill="#f5f0e6">OPTIONALITY STATUS</text>
          <text x="868" y="54" text-anchor="end" class="card-title" fill="#e8b84b">SALARY + EQUITY</text>
          <rect x="32" y="86" width="836" height="22" rx="11" fill="rgba(245, 240, 230, 0.10)" />
          <rect id="s5-ready-bar" x="32" y="86" width="836" height="22" rx="11" fill="#e8b84b" class="glow-gold" />
        </g>
      </g>
    </svg>
    <style>
      [data-composition-id="scene5"] svg { position: absolute; inset: 0; width: 1080px; height: 1920px; }
      [data-composition-id="scene5"] .lbl-sm { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; }
      [data-composition-id="scene5"] .hero-tag { font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 46px; font-weight: 700; fill: #e8b84b; letter-spacing: 0.06em; }
      [data-composition-id="scene5"] .card-title { font-family: "Inter", sans-serif; font-size: 30px; font-weight: 800; letter-spacing: 0.04em; }
      [data-composition-id="scene5"] .card-sub { font-family: "Inter", sans-serif; font-size: 28px; font-weight: 500; }
      [data-composition-id="scene5"] .glow-gold { filter: drop-shadow(0 0 12px rgba(232, 184, 75, 0.65)); }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {
        const svgNS = "http://www.w3.org/2000/svg";
        const q = (s) => '[data-composition-id="scene5"] ' + s;
        const grp = document.querySelector(q("#s5-blocks"));
        const labels = ["5 PM", "6 PM", "7 PM", "8 PM"];
        const rects = [];
        labels.forEach((lbl, idx) => {
          const x = idx * 230;
          const r = document.createElementNS(svgNS, "rect");
          r.setAttribute("x", x);
          r.setAttribute("y", 0);
          r.setAttribute("width", 210);
          r.setAttribute("height", 48);
          r.setAttribute("rx", 10);
          r.setAttribute("fill", "rgba(11, 14, 13, 0.80)");
          r.setAttribute("stroke", "#e8b84b");
          r.setAttribute("stroke-width", "2");
          grp.appendChild(r);

          const t = document.createElementNS(svgNS, "text");
          t.setAttribute("x", x + 105);
          t.setAttribute("y", 34);
          t.setAttribute("text-anchor", "middle");
          t.setAttribute("font-family", "Inter, sans-serif");
          t.setAttribute("font-size", "28");
          t.setAttribute("font-weight", "800");
          t.setAttribute("fill", "#e8b84b");
          t.textContent = lbl;
          grp.appendChild(t);
          rects.push(r);
        });

        const tl = gsap.timeline({ paused: true });
        tl.fromTo(q("#s5-skyline"), { y: 20 }, { y: -10, duration: 9.55, ease: "none" }, 0);
        tl.fromTo(q("#s5-sun-glow"), { opacity: 0.72 }, { opacity: 1.0, duration: 9.55, ease: "none" }, 0);

        tl.fromTo(q("#s5-arrow"), { strokeDasharray: 300, strokeDashoffset: 300 }, { strokeDashoffset: 0, duration: 1.8, ease: "power3.out" }, 2.4);
        tl.fromTo(q("#s5-tip"), { opacity: 0, y: 120 }, { opacity: 1, y: 0, duration: 1.8, ease: "power3.out" }, 2.4);

        rects.forEach((r, idx) => {
          tl.fromTo(r, { opacity: 0.25 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, 0.3 + idx * 0.45);
        });

        tl.fromTo(q("#s5-console"), { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 0.35);
        tl.fromTo(q("#s5-ready-bar"), { scaleX: 0.08, transformOrigin: "left center" }, { scaleX: 1, duration: 5.5, ease: "power2.out" }, 1.2);

        tl.fromTo(q("#s5-act-1"), { opacity: 0, x: -24 }, { opacity: 1, x: 0, duration: 0.34, ease: "back.out(1.3)" }, 3.95);
        tl.fromTo(q("#s5-act-2"), { opacity: 0, x: 24 }, { opacity: 1, x: 0, duration: 0.34, ease: "back.out(1.3)" }, 5.70);

        window.__timelines = window.__timelines || {};
        window.__timelines["scene5"] = tl;
      })();
    </script>
  </div>
</template>
"""
    (comp_dir / "scene5.html").write_text(html, encoding="utf-8")


def write_captions(comp_dir: Path, beats: list[dict[str, Any]]) -> None:
    """Editorial Condensed Punch captions (Oswald uppercase ivory + editorial gold highlights)."""
    beats_json = json.dumps(beats, ensure_ascii=False)
    html = f"""<template id="captions-template">
  <div data-composition-id="captions" data-width="1080" data-height="1920" data-duration="{TOTAL_DURATION:.2f}">
    <div id="caption-stage" data-layout-allow-safe-zone="true"></div>
    <div id="outro-wrap" data-layout-allow-safe-zone="true">
      <div id="outro-stamp">9-TO-5 · BUILD YOUR LAUNCHPAD</div>
    </div>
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
        text-shadow: 0 6px 22px rgba(0, 0, 0, 0.96);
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
      [data-composition-id="captions"] #outro-stamp {{
        padding: 16px 36px;
        border-radius: 12px;
        background: rgba(232, 184, 75, 0.16);
        border: 1.5px solid rgba(232, 184, 75, 0.58);
        font-family: "Oswald", "League Gothic", "Inter", sans-serif;
        font-size: 38px;
        font-weight: 700;
        letter-spacing: 0.10em;
        text-transform: uppercase;
        color: #f5f0e6;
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

        const outro = '[data-composition-id="captions"] #outro-stamp';
        tl.set(outro, {{ visibility: "visible", opacity: 0, y: 10 }}, 49.65);
        tl.to(outro, {{ opacity: 1, y: 0, duration: 0.25, ease: "power2.out" }}, 49.65);

        window.__timelines = window.__timelines || {{}};
        window.__timelines["captions"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (comp_dir / "captions.html").write_text(html, encoding="utf-8")


def write_transitions(comp_dir: Path) -> None:
    html = f"""<template id="transitions-template">
  <div data-composition-id="transitions" data-width="1080" data-height="1920" data-duration="{TOTAL_DURATION:.2f}">
    <div id="bloom-overlay"></div>
    <div id="flash-overlay"></div>
    <style>
      [data-composition-id="transitions"] #bloom-overlay {{
        position: absolute;
        inset: 0;
        background: radial-gradient(circle at 50% 50%, rgba(255, 229, 153, 0.90) 0%, rgba(232, 184, 75, 0.50) 38%, rgba(11, 14, 13, 0) 76%);
        opacity: 0;
      }}
      [data-composition-id="transitions"] #flash-overlay {{
        position: absolute;
        inset: 0;
        background: #f5f0e6;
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

        triggerFlash(11.45, 0.22);
        triggerFlash(22.50, 0.22);
        triggerFlash(45.16, 0.24);

        tl.to(bloomEl, {{ opacity: 0.38, duration: 0.18, ease: "power2.in" }}, 31.92);
        tl.to(bloomEl, {{ opacity: 0, duration: 0.34, ease: "power3.out" }}, 32.10);

        tl.to(bloomEl, {{ opacity: 0.44, duration: 0.20, ease: "power2.in" }}, 42.05);
        tl.to(bloomEl, {{ opacity: 0, duration: 0.36, ease: "power3.out" }}, 42.25);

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

    transcript = json.loads((root_dir / "assets" / "captions" / "transcript.json").read_text(encoding="utf-8"))
    beats = build_caption_beats(transcript)

    write_index(root_dir)
    write_backdrop(comp_dir)
    write_badges(comp_dir)
    write_scene1(comp_dir)
    write_scene2(comp_dir)
    write_scene3(comp_dir)
    write_scene4(comp_dir)
    write_scene5(comp_dir)
    write_captions(comp_dir, beats)
    write_transitions(comp_dir)
    print(f"Built editorial HyperFrames composition in {root_dir} ({len(beats)} caption beats)")


if __name__ == "__main__":
    main()
