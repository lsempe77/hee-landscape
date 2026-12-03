# Old ver: Site update to HEE dataset v3 (59,898 publications): working plan

> Archived historical material. Use CURRENT_ANALYSES.md at the repository root for current entry points. Paths and decisions below describe the earlier version.

Started 30 Nov 2026. Read this first in every session of this update; tick boxes and add findings as you go.
Keep it short: findings, decisions, next step. Work on a branch (`data-v3`), never on `main`, until the owner
approves a local preview (pushing `main` deploys the live site).

## Decisions (owner, 30 Nov 2026)

- **Dataset:** v3 share in `data/` (see `data/README.md`). Use `hee_analysis_master.csv` filtered to
  `is_duplicate == FALSE` → 59,898 publications. `data/hee_analysis_master 1-new-updated-Nov-30-2026.csv` is a
  byte-identical copy; ignore it.
- **Keep World Bank income comparisons for now.** Do not switch panels to `health_system` (the paper did; revisit later).
- **Rebuild the Wellcome priority themes page on v3** with the final v3.9 design and wording: copy
  `scripts/build_wellcome_analysis_gbd_v14.py` → `_v16.py`, change only the data inputs, export a new file
  (v3.11), archive v3.9-final, replace `docs/figures/wellcome_priority_themes.html`. Scope rules unchanged.
- **Manuscript rule still holds:** the paper moves to v3 too, so site denominators = paper's v3 denominators.
- **Topic cluster ids are new:** hand-written topic names must be rewritten from
  `docs/manuscript_qmd/data/hee_topic_short_labels_newmap_20261130.csv` (in the manuscript project, not this repo).

## Data safety (done 30 Nov 2026)

- `.gitignore` now ignores everything under `data/` (GBD files carry IHME terms; titles/abstracts file is 127 MB).
  Never `git add -f` anything in `data/`.
- `data/raw/` was restored by the owner (30 Nov): the old v2.1 inputs and support files are back where the scripts
  expect them, and git shows no deleted files. The new v3 share sits at the top of `data/`.

## What we know (quick scan, 30 Nov)

- 114 scripts mention `data/raw` or a master file. Most read `data/raw/hee_analysis_master_v2.csv` (16),
  `data/raw/hee_analysis_master_v2_1.csv` (10), `data/raw/review_screening/` (11), `data/raw/hee_share_v2_1/gbd_disease_long.csv` (9).
- Old inputs (v2.1) are in `data/raw/` with the support files the scripts also need: `GBD data/` (burden),
  `OGHIST_2026_10_08.xlsx` (income history), `country_regions_v2_4.json`, denominator sources, `review_screening/`.
  New v3 files are at the top of `data/`. → Phase 1 proposes how builders find v3 (suggestion: one path setting per
  script, or copy the v3 share to `data/raw/hee_share_v3/` so old and new sit side by side), owner OKs before any move.
  Keep the v2.1 files untouched so the old site can still be rebuilt for comparison.
- The core site files (`docs/data/studies.json`, `content.json`, `countries.json`, `geo.json`, …) seem to come from an
  upstream R build (`R/app-content.R`, DATA_CONTRACT.md), not from this repo, then patched by `scripts/apply_*.py`.
  **Phase 1 must confirm where that build lives** — it may be the biggest piece.

## Phases (one fresh session each; Opus for 1–2, Sonnet for 3–5)

- [x] **1. Map (read-only).** Done 30 Nov 2026; see "Phase 1 map" below. For each file in `docs/data/` and each figure the site shows (incl. `EXTRA_*` in
  `docs/app.js`): which script builds it, from which inputs. List every hard-coded count (41,610 / 41,657 / 2,653
  reviews / percentages) in `docs/app.js`, `docs/data/figure_copy.json`, `figure_updates.json`, `content.json`, README.
  Output: a table appended to this file. No edits.
- [x] **2. Rebuild driver.** Done 30 Nov 2026; see "Phase 2" below. `scripts/rebuild_v3_v1.py`: runs the builders in order against v3 inputs, stops on the
  first failure, writes `exports/data_v3_check/key_numbers.json` and a short old-vs-new table (totals, reviews, QALY/DALY
  shares, income split, top countries/diseases/funders). Prints summaries only.
- [x] **3. Run and fix.** Done 30 Nov 2026; see "Phase 3" below. Run the driver; fix builders as new versioned copies (`*_v2.py`) per CLAUDE.md.
- [x] **4. Wording and counts.** Done 30 Nov 2026; see "Phase 4" below. Update captions, `figure_copy.json`, `app.js` text and README from `key_numbers.json`;
  topic names from the paper's labels. Bump `BUILD`.
- [x] **5. Check.** Done 30 Nov 2026 (see "Phase 5"); owner previewed and approved; merged to `main`. Summary for colleagues: `methods/data_update_v3_summary.md`. `check_site_features.py`, `check_secrets.py`, headless Chrome startup, look only at figures the
  report flags; owner previews locally; then merge to `main`.

## Token-light rules

- Start each phase in a new session: "Read methods/data_update_v3_plan.md and do phase N."
- Scripts print summaries; never paste data or full logs into the chat.
- Check numbers before pictures; view a figure only when its numbers look wrong.
- No subagents or workflows for this job.

## Findings log

(append below)

### Phase 1 map (30 Nov 2026)

**Headline findings**

1. **The core site data is not built in this repo.** `studies.json`, `geo.json`, `countries.json`, `dict.json`,
   `disease.json`, `drill/*.json`, `content.json` and the original gallery images (`fig_*.webp`, `paper0*.webp`) come
   from the private HSF analysis repo (`projects/hee/analysis`, `R/10-build-webapp-data.R`, site source
   `webapp/site`; README history, commits e685c88 and f7d4cdb). This repo only patches them (table B). **Owner decision
   needed:** rerun the upstream R build on v3, or have phase 2 build these JSONs here from the v3 CSVs. Nothing in
   `docs/` can reach 59,898 without one of the two, because ~20 site builders read `studies.json`/`geo.json`/`countries.json`.
