---
generated: 2026-05-02
---

# Summa Index — Summary

## Coverage

- **Total articles indexed:** 2,648
- **Articles with vault content:** 375  (14.2%)
- **Articles pending:** 2,273

## Breakdown by Part

| Part | Full name | Questions | Articles | Available |
|---|---|---:|---:|---:|
| `I` | Prima Pars | 119 | 584 | 375 |
| `I-II` | Prima Secundae | 114 | 616 | 0 |
| `II-II` | Secunda Secundae | 189 | 908 | 0 |
| `III` | Tertia Pars | 90 | 540 | 0 |

## Notes

- Article titles are `null` in this release (newadvent.org is not on the network allowlist).
  Run `build_index.py --fetch-titles` once the allowlist is updated.
- The Supplement (99 questions, ~557 articles) is **not** included; add when needed.
- Overlapping question ranges in Days.md (Q58, Q69, Q70, Q72) are resolved by
  assigning each question to its first-appearing day.

## Key Format Comparison: Major Digital Editions

| Edition | Format | Example |
|---|---|---|
| **This project** | `I.Q1.A1` | `I-II.Q90.A1` |
| NewAdvent | URL path: `summa/1001.htm` (PPQAAA) | `1001.htm` = PP Q1 A1 |
| Corpus Thomisticum | `Ia q.1 a.1` / `Ia-IIae q.1 a.1` | Latin abbreviation |
| CATENA / Aquinas Institute | `ST.I.Q1.A1` | `ST.I-II.Q90.A1` |
| Documenta Catholica Omnia | Folder `I/1/1` | numeric hierarchy |
| GitHub: sed-ml/summa-theologica | JSON path `parts[0].treatises[0].questions[0].articles[0]` | array indices |

**Recommendation for cross-reference alignment:** The Aquinas Institute / CATENA
format `ST.I.Q1.A1` is most widely used in academic cross-referencing tools and
TEI/XML exports. To align with that standard, prefix keys with `ST.` when exporting
edge data for the graph. Internally, the short form `I.Q1.A1` is used here for
readability and to match the vault's `pars/q/` tag convention.