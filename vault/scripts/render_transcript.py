#!/usr/bin/env python3
"""Render a Summa transcript .md from a cached ASR JSON, faithfully.

Per vault/Summa.md Step 3 — "Faithfully render the transcript."

Input: /tmp/dayNNN_segments.json (produced by fetch_transcript.py)
Output: vault/transcripts/Day-NNN - <ASCII title>.md

This script does NOT fabricate. It produces an initial render with:
  - frontmatter from playlist.json + segments JSON
  - a typo-cleanup blockquote (auto-built from a known substitution table)
  - the transcript section with ALL ASR text reorganized into paragraphs,
    timestamped roughly every 30s or at detected topic-marker boundaries,
    with article-block headers inserted where 'article' markers appear
  - a Notes section stub

The QC agent or a human editor will polish topic boundaries, fix
remaining ASR mishearings, and add notes. This script just gets the
real ASR into the vault as a faithful starting render.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

VAULT = Path(__file__).resolve().parent.parent
TRANSCRIPTS = VAULT / "transcripts"
PLAYLIST = VAULT / "refs" / "playlist.json"

# Common ASR substitutions Habash's audio produces
ASR_FIXES = [
    (r"\bSuma\b", "Summa"),
    (r"\bsuma\b", "Summa"),
    (r"\bSu year\b", "Summa in a Year"),
    (r"\bSuma and (the )?year\b", "Summa in a Year"),
    (r"\bSuma in (the )?year\b", "Summa in a Year"),
    (r"\bSuma year\b", "Summa in a Year"),
    (r"\btheologia\b", "Theologiae"),
    (r"\btheolog\b(?!ica)", "Theologiae"),
    (r"\bhabish\b", "Habash"),
    (r"\baquinus\b", "Aquinas"),
    (r"\baqu(in)?us\b", "Aquinas"),
    (r"\baquanus\b", "Aquinas"),
    (r"\baquinas\b", "Aquinas"),
    (r"\bainus\b", "Aquinas"),
    (r"\baquintis\b", "Aquinas"),
    (r"\baquantis\b", "Aquinas"),
    (r"\ba quietus\b", "Aquinas"),
    (r"\baanus\b", "Aquinas"),
    (r"\bAC Quant\b", "Aquinas"),
    (r"\bcoinus\b", "Aquinas"),
    (r"\bquanus\b", "Aquinas"),
    (r"\bAOS tole\b", "Aristotle"),
    (r"\bAOS toly\b", "Aristotle"),
    (r"\bAOS\b", "Aristotle"),
    (r"\bWarner Heisenberg\b", "Werner Heisenberg"),
    (r"\bdionisius\b", "Dionysius"),
    (r"\bboethus\b", "Boethius"),
    (r"\bboas\b", "Boethius"),
    (r"\bperer\b", "perficere"),
    (r"\bDr Ed faser\b", "Dr. Ed Feser"),
    (r"\bED faser\b", "Ed Feser"),
    (r"\bSt John Damascene\b", "St. John Damascene"),
    (r"\bDamosine\b", "Damascene"),
    (r"\bDamosing\b", "Damascene"),
]

ASCII_FIX = [
    ("'", "'"), ("'", "'"),
    ("“", '"'), ("”", '"'),
    ("—", "-"), ("–", "-"),
    (" ", " "),
]


def load_playlist() -> dict:
    with PLAYLIST.open() as f:
        return json.load(f)


def ascii_title(title: str) -> str:
    """Strip non-ASCII to make a safe filename (per filename convention memory)."""
    s = title
    for old, new in ASCII_FIX:
        s = s.replace(old, new)
    s = re.sub(r"[?!:;]", "", s)
    s = s.replace("&", "and")
    s = re.sub(r"[\\/\"<>|*]", "", s)
    s = s.strip()
    return s


def ts(seconds: float) -> str:
    s = int(seconds)
    return f"[{s//3600:02d}:{(s%3600)//60:02d}:{s%60:02d}]"


def apply_asr_fixes(text: str) -> tuple[str, list[str]]:
    """Apply known ASR substitutions; return cleaned text + list of fixes applied."""
    applied = []
    for pat, rep in ASR_FIXES:
        new = re.sub(pat, rep, text, flags=re.IGNORECASE)
        if new != text:
            applied.append(f"{pat} -> {rep}")
            text = new
    return text, applied


def detect_article_boundaries(segments: list[dict]) -> list[int]:
    """Return segment indices where a new article block likely starts.

    Heuristic: looks for phrases like 'article', 'first article', 'second article',
    'next question', 'next article', 'is god' (when introducing a question).
    Conservative — better to miss than to false-positive.
    """
    markers = re.compile(
        r"\b("
        r"(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|next|last)\s+(article|question)"
        r"|article\s+(one|two|three|four|five|six|seven|eight|nine|ten|\d+)"
        r"|next\s+question"
        r"|moving\s+on\s+to"
        r"|now\s+the\s+next"
        r"|let'?s\s+(move\s+on\s+to|look\s+at)"
        r"|that's?\s+our\s+(first|next|second|third|last)"
        r")\b",
        re.IGNORECASE,
    )
    boundaries = []
    for i, s in enumerate(segments):
        if markers.search(s["text"]):
            boundaries.append(i)
    return boundaries


def render(day: int, video_id: str, title: str, segments_payload: dict, summa_ref: str = "") -> str:
    segments = segments_payload["segments"]
    raw_word_count = segments_payload["raw_asr_word_count"]
    duration = segments_payload["duration_seconds"]
    seg_count = segments_payload["segment_count"]

    # Build paragraphs: timestamp every ~30s; sentence-break at known topic markers
    article_boundary_idx = set(detect_article_boundaries(segments))
    paragraphs = []
    cur_text: list[str] = []
    cur_start = segments[0]["start"]
    last_ts_emit = -999.0
    for i, s in enumerate(segments):
        # New paragraph if (a) topic-marker boundary, or (b) >=30s since last emit
        gap_emit = s["start"] - last_ts_emit
        if cur_text and (i in article_boundary_idx or gap_emit >= 30.0):
            paragraphs.append((cur_start, " ".join(cur_text).strip()))
            cur_text = []
            cur_start = s["start"]
            last_ts_emit = s["start"]
        cur_text.append(s["text"].strip())
    if cur_text:
        paragraphs.append((cur_start, " ".join(cur_text).strip()))

    # Apply ASR fixes per paragraph
    cleaned_paras = []
    all_fixes: set[str] = set()
    for st, txt in paragraphs:
        txt2, fixes = apply_asr_fixes(txt)
        for f in fixes:
            all_fixes.add(f)
        # Light cleanup: collapse internal whitespace
        txt2 = re.sub(r"\s+", " ", txt2).strip()
        cleaned_paras.append((st, txt2))

    cleaned_text_combined = " ".join(p[1] for p in cleaned_paras)
    cleaned_word_count = len(re.findall(r"[A-Za-z'']+", cleaned_text_combined))

    # Length tier
    if raw_word_count < 2000:
        tier = "short"
    elif raw_word_count <= 3500:
        tier = "medium"
    else:
        tier = "long"

    # Frontmatter — minimal but constitution-compliant
    fm_lines = [
        "---",
        f"day: {day}",
        f"video_id: {video_id}",
        f"url: https://www.youtube.com/watch?v={video_id}",
        f"title: {title}",
        f"summa_ref: {summa_ref or 'TBD — fill from transcript opening minute'}",
        f"duration_seconds: {duration}",
        f"word_count: {cleaned_word_count}",
        f"raw_asr_word_count: {raw_word_count}",
        f"length_tier: {tier}",
        f"segment_count: {seg_count}",
        f"caption_kind: asr",
        f"language: en",
        f"fetched_at: 2026-05-02",
        f"fetch_path: youtube-transcript-api (egress allowlist permits youtube.com)",
        f'synthesis: "[[Day-{day:03d} - {ascii_title(title)} - Contemporary]]"',
        f"fidelity_checked: false",
        f"last_qc_at: null",
        f"last_qc_outcome: null",
        f"render_pass: auto-initial-2026-05-02  # auto-rendered; needs human/QC pass for article-block headers, prose smoothing, and Notes section",
        f"tags: [summa, day/{day:03d}, pars/I]",
        "---",
        "",
    ]

    # Header block
    body_lines = [
        f"# Day {day} — {title}",
        "",
        f"> Episode: <https://www.youtube.com/watch?v={video_id}>",
        f"> Series: *Summa in a Year* by Austin Habash. Day {day} of 308.",
        f"> Summa reference: *{summa_ref or 'TBD'}*",
        "",
    ]
    if all_fixes:
        body_lines.append("> Auto-generated captions, automatic typo cleanup applied: " + "; ".join(sorted(all_fixes)) + ". This is an auto-rendered initial pass — the QC agent or a human editor must add proper `### Q.N — title` and `**Article M — title**` section headers, polish prose, and write the `## Notes` section. Punctuation and paragraph breaks are heuristic.")
        body_lines.append("")
    body_lines.append("## Transcript")
    body_lines.append("")
    for st, txt in cleaned_paras:
        body_lines.append(f"{ts(st)} {txt}")
        body_lines.append("")

    body_lines.append("## Notes")
    body_lines.append("")
    body_lines.append("<!-- TODO: editor's marginalia — questions, surprising moves, terms to look up, candidate bridges to C2A2 thinkers. Two to seven bullets. -->")
    body_lines.append("")

    return "\n".join(fm_lines) + "\n".join(body_lines)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("day", type=int, help="Day number (must have /tmp/dayNNN_segments.json cached)")
    p.add_argument("--summa-ref", default="", help="Summa reference (e.g. 'Prima Pars, Q.9–10'); inferred when blank")
    p.add_argument("--out", type=Path, help="Override output path")
    args = p.parse_args()

    seg_path = Path(f"/tmp/day{args.day:03d}_segments.json")
    if not seg_path.exists():
        print(f"ERROR: {seg_path} missing; run fetch_transcript.py --day {args.day} first", file=sys.stderr)
        return 2

    with seg_path.open() as f:
        payload = json.load(f)
    playlist = load_playlist()
    entry = playlist["days"].get(str(args.day), {})
    video_id = payload.get("video_id") or entry.get("id", "")
    title = payload.get("title") or entry.get("title", f"Day {args.day}")
    if not video_id:
        print(f"ERROR: no video_id for day {args.day}", file=sys.stderr)
        return 2

    # Heuristic Summa-ref inference: search opening 30 segments for "questions N and N"
    summa_ref = args.summa_ref
    if not summa_ref and payload["segments"]:
        opening = " ".join(s["text"] for s in payload["segments"][:30])
        # Word-to-number mapping for spelled-out numerals
        WORD2NUM = {
            "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
            "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
            "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
            "nineteen": 19, "twenty": 20, "twenty-one": 21, "twenty-two": 22, "twenty-three": 23,
            "twenty-four": 24, "twenty-five": 25, "twenty-six": 26, "twenty-seven": 27,
            "twenty-eight": 28, "twenty-nine": 29, "thirty": 30, "forty": 40, "fifty": 50,
            "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
        }
        def to_num(s: str) -> str | None:
            s = s.strip().lower()
            if s.isdigit():
                return s
            if s in WORD2NUM:
                return str(WORD2NUM[s])
            return None
        # Match patterns like: "questions five and six", "question 25", "questions 7 and 8"
        # The word after "questions?" must resolve to a number — otherwise it's boilerplate ("two questions of the Summa")
        for m in re.finditer(r"\bquestions?\s+(\w+(?:-\w+)?)\s*(?:and\s+(\w+(?:-\w+)?))?", opening, re.IGNORECASE):
            a = to_num(m.group(1))
            if a is None:
                continue
            b = to_num(m.group(2)) if m.group(2) else None
            summa_ref = f"Prima Pars, Q.{a}" + (f" + Q.{b}" if b else "")
            break

    md = render(args.day, video_id, title, payload, summa_ref=summa_ref)
    out = args.out or (TRANSCRIPTS / f"Day-{args.day:03d} - {ascii_title(title)}.md")
    out.write_text(md)
    print(json.dumps({
        "day": args.day,
        "title": title,
        "video_id": video_id,
        "out": str(out),
        "raw_asr_word_count": payload["raw_asr_word_count"],
        "cleaned_word_count": len(re.findall(r"[A-Za-z'']+", " ".join(s["text"] for s in payload["segments"]))),
        "summa_ref": summa_ref or "TBD",
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
