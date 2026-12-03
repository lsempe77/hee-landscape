# Old ver: HEE evidence map: update to dataset v3 (30 November 2026)

> Archived historical material. Use CURRENT_ANALYSES.md at the repository root for current entry points. Paths and decisions below describe the earlier version.

> **Superseded in part (1 Dec 2026).** Two later changes override this summary:
> 1. **Sense check (v3b).** 3,549 oddly coded records are left out of analyses, the manuscript and the map, so the base
>    is now **56,349 publications** (46,261 evaluations, 10,088 standalone reviews), not 59,898. See
>    [sense_check_v3b.md](sense_check_v3b.md).
> 2. **Funder types are back.** The note below that the funder-type split was removed is out of date: the map and the
>    manuscript show funders by type again (SME request; `scripts/classify_funder_types_v4.py`).
>
> The rest of this file describes the 30 November v3 update and is kept as a record.

**Live map:** <https://3ieimpact.pages.dev/hee/> · **Full working log:** `methods/data_update_v3_plan.md`

## In brief

The evidence map now uses HEE dataset v3: **59,898 publications** (previously 41,610), the same base as the
revised manuscript. Every figure, data file and caption was rebuilt from v3, and the map follows the
manuscript's definitions and analysis rules, so the numbers on the site and in the paper match.

## Key numbers (v3, as in the manuscript)

| Measure | Before (v2.1) | Now (v3) |
|---|---:|---:|
| Publications | 41,610 | 59,898 |
| Original full economic evaluations | 39,625 | 49,810 (83.2%) |
| Standalone reviews (no evaluation of their own) | 1,985 | 10,088 (16.8%) |
| Cost-utility / cost-effectiveness / cost-consequence / cost-benefit / other | 48.2 / 25.6 / 22.8 / 3.4 / – % | 39.1 / 30.8 / 19.3 / 5.8 / 5.1 % |
| Model-based (of original evaluations) | 56% | 56% |
| QALYs / DALYs (of all studies) | 43.6 / 3.4 % | 31.5 / 2.7 % |
| Publications with a GBD cause | 36,446 | 49,681 |
| Research topics (topic model) | 73 | 105 (15% unassigned) |
| Publications with a funder recorded | 11,149 | 15,154 (25%) |
| Open access (of known status) | 66.7% | 66.2% (34,180 of 51,655) |
| Countries with studies | 188 | 191 |

## What changed on the map

**Data and figures**
- All site data files, figures and captions rebuilt from the v3 share, in a fixed order, by one driver script
  (`scripts/rebuild_v3_v2.py`). Builders were changed as new versioned copies; the originals are untouched.
- Topic names come from the manuscript's labels for the 105 new topic clusters.

**Method changes (now the same as the manuscript)**
- **Income at publication:** the World Bank classification published in July of the publication year, with no
  gap-filling (the old Ethiopia/Venezuela note is gone).
- **Country-level burden and population comparisons:** each country's current income group, using the same 154
  countries as the paper (at least 1 million people, a current income group and GBD DALYs).
- **Theme ranking** is the manuscript's Figure 4. The **selection flow** follows the manuscript's Figure 1, drawn
  in the map's own style.
- **Overview region cards** rank GBD causes, not research topics (e.g. African Region: HIV/AIDS 27%).
- **Evaluation types** include an "Other or unclear" group (cost-minimisation, budget impact, cost of illness,
  type unclear), as the paper's "other".
- **Funder rule:** a funder counts as recorded unless the field is empty or states no funding; self-funding
  counts as a funding source. Result: 15,154 publications. The manuscript has been revised to the same total.

**Overview cards aligned with the manuscript**
- **Rounding:** each share rounded on its own, as the paper does (cost-consequence 19.3%).
- **Reviews:** the 10,088 standalone reviews (4,649 systematic, 5,439 other). The other 135 reviews also report
  their own evaluation and count among the 49,810 evaluations.
- **QALY/DALY:** shares of all studies (31.5% and 2.7%).
- **Funders:** the three funders the paper names, as shares of the 15,154 funded publications: NIHR including its
  HTA Programme 11.6%, NSFC 4.4%, NIH 4.3% (paper: 12%, 4%, 4%). The paper does not code funders by type, so the
  funder-type split was removed from the card.

**Other**
- **Wellcome priority themes page:** current version v3.13, the same final design and wording (v3.9) on v3 data.
  Its scope rules are unchanged: GBD codes only, no Climate & Health, no studies added on review, Wellcome's four
  Infectious Disease focus areas and its Mental Health focus.
- **Fix:** the intervention circles figure had been replaced by an older topic map during an earlier rebuild; it
  is restored, on v3 numbers.
- **Fix:** authorship denominators now use all 59,898 publications (author location known for 49,990, 83%).
- **Data safety:** the v3 data files stay local and are never committed (`data/` is ignored by git), as the GBD
  files carry IHME terms of use.

## How it was verified

1. **Against the manuscript:** a script recomputes the key numbers with the paper's definitions
   (`scripts/key_numbers_manuscript_v1.py`; table in `exports/data_v3_check/old_vs_new.md`). All headline numbers
   match the 30 Nov draft, including publications, evaluations, reviews, type shares, country shares, QALY/DALY,
   GBD coverage, topics, open access and the research-to-burden ratios (0.17 / 0.16 / 0.56 / 4.32). The funder total
   (15,154) now matches too, after the manuscript's revision.
2. **Protected design features:** `scripts/check_site_features.py` passes (Overview card links, theme pages,
   DOI links, CSV download progress bar, Explorer filters and others).
3. **No secrets:** `scripts/check_secrets.py` passes on all tracked and new files.
4. **Site test in headless Chrome:** the site starts with no script errors and no failed requests; the footer
   shows 59,898; every Thematic analysis section and topic page opens and all its images load; no placeholder
   ("XX", "NaN", "undefined") appears; the Overview cards show the manuscript's numbers.
5. **Owner preview:** the full site was previewed locally and approved before it was published.

## Known differences and open items

- The selection diagram shows all 10,223 reviews (4,680 systematic, 5,543 other), as the paper's Figure 1; the
  Overview counts the 10,088 standalone reviews, as the paper's text. The card's help explains both.
- The paper rounds funder shares to whole percents (12%, 4%, 4%); the map shows one decimal (11.6%, 4.4%, 4.3%).
- The map keeps World Bank income groups (as the paper's main analysis); health-system types are not used.
- The reach-over-time figure has no counterpart in the manuscript; it keeps income groups by year.
- The older, hidden Wellcome section of the site still mentions Climate & Health; it is not shown on the map.

## Where things are

| What | Where |
|---|---|
| Working plan and every decision | `methods/data_update_v3_plan.md` |
| Rebuild driver (lists each step's script) | `scripts/rebuild_v3_v2.py --list` |
| v3 input paths | `scripts/hee_paths_v3.py` |
| Old vs new vs manuscript numbers | `exports/data_v3_check/old_vs_new.md`, `key_numbers.json` |
| Funder rule | `scripts/funder_rule_v3.py` |
| Wellcome priority themes page | `exports/wellcome_themes_standalone_2026-11-25_v3/wellcome_priority_themes-v3.13.html` |
| Rules for editing the site | `CLAUDE.md` / `AGENTS.md`, README "Latest updates" |
