---
title: Summa 2026 — The System
status: live agenda
updated: 2026-05-02
governs: every day-N pair (transcript + commentary) plus the continuous QC sweep
read_first: true
---

# Summa 2026 — The System

This is the project constitution. Every agent or human working in this vault, on any day, executes the daily unit below, and the QC agent watches the whole vault to keep both halves of every pair true.

## What we are doing

For each of ~308 episodes of Austin Habash's *Summa in a Year* podcast, the vault produces **two paired notes**:

1. **A faithful transcript** of Habash's episode — every article he actually walks through, in the order he walks through it, with light typo cleanup but *no* added content for articles he skips.
2. **A commentary** — the *new Summa, rewritten from the worldview emerging in the 15-thinker wiki pages*. The commentary draws the contemporary frame from the C2A2 wiki (Levin, Friston, Hoffman, Hawkins, McGilchrist, Fredrickson, Stump, Carroll, Arkani-Hamed, Wolfram, Kastrup) plus the two ground-truth oracles (Wright on Scripture, Rohr on contemplation), with Tom Loughran's PRS-form scaffolding as the connective architecture. *Commentary* and *synthesis* are interchangeable in this document — the file system uses `synthesis/` and the `synthesis:` frontmatter field for backward compatibility, but the deliverable is a commentary in the technical sense Tom intends.

The two notes are equal in standing and link to each other. The transcript anchors what was actually said; the commentary is an exploratory reframe that takes mind / consciousness as the ontological primitive and asks what each Aquinas claim becomes under that reframe.

Behind both: a continuous **quality-control agent** that re-reads recent pairs, re-checks transcript fidelity against the raw ASR, and re-checks synthesis sense against the central theme and the metaphysical guardrail. If either is off, the QC agent rewrites it in place.

## The central theme — every synthesis carries this

**Conscious agents are individuated by the limitations of their perspective.** When all limitations are removed, the simple whole is seen and every limited perspective is contained in it. *Loving unity is the computational telos*; every agent works toward it from its own limited perspective and resources. We "work out our salvation in fear and trembling" — *salvation* (per Wright) = inclusion in the people united with God — aware of our limitations and our need for guidance from those who perceive more of the whole.

Every synthesis names how the day's Aquinas claim is preserved, reframed, or reworked under this claim. See `memory/summa_central_theme.md` for the long form.

## The daily unit

For each day N (matching `refs/playlist.json` `days[N]`), execute the six steps in order. No step is skipped. Each step has an exit condition; do not advance until met.

### Step 1 — Identify the episode

- Read `refs/playlist.json` for `days[N].id` (video_id) and `days[N].title`.
- Note: the playlist scrape currently covers Days 1–99. Beyond Day 99, extend the scrape first (lazy-load scroll on the YouTube playlist page).
- Identify the Summa reference (Pars + Q numbers, article counts) from the title and from the transcript's opening minute, cross-checked against `refs/Summa map.md` if present.

**Exit:** `video_id`, `title`, and `summa_ref` are known and recorded for the next step.

### Step 2 — Fetch the raw transcript

- As of 2026-05-01 the egress allowlist permits `youtube.com` directly from the bash sandbox. Use `youtube-transcript-api` (v1+ instance API: `YouTubeTranscriptApi().fetch(video_id)`).
- Fall back paths if the direct fetch ever stops working: (a) Chrome MCP via `tactiq.io`; (b) local `yt-dlp --write-auto-sub --skip-download` on the user's Mac; (c) starting a fresh Cowork session after re-confirming allowlist.
- Save the raw timestamped segments to `/tmp/dayNNN_segments.json` for fidelity-check use; do **not** ship the raw ASR as the deliverable.

**Exit:** raw segments exist on disk; segment count, duration_seconds, and raw_asr_word_count are computed.

### Step 3 — Faithfully render the transcript

Output: `transcripts/Day-NNN - <ASCII title>.md`. Filename uses ASCII hyphen-minus only (no em-dash, no parens — see `memory/summa_filename_convention.md`).

Frontmatter (mandatory keys):

