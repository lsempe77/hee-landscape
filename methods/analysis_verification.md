# Analysis verification: current evidence and limits

Updated 3 December 2026. This document distinguishes numerical verification, figure verification and file-organisation checks. A successful check in one category does not establish the others.

## Figure 4: main and supplementary KLD

Current contract: [decisions](figure4_current_decisions.md), [formula sheet](figure4_formula_sheet_v4.md). Current outputs are in `exports/figure4_v1/`; the main analysis uses 22 causes and the supplementary analysis 16. All current KLD estimates use economic evaluations only, excluding standalone reviews and retaining hybrid papers that report an original evaluation.

Run `python scripts/run_figure4_validation_v2.py` from the repository root. The runner sets `HEE_BASE=v3b`, stops on failure and saves the report and individual logs.

| Check | Evidence |
|---|---|
| Eligibility and population | v3b reader; 46,261 evaluations before year/cause restrictions; reconciliation accounts for the records and contributing annual subsets |
| Mathematical behaviour | `test_figure4_v3.py`: support, counting, KLD, bias and income rules |
| Independent recomputation | `verify_figure4_v3.py`: raw-input recomputation without importing the builder's mathematical functions; annual estimates, scenario summaries, research/DALY shares and accounting |
| Weighted annual summary | Independent unique-publication weights within each cause set; comparison with `sum(N_year * KLD_year) / sum(N_year)` |
| Historical differences | `reconcile_figure4_v2.py`, `regress_figure4_4a_v2.py`; the latter separates the older all-evidence baseline from the evaluation-only change |
| Actual plotted values | `verify_figure4_render_v2.py`: reads SVG path coordinates and compares the 14 annual points on each scenario curve with the verified CSVs; checks weighted mean line, labels and population |
| Verification failure detection | `test_figure4_render_v2.py`: deliberately corrupted curve, role and axis-label controls |
| Artifact identity | SHA-256 values in [validation_report.json](../exports/figure4_v1/validation_report.json), checked against current files |

Publication-weighted mean annual observed KLD is 0.2020590689 for 22 causes and 0.1781627775 for 16. The annual contributing-evaluation totals are 29,638 and 23,972 respectively. Weighting does not change individual annual KLD estimates. It summarises them; it is not KLD calculated from pooled distributions.

Limitations: the small-sample diagnostic assumes multinomial links even though multi-cause papers violate strict independence. It is approximate. Numerical agreement does not establish modelling assumptions or inferential validity. Optional bootstrap, burden-uncertainty, smoothing and other sensitivities are not certified by the main pipeline. An independent verifier shares the required data reader, so agreement does not independently validate the reader itself.

## Figures 2 and 3 (updated 3 Dec 2026: independently verified)

Population (owner, 3 Dec 2026): **Figure 2 includes reviews**: 2a, 2b and 2d count all 56,349 v3b studies; 2c
shows evaluation types, so it uses the 46,261 economic evaluations. **Figures 3 and 4 use economic evaluations
only** (46,261; 10,088 standalone reviews excluded; hybrid reviews reporting their own evaluation kept). The
evaluation rules of Figures 2c/3 (`review_type`-based) and Figure 4 (`is_full_eval`-based) select the identical
set of record IDs.

**Figure 2 v5 (current).** `scripts/verify_figure2_v5.py` recomputes every panel's source data without the panel
builders (merge/groupby route) and checks every number in the author's footer notes: all PASS (2a 52,902 studies
2010-2025 and 3,447 in 2026; 2b 40,121 study-country counts, 189 countries, 36,365 studies; 2c 43,520 evaluations,
cost-utility 37% -> 46%; 2d n = 1,870 and 4,813, any low- or middle-income 10.6% -> 23.4%).
An evaluations-only Figure 2 v6 was built and then withdrawn the same day at the owner's request
(`build_manuscript_figure2_data_v6.py`, `build_manuscript_figure2_v6.py`, `verify_figure2_v6.py`,
`exports/manuscript_figure2_v6/`): **not current, do not use**.

**Figure 3 v5** was already evaluations only. `scripts/verify_figure3_v1.py` recomputes all 305 counts in
`research_gap_numbers.json` (population, 3a/3b cause counts by income side, 3c topics, 3d interventions) without
importing the builder or its data helper, using `read_master()`, the Figure 4 evaluation rule and each
single-country study's income from the geo long file: all PASS; no standalone review enters any panel.

Limits: both checks use the same input files (disease, topic, intervention and geography coding) as the
builders, so they verify the computation, not the coding. Figure captions/titles in the manuscript text must be
checked against these figures separately.

## Organisation and live-map continuity

The [organisation manifest](../Archive/organisation_manifest_20261203.json) records each archived file's source, destination, reason and checksum. Archived document headings receive an **Old ver** label; the manifest separately records the hashes before and after labelling, so the small editorial change is explicit.

Before and after archive consolidation, the complete contents of `docs/` are hash-compared. No deployment asset is moved or edited by the cleanup. `check_site_features.py` checks protected UI features; `check_site_figures.py` checks referenced images and HTML artifacts. The organisation audit also checks retained local Python dependencies and current source-data provenance.

The in-app browser was unavailable during the preceding figure-title work. This cleanup does not claim a fresh browser or headless-Chrome startup test. The machine-readable [organisation checks](organisation_checks_20261203.json) record the commands actually run and their results.

## Reproducibility and sharing

Private input files are not in Git. A collaborator needs the owner's v3b input share, the stated burden inputs and the Python/R dependencies required by the selected builder. A tracked figure or a passing checksum does not make a private-data analysis independently reproducible without those inputs.

The current outputs, source code, current documentation and archive history are committed and pushed to `main` (latest Figure 4 commit e31db0b, 3 Dec 2026). `validation_report.json` hashes match all 39 recorded files; `plot_figure4_v7.py` matches after line-ending normalisation (Windows CRLF checkout), so no rerun was needed.
