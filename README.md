# HEE evidence map — interactive

Static site for the health economic evaluation (HEE) evidence map, published at
<https://3ieimpact.pages.dev/hee/>. Plain HTML/JS served from `docs/`: no server, no build step.
**Anything pushed to `main` goes live.**

## Current figures, analyses and verification

Open [CURRENT_ANALYSES.md](CURRENT_ANALYSES.md) for the current figures, source code, population definitions and verification records. Superseded versions are consolidated in [Archive/](Archive/README.md). Required older code dependencies are listed in [the organisation report](methods/repository_organisation.md).

## KLD analysis: reference paper and handover resources

For colleagues reviewing or extending the Kullback-Leibler divergence (KLD) analysis in Figure 4:

- **Reference paper:** Schmallenbach et al. (2025), *Global distribution of research efforts, disease burden, and impact of US public funding withdrawal*, Nature Medicine. [Article and supplementary materials](https://www.nature.com/articles/s41591-025-03923-0).
- **Reference-paper data and code:** the authors' [Figshare deposit](https://doi.org/10.6084/m9.figshare.29401205), linked from the article's Data and Code availability statements. Their do-file plots their results but contains no KLD calculation; we recovered their method from their data and it matches ours ([method check](methods/figure4_schmallenbach_method_check_v1.md)).
- **Our analysis:** start with [Figure 4 decisions and reasons](methods/figure4_current_decisions.md) and [what has been checked](methods/analysis_verification.md). Rebuild with `python scripts/run_figure4_validation_v2.py` from the repository root, with the private inputs.

Our analysis uses its own population and choices: economic evaluations only, 22 causes in the main text and the paper's 16 in the appendix.

## Before you push

Several people push here, so it is easy to undo someone's recent design work (for example the
Overview cards' links) by editing an old copy of `docs/app.js`. To guard against that:

- **Once per clone**, turn on the shared git hook: `git config core.hooksPath .githooks`.
  Every push to `main` then runs `scripts/check_site_features.py` on what you are pushing and
  stops the push if a protected feature has gone missing, or if it would force-push over
  commits already on GitHub. A GitHub Action runs the same check after each push.
- `git pull` before you edit and before you push; edit `docs/app.js` and `docs/index.html` in
  place rather than pasting in a copy.
- Shipping a design feature others should keep? Add it to `FEATURES` in
  `scripts/check_site_features.py`. Removing one on purpose? Edit its entry in the same commit.
- **No keys in the repo.** Everything here is public, history included. Keep API keys (e.g.
  OpenRouter) in environment variables or a local `.env` (gitignored). The same hook runs
  `scripts/check_secrets.py` on every push, to any branch or remote, and stops it if something
  looks like a key, token, password or private key. `python scripts/check_secrets.py --history`
  scans every version ever committed (clean as of 3 Nov 2026). If a real key ever gets pushed,
  revoke it with the provider first; removing it from the repo does not undo the exposure.
- AI agents (Claude Code, Kilo, etc.) follow [CLAUDE.md](CLAUDE.md) / [AGENTS.md](AGENTS.md).

## Reader-facing text rules (checked 7 Dec 2026)

Everything readers see on the map (captions, Technical details, cards, the at-a-glance page, the Wellcome
page) was checked on 7 Dec 2026: all counts are on the v3b base (56,349 studies; no 59,898, 56,373 or 3,525),
and internal details were removed. Keep it that way:

- **No internal details in reader text:** no script or file names (`*.py`, `*.csv`, `scripts/`), no dataset or
  builder versions, no build, coding or receipt dates ("Data as of ...", "received ..."), no "analysis master",
  "team GBD coding", "manuscript rule", "the manuscript's", "current manuscript", "sense check" (say "additional
  eligibility and scope checks", as in manuscript Figure 1), or pipeline terms ("website list", "override",
  "flag", "unreached"). Search dates (27 July–3 August 2026), the World Bank FY example and the access dates of
  cited web pages are fine.
- **Income abbreviations:** LMICs = lower-middle income only; the whole low- and middle-income group is
  **L&MICs**, always plural (no single country is both low and middle income), e.g. "L&MICs' share of studies".
  Manuscript Figure 2's title still says "LMIC share" because it is part of the paper's figure image.
- **Denominators match the manuscript:** country comparisons use the 154 countries with at least one million
  people, an income group and GBD 2023 DALYs (152 with a study); the Overview country card uses this base.
- **Where the wording lives:** caption files (`docs/data/figure_copy.json`, `figure_updates.json`,
  `content.json`) are rewritten by builders, so wording rules are in `scripts/clean_map_wording_v2.py` (add new
  rules there; v1 is superseded and refuses to run). After running any builder on its own, run
  `HEE_BASE=v3b python scripts/clean_map_wording_v2.py --render`; `rebuild_v3_v2.py` does this as its last step.
  Wellcome page: builder v19 or later. Funder filter: `build_funder_filter_v3.py` (HTML entities decoded).
- **Guarded on every push:** `check_site_features.py` fails if these phrases come back in the caption files,
  the at-a-glance page or the Wellcome page, or if the reader fixes in `docs/app.js` are undone (KLD definition,
  funder-types caption, summaries not repeating titles, download name without a date). It prints the fix.

## Read first: Wellcome priority themes page (standalone export)

**Final design: v3.9 (agreed by the owner on 30 Nov 2026). Design, wording and scope are final.**
**Current page: v3.18** (7 Dec 2026), the v3.9 design with the owner-requested Wellcome Trust naming, rebuilt on the HEE v3b data (56,349 publications; see
[methods/sense_check_v3b.md](methods/sense_check_v3b.md); v3.13 on v3 data, 59,898, is archived) with
`scripts/build_wellcome_analysis_gbd_v19.py` (v16 with the requested naming update and reader-facing source text; data from
`build_wellcome_analysis_gbd_v6_v3data.py` and the funder rule in `scripts/funder_rule_v3.py`).
`exports/wellcome_themes_standalone_2026-11-25_v3/wellcome_priority_themes-v3.18.html` is the only page in that
folder; every other version (v2, v3–v3.10, v3.9-final on v2.1 data, v3.13 on v3 data, v3.14 on the first v3b base, and v3.11–v3.12, same-day v3 builds superseded by
funder-rule fixes) is in `Archive/exports/wellcome_priority_themes/`. v3.10 only removed the "About the thematic mapping" link from the
top banner; the final design keeps that link, so v3.10 is superseded.
It follows `wellcome_dashboard_v3_spec.md` in the same folder. The full record of what was decided and why is in
`wellcome_dashboard_v3_report.md` in that folder. Read its "Start here" section before changing anything.

**On the live map:** the same page is the last section of Thematic analysis ("Wellcome priority themes"), shown
in a frame. Files: `docs/figures/wellcome_priority_themes.html` (byte-identical copy of the final export) and
`docs/figures/fig_wellcome_priority_themes_thumb.png` (card thumbnail, a headless-Chrome screenshot of the page top).
Code: `WELLCOME_FINAL_SECTION` in `docs/app.js`, guarded by `scripts/check_site_features.py`. The older v5 page
(`docs/figures/wellcome_analysis.html`, content.json's "Wellcome priority themes" section, which still has
Climate & Health) and the Overview's Wellcome card stay hidden; do not unhide them.

**Rebuild (never edit the HTML by hand):**

```
# Set HEE_BASE=v3b before building.
python scripts/build_wellcome_analysis_gbd_v19.py
python scripts/export_wellcome_standalone_v3.py --build exports/wellcome_themes_v19_build --out <new file name>
```

The export refuses to overwrite an existing file. Only change the page if the owner asks: copy the **v19** builder
to `_v20.py`, change the copy, export to a new file name, archive the previous page, and replace
`docs/figures/wellcome_priority_themes.html` with the new export (then bump `BUILD`). Earlier pages and their
builders are listed in the report.

Naming rule (owner, 2 Dec 2026): use **Wellcome Trust**, or **WT** in compact labels after defining it.
Burroughs Wellcome Fund remains a separate funder. v3.16 added the naming; v3.17 (4 Dec) removed dataset and
script versions from reader-facing source text; v3.18 (7 Dec) also dropped the internal file name and the
receipt and build dates from the Sources line. Earlier pages are archived; counts and scope are unchanged.

**Decisions already made. Do not undo them without agreement:**

- **One rule for every funder: GBD codes only.** No title or abstract screening adds publications to a theme.
  - The 17 Wellcome-funded studies "added on review" in v2 are excluded on purpose. Only Wellcome-funded studies
    were screened, so other funders' studies were not identified the same way.
  - Do not bring back `REVIEW_ADDED`, the ◆ markers or the toggle.
- **Climate & Health is excluded** from every displayed figure. It was identified by keywords, not GBD codes.
- **Infectious Diseases = the four focus areas on Wellcome's Infectious Disease page** (https://wellcome.org/our-priorities/infectious-disease):
  - Tuberculosis → GBD Tuberculosis.
  - Cholera → GBD Diarrheal diseases. This is a deliberately kept broad proxy: GBD has no cholera cause.
  - Vector-borne diseases → read as the whole category, not only the named examples. The GBD causes are malaria,
    dengue, leishmaniasis, schistosomiasis, Chagas disease, lymphatic filariasis, onchocerciasis, Zika, yellow fever
    and African trypanosomiasis. All ten are in the WHO "Vector-borne diseases" fact sheet table
    (https://www.who.int/news-room/fact-sheets/detail/vector-borne-diseases).
  - Drug-resistant infections → no GBD code; stated as not representable.
  - Mixed GBD codes stay excluded even though they contain some vector-borne diseases: encephalitis, other
    neglected tropical diseases, other unspecified infectious diseases.
  - Other infectious causes (HIV/AIDS, lower respiratory infections, COVID-19 etc.) are not in the theme.
- **Mental Health = Wellcome's focus on anxiety, depression and psychosis** (https://wellcome.org/our-priorities/mental-health; Mental Health
  Award call text):
  - GBD causes: anxiety disorders, depressive disorders, schizophrenia, bipolar disorder.
  - Not included: other mental disorders, substance use disorders, or "Mental disorders" with no specific condition.
  - **PTSD/OCD:** some are coded to "Other mental disorders", so they are not captured. The user decided
    (27 Nov 2026) **not** to add "Other mental disorders". The inconsistency is only noted on the page. A recode
    would have to happen in the shared GBD coding, for all funders, with team approval.
  - All ages are included. Do not add wording about young people.
- **Page wording required by the spec:** the introductory text and the interpretive note under the coverage bar.
  Use neutral terms ("captured / not captured by the thematic mapping"). Never say "outside Wellcome's priority
  themes" or "non-priority".
- **Trend chart:** line charts only. The annual view has a fixed 0–100 axis with ticks at 0/30/60/90; the
  cumulative view has its own axis; 2026 is drawn as a partial year.
- **The builder refuses to finish** if a count check fails, if the crosswalk table's GBD codes differ from the
  codes that define the themes, or if "Climate", "◆" or "added on review" appears outside the technical note.
- **No list of uncaptured Wellcome-funded publications on the page (v3.6, user decision).** The old
  "Other Wellcome-funded HEE publications" list grouped them by title keywords. That suggested they belonged in
  the themes and hid the comparability reasons for not mapping them. Do not bring it back, and do not add any
  other topic grouping of uncaptured publications. The coverage bar gives the count; the CSV lists them
  ungrouped, with their GBD codes.
- **Tone (v3.8, user decision).** The technical note, the crosswalk and the theme criteria present the mapping
  as the closest match possible with GBD codes, with known limitations stated openly. Do not reintroduce wording
  that implies the team mapped wrongly, such as "overly broad proxy", "partial fit", "flagged for a coding fix",
  "not reviewed publication by publication" or "may miss relevant publications". The badges read "Direct match",
  "Closest code", "Full category" and "Not a GBD category".
- **Visual design (v3.9).** Cool page background, each section on a white card, a violet gradient header band,
  headline figures as tinted tiles, violet accents on section headings, cool greys (not identified #E3E4EC;
  multi-country/unavailable #CDD3DD) and a light fill under the trend line. Theme tabs open with a two-line
  summary; the detail stays in "Definition and matching criteria". Keep this look unless the owner asks to
  change it. The top banner keeps the "About the thematic mapping" link; v3.10, which removed it, is superseded.
- **Look and downloads (v3.5):**
  - Colours were checked with a palette validator: Wellcome #5530C8, other funders #B9A6F2, not identified
    #E2DFE8; high-income #0B7FA3, low- and middle-income #E5793A, other #D8D2C6. Re-validate if you change them.
  - Downloads: Wellcome-funded publications (CSV, all 174, with DOI links), funder counts by theme (CSV),
    all figures (JSON) and the page as an image (PNG).
  - Titles link to their DOI, because the master's `url` field is empty for these records.
  - The technical note is deliberately short; keep it that way.

**Still open** (listed in the report):
- Optional: save a local copy of the Mental Health Award call page (not for git). Its scope text is in the folder
  as a .txt file, and its URL is in the report.
- The PTSD/OCD coding fix in the shared GBD coding, which needs team approval.

## Latest updates

Newest first; add a line here when you push something colleagues should know about.

- **7 Dec 2026: reader-text guard.** `check_site_features.py` (run on every push) now fails if internal details
  come back into the site's captions, the at-a-glance page or the Wellcome page ("manuscript rule", "sense check",
  "Data as of", script names, singular "L&MIC" and similar; entries can now list `forbids`). If it fails after you run a
  builder, run `HEE_BASE=v3b python scripts/clean_map_wording_v2.py --render`. `clean_map_wording_v1.py` now refuses
  to run (superseded).
- **7 Dec 2026: L&MICs is plural.** No single country is both low and middle income, so chart labels use the plural:
  "L&MICs' share of studies" (narrowing-gaps chart) and "Toward high income / Balanced / Toward L&MICs" (disease-focus
  colour key). Rules in `scripts/clean_map_wording_v2.py`.
- **7 Dec 2026: reader-facing text check.** Every visible text on the map was checked against the v3b data and
  for internal details. No outdated counts were found. Removed from what readers see: a script name (funder types
  caption), "(manuscript rule for ...)" and "the manuscript's" in captions, bare CSV file names, pipeline terms in
  the country-reach caption, "sense check" (now "additional eligibility and scope checks", as in manuscript
  Figure 1), the build-date badge on the at-a-glance page ("Data as of ..."; now "Searches run July–August 2026")
  and the internal file name and dates in the Wellcome page's Sources line (page v3.18, builder v19). "L&MIC"
  replaces "LMIC" where the whole low- and middle-income group is meant (two chart labels redrawn). The Overview
  country card uses the manuscript's 154-country base (152 with a study; protected in `check_site_features.py`).
  Explorer funder filter: names with HTML entities are no longer split (`build_funder_filter_v3.py`; totals
  unchanged). Figure 4 summary defines KLD; summaries identical to the title are no longer printed twice; the
  disease-focus chart's colour key no longer overlaps a label; the study download is named without a build date.
  Wording rules: `scripts/clean_map_wording_v2.py` (run by `rebuild_v3_v2.py`). Not changed: manuscript Figure 2's
  title ("LMIC share is increasing") is part of the paper's figure.
- **6 Dec 2026: Figure 4 appendix version and documentation.** The 16-cause appendix figure (Figure S2) also shows
  Schmallenbach et al.'s published KLD for all life science and medical literature (`plot_figure4_v8.py`,
  checked by `verify_figure4_render_v3.py`). Their method was recovered from their replication data and matches
  ours; key facts were checked by hand by the owner. Tracked-change manuscript and appendix drafts are with the
  owner (not in git). The Figure 4 notes in `methods/` now give the reason for each decision. See
  [figure4_current_decisions.md](methods/figure4_current_decisions.md).
