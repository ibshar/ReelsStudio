#!/usr/bin/env python3
"""Generate frame-synced karaoke captions composition from Whisper transcript.json."""

from __future__ import annotations

import json
from pathlib import Path

REEL_DIR = Path(__file__).resolve().parent.parent
CAP_JSON = REEL_DIR / "assets" / "captions" / "transcript.json"
OUT_HTML = REEL_DIR / "compositions" / "captions.html"

ACCENT_WORDS = {
    "dead", "internet", "theory", "bots", "bots,", "bots.", "automated",
    "ai-generated", "ai-assisted.", "artificial.", "51%", "2024.", "35%",
    "mid-2025,", "fake", "human", "human?", "machine", "cheap", "easy.",
    "majority", "alive", "comment", "disturbing", "people?", "people,",
    "thales", "2025", "imperva", "stanford", "imperial", "london",
}


def fix_word(raw: str, prev_clean: str, next_raw: str) -> str:
    w = raw.strip()
    lw = w.lower()
    if lw == "in" and next_raw.strip().lower().startswith(("videos", "research")):
        return "And"
    if lw == "an" and next_raw.strip().lower().startswith("ai-generated"):
        return "And"
    if lw == "badbot":
        return "Bad Bot"
    if lw == "thales":
        return "Thales'"
    if lw == "2025,":
        return "2025" if next_raw.strip().lower() == "imperva" else "2025,"
    if lw == "dead" and prev_clean.lower() == "the":
        return "Dead"
    if lw == "internet" and prev_clean == "Dead":
        return "Internet"
    if lw == "theory." and prev_clean == "Internet":
        return "Theory."
    if lw == "internet" and next_raw.strip().lower().startswith("archive"):
        return "Internet"
    if lw == "archive,":
        return "Archive,"
    if lw == "2025," and prev_clean.lower() == "mid":
        return "2025,"
    return w


def main() -> None:
    data = json.loads(CAP_JSON.read_text(encoding="utf-8"))
    duration = max(111.33, float(data["duration"]))

    raw_words = []
    for seg in data["segments"]:
        for w in seg.get("words", []):
            raw_words.append(w)

    cleaned = []
    prev_clean = ""
    for i, w in enumerate(raw_words):
        next_raw = raw_words[i + 1]["word"] if i + 1 < len(raw_words) else ""
        txt = fix_word(w["word"], prev_clean, next_raw)
        if not txt:
            continue
        is_suffix = txt.startswith(("%", "-", "'", ",")) or (txt in {"%"})
        is_hyphen_cont = bool(cleaned) and cleaned[-1]["text"].endswith("-")
        if cleaned and (is_suffix or is_hyphen_cont):
            cleaned[-1]["text"] += txt
            cleaned[-1]["end"] = round(float(w["end"]), 3)
            cleaned[-1]["accent"] = cleaned[-1]["accent"] or (
                cleaned[-1]["text"].lower().strip(".,?!") in {x.strip(".,?!") for x in ACCENT_WORDS}
                or cleaned[-1]["text"].rstrip(".,?!") in {"51%", "35%"}
            )
            prev_clean = cleaned[-1]["text"]
            continue
        cleaned.append({
            "text": txt,
            "start": round(float(w["start"]), 3),
            "end": round(float(w["end"]), 3),
            "accent": txt.lower().strip(".,?!") in {x.strip(".,?!") for x in ACCENT_WORDS} or txt in {"51%", "35%", "2024.", "2025"},
        })
        prev_clean = txt

    # Group into 2-4 word beats, breaking on punctuation or pauses > 0.32s
    beats = []
    buf = []
    for idx, w in enumerate(cleaned):
        buf.append(w)
        next_gap = (cleaned[idx + 1]["start"] - w["end"]) if idx + 1 < len(cleaned) else 99.0
        ends_sentence = w["text"].endswith((".", "?", "!"))
        ends_clause = w["text"].endswith((",", ";")) and len(buf) >= 2
        char_len = sum(len(x["text"]) for x in buf) + len(buf)
        if len(buf) >= 4 or ends_sentence or ends_clause or next_gap > 0.32 or char_len > 24:
            b_start = buf[0]["start"]
            b_end = buf[-1]["end"]
            # Hold slightly until next beat starts (max +0.18s) without overlapping
            if idx + 1 < len(cleaned):
                b_end = min(cleaned[idx + 1]["start"] - 0.02, b_end + 0.16)
            else:
                b_end = min(duration - 2.35, b_end + 0.15)
            b_end = max(b_start + 0.18, round(b_end, 3))
            beats.append({
                "id": len(beats),
                "start": b_start,
                "end": b_end,
                "words": buf,
            })
            buf = []

    beats_json = json.dumps(beats, ensure_ascii=False)

    html = f"""<template id="captions-template">
  <div data-composition-id="captions" data-width="1080" data-height="1920" data-duration="{duration:.2f}">
    <div id="caption-stage" data-layout-allow-safe-zone="true"></div>
    <style>
      [data-composition-id="captions"] #caption-stage {{
        position: absolute;
        top: 1460px;
        left: 90px;
        width: 900px;
        height: 145px;
        display: flex;
        align-items: center;
        justify-content: center;
      }}
      [data-composition-id="captions"] .caption-pill {{
        position: absolute;
        max-width: 860px;
        padding: 13px 26px;
        border-radius: 12px;
        background: rgba(5, 7, 13, 0.86);
        border: 1px solid rgba(109, 224, 255, 0.28);
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.82);
        text-align: center;
        opacity: 0;
        visibility: hidden;
      }}
      [data-composition-id="captions"] .cap-word {{
        display: inline-block;
        font-family: "Inter", sans-serif;
        font-size: 40px;
        font-weight: 700;
        line-height: 1.22;
        margin: 0 5px;
        color: #9ba3b0;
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
          tl.to(pill, {{ opacity: 1, y: 0, duration: 0.08, ease: "power2.out" }}, beat.start);
          spans.forEach(({{ el, word }}) => {{
            tl.set(el, {{ color: word.accent ? "#6de0ff" : "#ffffff" }}, word.start);
          }});
          const fadeOutAt = Math.max(beat.start + 0.08, beat.end - 0.06);
          tl.to(pill, {{ opacity: 0, y: -4, duration: 0.06, ease: "power2.in" }}, fadeOutAt);
          tl.set(pill, {{ visibility: "hidden" }}, beat.end);
        }});

        window.__timelines = window.__timelines || {{}};
        window.__timelines["captions"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Generated {OUT_HTML} with {len(beats)} caption beats")


if __name__ == "__main__":
    main()
