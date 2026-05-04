#!/usr/bin/env python3
"""Fetch a YouTube transcript for one Summa-in-a-Year episode.

Usage:
  fetch_transcript.py <video_id>           # writes /tmp/dayNNN_segments.json (NNN derived from playlist.json)
  fetch_transcript.py --day <N>            # looks up video_id from playlist.json
  fetch_transcript.py <video_id> --day <N> # explicit override

Prints stats to stdout: day, video_id, title (from playlist), segment_count,
raw_asr_word_count, duration_seconds, output path.

Requires `youtube-transcript-api` (pip install --break-system-packages youtube-transcript-api).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

VAULT = Path(__file__).resolve().parent.parent
PLAYLIST = VAULT / "refs" / "playlist.json"


def load_playlist() -> dict:
    if not PLAYLIST.exists():
        return {"days": {}}
    with PLAYLIST.open() as f:
        return json.load(f)


def find_day_for_video(playlist: dict, video_id: str) -> int | None:
    for day_str, entry in playlist.get("days", {}).items():
        if entry.get("id") == video_id:
            return int(day_str)
    return None


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("video_id", nargs="?", help="YouTube video id (11-char)")
    p.add_argument("--day", type=int, help="Day number; if --video_id absent, look up from playlist.json")
    p.add_argument("--out", type=Path, help="Output JSON path (default: /tmp/dayNNN_segments.json)")
    args = p.parse_args()

    playlist = load_playlist()

    video_id = args.video_id
    day = args.day
    title = ""

    if video_id and not day:
        day = find_day_for_video(playlist, video_id)
    if day and not video_id:
        entry = playlist.get("days", {}).get(str(day), {})
        video_id = entry.get("id")
        title = entry.get("title", "")
    if day and video_id and not title:
        entry = playlist.get("days", {}).get(str(day), {})
        title = entry.get("title", "")

    if not video_id:
        print("ERROR: provide a video_id or a --day number that resolves in playlist.json", file=sys.stderr)
        return 2

    try:
        from youtube_transcript_api import YouTubeTranscriptApi  # type: ignore
    except ImportError:
        print("ERROR: pip install --break-system-packages youtube-transcript-api", file=sys.stderr)
        return 2

    api = YouTubeTranscriptApi()
    fetched = api.fetch(video_id)
    segs = [{"text": s.text, "start": s.start, "duration": s.duration} for s in fetched]

    raw_text = " ".join(s["text"] for s in segs).strip()
    raw_text_norm = re.sub(r"\s+", " ", raw_text)
    word_count = len(re.findall(r"[A-Za-z'']+", raw_text_norm))
    duration_seconds = int(round(segs[-1]["start"] + segs[-1]["duration"])) if segs else 0

    out_path = args.out or Path(f"/tmp/day{day:03d}_segments.json") if day else Path(f"/tmp/{video_id}_segments.json")

    payload = {
        "video_id": video_id,
        "day": day,
        "title": title,
        "segment_count": len(segs),
        "raw_asr_word_count": word_count,
        "duration_seconds": duration_seconds,
        "language": "en",
        "caption_kind": "asr",
        "segments": segs,
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=None))

    print(json.dumps({
        "day": day,
        "video_id": video_id,
        "title": title,
        "segment_count": len(segs),
        "raw_asr_word_count": word_count,
        "duration_seconds": duration_seconds,
        "out_path": str(out_path),
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