```yaml
day: <int>
video_id: <string>
url: https://www.youtube.com/watch?v=<id>
title: <human title>
summa_ref: <Pars + Qs + article counts>
duration_seconds: <int>
word_count: <cleaned transcript word count, transcript section only, regex [A-Za-z'']+>
raw_asr_word_count: <int>
length_tier: short | medium | long       # set on the synthesis from word_count
segment_count: <int>
caption_kind: asr | manual
language: en
fetched_at: <YYYY-MM-DD>
fetch_path: <method used>
synthesis: "[[Day-NNN - <title> - Contemporary]]"
fidelity_checked: false                    # flips to true only when Step 4 passes
last_qc_at: null
last_qc_outcome: null
tags: [summa, day/NNN, pars/<I|I-II|II-II|III|Suppl>, q/<n>, theme/<slug>...]
```

Body shape (mandatory):

1. `# Day N — <title> (Q.X ... + Q.Y ...)` heading.
2. Three blockquote lines: episode URL, series locator (Day N of 308), Summa reference.
3. A **typo-cleanup blockquote** listing each ASR fix made (e.g. *Suma → Summa; aquinus → Aquinas; habish → Habash; Warner Heisenberg → Werner Heisenberg*). Required even when the list is short. This is the editor's audit trail.
4. `## Transcript` section. Inside it, **every article Habash actually walks through** appears as `**Article M — <title>**` with prose under it. Section headers `### Q.N — <title>` divide the questions. Timestamps `[HH:MM:SS]` appear at paragraph starts, roughly every 30–120 seconds.
5. **Articles Habash explicitly skips** are marked with a single header noting the skip and Habash's stated reason — never filled in with standard Aquinas content. Example: `**Articles 6–7 — Substance/accidents; whether God is altogether simple** ... [HH:MM:SS] For time, I'm going to jump those, because what we've said thus far is sufficient ...`.
6. Quotations Habash reads aloud (Scripture, the *Catechism*, Aquinas, named contemporary thinkers) are reproduced exactly. If the ASR garbled a quote, restore from the canonical source and note the restoration in the typo-cleanup blockquote.
7. `## Notes` section at the bottom. This is the editor's marginalia — questions, surprising moves, terms to look up, candidate bridges to C2A2 thinkers. Two to seven bullets, written in the editor's voice. The synthesis writer reads these next.

Writing rules:

- **No fabrication.** Every claim, example, analogy, and quote in the transcript must be traceable to a segment in the raw ASR. If it isn't there, it doesn't go in.
- **Light typo cleanup only.** Fix proper nouns, technical terms, and ASR mishearings; add punctuation and paragraph breaks; do not rewrite Habash's argument or smooth out his ordering.
- **Preserve Habash's ordering.** If he treats Q.4 a.2 before circling back to Q.3 a.8, the transcript follows him; do not silently reorder to match the *Summa*.
- **Capture the Trinity / "stay tuned" appendices.** Habash often closes a question with a Catechism quote, a meditation, or a forward reference. These belong in the transcript verbatim, not the synthesis.

**Exit:** the transcript file exists, frontmatter is complete, every article-block reflects what Habash actually said.

### Step 4 — Fidelity check (one pass, before moving on)

Run before drafting the synthesis. Implementation: a small script that takes the raw ASR JSON and the rendered transcript and produces a delta report.

Checks (all must pass):

- **Article coverage.** Every Summa article Habash references (by number or by topic) appears in the transcript. Every skipped article is marked as skipped, not omitted silently.
- **No introduced content.** Sample 5–10 substantive sentences from the rendered transcript and confirm the corresponding ASR span exists. Reject any sentence whose claim has no antecedent in the ASR.
- **Quotes verified.** Each block quote in the transcript matches its canonical source character-for-character (Scripture by translation cited, *Catechism* by paragraph, Aquinas by article, named scholars by published wording where retrievable).
- **Typo-cleanup audit trail.** Every fix listed in the cleanup blockquote corresponds to a real ASR token; no silent edits.
- **Length sanity.** Cleaned `word_count` is within ±25% of `raw_asr_word_count`. Larger gaps mean the editor either dropped material or padded it; both require investigation.

If a check fails, **the transcript is rewritten before the synthesis is touched.** When all checks pass, set `fidelity_checked: true` in the frontmatter; only then proceed to Step 5.

**Exit:** `fidelity_checked: true` is durable on disk.

### Step 5 — Write the mind-first commentary

Output: `synthesis/Day-NNN - <title> - Contemporary.md`. (The folder name retains `synthesis/` for backward-compatible wikilinks; the deliverable is the *commentary* in the sense above.)

