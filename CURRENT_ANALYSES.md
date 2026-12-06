# Current figures, analyses and verification (updated 6 Dec 2026)

Start here when preparing manuscript figures or handing the work to a reviewer.

| Analysis | Current outputs | Code | Verification |
|---|---|---|---|
| Figure 1: study selection | [PNG](exports/manuscript_figure1_v1/figure1_prisma.png), [PDF](exports/manuscript_figure1_v1/figure1_prisma.pdf), [SVG](exports/manuscript_figure1_v1/figure1_prisma.svg) | [build_selection_flow_v6.py](scripts/build_selection_flow_v6.py) (stage counts from the live-map builder v4) | [PRISMA verification](methods/prisma_v3b_verification.md), [number and layout checks](exports/manuscript_figure1_v1/verification.json) |
| Figure 2: publication patterns (v7) | [PNG](exports/manuscript_figure2_v7/figure2.png), PDF/SVG alongside | [data](scripts/build_manuscript_figure2_data_v7.py), [figure](scripts/build_manuscript_figure2_v7.py) | [verify_figure2_v7.py](scripts/verify_figure2_v7.py) recomputes every panel and note number: pass |
| Figure 3: research focus (v5) | [PNG](exports/manuscript_figure3_v5/figure3_v5.png), [HTML](exports/manuscript_figure3_v5/figure3_v5.html), [numbers](exports/manuscript_figure3_v5/research_gap_numbers.json) | [build_research_gap_figure_v5.py](scripts/build_research_gap_figure_v5.py) | [verify_figure3_v1.py](scripts/verify_figure3_v1.py): all 305 counts pass |
| Figure 4: KLD, 22 causes (main) | [Annual](exports/figure4_v1/figure4_styled_22causes.png), [with weighted mean](exports/figure4_v1/figure4_styled_22causes_weighted.png); PDF/SVG alongside | [data](scripts/build_figure4_data_v3.py), [figure](scripts/plot_figure4_v7.py) | [Decisions and reasons](methods/figure4_current_decisions.md), [validation report](exports/figure4_v1/validation_report.json) |
| Figure S2: KLD, 16 causes, with Schmallenbach et al.'s published KLD (appendix) | [With weighted mean](exports/figure4_v1/figure4_styled_16causes_schmallenbach_weighted.png); the appendix uses [the version without footer](exports/figure4_v1/figure4_styled_16causes_schmallenbach_weighted_nofootnote.png) | [their values](scripts/extract_schmallenbach_fig2_kld_v1.py), [figure](scripts/plot_figure4_v8.py) | [verify_figure4_render_v3.py](scripts/verify_figure4_render_v3.py); [method check](methods/figure4_schmallenbach_method_check_v1.md) |
| Figure 4, 16 causes without their line | [Annual](exports/figure4_v1/figure4_styled_16causes.png), [with weighted mean](exports/figure4_v1/figure4_styled_16causes_weighted.png) | Same as the main figure | Same checks as the main figure |
| Figure 4 sensitivity analyses (Table S21, DALY ranges) | [Outputs](exports/figure4_v1/sensitivity/), [report](methods/figure4_sensitivity_v1.md) | [sensitivity_figure4_v1.py](scripts/sensitivity_figure4_v1.py) | Reproduces the main results first; independent review 3 Dec; rebuilt from raw data 6 Dec, identical |
| Wellcome Trust priority themes | [Page v3.17](exports/wellcome_themes_standalone_2026-11-25_v3/wellcome_priority_themes-v3.17.html) | [builder v18](scripts/build_wellcome_analysis_gbd_v18.py), [exporter v3](scripts/export_wellcome_standalone_v3.py) | [Report](exports/wellcome_themes_standalone_2026-11-25_v3/wellcome_dashboard_v3_report.md) |

The four main figures are also on the live map, as the first Thematic analysis section ("Manuscript figures";
`docs/figures/manuscript_fig*.webp`). Before submission, check that the figures embedded in the Word files match
these outputs.

## Data and populations

The v3b base has 56,349 studies: 46,261 economic evaluations (including 111 reviews that report their own
evaluation) and 10,088 standalone reviews. Figures 3 and 4 use economic evaluations only. Figure 2 uses the
population that fits each panel: 2a and 2d all studies, 2b and 2c economic evaluations. See
[eligibility rules](methods/sense_check_v3b.md) and [what has been checked](methods/analysis_verification.md).

## Folder guide

- `exports/manuscript_figure1_v1/`, `manuscript_figure2_v7/`, `manuscript_figure3_v5/`, `figure4_v1/`: current
  outputs. `figure4_v1` is a fixed folder name, not a script version.
- `scripts/`: current entry points and the older scripts they import ([code index](scripts/README.md)).
- `methods/`: decisions, verification and method notes ([index](methods/README.md)).
- `Archive/`: superseded scripts, methods, outputs and site builds ([guide](Archive/README.md)).
- `docs/`: the live map. Do not remove an asset because its file name looks old.
- `data/`, `upstream_analysis/`: private inputs, not in git. `tmp/` is local working material.

## Rebuild commands

From the repository root, with the private inputs:

```powershell
$env:HEE_BASE = 'v3b'
python scripts/build_selection_flow_v6.py
python scripts/build_manuscript_figure2_data_v7.py
python scripts/build_manuscript_figure2_v7.py
python scripts/verify_figure2_v7.py
python scripts/build_research_gap_figure_v5.py
python scripts/verify_figure3_v1.py
python scripts/run_figure4_validation_v2.py
```

Figure 2 v7 builds on the v5 source tables in `exports/manuscript_figure2_v5/source_data/`; refresh them with
`build_manuscript_panel_a_v5.py`, `build_manuscript_panel_b_v5.py`, `build_manuscript_panel_c_v4.py` and
`build_manuscript_panel_d_v1.py` only when the inputs change. For the
Figure 4 appendix version with the Schmallenbach line and the sensitivity analyses, see
[figure4_current_decisions.md](methods/figure4_current_decisions.md). For the live map, run
`scripts/rebuild_v3_v2.py` with `HEE_BASE=v3b`; do not run every script in `scripts/` as a blanket rebuild. The
Wellcome page is built with builder v18, as in the root README.

## Git and publication

Pushing to `main` deploys `docs/` to the live map. Review what is staged before committing.