2. **Builders read three different v2 masters** (`hee_analysis_master_v2.csv`, `_v2_1.csv`, `_v2_who.csv`) plus
   `hee_share_v2_1/`. v3 has one master. Paths are hard-coded, often as bare file names joined to `RAW`, so a path
   setting per script is fragile. **Proposal:** copy the v3 share to `data/raw/hee_share_v3/` (v2.1 files untouched)
   and give phase 2 one module `scripts/hee_paths_v3.py` that the versioned copies import. Owner OK before any copy.
3. **v3 column gaps** (vs `hee_analysis_master_v2_1.csv`): no `abstract`/`abstract_source` (now in
   `hee_included_titles_abstracts_for_review_screening.csv`); no `income_group_pubyear`/`income_broad_pubyear` (rebuild
   with `build_income_pubyear.py`); no `publication_family_id`/`publication_linkage_*`/`metadata_*`/`is_retracted`
   (publication reconciliation; v3 uses `is_duplicate` instead). `hee_geo_long.csv` has no `who_region` (rebuild with
   `build_who_regions.py`; the master has `who_region`). New: `health_system`, `part`, `status_v74`. Outcomes,
   intervention class, affiliation, GBD and topic files: same columns as v2.1.
4. **`review_screening/` (11 scripts) is one-off cleaning, not rerun** (scripts/README); v3 carries `review_type`
   and `review_has_original_evaluation`. The publication-reconciliation scripts (`apply_publication_*`,
   `prepare_/reconcile_publication_*`) are also one-off and should not be rerun on v3.
5. `docs/app.js` has **no hard-coded total** (counts are computed from `studies.json`). Hard-coded numbers live in
   `content.json`, `figure_copy.json`, `figure_updates.json`, `docs/index.html` and README (table D).

**A. Shown figures → builder → inputs** (file shown after `figure_updates.json`; hidden sections skipped)

| Site figure (key → file shown) | Builder | Main inputs |
|---|---|---|
| Overview at-a-glance `fig_glance_regions_who_v4.html` (EXTRA_FIGURES) | `build_glance_regions_who_v4.py` (+ `build_region_disease_themes_who_ee.py`, `build_who_regions.py`) | studies/geo/countries/dict/disease_gbd/funders.json, `hee_geo_long_v2_1.csv`, `hee_outcomes_long.csv`, `denominator_gbd_source.csv`, `scripts/who_regions.csv`, `region_disease_themes_who_ee.json` |
| `fig_disease_circular`, `fig_transition`, `paper04`, `paper05`, `paper08`, `fig_burden_disease_companion`, `fig_funder_opportunity`, `fig_funder_trajectory` → `*_gbd.webp` | `build_gbd_figures.py` (imports `income_pubyear_figure_data`, `build_income_pubyear*`) | `hee_share_v2_1/gbd_disease_long.csv`, master v2_1, `hee_geo_long_v2_1.csv`, `denominator_gbd_source.csv`, GBD data; writes `figure_updates.json` |
| `fig_theme_rank` → `_pubyear.webp`, `fig_metric` → `_pubyear_v2.webp` | `build_income_pubyear_figures.py` (theme rank also `create_theme_rank_v2.py`) | `income_pubyear_figure_data.py`: master v2_1, geo_long v2_1, outcomes_long, intervention_class, `topic_map/labels.csv` (**hand-written topic names → rewrite**) |
| `fig_equity_time` → `_pubyear.webp` | `build_income_pubyear_figures_v2.py` | as above + `denominator_gbd_source.csv` |
| `fig_intervention_mix` → `_pubyear_v2.webp` | `create_intervention_mix_v2.py` | as above |
| `fig_intervention_map` → `fig_intervention_circles_v3.webp` | `build_intervention_redesign_v3.py` (option 2c, copied in by hand, commit fb5b82b) | master v2_1, intervention_class, topic_map |
| `paper01` → `fig_selection_reconciled.svg` (opened from the Studies card) | `reconcile_publication_methods.py` + `update_selection_presentation.py` | master v2, geo_long, outcomes_long, `exports/publication_reconciliation/*`. **The selection flow must be redrawn for the v3 screening** (funnel numbers in `content.json`; source: data/README / paper) |
| `fig_growth`, `paper02`, `fig_intervention_decision`, `fig_dotmap`, `fig_worldmap`, `paper03`, `paper07`, `fig_injustice`, `fig_openaccess`, `fig_funder_capacity`, `fig_map_burden/openaccess/growth/model` → `*_reconciled.webp` | `build_remaining_figures_reconciled_v2.R`, installed by `install_reconciled_figures.py` | master v2_1, geo_long v2_1, outcomes_long, intervention_class, affiliation v2, topic_map, `countries.json`, `scripts/country_income_pubyear.csv`, `denominator_gbd_source.csv` |
| `fig_method_stream_v2.svg`, `fig_decision_time_v2.svg` | `build_eval_type_figures.py` | master v2_1, `content.json` |
| `fig_authorship_pattern_v2`, `fig_forest_v2`, `paper06_v2`, `fig_collab_chord_v2`, `fig_map_authorship_v2` (.svg) | `build_authorship_figures.py` | `hee_affiliation_countries_v2.csv`, master v2_1, geo_long v2_1, `content.json` |
| `fig_research_burden_ratio.svg` | `build_research_burden_ratio_v2.py` | countries/dict/content.json |
| `fig_deficit`, `fig_inequality`, `fig_reach_time` → `*_checked.svg`; `denominator_audit.json` | `build_denominator_audit_v2.py` | master v2_1, geo_long v2_1, countries/geo.json, `denominator_*_source.csv`, `country_income_pubyear.csv` |
| `fig_funder_scorecard_v2.svg` / `_absolute.svg` | `build_funder_scorecard_v3.py` / `build_funder_scorecard_absolute_v2.py` | countries.json, content.json |
| `fig_funder_funders.svg` | `build_wellcome_analysis_gbd_v5.py`/`_v6.py` | master v2_1, `hee_share_v2_1` GBD files, dict/content.json |
| Wellcome final section `wellcome_priority_themes.html` + thumb | `build_wellcome_analysis_gbd_v14.py` (imports v6) → `export_wellcome_standalone_v3.py`; plan: `_v16.py` | master v2_1, `hee_share_v2_1/gbd_disease_long.csv`, `gbd_by_record.csv`, GBD hierarchy (`--raw data/raw`) |
| Schmallenbach section (EXTRA_SECTIONS, **hidden**) | `build_kld_replication_v2.py` | not needed unless unhidden; its text in `app.js` has hard-coded results |

