# Repository organisation and retained dependencies

Updated 3 December 2026. Start with [current analyses](../CURRENT_ANALYSES.md).

## Changes made

- Consolidated 446 individually hash-verified file moves into `Archive/`, with `scripts/`, `methods/`, `exports/` and the existing `site_builds/` subfolders.
- Kept only the latest Figure 2 and Figure 3 output folders at the top level of `exports/`; retained both current KLD cause sets and their weighted/non-weighted companions.
- Archived former navigation documents and labelled historical Markdown headings **Old ver**. Replaced them with current indices.
- Separated the nine unchanged Figure 2 source/projection files from older output folders before archiving them; updated only the paths in required scripts.
- Preserved all 360 deployment files under `docs/` unchanged. No site deployment or design change is part of this cleanup.

## Live-map references reviewed

`check_site_figures.py` found 86 referenced figure files and no missing or broken artifacts before the move. Current cards, replacements, alternative views and quoted app references were checked. Every deployment file is additionally protected by its before/after hash in the archive manifest.

The old `docs/figures/schmallenbach2025/` assets still have references in `HIDDEN_FIGURES`; their section name is in `HIDDEN_SECTIONS`. Those deployment assets are left in place. The current KLD figures are registered in the app, but this cleanup does not change the existing hidden-section setting. The older hidden Wellcome assets also remain because the map retains references to them. An unused-asset report alone is not sufficient reason to remove a deployment file.

## Required older code reviewed

The table below comes from local Python imports and runtime string references after known historical entry points were retired. Some references occur in rebuild metadata or embedded HTML; they are conservative retention reasons, not a claim that every listed script is executed in a default rebuild. R and arbitrary dynamically constructed dependencies need manual review.

| Retained file | Referenced by / reason |
|---|---|
| `apply_review_eval_type` | `build_eval_type_figures`, `build_eval_type_figures_v2`, `build_eval_type_figures_v3`, `rebuild_publication_followup`, `rebuild_v3_v2` |
| `build_authorship_figures` | `install_reconciled_figures`, `rebuild_publication_followup`, `rebuild_v3_v2` |
| `build_country_income_pubyear` | `rebuild_v3_v2` |
| `build_daly_filter` | `rebuild_v3_v2` |
| `build_denominator_audit` | `install_reconciled_figures`, `rebuild_publication_followup` |
| `build_denominator_audit_v2` | `rebuild_v3_v2` |
| `build_disease_gbd_data` | `rebuild_publication_followup`, `rebuild_v3_v2` |
| `build_eval_type_figures` | `install_reconciled_figures`, `rebuild_publication_followup`, `rebuild_v3_v2` |
| `build_eval_type_figures_v2` | `rebuild_v3_v2` |
| `build_funder_filter` | `rebuild_publication_followup`, `rebuild_v3_v2` |
| `build_funder_scorecard` | `install_reconciled_figures`, `rebuild_publication_followup` |
| `build_funder_scorecard_absolute_v2` | `rebuild_v3_v2` |
| `build_funder_scorecard_v3` | `build_funder_scorecard_absolute_v2`, `rebuild_v3_v2` |
| `build_gbd_figures` | `build_disease_gbd_data`, `build_disease_gbd_data_v2`, `create_gap_movement_feedback`, `create_segmented_mismatch`, `create_segmented_mismatch_panels`, `create_standalone_transition`, `install_reconciled_figures`, `rebuild_publication_followup`, `rebuild_v3_v2` |
| `build_glance_regions_who_v4` | `install_reconciled_figures`, `rebuild_publication_followup`, `rebuild_v3_v2` |
| `build_income_pubyear` | `build_authorship_figures`, `build_country_income_pubyear`, `build_country_income_pubyear_v2`, `build_denominator_audit`, `build_denominator_audit_v2`, `build_gbd_figures`, `build_income_pubyear_figures_v2`, `rebuild_v3_v2` |
| `build_income_pubyear_figures` | `build_gbd_figures`, `build_gbd_figures_v3`, `build_income_pubyear_figures_v2`, `create_intervention_mix_v2`, `create_theme_rank_v2`, `install_reconciled_figures`, `rebuild_publication_followup`, `rebuild_v3_v2` |
| `build_income_pubyear_figures_v2` | `rebuild_v3_v2` |
| `build_income_pubyear_figures_v3` | `build_income_pubyear_figures_v4`, `create_intervention_mix_v3`, `rebuild_v3_v2` |
| `build_intervention_redesign_v3` | `rebuild_v3_v2` |
| `build_language_filter` | `rebuild_v3_v2` |
| `build_manuscript_panel_a_v5` | `current source-data builder` |
| `build_manuscript_panel_b_v5` | `build_manuscript_figure2_v5` |
| `build_manuscript_panel_c_v4` | `current source-data builder` |
| `build_manuscript_panel_d_v1` | `current source-data builder` |
| `build_region_disease_themes_who_ee` | `rebuild_publication_followup`, `rebuild_v3_v2` |
| `build_research_burden_ratio` | `install_reconciled_figures`, `rebuild_publication_followup` |
| `build_research_burden_ratio_v2` | `rebuild_v3_v2` |
| `build_selection_flow_v3` | `rebuild_v3_v2` |
| `build_study_text` | `rebuild_v3_v2` |
| `build_wellcome_analysis_gbd_v14` | `build_wellcome_analysis_gbd_v14`, `rebuild_v3_v2` |
| `build_wellcome_analysis_gbd_v16` | `build_wellcome_analysis_gbd_v16`, `rebuild_v3_v2` |
| `build_wellcome_analysis_gbd_v5` | `export_wellcome_audit` |
| `build_wellcome_analysis_gbd_v6` | `build_wellcome_analysis_gbd_v14`, `build_wellcome_analysis_gbd_v8`, `rebuild_v3_v2` |
| `build_wellcome_analysis_gbd_v8` | `build_wellcome_analysis_gbd_v17`, `build_wellcome_analysis_gbd_v8` |
| `build_who_regions` | `rebuild_v3_v2` |
| `classify_funder_types_v3` | `classify_funder_types_v4` |
| `create_intervention_mix_v2` | `rebuild_v3_v2` |
| `income_pubyear_figure_data` | `build_gbd_figures`, `build_income_pubyear_figures`, `build_income_pubyear_figures_v2`, `create_intervention_mix_v2`, `create_theme_rank_v2`, `verify_all_figure_refresh` |
| `install_reconciled_figures` | `rebuild_v3_v2` |