- **4 Dec 2026: reader wording review.** Clarified income groups, research-focus and threshold-reporting descriptions; removed obsolete manuscript figure references, repeated definitions and design history. The wording pass is reproducible with `HEE_BASE=v3b python scripts/clean_map_wording_v1.py --render`.
- **4 Dec 2026: simplified reader-facing labels.** Removed internal dataset and script versions from map captions, the selection-flow footer and the Wellcome Trust page. Counts, methods and internal provenance are retained.
- **4 Dec 2026: corrected the research topic map image to v3b.** Installed the existing v3b rebuild: 56,349 studies and 34,706 single-country studies with known publication-year income. The image now agrees with its webpage caption.
- **4 Dec 2026: Manuscript figures.** The four main manuscript figures (Figure 1 selection flow, Figure 2 v7, Figure 3 v5, Figure 4 22 causes with its weighted view) are the first Thematic analysis section, with a full-width card at the bottom of the Overview figure cards. Images are webp copies in `docs/figures/manuscript_fig*.webp`; copy in `PAPER_FIGURES_SECTION` in `docs/app.js`. Replace them only with new exports of the manuscript figures.
- **3 Dec 2026: repository organisation.** Superseded figure packages, scripts and methods are consolidated under `Archive/`. Current manuscript outputs remain in their existing latest folders. Figure 2 source tables and its map boundary asset now live in `exports/manuscript_figure2_v5/source_data/`. See `CURRENT_ANALYSES.md` and the organisation/verification records in `methods/`.
- **3 Dec 2026: all current KLD figures use economic evaluations only**, excluding standalone reviews.
  Figure 4 keeps 22 causes main and 16 supplementary, with annual 2010–2023 curves and companion views
  showing publication-weighted mean annual KLD. The map displays these current analyses instead of the
  archived October replication. Rebuild with `python scripts/run_figure4_validation_v2.py`.
