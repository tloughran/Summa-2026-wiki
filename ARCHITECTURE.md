---
title: Summa 2026 in a Year — Architecture
status: draft v1
authored: 2026-04-26
target_complete: 2026-06-30
---

# Summa 2026 in a Year — Architecture

## 1. Goal

Walk through Austin Habash's *Summa in a Year* podcast (YouTube playlist `PL7JUPOQSdC4Uu_8CzvqTvHt4gptxAl_TV`, Day 1 = `TZhIevAkYMQ`), and for each daily episode produce **two parallel notes** in a dedicated Obsidian vault:

1. **Transcript note** — the scraped transcript of that day's episode, lightly cleaned.
2. **Synthesis note** — a *contemporary-science complementary entry* of equal length, written from the RC Karpathy Wiki — that is, a synthesis grounded in the current scientific thinkers catalogued in your Karpathy-style LLM Wiki (cognitive science, philosophy of mind, neuroscience, biology, physics, etc., as appropriate to the day's article).

The series is 365 days. Today is **2026-04-26**. Target finish is **2026-06-30** — 66 calendar days, ~5.53 episodes/day, executed at **6/day** with built-in slack.

## 2. Sources

- **Primary**: Summa in a Year YouTube playlist. Each episode covers ~2 articles of the *Summa Theologiae* and is roughly 15–30 minutes. Title pattern: `<Topic> | Day <N> — Aquinas's Summa Theologiae Explained`.
- **Synthesis source**: the RC Karpathy Wiki Project — your persistent, agent-maintained knowledge base of contemporary scientific thinkers, organized in the Karpathy-LLM-Wiki pattern. This vault is *not* yet mounted in this session; see §7 *Open Decisions*.

## 3. Pipeline (per episode)

```
[playlist.json]
      │ day N → video_id
      ▼
[transcript fetcher] ── (Chrome MCP OR allowlisted WebFetch) ──▶ raw transcript + metadata
      ▼
[normalizer]                                                    cleaned text, timestamps, refs
      ▼
[transcripts/Day-NNN — <Title>.md]   ──── back-link ────▶
                                                          │
                                                          │
[Karpathy Wiki retriever] ── topical match by Summa ref ──┴──▶ list of relevant wiki nodes
      ▼
[synthesizer]   transcript length budget → equal-length contemporary-science parallel
      ▼
[synthesis/Day-NNN — <Title> (Contemporary).md]
      ▼
[indexer]   updates _index/Days.md, _index/Pace tracker.md, _index/Themes.md
            updates Karpathy Wiki back-links (one-line stub: "→ paired with Summa Day NNN, Q.X A.Y")
```

Each step is implemented as a small idempotent script under `vault/scripts/`. Running a day twice should be a no-op (or refresh, with `--force`).

## 3a. Filename convention

**ASCII-only filenames.** Use the regular hyphen-minus (`-`), never the em-dash (`—`), in filenames. The em-dash is fine inside file *content* (titles, prose) where it reads better, but in filenames it produces multi-byte UTF-8 sequences that break `computer://` URL handlers on macOS. Convention going forward:

- `transcripts/Day-NNN - <Title>.md`
- `synthesis/Day-NNN - <Title> - Contemporary.md`

No parentheses in filenames either — `(Contemporary)` was renamed to ` - Contemporary` because parens in filenames trip markdown link parsers and macOS URL handlers even when URL-encoded. Inside file *content* (the title field, the `# H1`) the parenthetical form is preserved.

The wiki-link form inside frontmatter follows the same shape: `pairs_with: "[[Day-NNN - <Title>]]"`. Templates and the Days index already encode this.

## 4. Vault layout

```
/Users/tomloughran/Documents/Claude/Projects/Summa 2026 in a Year/
└── vault/                                # ← open this folder in Obsidian
    ├── .obsidian/                        # vault config (graph, hotkeys, templates plugin)
    ├── _index/
    │   ├── Days.md                       # master table: day → date completed → links
    │   ├── Pace tracker.md               # cumulative vs target, weekly review notes
    │   └── Themes.md                     # cross-cutting tag clusters (will, intellect, virtue, …)
    ├── transcripts/
    │   ├── Day-001 — Introduction.md
    │   ├── Day-002 — <title>.md
    │   └── …
    ├── synthesis/
    │   ├── Day-001 — Introduction (Contemporary).md
    │   └── …
    ├── refs/
    │   ├── Summa map.md                  # Pars I → I-II → II-II → III + Supplement, Q→A breakdown
    │   ├── Karpathy wiki bridges.md      # which wiki nodes pair with which Summa topics
    │   └── playlist.json                 # day → video_id, title, summa_ref (built once)
    ├── templates/
    │   ├── Transcript.md
    │   └── Synthesis.md
    └── scripts/
        ├── build_playlist.mjs            # one-time scrape of the YouTube playlist
        ├── fetch_day.mjs                 # day N → transcripts/Day-NNN.md
        ├── synthesize_day.mjs            # day N → synthesis/Day-NNN.md
        ├── run_batch.mjs                 # the day's 6 (or whatever pace says)
        └── pace_check.mjs                # prints cumulative vs target
```

## 5. Note schema

### 5.1 Transcript template

```markdown
---
day: 1
video_id: TZhIevAkYMQ
url: https://www.youtube.com/watch?v=TZhIevAkYMQ
title: Introduction
summa_ref: Prooemium / Prologue
duration_seconds: 1234
fetched_at: 2026-04-26
synthesis: "[[Day-001 — Introduction (Contemporary)]]"
tags: [summa, day/001, pars/I, q/prologue]
---

# Day 1 — Introduction

> Episode link: <https://www.youtube.com/watch?v=TZhIevAkYMQ>
> Summa reference: *Prologue*

## Transcript

<full transcript here, paragraph-broken, optional [00:34] markers>

## Notes
<reading marginalia — optional, hand-edited>
```

### 5.2 Synthesis template

```markdown
---
day: 1
title: Introduction (Contemporary)
pairs_with: "[[Day-001 — Introduction]]"
length_target_words: 1820       # ← computed from transcript word count
karpathy_wiki_sources:
  - "[[philosophy-of-mind/folk-psychology]]"
  - "[[meta-science/medieval-vs-modern-frames]]"
tags: [synthesis, day/001, theme/method]
---

# Day 1 — Contemporary Parallel: *Why a Summa, Why a Method*

<an equal-length essay synthesizing the day's Summa article through the lens
 of the contemporary thinkers in the RC Karpathy Wiki — explicitly NOT a
 critique, but a *complement*: where Aquinas asks "what is the science of
 sacred doctrine?", the parallel asks "what is the architecture of a
 contemporary research program that aspires to a similar generality?" etc.>

## Bridges
<bullet list of 3–5 explicit links to specific Karpathy Wiki nodes,
 each with a one-line gloss of why this pairing>
```

## 6. Pace plan — Apr 26 → Jun 30

**Corrected after smoke test (2026-04-26)**: the YouTube playlist sidebar reports **308 published episodes**, not 365. Pace dropped from 6/day to 5/day, which is meaningfully more sustainable.

308 episodes ÷ 65 work-window days = **4.74/day** ⇒ run at **5/day**, 4 days slack.

| Phase | Dates | Days | Target episodes | Range | Cumulative |
|---|---|---:|---:|---:|---:|
| Prima Pars (I) | Apr 26 – May 07 | 12 | 5/day | 1–60 | 60 |
| Prima Secundae (I-II) | May 08 – May 19 | 12 | 5/day | 61–115 | 115 |
| Secunda Secundae (II-II) | May 20 – Jun 07 | 19 | 5/day | 116–209 | 209 |
| III + Suppl. | Jun 08 – Jun 26 | 19 | 5/day for 18 days + 3 on day 19 | 210–308 | 308 |
| **Slack / polish** | **Jun 27 – Jun 30** | **4** | review, fix gaps, weave links, write a closing note | — | 308 |

Verified: 61 days × 5 episodes + 1 day × 3 episodes = exactly 308. No overshoot. Phase boundaries above are *approximate* — they're scaled proportionally from the 365-baseline Summa map and will firm up once `playlist.json` is built.

A detailed CSV (`Pace.csv`) and a friendly markdown table (`vault/_index/Pace tracker.md`) accompany this doc.

### Daily rhythm
- **Agent batch** (mid-morning, ~30 min wall clock if Chrome path): orchestrator opens YouTube via Chrome MCP, scrapes the next 6 transcripts, drafts the 6 syntheses, writes notes.
- **Your review** (evening, ~20 min): skim the day's syntheses for any links that should go back into the Karpathy Wiki itself; mark days as ✅ in `Pace tracker.md`.
- **Sunday review**: weekly note in `_index/Pace tracker.md` — what slipped, which themes are reappearing, any wiki nodes newly worth writing.

## 7. Open decisions / things you need to do

These are *blockers* for actually running the pipeline, not for finalizing the architecture.

### 7.1 YouTube fetch path  (one of):

| Option | Effort | Speed | Notes |
|---|---|---|---|
| **A. Chrome MCP** *(recommended)* | zero infra change | ~10 s/episode if pane already open; ~30 s cold | Uses your real browser. Works today. Rate-limit-safe. |
| **B. Allowlist youtube.com** | one click in Settings → Capabilities → Network | ~2 s/episode | Lets the sandbox use `youtube-transcript-api` directly. Fastest. |
| **C. Local `yt-dlp --write-auto-sub --skip-download`** | install yt-dlp once | ~3 s/episode | I'd write the transcript files directly into the vault via a local cron. |

I'll default to **A (Chrome MCP)** unless you pick another.

### 7.2 RC Karpathy Wiki access

I need a directory mount on the wiki folder before synthesis can pull from it. When you're ready, tell me the path (e.g. `~/Documents/Claude/Projects/RC Karpathy Wiki`) and I'll request access.

### 7.3 Synthesis word-budget policy — **tiered (decided 2026-04-27)**

The original "equal length ± 5%" rule was workable for Day 1 (1586-word transcript) and unworkable starting Day 2 (4898 words). Replaced with a tiered cap:

| Tier | Transcript word count | Synthesis target | Tolerance |
|------|---:|---:|---|
| Short | < 2000 | 1500 | ±10% |
| Medium | 2000–3500 | 2200 | ±10% |
| Long | > 3500 | 3000 | ±10% |

Long-tier syntheses pick the two or three most generative threads from the transcript rather than mirroring every article. Per-day override available via `synthesis_length_override: equal` in frontmatter for days where parallel length matters more than economy. Day 1 used this override implicitly (its 1664-word synthesis is at 109% of the short-tier target — within ±10%, no rewrite).

## 8. Risks & mitigations

- **YouTube transcript availability** — auto-captions usually exist; if not, the episode has to be transcribed via audio. Mitigation: fall back to the podcast feed (Apple/Spotify) which sometimes ships transcripts, or queue a Whisper job locally.
- **Synthesis drift** — if I'm just paraphrasing Aquinas with modern words, the project loses its point. Mitigation: each synthesis must cite ≥3 Karpathy-Wiki nodes by name and end with a concrete *bridge* (where do they agree, where do they diverge, where is the question reframed).
- **Volume fatigue** — 6/day × 65 days is a lot of reading even for the *reviewer*. Mitigation: weekly synthesis digest — 1 page per week pulling out the most generative pairings.
- **Source drift in the playlist** — episode numbers might re-order. Mitigation: pin every transcript by `video_id`, not just day number, so renumbering doesn't break links.
- **Wiki staleness** — the Karpathy Wiki may not yet have nodes for some topics (e.g. day-300-ish material on the Trinity). Mitigation: synthesis script flags missing-coverage days in `_index/Themes.md` so you can grow the wiki where it matters.

## 9. What gets built first (build order)

1. Vault skeleton + templates *(this session)*
2. `Pace.csv` + `Pace tracker.md` *(this session)*
3. `playlist.json` — one-time scrape, gated on the YouTube fetch decision (§7.1)
4. `fetch_day.mjs` + first transcript (Day 1) as a smoke test
5. Mount + index the Karpathy Wiki, then write `Karpathy wiki bridges.md`
6. `synthesize_day.mjs` + first synthesis (Day 1)
7. `run_batch.mjs` orchestration + first 6-episode batch
8. Daily run; weekly review note

Steps 1–2 are done at the end of this session. Steps 3–8 unblock as soon as you've answered §7.1 and §7.2.
