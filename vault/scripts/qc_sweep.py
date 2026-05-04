#!/usr/bin/env python3
"""QC sweep helper for the Summa 2026 vault.

This script does the *automatable* parts of the QC sweep described in
vault/Summa.md. It does NOT do semantic evaluation of synthesis quality —
that requires reading and reasoning, which the scheduled-task Claude agent
does on top of this script's output.

What this script does:
  1. Walk the vault, find every (transcript, synthesis) pair.
  2. For each pair, gather: paths, frontmatter fields, file mtimes,
     last_qc_at, fidelity_checked, length-tier validity.
  3. Run fidelity_check.py on each transcript that hasn't been fidelity-checked
     or whose last_qc is older than --staleness days.
  4. Score each pair as: ok | needs-fidelity-review | needs-synthesis-review |
     needs-both | error.
  5. Emit a JSON report to stdout + append a header to _index/QC log.md.

The Claude agent reads the report, decides what to rewrite, and updates
the files. After acting on a pair, the agent calls this script with
--mark <day> --transcript-pass|--synthesis-pass|--rewrote-... to update
the frontmatter and append a log line.

Usage:
  qc_sweep.py                           # full report
  qc_sweep.py --max 6                   # cap to 6 oldest unreviewed pairs
  qc_sweep.py --day 3                   # report for one day
  qc_sweep.py --mark 3 --transcript-pass  --synthesis-pass --note "first qc"
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

VAULT = Path(__file__).resolve().parent.parent
TRANSCRIPTS = VAULT / "transcripts"
SYNTHESIS = VAULT / "synthesis"
QC_LOG = VAULT / "_index" / "QC log.md"
FIDELITY_SCRIPT = VAULT / "scripts" / "fidelity_check.py"


def split_frontmatter(text: str) -> tuple[str, str]:
    """Return (frontmatter_text, body_text). Handles two layouts:

    1. Top frontmatter (transcripts):
         ---\n<fm>\n---\n<body>
       → returns (<fm>, <body>)

    2. Bottom frontmatter (commentary, per Summa.md convention):
         <body>\n\n---\n\n<fm>
       → returns (<fm>, <body>)
    """
    s = text.lstrip()
    # Layout 1: top frontmatter — file starts with ---\n
    if s.startswith("---\n") or s.startswith("---\r\n"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            return parts[1], parts[2]
    # Layout 2: bottom frontmatter — find the last "---" separator and treat what follows as YAML
    # Look for a line that is exactly "---" near the end of file
    matches = list(re.finditer(r"(?m)^---\s*$", text))
    if matches:
        last = matches[-1]
        body = text[: last.start()]
        fm = text[last.end():]
        # Sanity: the candidate fm region should contain at least one "key: value" line
        if re.search(r"^\s*\w[\w_-]*\s*:\s*", fm, re.M):
            return fm, body
    return "", text


def parse_frontmatter(path: Path) -> dict:
    text = path.read_text()
    fm_text, _ = split_frontmatter(text)
    fm: dict = {}
    for line in fm_text.strip().splitlines():
        if ":" not in line or line.strip().startswith("#"):
            continue
        k, _, v = line.partition(":")
        fm[k.strip()] = v.strip()
    return fm


def find_pairs() -> list[dict]:
    pairs: list[dict] = []
    for tpath in sorted(TRANSCRIPTS.glob("Day-*.md")):
        m = re.match(r"Day-(\d{3})", tpath.name)
        if not m:
            continue
        day = int(m.group(1))
        spaths = list(SYNTHESIS.glob(f"Day-{day:03d} *.md"))
        spath = spaths[0] if spaths else None
        tfm = parse_frontmatter(tpath)
        sfm = parse_frontmatter(spath) if spath else {}
        pairs.append({
            "day": day,
            "transcript_path": str(tpath),
            "synthesis_path": str(spath) if spath else None,
            "transcript_fm": tfm,
            "synthesis_fm": sfm,
            "transcript_mtime": tpath.stat().st_mtime,
            "synthesis_mtime": spath.stat().st_mtime if spath else None,
        })
    return pairs


def needs_review(pair: dict, staleness_days: int) -> tuple[bool, str]:
    tfm = pair["transcript_fm"]
    sfm = pair["synthesis_fm"]

    # transcript not fidelity-checked
    if tfm.get("fidelity_checked", "").strip().lower() not in {"true", "yes"}:
        return True, "transcript not fidelity-checked"
    # synthesis missing
    if not pair["synthesis_path"]:
        return True, "synthesis missing"
    # never QCed
    if not (sfm.get("last_qc_at") and sfm.get("last_qc_at") not in {"null", "None", ""}):
        return True, "never QCed"
    # stale QC
    last = sfm.get("last_qc_at", "").strip().strip('"')
    try:
        last_dt = dt.datetime.fromisoformat(last)
    except (ValueError, TypeError):
        return True, "QC timestamp unparseable"
    if (dt.datetime.now() - last_dt).days > staleness_days:
        return True, f"QC older than {staleness_days} days"
    return False, "fresh"


def run_fidelity(day: int) -> dict:
    try:
        result = subprocess.run(
            [sys.executable, str(FIDELITY_SCRIPT), str(day)],
            capture_output=True, text=True, timeout=60,
        )
        return {
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "outcome": "pass" if result.returncode == 0 else ("warn" if result.returncode == 2 else "fail"),
        }
    except Exception as e:
        return {"exit_code": -1, "stdout": "", "stderr": str(e), "outcome": "error"}


def synthesis_static_checks(spath: Path | None, sfm: dict) -> list[str]:
    """Lightweight checks that don't need semantic reading."""
    issues = []
    if spath is None:
        return ["synthesis file does not exist"]
    required = {
        "day", "title", "pairs_with", "length_tier", "length_target_words",
        "length_actual_words", "length_ratio_to_target", "karpathy_wiki_sources",
        "mind_first_reframe", "central_theme_thread", "tags",
    }
    missing = required - set(sfm.keys())
    if missing:
        issues.append(f"frontmatter missing keys: {sorted(missing)}")
    # Length within ±10% of tier (informational; ±25% is hard threshold)
    try:
        ratio = float(sfm.get("length_ratio_to_target", "0").strip())
        if abs(ratio - 1.0) > 0.25:
            issues.append(f"length way off target: ratio={ratio:.2f} (>±25%)")
        elif abs(ratio - 1.0) > 0.10:
            issues.append(f"length outside ±10%: ratio={ratio:.2f} (advisory)")
    except (ValueError, TypeError):
        issues.append("length_ratio_to_target unparseable")
    # Required body sections (parse layout-agnostically)
    text = spath.read_text()
    _, body = split_frontmatter(text)
    if "## Bridges" not in body:
        issues.append("missing '## Bridges' section")
    if "## Where this leaves us" not in body:
        issues.append("missing '## Where this leaves us' section")
    return issues


