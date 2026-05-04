---
title: Karpathy Wiki — Bridges (C2A2)
updated: 2026-04-26
status: live (RC Karpathy Wiki Project mounted)
wiki_root: /Users/tomloughran/Documents/Claude/Projects/RC Karpathy Wiki Project
---

# Karpathy Wiki — Bridges (C2A2)

The mounted wiki is the **C2A2 tradition-accelerator network** — research-program "traditions," each with a `wiki.md` (program overview + active questions + solved questions + PRS triplets table) and a `prs_triplets.md` (full Problem-Resource-Solution records). A master integration layer at `wiki/master/` holds `cross_program_index.md`, `C2A2_master_wiki.md`, `C2A2_prs_triplets.md`, `paradigm_flags.md`, and `incoming_dispatches.md`.

## Tradition roster

**Currently in the wiki (11):** `stump`, `levin`, `friston`, `hoffman`, `hawkins`, `mcgilchrist`, `fredrickson`, `carroll`, `arkanihamed`, `wolfram`, `kastrup`.

**Planned additions (2 — user is adding these):**
- **`wright`** — N.T. Wright, *scripture scholar ground truth*. Authoritative on the Pauline corpus, the historical Jesus, the resurrection, and second-temple Judaism. Used wherever the *Summa* leans on Scripture (i.e., everywhere, but especially Tertia Pars on Christ, the Supplement on last things, and II-II on the theological virtues).
- **`rohr`** — Richard Rohr, *The Universal Christ*, *spirituality ground truth*. Cosmic-Christ frame, Franciscan contemplative tradition, non-dual consciousness. Used wherever the *Summa* engages contemplation, mystical knowledge, sacramental presence, and cosmic-scope Christology.

The synthesizer should treat `wright` and `rohr` as first-class traditions as soon as their `wiki/traditions/wright/wiki.md` and `wiki/traditions/rohr/wiki.md` files exist; the bridges table below already places them by Summa locus.

## Important metaphysical guardrail

**For metaphysical questions, follow `levin`, `hoffman`, and `kastrup` — not `stump`.**

Stump is brilliant on virtue, suffering, faith-as-knowledge-of-persons, charity-as-second-person-knowing, and Thomism-as-living-tradition, but **she has not yet made the transition to a mind-everywhere monist metaphysics**. The C2A2 metaphysical stance the synthesizer should default to is the convergence of:

- **Levin** — form is real; teleology is empirically tractable; agency scales from cells to societies (collective cognition, bioelectric morphogenesis).
- **Hoffman** — perceived spacetime is a species-specific interface, not the underlying reality; consciousness is fundamental (interface theory, conscious-agent networks).
- **Kastrup** — mind is the ontological primitive; matter is what experience looks like from the outside (analytic idealism).

These three converge on a **monist, mind-everywhere ontology** that *reframes* the medieval Aquinas–Aristotle hylomorphic framework rather than mapping cleanly onto it. When the *Summa* asks "what is the soul / what is form / how is God being-itself," Levin/Hoffman/Kastrup are the contemporary frame; Stump enters as a Thomistic interlocutor *receiving* that reframe rather than authorizing it.

