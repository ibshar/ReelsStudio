#!/usr/bin/env python3
"""Generate index.html and all HyperFrames sub-compositions for Microsoft's 2026 Outage Nightmare."""

from __future__ import annotations

import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
COMP_DIR = BASE_DIR / "compositions"
TIMING_PATH = BASE_DIR / "assets" / "captions" / "scene_timing.json"
TRANSCRIPT_PATH = BASE_DIR / "assets" / "captions" / "transcript.json"

TIMING = json.loads(TIMING_PATH.read_text(encoding="utf-8"))
TRANSCRIPT = json.loads(TRANSCRIPT_PATH.read_text(encoding="utf-8"))
TOTAL_DUR = float(TIMING["total_duration"])
SCENES = {s["id"]: s for s in TIMING["scenes"]}

# Palette: Dark Navy, Electric Blue, Emergency Red + Official Microsoft 4-Pane Mark
NAVY_BG = "#050914"
BLUE_ELEC = "#38bdf8"
RED_ALERT = "#fb7185"
RED_CORE = "#ef4444"
AMBER_WARN = "#f59e0b"
ICE_WHITE = "#f8fafc"

ACCENT_RED_WORDS = {
    "nightmare", "error", "disappear", "standstill", "15,000", "14", "hours",
    "failures", "48", "outage", "7.4", "million", "24", "cancelled", "287",
    "offline", "disruption", "disruptions", "crashing", "locked", "failure",
    "falters", "dependent",
}
ACCENT_BLUE_WORDS = {
    "microsoft", "microsoft's", "outlook", "teams", "onedrive", "azure",
    "sharepoint", "copilot", "defender", "purview", "exchange", "365",
    "2026", "indigo", "downdetector", "cloud", "host", "agent",
    "redmond", "bill", "gates", "paul", "allen", "ceo", "satya", "nadella",
}


def ms_logo_svg(x: float, y: float, size: float = 40) -> str:
    """Return official 4-pane Microsoft window square mark SVG positioned at (x, y)."""
    gap = round(size * 0.08, 2)
    cell = round((size - gap) / 2.0, 2)
    x2 = round(x + cell + gap, 2)
    y2 = round(y + cell + gap, 2)
    return (
        f'<g data-layout-ignore="true">'
        f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="#f25022" />'
        f'<rect x="{x2}" y="{y}" width="{cell}" height="{cell}" fill="#7fba00" />'
        f'<rect x="{x}" y="{y2}" width="{cell}" height="{cell}" fill="#00a4ef" />'
        f'<rect x="{x2}" y="{y2}" width="{cell}" height="{cell}" fill="#ffb900" />'
        f'</g>'
    )


def build_caption_beats() -> list[dict]:
    """Convert Whisper word tokens into crisp 1-3 word Condensed Punch beats with homophone fixes."""
    raw_words = []
    for seg in TRANSCRIPT["segments"]:
        for w in seg.get("words", []):
            raw_words.append({
                "word": w["word"],
                "start": float(w["start"]),
                "end": float(w["end"]),
            })

    merged: list[dict] = []
    i = 0
    while i < len(raw_words):
        cur = raw_words[i]["word"].strip()
        st = raw_words[i]["start"]
        en = raw_words[i]["end"]

        while i + 1 < len(raw_words):
            nxt = raw_words[i + 1]["word"].strip()
            if (
                nxt.startswith(",")
                or nxt.startswith(".")
                or nxt.startswith("-")
                or (cur.lower() == "down" and nxt.lower().startswith("-to"))
                or (cur.lower() == "down" and nxt.lower().startswith("-detector"))
                or (cur.lower() == "cyber" and nxt.lower().startswith("-tech"))
                or (cur.lower() == "signed" and nxt.lower() == "in")
            ):
                cur = cur + (" " + nxt if nxt == "in" else nxt)
                en = raw_words[i + 1]["end"]
                i += 1
            else:
                break

        replacements = [
            (r"(?i)down-to-tech", "Downdetector"),
            (r"(?i)down-detector", "Downdetector"),
            (r"(?i)\bindigo\b", "IndiGo"),
            (r"(?i)cyber-tech", "cyberattack"),
            (r"(?i)\bsigned in\b", "sign-in"),
            (r"(?i)^sound$", "Sounds"),
            (r"(?i)^experience$", "experienced"),
            (r"(?i)^U\.S\.$", "U.S."),
        ]
        for pat, rep in replacements:
            cur = re.sub(pat, rep, cur)

        merged.append({"text": cur, "start": round(st, 3), "end": round(en, 3)})
        i += 1

    beats: list[dict] = []
    buf: list[dict] = []
    for idx, w in enumerate(merged):
        buf.append(w)
        chars = sum(len(x["text"]) for x in buf) + max(0, len(buf) - 1)
        ends_punct = w["text"].endswith((".", ",", "?", "!", "…"))
        next_gap = (merged[idx + 1]["start"] - w["end"]) if idx + 1 < len(merged) else 1.0
        if len(buf) >= 3 or chars >= 17 or ends_punct or next_gap > 0.28:
            b_start = buf[0]["start"]
            b_end = buf[-1]["end"] + 0.14
            if idx + 1 < len(merged):
                b_end = min(b_end, merged[idx + 1]["start"] + 0.02)
            words_out = []
            for bw in buf:
                clean = re.sub(r"[^a-z0-9'.-]", "", bw["text"].lower())
                accent = "none"
                if clean in ACCENT_RED_WORDS:
                    accent = "red"
                elif clean in ACCENT_BLUE_WORDS:
                    accent = "blue"
                words_out.append({
                    "text": bw["text"],
                    "start": bw["start"],
                    "end": bw["end"],
                    "accent": accent,
                })
            beats.append({
                "id": len(beats),
                "start": round(b_start, 3),
                "end": round(max(b_start + 0.18, b_end), 3),
                "words": words_out,
            })
            buf = []

    if buf:
        beats.append({
            "id": len(beats),
            "start": round(buf[0]["start"], 3),
            "end": round(buf[-1]["end"] + 0.18, 3),
            "words": [
                {
                    "text": bw["text"],
                    "start": bw["start"],
                    "end": bw["end"],
                    "accent": "none",
                }
                for bw in buf
            ],
        })
    return beats