def cmd_report(args) -> int:
    pairs = find_pairs()
    review_list = []
    fresh_list = []
    for p in pairs:
        if args.day is not None and p["day"] != args.day:
            continue
        needs, reason = needs_review(p, args.staleness)
        entry = {
            "day": p["day"],
            "transcript": p["transcript_path"],
            "synthesis": p["synthesis_path"],
            "needs_review": needs,
            "reason": reason,
        }
        if needs:
            entry["fidelity"] = run_fidelity(p["day"])
            entry["synthesis_static_issues"] = synthesis_static_checks(
                Path(p["synthesis_path"]) if p["synthesis_path"] else None,
                p["synthesis_fm"],
            )
            review_list.append(entry)
        else:
            fresh_list.append(entry)
    review_list.sort(key=lambda x: x["day"])
    if args.max:
        review_list = review_list[: args.max]

    print(json.dumps({
        "vault": str(VAULT),
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "total_pairs": len(pairs),
        "needs_review": len(review_list),
        "fresh": len(fresh_list),
        "review_list": review_list,
    }, ensure_ascii=False, indent=2))
    return 0


def update_frontmatter(path: Path, **updates) -> None:
    """Update YAML frontmatter, preserving its position (top or bottom)."""
    text = path.read_text()
    s = text.lstrip()
    is_top = s.startswith("---\n") or s.startswith("---\r\n")
    fm_text, body = split_frontmatter(text)
    if not fm_text:
        return
    fm_lines = fm_text.strip().splitlines()
    new_fm = []
    seen = set()
    for line in fm_lines:
        if ":" in line and not line.strip().startswith("#"):
            k = line.split(":", 1)[0].strip()
            if k in updates:
                new_fm.append(f"{k}: {updates[k]}")
                seen.add(k)
                continue
        new_fm.append(line)
    for k, v in updates.items():
        if k not in seen:
            new_fm.append(f"{k}: {v}")
    new_fm_text = "\n".join(new_fm)
    if is_top:
        new_text = "---\n" + new_fm_text + "\n---" + body
    else:
        # Bottom layout: body, blank line, ---, blank line, fm
        new_text = body.rstrip() + "\n\n---\n\n" + new_fm_text + "\n"
    path.write_text(new_text)