- **2 Dec 2026: Figure 4 consolidated and validated.** The team chose 22 causes for the main figure and 16 for the
  appendix. Earlier Figure 4 scripts and specs are archived. See
  [figure4_current_decisions.md](methods/figure4_current_decisions.md).
- **2 Dec 2026: Wellcome Trust naming.** Priority-themes page v3.16 (builder v17) uses Wellcome Trust throughout,
  with WT in compact count labels. Counts and scope are unchanged; the embedded page and thumbnail match.
- **1 Dec 2026: sense-check update, 56,349 studies.** 24 reviews that also report their own evaluation but have no
  evaluation type (shown as 0.1% "other or unclear") are now also excluded under R2, by owner decision
  (3,549 flagged; 46,261 evaluations; 10,088 standalone reviews). Site rebuilt; the evaluation-type card no longer
  has an "Other or unclear" row, the Explorer no longer offers types with no studies (cost-minimisation, budget
  impact, cost of illness), the evaluation-type stream figure drops its empty band (`build_eval_type_figures_v3.py`),
  Wellcome page v3.15. Details: methods/sense_check_v3b.md.
- **1 Dec 2026: funder types are back.** Removed in the v3 rebuild to match an older draft; restored at the SME's
  request and confirmed with Lucas. The
  Overview funder card shows funder types again (government and multilateral 60.6%, academic and non-profit 32.1%,
  private companies 20.3%, unclassified 8.8% of 14,570 studies with a funder; shares overlap), and Research funding
  has a new figure, funder types by income group (`fig_funder_types_v1.svg`, `FUNDER_TYPES_FIGURE` in app.js).
  Classification: the 30 Nov keyword rules plus hand corrections for public funders
  (`scripts/classify_funder_types_v4.py`, run with `HEE_BASE=v3b`; figure: `build_funder_types_figure_v1.py`).
