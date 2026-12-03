# Old ver: HEE evidence map — interactive

> Archived historical material. Use CURRENT_ANALYSES.md at the repository root for current entry points. Paths and decisions below describe the earlier version.

Static site for the health economic evaluation (HEE) evidence map, published at
<https://3ieimpact.pages.dev/hee/>. Plain HTML/JS served from `docs/`: no server, no build step.
**Anything pushed to `main` goes live.**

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

## Read first: Wellcome priority themes page (standalone export)

**Final design: v3.9 (agreed by the owner on 30 Nov 2026). Design, wording and scope are final.**
**Current page: v3.16** (2 Dec 2026), the v3.9 design with the owner-requested Wellcome Trust naming, rebuilt on the HEE v3b data (56,349 publications; see
[methods/sense_check_v3b.md](methods/sense_check_v3b.md); v3.13 on v3 data, 59,898, is archived) with
`scripts/build_wellcome_analysis_gbd_v17.py` (v16 with the requested naming update; data from
`build_wellcome_analysis_gbd_v6_v3data.py` and the funder rule in `scripts/funder_rule_v3.py`).
`exports/wellcome_themes_standalone_2026-11-25_v3/wellcome_priority_themes-v3.16.html` is the only page in that
folder; every other version (v2, v3–v3.10, v3.9-final on v2.1 data, v3.13 on v3 data, v3.14 on the first v3b base, and v3.11–v3.12, same-day v3 builds superseded by
funder-rule fixes) is in its `Archive/` subfolder. v3.10 only removed the "About the thematic mapping" link from the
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
python scripts/build_wellcome_analysis_gbd_v17.py
python scripts/export_wellcome_standalone_v3.py --build exports/wellcome_themes_v17_build --out <new file name>
```

The export refuses to overwrite an existing file. Only change the page if the owner asks: copy the **v17** builder
(not v15) to `_v18.py`, change the copy, export to a new file name, archive the previous page, and replace
`docs/figures/wellcome_priority_themes.html` with the new export (then bump `BUILD`). Each earlier page has its own builder (v3.1 → v7, v3.2 → v8, v3.3 → v9, v3.4 → v10, v3.5 → v11, v3.6 → v12, v3.8 → v13 (v3.7 was an intermediate draft), v3.9 → v14 (final design, v2.1 data), v3.10 → v15 (superseded), v3.11–v3.13 → v16 (v3 data);
v7 was edited after building v3, so v3 itself cannot be rebuilt exactly).

Naming rule (owner, 2 Dec 2026): use **Wellcome Trust**, or **WT** in compact labels after defining it.
Burroughs Wellcome Fund remains a separate funder. v3.15 is archived; v3.16 changes naming only.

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
  change it. The top banner has no "About the thematic mapping" link (removed in v3.10 at the owner's request).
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

### History: v2 page (superseded by v3; kept for reference)

The notes below describe `Archive/wellcome_priority_themes-v2.html` (built with v6), which is kept unchanged. **v3 reversed
several of these choices on purpose** (the 17 review additions, Climate & Health and broad Mental Health). Do not
restore them from these notes.

v2 page: `Archive/wellcome_priority_themes-v2.html` (renamed from `wellcome_priority_themes.html`).

- **Build it from the scripts, never by hand.** Run `python scripts/build_wellcome_analysis_gbd_v6.py`, then
  `python scripts/export_wellcome_standalone_v2.py`. v6 writes only to `exports/wellcome_themes_v6_build/`
  (git-ignored), and the export goes to a new dated folder; neither touches `docs/`. Do not rebuild the
  standalone with v5 or `export_wellcome_standalone.py`: that brings back the old wording and drops the
  additions below.
- **17 studies added on review are counted in the themes.** These are Wellcome-funded publications that GBD
  codes to another condition, judged from title and abstract to fit a theme: 13 Infectious Diseases
  (antimicrobial stewardship, 4 HPV vaccine, 5 hepatitis C, 2 Group B strep vaccine, AIMS antibiotic
  prophylaxis), 1 Mental Health (MENISCUS), and 3 Climate & Health (palm-oil tax, red-meat tax, walking to
  work; sub-area "Mitigation with health co-benefits"). They are listed by record ID, with a reason for
  each, in `REVIEW_ADDED` in the v6 script. Totals: Infectious 6,346, Mental Health 1,913, Climate 105.
  129 Wellcome-funded publications are in the themes and 45 are beyond them (previously 112 and 62).
- **One integrated view, no toggle.** The ◆ marker appears only beside those 17 titles in each theme's
  "What the N publications cover" lists, with a hover note giving their GBD code and the reason. In
  Infectious Diseases and Mental Health they form an "Added on review (GBD codes another condition)" group.
  There is no ◆ note on the theme cards. A toggle version exists (`--toggle`) but was not chosen.
- **Technical details and sources** uses the wording agreed on 25 Nov 2026:
  - the funding share sentence ("Funding is recorded for X% of the current evidence base");
  - a shorter World Bank income sentence;
  - "Theme mapping." as its own heading, then one paragraph each for Infectious Diseases, Mental Health,
    HPV/hepatitis C classification and Climate & Health;
  - one ◆ "Added on review" line, which notes that other funders' publications were not reviewed this way.

  The old "Source: …" paragraph and the paragraph on how themes were defined were removed on purpose.
- Only Wellcome-funded publications were reviewed for additions, so Wellcome's theme counts are not
  directly comparable with other funders'. Keep that caveat if the page changes.
- **The live map is unchanged.** `docs/figures/wellcome_analysis.html` is still the v5, GBD-only page, which
  matches the manuscript. Changing the live page is a separate decision.

## Latest updates

- **3 Dec 2026: all current KLD figures use economic evaluations only**, excluding standalone reviews.
  Figure 4 keeps 22 causes main and 16 supplementary, with annual 2010–2023 curves and companion views
  showing publication-weighted mean annual KLD. The map displays these current analyses instead of the
  archived October replication. Rebuild with `python scripts/run_figure4_validation_v2.py`.


- **2 Dec 2026: Figure 4 consolidated and validated.** Current KLD-axis figures: 22 causes main, 16 appendix.
  Use [the handoff](methods/figure4_current_decisions.md) and `python scripts/run_figure4_validation_v2.py`.
  Earlier Figure 4 scripts/specs/presentations are archived and labelled OLD.

- **2 Dec 2026: Figure 4 main/appendix decision.** The team chose 22 causes as main and 16 as appendix.
  Current instructions and figure locations: [Figure 4 handoff](methods/figure4_current_decisions.md).

- **2 Dec 2026: Wellcome Trust naming.** Priority-themes page v3.16 (builder v17) uses Wellcome Trust throughout,
  with WT in compact count labels. Counts and scope are unchanged; the embedded page and thumbnail match.

Newest first; add a line here when you push something colleagues should know about.

- **1 Dec 2026: sense-check fix, 56,349 studies.** The sense check missed 24 reviews that also report their own
  evaluation but have no evaluation type (they showed as 0.1% "other or unclear"); they are now excluded under R2
  (3,549 flagged; 46,261 evaluations; 10,088 standalone reviews). Site rebuilt; the evaluation-type card no longer
  has an "Other or unclear" row, the Explorer no longer offers types with no studies (cost-minimisation, budget
  impact, cost of illness), the evaluation-type stream figure drops its empty band (`build_eval_type_figures_v3.py`),
  Wellcome page v3.15. Details: methods/sense_check_v3b.md.
- **1 Dec 2026: funder types are back.** Dropped from the v3 map by mistake; restored at the SME's request. The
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
- **21 Oct 2026: Old site builds unpublished.** `docs/v1`–`v3` moved to `archive/site_builds/`.
- **20 Oct 2026: Wellcome-funded publications by year** figure in `exports/wellcome_by_year_2026-10-20/`.
- **20 Oct 2026: Repository tidied.** Every script is indexed by purpose in
  [scripts/README.md](scripts/README.md); superseded scripts are in `scripts/archive/`, older exports
  in `archive/exports/`.

**Current data: HEE dataset v3, 59,898 included publications** (2010–2026; `hee_analysis_master.csv`,
eligible and not duplicate): 49,810 economic evaluations and 10,088 reviews with no evaluation of their own
(4,680 systematic and 5,543 non-systematic reviews in all, 135 of them also reporting an evaluation). Diseases
are coded to GBD 2023 causes (`docs/data/disease_gbd.json`). The manuscript uses the same 59,898. The earlier
v2.1 data (41,610) is kept in `data/raw/` so the old site can still be rebuilt.

| Folder | What it holds | Published? |
|---|---|---|
| `docs/` | the website: `index.html`, `app.js`, `styles.css`, `data/*.json`, `figures/` | yes |
| `scripts/` | the scripts that build `docs/data`, `docs/figures` and the manuscript figures; index in [scripts/README.md](scripts/README.md) | no |
| `manuscript figures Oct 19/` | figures for the interim manuscript | no |
| `exports/` | dated exploratory outputs and review records (e.g. the Climate & Health decisions the Wellcome view cites) | no |
| `output/` | figures written by the country concentration scripts | no |
| `archive/` | superseded outputs and the earlier site builds `site_builds/v1`–`v3`; see [archive/README.md](archive/README.md) | no |
| `tests/` | tests for the denominator audit, review screening and Wellcome analysis | no |
| `data/` | the HEE v3 share (master, geo, GBD, outcomes, affiliation, topic files) and World Bank / GBD / IHME lookups; `data/raw/` holds the v2.1 inputs; all git-ignored, ask the team for a copy | no |

After changing `docs/app.js` or any file in `docs/data/`, update `BUILD` at the top of `app.js` and
the matching `?v=` in `docs/index.html`, so browsers fetch the new files instead of cached copies.

Runtime dependencies are pinned jsdelivr CDNs (plotly.js-dist-min 2.35.2, tom-select 2.3.1,
noUiSlider 15.8.1) and Google Fonts (Newsreader, Inter); html2canvas 1.4.1 is bundled in
`docs/vendor/`.

The sister map for health financing functions is
[suvarnapande/hff-landscape](https://github.com/suvarnapande/hff-landscape)
(<https://3ieimpact.pages.dev/hff/>). Studies in both maps (about 1,870) are counted in each map
on its own; never add the two totals.
