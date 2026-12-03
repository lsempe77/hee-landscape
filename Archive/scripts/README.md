# Old ver: Archived scripts

> Archived historical material. Use CURRENT_ANALYSES.md at the repository root for current entry points. Paths and decisions below describe the earlier version.

Superseded versions, kept for the record. Nothing current imports them. They expect to sit in `scripts/`, so move one back before running it.

| Script | Replaced by |
|---|---|
| `build_glance_regions.py` (World Bank regions) | `build_glance_regions_who_v4.py` |
| `build_glance_regions_who.py`, `_v2`, `_v3` | `build_glance_regions_who_v4.py` |
| `build_region_disease_themes.py` + `region_disease_themes.json` (World Bank regions) | `build_region_disease_themes_who*.py` |
| `build_wellcome_analysis_gbd.py` | `build_wellcome_analysis_gbd_v2.py` |
| `build_intervention_redesign_v2.py` | `build_intervention_redesign_v3.py` |
| `build_wellcome_analysis_gbd_v2.py` (fixed income group) | `build_wellcome_analysis_gbd_v3.py` (v2.1 master, publication-year income); the one-off records `rebuild_publication_followup.py` and `install_reconciled_figures.py` still name v2 as the builder they ran |
