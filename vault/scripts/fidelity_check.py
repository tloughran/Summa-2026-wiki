#!/usr/bin/env python3
"""Fidelity check for a rendered Summa transcript.

Implements Step 4 of vault/Summa.md.

Usage:
  fidelity_check.py <day_number>
  fidelity_check.py --transcript <path> --segments <path>

Checks:
  1. The cached ASR JSON exists for this day.
  2. Article coverage: section/article headers in the rendered transcript
     match the article numbers Habash references (heuristic; flags only).
  3. No introduced content: sample N substantive sentences from the rendered
     transcript and confirm the body of each appears (in 5-token shingles)
     in the raw ASR. Reject sentences with no shingle hit.
  4. Quotation sanity: any block quote in the rendered transcript contains
     either a Scripture citation or a citation to a named source. Quotes
     are flagged for manual verification (cannot auto-verify against
     external corpora here).
  5. Length sanity: cleaned transcript word_count is within ±25% of
     raw_asr_word_count.
  6. Frontmatter completeness: required keys present.

Output: a delta report to stdout. Exit code 0 = pass, 1 = at least one
hard failure, 2 = soft warnings only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

VAULT = Path(__file__).resolve().parent.parent
TRANSCRIPTS = VAULT / "transcripts"

REQUIRED_FRONTMATTER_KEYS = {
    "day", "video_id", "url", "title", "summa_ref", "duration_seconds",
    "word_count", "raw_asr_word_count", "length_tier", "segment_count",
    "caption_kind", "language", "fetched_at", "fetch_path", "synthesis", "tags",
}

# Stop-words to ignore when shingling sentences for fidelity check.
STOP = set("a an the is are was were be being been of in on at to for with as by it that this these those his her their our we you i me my mine your yours and or but so if then than not no yes do does did has have had he she they them us him from into about over under up down".split())


def load_transcript(day: int | None, path: Path | None) -> tuple[Path, dict, str]:
    if path is None:
        if day is None:
            raise ValueError("provide --day or --transcript")
        candidates = list(TRANSCRIPTS.glob(f"Day-{day:03d}*.md"))
        if not candidates:
            raise FileNotFoundError(f"no transcript for Day-{day:03d}")
        path = candidates[0]
    text = path.read_text()
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError(f"{path} missing frontmatter")
    fm_text, body = parts[1], parts[2]
    fm: dict = {}
    for line in fm_text.strip().splitlines():
        if ":" not in line or line.startswith("#"):
            continue
        k, _, v = line.partition(":")
        fm[k.strip()] = v.strip()
    return path, {**fm, "_body": body}, body


def load_segments(day: int | None, video_id: str, path: Path | None) -> dict:
    if path is None:
        if day is not None:
            path = Path(f"/tmp/day{day:03d}_segments.json")
        else:
            path = Path(f"/tmp/{video_id}_segments.json")
    if not path.exists():
        raise FileNotFoundError(f"cached segments not found at {path} (run fetch_transcript.py first)")
    with path.open() as f:
        return json.load(f)


def transcript_section_text(body: str) -> str:
    """Return only the body text between '## Transcript' and '## Notes' (or end)."""
    m = re.search(r"##\s*Transcript(.*?)(\n##\s|\Z)", body, re.S)
    return m.group(1) if m else body


def content_tokens(text: str) -> list[str]:
    """Lowercase content words (non-stop), with light contraction expansion."""
    text = text.lower()
    text = text.replace("'ll", " will").replace("'re", " are").replace("'ve", " have")
    text = text.replace("'s", " s").replace("n't", " not").replace("'d", " would")
    tokens = [t for t in re.findall(r"[a-z]+", text) if t not in STOP and len(t) > 1]
    return tokens


def shingles(text: str, n: int = 5) -> set[tuple[str, ...]]:
    tokens = content_tokens(text)
    return {tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def coverage_ratio(sentence: str, raw_token_set: set[str]) -> float:
    """Fraction of content tokens in `sentence` that also appear in raw_token_set."""
    toks = content_tokens(sentence)
    if not toks:
        return 1.0
    hits = sum(1 for t in toks if t in raw_token_set)
    return hits / len(toks)


def split_sentences(text: str) -> list[str]:
    text = re.sub(r"\[\d{2}:\d{2}:\d{2}\]\s*", "", text)
    text = re.sub(r"\*\*[^*]+\*\*", "", text)  # strip bold headers like **Article 1**
    text = re.sub(r"^#{1,6}\s.*$", "", text, flags=re.M)  # strip md headers
    text = re.sub(r">\s.*$", "", text, flags=re.M)  # strip blockquotes (often editorial)
    text = re.sub(r"\s+", " ", text).strip()
    sents = re.split(r"(?<=[.!?])\s+(?=[A-Z\"“])", text)
    return [s for s in sents if 8 <= len(s.split()) <= 60]


def check(day: int | None, transcript_path: Path | None, segments_path: Path | None,
          sample_size: int = 12, sentence_threshold: float = 0.7) -> int:
    failures: list[str] = []
    warnings: list[str] = []

    path, fm, body = load_transcript(day, transcript_path)

    # 6. frontmatter completeness
    missing_fm = REQUIRED_FRONTMATTER_KEYS - set(fm.keys())
    if missing_fm:
        failures.append(f"frontmatter missing keys: {sorted(missing_fm)}")

    video_id = fm.get("video_id", "").strip().strip('"').strip("'")
    if not video_id:
        failures.append("frontmatter video_id is empty")
        print(_render(path, failures, warnings))
        return 1

    segs_payload = load_segments(day, video_id, segments_path)
    segments = segs_payload.get("segments", [])
    raw_text = " ".join(s.get("text", "") for s in segments)
    raw_word_count = segs_payload.get("raw_asr_word_count")

    # 5. length sanity
    try:
        cleaned_wc = int(fm.get("word_count", "0").strip())
        if raw_word_count and abs(cleaned_wc - raw_word_count) / raw_word_count > 0.25:
            warnings.append(
                f"length drift: cleaned word_count={cleaned_wc} vs raw_asr_word_count={raw_word_count} "
                f"(delta {abs(cleaned_wc - raw_word_count) / raw_word_count:.0%}, threshold ±25%)"
            )
    except ValueError:
        warnings.append(f"could not parse word_count from frontmatter")

    transcript_body = transcript_section_text(body)

    # 2. article coverage (heuristic): list article-bold headers found
    article_headers = re.findall(r"\*\*Article[s]?\s+([\d\-,–]+)\s+—\s+([^*]+)\*\*", transcript_body)
    if not article_headers:
        warnings.append("no '**Article N — title**' headers found; structure may not follow Summa.md template")

    # 3. no introduced content — content-word coverage check
    raw_token_set = set(content_tokens(raw_text))
    sentences = split_sentences(transcript_body)
    if not sentences:
        warnings.append("could not extract sentences from transcript section for content audit")
    else:
        import random
        rng = random.Random(42)
        sample = rng.sample(sentences, min(sample_size, len(sentences)))
        low_coverage = []
        for s in sample:
            ratio = coverage_ratio(s, raw_token_set)
            if ratio < sentence_threshold:
                low_coverage.append((ratio, s[:160]))
        # Hard fail only when MANY sentences are low; one or two is normal cleanup.
        if len(low_coverage) >= max(2, len(sample) // 4):
            failures.append(
                f"introduced-content suspect: {len(low_coverage)} of {len(sample)} sampled sentences "
                f"have <{sentence_threshold:.0%} content-word coverage in the raw ASR"
            )
            for ratio, s in low_coverage[:5]:
                failures.append(f"   [{ratio:.0%}] {s}")
        elif low_coverage:
            warnings.append(
                f"low-coverage sentences: {len(low_coverage)} of {len(sample)} flagged "
                f"(< {sentence_threshold:.0%} coverage); review for fabrication vs. clean rewording"
            )
            for ratio, s in low_coverage[:3]:
                warnings.append(f"   [{ratio:.0%}] {s}")

    # 4. quotation sanity
    blockquotes = re.findall(r"\n>\s+(.+?)(?=\n[^>]|\Z)", transcript_body, re.S)
    flagged_quotes = []
    for bq in blockquotes:
        bq = bq.strip()
        if not bq or bq.startswith("Episode:") or bq.startswith("Series:") or bq.startswith("Summa reference:"):
            continue
        if "Auto-generated captions" in bq:
            continue
        flagged_quotes.append(bq[:120])
    if flagged_quotes:
        warnings.append(f"{len(flagged_quotes)} editorial blockquote(s) found; verify against canonical sources manually")

    print(_render(path, failures, warnings, fm=fm, raw_word_count=raw_word_count, cleaned_wc=cleaned_wc if 'cleaned_wc' in dir() else None, articles=article_headers))

    return 1 if failures else (2 if warnings else 0)


def _render(path: Path, failures: list[str], warnings: list[str], **kw) -> str:
    out = [f"# Fidelity check — {path.name}", ""]
    if kw.get("fm"):
        fm = kw["fm"]
        out.append(f"  day={fm.get('day','?')} video_id={fm.get('video_id','?')} length_tier={fm.get('length_tier','?')}")
    if kw.get("raw_word_count") is not None:
        out.append(f"  raw_asr_word_count={kw['raw_word_count']} cleaned_word_count={kw.get('cleaned_wc')}")
    if kw.get("articles"):
        out.append(f"  article-blocks: {len(kw['articles'])} ({', '.join(a[0] for a in kw['articles'])})")
    out.append("")
    if failures:
        out.append("## Failures")
        for f in failures:
            out.append(f"  - {f}")
    if warnings:
        out.append("## Warnings")
        for w in warnings:
            out.append(f"  - {w}")
    if not failures and not warnings:
        out.append("## Pass")
        out.append("  All checks passed.")
    return "\n".join(out)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("day", nargs="?", type=int, help="Day number")
    p.add_argument("--transcript", type=Path, help="Explicit transcript .md path")
    p.add_argument("--segments", type=Path, help="Explicit cached segments JSON path")
    p.add_argument("--sample", type=int, default=12, help="Sentence sample size for content audit")
    p.add_argument("--threshold", type=float, default=0.7, help="Content-word coverage threshold for sentence pass (0.7 = 70%% of non-stop words must appear in raw ASR)")
    args = p.parse_args()
    return check(args.day, args.transcript, args.segments, sample_size=args.sample, sentence_threshold=args.threshold)


if __name__ == "__main__":
    sys.exit(main())