**B. `docs/data/` files**

| File | Made by | Patched by (in repo) / inputs |
|---|---|---|
| `studies.json` | upstream R | `apply_review_eval_type.py`, `build_daly_filter.py` (outcomes_long), `apply_publication_*` (one-off) |
| `geo.json`, `dict.json`, `drill/*.json`, `disease.json` | upstream R | `apply_publication_*` (one-off) |
| `countries.json` | upstream R | `build_income_pubyear.py` (OGHIST), `build_country_income_pubyear.py` (`income_pub`), `build_who_regions.py` |
| `content.json` (gallery, hero, glance tiles, funnel) | upstream R | `install_reconciled_figures.py`, `update_selection_presentation.py`, `build_who_regions.py` |
| `disease_gbd.json` | `build_disease_gbd_data.py` | `gbd_disease_long.csv`, master v2, studies.json |
| `funders.json` | `build_funder_filter.py` | master v2, studies.json; imports `build_wellcome_analysis` |
| `languages.json` | `build_language_filter.py` | master v2, studies.json |
| `text/*.json` | `build_study_text.py` | master v2_who abstracts (v3: titles/abstracts CSV) |
| `figure_copy.json`, `figure_updates.json` | builders above + hand edits | captions and summaries |
| `denominator_audit.json` | `build_denominator_audit_v2.py --sync-dir` | |
| `excluded_publications.json` | `apply_publication_reconciliation.py` (one-off) | v3: replace or drop (duplicates are now `is_duplicate`) |

**C. Suggested build order for phase 2** (once the core JSONs exist for v3): `build_who_regions` →
`build_income_pubyear` → `build_country_income_pubyear` → `apply_review_eval_type`, `build_daly_filter`,
`build_disease_gbd_data`, `build_funder_filter`, `build_language_filter`, `build_study_text` →
`build_region_disease_themes_who_ee` → `build_glance_regions_who_v4` → `build_gbd_figures`,
`build_income_pubyear_figures(_v2)`, `create_intervention_mix_v2`, `create_theme_rank_v2`,
`build_intervention_redesign_v3` → `build_eval_type_figures`, `build_authorship_figures` →
`build_denominator_audit_v2` → `build_research_burden_ratio_v2`, `build_funder_scorecard_v3`,
`build_funder_scorecard_absolute_v2` → `build_remaining_figures_reconciled_v2.R` + `install_reconciled_figures` →
`build_wellcome_analysis_gbd_v5/v6` (funder figure) → Wellcome `_v16` + `export_wellcome_standalone_v3` →
selection flow (paper01) last.

**D. Hard-coded counts to update in phase 4** (all v2.1 numbers)

| Where | What |
|---|---|
| `docs/index.html:43` | banner "Revised October 2026 (41,657 studies)" |
| `docs/index.html:192` | "Open-access status is known for 87% of studies" |
| `content.json` | hero and glance tiles 41,657 (+3,944); funnel 1,154,050 → 41,610; `paper01_caption`; gallery captions (41,610 ×14 and ~45 other bases) |
| `figure_copy.json` | 35 figure keys; 41,610 ×11, plus bases 37,199, 36,446, 31,740, 31,592, 31,437, 27,899, 27,897, 27,462, 27,417, 26,093, 24,002, 22,954, 22,678, 18,061, 11,149, 9,744, 9,056, 4,010, 1,856, 1,810, 1,454, 1,413; 80 percentages |
| `figure_updates.json` | 24 keys; 41,610 ×7 and the same bases; 65 percentages (figure_copy overrides where both are set) |
| `docs/app.js` | no totals. Data claims in text: Authorship blurb "open-access status is known for 87%" (l.1165), Research funding blurb "about a quarter of studies name a funder" (~l.1169), Trends blurb "stop at 2025", Wellcome blurb, KLD notes l.990–1110 (hidden section) |
| README | 41,610 (l.170, 181, 200, 216, 228), 41,657 (l.229), 6,346, 1,913, 22,095, 39,173, 2,270, 27,897, 1,870 |
| Exported HTML | glance v4 and Wellcome page carry their own numbers; change only by rebuilding |

"2,653 reviews" appears in none of these files.

**Next step (owner):** decide item 1 (upstream R rebuild vs building the core JSONs here) and OK the
`data/raw/hee_share_v3/` copy (item 2). Then phase 2.

### Upstream R files check (30 Nov 2026)

The owner copied the analysis repo's `R/`, `hee_export/` and ~30 `.md`/`.qmd` files into the repo root (untracked,
**not gitignored**: a `git add -A` would publish them). Chain for the core JSONs:
`R/09-build-content-bundle.R` → `bundle/app_data.rds` (+ `bundle/www/*.webp` from `figures/*.png`) →
`R/10-build-webapp-data.R` → `webapp/data/*.json`, synced to `webapp/site/data/`. Content text: `R/app-content.R`.
R 4.2.1 and 4.5.0 are installed. Paths are relative to the analysis dir, so `data/hee_analysis_master.csv` and
`data/gbd_disease_long.csv` already resolve to the v3 share here.

