# HEE dataset v3b: sense check of the v3 base (1 Dec 2026)

**Read this first if you analyse the HEE data, update the manuscript or rebuild the map.**

## In one line

The sense check flags 3,549 of the 59,898 records (5.9%), which leaves **56,349 studies** (46,261 evaluations,
including 111 reviews that also report their own evaluation, and 10,088 standalone reviews). Of the flagged records, 2,245 have an unconfirmed eligibility check, 1,213 have no
usable evaluation type and 1,303 are types the paper excludes (cost-minimisation, budget impact, cost of
illness). A record that meets more than one rule is counted once. No record has a missing or pre-2010 year.

**Decision (team, 1 Dec 2026):** the flagged records are not used in any analysis, in the manuscript or on
the map. They are flagged, not deleted, so the decision can be reviewed or reversed.

## Rules

| Rule | Exclude if… | Column(s) | Records | Only this rule |
|---|---|---|---:|---:|
| R1 | The extraction step's eligibility check did not confirm the record: "Unclear", "(no usable reply)" or NA | `status_v74` | 2,245 | 1,033 |
| R2 | Evaluation with no usable type: empty, NA or "None" | `econ_eval_type` | 1,213 | 69 |
| R3 | Evaluation of a type the paper's criteria exclude: Cost-minimisation, Budget impact, Cost of illness | `econ_eval_type` | 1,303 | 1,235 |
| R4 | Year missing or before 2010 | `year` | 0 | 0 |
| | **Any rule** | | **3,549** | |

"Records" counts every record that meets the rule, including those that also meet another rule. "Only this
rule" counts those that meet no other rule. Combinations: R3 alone 1,235; R1+R2 1,144; R1 alone 1,033;
R1+R3 68; R2 alone 69.

R2 and R3 apply to evaluations: `is_full_eval` TRUE, or a review that also reports its own evaluation
(`review_has_original_evaluation` "Yes"). Standalone reviews have no evaluation type, so they are checked against R1
and R4 only, and none are flagged.

**Update (1 Dec 2026, same day):** the 135 reviews that report their own evaluation are now also checked by R2.
24 of them have no evaluation type (shown on the map as 0.1% "other or unclear") and were excluded by owner
decision: 3,525 → 3,549 flagged, 56,373 → 56,349 studies, 46,285 → 46,261 evaluations; standalone reviews
unchanged (10,088).

**Considered and kept in on purpose:**
- Records with the same title (347 records in 172 title groups): they may be different papers with
  different authors.
- Missing disease group, country, geographic scope or intervention type: these are fine for inclusion.
- Protocols: they are eligible when they report results (including interim results), and a title cannot
  tell you whether they do.

**Left for later (labelling, not eligibility):** 1,086 preprints that may duplicate a journal version; about
1,900 cost-utility evaluations with no QALY flag; 139 records using QALYs typed cost-benefit or
cost-consequence; 93 reference entries and books (optional manual check).

## Files

| File | What it is | In git? |
|---|---|---|
| `scripts/sense_check_v3.py` | Applies the rules, prints the counts above, writes the two data files | yes |
| `scripts/hee_paths_v3b.py` | `read_master()` returns the cleaned v3b base (56,349); `read_master_flagged()` returns the v3 base with the flag columns (59,898); every other path is the same as `hee_paths_v3` | yes |
| `data/hee_analysis_master_v3b.csv` | The full v3 master with **every row kept**, plus `sense_check_exclude` (TRUE/FALSE) and `sense_check_rules` (e.g. "R1;R2") | no (data/ is gitignored) |
| `data/exclusion_flags_v3.csv` | `record_id`, `rules` for the 3,549 flagged records | no |
| `data/hee_analysis_master.csv` | The original v3 master, unchanged | no |

The data files are not in git. To recreate them from the v3 share, run `python scripts/sense_check_v3.py`.
It needs only `data/hee_analysis_master.csv` and makes no API calls.

## How to use it

In a builder or analysis script, change

```python
from hee_paths_v3 import read_master      # v3, 59,898
```
to
```python
from hee_paths_v3b import read_master     # v3b, 56,349
```

For a builder that reads `hee_geo_long.csv`, `hee_outcomes_long.csv`, `gbd_by_record.csv` or other long files,
also keep only the record_ids in the cleaned base, e.g. `long[long.record_id.isin(read_master().record_id)]`.
Those files are not filtered by themselves.

## Status (updated 6 Dec 2026)

- Rules agreed; v3b master and reader made (1 Dec).
- Builders (site data, figures, Wellcome page) run on v3b with `HEE_BASE=v3b`: `scripts/hee_paths_v3.py` and the R
  scripts then read `data/v3b/` (`scripts/make_v3b_share.py`: every record-level file minus the flagged records).
- Live map rebuilt on v3b (1 Dec): selection flow with a sense-check box (`build_selection_flow_v4.py`), captions
  (`scripts/update_figure_copy_v3b.py`). Old vs new numbers: `exports/data_v3_check/old_vs_new.md`.
- Manuscript figures are on v3b (see [CURRENT_ANALYSES.md](../CURRENT_ANALYSES.md)). The current drafts are the
  6 Dec files in `DEC-6-Manuscript/` (not in git); the 1 Dec drafts below are earlier.

Suggested Methods sentence: "Records whose eligibility could not be confirmed at extraction, with no
classifiable evaluation type, or of an evaluation type outside our criteria (cost-minimisation, budget
impact, cost of illness) were excluded (n = 3,549)."

## Manuscript update (1 Dec 2026)

The owner holds two tracked-change drafts (author "Claude (HEE v3b update)"), copies of the 30 Nov files in `data/data/`
(not in git):

- `HEE_manuscript-Dec-01-2026-v3b.docx` and `Appendix-HEE-manuscript-12-01-2026-v3b.docx`.
- Every number and percentage in the text and in the text tables (Table 1 is not yet done, see below) is on v3b
  (56,349). Each value was first checked to reproduce the 30 Nov draft on v3 with the same code; where it did not,
  the value carries a Word comment.
- Added: a Methods sentence on the sense check and on funder classification; funder-type results; appendix note on
  funder classification and Table E4 (funder types by income group).

Scripts (rerun with `HEE_BASE=v3b`): `scripts/manuscript_numbers_v3b.py` (all numbers; writes
`exports/manuscript_v3b/numbers_v3b.json`), `scripts/classify_funder_types_v4.py`, then
`scripts/update_manuscript_v3b.py <docx skill folder> <work folder>` (rebuilds both drafts from the 30 Nov originals;
uses `scripts/docx_track_changes_v1.py`).

**Open items from 1 Dec, as checked against the 6 Dec drafts:**
- Table 1 with v3 numbers: no longer applies; that table (evidence by income group) is not in the 6 Dec manuscript.
- Hepatitis re-check: done. The appendix gives 748 chronic, 180 prevention and 56 acute, which match the data
  (`gbd_hepatitis_recode` in `data/v3b/gbd_by_record.csv`; the 1 Dec comment's 181 was one too many).
- "16–41%" in the main text (communicable share of evaluations outside the African Region): still open. Appendix
  Table S22 gives 15.8–39.1%, so it should read 16–39%.
- Recall and precision were estimated before the sense check and not re-estimated: still open (owner's call
  whether to add a note).