def write_index_html() -> None:
    lines = [
        '<!doctype html>',
        '<html lang="en" data-resolution="portrait">',
        '  <head>',
        '    <meta charset="UTF-8" />',
        '    <meta name="viewport" content="width=1080, height=1920" />',
        "    <title>Microsoft's 2026 Outage Nightmare</title>",
        '    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>',
        '    <style>',
        '      * { margin: 0; padding: 0; box-sizing: border-box; }',
        '      html, body {',
        '        width: 1080px; height: 1920px; overflow: hidden;',
        f'        background: {NAVY_BG}; font-family: "Inter", sans-serif;',
        '      }',
        '      #root {',
        '        position: relative; width: 1080px; height: 1920px; overflow: hidden;',
        f'        background: {NAVY_BG};',
        '      }',
        '      .clip {',
        '        position: absolute; inset: 0; width: 1080px; height: 1920px; pointer-events: none;',
        '      }',
        '    </style>',
        '  </head>',
        '  <body>',
        f'    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL_DUR:.3f}" data-width="1080" data-height="1920" data-fps="30">',
        f'      <audio id="master-audio" src="assets/audio/master.wav" data-start="0" data-duration="{TOTAL_DUR:.3f}" data-volume="1" data-track-index="0"></audio>',
    ]
    for i in range(1, 7):
        sid = f"scene{i}"
        sc = SCENES[sid]
        lines.append(
            f'      <div id="{sid}-layer" class="clip" data-composition-id="{sid}" '
            f'data-composition-src="compositions/{sid}.html" '
            f'data-start="{sc["start"]:.3f}" data-duration="{sc["duration"]:.3f}" data-track-index="1"></div>'
        )
    lines.extend([
        f'      <div id="backdrop-layer" class="clip" data-composition-id="backdrop" data-composition-src="compositions/backdrop.html" data-start="0" data-duration="{TOTAL_DUR:.3f}" data-track-index="2"></div>',
        f'      <div id="badges-layer" class="clip" data-composition-id="badges" data-composition-src="compositions/badges.html" data-start="0" data-duration="{TOTAL_DUR:.3f}" data-track-index="3"></div>',
        f'      <div id="captions-layer" class="clip" data-track-kind="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL_DUR:.3f}" data-track-index="4"></div>',
        f'      <div id="transitions-layer" class="clip" data-composition-id="transitions" data-composition-src="compositions/transitions.html" data-start="0" data-duration="{TOTAL_DUR:.3f}" data-track-index="5"></div>',
        '      <script>',
        '        const tl = gsap.timeline({ paused: true });',
        f'        tl.to("#root", {{ opacity: 1, duration: {TOTAL_DUR:.3f} }}, 0);',
        '        window.__timelines = window.__timelines || {};',
        '        window.__timelines["main"] = tl;',
        '        tl.seek(0);',
        '      </script>',
        '    </div>',
        '  </body>',
        '</html>',
    ])
    (BASE_DIR / "index.html").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_backdrop() -> None:
    """Grounded architectural glass grid + documentary rules + progress bar (NO space starfield)."""
    s2 = SCENES["scene2"]["start"]
    s4 = SCENES["scene4"]["start"]
    s5 = SCENES["scene5"]["start"]
    s6 = SCENES["scene6"]["start"]
    html = f"""<template id="backdrop-template">
  <div data-composition-id="backdrop" data-width="1080" data-height="1920" data-duration="{TOTAL_DUR:.3f}">
    <svg id="doc-chrome" viewBox="0 0 1080 1920" width="1080" height="1920" data-layout-ignore="true">
      <line x1="180" y1="156" x2="180" y2="1688" stroke="rgba(56, 189, 248, 0.05)" stroke-width="1" />
      <line x1="540" y1="156" x2="540" y2="1688" stroke="rgba(56, 189, 248, 0.05)" stroke-width="1" />
      <line x1="900" y1="156" x2="900" y2="1688" stroke="rgba(56, 189, 248, 0.05)" stroke-width="1" />
      <line x1="90" y1="156" x2="990" y2="156" stroke="rgba(56, 189, 248, 0.22)" stroke-width="1.5" />
      <line x1="90" y1="1688" x2="990" y2="1688" stroke="rgba(56, 189, 248, 0.20)" stroke-width="1.5" />
      <rect id="doc-scan-beam" x="90" y="158" width="900" height="4" fill="rgba(56, 189, 248, 0.14)" />
      <rect x="90" y="1718" width="900" height="6" rx="3" fill="rgba(148, 163, 184, 0.16)" />
      <rect id="doc-progress" x="90" y="1718" width="900" height="6" rx="3" fill="#00a4ef" />
    </svg>
    <style>
      [data-composition-id="backdrop"] svg {{
        position: absolute; inset: 0; width: 1080px; height: 1920px; pointer-events: none;
      }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        const prog = '[data-composition-id="backdrop"] #doc-progress';
        const beam = '[data-composition-id="backdrop"] #doc-scan-beam';

        tl.fromTo(beam, {{ y: 0, opacity: 0.18 }}, {{ y: 1520, opacity: 0.06, duration: 14.0, repeat: 7, ease: "none" }}, 0);
        tl.fromTo(prog, {{ scaleX: 0.008, transformOrigin: "left center" }}, {{ scaleX: 1, duration: {TOTAL_DUR:.3f}, ease: "none" }}, 0);
        tl.to(prog, {{ fill: "#fb7185", duration: 0.35 }}, {s2:.3f});
        tl.to(prog, {{ fill: "#ef4444", duration: 0.35 }}, {s4:.3f});
        tl.to(prog, {{ fill: "#f59e0b", duration: 0.35 }}, {s5:.3f});
        tl.to(prog, {{ fill: "#00a4ef", duration: 0.50 }}, {s6:.3f});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["backdrop"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (COMP_DIR / "backdrop.html").write_text(html, encoding="utf-8")


def write_badges() -> None:
    """Top breaking-news chapter badges inside Y: 180..338 safe zone with Microsoft 4-pane logo mark."""
    s1, s2, s3, s4, s5, s6 = (SCENES[f"scene{k}"] for k in range(1, 7))
    ms_pill_icon = (
        '<span class="ms-mini" aria-hidden="true">'
        '<i style="background:#f25022"></i><i style="background:#7fba00"></i>'
        '<i style="background:#00a4ef"></i><i style="background:#ffb900"></i>'
        '</span>'
    )
    html = f"""<template id="badges-template">
  <div data-composition-id="badges" data-width="1080" data-height="1920" data-duration="{TOTAL_DUR:.3f}">
    <div class="badge-stage" data-layout-allow-safe-zone="true">
      <div id="badge-1" class="chapter-header">
        <div class="chapter-pill" style="color:#fb7185;background:rgba(239,68,68,0.18);border-color:rgba(251,113,133,0.62);">{ms_pill_icon} MICROSOFT · 2026 REPORT</div>
        <div class="chapter-title">THE YEAR MICROSOFT CRASHED</div>
      </div>
      <div id="badge-2" class="chapter-header">
        <div class="chapter-pill" style="color:#38bdf8;background:rgba(56,189,248,0.16);border-color:rgba(56,189,248,0.58);">{ms_pill_icon} 01 · JAN – APR 2026</div>
        <div class="chapter-title">EARLY WARNING SIGNS</div>
      </div>
      <div id="badge-3" class="chapter-header">
        <div class="chapter-pill" style="color:#f59e0b;background:rgba(245,158,11,0.16);border-color:rgba(245,158,11,0.58);">{ms_pill_icon} 02 · JUN – SEP 2026</div>
        <div class="chapter-title">CASCADING DISRUPTIONS</div>
      </div>
      <div id="badge-4" class="chapter-header">
        <div class="chapter-pill" style="color:#fb7185;background:rgba(239,68,68,0.20);border-color:rgba(251,113,133,0.68);">{ms_pill_icon} 03 · NOV 12–14, 2026</div>
        <div class="chapter-title">GLOBAL M365 MELTDOWN</div>
      </div>
      <div id="badge-5" class="chapter-header">
        <div class="chapter-pill" style="color:#f59e0b;background:rgba(245,158,11,0.18);border-color:rgba(245,158,11,0.62);">{ms_pill_icon} 04 · DEC 13–17, 2026</div>
        <div class="chapter-title">AZURE &amp; AIRLINE FALLOUT</div>
      </div>
      <div id="badge-6" class="chapter-header">
        <div class="chapter-pill" style="color:#38bdf8;background:rgba(56,189,248,0.16);border-color:rgba(56,189,248,0.58);">{ms_pill_icon} 05 · REDMOND TO THE WORLD</div>
        <div class="chapter-title">THE MICROSOFT DEPENDENCY</div>
      </div>
    </div>
    <style>
      [data-composition-id="badges"] .badge-stage {{
        position: absolute; top: 180px; left: 90px; width: 900px; height: 155px;
        display: flex; align-items: center; justify-content: center;
      }}
      [data-composition-id="badges"] .chapter-header {{
        position: absolute; display: flex; flex-direction: column; align-items: center;
        gap: 10px; text-align: center; opacity: 0; visibility: hidden; max-width: 890px;
      }}
      [data-composition-id="badges"] .chapter-pill {{
        display: inline-flex; align-items: center; gap: 12px;
        padding: 7px 24px; border-radius: 999px; border-width: 1.5px; border-style: solid;
        font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800;
        letter-spacing: 0.09em; text-transform: uppercase;
      }}
      [data-composition-id="badges"] .ms-mini {{
        display: inline-grid; grid-template-columns: 11px 11px; gap: 2px;
      }}
      [data-composition-id="badges"] .ms-mini i {{
        display: block; width: 11px; height: 11px;
      }}
      [data-composition-id="badges"] .chapter-title {{
        font-family: "Oswald", "League Gothic", "Inter", sans-serif;
        font-size: 60px; font-weight: 700; letter-spacing: 0.03em; line-height: 1.04;
        text-transform: uppercase; color: #f8fafc;
        text-shadow: 0 6px 24px rgba(0, 0, 0, 0.96);
      }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        function showBadge(sel, start, end, immediateStart) {{
          const el = '[data-composition-id="badges"] ' + sel;
          if (immediateStart) {{
            tl.set(el, {{ visibility: "visible", opacity: 1, y: 0 }}, start);
          }} else {{
            tl.set(el, {{ visibility: "visible", opacity: 0, y: 12 }}, start);
            tl.to(el, {{ opacity: 1, y: 0, duration: 0.22, ease: "power3.out" }}, start);
          }}
          tl.to(el, {{ opacity: 0, y: -8, duration: 0.14, ease: "power2.in" }}, end - 0.14);
          tl.set(el, {{ visibility: "hidden" }}, end);
        }}
        showBadge("#badge-1", 0.00, {s1["end"] - 0.05:.3f}, true);
        showBadge("#badge-2", {s2["start"] + 0.04:.3f}, {s2["end"] - 0.05:.3f}, false);
        showBadge("#badge-3", {s3["start"] + 0.04:.3f}, {s3["end"] - 0.05:.3f}, false);
        showBadge("#badge-4", {s4["start"] + 0.04:.3f}, {s4["end"] - 0.05:.3f}, false);
        showBadge("#badge-5", {s5["start"] + 0.04:.3f}, {s5["end"] - 0.05:.3f}, false);
        const el6 = '[data-composition-id="badges"] #badge-6';
        tl.set(el6, {{ visibility: "visible", opacity: 0, y: 12 }}, {s6["start"] + 0.04:.3f});
        tl.to(el6, {{ opacity: 1, y: 0, duration: 0.24, ease: "power3.out" }}, {s6["start"] + 0.04:.3f});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["badges"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (COMP_DIR / "badges.html").write_text(html, encoding="utf-8")


def write_captions() -> None:
    """Condensed Punch uppercase Oswald captions with red/blue stat & Microsoft highlights."""
    beats_json = json.dumps(build_caption_beats(), ensure_ascii=False)
    html = f"""<template id="captions-template">
  <div data-composition-id="captions" data-width="1080" data-height="1920" data-duration="{TOTAL_DUR:.3f}">
    <div id="caption-stage" data-layout-allow-safe-zone="true"></div>
    <style>
      [data-composition-id="captions"] #caption-stage {{
        position: absolute; top: 1455px; left: 90px; width: 900px; height: 170px;
        display: flex; align-items: center; justify-content: center;
      }}
      [data-composition-id="captions"] .caption-line {{
        position: absolute; max-width: 880px; text-align: center; opacity: 0; visibility: hidden;
      }}
      [data-composition-id="captions"] .cap-word {{
        display: inline-block;
        font-family: "Oswald", "League Gothic", "Inter", sans-serif;
        font-size: 62px; font-weight: 700; line-height: 1.08; letter-spacing: 0.03em;
        text-transform: uppercase; margin: 0 9px;
        color: rgba(248, 250, 252, 0.56);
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
            const col = word.accent === "red" ? "#fb7185" : (word.accent === "blue" ? "#38bdf8" : "#f8fafc");
            tl.set(el, {{ color: col }}, word.start);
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
    (COMP_DIR / "captions.html").write_text(html, encoding="utf-8")


def write_transitions() -> None:
    """T1 exposure flashes, glitch bars, and T2 bloom zoom transitions locked to scene cuts & major impacts."""
    s2 = SCENES["scene2"]["start"]
    s3 = SCENES["scene3"]["start"]
    s4 = SCENES["scene4"]["start"]
    s5 = SCENES["scene5"]["start"]
    s6 = SCENES["scene6"]["start"]
    html = f"""<template id="transitions-template">
  <div data-composition-id="transitions" data-width="1080" data-height="1920" data-duration="{TOTAL_DUR:.3f}">
    <div id="bloom-overlay"></div>
    <div id="flash-overlay"></div>
    <div id="glitch-bar-a"></div>
    <div id="glitch-bar-b"></div>
    <style>
      [data-composition-id="transitions"] #bloom-overlay {{
        position: absolute; inset: 0;
        background: radial-gradient(circle at 50% 50%, rgba(0, 164, 239, 0.85) 0%, rgba(239, 68, 68, 0.38) 42%, rgba(5, 9, 20, 0) 76%);
        opacity: 0;
      }}
      [data-composition-id="transitions"] #flash-overlay {{
        position: absolute; inset: 0; background: #f8fafc; opacity: 0;
      }}
      [data-composition-id="transitions"] #glitch-bar-a {{
        position: absolute; left: 0; width: 1080px; top: 580px; height: 84px;
        background: rgba(251, 113, 133, 0.42); opacity: 0;
      }}
      [data-composition-id="transitions"] #glitch-bar-b {{
        position: absolute; left: 0; width: 1080px; top: 960px; height: 48px;
        background: rgba(56, 189, 248, 0.40); opacity: 0;
      }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        const flashEl = '[data-composition-id="transitions"] #flash-overlay';
        const bloomEl = '[data-composition-id="transitions"] #bloom-overlay';
        const gA = '[data-composition-id="transitions"] #glitch-bar-a';
        const gB = '[data-composition-id="transitions"] #glitch-bar-b';

        function flash(t, peak) {{
          tl.to(flashEl, {{ opacity: peak, duration: 0.04, ease: "none" }}, t);
          tl.to(flashEl, {{ opacity: 0, duration: 0.12, ease: "power2.out" }}, t + 0.04);
        }}
        function glitch(t) {{
          tl.set(gA, {{ opacity: 0.72, y: 0 }}, t - 0.04);
          tl.set(gB, {{ opacity: 0.65, y: 0 }}, t - 0.03);
          tl.set(gA, {{ y: -180, opacity: 0.45 }}, t);
          tl.set(gB, {{ y: 140, opacity: 0.40 }}, t + 0.02);
          tl.set(gA, {{ opacity: 0 }}, t + 0.07);
          tl.set(gB, {{ opacity: 0 }}, t + 0.07);
        }}

        flash(6.76, 0.24);
        flash(10.80, 0.20);
        flash({s2:.3f}, 0.24);
        glitch(28.22);
        flash({s3:.3f}, 0.22);
        glitch(38.94);
        flash({s4:.3f}, 0.26);
        glitch({s4:.3f});
        flash(64.04, 0.26);
        flash({s5:.3f}, 0.24);
        flash({s5 + 7.78:.3f}, 0.22);
        flash(82.26, 0.22);

        tl.to(bloomEl, {{ opacity: 0.44, duration: 0.20, ease: "power2.in" }}, {s6 - 0.20:.3f});
        tl.to(bloomEl, {{ opacity: 0, duration: 0.38, ease: "power3.out" }}, {s6:.3f});
        flash(109.74, 0.20);

        window.__timelines = window.__timelines || {{}};
        window.__timelines["transitions"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (COMP_DIR / "transitions.html").write_text(html, encoding="utf-8")


def write_scene1() -> None:
    """Scene 1 (0.00 - 13.65s): Grounded corporate office + Microsoft branded device -> Azure server aisle + Microsoft HQ/CEO/Founders dossier + Title."""
    dur = SCENES["scene1"]["duration"]
    html = f"""<template id="scene1-template">
  <div data-composition-id="scene1" data-width="1080" data-height="1920" data-duration="{dur:.3f}">
    <!-- Shot A: Grounded Corporate Glass Office at Night (0.00 - 6.76s) -->
    <div id="s1-office-wrap" class="photo-wrap" data-layout-allow-overflow="true">
      <img id="s1-office-img" class="photo-img" src="assets/media/s4_empty_office.jpg" alt="" />
      <div class="photo-tint-heavy"></div>
    </div>

    <!-- Shot B: Hyperscale Azure Data Center Corridor (6.76 - 13.65s) -->
    <div id="s1-dc-wrap" class="photo-wrap" data-layout-allow-overflow="true" style="opacity:0;visibility:hidden;">
      <img id="s1-dc-img" class="photo-img" src="assets/media/s2_azure_datacenter.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <defs>
        <linearGradient id="s1-phone-grad" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#0f172a" />
          <stop offset="100%" stop-color="#060b19" />
        </linearGradient>
      </defs>

      <!-- Top Microsoft Ecosystem Strip -->
      <g transform="translate(90, 375)" data-layout-allow-safe-zone="true">
        <rect width="900" height="68" rx="14" fill="rgba(7, 13, 28, 0.90)" stroke="rgba(0, 164, 239, 0.48)" stroke-width="1.5" />
        {ms_logo_svg(22, 16, 34)}
        <text x="72" y="44" class="lbl-sm" fill="#f8fafc">MICROSOFT ECOSYSTEM</text>
        <text id="s1-status-txt" x="872" y="44" text-anchor="end" class="lbl-sm" fill="#38bdf8">SYSTEM ALERT</text>
      </g>

      <!-- Shot A: Microsoft Branded Smartphone Alert Stack (0.00 - 6.76s) -->
      <g transform="translate(540, 860)">
        <g id="s1-phone-group">
          <rect x="-285" y="-330" width="570" height="660" rx="44" fill="url(#s1-phone-grad)" stroke="rgba(0, 164, 239, 0.52)" stroke-width="3" />
          <rect x="-65" y="-305" width="130" height="14" rx="7" fill="rgba(148, 163, 184, 0.35)" />
          {ms_logo_svg(-145, -268, 30)}
          <text x="-98" y="-243" class="dev-brand" fill="#f8fafc">MICROSOFT 365</text>

          <g id="s1-err-outlook" opacity="0">
            <rect x="-245" y="-206" width="490" height="122" rx="18" fill="rgba(239, 68, 68, 0.16)" stroke="#fb7185" stroke-width="2" />
            <circle cx="-192" cy="-145" r="24" fill="rgba(239, 68, 68, 0.28)" stroke="#fb7185" stroke-width="2" />
            <text x="-192" y="-134" text-anchor="middle" class="icon-mark" fill="#fb7185">!</text>
            <text x="-148" y="-154" class="card-title" fill="#f8fafc">OUTLOOK</text>
            <text x="-148" y="-114" class="card-sub" fill="#fb7185">UNABLE TO SYNC</text>
          </g>

          <g id="s1-err-teams" opacity="0">
            <rect x="-245" y="-62" width="490" height="122" rx="18" fill="rgba(239, 68, 68, 0.16)" stroke="#fb7185" stroke-width="2" />
            <circle cx="-192" cy="-1" r="24" fill="rgba(239, 68, 68, 0.28)" stroke="#fb7185" stroke-width="2" />
            <text x="-192" y="10" text-anchor="middle" class="icon-mark" fill="#fb7185">✕</text>
            <text x="-148" y="-10" class="card-title" fill="#f8fafc">TEAMS</text>
            <text x="-148" y="30" class="card-sub" fill="#fb7185">CONNECTION FAILED</text>
          </g>

          <g id="s1-err-onedrive" opacity="0">
            <rect x="-245" y="82" width="490" height="122" rx="18" fill="rgba(245, 158, 11, 0.16)" stroke="#f59e0b" stroke-width="2" />
            <circle cx="-192" cy="143" r="24" fill="rgba(245, 158, 11, 0.28)" stroke="#f59e0b" stroke-width="2" />
            <text x="-192" y="154" text-anchor="middle" class="icon-mark" fill="#f59e0b">☁</text>
            <text x="-148" y="134" class="card-title" fill="#f8fafc">ONEDRIVE</text>
            <text x="-148" y="174" class="card-sub" fill="#f59e0b">FILES DISAPPEARED</text>
          </g>

          <g id="s1-pixel-glitch" opacity="0">
            <rect x="-220" y="96" width="190" height="16" fill="#00a4ef" />
            <rect x="30" y="134" width="180" height="14" fill="#fb7185" />
            <rect x="-150" y="168" width="260" height="12" fill="#f8fafc" />
          </g>
        </g>
      </g>

      <!-- Shot B: Microsoft Corporate Props + Global Business Standstill (6.76 - 10.80s) -->
      <g transform="translate(90, 488)">
       <g id="s1-corp-dossier" opacity="0" visibility="hidden">
        <rect width="900" height="720" rx="24" fill="rgba(5, 9, 20, 0.86)" stroke="rgba(0, 164, 239, 0.48)" stroke-width="2" />
        {ms_logo_svg(56, 46, 68)}
        <text x="150" y="84" class="ms-wordmark" fill="#f8fafc">MICROSOFT</text>
        <text x="150" y="122" class="kicker" fill="#38bdf8">HQ: REDMOND, WASHINGTON · EST. 1975</text>

        <rect x="46" y="162" width="390" height="185" rx="18" fill="rgba(0, 164, 239, 0.12)" stroke="rgba(56, 189, 248, 0.42)" stroke-width="1.5" />
        <text x="241" y="216" text-anchor="middle" class="prop-k" fill="#38bdf8">FOUNDED 1975</text>
        <text x="241" y="268" text-anchor="middle" class="prop-v" fill="#f8fafc">BILL GATES</text>
        <text x="241" y="314" text-anchor="middle" class="prop-v" fill="#f8fafc">&amp; PAUL ALLEN</text>

        <rect x="464" y="162" width="390" height="185" rx="18" fill="rgba(0, 164, 239, 0.12)" stroke="rgba(56, 189, 248, 0.42)" stroke-width="1.5" />
        <text x="659" y="216" text-anchor="middle" class="prop-k" fill="#38bdf8">CHIEF EXECUTIVE</text>
        <text x="659" y="276" text-anchor="middle" class="prop-v" fill="#f8fafc">SATYA NADELLA</text>
        <text x="659" y="320" text-anchor="middle" class="prop-sm" fill="#94a3b8">AZURE &amp; AI ERA</text>

        <rect x="46" y="382" width="808" height="130" rx="18" fill="rgba(239, 68, 68, 0.14)" stroke="#fb7185" stroke-width="2" />
        <text x="450" y="434" text-anchor="middle" class="prop-k" fill="#fb7185">WHEN ONE GIANT STUMBLES</text>
        <text x="450" y="484" text-anchor="middle" class="prop-v" fill="#f8fafc">WINDOWS · AZURE · M365 · OUTLOOK · TEAMS</text>

        <text x="450" y="618" text-anchor="middle" class="standstill-big" fill="#fb7185">GLOBAL STANDSTILL</text>
        <text x="450" y="668" text-anchor="middle" class="prop-sm" fill="#94a3b8">BUSINESSES, GOVERNMENTS &amp; AIRLINES AFFECTED</text>
       </g>
      </g>

      <!-- Hero Title Plate with Official 4-Pane Logo (10.80 - 13.65s) -->
      <g transform="translate(540, 860)">
        <g id="s1-hero-title" opacity="0" visibility="hidden">
          <rect x="-435" y="-175" width="870" height="350" rx="24" fill="rgba(5, 9, 20, 0.92)" stroke="#fb7185" stroke-width="2.5" />
          {ms_logo_svg(-180, -126, 44)}
          <text x="-116" y="-91" class="hero-kicker" fill="#38bdf8">MICROSOFT · 2026</text>
          <text x="0" y="6" text-anchor="middle" class="hero-main" fill="#f8fafc">OUTAGE NIGHTMARE</text>
          <text x="0" y="102" text-anchor="middle" class="hero-sub" fill="#fb7185">THE YEAR THE CLOUD KEPT CRASHING</text>
        </g>
      </g>

      <!-- Bottom Status Meter -->
      <g transform="translate(90, 1270)" data-layout-allow-safe-zone="true">
        <rect width="900" height="94" rx="16" fill="rgba(7, 13, 28, 0.90)" stroke="rgba(56, 189, 248, 0.28)" stroke-width="1.5" />
        <text x="30" y="40" class="lbl-sm" fill="#38bdf8">MICROSOFT SERVICE HEALTH</text>
        <text id="s1-conn-pct" x="870" y="40" text-anchor="end" class="lbl-sm" fill="#38bdf8">99.9%</text>
        <rect x="30" y="58" width="840" height="16" rx="8" fill="rgba(148, 163, 184, 0.14)" />
        <rect id="s1-conn-bar" x="30" y="58" width="840" height="16" rx="8" fill="#00a4ef" />
      </g>
    </svg>

    <style>
      [data-composition-id="scene1"] .photo-wrap {{ position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden; }}
      [data-composition-id="scene1"] .photo-img {{ width: 1080px; height: 1920px; object-fit: cover; transform-origin: center center; }}
      [data-composition-id="scene1"] .photo-tint-heavy {{
        position: absolute; inset: 0;
        background: linear-gradient(180deg, rgba(5,9,20,0.92) 0%, rgba(5,9,20,0.58) 24%, rgba(5,9,20,0.48) 50%, rgba(5,9,20,0.62) 72%, rgba(5,9,20,0.94) 86%, rgba(5,9,20,0.98) 100%);
      }}
      [data-composition-id="scene1"] .photo-tint {{
        position: absolute; inset: 0;
        background: linear-gradient(180deg, rgba(5,9,20,0.90) 0%, rgba(5,9,20,0.42) 24%, rgba(5,9,20,0.28) 50%, rgba(5,9,20,0.52) 72%, rgba(5,9,20,0.94) 86%, rgba(5,9,20,0.98) 100%);
      }}
      [data-composition-id="scene1"] svg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
      [data-composition-id="scene1"] .lbl-sm {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.04em; }}
      [data-composition-id="scene1"] .dev-brand {{ font-family: "Oswald", "Inter", sans-serif; font-size: 32px; font-weight: 700; letter-spacing: 0.06em; }}
      [data-composition-id="scene1"] .icon-mark {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 900; }}
      [data-composition-id="scene1"] .card-title {{ font-family: "Oswald", "Inter", sans-serif; font-size: 38px; font-weight: 700; letter-spacing: 0.04em; }}
      [data-composition-id="scene1"] .card-sub {{ font-family: "Inter", sans-serif; font-size: 30px; font-weight: 700; letter-spacing: 0.02em; }}
      [data-composition-id="scene1"] .ms-wordmark {{ font-family: "Oswald", "Inter", sans-serif; font-size: 54px; font-weight: 700; letter-spacing: 0.05em; }}
      [data-composition-id="scene1"] .kicker {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.04em; }}
      [data-composition-id="scene1"] .prop-k {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.06em; }}
      [data-composition-id="scene1"] .prop-v {{ font-family: "Oswald", "Inter", sans-serif; font-size: 38px; font-weight: 700; letter-spacing: 0.03em; }}
      [data-composition-id="scene1"] .prop-sm {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 600; }}
      [data-composition-id="scene1"] .standstill-big {{ font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 66px; font-weight: 700; letter-spacing: 0.04em; }}
      [data-composition-id="scene1"] .hero-kicker {{ font-family: "Inter", sans-serif; font-size: 30px; font-weight: 800; letter-spacing: 0.10em; }}
      [data-composition-id="scene1"] .hero-main {{ font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 76px; font-weight: 700; letter-spacing: 0.03em; }}
      [data-composition-id="scene1"] .hero-sub {{ font-family: "Oswald", "Inter", sans-serif; font-size: 40px; font-weight: 700; letter-spacing: 0.04em; }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        const q = (s) => '[data-composition-id="scene1"] ' + s;

        tl.fromTo(q("#s1-office-img"), {{ scale: 1.0 }}, {{ scale: 1.08, duration: 6.76, ease: "none" }}, 0);
        tl.fromTo(q("#s1-phone-group"), {{ scale: 0.95, opacity: 0.92 }}, {{ scale: 1.04, opacity: 1, duration: 6.70, ease: "none" }}, 0);

        tl.fromTo(q("#s1-err-outlook"), {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.22, ease: "back.out(1.4)" }}, 1.90);
        tl.to(q("#s1-conn-bar"), {{ scaleX: 0.68, transformOrigin: "left center", fill: "#f59e0b", duration: 0.45 }}, 1.94);

        tl.fromTo(q("#s1-err-teams"), {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.22, ease: "back.out(1.4)" }}, 3.20);
        tl.to(q("#s1-conn-bar"), {{ scaleX: 0.42, transformOrigin: "left center", fill: "#fb7185", duration: 0.45 }}, 3.24);

        tl.fromTo(q("#s1-err-onedrive"), {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.22, ease: "back.out(1.4)" }}, 4.45);
        tl.set(q("#s1-pixel-glitch"), {{ opacity: 0.9 }}, 4.65);
        tl.set(q("#s1-pixel-glitch"), {{ opacity: 0, x: 18 }}, 4.78);
        tl.to(q("#s1-conn-bar"), {{ scaleX: 0.16, transformOrigin: "left center", duration: 0.55 }}, 4.60);

        tl.set(q("#s1-phone-group"), {{ opacity: 0, visibility: "hidden" }}, 6.76);
        tl.set(q("#s1-office-wrap"), {{ opacity: 0, visibility: "hidden" }}, 6.76);
        tl.set(q("#s1-dc-wrap"), {{ opacity: 1, visibility: "visible" }}, 6.76);
        tl.fromTo(q("#s1-dc-img"), {{ scale: 1.0 }}, {{ scale: 1.10, duration: {dur - 6.76:.3f}, ease: "none" }}, 6.76);

        tl.set(q("#s1-corp-dossier"), {{ visibility: "visible", opacity: 0, y: 14 }}, 6.76);
        tl.to(q("#s1-corp-dossier"), {{ opacity: 1, y: 0, duration: 0.30 }}, 6.76);

        tl.to(q("#s1-status-txt"), {{
          duration: 0.08,
          onComplete: () => {{
            const s = document.querySelector(q("#s1-status-txt"));
            const p = document.querySelector(q("#s1-conn-pct"));
            if (s) {{ s.textContent = "GLOBAL DISRUPTION"; s.setAttribute("fill", "#fb7185"); }}
            if (p) {{ p.textContent = "DISRUPTED"; p.setAttribute("fill", "#fb7185"); }}
          }},
          onReverseComplete: () => {{
            const s = document.querySelector(q("#s1-status-txt"));
            const p = document.querySelector(q("#s1-conn-pct"));
            if (s) {{ s.textContent = "SYSTEM ALERT"; s.setAttribute("fill", "#38bdf8"); }}
            if (p) {{ p.textContent = "99.9%"; p.setAttribute("fill", "#38bdf8"); }}
          }}
        }}, 6.76);

        tl.to(q("#s1-corp-dossier"), {{ opacity: 0, duration: 0.16 }}, 10.64);
        tl.set(q("#s1-corp-dossier"), {{ visibility: "hidden" }}, 10.80);
        tl.set(q("#s1-hero-title"), {{ visibility: "visible", opacity: 0, scale: 0.90 }}, 10.80);
        tl.to(q("#s1-hero-title"), {{ opacity: 1, scale: 1.0, duration: 0.32, ease: "back.out(1.4)" }}, 10.80);

        window.__timelines = window.__timelines || {{}};
        window.__timelines["scene1"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (COMP_DIR / "scene1.html").write_text(html, encoding="utf-8")


def write_scene2() -> None:
    """Scene 2 (13.65 - 34.49s): Grounded architectural blueprint & server-louver backdrop + MS logo + Calendar flip + 15K/14h/April."""
    s2_start = SCENES["scene2"]["start"]
    dur = SCENES["scene2"]["duration"]
    t_15k = round(19.72 - s2_start, 2)
    t_feb = round(22.02 - s2_start, 2)
    t_apr = round(28.22 - s2_start, 2)

    html = f"""<template id="scene2-template">
  <div data-composition-id="scene2" data-width="1080" data-height="1920" data-duration="{dur:.3f}">
    <div class="arch-bg"></div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <g opacity="0.22" data-layout-ignore="true">
        <rect x="60" y="340" width="180" height="1040" rx="8" fill="#0b152b" stroke="#00a4ef" stroke-width="1" />
        <rect x="840" y="340" width="180" height="1040" rx="8" fill="#0b152b" stroke="#fb7185" stroke-width="1" />
        <rect x="0" y="1380" width="1080" height="540" fill="#03060f" />
        <line x1="0" y1="1380" x2="1080" y2="1380" stroke="rgba(56, 189, 248, 0.25)" stroke-width="1.5" />
      </g>

      <g transform="translate(90, 378)" data-layout-allow-safe-zone="true">
        <rect width="900" height="110" rx="18" fill="rgba(5, 9, 20, 0.90)" stroke="rgba(0, 164, 239, 0.48)" stroke-width="1.5" />
        {ms_logo_svg(26, 20, 28)}
        <text x="68" y="46" class="cal-yr" fill="#38bdf8">MICROSOFT 2026 LOG</text>
        <text id="s2-month-big" x="26" y="92" class="cal-mo" fill="#f8fafc">JANUARY 22–23</text>
        <rect id="s2-m-jan" x="560" y="28" width="96" height="54" rx="12" fill="rgba(239, 68, 68, 0.28)" stroke="#fb7185" stroke-width="2" />
        <text x="608" y="65" text-anchor="middle" class="cal-tab" fill="#f8fafc">JAN</text>
        <rect id="s2-m-feb" x="670" y="28" width="96" height="54" rx="12" fill="rgba(148, 163, 184, 0.14)" stroke="rgba(148, 163, 184, 0.35)" stroke-width="1.5" />
        <text x="718" y="65" text-anchor="middle" class="cal-tab" fill="#94a3b8">FEB</text>
        <rect id="s2-m-apr" x="780" y="28" width="96" height="54" rx="12" fill="rgba(148, 163, 184, 0.14)" stroke="rgba(148, 163, 184, 0.35)" stroke-width="1.5" />
        <text x="828" y="65" text-anchor="middle" class="cal-tab" fill="#94a3b8">APR</text>
      </g>

      <g transform="translate(90, 540)">
       <g id="s2-beat-jan">
        <rect width="900" height="635" rx="24" fill="rgba(5, 9, 20, 0.88)" stroke="rgba(251, 113, 133, 0.50)" stroke-width="2" />
        <text x="450" y="68" text-anchor="middle" class="kicker" fill="#38bdf8">NORTH AMERICA · SERVICE DISRUPTION</text>
        <rect x="48" y="102" width="248" height="76" rx="14" fill="rgba(239, 68, 68, 0.18)" stroke="#fb7185" stroke-width="1.5" />
        <text x="172" y="150" text-anchor="middle" class="chip-lbl" fill="#f8fafc">OUTLOOK</text>
        <rect x="326" y="102" width="248" height="76" rx="14" fill="rgba(239, 68, 68, 0.18)" stroke="#fb7185" stroke-width="1.5" />
        <text x="450" y="150" text-anchor="middle" class="chip-lbl" fill="#f8fafc">DEFENDER</text>
        <rect x="604" y="102" width="248" height="76" rx="14" fill="rgba(239, 68, 68, 0.18)" stroke="#fb7185" stroke-width="1.5" />
        <text x="728" y="150" text-anchor="middle" class="chip-lbl" fill="#f8fafc">PURVIEW</text>

        <text id="s2-15k-num" x="450" y="360" text-anchor="middle" class="stat-huge" fill="#fb7185">~15,000</text>
        <text x="450" y="424" text-anchor="middle" class="stat-sub" fill="#f8fafc">DOWNDETECTOR REPORTS</text>
        <text x="450" y="476" text-anchor="middle" class="note-sm" fill="#94a3b8">USER-SUBMITTED SPIKE (JAN 22–23)</text>

        <path id="s2-jan-spark" d="M 80,600 L 220,595 L 340,582 L 430,522 L 500,545 L 610,574 L 820,596" fill="none" stroke="#fb7185" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" />
       </g>
      </g>

      <g transform="translate(90, 540)">
       <g id="s2-beat-feb" opacity="0" visibility="hidden">
        <rect width="900" height="635" rx="24" fill="rgba(5, 9, 20, 0.88)" stroke="rgba(56, 189, 248, 0.50)" stroke-width="2" />
        <text x="450" y="68" text-anchor="middle" class="kicker" fill="#38bdf8">MICROSOFT AZURE WEST US · FEB 7–8</text>
        <g transform="translate(70, 110)">
          <rect id="s2-rack-1" x="0" y="0" width="170" height="230" rx="14" fill="rgba(56, 189, 248, 0.14)" stroke="#38bdf8" stroke-width="2" />
          <text x="85" y="130" text-anchor="middle" class="rack-lbl" fill="#f8fafc">COMPUTE</text>
          <rect id="s2-rack-2" x="196" y="0" width="170" height="230" rx="14" fill="rgba(56, 189, 248, 0.14)" stroke="#38bdf8" stroke-width="2" />
          <text x="281" y="130" text-anchor="middle" class="rack-lbl" fill="#f8fafc">STORAGE</text>
          <rect id="s2-rack-3" x="392" y="0" width="170" height="230" rx="14" fill="rgba(56, 189, 248, 0.14)" stroke="#38bdf8" stroke-width="2" />
          <text x="477" y="130" text-anchor="middle" class="rack-lbl" fill="#f8fafc">DATABASES</text>
          <rect id="s2-rack-4" x="588" y="0" width="170" height="230" rx="14" fill="rgba(56, 189, 248, 0.14)" stroke="#38bdf8" stroke-width="2" />
          <text x="673" y="130" text-anchor="middle" class="rack-lbl" fill="#f8fafc">AI</text>
        </g>

        <text x="450" y="475" text-anchor="middle" class="stat-huge" fill="#fb7185">~14 HOURS</text>
        <text x="450" y="542" text-anchor="middle" class="stat-sub" fill="#f8fafc">LARGEST DISRUPTION DURATION</text>
       </g>
      </g>

      <g transform="translate(90, 540)">
       <g id="s2-beat-apr" opacity="0" visibility="hidden">
        <rect width="900" height="635" rx="24" fill="rgba(5, 9, 20, 0.88)" stroke="rgba(251, 113, 133, 0.55)" stroke-width="2" />
        <text x="450" y="68" text-anchor="middle" class="kicker" fill="#f59e0b">APRIL 8 &amp; 27–28 · MICROSOFT PRODUCTS</text>

        <g id="s2-ap-1" opacity="0">
          <rect x="65" y="125" width="365" height="185" rx="18" fill="rgba(239, 68, 68, 0.16)" stroke="#fb7185" stroke-width="2" />
          <text x="247" y="210" text-anchor="middle" class="card-big" fill="#f8fafc">MICROSOFT 365</text>
          <text x="247" y="260" text-anchor="middle" class="note-sm" fill="#fb7185">LOGIN &amp; SIGN-OUTS</text>
        </g>
        <g id="s2-ap-2" opacity="0">
          <rect x="470" y="125" width="365" height="185" rx="18" fill="rgba(239, 68, 68, 0.16)" stroke="#fb7185" stroke-width="2" />
          <text x="652" y="210" text-anchor="middle" class="card-big" fill="#f8fafc">OUTLOOK</text>
          <text x="652" y="260" text-anchor="middle" class="note-sm" fill="#fb7185">SERVICE DISRUPTED</text>
        </g>
        <g id="s2-ap-3" opacity="0">
          <rect x="65" y="350" width="365" height="185" rx="18" fill="rgba(56, 189, 248, 0.14)" stroke="#38bdf8" stroke-width="2" />
          <text x="247" y="435" text-anchor="middle" class="card-big" fill="#f8fafc">TEAMS</text>
          <text x="247" y="485" text-anchor="middle" class="note-sm" fill="#38bdf8">CONNECTIVITY ISSUES</text>
        </g>
        <g id="s2-ap-4" opacity="0">
          <rect x="470" y="350" width="365" height="185" rx="18" fill="rgba(245, 158, 11, 0.16)" stroke="#f59e0b" stroke-width="2" />
          <text x="652" y="435" text-anchor="middle" class="card-big" fill="#f8fafc">MS STORE</text>
          <text x="652" y="485" text-anchor="middle" class="note-sm" fill="#f59e0b">REQUEST ERRORS</text>
        </g>
       </g>
      </g>

      <g transform="translate(90, 1240)" data-layout-allow-safe-zone="true">
        <rect width="900" height="122" rx="18" fill="rgba(5, 9, 20, 0.90)" stroke="rgba(251, 113, 133, 0.35)" stroke-width="1.5" />
        <line x1="90" y1="54" x2="810" y2="54" stroke="rgba(148, 163, 184, 0.25)" stroke-width="6" stroke-linecap="round" />
        <line id="s2-red-line" x1="90" y1="54" x2="810" y2="54" stroke="#ef4444" stroke-width="6" stroke-linecap="round" />
        <circle cx="90" cy="54" r="14" fill="#ef4444" />
        <text x="90" y="100" text-anchor="middle" class="tl-lbl" fill="#f8fafc">JAN</text>
        <circle id="s2-dot-feb" cx="450" cy="54" r="14" fill="#475569" />
        <text x="450" y="100" text-anchor="middle" class="tl-lbl" fill="#94a3b8">FEB</text>
        <circle id="s2-dot-apr" cx="810" cy="54" r="14" fill="#475569" />
        <text x="810" y="100" text-anchor="middle" class="tl-lbl" fill="#94a3b8">APR</text>
      </g>
    </svg>

    <style>
      [data-composition-id="scene2"] .arch-bg {{
        position: absolute; inset: 0; width: 1080px; height: 1920px;
        background:
          repeating-linear-gradient(90deg, rgba(0, 164, 239, 0.035) 0px, rgba(0, 164, 239, 0.035) 2px, transparent 2px, transparent 108px),
          linear-gradient(180deg, #040814 0%, #0b162e 48%, #040814 100%);
      }}
      [data-composition-id="scene2"] svg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
      [data-composition-id="scene2"] .cal-yr {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.06em; }}
      [data-composition-id="scene2"] .cal-mo {{ font-family: "Oswald", "Inter", sans-serif; font-size: 46px; font-weight: 700; letter-spacing: 0.03em; }}
      [data-composition-id="scene2"] .cal-tab {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; }}
      [data-composition-id="scene2"] .kicker {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.06em; }}
      [data-composition-id="scene2"] .chip-lbl {{ font-family: "Oswald", "Inter", sans-serif; font-size: 36px; font-weight: 700; }}
      [data-composition-id="scene2"] .rack-lbl {{ font-family: "Oswald", "Inter", sans-serif; font-size: 32px; font-weight: 700; }}
      [data-composition-id="scene2"] .stat-huge {{ font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 138px; font-weight: 700; letter-spacing: 0.02em; }}
      [data-composition-id="scene2"] .stat-sub {{ font-family: "Oswald", "Inter", sans-serif; font-size: 40px; font-weight: 700; letter-spacing: 0.05em; }}
      [data-composition-id="scene2"] .note-sm {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 600; }}
      [data-composition-id="scene2"] .card-big {{ font-family: "Oswald", "Inter", sans-serif; font-size: 40px; font-weight: 700; }}
      [data-composition-id="scene2"] .tl-lbl {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        const q = (s) => '[data-composition-id="scene2"] ' + s;

        tl.fromTo(q("#s2-beat-jan"), {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.30, ease: "power2.out" }}, 0.10);
        tl.fromTo(q("#s2-jan-spark"), {{ strokeDasharray: 900, strokeDashoffset: 900 }}, {{ strokeDashoffset: 0, duration: 2.0, ease: "power2.out" }}, {t_15k - 0.3:.2f});

        const cObj = {{ val: 1200 }};
        tl.to(cObj, {{
          val: 15000,
          duration: 1.4,
          ease: "power2.out",
          onUpdate: () => {{
            const el = document.querySelector(q("#s2-15k-num"));
            if (el) el.textContent = "~" + Math.round(cObj.val).toLocaleString("en-US");
          }}
        }}, {t_15k - 0.4:.2f});

        tl.fromTo(q("#s2-red-line"), {{ strokeDasharray: 720, strokeDashoffset: 720 }}, {{ strokeDashoffset: 360, duration: 1.2, ease: "power2.out" }}, {t_feb:.2f});
        tl.to(q("#s2-red-line"), {{ strokeDashoffset: 0, duration: 1.2, ease: "power2.out" }}, {t_apr:.2f});

        tl.to(q("#s2-beat-jan"), {{ opacity: 0, duration: 0.18 }}, {t_feb - 0.18:.2f});
        tl.set(q("#s2-beat-jan"), {{ visibility: "hidden" }}, {t_feb:.2f});
        tl.set(q("#s2-beat-feb"), {{ visibility: "visible", opacity: 0, y: 16 }}, {t_feb:.2f});
        tl.to(q("#s2-beat-feb"), {{ opacity: 1, y: 0, duration: 0.28, ease: "power2.out" }}, {t_feb:.2f});

        ["#s2-rack-1", "#s2-rack-2", "#s2-rack-3", "#s2-rack-4"].forEach((rk, idx) => {{
          tl.to(q(rk), {{ fill: "rgba(239, 68, 68, 0.28)", stroke: "#fb7185", duration: 0.35 }}, {t_feb + 0.5:.2f} + idx * 0.45);
        }});

        tl.to(q("#s2-dot-feb"), {{ fill: "#ef4444", duration: 0.2 }}, {t_feb:.2f});
        tl.to(q("#s2-m-feb"), {{ fill: "rgba(239, 68, 68, 0.28)", stroke: "#fb7185", duration: 0.2 }}, {t_feb:.2f});
        tl.to(q("#s2-month-big"), {{
          duration: 0.05,
          onComplete: () => {{ const m = document.querySelector(q("#s2-month-big")); if (m) m.textContent = "FEBRUARY 7–8"; }},
          onReverseComplete: () => {{ const m = document.querySelector(q("#s2-month-big")); if (m) m.textContent = "JANUARY 22–23"; }}
        }}, {t_feb:.2f});

        tl.to(q("#s2-beat-feb"), {{ opacity: 0, duration: 0.18 }}, {t_apr - 0.18:.2f});
        tl.set(q("#s2-beat-feb"), {{ visibility: "hidden" }}, {t_apr:.2f});
        tl.set(q("#s2-beat-apr"), {{ visibility: "visible", opacity: 0, y: 16 }}, {t_apr:.2f});
        tl.to(q("#s2-beat-apr"), {{ opacity: 1, y: 0, duration: 0.25 }}, {t_apr:.2f});

        tl.fromTo(q("#s2-ap-1"), {{ opacity: 0, scale: 0.9 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: "back.out(1.4)" }}, {t_apr + 0.65:.2f});
        tl.fromTo(q("#s2-ap-2"), {{ opacity: 0, scale: 0.9 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: "back.out(1.4)" }}, {t_apr + 1.50:.2f});
        tl.fromTo(q("#s2-ap-3"), {{ opacity: 0, scale: 0.9 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: "back.out(1.4)" }}, {t_apr + 2.40:.2f});
        tl.fromTo(q("#s2-ap-4"), {{ opacity: 0, scale: 0.9 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: "back.out(1.4)" }}, {t_apr + 3.40:.2f});

        tl.to(q("#s2-dot-apr"), {{ fill: "#ef4444", duration: 0.2 }}, {t_apr:.2f});
        tl.to(q("#s2-m-apr"), {{ fill: "rgba(239, 68, 68, 0.28)", stroke: "#fb7185", duration: 0.2 }}, {t_apr:.2f});
        tl.to(q("#s2-month-big"), {{
          duration: 0.05,
          onComplete: () => {{ const m = document.querySelector(q("#s2-month-big")); if (m) m.textContent = "APRIL 8 & 27–28"; }},
          onReverseComplete: () => {{ const m = document.querySelector(q("#s2-month-big")); if (m) m.textContent = "FEBRUARY 7–8"; }}
        }}, {t_apr:.2f});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["scene2"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (COMP_DIR / "scene2.html").write_text(html, encoding="utf-8")


def write_scene3() -> None:
    """Scene 3 (34.49 - 52.03s): Zoomed data-center aisle backdrop + Exchange Online pipeline + July cable + 48+h auth lockout."""
    s3_start = SCENES["scene3"]["start"]
    dur = SCENES["scene3"]["duration"]
    t_july = round(38.34 - s3_start, 2)
    t_aug = round(43.82 - s3_start, 2)

    html = f"""<template id="scene3-template">
  <div data-composition-id="scene3" data-width="1080" data-height="1920" data-duration="{dur:.3f}">
    <div class="photo-wrap" data-layout-allow-overflow="true">
      <img id="s3-dc-img" class="photo-img" src="assets/media/s2_azure_datacenter.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <g transform="translate(90, 395)">
       <g id="s3-beat-jun">
        <rect width="900" height="920" rx="24" fill="rgba(5, 9, 20, 0.90)" stroke="rgba(0, 164, 239, 0.45)" stroke-width="2" />
        {ms_logo_svg(44, 38, 32)}
        <text x="465" y="66" text-anchor="middle" class="kicker" fill="#38bdf8">JUNE 2 · MICROSOFT EXCHANGE ONLINE</text>
        <text x="450" y="114" text-anchor="middle" class="note-sm" fill="#fb7185">DELIVERY FAILURES ACROSS 3 MAJOR REGIONS</text>

        <g transform="translate(50, 175)">
          <rect width="800" height="430" rx="18" fill="rgba(5, 9, 20, 0.92)" stroke="rgba(56, 189, 248, 0.25)" stroke-width="1.5" />
          <path d="M 85,120 L 210,105 L 235,195 L 155,250 L 90,195 Z" fill="rgba(56, 189, 248, 0.16)" stroke="#38bdf8" stroke-width="1.5" />
          <path d="M 355,95 L 470,90 L 485,180 L 385,205 L 345,150 Z" fill="rgba(56, 189, 248, 0.16)" stroke="#38bdf8" stroke-width="1.5" />
          <path d="M 555,115 L 720,125 L 735,260 L 620,285 L 545,215 Z" fill="rgba(56, 189, 248, 0.16)" stroke="#38bdf8" stroke-width="1.5" />

          <path id="s3-pipe-1" d="M 165,175 Q 285,115 415,150" fill="none" stroke="#38bdf8" stroke-width="4" stroke-dasharray="10 8" />
          <path id="s3-pipe-2" d="M 415,150 Q 530,115 645,195" fill="none" stroke="#38bdf8" stroke-width="4" stroke-dasharray="10 8" />

          <g transform="translate(165, 175)">
            <g id="s3-env-1">
              <rect x="-24" y="-16" width="48" height="32" rx="5" fill="#0f172a" stroke="#fb7185" stroke-width="2.5" />
              <path d="M -24,-16 L 0,4 L 24,-16" fill="none" stroke="#fb7185" stroke-width="2.5" />
            </g>
          </g>
          <g transform="translate(415, 150)">
            <g id="s3-env-2">
              <rect x="-24" y="-16" width="48" height="32" rx="5" fill="#0f172a" stroke="#fb7185" stroke-width="2.5" />
              <path d="M -24,-16 L 0,4 L 24,-16" fill="none" stroke="#fb7185" stroke-width="2.5" />
            </g>
          </g>

          <circle cx="165" cy="175" r="14" fill="#fb7185" />
          <text x="165" y="340" text-anchor="middle" class="reg-lbl" fill="#f8fafc">NORTH AMERICA</text>
          <circle cx="415" cy="150" r="14" fill="#fb7185" />
          <text x="415" y="340" text-anchor="middle" class="reg-lbl" fill="#f8fafc">EUROPE</text>
          <circle cx="645" cy="195" r="14" fill="#fb7185" />
          <text x="645" y="340" text-anchor="middle" class="reg-lbl" fill="#f8fafc">ASIA-PACIFIC</text>
        </g>

        <rect x="140" y="665" width="620" height="175" rx="18" fill="rgba(239, 68, 68, 0.16)" stroke="#fb7185" stroke-width="2" />
        <text x="450" y="742" text-anchor="middle" class="stat-med" fill="#fb7185">EMAIL QUEUES STALLED</text>
        <text x="450" y="796" text-anchor="middle" class="note-sm" fill="#f8fafc">ENTERPRISE DELIVERY DELAYED</text>
       </g>
      </g>

      <g transform="translate(90, 395)">
       <g id="s3-beat-jul" opacity="0" visibility="hidden">
        <rect width="900" height="920" rx="24" fill="rgba(5, 9, 20, 0.90)" stroke="rgba(245, 158, 11, 0.50)" stroke-width="2" />
        <text x="450" y="68" text-anchor="middle" class="kicker" fill="#f59e0b">JULY · AZURE WEST US MAINTENANCE ERROR</text>
        <text x="450" y="114" text-anchor="middle" class="note-sm" fill="#94a3b8">APPROXIMATELY 5 HOURS DISRUPTED</text>

        <g transform="translate(70, 165)">
          <rect width="760" height="220" rx="18" fill="rgba(5, 9, 20, 0.94)" stroke="rgba(56, 189, 248, 0.30)" stroke-width="1.5" />
          <rect x="40" y="55" width="170" height="110" rx="12" fill="rgba(56, 189, 248, 0.14)" stroke="#38bdf8" stroke-width="2" />
          <text x="125" y="120" text-anchor="middle" class="reg-lbl" fill="#f8fafc">AZURE CORE</text>

          <rect x="550" y="55" width="170" height="110" rx="12" fill="rgba(239, 68, 68, 0.16)" stroke="#fb7185" stroke-width="2" />
          <text x="635" y="120" text-anchor="middle" class="reg-lbl" fill="#fb7185">M365 APPS</text>

          <line id="s3-cable-left" x1="210" y1="110" x2="365" y2="110" stroke="#38bdf8" stroke-width="8" stroke-linecap="round" />
          <line id="s3-cable-right" x1="395" y1="110" x2="550" y2="110" stroke="#fb7185" stroke-width="8" stroke-linecap="round" />
          <text id="s3-spark-x" x="380" y="122" text-anchor="middle" class="stat-med" fill="#fb7185">⚡</text>
        </g>

        <g id="s3-app-1" transform="translate(70, 430)">
          <rect width="365" height="190" rx="18" fill="rgba(56, 189, 248, 0.14)" stroke="#38bdf8" stroke-width="2" />
          <text x="182" y="95" text-anchor="middle" class="card-big" fill="#f8fafc">SHAREPOINT</text>
          <text x="182" y="142" text-anchor="middle" class="note-sm" fill="#fb7185">DISRUPTED</text>
        </g>
        <g id="s3-app-2" transform="translate(465, 430)">
          <rect width="365" height="190" rx="18" fill="rgba(56, 189, 248, 0.14)" stroke="#38bdf8" stroke-width="2" />
          <text x="182" y="95" text-anchor="middle" class="card-big" fill="#f8fafc">ONEDRIVE</text>
          <text x="182" y="142" text-anchor="middle" class="note-sm" fill="#fb7185">DISRUPTED</text>
        </g>
        <g id="s3-app-3" transform="translate(70, 650)">
          <rect width="365" height="190" rx="18" fill="rgba(56, 189, 248, 0.14)" stroke="#38bdf8" stroke-width="2" />
          <text x="182" y="95" text-anchor="middle" class="card-big" fill="#f8fafc">TEAMS</text>
          <text x="182" y="142" text-anchor="middle" class="note-sm" fill="#fb7185">DISRUPTED</text>
        </g>
        <g id="s3-app-4" transform="translate(465, 650)">
          <rect width="365" height="190" rx="18" fill="rgba(56, 189, 248, 0.14)" stroke="#38bdf8" stroke-width="2" />
          <text x="182" y="95" text-anchor="middle" class="card-big" fill="#f8fafc">COPILOT CHAT</text>
          <text x="182" y="142" text-anchor="middle" class="note-sm" fill="#fb7185">DISRUPTED</text>
        </g>
       </g>
      </g>

      <g transform="translate(90, 395)">
       <g id="s3-beat-aug" opacity="0" visibility="hidden">
        <rect width="900" height="920" rx="24" fill="rgba(5, 9, 20, 0.92)" stroke="#fb7185" stroke-width="2.5" />
        <text x="450" y="72" text-anchor="middle" class="kicker" fill="#fb7185">AUG 31 – SEP 3 &amp; SEP 10–17 · MICROSOFT AUTH</text>

        <g transform="translate(65, 125)">
          <rect width="770" height="260" rx="20" fill="rgba(239, 68, 68, 0.14)" stroke="#fb7185" stroke-width="2.5" />
          <text x="385" y="88" text-anchor="middle" class="auth-title" fill="#f8fafc">AUTHENTICATION FAILED</text>
          <text x="385" y="146" text-anchor="middle" class="note-sm" fill="#fb7185">LOCKED OUT · HTTP 502 / 503 SIGN-IN ERRORS</text>
          <rect id="s3-auth-flash" x="185" y="176" width="400" height="54" rx="12" fill="rgba(239, 68, 68, 0.30)" stroke="#fb7185" stroke-width="1.5" />
          <text x="385" y="213" text-anchor="middle" class="reg-lbl" fill="#f8fafc">ACCESS DENIED · RETRYING</text>
        </g>

        <text id="s3-48h-txt" x="450" y="595" text-anchor="middle" class="stat-giant" fill="#fb7185">48+ HOURS</text>
        <text x="450" y="665" text-anchor="middle" class="stat-med" fill="#f8fafc">REPORTED RECOVERY TIME</text>

        <rect x="90" y="730" width="720" height="125" rx="16" fill="rgba(56, 189, 248, 0.12)" stroke="rgba(56, 189, 248, 0.45)" stroke-width="1.5" />
        <text x="450" y="782" text-anchor="middle" class="reg-lbl" fill="#38bdf8">SEP 3 · AZURE EAST US (~90 MIN)</text>
        <text x="450" y="826" text-anchor="middle" class="note-sm" fill="#e2e8f0">IMPACTED CHATGPT, CLAUDE, GROK &amp; COPILOT</text>
       </g>
      </g>
    </svg>

    <style>
      [data-composition-id="scene3"] .photo-wrap {{ position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden; }}
      [data-composition-id="scene3"] .photo-img {{ width: 1080px; height: 1920px; object-fit: cover; transform-origin: 50% 42%; }}
      [data-composition-id="scene3"] .photo-tint {{
        position: absolute; inset: 0;
        background: linear-gradient(180deg, rgba(5,9,20,0.92) 0%, rgba(5,9,20,0.55) 24%, rgba(5,9,20,0.44) 50%, rgba(5,9,20,0.60) 72%, rgba(5,9,20,0.94) 86%, rgba(5,9,20,0.98) 100%);
      }}
      [data-composition-id="scene3"] svg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
      [data-composition-id="scene3"] .kicker {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.05em; }}
      [data-composition-id="scene3"] .note-sm {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 600; }}
      [data-composition-id="scene3"] .reg-lbl {{ font-family: "Oswald", "Inter", sans-serif; font-size: 30px; font-weight: 700; letter-spacing: 0.04em; }}
      [data-composition-id="scene3"] .card-big {{ font-family: "Oswald", "Inter", sans-serif; font-size: 40px; font-weight: 700; }}
      [data-composition-id="scene3"] .stat-med {{ font-family: "Oswald", "Inter", sans-serif; font-size: 44px; font-weight: 700; letter-spacing: 0.04em; }}
      [data-composition-id="scene3"] .auth-title {{ font-family: "Oswald", "Inter", sans-serif; font-size: 52px; font-weight: 700; letter-spacing: 0.04em; }}
      [data-composition-id="scene3"] .stat-giant {{ font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 146px; font-weight: 700; letter-spacing: 0.02em; }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        const q = (s) => '[data-composition-id="scene3"] ' + s;

        tl.fromTo(q("#s3-dc-img"), {{ scale: 1.16, x: 14 }}, {{ scale: 1.24, x: -14, duration: {dur:.3f}, ease: "none" }}, 0);
        tl.fromTo(q("#s3-beat-jun"), {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.28 }}, 0.05);
        tl.to(q("#s3-env-1"), {{ x: 125, y: -32, duration: 1.5, ease: "power2.out" }}, 0.35);
        tl.to(q("#s3-env-2"), {{ x: 115, y: -18, duration: 1.5, ease: "power2.out" }}, 0.55);
        tl.to(q("#s3-pipe-1"), {{ stroke: "#fb7185", duration: 0.3 }}, 1.85);
        tl.to(q("#s3-pipe-2"), {{ stroke: "#fb7185", duration: 0.3 }}, 2.05);

        tl.to(q("#s3-beat-jun"), {{ opacity: 0, duration: 0.18 }}, {t_july - 0.18:.2f});
        tl.set(q("#s3-beat-jun"), {{ visibility: "hidden" }}, {t_july:.2f});
        tl.set(q("#s3-beat-jul"), {{ visibility: "visible", opacity: 0, y: 14 }}, {t_july:.2f});
        tl.to(q("#s3-beat-jul"), {{ opacity: 1, y: 0, duration: 0.25 }}, {t_july:.2f});

        tl.to(q("#s3-cable-right"), {{ x: 42, duration: 0.35, ease: "power3.out" }}, {t_july + 0.55:.2f});
        tl.to(q("#s3-app-1"), {{ opacity: 0.35, duration: 0.3 }}, {t_july + 2.00:.2f});
        tl.to(q("#s3-app-2"), {{ opacity: 0.35, duration: 0.3 }}, {t_july + 2.85:.2f});
        tl.to(q("#s3-app-3"), {{ opacity: 0.35, duration: 0.3 }}, {t_july + 3.60:.2f});
        tl.to(q("#s3-app-4"), {{ opacity: 0.35, duration: 0.3 }}, {t_july + 4.30:.2f});

        tl.to(q("#s3-beat-jul"), {{ opacity: 0, duration: 0.18 }}, {t_aug - 0.18:.2f});
        tl.set(q("#s3-beat-jul"), {{ visibility: "hidden" }}, {t_aug:.2f});
        tl.set(q("#s3-beat-aug"), {{ visibility: "visible", opacity: 0, y: 14 }}, {t_aug:.2f});
        tl.to(q("#s3-beat-aug"), {{ opacity: 1, y: 0, duration: 0.28 }}, {t_aug:.2f});

        tl.to(q("#s3-auth-flash"), {{ opacity: 0.25, duration: 0.35, repeat: 10, yoyo: true, ease: "none" }}, {t_aug + 0.4:.2f});
        const hObj = {{ v: 4 }};
        tl.to(hObj, {{
          v: 48,
          duration: 1.8,
          ease: "power2.out",
          onUpdate: () => {{
            const el = document.querySelector(q("#s3-48h-txt"));
            if (el) el.textContent = Math.round(hObj.v) + "+ HOURS";
          }}
        }}, {t_aug + 4.6:.2f});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["scene3"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (COMP_DIR / "scene3.html").write_text(html, encoding="utf-8")


def write_scene4() -> None:
    """Scene 4 (52.03 - 72.22s): Empty corporate office night + Breaking M365 ticker with MS logo + 7.4M+ burst + 24h clock."""
    s4_start = SCENES["scene4"]["start"]
    dur = SCENES["scene4"]["duration"]
    t_apps = round(57.76 - s4_start, 2)
    t_74m = round(63.50 - s4_start, 2)
    t_24h = round(67.22 - s4_start, 2)

    html = f"""<template id="scene4-template">
  <div data-composition-id="scene4" data-width="1080" data-height="1920" data-duration="{dur:.3f}">
    <div class="photo-wrap" data-layout-allow-overflow="true">
      <img id="s4-office-img" class="photo-img" src="assets/media/s4_empty_office.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <g transform="translate(90, 378)" data-layout-allow-safe-zone="true">
        <rect width="900" height="72" rx="14" fill="rgba(239, 68, 68, 0.22)" stroke="#fb7185" stroke-width="2" />
        <rect x="0" y="0" width="190" height="72" rx="14" fill="#ef4444" />
        <text x="95" y="47" text-anchor="middle" class="ticker-tag" fill="#f8fafc">BREAKING</text>
        {ms_logo_svg(210, 21, 30)}
        <text x="256" y="47" class="ticker-txt" fill="#f8fafc">MICROSOFT 365 GLOBAL DISRUPTION</text>
      </g>

      <g transform="translate(90, 488)">
       <g id="s4-beat-map">
        <rect width="900" height="710" rx="24" fill="rgba(5, 9, 20, 0.86)" stroke="rgba(251, 113, 133, 0.45)" stroke-width="2" />
        <text x="450" y="62" text-anchor="middle" class="kicker" fill="#fb7185">74+ COUNTRIES IMPACTED · NOV 12–14</text>

        <g transform="translate(450, 290)">
          <path d="M -330,-90 L -190,-105 L -165,-10 L -245,45 L -325,-15 Z" fill="rgba(56, 189, 248, 0.10)" stroke="rgba(56, 189, 248, 0.32)" stroke-width="1.5" />
          <path d="M -95,-115 L 40,-120 L 55,-30 L -45,-5 L -100,-55 Z" fill="rgba(56, 189, 248, 0.10)" stroke="rgba(56, 189, 248, 0.32)" stroke-width="1.5" />
          <path d="M 110,-95 L 285,-85 L 295,30 L 175,50 L 105,-20 Z" fill="rgba(56, 189, 248, 0.10)" stroke="rgba(56, 189, 248, 0.32)" stroke-width="1.5" />
          <path d="M 140,80 L 250,75 L 265,155 L 155,165 Z" fill="rgba(56, 189, 248, 0.10)" stroke="rgba(56, 189, 248, 0.32)" stroke-width="1.5" />
          <circle id="s4-wave-1" cx="0" cy="0" r="80" fill="none" stroke="#fb7185" stroke-width="3" opacity="0.8" />
          <circle id="s4-wave-2" cx="0" cy="0" r="145" fill="none" stroke="#ef4444" stroke-width="2.5" opacity="0.6" />
          <circle cx="-250" cy="-40" r="12" fill="#fb7185" />
          <text x="-250" y="-64" text-anchor="middle" class="map-lbl" fill="#f8fafc">UNITED STATES</text>
          <circle cx="-20" cy="-65" r="12" fill="#fb7185" />
          <text x="-20" y="-89" text-anchor="middle" class="map-lbl" fill="#f8fafc">EUROPE</text>
          <circle cx="205" cy="-35" r="12" fill="#fb7185" />
          <text x="205" y="-59" text-anchor="middle" class="map-lbl" fill="#f8fafc">JAPAN</text>
          <circle cx="195" cy="115" r="12" fill="#fb7185" />
          <text x="195" y="158" text-anchor="middle" class="map-lbl" fill="#f8fafc">AUSTRALIA</text>
        </g>

        <g transform="translate(36, 515)">
         <g id="s4-svc-strip" opacity="0">
          <rect x="0" y="0" width="156" height="145" rx="14" fill="rgba(239, 68, 68, 0.16)" stroke="#fb7185" stroke-width="1.5" />
          <text x="78" y="84" text-anchor="middle" class="svc-lbl" fill="#f8fafc">OUTLOOK</text>
          <rect x="168" y="0" width="156" height="145" rx="14" fill="rgba(239, 68, 68, 0.16)" stroke="#fb7185" stroke-width="1.5" />
          <text x="246" y="72" text-anchor="middle" class="svc-lbl" fill="#f8fafc">EXCHANGE</text>
          <text x="246" y="110" text-anchor="middle" class="svc-sm" fill="#fb7185">ONLINE</text>
          <rect x="336" y="0" width="156" height="145" rx="14" fill="rgba(239, 68, 68, 0.16)" stroke="#fb7185" stroke-width="1.5" />
          <text x="414" y="72" text-anchor="middle" class="svc-lbl" fill="#f8fafc">TEAMS</text>
          <text x="414" y="110" text-anchor="middle" class="svc-sm" fill="#fb7185">FEATURES</text>
          <rect x="504" y="0" width="156" height="145" rx="14" fill="rgba(239, 68, 68, 0.16)" stroke="#fb7185" stroke-width="1.5" />
          <text x="582" y="84" text-anchor="middle" class="svc-lbl" fill="#f8fafc">SHAREPOINT</text>
          <rect x="672" y="0" width="156" height="145" rx="14" fill="rgba(239, 68, 68, 0.16)" stroke="#fb7185" stroke-width="1.5" />
          <text x="750" y="84" text-anchor="middle" class="svc-lbl" fill="#f8fafc">COPILOT</text>
         </g>
        </g>
       </g>
      </g>

      <g transform="translate(90, 488)">
       <g id="s4-beat-74m" opacity="0" visibility="hidden">
        <rect width="900" height="710" rx="24" fill="rgba(5, 9, 20, 0.90)" stroke="#fb7185" stroke-width="2.5" />
        <g id="s4-notif-burst" transform="translate(450, 260)"></g>

        <text x="450" y="72" text-anchor="middle" class="kicker" fill="#38bdf8">DOWNDETECTOR WORLDWIDE LOGS</text>
        <text id="s4-74m-num" x="450" y="295" text-anchor="middle" class="stat-massive" fill="#fb7185">7,400,000+</text>
        <text x="450" y="366" text-anchor="middle" class="stat-sub" fill="#f8fafc">OUTAGE REPORTS RECORDED</text>

        <g transform="translate(90, 445)">
         <g id="s4-clock-card" opacity="0">
          <rect width="720" height="205" rx="18" fill="rgba(239, 68, 68, 0.16)" stroke="#fb7185" stroke-width="2" />
          <g transform="translate(115, 102)">
            <circle cx="0" cy="0" r="64" fill="rgba(5, 9, 20, 0.92)" stroke="#fb7185" stroke-width="4" />
            <line id="s4-clock-hand" x1="0" y1="0" x2="0" y2="-46" stroke="#f8fafc" stroke-width="5" stroke-linecap="round" />
            <circle cx="0" cy="0" r="6" fill="#fb7185" />
          </g>
          <text x="225" y="96" class="clock-big" fill="#fb7185">24+ HOURS</text>
          <text x="225" y="148" class="note-sm" fill="#f8fafc">GLOBAL BUSINESS DISRUPTION</text>
         </g>
        </g>
       </g>
      </g>

      <g transform="translate(90, 1245)" data-layout-allow-safe-zone="true">
        <rect width="900" height="106" rx="16" fill="rgba(5, 9, 20, 0.90)" stroke="rgba(56, 189, 248, 0.30)" stroke-width="1.5" />
        <text x="450" y="45" text-anchor="middle" class="kicker" fill="#38bdf8">REUTERS REPORTING · NOV 12–14, 2026</text>
        <text x="450" y="84" text-anchor="middle" class="note-sm" fill="#94a3b8">7.4M+ DOWNDETECTOR REPORTS (NOT UNIQUE USER COUNT)</text>
      </g>
    </svg>

    <style>
      [data-composition-id="scene4"] .photo-wrap {{ position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden; }}
      [data-composition-id="scene4"] .photo-img {{ width: 1080px; height: 1920px; object-fit: cover; transform-origin: center center; }}
      [data-composition-id="scene4"] .photo-tint {{
        position: absolute; inset: 0;
        background: linear-gradient(180deg, rgba(5,9,20,0.90) 0%, rgba(5,9,20,0.40) 24%, rgba(5,9,20,0.28) 50%, rgba(5,9,20,0.52) 72%, rgba(5,9,20,0.94) 86%, rgba(5,9,20,0.98) 100%);
      }}
      [data-composition-id="scene4"] svg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
      [data-composition-id="scene4"] .ticker-tag {{ font-family: "Oswald", "Inter", sans-serif; font-size: 32px; font-weight: 700; letter-spacing: 0.08em; }}
      [data-composition-id="scene4"] .ticker-txt {{ font-family: "Oswald", "Inter", sans-serif; font-size: 34px; font-weight: 700; letter-spacing: 0.04em; }}
      [data-composition-id="scene4"] .kicker {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.05em; }}
      [data-composition-id="scene4"] .map-lbl {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; }}
      [data-composition-id="scene4"] .svc-lbl {{ font-family: "Oswald", "Inter", sans-serif; font-size: 30px; font-weight: 700; }}
      [data-composition-id="scene4"] .svc-sm {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 700; }}
      [data-composition-id="scene4"] .stat-massive {{ font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 138px; font-weight: 700; letter-spacing: 0.02em; }}
      [data-composition-id="scene4"] .stat-sub {{ font-family: "Oswald", "Inter", sans-serif; font-size: 40px; font-weight: 700; letter-spacing: 0.05em; }}
      [data-composition-id="scene4"] .clock-big {{ font-family: "Oswald", "Inter", sans-serif; font-size: 64px; font-weight: 700; }}
      [data-composition-id="scene4"] .note-sm {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 600; }}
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
        const q = (s) => '[data-composition-id="scene4"] ' + s;

        tl.fromTo(q("#s4-office-img"), {{ scale: 1.0 }}, {{ scale: 1.09, duration: {dur:.3f}, ease: "none" }}, 0);
        tl.fromTo(q("#s4-wave-1"), {{ scale: 0.5, opacity: 0.9 }}, {{ scale: 1.6, opacity: 0, duration: 2.2, repeat: 4, transformOrigin: "0px 0px", ease: "power1.out" }}, 0.1);
        tl.fromTo(q("#s4-wave-2"), {{ scale: 0.5, opacity: 0.8 }}, {{ scale: 1.5, opacity: 0, duration: 2.2, repeat: 4, transformOrigin: "0px 0px", ease: "power1.out" }}, 0.55);
        tl.fromTo(q("#s4-svc-strip"), {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.35 }}, {t_apps - 0.3:.2f});

        const burstGrp = document.querySelector(q("#s4-notif-burst"));
        const rng = createRng(111226);
        for (let i = 0; i < 36; i++) {{
          const angle = (i / 36) * Math.PI * 2 + (rng() - 0.5) * 0.2;
          const dist = 160 + rng() * 210;
          const tx = Math.round(Math.cos(angle) * dist);
          const ty = Math.round(Math.sin(angle) * dist * 0.65);
          const dot = document.createElementNS(svgNS, "rect");
          dot.setAttribute("x", "-10");
          dot.setAttribute("y", "-10");
          dot.setAttribute("width", "20");
          dot.setAttribute("height", "20");
          dot.setAttribute("rx", "5");
          dot.setAttribute("fill", i % 3 === 0 ? "#38bdf8" : "#fb7185");
          dot.setAttribute("opacity", "0");
          burstGrp.appendChild(dot);

          tl.fromTo(dot, {{ x: 0, y: 0, scale: 0.2, opacity: 0 }}, {{ x: tx, y: ty, scale: 1.0, opacity: 0.72, duration: 0.75, ease: "power3.out" }}, {t_74m + 0.55:.2f});
          tl.to(dot, {{ opacity: 0.18, duration: 1.4 }}, {t_74m + 1.50:.2f});
        }}

        tl.to(q("#s4-beat-map"), {{ opacity: 0, duration: 0.18 }}, {t_74m - 0.18:.2f});
        tl.set(q("#s4-beat-map"), {{ visibility: "hidden" }}, {t_74m:.2f});
        tl.set(q("#s4-beat-74m"), {{ visibility: "visible", opacity: 0, scale: 0.94 }}, {t_74m:.2f});
        tl.to(q("#s4-beat-74m"), {{ opacity: 1, scale: 1.0, duration: 0.30, ease: "back.out(1.3)" }}, {t_74m:.2f});

        tl.fromTo(q("#s4-clock-card"), {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.30 }}, {t_24h - 0.3:.2f});
        tl.to(q("#s4-clock-hand"), {{ rotation: 720, transformOrigin: "0px 0px", duration: 3.8, ease: "power1.inOut" }}, {t_24h - 0.2:.2f});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["scene4"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (COMP_DIR / "scene4.html").write_text(html, encoding="utf-8")


def write_scene5() -> None:
    """Scene 5 (72.22 - 96.24s): Architectural Server Vault (Azure Storage) -> Airport Terminal (287 IndiGo Flights) -> Dec 14/17."""
    s5_start = SCENES["scene5"]["start"]
    dur = SCENES["scene5"]["duration"]
    t_airport = round(80.00 - s5_start, 2)
    t_287 = round(82.26 - s5_start, 2)
    t_agent = round(85.34 - s5_start, 2)
    t_dec14 = round(90.88 - s5_start, 2)

    html = f"""<template id="scene5-template">
  <div data-composition-id="scene5" data-width="1080" data-height="1920" data-duration="{dur:.3f}">
    <div id="s5-storage-bg" class="photo-wrap" data-layout-allow-overflow="true">
      <div class="storage-vault"></div>
    </div>

    <div id="s5-airport-wrap" class="photo-wrap" data-layout-allow-overflow="true" style="opacity:0;visibility:hidden;">
      <img id="s5-airport-img" class="photo-img" src="assets/media/s5_airport_terminal.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <g transform="translate(90, 395)">
       <g id="s5-beat-storage">
        <rect width="900" height="920" rx="24" fill="rgba(5, 9, 20, 0.90)" stroke="rgba(0, 164, 239, 0.45)" stroke-width="2" />
        {ms_logo_svg(44, 38, 32)}
        <text x="465" y="68" text-anchor="middle" class="kicker" fill="#38bdf8">DECEMBER 13–14 · MULTIPLE GLOBAL REGIONS</text>
        <text x="450" y="114" text-anchor="middle" class="stat-med" fill="#fb7185">MICROSOFT AZURE STORAGE FAILURE</text>

        <g transform="translate(110, 175)">
          <rect width="680" height="230" rx="18" fill="rgba(15, 23, 42, 0.86)" stroke="#fb7185" stroke-width="2" />
          <text x="340" y="64" text-anchor="middle" class="reg-lbl" fill="#f8fafc">RDAGENT HOST AGENT MALFUNCTION</text>
          <rect id="s5-st-1" x="65" y="102" width="160" height="86" rx="12" fill="rgba(56, 189, 248, 0.16)" stroke="#38bdf8" stroke-width="2" />
          <text x="145" y="156" text-anchor="middle" class="reg-lbl" fill="#f8fafc">BLOB</text>
          <rect id="s5-st-2" x="260" y="102" width="160" height="86" rx="12" fill="rgba(56, 189, 248, 0.16)" stroke="#38bdf8" stroke-width="2" />
          <text x="340" y="156" text-anchor="middle" class="reg-lbl" fill="#f8fafc">DISKS</text>
          <rect id="s5-st-3" x="455" y="102" width="160" height="86" rx="12" fill="rgba(56, 189, 248, 0.16)" stroke="#38bdf8" stroke-width="2" />
          <text x="535" y="156" text-anchor="middle" class="reg-lbl" fill="#f8fafc">APIS</text>
        </g>

        <line x1="450" y1="405" x2="450" y2="545" stroke="#fb7185" stroke-width="5" stroke-dasharray="12 10" />
        <rect x="110" y="545" width="680" height="285" rx="18" fill="rgba(239, 68, 68, 0.14)" stroke="#fb7185" stroke-width="2" />
        <text x="450" y="630" text-anchor="middle" class="stat-med" fill="#f8fafc">DEPENDENT BUSINESSES</text>
        <text x="450" y="695" text-anchor="middle" class="stat-med" fill="#fb7185">DISCONNECTED</text>
        <text x="450" y="762" text-anchor="middle" class="note-sm" fill="#94a3b8">REAL-WORLD OPERATIONS AFFECTED</text>
       </g>
      </g>

      <g transform="translate(90, 395)">
       <g id="s5-beat-airport" opacity="0" visibility="hidden">
        <rect width="900" height="390" rx="22" fill="rgba(5, 9, 20, 0.90)" stroke="rgba(245, 158, 11, 0.55)" stroke-width="2" />
        <text x="36" y="54" class="kicker" fill="#f59e0b">AIRPORT DEPARTURES · INDIA</text>
        <text x="864" y="54" text-anchor="end" class="kicker" fill="#94a3b8">STATUS</text>
        <line x1="36" y1="74" x2="864" y2="74" stroke="rgba(148, 163, 184, 0.28)" stroke-width="1.5" />

        <text x="36" y="132" class="brd-row" fill="#f8fafc">6E 204 · DEL → BOM</text>
        <rect id="s5-b1" x="620" y="96" width="244" height="50" rx="10" fill="rgba(56, 189, 248, 0.18)" stroke="#38bdf8" stroke-width="1.5" />
        <text id="s5-t1" x="742" y="132" text-anchor="middle" class="brd-st" fill="#38bdf8">ON TIME</text>

        <text x="36" y="218" class="brd-row" fill="#f8fafc">6E 518 · BLR → HYD</text>
        <rect id="s5-b2" x="620" y="182" width="244" height="50" rx="10" fill="rgba(56, 189, 248, 0.18)" stroke="#38bdf8" stroke-width="1.5" />
        <text id="s5-t2" x="742" y="218" text-anchor="middle" class="brd-st" fill="#38bdf8">ON TIME</text>

        <text x="36" y="304" class="brd-row" fill="#f8fafc">6E 741 · MAA → CCU</text>
        <rect id="s5-b3" x="620" y="268" width="244" height="50" rx="10" fill="rgba(56, 189, 248, 0.18)" stroke="#38bdf8" stroke-width="1.5" />
        <text id="s5-t3" x="742" y="304" text-anchor="middle" class="brd-st" fill="#38bdf8">ON TIME</text>

        <g transform="translate(0, 420)">
         <g id="s5-287-card" opacity="0">
          <rect width="900" height="310" rx="22" fill="rgba(5, 9, 20, 0.90)" stroke="#fb7185" stroke-width="2.5" />
          <text id="s5-287-num" x="450" y="170" text-anchor="middle" class="stat-giant" fill="#fb7185">287</text>
          <text x="450" y="232" text-anchor="middle" class="stat-med" fill="#f8fafc">INDIGO FLIGHTS CANCELLED</text>
          <text x="450" y="278" text-anchor="middle" class="note-sm" fill="#94a3b8">MINISTRY OF CIVIL AVIATION REPORTING</text>
         </g>
        </g>

        <g transform="translate(0, 760)">
         <g id="s5-cause-card" opacity="0">
          <rect width="900" height="145" rx="18" fill="rgba(5, 9, 20, 0.92)" stroke="#38bdf8" stroke-width="2" />
          {ms_logo_svg(36, 54, 34)}
          <text x="470" y="60" text-anchor="middle" class="reg-lbl" fill="#38bdf8">CAUSE: AZURE HOST AGENT FAILURE</text>
          <text x="470" y="108" text-anchor="middle" class="note-sm" fill="#f8fafc">MICROSOFT: NO EVIDENCE OF MALICIOUS ACTIVITY</text>
         </g>
        </g>
       </g>
      </g>

      <g transform="translate(90, 440)">
       <g id="s5-beat-dec14" opacity="0" visibility="hidden">
        <rect width="900" height="820" rx="24" fill="rgba(5, 9, 20, 0.90)" stroke="rgba(251, 113, 133, 0.50)" stroke-width="2" />
        {ms_logo_svg(44, 42, 32)}
        <text x="465" y="74" text-anchor="middle" class="kicker" fill="#f59e0b">DAYS LATER · SEPARATE M365 DISRUPTIONS</text>

        <rect x="45" y="140" width="810" height="270" rx="20" fill="rgba(239, 68, 68, 0.14)" stroke="#fb7185" stroke-width="2" />
        <text x="450" y="218" text-anchor="middle" class="stat-med" fill="#fb7185">DECEMBER 14</text>
        <text x="450" y="282" text-anchor="middle" class="reg-lbl" fill="#f8fafc">WEST EUROPE NETWORK-ROUTING PROBLEM</text>
        <text x="450" y="340" text-anchor="middle" class="note-sm" fill="#94a3b8">TEAMS · SHAREPOINT · ONEDRIVE · OFFICE FOR WEB</text>

        <rect x="45" y="460" width="810" height="270" rx="20" fill="rgba(245, 158, 11, 0.14)" stroke="#f59e0b" stroke-width="2" />
        <text x="450" y="538" text-anchor="middle" class="stat-med" fill="#f59e0b">DECEMBER 17</text>
        <text x="450" y="602" text-anchor="middle" class="reg-lbl" fill="#f8fafc">SIGN-IN DISRUPTION &amp; HTTP 503 ERRORS</text>
        <text x="450" y="660" text-anchor="middle" class="note-sm" fill="#94a3b8">LOGIN PROMPTS · OUTLOOK, TEAMS, ONEDRIVE</text>
       </g>
      </g>
    </svg>

    <style>
      [data-composition-id="scene5"] .photo-wrap {{ position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden; }}
      [data-composition-id="scene5"] .storage-vault {{
        position: absolute; inset: 0;
        background:
          repeating-linear-gradient(90deg, rgba(251, 113, 133, 0.04) 0px, rgba(251, 113, 133, 0.04) 3px, transparent 3px, transparent 135px),
          linear-gradient(180deg, #050914 0%, #0d172c 48%, #040710 100%);
      }}
      [data-composition-id="scene5"] .photo-img {{ width: 1080px; height: 1920px; object-fit: cover; transform-origin: center center; }}
      [data-composition-id="scene5"] .photo-tint {{
        position: absolute; inset: 0;
        background: linear-gradient(180deg, rgba(5,9,20,0.90) 0%, rgba(5,9,20,0.44) 24%, rgba(5,9,20,0.28) 50%, rgba(5,9,20,0.52) 72%, rgba(5,9,20,0.94) 86%, rgba(5,9,20,0.98) 100%);
      }}
      [data-composition-id="scene5"] svg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
      [data-composition-id="scene5"] .kicker {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.05em; }}
      [data-composition-id="scene5"] .stat-med {{ font-family: "Oswald", "Inter", sans-serif; font-size: 46px; font-weight: 700; letter-spacing: 0.04em; }}
      [data-composition-id="scene5"] .reg-lbl {{ font-family: "Oswald", "Inter", sans-serif; font-size: 32px; font-weight: 700; letter-spacing: 0.04em; }}
      [data-composition-id="scene5"] .note-sm {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 600; }}
      [data-composition-id="scene5"] .brd-row {{ font-family: "Oswald", "Inter", sans-serif; font-size: 38px; font-weight: 700; letter-spacing: 0.03em; }}
      [data-composition-id="scene5"] .brd-st {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; }}
      [data-composition-id="scene5"] .stat-giant {{ font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 156px; font-weight: 700; letter-spacing: 0.02em; }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        const q = (s) => '[data-composition-id="scene5"] ' + s;

        tl.fromTo(q("#s5-beat-storage"), {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.28 }}, 0.05);
        ["#s5-st-1", "#s5-st-2", "#s5-st-3"].forEach((st, idx) => {{
          tl.to(q(st), {{ fill: "rgba(239, 68, 68, 0.28)", stroke: "#fb7185", duration: 0.30 }}, 1.40 + idx * 0.50);
        }});

        tl.to(q("#s5-beat-storage"), {{ opacity: 0, duration: 0.16 }}, {t_airport - 0.16:.2f});
        tl.set(q("#s5-beat-storage"), {{ visibility: "hidden" }}, {t_airport:.2f});
        tl.set(q("#s5-storage-bg"), {{ opacity: 0, visibility: "hidden" }}, {t_airport:.2f});
        tl.set(q("#s5-airport-wrap"), {{ opacity: 1, visibility: "visible" }}, {t_airport:.2f});
        tl.fromTo(q("#s5-airport-img"), {{ scale: 1.07 }}, {{ scale: 1.0, duration: {dur - t_airport:.3f}, ease: "none" }}, {t_airport:.2f});

        tl.set(q("#s5-beat-airport"), {{ visibility: "visible", opacity: 0, y: 16 }}, {t_airport:.2f});
        tl.to(q("#s5-beat-airport"), {{ opacity: 1, y: 0, duration: 0.28 }}, {t_airport:.2f});

        [["#s5-b1", "#s5-t1", 0.7], ["#s5-b2", "#s5-t2", 1.2], ["#s5-b3", "#s5-t3", 1.7]].forEach(([bx, tx, off]) => {{
          const at = {t_airport:.2f} + off;
          tl.to(q(bx), {{ fill: "rgba(239, 68, 68, 0.26)", stroke: "#fb7185", duration: 0.20 }}, at);
          tl.to(q(tx), {{
            duration: 0.05,
            onComplete: () => {{ const el = document.querySelector(q(tx)); if (el) {{ el.textContent = "CANCELLED"; el.setAttribute("fill", "#fb7185"); }} }},
            onReverseComplete: () => {{ const el = document.querySelector(q(tx)); if (el) {{ el.textContent = "ON TIME"; el.setAttribute("fill", "#38bdf8"); }} }}
          }}, at);
        }});

        tl.fromTo(q("#s5-287-card"), {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1.0, duration: 0.30, ease: "back.out(1.4)" }}, {t_287 - 0.35:.2f});
        const fObj = {{ v: 0 }};
        tl.to(fObj, {{
          v: 287,
          duration: 1.1,
          ease: "power2.out",
          onUpdate: () => {{ const el = document.querySelector(q("#s5-287-num")); if (el) el.textContent = String(Math.round(fObj.v)); }}
        }}, {t_287 - 0.30:.2f});

        tl.fromTo(q("#s5-cause-card"), {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.28 }}, {t_agent:.2f});

        tl.to(q("#s5-beat-airport"), {{ opacity: 0, duration: 0.18 }}, {t_dec14 - 0.18:.2f});
        tl.set(q("#s5-beat-airport"), {{ visibility: "hidden" }}, {t_dec14:.2f});
        tl.set(q("#s5-beat-dec14"), {{ visibility: "visible", opacity: 0, y: 16 }}, {t_dec14:.2f});
        tl.to(q("#s5-beat-dec14"), {{ opacity: 1, y: 0, duration: 0.30 }}, {t_dec14:.2f});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["scene5"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (COMP_DIR / "scene5.html").write_text(html, encoding="utf-8")


def write_scene6() -> None:
    """Scene 6 (96.24 - 115.12s): Grounded corporate skyline backdrop (NO space) + Microsoft Logo Hub + Redmond HQ / Founders / CEO props -> Question."""
    s6_start = SCENES["scene6"]["start"]
    dur = SCENES["scene6"]["duration"]
    t_founders = round(101.98 - s6_start, 2)
    t_ceo = round(104.30 - s6_start, 2)
    t_falters = round(107.28 - s6_start, 2)
    t_question = round(109.74 - s6_start, 2)
    t_follow = round(112.70 - s6_start, 2)

    html = f"""<template id="scene6-template">
  <div data-composition-id="scene6" data-width="1080" data-height="1920" data-duration="{dur:.3f}">
    <div class="photo-wrap" data-layout-allow-overflow="true">
      <img id="s6-office-img" class="photo-img" src="assets/media/s4_empty_office.jpg" alt="" />
      <div class="photo-tint"></div>
    </div>

    <svg viewBox="0 0 1080 1920" width="1080" height="1920">
      <g transform="translate(90, 378)" data-layout-allow-safe-zone="true">
       <g id="s6-hq-card">
        <rect width="900" height="106" rx="18" fill="rgba(5, 9, 20, 0.90)" stroke="rgba(0, 164, 239, 0.50)" stroke-width="2" />
        {ms_logo_svg(28, 25, 56)}
        <text x="108" y="50" class="ms-title" fill="#f8fafc">MICROSOFT CORPORATION</text>
        <text x="108" y="88" class="kicker" fill="#38bdf8">REDMOND, WASHINGTON · FOUNDED 1975</text>
       </g>
      </g>

      <g transform="translate(540, 770)">
       <g id="s6-network-stage">
        <line id="s6-l1" x1="0" y1="0" x2="0" y2="-210" stroke="#00a4ef" stroke-width="4" />
        <line id="s6-l2" x1="0" y1="0" x2="295" y2="-75" stroke="#00a4ef" stroke-width="4" />
        <line id="s6-l3" x1="0" y1="0" x2="225" y2="175" stroke="#00a4ef" stroke-width="4" />
        <line id="s6-l4" x1="0" y1="0" x2="-225" y2="175" stroke="#00a4ef" stroke-width="4" />
        <line id="s6-l5" x1="0" y1="0" x2="-295" y2="-75" stroke="#00a4ef" stroke-width="4" />

        <circle id="s6-ripple" cx="0" cy="0" r="85" fill="none" stroke="#fb7185" stroke-width="5" opacity="0" data-layout-allow-overflow="true" />

        <circle id="s6-core" cx="0" cy="0" r="106" fill="rgba(5, 9, 20, 0.94)" stroke="#00a4ef" stroke-width="3.5" />
        {ms_logo_svg(-26, -56, 52)}
        <text id="s6-core-st" x="0" y="48" text-anchor="middle" class="core-sub" fill="#38bdf8">MICROSOFT</text>

        <g transform="translate(0, -210)">
          <rect id="s6-n1" x="-140" y="-38" width="280" height="76" rx="16" fill="rgba(5, 9, 20, 0.92)" stroke="#38bdf8" stroke-width="2" />
          <text x="0" y="11" text-anchor="middle" class="node-lbl" fill="#f8fafc">BUSINESSES</text>
        </g>
        <g transform="translate(295, -75)">
          <rect id="s6-n2" x="-145" y="-38" width="290" height="76" rx="16" fill="rgba(5, 9, 20, 0.92)" stroke="#38bdf8" stroke-width="2" />
          <text x="0" y="11" text-anchor="middle" class="node-lbl" fill="#f8fafc">GOVERNMENTS</text>
        </g>
        <g transform="translate(225, 175)">
          <rect id="s6-n3" x="-135" y="-38" width="270" height="76" rx="16" fill="rgba(5, 9, 20, 0.92)" stroke="#38bdf8" stroke-width="2" />
          <text x="0" y="11" text-anchor="middle" class="node-lbl" fill="#f8fafc">AIRLINES</text>
        </g>
        <g transform="translate(-225, 175)">
          <rect id="s6-n4" x="-145" y="-38" width="290" height="76" rx="16" fill="rgba(5, 9, 20, 0.92)" stroke="#38bdf8" stroke-width="2" />
          <text x="0" y="11" text-anchor="middle" class="node-lbl" fill="#f8fafc">WINDOWS &amp; M365</text>
        </g>
        <g transform="translate(-295, -75)">
          <rect id="s6-n5" x="-135" y="-38" width="270" height="76" rx="16" fill="rgba(5, 9, 20, 0.92)" stroke="#38bdf8" stroke-width="2" />
          <text x="0" y="11" text-anchor="middle" class="node-lbl" fill="#f8fafc">AZURE CLOUD</text>
        </g>
       </g>
      </g>

      <g transform="translate(90, 1055)" data-layout-allow-safe-zone="true">
        <g id="s6-founders-card" opacity="0">
          <rect x="0" y="0" width="435" height="285" rx="20" fill="rgba(5, 9, 20, 0.92)" stroke="rgba(56, 189, 248, 0.50)" stroke-width="2" />
          <rect x="145" y="34" width="145" height="62" rx="31" fill="rgba(0, 164, 239, 0.16)" stroke="#38bdf8" stroke-width="2" />
          <text x="217" y="76" text-anchor="middle" class="mono-seal" fill="#38bdf8">1975</text>
          <text x="217" y="142" text-anchor="middle" class="kicker" fill="#38bdf8">CO-FOUNDERS</text>
          <text x="217" y="198" text-anchor="middle" class="prop-name" fill="#f8fafc">BILL GATES</text>
          <text x="217" y="246" text-anchor="middle" class="prop-name" fill="#f8fafc">&amp; PAUL ALLEN</text>
        </g>

        <g id="s6-ceo-card" opacity="0">
          <rect x="465" y="0" width="435" height="285" rx="20" fill="rgba(5, 9, 20, 0.92)" stroke="rgba(251, 113, 133, 0.50)" stroke-width="2" />
          <rect x="610" y="34" width="145" height="62" rx="31" fill="rgba(251, 113, 133, 0.16)" stroke="#fb7185" stroke-width="2" />
          <text x="682" y="76" text-anchor="middle" class="mono-seal" fill="#fb7185">CEO</text>
          <text x="682" y="142" text-anchor="middle" class="kicker" fill="#fb7185">CHIEF EXECUTIVE</text>
          <text x="682" y="200" text-anchor="middle" class="prop-name" fill="#f8fafc">SATYA NADELLA</text>
          <text x="682" y="248" text-anchor="middle" class="note-sm" fill="#94a3b8">LEADING SINCE 2014</text>
        </g>
      </g>

      <g transform="translate(540, 770)">
        <g id="s6-question-card" opacity="0" visibility="hidden">
          <rect x="-440" y="-250" width="880" height="500" rx="26" fill="rgba(5, 9, 20, 0.92)" stroke="rgba(0, 164, 239, 0.60)" stroke-width="2.5" />
          {ms_logo_svg(-28, -212, 56)}
          <text x="0" y="-56" text-anchor="middle" class="q-main" fill="#f8fafc">IS THE WORLD</text>
          <text x="0" y="32" text-anchor="middle" class="q-main" fill="#fb7185">TOO DEPENDENT</text>
          <text x="0" y="120" text-anchor="middle" class="q-main" fill="#38bdf8">ON MICROSOFT?</text>
          <text x="0" y="198" text-anchor="middle" class="q-sub" fill="#94a3b8">SHARE YOUR THOUGHTS IN THE COMMENTS</text>
        </g>
      </g>

      <g transform="translate(540, 1140)">
        <g id="s6-follow-pill" opacity="0" visibility="hidden">
          <rect x="-270" y="-42" width="540" height="84" rx="42" fill="rgba(0, 164, 239, 0.18)" stroke="#00a4ef" stroke-width="2" />
          <text x="0" y="11" text-anchor="middle" class="follow-txt" fill="#f8fafc">FOLLOW · TECH DOCUMENTARIES</text>
        </g>
      </g>
    </svg>

    <style>
      [data-composition-id="scene6"] .photo-wrap {{ position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden; }}
      [data-composition-id="scene6"] .photo-img {{ width: 1080px; height: 1920px; object-fit: cover; transform-origin: center center; }}
      [data-composition-id="scene6"] .photo-tint {{
        position: absolute; inset: 0;
        background: linear-gradient(180deg, rgba(5,9,20,0.92) 0%, rgba(5,9,20,0.52) 24%, rgba(5,9,20,0.40) 50%, rgba(5,9,20,0.62) 72%, rgba(5,9,20,0.95) 86%, rgba(5,9,20,0.98) 100%);
      }}
      [data-composition-id="scene6"] svg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
      [data-composition-id="scene6"] .ms-title {{ font-family: "Oswald", "Inter", sans-serif; font-size: 40px; font-weight: 700; letter-spacing: 0.04em; }}
      [data-composition-id="scene6"] .kicker {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.05em; }}
      [data-composition-id="scene6"] .core-sub {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.04em; }}
      [data-composition-id="scene6"] .node-lbl {{ font-family: "Oswald", "Inter", sans-serif; font-size: 32px; font-weight: 700; letter-spacing: 0.03em; }}
      [data-composition-id="scene6"] .prop-name {{ font-family: "Oswald", "Inter", sans-serif; font-size: 40px; font-weight: 700; letter-spacing: 0.03em; }}
      [data-composition-id="scene6"] .mono-seal {{ font-family: "Oswald", "Inter", sans-serif; font-size: 32px; font-weight: 700; letter-spacing: 0.08em; }}
      [data-composition-id="scene6"] .note-sm {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 600; }}
      [data-composition-id="scene6"] .q-main {{ font-family: "Oswald", "League Gothic", "Inter", sans-serif; font-size: 76px; font-weight: 700; letter-spacing: 0.03em; }}
      [data-composition-id="scene6"] .q-sub {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 700; letter-spacing: 0.05em; }}
      [data-composition-id="scene6"] .follow-txt {{ font-family: "Inter", sans-serif; font-size: 28px; font-weight: 800; letter-spacing: 0.08em; }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        const q = (s) => '[data-composition-id="scene6"] ' + s;

        tl.fromTo(q("#s6-office-img"), {{ scale: 1.04 }}, {{ scale: 1.14, duration: {dur:.3f}, ease: "none" }}, 0);
        tl.fromTo(q("#s6-hq-card"), {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.35 }}, 0.10);
        tl.fromTo(q("#s6-network-stage"), {{ opacity: 0, scale: 0.90 }}, {{ opacity: 1, scale: 1.0, duration: 0.45, ease: "power2.out" }}, 0.25);

        tl.fromTo(q("#s6-founders-card"), {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.30, ease: "back.out(1.3)" }}, {t_founders:.2f});
        tl.fromTo(q("#s6-ceo-card"), {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.30, ease: "back.out(1.3)" }}, {t_ceo:.2f});

        tl.to(q("#s6-core"), {{ stroke: "#fb7185", duration: 0.25 }}, {t_falters:.2f});
        tl.to(q("#s6-core-st"), {{
          duration: 0.05,
          onComplete: () => {{ const c = document.querySelector(q("#s6-core-st")); if (c) {{ c.textContent = "OFFLINE"; c.setAttribute("fill", "#fb7185"); }} }},
          onReverseComplete: () => {{ const c = document.querySelector(q("#s6-core-st")); if (c) {{ c.textContent = "MICROSOFT"; c.setAttribute("fill", "#38bdf8"); }} }}
        }}, {t_falters:.2f});
        tl.fromTo(q("#s6-ripple"), {{ scale: 1.0, opacity: 0.9 }}, {{ scale: 5.2, opacity: 0, duration: 1.4, ease: "power2.out", transformOrigin: "0px 0px" }}, {t_falters:.2f});

        ["#s6-l1", "#s6-l2", "#s6-l3", "#s6-l4", "#s6-l5"].forEach((ln, idx) => {{
          tl.to(q(ln), {{ stroke: "#fb7185", duration: 0.25 }}, {t_falters + 0.10:.2f} + idx * 0.10);
        }});
        ["#s6-n1", "#s6-n2", "#s6-n3", "#s6-n4", "#s6-n5"].forEach((nd, idx) => {{
          tl.to(q(nd), {{ stroke: "#fb7185", fill: "rgba(239, 68, 68, 0.22)", duration: 0.28 }}, {t_falters + 0.18:.2f} + idx * 0.10);
        }});

        tl.to([q("#s6-hq-card"), q("#s6-network-stage"), q("#s6-founders-card"), q("#s6-ceo-card")], {{ opacity: 0, duration: 0.30 }}, {t_question - 0.32:.2f});
        tl.set([q("#s6-hq-card"), q("#s6-network-stage")], {{ visibility: "hidden" }}, {t_question:.2f});
        tl.set(q("#s6-question-card"), {{ visibility: "visible", opacity: 0, scale: 0.92 }}, {t_question:.2f});
        tl.to(q("#s6-question-card"), {{ opacity: 1, scale: 1.0, duration: 0.40, ease: "back.out(1.3)" }}, {t_question:.2f});

        tl.set(q("#s6-follow-pill"), {{ visibility: "visible", opacity: 0, y: 12 }}, {t_follow:.2f});
        tl.to(q("#s6-follow-pill"), {{ opacity: 1, y: 0, duration: 0.30, ease: "power2.out" }}, {t_follow:.2f});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["scene6"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    (COMP_DIR / "scene6.html").write_text(html, encoding="utf-8")


def main() -> None:
    COMP_DIR.mkdir(parents=True, exist_ok=True)
    write_index_html()
    write_backdrop()
    write_badges()
    write_captions()
    write_transitions()
    write_scene1()
    write_scene2()
    write_scene3()
    write_scene4()
    write_scene5()
    write_scene6()
    print(f"Generated index.html + 10 compositions in {BASE_DIR} (duration={TOTAL_DUR:.3f}s)")


if __name__ == "__main__":
    main()