- **1 Dec 2026: the live map is rebuilt on v3b (56,373 studies).** Every figure, card and download now leaves out the
  3,525 records flagged by the sense check. Run builders with `HEE_BASE=v3b` (`scripts/hee_paths_v3.py` then reads
  `data/v3b/`, made by `scripts/make_v3b_share.py`). New: the selection flow has a sense-check box
  (`build_selection_flow_v4.py`, `fig_selection_v3b.svg`); hand-written captions carry the v3b numbers
  (`scripts/update_figure_copy_v3b.py`); Wellcome page v3.14. The manuscript is being updated to match;
  v3 vs v3b numbers: `exports/data_v3_check/old_vs_new.md` (v3 outputs kept in `exports/*_v3snapshot_20261201/`, local).
- **1 Dec 2026: v3b analysis base (56,373 studies) after a sense check.** 3,525 of the 59,898 v3 records are flagged and left out of analyses, the manuscript and the map: 2,245 with an unconfirmed eligibility check, 1,189 with no usable evaluation type, 1,303 of types the paper excludes (cost-minimisation, budget impact, cost of illness); records meeting more than one rule counted once. Flagged, not deleted: `data/hee_analysis_master_v3b.csv` (made by `scripts/sense_check_v3.py`), read with `scripts/hee_paths_v3b.py`. The site and manuscript are not rebuilt yet. Details: [methods/sense_check_v3b.md](methods/sense_check_v3b.md).
- **30 Nov 2026: research topic map is its own figure.** On Topics & diseases → "What the research covers", right
  after the intervention circles: `fig_intervention_map_reconciled.webp`, the v3 topic-model map of all 59,898
  studies coloured by intervention type. Added via `TOPIC_MAP_FIGURE` in `docs/app.js` (protected in
  `check_site_features.py`); replaces the pop-up tab added earlier the same day.