def append_log(day: int, transcript_outcome: str, synthesis_outcome: str, note: str) -> None:
    QC_LOG.parent.mkdir(parents=True, exist_ok=True)
    if not QC_LOG.exists():
        QC_LOG.write_text("# QC log\n\nOne row per QC sweep pair-review. Newest at the bottom.\n\n| timestamp | day | transcript | synthesis | note |\n|---|---:|---|---|---|\n")
    ts = dt.datetime.now().isoformat(timespec="seconds")
    with QC_LOG.open("a") as f:
        f.write(f"| {ts} | {day} | {transcript_outcome} | {synthesis_outcome} | {note} |\n")


def cmd_mark(args) -> int:
    pairs = find_pairs()
    p = next((x for x in pairs if x["day"] == args.day), None)
    if not p:
        print(f"ERROR: no pair found for day {args.day}", file=sys.stderr)
        return 1
    ts = dt.datetime.now().isoformat(timespec="seconds")
    transcript_outcome = "pass" if args.transcript_pass else ("rewrote" if args.transcript_rewrote else "—")
    synthesis_outcome = "pass" if args.synthesis_pass else ("rewrote" if args.synthesis_rewrote else "—")
    if p["transcript_path"] and (args.transcript_pass or args.transcript_rewrote):
        update_frontmatter(Path(p["transcript_path"]),
                           last_qc_at=f'"{ts}"',
                           last_qc_outcome=f'"{transcript_outcome}"')
    if p["synthesis_path"] and (args.synthesis_pass or args.synthesis_rewrote):
        update_frontmatter(Path(p["synthesis_path"]),
                           last_qc_at=f'"{ts}"',
                           last_qc_outcome=f'"{synthesis_outcome}"')
    append_log(args.day, transcript_outcome, synthesis_outcome, args.note or "")
    print(json.dumps({"day": args.day, "transcript": transcript_outcome, "synthesis": synthesis_outcome, "logged_at": ts}))
    return 0


def main() -> int:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=False)

    rep = sub.add_parser("report", help="Default. Emit JSON of pairs needing review.")
    rep.add_argument("--max", type=int, default=6, help="Cap on pairs to report (oldest first)")
    rep.add_argument("--day", type=int, help="Restrict to one day")
    rep.add_argument("--staleness", type=int, default=7, help="Re-QC pairs whose last_qc_at is older than N days")

    mk = sub.add_parser("mark", help="Mark a pair after the agent has reviewed it.")
    mk.add_argument("day", type=int)
    mk.add_argument("--transcript-pass", action="store_true")
    mk.add_argument("--transcript-rewrote", action="store_true")
    mk.add_argument("--synthesis-pass", action="store_true")
    mk.add_argument("--synthesis-rewrote", action="store_true")
    mk.add_argument("--note", default="")

    args = p.parse_args()
    # Default subcommand
    if not args.cmd:
        # Re-parse with `report` defaults
        args = p.parse_args(["report"] + sys.argv[1:])
    if args.cmd == "report":
        return cmd_report(args)
    if args.cmd == "mark":
        return cmd_mark(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