**File layout** (active convention as of 2026-05-02): the file *opens with the headlined title* (`# Day N — Contemporary Parallel: *<short title>*`). The body follows immediately, in prose. After the closing `## Where this leaves us` paragraph, a single horizontal-rule separator (`---`) acts as the *footnote line*, and the YAML metadata block sits **below** the separator as a footer. This is the inverse of standard Obsidian frontmatter placement; chosen so that the commentary opens to the reader's eye on the title and prose, with the metadata as a footnoted record below. Transcripts retain the conventional top-frontmatter layout. The QC parsers handle both layouts.

Length tier (per `memory/summa_synthesis_length_policy.md`):

| Tier   | Cleaned transcript words | Synthesis target | Tolerance |
|--------|---:|---:|---|
| Short  | < 2000  | 1500 | ±10% (1350–1650) |
| Medium | 2000–3500 | 2200 | ±10% (1980–2420) |
| Long   | > 3500  | 3000 | ±10% (2700–3300) |

Length is a guideline, not a hard cap. Substantive integrity (central theme present, difference from Aquinas explicit, evidence strength named) trumps the word count if the two conflict.

Retrieval pattern (per `refs/Karpathy wiki bridges.md`):

1. Look up the day's Summa locus in the bridges table; pull `wiki.md` for each named primary tradition.
2. Grep each tradition's `prs_triplets.md` for keywords from the Summa locus.
3. Read `wiki/master/cross_program_index.md` for `CROSS-NN` entries naming any of the priors.
4. Read `wiki/master/paradigm_flags.md` for relevant `FINDING-NNN`.
5. **Always also read** `wright/wiki.md` if Scripture is quoted, and `rohr/wiki.md` if contemplation, mystical knowledge, or cosmic-Christ themes are in play. Until those files exist, fall back to canonical works (Wright: *Resurrection of the Son of God*, *Surprised by Hope*, *Paul and the Faithfulness of God*, *Jesus and the Victory of God*; Rohr: *Universal Christ*, *Falling Upward*, *Immortal Diamond*).
6. Stump enters as Thomistic interlocutor *receiving* the metaphysical reframe — never as the metaphysical authority. Her primary territory is virtue, suffering, faith-as-knowledge, atonement, Thomism-as-tradition.

The mind-first frame (the metaphysical guardrail, per `memory/summa_metaphysical_guardrail.md`):

- **Mind / consciousness is the ontological primitive** (Kastrup); matter is what experience looks like from the outside.
- **Perceived spacetime is a species-specific user interface** (Hoffman); the underlying reality is networks of conscious agents.
- **Form is empirically real and scales** — bioelectric pattern as literal causal substrate (Levin); agency exists at every scale.
- **Active inference / FEP** gives the formal dynamics of agents-with-goals under limited resources (Friston).
- These four converge with sympathetic readings of McGilchrist (hemispheric cognition), Hawkins (HTM), Fredrickson (positivity resonance), Carroll (poetic naturalism, the foil), Arkani-Hamed (post-spacetime physics), Wolfram (ruliad).

What every synthesis must do:

- **State the mind-first reframe.** What does the day's Aquinas claim become when mind is the ontological primitive? Be explicit.
- **Mark the difference from Aquinas.** Where does the medieval response survive intact under the reframe, where is it preserved-but-relocated, and where is it superseded?
- **Use the PRS form.** Name the **Problem** the Aquinas article addresses; name the **Resource(s)** the C2A2 thinkers contribute; offer the proposed **Solution**. The PRS form is Tom Loughran's; cite him when first introduced and once thereafter only when relevant.
- **Cite by tradition + PRS-id** — e.g. "PRS-04 in the Stump-tradition wiki", "Levin's morphogenetic-teleology PRS chain", "FLAG-005 (Stump × Levin)". PRS triplets in `wiki/traditions/<thinker>/prs_triplets.md` are Tom's PRS-form re-descriptions, not the thinker's self-description; phrase accordingly.
- **Name evidence strength honestly.** Speculative where speculative, empirical where empirical, theological where theological. Don't smuggle confidence levels.
- **Theological ground truth = Wright (Scripture) + Rohr (spirituality).** Where the medieval *Summa* leans on Leo XIII / Pius X / John Paul II, the contemporary parallel leans on Wright + Rohr + the C2A2 scientific convergence.
- **Bridges section.** 3–6 bullets, each pointing to a specific wiki node (file path + PRS-id or FLAG-id where possible).
- **Closing "Where this leaves us" paragraph.** One paragraph naming where the medieval frame and the contemporary frame agree, where they diverge, where the Aquinas question has been *reframed* rather than answered, and what the next day's pair must carry forward.