- **30 Nov 2026: site moved to HEE dataset v3 (59,898 publications).** Every site figure, data file and caption
  was rebuilt from the v3 share (`data/`, gitignored) and now matches the manuscript's v3 numbers and analysis
  rules. Plan and findings: `methods/data_update_v3_plan.md`; driver `scripts/rebuild_v3_v2.py` (`--list` maps
  each step to its v3 script). Method changes: income at publication = the World Bank classification published
  in July of the publication year, with no gap-filling; country-level burden and population comparisons use each
  country's current income group (154 countries with at least 1 million people, a current group and GBD DALYs);
  the theme-rank figure is the manuscript's Figure 4; the Overview region cards rank GBD causes, not research
  topics; evaluation-type charts and the Overview card show an "Other or unclear" type; the selection flow follows
  the manuscript's Figure 1. The funder rule is in `scripts/funder_rule_v3.py` (15,154 publications with a funder).
  The Wellcome priority themes page is v3.13 (same design and wording, v3 data). The intervention circles figure
  stays the site's figure (an R step had replaced it with the old topic map; `install_reconciled_figures_v2.py`
  now leaves it alone). Overview cards follow the manuscript: shares rounded each on its own (cost-consequence
  19.3%); Reviews = the 10,088 standalone reviews (4,649 systematic, 5,439 other; 16.8%); QALY/DALY shares of all
  studies (31.5% / 2.7%); the funder card shows the paper's three named funders (NIHR incl. HTA 11.6%, NSFC 4.4%,
  NIH 4.3% of 15,154 funded) instead of keyword-coded funder types, which the paper does not use.