**Practical rule**: any synthesis that touches metaphysics (existence of God, simplicity, divine attributes, the soul's substance, hylomorphism, providence, creation) cites at least one of `levin`/`hoffman`/`kastrup` as primary. Stump may appear as the Thomistic-tradition counterpoint but does not own these loci.

## Retrieval pattern for each synthesis

For day N's Summa article, the synthesizer reads, in order:

1. **Topical priors** from the table below — pull `wiki.md` for each named tradition and grep `prs_triplets.md` for keywords from the Summa locus.
2. **Scripture & spirituality oracles** — for any Summa article that quotes Scripture, also read `wright/wiki.md`. For any article on contemplation, mystical knowledge, or the "cosmic" scope of grace/Christ, also read `rohr/wiki.md`.
3. **Cross-program index** — `wiki/master/cross_program_index.md` for any `CROSS-NN` entries that name two of the priors (these are the highest-yield pairings).
4. **Paradigm flags** — `wiki/master/paradigm_flags.md` for any `FINDING-NNN` that touches the same theme.
5. **Stump as Thomistic interlocutor** — read `stump/wiki.md` whenever the topic is virtue, suffering, faith-as-knowledge, charity, atonement, or Thomism-as-tradition. Skip Stump as primary on metaphysical loci; cite her only as a Thomistic counterpoint to the Levin/Hoffman/Kastrup frame.

The synthesis cites by tradition name + PRS-id (e.g., "Levin PRS-04 — morphogenetic teleology"; "Wright on the new-creation reading of Romans 8").

## Topical priors

| Summa locus | Primary traditions | Why this pairing |
|---|---|---|
| **I, Q.1** — sacred doctrine as science | `wright`, `stump`, `master/C2A2_master_wiki` | Wright on what makes a body of scriptural inquiry one science; Stump on MacIntyre's tradition criterion; C2A2 itself as a contemporary multi-tradition unification attempt. |
| **I, Q.2–3** — God's existence, simplicity, divine attributes | `kastrup`, `hoffman`, `arkanihamed`, `carroll` | **Metaphysical core**: Kastrup's mind-as-primitive; Hoffman's "what is fundamental beneath the interface"; Arkani-Hamed on what physics treats as fundamental; Carroll's poetic naturalism as the foil. |
| **I, Q.4–11** — perfection, goodness, infinity, immutability | `kastrup`, `levin`, `arkanihamed` | *Actus purus* meets analytic idealism; Levin on infinite-scope agency; mathematical infinity. |
| **I, Q.12–13** — knowing & naming God | `hoffman`, `kastrup`, `rohr` | Interface theory and analogical predication share the move "the appearance is not the underlying reality"; Rohr on contemplative/apophatic knowing. |
| **I, Q.14–26** — God's knowledge, will, life, providence | `friston`, `wolfram`, `kastrup` | Active inference as a model of agency/knowledge; Wolfram's ruliad; Kastrup's mind-at-large. |
| **I, Q.27–43** — Trinity | `rohr`, `wright`, `kastrup` | Rohr's relational/Trinitarian cosmology (*The Universal Christ*); Wright on second-temple roots of NT Trinitarian language; Kastrup on dissociation as a relational structure within mind-at-large. |
| **I, Q.44–49** — creation, contingency, evil | `levin`, `carroll`, `stump` | Levin on emergence of form (metaphysical primary); Carroll on the arrow of time; Stump's *Wandering in Darkness* on suffering (counterpoint, not metaphysical authority). |
| **I, Q.50–64** — angels (separate substances) | `kastrup`, `wolfram`, `hoffman` | The least empirically tractable section; idealist mind-at-large, Wolfram's pure-information substrates, Hoffman's conscious-agent networks. |
| **I, Q.65–74** — six days, creation of the corporeal | `levin`, `carroll`, `wright` | Morphogenetic teleology; emergence; Wright on Genesis as temple-cosmology. |
| **I, Q.75–76** — soul, hylomorphism | `levin`, `hoffman`, `kastrup` | **Metaphysical keystone**: form-as-bioelectric-pattern (Levin), perceiver-as-interface (Hoffman), mind-as-primitive (Kastrup). Stump enters here only as Thomistic interlocutor — she has not made the monist move. |
| **I, Q.77–83** — powers of the soul: intellect & will | `friston`, `hawkins`, `mcgilchrist` | Active inference; HTM concept formation; left/right hemispheric modes of attention. |
| **I, Q.84–89** — how the soul knows | `hoffman`, `hawkins`, `friston` | Phantasms ↔ predictive coding; agent intellect ↔ generative models; interface theory on the senses. |
| **I, Q.90–102** — production of man, original justice | `levin`, `fredrickson`, `wright` | Origins of form; flourishing as the prelapsarian baseline; Wright on Genesis-Adam typology. |
| **I, Q.103–119** — divine government, providence | `wolfram`, `friston`, `levin` | Computational substrate; top-down active inference; agency-at-scale. |
| **I-II, Q.1–5** — last end, beatitude | `fredrickson`, `rohr`, `stump` | Positivity resonance and *beatitudo*; Rohr on union as everything-belonging; Stump's union-as-highest-good. |
| **I-II, Q.6–21** — human acts, voluntariness | `friston`, `mcgilchrist` | Action under uncertainty; left/right modes in voluntary movement. |
| **I-II, Q.22–48** — passions | `fredrickson`, `friston` | Broaden-and-build; appraisal as inference. |
| **I-II, Q.49–70** — habits & virtues | `stump`, `fredrickson`, `mcgilchrist` | **Stump primary**: virtue-as-habituation is her territory. Fredrickson on positivity; McGilchrist on hemispheric balance as character. |
| **I-II, Q.71–89** — vices and sin | `stump`, `mcgilchrist`, `fredrickson` | Stump's *Wandering in Darkness* on willed evil; McGilchrist on pathology of attention; negativity bias. |
| **I-II, Q.90–108** — law (eternal, natural, human, divine) | `wright`, `levin`, `wolfram`, `stump` | Wright on Torah-as-divine-law and the Pauline new-law reading; Levin on natural-law-as-bioethology; Wolfram on computational lawfulness; Stump on tradition-bound rationality. |
| **I-II, Q.109–114** — grace | `stump`, `rohr`, `fredrickson` | Stump on grace as enabler of second-first-language fluency; Rohr on grace as cosmic ground; positivity as grace's biological echo. |
| **II-II, Q.1–46** — faith, hope, charity | `stump`, `wright`, `rohr`, `fredrickson` | **Stump primary on faith-as-knowledge-of-persons.** Wright on the Pauline shape of pistis; Rohr on charity as cosmic belonging; Fredrickson positivity resonance ≈ charity. |
| **II-II, Q.47–56** — prudence | `friston`, `mcgilchrist`, `stump` | Practical wisdom as bounded-rational planning; phronesis as right-hemisphere integration; Stump on prudence-in-tradition. |
| **II-II, Q.57–122** — justice | `levin`, `carroll`, `stump`, `wright` | Justice across diverse intelligences; metaethics under naturalism; Stump on Thomistic justice; Wright on biblical justice (*mishpat / dikaiosynē*). |
| **II-II, Q.123–140** — fortitude | `fredrickson`, `mcgilchrist`, `stump` | Resilience research; hemispheric account of courage; Stump on fortitude-in-suffering. |
| **II-II, Q.141–170** — temperance | `fredrickson`, `friston` | Self-regulation; precision-weighting as temperance. |
| **II-II, Q.171–189** — charisms, contemplative life | `rohr`, `mcgilchrist`, `kastrup` | **Rohr primary**: contemplative tradition is his locus. McGilchrist's right-hemispheric receptivity; Kastrup's idealist contemplation. |
| **III, Q.1–59** — Christ | `wright`, `rohr`, `stump` | **Wright primary**: historical Jesus + resurrection scholarship is the contemporary ground truth. Rohr's *Universal Christ* as the cosmic-scope reframe. Stump on the atonement (love & union). |
| **III, Q.60–90** — sacraments | `rohr`, `levin`, `friston` | Rohr on sacramental presence and the cosmic Christ in matter; Levin on form-bearing matter (hylomorphism in ritual); Friston on ritual as collective active inference. |
| **Suppl.** — last things | `wright`, `carroll`, `kastrup`, `rohr` | **Wright primary**: *Surprised by Hope* / *The Resurrection of the Son of God* is the contemporary scriptural ground truth on resurrection and last things. Carroll on cosmology and time; Kastrup on persistence; Rohr on universal restoration. |

## Stump's role under the new guardrail

Stump remains keystone-class but with a narrower brief:

- **Primary for**: virtue (I-II Q.49–70), vices (I-II Q.71–89), faith-as-knowledge-of-persons (II-II Q.1–22), suffering (esp. II-II fortitude, III on the Passion), the atonement.
- **Counterpoint (not primary) for**: anything metaphysical (existence of God, simplicity, hylomorphism, providence). Cite her position, then triangulate against the Levin/Hoffman/Kastrup mind-everywhere convergence.
- **Skip entirely**: she should not be the lead voice on cosmology, sacraments, eschatology, or contemplation — Wright and Rohr cover those.

## Authorship — direction matters

The PRS triplet form (Problem/Resource/Solution) and the Synergistic Coil concept (one R bridging many P⇒S transitions) are **Tom Loughran's**, not any tradition's. The `wiki/traditions/<thinker>/prs_triplets.md` files are Tom's (and the network's) PRS-form *re-description* of that thinker's work, used to interlink it with the other traditions — they are not the thinker's own self-description in PRS form.