Before it can run on v3 (versioned copies, never edit the originals):
- **Filter:** 09 uses `filter(is_eligible)` → 60,575 rows; v3 needs `is_eligible & !is_duplicate` → 59,898.
- **Missing inputs:** `data/hee_geo_long.rds` (only the CSV is here; 03 makes the rds but needs harvest files we
  don't have, so read the CSV instead); `data/wb_income_classification.csv`, `data/wb_population.csv`
  (`R/fetch-wb-*.py`, free World Bank API, network); `../data/gbd2023_dalys_country_total.csv` and
  `../data/ihme_health_spending_1995_2022.csv` (outside the repo; ask owner; spending is in no repo folder);
  `data/hee_study_texts.csv` (06 reads the 1.15M-record corpus outside the repo; adapt it to the v3 titles/abstracts CSV).
- **Figures:** `figures/*.png` are absent. The site shows replacement figures from this repo's builders, so 09's
  WebP step can be skipped.
- **`app-content.R` hard-codes v2 text:** funnel ("1,154,050" etc.), 41,657 notes. The v3 selection numbers must come
  from the paper/data README.
- **Outputs go to `bundle/` and `webapp/`**, not `docs/`. Never copy `content.json` over `docs/data/content.json`
  wholesale: the in-repo patches (`install_reconciled_figures.py` etc.) must be reapplied, and app.js overrides it.

**Update (30 Nov, later):** the upstream copy now lives in `upstream_analysis/` (gitignored): `R/`, `hee_export/`,
the analysis notes (`WEBAPP.md`, `PIPELINE_FLOW.md`, …), the paper `.qmd` files, `_quarto.yml` and the two GBD-to-ICD
`.xlsx`. Run the R chain from `upstream_analysis/` (its `data/` holds the downloads below), or point it at the
repo's `data/` in phase 2. World Bank files downloaded with `R/fetch-wb-*.py` (urllib stand-in for `requests`):
`upstream_analysis/data/wb_income_classification.csv` (217 countries: 86 HIC, 59 UMC, 47 LMC, 25 LIC; current
classification) and `wb_population.csv` (261 rows, all 2025). `data/data/` (owner, 30 Nov) is HSF screening and
extraction work files, not build inputs. **Still missing:** `gbd2023_dalys_country_total.csv` (maybe rebuildable
from `data/raw/GBD data/`) and `ihme_health_spending_1995_2022.csv` (no source here).

**GBD DALYs (30 Nov):** no rebuild needed. `data/raw/denominator_gbd_source.csv` is already the file
`R/lookup-gbd.R` wants: the IHME export columns plus `iso3`, filtered to Number / All ages / Both / All causes / 2023,
204 countries (world 2.80 bn DALYs). Its values equal the sum of the 22 level-2 causes in `data/raw/GBD data/`
(2023 export) to rounding (max relative difference 6e-15). To use: copy it to `data/gbd2023_dalys_country_total.csv`
(the R script reads `../data/`, which is the repo's `data/` when run from `upstream_analysis/`). Only the IHME
health-spending file is still missing.

**Inputs status (30 Nov, end of day):** all in the repo's `data/` (gitignored): v3 share, `wb_income_classification.csv`,
`wb_population.csv` (moved from `upstream_analysis/data/`), `gbd2023_dalys_country_total.csv` (copy of
`data/raw/denominator_gbd_source.csv`), `IHME_HEALTH_SPENDING_1995_2022_Y2025M07D03.csv` (+ codebook, info sheet;
columns checked). R reads it as `ihme_health_spending_1995_2022.csv` → the phase 2 copy of `lookup-spending.R` should
point at the real file name. **Phase 2 path rule:** the R scripts mix `data/` (relative to the run folder) and `../data/`;
the versioned copies should read everything from the repo's `data/`. `../data/gbd2023_dalys_country_cause_l2.csv`
is only used by three `fig-*_gbd.R` scripts the site does not use (its figures come from `build_gbd_figures.py`).
Still to create in phase 2: `hee_study_texts.csv` (from the v3 titles/abstracts CSV) and the geo table (read
`hee_geo_long.csv` instead of `.rds`).

### Phase 2 (30 Nov 2026)

Branch `data-v3` created from `main` (not pushed, nothing committed). Decision taken: **core JSONs come from the
upstream R chain run on v3** (not rebuilt in Python); inputs read straight from the repo's `data/` (no
`data/raw/hee_share_v3/` copy).

**Made**
- `upstream_analysis/R/` v3 copies (gitignored, originals untouched): `06-emit-study-texts_v3.py` (abstracts from the
  v3 titles/abstracts CSV → `data/hee_study_texts.csv`, 59,898 rows, all with abstracts), `09-build-content-bundle_v3.R`
  (`!is_duplicate` filter, geo from CSV, GBD long from `../data`, figure/WebP step dropped: `magick` not installed and
  the site's figures come from this repo), `10-build-webapp-data_v3.R` (study texts from `../data`; verification
  targets set to NA = report only), `country-universe_v3.R`, `lookup-spending_v3.R` (real IHME file name).
  Outputs: `upstream_analysis/bundle/`, `upstream_analysis/webapp/data/` (5 core JSONs + 153 drill files, 2.9 MB + 18 MB).
- `scripts/hee_paths_v3.py`: every v3 input path + `read_master()` (eligible & not duplicate). Phase 3 copies import it.
- `scripts/rebuild_v3_v1.py`: prep → R 09 → R 10 → key numbers; `--install` copies the 5 core JSONs + drill into
  `docs/data` (never `content.json`; refuses on `main`; stale drill files reported, not deleted) and runs the site
  builders in phase 1 order. A builder runs only once `V3_SCRIPT` names a copy that imports `hee_paths_v3`; otherwise
  the run stops there. `--list` shows readiness, `--from STEP` resumes, `--numbers-only`. Logs:
  `exports/data_v3_check/logs/` (gitignored). Writes `exports/data_v3_check/key_numbers.json` and `old_vs_new.md`.

**R bundle v3:** 59,898 studies; 155 classified countries, 153 with studies (same as v2); fixtures S1 59,898/153,
S2 8, S2b 307, S3 1,462/37 (v2: 41,657/153, 8, 229, 1,082/38). Record these as the new T_* targets in phase 3.
`meta$n_extracted` is now counted after the duplicate filter.

**Key numbers v2.1 → v3** (base eligible & not duplicate): publications 41,610 → 59,898; **reviews 2,652 (6.4%) →
10,223 (17.1%)** (systematic 1,856 → 4,680; non-systematic 796 → 5,543); **QALY 43.6% → 31.5%**; DALY 3.4% → 2.7%;
model-based 52.1% → 43.1%; single-country 67.0% → 60.7%; OA known 87.3% → 86.2% (index.html/app.js "87%" → 86%);
funder named 26.8% → 25.3% ("about a quarter" still holds); of studies naming a country, any LMIC 27.5% → 26.2%;
countries named 188 → 191. Top country USA, disease Neoplasms, funder NIHR HTA Programme (same order as v2.1).
**Owner check:** the review share and QALY drop are large; confirm they match the paper's v3 numbers before phase 4.

**Phase 3 start:** `python scripts/rebuild_v3_v1.py --list`, then for each step in order make the versioned copy
(import `hee_paths_v3`), add it to `V3_SCRIPT`, and run `python scripts/rebuild_v3_v1.py --install --from <step>`.
First: `build_who_regions` (needs `who_region` on geo rows; the v3 master already has it).

### Manuscript check (30 Nov 2026, `HEE_30Nov_Brian_comments_reviewed.docx`, health-system numbers not checked)

Most of the paper's v3 numbers reproduce exactly from `data/` (59,898; 49,810 originals / 10,088 reviews; eval-type mix;
191 countries; top-3/5/10 49.6/58.7/71.3%; 34.0% QALY or DALY; GBD 49,681 and cause counts; OA 51,655 / 66.2%;
105 topics, 15% unassigned). **Phase 4 must use the paper's definitions:** reviews = 10,088 (the 135 reviews with an
original evaluation count as evaluations; `key_numbers.json` "reviews" = 10,223 includes them); "generic measure"
= QALY or DALY outcome (34.0%), not `uses_qaly` (31.5%); country shares = share of publications naming a country
that name any of the top countries (union), not summed counts. Discrepancies reported to the owner in chat.