- **30 Nov 2026: Wellcome priority themes is final (v3.9) and on the live map.** The owner chose v3.9 (builder
  v14) as the final design and wording; v3.10 is superseded and archived. The page is now the last Thematic
  analysis section ("Wellcome priority themes"), shown in a frame from `docs/figures/wellcome_priority_themes.html`.
  Protected in `check_site_features.py`. The old v5 Wellcome section and Overview card stay hidden. See "Read first" above.

- **25 Nov 2026: Wellcome standalone page, v6.** The 17 studies added on review are now counted in their
  themes and marked ◆ in the theme lists, and the Technical details have been rewritten. See "Read first"
  above. New scripts: `build_wellcome_analysis_gbd_v6.py` and `export_wellcome_standalone_v2.py`. The
  2026-10-21 standalone export was removed, and the live map is unchanged.

- **23 Oct 2026: Explorer HALY filter opens on All again.** Since 21 Oct the HALY type filter had no "All"
  option, so the Explorer opened (and reset) on No HALY: 22,095 studies, 0% using a QALY, and the CSV
  download held only those. "All" is back as the default (41,610 studies, 44% QALY).
- **23 Oct 2026: DOIs in the Countries study lists.** Clicking a cell in a country profile lists its studies;
  each now shows "DOI: …" linked to doi.org, or "Publication link: …" when there is no DOI (39,173 DOIs and
  2,270 web links; 99.6% of studies). Helper: `studyReference` in `docs/app.js`.