Synthesis frontmatter (mandatory):

```yaml
day: <int>
title: "<title> (Contemporary)"
pairs_with: "[[Day-NNN - <title>]]"
length_tier: short | medium | long
length_target_words: 1500 | 2200 | 3000
length_actual_words: <int>
length_ratio_to_target: <float>
karpathy_wiki_sources:
  - "<file path or canonical-work pointer> (PRS-NN, CROSS-NN, FLAG-NN as applicable)"
  - ...
mind_first_reframe: "<one sentence — the day's reframe stated in plain language>"
central_theme_thread: "<one sentence — how perspective-limitation / loving-unity threads this article>"
last_qc_at: null
last_qc_outcome: null
tags: [synthesis, day/NNN, theme/<slug>...]
```

**Exit:** synthesis file exists, length within ±10% of tier target, all required sections present, frontmatter complete.

### Step 6 — Update indices

- Append a row to `_index/Days.md` (Day, Date completed, Summa ref, Transcript link, Synthesis link, ✓).
- Tick the day in `_index/Pace.csv` if the row corresponds to today.
- Update `_index/Pace tracker.md` with the latest cumulative count.

**Exit:** indices reflect the new pair.

## The QC agent — the continuous quality-control sweep

The QC agent is a separate process, scheduled to run multiple times a day (suggested cadence: every 4 hours). It is not part of the daily unit; it watches the whole vault.

### What it does each run

1. **Scan recent pairs.** Pick the pairs whose `last_qc_at` is null, oldest, or whose timestamps are older than 7 days. Cap at 6 pairs per run to keep latency tolerable.
2. **Two-frame review on each pair.**
   - **Transcript fidelity frame.** Re-fetch the ASR (or read the cached `/tmp/dayNNN_segments.json` if recent). Run the Step-4 checks. If any fail, rewrite the transcript section. Update `fidelity_checked` and `last_qc_at`.
   - **Synthesis sense frame.** Read the synthesis against `memory/summa_central_theme.md`, `memory/summa_metaphysical_guardrail.md`, `memory/summa_synthesis_length_policy.md`, `refs/Karpathy wiki bridges.md`. Check for:
     - Mind-first reframe present and explicit
     - Difference from Aquinas explicit
     - PRS form used; tradition + PRS-id citations correct
     - Evidence strength named for each substantive claim
     - Wright/Rohr cited where the topical priors call for them
     - Stump not occupying a metaphysical lead role she shouldn't
     - Bridges concrete (real file paths or canonical works, with IDs where present)
     - Closing paragraph names what carries forward
     - Length within ±10% of tier target
3. **Rewrite as needed.** If a transcript fails fidelity, rewrite the transcript. If a synthesis fails sense, rewrite the synthesis (or just the offending section). Both files have stable frontmatter; the agent edits in place. **The agent never edits a file's `day`, `video_id`, `pairs_with`, or its filename** — those are immutable.
4. **Log the run.** Append one line per pair reviewed to `_index/QC log.md`:
   `| YYYY-MM-DD HH:MM | Day NNN | transcript: pass/rewrite | synthesis: pass/rewrite | <one-line note> |`
5. **Set `last_qc_at` and `last_qc_outcome`** on both files.

### When the QC agent must escalate, not rewrite

- ASR refetch fails (YouTube takedown, allowlist regression). Flag in the QC log; do not rewrite.
- Habash references a tradition the C2A2 wiki doesn't yet cover. Flag for a wiki-node addition; do not invent one.
- Synthesis disagrees with the central-theme memory in a way that looks deliberate (e.g., the synthesis explicitly argues *against* mind-monism for a given article). The agent flags rather than rewrites — Tom decides whether the synthesis is making a deliberate dissent or has drifted.
- Length is outside ±25% of tier target — this means the pair was probably misclassified (short vs medium vs long); flag rather than silently rewrite.

### The QC agent's own discipline

- It reads `Summa.md` (this file) at the start of every run.
- It reads the relevant memory files (central theme, guardrail, length policy, oracles, filename convention) at the start of every run.
- It does not change `Summa.md`, the memory files, the bridges file, or the pace files. Those are governed by Tom directly.
- When uncertain, the QC agent flags rather than rewrites.

