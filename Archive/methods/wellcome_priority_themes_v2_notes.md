# Old ver: Wellcome priority themes v2 notes

Historical decisions, superseded by the current v3.16 page.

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