**Manuscript definitions adopted (30 Nov, owner):** use `scripts/rebuild_v3_v2.py` from now on (same build steps as
v1; key numbers from `scripts/key_numbers_manuscript_v1.py`, which follows the paper's definitions and checks each
number against the 30 Nov draft). Result: 35/36 match. Only `funder_recorded` differs (15,153 vs 15,172): the
paper treats 50 more non-empty funder strings as no funder, and its rule is not in the share. Paper conventions now
reproduced: 71.9% = geo scope not "none" among originals; syntheses = all publications with single GBD level-3
cause / primary vaccine class / `papillomavirus|\bHPV\b` in title or abstract; growth = 2010–14 vs 2020–24 (×1.82);
African Region HIV = level-3 HIV/AIDS (27%). Phase 4 takes its numbers from `key_numbers.json` → `v3`.

**Income-group check (30 Nov):** the paper's income numbers reproduce exactly from v3 (research ÷ burden: high 4.32,
low 0.17, lower-middle 0.16, upper-middle 0.56; per 10 million people: high 219, low 11, lower-middle 8.6,
upper-middle 25.1). Method: countries of ≥1 million people with a current World Bank income group **and** GBD DALYs
(154: the 155 in the R bundle's `countries.json` minus Hong Kong, which has no GBD DALYs); study-country counts from
`hee_geo_long.csv` (multi-country publications once per country) for both the ratio and the per-head rate. Note: the
health-system Table 1 uses single-country publications for "per 10 million" (US 281), but the income numbers use
study-country counts (on that basis the US would be 300).

**Topic names (30 Nov):** owner supplied `hee_topic_short_labels_newmap_20261130.csv` (moved to `data/`): 25 names,
all matching v3 cluster ids and keywords. The site's theme-rank figure (15 most high-income + 15 most LMIC topics,
≥30 single-country studies) needs 30 names; 16 are not in the paper's list, so they were drafted from keywords.
All 41 are in `scripts/topic_short_labels_site_v3.csv` (source column; drafts **owner to confirm**). Phase 3: the
theme-rank copy reads this file instead of `TOPIC_NAMES` in `build_income_pubyear_figures.py`. Still to do:
`scripts/topic_disease_map.csv` (60 old clusters → disease themes, used by the Overview region panel) must be
redone for the 105 v3 clusters.

**Manuscript update (30 Nov, `data/data/HEE_manuscript-Nov-30-2026.docx`):** Figure 4 is now "Topical focus by country
income group": 12 topics per panel (highest high-income share / highest LMIC share), single-country publications with
a topic and a World Bank income group **at publication** (31,080; 73.4% / 26.6%), all 105 topics ≥30 publications,
labels = first two keywords of the refit (e.g. "dementia; alzheimer"), not the short-label file. Reproduced from v3
with `build_income_pubyear.group_at`: same 24 topics in the same order; base 31,087 and a few counts off by 1
(e.g. opioid 95.1% vs 95.7% of 162), so the paper's country/year assignment differs for ~7 publications. The paper
says nothing about a topic → disease mapping, so `topic_disease_map.csv` (Overview region panel) is a site-only
decision. **Owner to choose** for the site theme-rank figure: the paper's keyword labels, or readable names
(`topic_short_labels_site_v3.csv` already covers all 24).

**Decision (owner, 30 Nov): the site and the paper must match exactly.** Site theme-rank figure = paper Figure 4:
12 topics per panel, single-country publications with a topic and WB income group at publication, labels = first
two keywords of `data/topic_labels.csv` joined with "; ", "(n = …)" counts, dashed lines at the overall shares.
`scripts/topic_short_labels_site_v3.csv` is superseded (kept, marked). Phase 3 should also try to find the ~7
publications where the income-at-publication assignment differs from the paper (31,087 vs 31,080), so counts match
to the unit. Apply the same rule to every figure the paper also shows.

**Income at publication: the paper's rule (found 30 Nov; owner confirmed: the site follows the paper's decisions, its visuals are derived from the paper).** The paper gives a publication from year Y the World Bank
group published in July of Y (fiscal year FY(Y+1); 2026 → FY27), with no gap-filling. The site's
`build_income_pubyear.py` uses the group in force on 1 January of Y (FY(Y)) and fills Ethiopia's missing FY26 from
FY25 (and Venezuela 2026 from FY21). With the paper's rule, Figure 4 reproduces exactly: base 31,080, 73.40% high
income, all 24 topic counts and shares (the 7 extra publications were Ethiopia 2025: FY26 is blank, so the paper drops
them). Phase 3: the v3 copy of `build_income_pubyear` (and `income_pubyear_figure_data`) must use FY(Y+1) and no
fill, so every income-at-publication figure (equity over time, theme rank, intervention mix, metric) matches the paper.

### Phase 3 (30 Nov 2026)

`python scripts/rebuild_v3_v2.py --install --from install_core` now runs all 31 site steps on v3 (30 run, 1 skipped)
and `check_site_features.py` / `check_secrets.py` print OK. Nothing committed; `BUILD` not bumped (phase 4).
`--list` shows each step's v3 script; the `V3_SCRIPT` / `V3_SKIP` tables in the driver are the map.