## State, naming, paths

- **Vault root:** `/Users/tomloughran/Documents/Claude/Projects/Summa 2026 in a Year/vault/`.
- **Transcripts:** `transcripts/Day-NNN - <title>.md` (ASCII hyphen-minus, no em-dash, no parens).
- **Syntheses:** `synthesis/Day-NNN - <title> - Contemporary.md`.
- **Indices:** `_index/Days.md`, `_index/Pace.csv`, `_index/Pace tracker.md`, `_index/Verification log.md`, `_index/QC log.md` (created by first QC run if absent).
- **Refs:** `refs/playlist.json`, `refs/Summa map.md`, `refs/Karpathy wiki bridges.md`.
- **Templates:** `templates/Transcript.md`, `templates/Synthesis.md`.
- **Scripts (to live in `scripts/`):**
  - `fetch_transcript.py <video_id>` → writes `/tmp/dayNNN_segments.json` and prints stats.
  - `fidelity_check.py <day>` → reads the rendered transcript and the cached ASR; produces a delta report.
  - `qc_sweep.py [--max 6]` → the QC agent's main entry point.
- **C2A2 wiki:** `/Users/tomloughran/Documents/Claude/Projects/RC Karpathy Wiki Project/wiki/` — read-only from this vault's POV.

## Important environment facts (verified 2026-05-01)

- **File tools (Read/Write/Edit) write the vault correctly.** The bash sandbox mount is read-only and stale; **use the file tools for every vault write**, and only use bash to read raw ASR, run scripts, or compute stats.
- **Egress allowlist now permits `youtube.com` and `tactiq.io`** directly from bash. `youtube-transcript-api` works; install with `pip install --break-system-packages youtube-transcript-api`. Use the v1+ instance API (`api = YouTubeTranscriptApi(); api.fetch(video_id)`), not the deprecated `get_transcript` classmethod.
- **Delete permission for the vault folder is granted** — `rm` works for cleanup. Do not abuse it; transcript and synthesis files are never deleted, only edited in place.
- **Chrome MCP is currently disconnected** but is no longer required. Keep it as a documented fallback.

## Failure modes — what to do when

- **Habash skips an article.** Mark it skipped in the transcript; do not fabricate. The synthesis can still treat the skipped article if the C2A2 frame has something to say, but it must mark the skip.
- **A C2A2 tradition has no obvious bridge to the day's article.** Acceptable. Don't force a bridge. The synthesis cites only the traditions that actually generate productive contact.
- **The synthesis runs short.** Better short and substantive than padded. Length policy is a guideline.
- **The synthesis runs long.** Trim to the two or three most generative threads. Long-tier syntheses are not obligated to mirror every article; they pick.
- **ASR has an unrecoverable gap.** Mark the gap in the transcript with `[transcript gap, HH:MM:SS – HH:MM:SS]`. Do not interpolate from memory of what Habash usually says.
- **You can't tell whether to lead with Levin or Hoffman or Kastrup.** Default to whichever the bridges table names first for that locus. If still tied, lead with Kastrup for "what is fundamental" questions, Hoffman for "what is appearance vs. reality," Levin for "what is form / what is agency."
- **The day's Summa locus is metaphysics-light (e.g., a moral-theology question).** The metaphysical guardrail relaxes; lead with Stump, Fredrickson, McGilchrist, Wright, or Rohr per the bridges table. The mind-first frame still threads the synthesis but does not need to lead.

## Exit criteria for day N

The day is **done** when:

- Transcript file exists with `fidelity_checked: true`.
- Synthesis file exists with length within ±10% of its tier target and all required sections present.
- `_index/Days.md` has the new row.
- `_index/Pace.csv` is ticked if the row is for today.
- The QC agent's next sweep can find both files.

The day is **fully verified** when:

- A QC sweep has reviewed both files at least once and recorded the result in `_index/QC log.md`.
- `last_qc_outcome: pass` is durable on both files.

Until both bullet sets above are true, the day is in flight. The agent that next picks up the project resumes from the most recent in-flight day, not from the latest finished one.

## Authority

This file is the project's working agreement. Where this file conflicts with a memory file, **the memory file wins** for content (central theme, guardrail, length policy, oracles, filename convention) and **this file wins** for process (the six steps, the fidelity check, the QC agent, exit criteria). Tom owns both layers.
