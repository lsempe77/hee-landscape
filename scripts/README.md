# Current code index

Start with [current figures and analyses](../CURRENT_ANALYSES.md). Scripts stay in one folder because they import
one another; an older version number does not mean a file is unused.

| Purpose | Current entry points |
|---|---|
| Included v3b data | `hee_paths_v3b.py`: `read_master()`; [eligibility rules](../methods/sense_check_v3b.md) |
| Figure 1 (manuscript selection flow) | `build_selection_flow_v6.py`; writes only `exports/manuscript_figure1_v1/`. The live map keeps builder v4. |
| Figure 2 | `build_manuscript_figure2_data_v7.py` (data), `build_manuscript_figure2_v7.py` (figure), `verify_figure2_v7.py` (check). 2a/2d all studies; 2b/2c economic evaluations. Source tables from `build_manuscript_panel_a_v5.py`, `build_manuscript_panel_b_v5.py`, `build_manuscript_panel_c_v4.py`, `build_manuscript_panel_d_v1.py` |
| Figure 3 | `build_research_gap_figure_v5.py` (`HEE_BASE=v3b`); check `verify_figure3_v1.py` |
| Figure 4 analysis | `build_figure4_data_v3.py`: all KLD and 4a values, 22 and 16 causes |
| Figure 4 figures | `plot_figure4_v7.py`: 22 and 16 causes, annual and weighted versions |
| Figure 4 validation | `run_figure4_validation_v2.py`: unit tests v3, independent verifier v3, reconciliation v2, regression v2, figures v7, figure checks v2 and negative controls v2 |
| Figure 4 sensitivities | `sensitivity_figure4_v1.py` (Table S21, trend, DALY ranges; reproduces the main results first); `figure4_b5_fit_check_v1.py` (DALY distribution fit) |
| Figure S2 (16 causes with Schmallenbach et al.'s line) | `extract_schmallenbach_fig2_kld_v1.py` (their published KLD), `plot_figure4_v8.py` (figure), `verify_figure4_render_v3.py` (checks all Figure 4 SVGs) |
| Schmallenbach et al. method check | `check_schmallenbach_method_v1.py` (recovers their method from their replication data) |
| Manuscript tracked changes, 6 Dec | `update_manuscript_schmallenbach_v1.py`, `update_manuscript_schmallenbach_v2.py` (need the docx skill scripts; drafts stay with the owner) |
| Wellcome Trust page | `build_wellcome_analysis_gbd_v18.py`, then `export_wellcome_standalone_v3.py`; keeps its `build_wellcome_analysis_gbd_v6_v3data.py` helper and v8 template |
| Live-map rebuild | `rebuild_v3_v2.py` with `HEE_BASE=v3b`; `--list` shows the steps in order |
| Funder types | `classify_funder_types_v4.py` with `HEE_BASE=v3b`; its v3 helper is still imported |
| Website checks | `check_site_features.py`, `check_site_figures.py` |
| Secret scan | `check_secrets.py`, before committing or pushing |
| Organisation audit | `organize_repository_v1.py`; the 3 Dec archive moves, recorded in `Archive/organisation_manifest_20261203.json` |

Most analyses need the private inputs. Never add `data/`, `upstream_analysis/`, credentials or temporary files to git.

## Older files still required

The [organisation report](../methods/repository_organisation.md) and
[manifest](../Archive/organisation_manifest_20261203.json) list older scripts kept because current code imports or
names them. Do not archive the Figure 2 panel d v1 builder, `hee_paths_v3.py`, `classify_funder_types_v3.py` or
`build_wellcome_analysis_gbd_v6_v3data.py` because of their names.

Superseded scripts are in [Archive/scripts](../Archive/scripts/), kept for the record; they may still use their
original paths.
