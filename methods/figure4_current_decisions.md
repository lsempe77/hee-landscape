# Figure 4 - start here (current, 3 Dec 2026)

## Population update (owner, 3 Dec 2026)

All current KLD figures use **economic evaluations only**, excluding standalone reviews.
The included v3b corpus remains 56,349 studies; the evaluation subset is 46,261 records
(`is_full_eval == "TRUE"` OR `review_has_original_evaluation == "Yes"`). Hybrid papers are
retained because they report an original evaluation. This filter applies to every Figure 4 panel
and both cause sets. Before time/cause restrictions, 10,088 standalone reviews are excluded.
For 2010–2023, 29,638 evaluations contribute to the 22-cause KLD and 23,972 to the 16-cause KLD.

Additional `figure4_styled_{22,16}causes_weighted.{png,pdf,svg}` versions retain the annual
curves and show publication-weighted mean annual observed KLD. Each year is weighted by
unique evaluations contributing at least one cause within that version; multiple cause links
do not increase the publication weight. This is not KLD of pooled distributions.
Previous all-evidence outputs are preserved in `Archive/exports/figure4/all_evidence_before_evaluations_only_20261203/`.

Uppermost title: **Health economic evaluations**. Main title: **Does research align with disease burden? Research shares and trends in alignment over time** (owner, 3 Dec 2026).

## Current figures

**MAIN: 22 GBD level-2 causes. APPENDIX: the reference paper's 16 causes.**
Both versions use the same formatting, with **absolute KLD in panel 4c**.
Both KLD panels cover 2010-2023, baseline 2010. No COVID shading, source-paper dot or source-paper legend.
These are team/owner decisions; do not restore 16-main, a 2019 cutoff or a percentage-change y-axis.

| Role | PNG | PDF | Editable SVG |
|---|---|---|---|
| Main | [22 causes](../exports/figure4_v1/figure4_styled_22causes.png) | [PDF](../exports/figure4_v1/figure4_styled_22causes.pdf) | [SVG](../exports/figure4_v1/figure4_styled_22causes.svg) |
| Appendix | [16 causes](../exports/figure4_v1/figure4_styled_16causes.png) | [PDF](../exports/figure4_v1/figure4_styled_16causes.pdf) | [SVG](../exports/figure4_v1/figure4_styled_16causes.svg) |

These six figure files and the six `_weighted` companion files are current. The output folder name `figure4_v1` is a stable data/export destination,
not the plotting script version. Filenames containing `_kld_axis`, `_pct_change`, or `draft` are historical
and have moved to `Archive/exports/figure4/` with an OLD label. Earlier scripts and methods are archived,
not deleted, under `Archive/scripts/figure4/` and `Archive/methods/figure4/`.

## Rebuild and validate

From the repository root, with private local data available:

```powershell
python scripts/run_figure4_validation_v2.py
```

The runner sets HEE_BASE=v3b, stops on any failure and writes
`exports/figure4_v1/validation_report.json` plus per-step logs in `validation_logs/`.
A successful historical report is not proof of the current files: check its SHA-256 hashes or rerun after changes.

| Stage | Current script | Purpose |
|---|---|---|
| Data | `scripts/build_figure4_data_v3.py` | Rebuild CSVs, freeze country manifest, export roles/axis and 2023 summaries |
| Unit tests | `scripts/test_figure4_v3.py` | KLD/support/bias/counting/income rules |
| Independent verification | `scripts/verify_figure4_v3.py` | Recompute from raw data without importing builder maths; compare all annual values, 4a shares, 2019 historical and 2023 current summaries |
| Reconciliation | `scripts/reconcile_figure4_v2.py` | Account for the included base and bridge to Figure 3 |
| Regression | `scripts/regress_figure4_4a_v2.py` | Explain changes from the older manuscript's 4a rules |
| Rendering | `scripts/plot_figure4_v7.py` | Draw the six current outputs; no new disease/burden analysis |
| Artifact verification | `scripts/verify_figure4_render_v2.py` | Convert actual SVG curve coordinates back to years/KLD; compare all 14 points on each 4c curve with verified CSVs; check roles, labels, endpoint and footer |
| Negative controls | `scripts/test_figure4_render_v2.py` | Confirm artifact verification rejects a displaced curve, wrong role and percentage-axis label |

## Calculation contract and limitations

- Current plan: [plan v3](figure4_kld_plan_v3.md). Calculation specification: [formula sheet v4](figure4_formula_sheet_v4.md).
- Included base: 46,261 economic evaluations from v3b; standalone reviews excluded. Filter every long input by included IDs.
- 4a: ratio of equal-year average research share to average DALY share (2010-2023), fractional publication-country
  counts; LIC/lower-middle versus upper-middle/high income. Matched 154-country reference set and FY(Y+1) rule.
- 4b: observed unsmoothed KLD plus an approximate small-sample-bias diagnostic. Global burden uses IHME Global.
- 4c: observed D[t], research-fixed R[t] and DALY-fixed H[t] in raw KLD units, all starting at observed D[2010].
  Scenarios are not additive contributions or causal effects. Percentage changes remain numerical footer summaries.
- Cause sets must match on the research and burden sides. The source paper is contextual, not directly comparable.
- For 2010-2023, observed changes are about +1.2% (22 main) and -15.4% (16 appendix); approximately bias-adjusted
  changes are +4.3% and -13.3%. Do not substitute the cleaner appendix decline for the main finding.
- The bias diagnostic assumes multinomial links; multi-cause studies violate strict independence. It is not an
  exact correction. Numerical verification does not establish that assumption or validate substantive interpretation.
- Optional smoothing, rare-cause, bootstrap, DALY uncertainty, broader-geography and other sensitivities are not
  certified simply because the main pipeline passes. See the validation note for the actual checks run.
- Tier 2 results (3 Dec 2026): [figure4_sensitivity_v1.md](figure4_sensitivity_v1.md), from
  `scripts/sensitivity_figure4_v1.py`. Key caveat: the 22-cause +1.2% is endpoint-dependent; 3-year pooled and
  linear-trend summaries give about −12%.
- Legacy JSON fields ending `_2019` remain historical. Current 2023 summaries have explicit `_2023` names.

## Archive policy

Keep old material for provenance, not as competing current entry points. Archive source/destination hashes are in
`Archive/methods/figure4/archive_manifest.json`. Earlier review notes assess older code snapshots, not v2/v6.
Update this entry point, the current spec and the validation report together when decisions or code change.
