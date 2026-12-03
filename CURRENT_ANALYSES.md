# Current figures, analyses and verification

Start here when preparing manuscript figures or handing the work to a reviewer.
Updated 3 December 2026. Version numbers identify implementations, not approval or verification status.

| Analysis | Latest retained outputs | Analysis and visual code | Verification |
|---|---|---|---|
| Figure 2: publication patterns | [PNG](exports/manuscript_figure2_v5/figure2.png), [PDF](exports/manuscript_figure2_v5/figure2.pdf), [SVG](exports/manuscript_figure2_v5/figure2.svg) | [Renderer](scripts/build_manuscript_figure2_v5.py); [source tables and provenance](exports/manuscript_figure2_v5/source_data/) | Source files were preserved byte for byte during organisation; renderer rebuilt after path changes. This is not independent numerical verification. |
| Figure 3: economic evaluations and research gaps | [PNG](exports/manuscript_figure3_v5/figure3_v5.png), [HTML](exports/manuscript_figure3_v5/figure3_v5.html), [numbers](exports/manuscript_figure3_v5/research_gap_numbers.json) | [Analysis and visual builder](scripts/build_research_gap_figure_v5.py), run with `HEE_BASE=v3b` | Outputs preserved unchanged. No new independent numerical or browser verification was performed during this cleanup. |
| Figure 4: KLD, 22 causes main | [Annual](exports/figure4_v1/figure4_styled_22causes.png), [with weighted mean](exports/figure4_v1/figure4_styled_22causes_weighted.png); PDF/SVG alongside | [Data builder](scripts/build_figure4_data_v3.py), [renderer](scripts/plot_figure4_v7.py) | [Current decisions](methods/figure4_current_decisions.md), [validation report](exports/figure4_v1/validation_report.json) |
| Figure 4: KLD, 16 causes supplementary | [Annual](exports/figure4_v1/figure4_styled_16causes.png), [with weighted mean](exports/figure4_v1/figure4_styled_16causes_weighted.png); PDF/SVG alongside | Same Figure 4 pipeline, separate fixed cause set | Same independent checks and report as the main analysis |
| Figure 4 additional sensitivities (separate work) | [Output folder](exports/figure4_v1/sensitivity/), [method/report](methods/figure4_sensitivity_v1.md) | [Sensitivity script](scripts/sensitivity_figure4_v1.py) | Preserved and tracked as additional work. Its numerical and interpretive claims are not certified by the main Figure 4 validation or this organisation task. |
| Wellcome Trust priority themes | [Current standalone page v3.16](exports/wellcome_themes_standalone_2026-11-25_v3/wellcome_priority_themes-v3.16.html) | [Builder v17](scripts/build_wellcome_analysis_gbd_v17.py), [exporter v3](scripts/export_wellcome_standalone_v3.py) | [Current implementation report](exports/wellcome_themes_standalone_2026-11-25_v3/wellcome_dashboard_v3_report.md). No analysis or design changes in this cleanup. |

The table identifies the versions retained from the working session. It does not establish final manuscript acceptance for every figure. Other manuscript figures, appendix numbering and embedded Word images require an explicit figure-to-manuscript check before submission.

## Data and populations

The included v3b corpus contains 56,349 studies. The economic-evaluation subset contains 46,261, including hybrid papers that also report an original evaluation. Standalone reviews are excluded from Figure 3 and all current KLD analyses. Figure 2 uses panel-specific populations; its evaluation-type panel excludes standalone reviews, while other panels describe all included studies. See [eligibility rules](methods/sense_check_v3b.md).

Do not impose a single evaluation-only denominator on panels that intentionally show all studies.

## Folder guide

- `exports/manuscript_figure2_v5/`, `exports/manuscript_figure3_v5/`, `exports/figure4_v1/`: current output locations. Figure 4's `v1` folder is a stable destination; its current code versions differ.
- `scripts/`: current entry points and retained dependencies. [Code index](scripts/README.md).
- `methods/`: current methodological entry points. [Verification account](methods/analysis_verification.md).
- `Archive/`: all superseded versions and historical site builds, grouped into `scripts/`, `methods/`, `exports/` and `site_builds/`. [Archive guide](Archive/README.md).
- `docs/`: deployment copies. It is not the master manuscript deliverable folder. Do not remove an asset just because its filename looks old.
- `data/`, `upstream_analysis/`: private inputs, excluded from Git. `tmp/` contains local working material, not deliverables.

## Rebuild commands

Run from the repository root with the private inputs available:

```powershell
$env:HEE_BASE = 'v3b'
# Figure 2: refresh source tables only when inputs change, then render.
python scripts/build_manuscript_panel_a_v5.py
python scripts/build_manuscript_panel_b_v5.py
python scripts/build_manuscript_panel_c_v4.py
python scripts/build_manuscript_panel_d_v1.py
python scripts/build_manuscript_figure2_v5.py

python scripts/build_research_gap_figure_v5.py
python scripts/run_figure4_validation_v2.py
```

Figure 2's older-numbered panel scripts above are required source-data builders, not unused drafts. The current renderer imports the map projection code from panel b v5. Sources now live under `exports/manuscript_figure2_v5/source_data/`, including the unchanged Natural Earth boundary file previously stored with the October figures.

For the live map, use `HEE_BASE=v3b` with `scripts/rebuild_v3_v2.py`. Its legacy script references are recorded in the [dependency review](methods/repository_organisation.md); do not run every script in `scripts/` as a blanket rebuild. The current Wellcome standalone page is built specifically with v17, as directed in the root README.

## Git and publication

`git add` stages files for tracking. A commit records them locally. Pushing shares commits; pushing to `main` deploys `docs/`. This organisation task stages current work and archive moves, but does not commit or push. Review the staged change set before committing.
