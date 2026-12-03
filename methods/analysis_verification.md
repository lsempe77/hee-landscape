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

## Figures 2 and 3

Figure 2's current source files and Natural Earth boundary asset were copied unchanged into `exports/manuscript_figure2_v5/source_data/`. Their original paths and SHA-256 values are recorded in `provenance.json`. Only input/output paths changed in the current renderer and required panel builders. A rebuild after relocation checks that the retained inputs and imports still work.

Figure 3's latest v5 output and aggregate source tables were preserved unchanged. Its builder explicitly requires `HEE_BASE=v3b` and reports the evaluation-only population in `research_gap_numbers.json`.

These statements describe provenance and continuity. They are **not** a claim that Figures 2 and 3 have undergone the same independent raw-data numerical verification as Figure 4. A manuscript-wide verification pass should independently check their panel-specific counts, grouping and captions before submission.

## Organisation and live-map continuity

The [organisation manifest](../Archive/organisation_manifest_20261203.json) records each archived file's source, destination, reason and checksum. Archived document headings receive an **Old ver** label; the manifest separately records the hashes before and after labelling, so the small editorial change is explicit.

Before and after archive consolidation, the complete contents of `docs/` are hash-compared. No deployment asset is moved or edited by the cleanup. `check_site_features.py` checks protected UI features; `check_site_figures.py` checks referenced images and HTML artifacts. The organisation audit also checks retained local Python dependencies and current source-data provenance.

The in-app browser was unavailable during the preceding figure-title work. This cleanup does not claim a fresh browser or headless-Chrome startup test. The machine-readable [organisation checks](organisation_checks_20261203.json) record the commands actually run and their results.

## Reproducibility and sharing

Private input files are not in Git. A collaborator needs the owner's v3b input share, the stated burden inputs and the Python/R dependencies required by the selected builder. A tracked figure or a passing checksum does not make a private-data analysis independently reproducible without those inputs.

The current outputs, source code, current documentation and archive history are staged for tracking. There is no commit or push as part of this organisation task; staged files are not yet a durable commit and are not on the remote repository.