### Review conclusions

- Figure 2: panel a v5, b v5, c v4 and d v1 are current source builders. Panel b v5 also supplies the map projection helpers. Keep all four. Their current input/output paths are documented in `CURRENT_ANALYSES.md`.
- Wellcome: v17 imports the v6-v3data analysis helper and names the v8 page template; both remain. `rebuild_v3_v2.py` still names v16 as an executed standalone build and v14/v6 in legacy metadata. These are retained for compatibility. The approved standalone page must still be built specifically with v17; changing the broader runner is a separate code review.
- Funder types: v4 imports v3 classification helpers, so v3 remains required.
- Other older site helpers remain where imports/rebuild references require them. The cleanup does not change their scientific definitions.

## Verification and tracking

See [analysis verification](analysis_verification.md), [organisation checks](organisation_checks_20261203.json) and the [archive manifest](../Archive/organisation_manifest_20261203.json). The current Figure 2 renderer is rebuilt after relocation; the full Figure 4 pipeline is rerun after archival. Figures 2 and 3 are not newly certified as independently numerically verified.

Current scripts, aggregate source tables, figures, methods and archive moves are staged with explicit paths. `data/`, `upstream_analysis/`, `tmp/`, credentials, a local historical chatbot review and an unreviewed legacy Word document are not added. Existing tracked archive/site snapshots remain in history. No commit or push is made.

Other older-dated exploratory analyses are not classified as superseded solely from their date when no replacement or current-use decision is established. They remain outside the archive pending review, rather than being silently removed.

The first-pass images formerly in `exports/manuscript_v3b/figures/` are archived as legacy outputs, as the eligibility handoff identifies them as pending regeneration. Their `paper_*_v3b.py` builders remain available for review; a future rerun is a draft refresh, not automatic approval to replace the current selected figures.