**New scripts** (originals untouched): `apply_study_links_v3` (new first step: upstream studies.json has no
record_id/doi/url; adds them by master order, year-checked; DOI from the v3 master, else the v2.1 site's
recovered DOI/URL by record_id: 54,247 DOIs, 4,376 URLs), `build_who_regions_v2` + `build_income_pubyear_v2`
(write `data/hee_analysis_master_v3_site.csv` / `hee_geo_long_v3_site.csv`, the v3 stand-ins for the v2_1 files;
**paper income rule FY(Y+1), no gap-filling**), `build_country_income_pubyear_v2`, `apply_review_eval_type_v2`
(NA type → "Unclear", as the R build), `build_daly_filter_v2`, `build_disease_gbd_data_v2`, `build_funder_filter_v2`,
`build_language_filter_v2`, `build_study_text_v2` (v3 titles/abstracts; 30 shards), `build_region_disease_themes_who_ee_v2`,
`build_glance_regions_who_v5` (same output file), `income_pubyear_figure_data_v2`, `build_gbd_figures_v2`,
`build_income_pubyear_figures_v3` (+ `_v4` equity line), `create_intervention_mix_v3`, `build_intervention_redesign_v4`,
`build_eval_type_figures_v2`, `build_authorship_figures_v2`, `build_denominator_audit_v3`, `build_research_burden_ratio_v3`,
`build_funder_scorecard_v4`, `build_funder_scorecard_absolute_v3`, `build_remaining_figures_reconciled_v3.R`,
`install_reconciled_figures_v2` (does not touch docs/v2, docs/v3, app.js, index.html), `build_wellcome_analysis_gbd_v6_v3data`,
`build_funder_figures_v3` (site funder bar + treemap only; v5 would also rewrite the hidden old Wellcome section),
`build_wellcome_analysis_gbd_v16`, `build_selection_flow_v3`, `topic_disease_map_v3.csv`, `v3_hooks/sitecustomize.py`.
`create_theme_rank_v2` skipped (exports only; superseded by Figure 4).

**Checks against the paper:** reviews 10,088 / originals 49,810; GBD-coded 49,681; Figure 4 base 31,080, 73.40% high
income, same 24 topics and counts; cost-utility 35.1% (2010) → 43.2% (2025); funders 15,153 (paper 15,172, known).

**Decisions taken in phase 3 (owner to confirm):**
- Income wording in every figure/caption: "classification published in July of the publication year"; the old
  Ethiopia/Venezuela gap-filling note is gone. Burden-year groups use the same rule (2023 → FY24; VEN keeps FY21).
- Theme rank = paper Figure 4 (12 per panel, keyword labels, "(n = …)", dashed overall shares).
- Method-stream figure: v3 types beyond the four (cost-minimisation, budget impact, cost of illness, None, NA) form an
  "Other or unclear type" band and count in type shares, as the paper's "other".
- `topic_disease_map_v3.csv` (Overview region panel): **draft**, 81 of 105 clusters mapped to the old disease
  vocabulary (procedure/setting topics left out, "Tobacco use" added). Owner to review.
- Selection flow: new `fig_selection_v3.svg` redrawn from manuscript Figure 1 (numbers hard-coded from the paper,
  every box checked to add up; included total and 4,680 / 5,543 reviews checked against data). `content.json` funnel
  rows and `paper01` text replaced. Old `fig_selection_reconciled.svg` kept.
- Wellcome: v16 = v14 with v3 inputs only (data line says "master v3"; page text otherwise identical apart from
  data-driven lists and one rank wording). Exported `wellcome_priority_themes-v3.11.html`; v3.9-final moved to
  `Archive/` (git mv); copied to `docs/figures/wellcome_priority_themes.html`; thumbnail re-shot. 24 reviewed
  Climate & Health records and 2 added-on-review records not in/qualifying on v3 are dropped (neither is in scope).
  **Phase 4 must update README "Read first", CLAUDE.md and the memory note (v3.11 on v3 data, built by v16).**

**Tracked outputs overwritten (git-recoverable):** `scripts/who_regions.csv`, `income_pubyear.csv`,
`country_income_pubyear.csv`, `region_disease_themes_who_ee.json`; docs/data core JSONs, drill, text shards,
figure_updates/figure_copy/content/denominator_audit; 60+ docs/figures files.

**Windows file locks:** freshly written files were intermittently locked by another process (Errno 22 / WinError
1224). The driver now runs Python steps with `scripts/v3_hooks/sitecustomize.py` (write-mode open() retries) and
reruns a step whose log shows a lock error. Close large data files in the editor while the driver runs.

**For phase 4 (wording/counts):**
- `figure_copy.json` overrides `figure_updates.json`: many keys still carry v2.1 titles/summaries/captions (theme rank,
  metric, equity, intervention mix/circles, authorship, scorecards…). Builders that only *print* captions (research
  burden ratio, both scorecards) have them in `exports/data_v3_check/logs/`; intervention circles' per-class counts
  are in `build_intervention_redesign_v3.log` (base 33,691).
- `content.json` section blurbs still say 41,657; `app.js` review fallback `{1856, 796, 667}`; index.html banner/87%.
- `dict.json` meta comes from the R build (e.g. `n_reviews` 5,268 by R's own rule): check what app.js reads.

**Owner review of phase 3 (30 Nov 2026):** income rule, Figure 4 theme rank, "other" band, selection flow and
Wellcome v3.11 accepted. Follow-ups done: the method-stream figure note and caption now list what "other or unclear"
holds (type unclear 1,183, cost-minimisation 739, budget impact 490, cost of illness 7; 2010–2025); the selection
flow keeps the paper's numbers but the map's visual style (blue steps with large numbers, grey "Label: number"
exclusion boxes). **Standing rule: figures match the paper's content, drawn in the map's own consistent style.**
**Open:** Overview region cards. Proposal: rank each region's top diseases by GBD cause (GBD codes, all 49,681
coded publications, no hand mapping) instead of `topic_disease_map_v3.csv` (draft covers 81/105 topics; 24 topics
are procedures/settings/methods, 11,151 publications, plus 9,200 unassigned). Awaiting owner decision.