- **23 Oct 2026: Progress bar for "Download filtered studies (CSV)".** Shows MB loaded and percent while the
  titles and abstracts load (about 90 MB for all studies), then "Building the CSV file…".
  `docs/data/text/index.json` now lists each chunk's size; `scripts/build_study_text.py` writes them.
- **23 Oct 2026: Overview cards on Thematic analysis pages.** Authorship & access, Geography, Methods & metrics
  and Research funding open with their Overview card(s) above the figures. One map (`TILE_THEME` in
  `docs/app.js`) drives both the Overview card links and these cards.
- **23 Oct 2026: Overall QALY and DALY shares in "How health benefits are measured differs by country
  income".** Footer and caption now say 43.6% of all 41,610 studies report a QALY and 3.4% a DALY (income rows:
  27,897 single-country studies). Same all-records base as the manuscript (46.9% QALY or DALY), reviews
  included; keep the two in step if the manuscript changes. Figure: `fig_metric_pubyear_v2.webp`.
- **23 Oct 2026: Methods folder and Wellcome review files added to Git.** `methods/README.md` (where each
  analysis's code and outputs live; GBD coding record and reference tables), `scripts/export_wellcome_audit.py`
  and `scripts/export_wellcome_standalone.py`, and their outputs in `exports/` (Wellcome audit workbook,
  standalone Wellcome page, Infectious Diseases scope candidates for review).

- **22 Oct 2026: Income and region groupings made consistent.** Country-level views and figures (one dot or bar
  per country, all years pooled) now give each country the World Bank group most of its studies were published
  under, matching the publication-year rule used for studies (zero-study countries: the group held in most years
  2010–2026). Built by `scripts/build_country_income_pubyear.py` (`income_pub` in `countries.json`). "Model use
  across regions" now uses WHO regions. Figure captions corrected; the equity-trend burden line is now computed
  (85%, World Bank groups at the 2023 burden year) instead of a hardcoded 83%. New versioned scripts:
  `build_remaining_figures_reconciled_v2.R`, `build_funder_scorecard_v3.py`, `build_funder_scorecard_absolute_v2.py`,
  `build_research_burden_ratio_v2.py`, `build_denominator_audit_v2.py`, `build_income_pubyear_figures_v2.py`.

- **22 Oct 2026: Explorer download now has every title, plus abstracts.** "Download filtered studies" used
  to leave titles blank for the ~11,000 studies naming no country (titles came from the per-country files).
  It now reads the title and abstract of all 41,610 studies from `docs/data/text/` and adds an `abstract`
  column. Code: `scripts/build_study_text.py` (rerun when the master or `studies.json` changes).
- **22 Oct 2026: HALY type filter.** Bubbles are No HALY, Any HALY, QALY only, DALY only, and Both QALY
  and DALY; "only" now excludes studies reporting the other measure.

- **21 Oct 2026: Wellcome page, version 5.** Opens with "The three themes at a glance" (publications matching
  the themes → funder identified → Wellcome-funded, with each step's split by theme), then all 174
  Wellcome-funded publications (112 in the themes, 62 outside). Mental Health covers all mental health, with
  Wellcome's stated focus (anxiety, depression, psychosis) shown as a sourced subset; details sit behind "?"
  marks and collapsible sections. Code: `scripts/build_wellcome_analysis_gbd_v5.py`.
- **21 Oct 2026: "No funder identified" wording across the map.** Funders come from Crossref metadata, so a
  publication without one may still report funding in its full text; the site now says so (Explorer filter,
  Overview card, glance infographic, funder figures). The general top-funders chart is redrawn on the 41,610.

- **21 Oct 2026: Wellcome priority themes page redesigned.** View it at
  <https://3ieimpact.pages.dev/hee/figures/wellcome_analysis.html> (the section is still hidden in the
  map's menus). Built on the v2.1 master (41,610) with publication-year income; shows funding
  reporting explicitly, and Wellcome's share uses publications that report a funder. Code:
  `scripts/build_wellcome_analysis_gbd_v4.py` (v3 has the same data in the old layout; v2 archived).
- **21 Oct 2026: Infectious Diseases scope candidates.** `scripts/build_infectious_candidates.py` lists
  hepatitis, vaccine and antimicrobial-resistance publications that GBD codes outside the infectious
  theme. The scope decision is pending; theme counts are unchanged.
- **21 Oct 2026: Old site builds unpublished.** `docs/v1`–`v3` moved to `Archive/site_builds/`.
- **20 Oct 2026: Wellcome-funded publications by year** figure in `exports/wellcome_by_year_2026-10-20/`.
- **20 Oct 2026: Repository tidied.** Every script is indexed by purpose in
  [scripts/README.md](scripts/README.md); superseded scripts are in `Archive/scripts/`, older exports
  in `archive/exports/`.

**Current data: HEE dataset v3b, 56,349 included publications** (2010–2026): 46,261 economic evaluations
(including 111 reviews that also report their own evaluation) and 10,088 standalone reviews. It is the v3 base
(59,898) minus 3,549 records flagged by the sense check, read with `read_master()` from `scripts/hee_paths_v3b.py`
([methods/sense_check_v3b.md](methods/sense_check_v3b.md)). Diseases are coded to GBD 2023 causes. The manuscript
and the map use the same 56,349. The earlier v2.1 data (41,610) is kept in `data/raw/` so the old site can still
be rebuilt.

| Folder | What it holds | Published? |
|---|---|---|
| `docs/` | the website: `index.html`, `app.js`, `styles.css`, `data/*.json`, `figures/` | yes |
| `scripts/` | the scripts that build `docs/data`, `docs/figures` and the manuscript figures; index in [scripts/README.md](scripts/README.md) | no |
| `exports/` | manuscript figure outputs (current ones listed in [CURRENT_ANALYSES.md](CURRENT_ANALYSES.md)), dated outputs and review records | no |
| `methods/` | decisions, verification and method notes; index in [methods/README.md](methods/README.md) | no |
| `Archive/` | superseded scripts, methods, outputs and the earlier site builds; see [Archive/README.md](Archive/README.md) | no |
| `tests/` | tests for the denominator audit, review screening and Wellcome analysis | no |
| `data/` | the HEE v3/v3b share (master, geo, GBD, outcomes, affiliation, topic files) and World Bank / GBD / IHME lookups; `data/raw/` holds the v2.1 inputs; all git-ignored, ask the team for a copy | no |

After changing `docs/app.js` or any file in `docs/data/`, update `BUILD` at the top of `app.js` and
the matching `?v=` in `docs/index.html`, so browsers fetch the new files instead of cached copies.

Runtime dependencies are pinned jsdelivr CDNs (plotly.js-dist-min 2.35.2, tom-select 2.3.1,
noUiSlider 15.8.1) and Google Fonts (Newsreader, Inter); html2canvas 1.4.1 is bundled in
`docs/vendor/`.

The sister map for health financing functions is
[suvarnapande/hff-landscape](https://github.com/suvarnapande/hff-landscape)
(<https://3ieimpact.pages.dev/hff/>). Studies in both maps (about 1,870) are counted in each map
on its own; never add the two totals.
