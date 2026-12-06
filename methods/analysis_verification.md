# Analysis verification: what has been checked (updated 6 Dec 2026)

Each check below covers one thing: the numbers, the drawn figures, or the file organisation.

## Figure 4: KLD (main 22 causes, appendix 16)

Decisions and reasons: [figure4_current_decisions.md](figure4_current_decisions.md); formulas:
[figure4_formula_sheet_v4.md](figure4_formula_sheet_v4.md). Outputs: `exports/figure4_v1/`. Economic evaluations
only (46,261; standalone reviews excluded, reviews reporting their own evaluation kept).

Run `python scripts/run_figure4_validation_v2.py` from the repository root. It sets `HEE_BASE=v3b`, stops on any
failure and saves a report and logs.

| Check | Evidence |
|---|---|
| Population | v3b reader; 46,261 evaluations; reconciliation accounts for every record and the annual subsets |
| Formulas | `test_figure4_v3.py`: KLD, bias, counting and income rules on small known cases |
| Independent recomputation | `verify_figure4_v3.py`: recomputes annual values, scenarios, shares and counts from raw inputs without the builder's code |
| Weighted mean | Recomputed with unique-evaluation weights per cause set: 0.2020590689 (22 causes, 29,638 evaluations) and 0.1781627775 (16, 23,972). It summarises the annual values; it is not the KLD of pooled data. |
| Differences from earlier versions | `reconcile_figure4_v2.py`, `regress_figure4_4a_v2.py` (separates the all-evidence baseline from the evaluations-only change) |
| Plotted values | `verify_figure4_render_v2.py`: reads the curves back from the SVGs and compares all 14 points of each line with the data; also labels and the weighted-mean line |
| Schmallenbach figures | `verify_figure4_render_v3.py`: the same for the 16-cause figures with their line; checks it uses their published values |
| The checks catch errors | `test_figure4_render_v2.py`: deliberately shifted curve, wrong label and wrong axis are rejected |
| File identity | SHA-256 hashes in [validation_report.json](../exports/figure4_v1/validation_report.json) |
| Sensitivities | `sensitivity_figure4_v1.py` reproduces the main results before changing one rule at a time ([figure4_sensitivity_v1.md](figure4_sensitivity_v1.md)) |
| Reproduction from raw data | 6 Dec 2026: data and sensitivity outputs rebuilt from raw data matched the current files exactly |
| Reference-paper facts | Checked by the owner in the source files, 6 Dec 2026 ([figure4_schmallenbach_method_check_v1.md](figure4_schmallenbach_method_check_v1.md)) |

What these checks cannot show:
- The bias adjustment is first-order and assumes links are independent; 3–4% of evaluations have several causes,
  so it is approximate.
- The builder and the verifier read the same coded data (disease, country), so they check the calculation, not
  the LLM coding. Coding agreement is reported separately (Methods: 89.0% agreement with MeSH-derived causes;
  appendix: extraction accuracy).
- No publication bootstrap, by decision (see the decisions file).

## Figures 2 and 3 (3 Dec 2026)

Populations (owner, 3 Dec 2026): Figure 2 v7 is current. 2a and 2d count all 56,349 v3b studies, reviews included;
2b (country map) and 2c (evaluation types) count economic evaluations only. Figures 3 and 4 count economic
evaluations only (46,261). The evaluation rules of Figures 2/3 (`review_type`) and Figure 4 (`is_full_eval`)
select the same record IDs. Data: `read_master()` on `data/hee_analysis_master_v3b.csv`; country links from
`data/v3b/hee_geo_long_v3_site.csv`, which has the same 40,121 study–country pairs for v3b studies as
`hee_geo_long_v3b.csv`.

**Figure 2 v7.** `build_manuscript_figure2_data_v7.py` and `build_manuscript_figure2_v7.py` →
`exports/manuscript_figure2_v7/`. The builder confirms 2a, 2c and 2d are identical to v5, so only 2b changed:
36,063 evaluation–country counts, 187 countries, 33,348 evaluations (v5: 40,121, 189, 36,365 studies).
`verify_figure2_v7.py` recomputes every panel by a separate route and checks every number in the note: pass.
v5 is kept for the record; v6 (all panels on evaluations) was withdrawn the same day and should not be used.

**Figure 3 v5.** `verify_figure3_v1.py` recomputes all 305 counts in `research_gap_numbers.json` without the
builder's code: all pass, and no standalone review enters any panel.

Both checks use the same coded input files as the builders, so they verify the calculation, not the coding.
Captions in the manuscript are checked against the figures separately.

## File organisation and the live map

The [organisation manifest](../Archive/organisation_manifest_20261203.json) records each archived file's source,
destination, reason and checksum. Archived documents carry an "Old ver" label; the manifest keeps hashes from
before and after labelling. The archive clean-up moved and edited nothing in `docs/` (hash-compared before and
after). `check_site_features.py` checks protected map features and `check_site_figures.py` checks images and HTML.
Commands run and results: [organisation checks](organisation_checks_20261203.json).

## Reproducing the analysis

Private inputs are not in git. To rerun, a collaborator needs the owner's v3b input files, the GBD burden files
and the Python packages used by the builders. For what is committed, see `git log`.