**Decision (owner, 30 Nov 2026): Overview region cards' "Top three diseases" now use GBD causes** (as the manuscript's
regional description), not research topics. `scripts/build_region_disease_gbd_v3.py` replaces the topic-based step
(driver step `build_region_disease_themes_who_ee`; same JSON file and format): GBD level-3 causes from
`gbd_by_record.csv`; base = the region's disease-coded economic evaluations (reviews with no evaluation of their own
left out, as the rest of the card); a publication counts in every region it names; broader GBD groups stay in the base
but are not ranked. African Region HIV/AIDS 27% (manuscript: 27%). The glance builder's "?" note, bar label and footer
were rewritten to match. `scripts/topic_disease_map_v3.csv` is no longer used (kept; delete only with owner OK).
Note for phase 4: the live v2.1 card was topic-based too, so this is a method change worth a "Latest updates" line.

**Decision (owner, 30 Nov 2026): the map follows the manuscript's analysis rules.** Manuscript methods: publication-
level comparisons = single-country publications by income at publication (already done); **country-level population
and burden comparisons = one CURRENT income group per country, the same 154 countries (>= 1 million people, current
group, GBD DALYs), publication-country counts; cause comparisons = GBD level-2, unspecified labels excluded,
weights split equally across a publication's causes.** Note: the current draft uses World Bank income as primary and
health-system types only as a supplement (Appendix H), so the map keeping income groups matches the paper.
- New `scripts/hee_country_base_v3.py` (shared base). Reproduces the manuscript exactly: 154 countries; 41,569
  publication-country counts; ratios 0.17/0.16/0.56/4.32; 11.2/8.6/25.1/218.7 per 10 million; Figure 5 bases 24,525 /
  9,415 and every ratio quoted (transport 0.33/0.11, self-harm 0.14/0.07, mental 0.74/0.31, CVD 0.70/0.45, neuro
  0.60/0.43, MSK 0.65/0.43, LMIC maternal 0.57, skin 0.57, enteric 0.76, HIV 4.04); largest absolute gaps India,
  China, Nigeria; largest relative North Korea, Angola, Yemen; none for Eritrea, Mauritius.
- `build_gbd_figures_v3.py` (new copy): paper08 (= Figure 5), companion, trajectory, opportunity, transition on that
  rule; paper05 now single-country by income at publication. Driver step points to it.
- Edited in place before first commit (docstrings say so): `build_denominator_audit_v3` (deficit + inequality on the
  154 base, current colours; reach unchanged), `build_research_burden_ratio_v3`, `build_funder_scorecard_v4`,
  `build_funder_scorecard_absolute_v3` (also fixed: imported the old scorecard module), `build_income_pubyear_figures_v4`
  (equity burden line = LMIC share of DALYs in the 154 countries, current groups), `build_remaining_figures_reconciled_v3.R`
  (paper03, paper07, injustice, worldmap, dotmap colours: 154 base, current groups), `build_authorship_figures_v2`
  (single-country = master geo_scope; now 654/1,762/4,922/22,881 as the paper).
- Also checked against the paper from the rebuilt data/figures: 36,323 classified single-country publications; QALY
  5.9/18.7/39.8/42.0% and DALY 29.7/16.8/4.7/0.7%; pharmaceuticals 14.7/25.7/42.0/30.5% (32.0% overall); local author
  70.5/81.6/95.3/95.7%.
