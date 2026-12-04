# Current code index

Start with [current figures and analyses](../CURRENT_ANALYSES.md). Scripts remain together because they import one another; an older version number does not establish that a file is unused.

| Purpose | Current entry points |
|---|---|
| Figure 1 manuscript flow | `build_selection_flow_v6.py`: larger PRISMA-style flow, corrected v3b total, consolidated eligibility exclusions; writes only `exports/manuscript_figure1_v1/`. Live-map builder v4 remains in place. |
| Included v3b data | `hee_paths_v3b.py`: `read_master()`; [eligibility rules](../methods/sense_check_v3b.md) |
| Figure 2 source tables | `build_manuscript_panel_a_v5.py`, `build_manuscript_panel_b_v5.py`, `build_manuscript_panel_c_v4.py`, `build_manuscript_panel_d_v1.py` |
| Figure 2 visual code | `build_manuscript_figure2_v7.py`, with source tables from `build_manuscript_figure2_data_v7.py`; verifies with `verify_figure2_v7.py`. v7 keeps reviews in 2a/2d and limits the country map (2b) and evaluation types (2c) to economic evaluations. |
| Figure 3 analysis and visual code | `build_research_gap_figure_v5.py`, with `HEE_BASE=v3b` |
| Figure 4 analysis | `build_figure4_data_v3.py` |
| Figure 4 visual code | `plot_figure4_v7.py`: 22 causes main, 16 supplementary, annual and weighted companion versions |
| Figure 4 complete validation | `run_figure4_validation_v2.py`: unit tests v3, independent verifier v3, reconciliation v2, regression v2, renderer v7, SVG verification v2 and negative controls v2 |
| Additional Figure 4 sensitivities | `sensitivity_figure4_v1.py`; separate report/output folder; not certified by the main validation runner |
| Wellcome Trust current standalone page | `build_wellcome_analysis_gbd_v17.py`, then `export_wellcome_standalone_v3.py`; retain its v6-v3data analysis helper and v8 template dependency |
| Live-map rebuild | `rebuild_v3_v2.py` with `HEE_BASE=v3b`; `--list` shows the ordered entry points |
| Funder types | `classify_funder_types_v4.py` with `HEE_BASE=v3b`; its imported v3 helper remains required |
| Website checks | `check_site_features.py`, `check_site_figures.py` |
| Secret scan | `check_secrets.py`, before committing/pushing |
| Organisation audit | `organize_repository_v1.py`; one-off archived-version inventory and hash-verified moves recorded in `Archive/organisation_manifest_20261203.json` |

Most analyses require private inputs. Never add `data/`, `upstream_analysis/`, credentials or temporary working files to Git.

## Older files still required

The [organisation report](../methods/repository_organisation.md) and [machine-readable manifest](../Archive/organisation_manifest_20261203.json) list older scripts retained because current code imports or names them. Some references are legacy rebuild metadata rather than executable steps; those are flagged for review instead of being removed automatically.

In particular, do not archive the Figure 2 panel d v1 source builder, `hee_paths_v3.py`, `classify_funder_types_v3.py`, or `build_wellcome_analysis_gbd_v6_v3data.py` based on their names.

Superseded standalone scripts are in [Archive/scripts](../Archive/scripts/). They are historical snapshots, not supported entry points, and may retain their original paths. The previous script catalogue is labelled **Old ver** there.