The lineage Tom names: **Kuhn** (solved problem as unit of progress) + **MacIntyre** (traditions as P/R/S narratives of shared goals) + **Levin** via **William James** (intelligence as problem-solving under limited resources, one R solving multiple Ps).

When citing, prefer phrasings that make this direction visible:

- ✅ "PRS-04 in the Stump-tradition wiki" / "Tom's PRS-form record of Stump's final-causality move" / "the C2A2 network names this in PRS form as PRS-04"
- ❌ "Stump's PRS-04" / "Her resource is the PRS triplet" / "Stump uses PRS to record her work"

Same convention for every tradition.

## Operational notes

- Wiki node read shape: each `wiki.md` has stable section headers (`## Research Program Overview`, `## Active Research Questions`, `## Solved / Advanced Questions`, `## PRS Triplets`). The synthesizer parses by header.
- PRS IDs are stable across wiki edits (PRS-01 in the Stump-tradition wiki always means the same problem); cite by ID, not paraphrase.
- `master/incoming_dispatches.md` accumulates dated tradition reports; when the synthesizer wants the *most recent* state of a tradition, read the dispatches above the `wiki.md`.
- Until `wright/` and `rohr/` exist on disk, the synthesizer falls back to using their canonical works as ground truth (Wright: *The Resurrection of the Son of God*, *Surprised by Hope*, *Paul and the Faithfulness of God*, *Jesus and the Victory of God*; Rohr: *The Universal Christ*, *Falling Upward*, *Immortal Diamond*).