- Still different: funders 15,153 vs 15,172 (paper's no-funder rule not in the share). Reach-over-time figure has no
  manuscript counterpart (keeps per-year groups). Wording on screen (figure_copy titles/summaries, blurbs) is phase 4.

**Funder rule (owner + Lucas, 30 Nov 2026).** Lucas found the manuscript's rule (hsf/projects/hee/recalculate.py
l.62: trim + lowercase the whole `funders` field; `^(none\.?|n/?a\.?|not applicable\.?|no funding.*|nil\.?|-)$` or
empty = no funder): reproduces 15,172 / 44,726 exactly. It counted 20 "no funding" statements as funded ("not funded"
13, "no specific funding" 2, "No external funding" 2, "Self funded", "Self-funded part-time doctoral student", "not
available. No funding sources are listed."). **Owner fixed it here:** `scripts/funder_rule_v3.py` (NONE_FIXED) →
**15,152 with a funder / 44,746 without** ("Self-funded; University Medical Center Groningen" stays funded). Used by
`build_funder_filter_v2` (funders.json), `build_wellcome_analysis_gbd_v6_v3data` (funder figure + Wellcome page F).
Wellcome page re-exported as **v3.12** (visible text unchanged; embedded JSON/CSV carry the new total); v3.11 moved to
Archive/. Lucas informed so the manuscript uses the same rule (paper's 15,172 → 15,152; shares unchanged when rounded).
`key_numbers_manuscript_v1.py` still checks against the draft's 15,172 until the manuscript is updated.
**Funder rule, revised (owner, 30 Nov 2026):** self-funding counts as a funding source, as in Lucas's rule, so
"Self funded" and "Self-funded part-time doctoral student" stay funded (named "Self-funded" on the map, because the
name clean-up drops it as a placeholder). Only the 18 explicit "no funding" statements are added to the no-funder list.
**Result: 15,154 with a funder / 44,744 without** (supersedes 15,152 above). Wellcome page: union "funder identified"
1,066 → 1,067; re-exported as **v3.13** (v3.11, v3.12 in Archive/), thumbnail re-shot.

### Phase 4 (30 Nov 2026)

Nothing committed. `check_site_features.py` and `check_secrets.py` print OK; headless Chrome: site starts with no
console errors, footer 59,898. `BUILD` = `2026-11-30-data-v3` (app.js and index.html).

**Text and counts updated**
- `figure_copy.json`: captions of the 15 figures it alone captions now come from the v3 builders (method stream,
  decision time, the five authorship figures, funder bar, research-burden ratio and both scorecards from the logs:
  41,569 counts, current income group). Its captions for the 31 keys `figure_updates.json` overrides were synced too
  (it is the fallback if that file fails to load). Summaries: "three in ten" studies about low-income countries
  have no local author (was "a third"); author locations known for 83% (was 85%); Africa "a little over three in four";
  funders "about a quarter (25%)" (was 27%); absolute gaps "India, China and Nigeria"; glance v4 "studies" not
  "full economic evaluations". No v2.1 number, "1 January" or Ethiopia/Venezuela note is left in either file.
- `content.json`: re-indented as in git (a builder had saved it compact); glance tiles (59,898; 5,457 journals;
  QALY 32%; model-based 56%; single-country 61%), hero number, hidden section blurbs, and every gallery caption
  set to the caption the site shows.
- `app.js`: OA blurb 86%; review fallbacks v3 (4,680 / 5,543 / 135; review-only 10,088); DALY constants from
  `hee_outcomes_long.csv` (1,606 publications, 1,441 evaluations; other outcomes 40,835): the Overview DALY share
  shows 3% instead of "XX%"; evaluation-type card gains an "Other or unclear" row (cost-minimisation, budget impact,
  cost of illness, unclear, none), so its base is the paper's 49,810 and shares are 39.1 / 30.8 / 19.2 / 5.8 / 5.1%;
  funder card on v3 (below). `index.html`: banner "Revised November 2026 (59,898 studies)", OA 86%.
- README ("Read first", Latest updates, Current data, folder table), CLAUDE.md, AGENTS.md, the Wellcome report's
  "Start here" and the memory note now say: final design v3.9 (v14); current page v3.13 on v3 data, builder v16.
  `scripts/README.md` has a v3 section.

**Fixes found on the way**
- **Intervention circles restored.** `install_reconciled_figures_v2.py` had pointed `fig_intervention_map` at the R
  topic map (`fig_intervention_map_reconciled.webp`) and replaced its hand-written title/summary, undoing the circles
  design (commit fb5b82b). Restored `fig_intervention_circles_v3.webp` with its own text on v3 numbers (33,691
  single-country studies; 2,632 reviews with no own evaluation left out; pharmaceuticals 10,685; vaccines 42% L&MIC,
  devices 18%); the installer now skips that key (`KEEP`).
- **Authorship denominators.** The v3 affiliation file lists only the 49,990 publications with a known author
  location (v2.1 listed every study), so `build_authorship_figures_v2.py` printed "49,990 of 49,990". Fixed in place
  (denominators from the master): known for 49,990 of 59,898 (83%); 36,332 single-country publications.
- **Funder types (owner chose keyword rules):** new `scripts/classify_funder_types_v3.py` → 15,154 funded
  publications: government and multilateral 8,943 (59.0%), academic and non-profit 5,188 (34.2%), private 3,125
  (20.6%), unclassified 1,350 (8.9%; 3.9% have only unclassified funders). v2.1 hand split: 61.8 / 31.4 / 23.8 / 2.6.
  Rules are approximate; per-name result in `exports/data_v3_check/funder_types_v3.csv` (owner to skim). The card's
  help now says types come from keyword rules.

**For the owner (phase 5 or later)**
- Overview type card rounds shares to total 100.0% (largest remainder): cost-consequence shows 19.2%, the paper 19.3%.
- Overview "Reviews" card shows all 10,223 reviews (4,680 systematic + 5,543 other, as Figure 1); the paper's
  "10,088 reviews" excludes the 135 with their own evaluation. The card's help explains both numbers.
- Overview outcome card is "of economic evaluations" (QALY 36%, DALY 3%); the paper quotes all publications
  (QALY 31.5%, DALY 2.7%, QALY or DALY 34.0%). Unchanged design.
- Hidden old Wellcome section (`fig_wellcome_priorities.svg`, `wellcome_analysis.html`) text still mentions Climate &
  Health; hidden, left as is.


### Phase 5 (30 Nov 2026)

Checks only; nothing edited on the site, nothing committed. `origin/main` unchanged since the branch started (3298691).
- `check_site_features.py`: OK (8 features, BUILD `2026-11-30-data-v3` matches). `check_secrets.py`: OK, also with
  all 59 untracked new files staged temporarily (scripts, text shards 021–029, exports, plan).
- Headless Chrome (CDP, `docs/` served locally): 0 exceptions, 0 console errors, 0 failed/4xx requests. Footer
  59,898 · 30 November 2026. No XX/NaN/undefined on Overview, Explorer, Countries or any Thematic section. Every
  section and topic page opened: all images load (Topics 3+4, Methods 5, Geography 3+2 and 1 iframe, Gaps 6,
  Authorship 7, Funding 6, Trends 3, Wellcome iframe). No figure was flagged, so none was viewed.
- Largest new file 4.8 MB (text shard 029), well under Pages' 25 MB limit.
- **Waiting on the owner:** local preview, then OK to commit on `data-v3` and merge to `main` (deploys). Open
  owner items are listed under Phase 4 "For the owner" and the `funder_types_v3.csv` skim.
- **Rounding follows the paper (owner, 30 Nov 2026):** Overview evaluation-type and geographic-scope cards now round
  each share on its own (was largest remainder to total 100.0%). Cost-consequence 19.2% → 19.3% (9,589/49,810 =
  19.251%); the type shares now total 100.1%, and the card's help says so. Geographic scope unchanged (60.7/6.2/33.1).
  BUILD → `2026-11-30-data-v3b`; `check_site_features.py` OK. Browser re-test not run (denied); owner preview covers it.
- **Overview follows the manuscript (owner, 30 Nov 2026):** Reviews card = 10,088 standalone reviews (4,649
  systematic, 5,439 other; 16.8%), help explains the 135 and Figure 1's 10,223; QALY/DALY card on all studies
  (31.5% / 2.7%, one decimal); funder card = the paper's three named funders among 15,154 funded (NIHR incl. HTA
  1,755 = 11.6%, NSFC 665 = 4.4%, NIH full name 652 = 4.3%; paper 12/4/4%), keyword funder types dropped from the
  card (paper: "We did not code funders by type"; `classify_funder_types_v3.py` kept, unused). **Funder total: owner
  revised the manuscript to 15,154 (Teams), so site and paper now match.** BUILD → `2026-11-30-data-v3c`; features,
  secrets OK; headless Chrome: 0 errors, Overview shows 10,088 / 19.3% / 31.5% / 2.7% / 11.6%. README Latest updates.
