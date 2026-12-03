# Figure 4: Tier 2 checks (sensitivities, DALY model sensitivity, trend diagnostics), v1, 3 Dec 2026

Script: `scripts/sensitivity_figure4_v1.py` (run with `HEE_BASE=v3b`). Outputs: `exports/figure4_v1/sensitivity/`
(`kld_sensitivity_summary.csv`, `rolling_windows.csv`, `rare_cause_support.csv`, `panel_a_sensitivity_{22,16}.csv`,
`trend_diagnostics.csv`, `sensitivity_summary.json`, run log). Spec: formula sheet v4 and plan v3 B4–B6.

Same base as the current figures: 46,261 economic evaluations (standalone reviews excluded), 2010–2023, Global
GBD 2023 DALYs. The script reuses the verified builder's loaders and KLD function and **first reproduces the
current main 22/16 results and all 4a ratios exactly** (asserted), so each sensitivity changes one rule only.
It writes nothing outside `sensitivity/`. These are Tier 2 checks: reported, not blocking. Sensitivity ranges
are not confidence intervals.

## 1. KLD sensitivities (4b/4c), 2010 vs 2023 (observed change)

| Analysis | 22 causes (main) | 16 causes (appendix) |
|---|---|---|
| **Main (reproduced)** | **0.223 → 0.226, +1.2%** | **0.208 → 0.176, −15.4%** |
| 20-cause set | +0.3% | – |
| Fractional counting | +3.4% | −14.7% |
| Add-one smoothing (research) | +2.9% | −14.3% |
| Rare-cause exclusion (≥1% both sides, every year) | −1.6% (17 causes kept) | −13.4% (14 kept) |
| All evidence incl. standalone reviews (56,349) | −4.6% | −20.3% |
| 3-year pooled windows, 2010–12 vs 2021–23 | **−12.2%** | −22.9% |
| Linear trend across all 14 years (fitted 2010→2023) | **−11.5%** | −25.1% |
| Upper-middle + high-income settings (154 countries) | +15.3% | +27.7% |
| Low + lower-middle-income settings, unsmoothed | infinite (50 zero cause-years) | infinite (24) |
| Low + lower-middle-income settings, add-one | +32.0% | +28.8% |

In every 22- and 16-cause variant, the research-fixed scenario falls (about −21% to −40%) and the DALY-fixed
scenario rises (about +20% to +39%). The two pull in opposite directions, so research has moved towards the
burden distribution while burden has moved away from where research stood in 2010. The only exceptions are the
income-setting rows.

Rare causes excluded: 22-cause set: enteric infections, nutritional deficiencies, substance use disorders,
transport injuries, self-harm and interpersonal violence. 16-cause set: nutritional deficiencies, substance use disorders.

## 2. Findings that affect interpretation

1. **The 22-cause "+1.2%" depends on the endpoint.** Annual KLD is noisy (SD 0.022; range 0.164–0.248), and 2023
   jumps from 0.192 (2022) to 0.226. Summaries that use all years show a decline of about 12%: pooled 3-year
   windows give −12.2%, the linear fit −11.5%, and the 2010–12 vs 2021–23 annual means 0.228 vs 0.206.
   The appendix decline (−13% to −25%) holds under every rule. Suggested wording: "no clear change between
   2010 and 2023 in single-year comparisons, with a modest decline across the period as a whole". Do not state a
   flat or rising 22-cause trend without this caveat. The headline numbers stay as they are; the caveat is for
   the caption and text.
2. **DALY uncertainty alone covers the 22-cause change** (section 4): the range runs from about −10% to +15%,
   so the sign of the 22-cause change cannot be determined. The 16-cause decline stays negative under both
   dependence models.
3. **Income settings are not a substitute for the global series.** Low- and lower-middle-income settings have
   only 111 (2010) to 213 (2023) links, with causes missing in some years, so the unsmoothed KLD is infinite.
   The add-one version suggests divergence increased (+29% to +32%), but at these counts the smoothing choice
   drives the level. Upper-middle- and high-income settings also show increasing divergence (+15% to +28%).
   This is consistent with global alignment improving through the changing mix of settings rather than within
   each setting. It is descriptive, not a decomposition.
4. **Putting standalone reviews back** (the pre-3 Dec population) gives slightly larger declines (−4.6% / −20.3%).
   The evaluations-only decision does not create the main pattern.

## 3. Panel 4a sensitivities

Summarized as the median absolute change in each cause's ratio versus the main specification, and the number of
causes whose ratio crosses 1.

| Sensitivity | Low + lower-middle | Upper-middle + high |
|---|---|---|
| Cumulative allocation (pool years first), 22 | 7.8%, 1 crosses (self-harm 0.095→0.130) | 2.2%, 0 |
| Cumulative allocation, 16 | 7.1%, 1 crosses | 2.9%, 0 |
| Fixed 2010 income groups (common geography), 22 | **23.2%, 1 crosses** (substance use 1.07→0.71); largest mover chronic respiratory 0.160→0.346 | 7.8%, 0 |
| Fixed 2010 income groups, 16 | 22.5%, 2 cross (respiratory infections & TB 0.95→1.04; sense organ 1.16→0.92) | 9.3%, 0 |
| All 204 GBD locations instead of 154, 22 | <1%, 0 | <1%, 0 |
| All 204 GBD locations, 16 | 0.8%, 0 | 0.4%, 0 |

The rankings are stable: Spearman correlation is at least 0.95 in every case. The 154-country cutoff makes no material difference.
Group composition matters most for low- and lower-middle-income settings, because several countries changed
World Bank group after 2010. This supports the publication-year rule (stated in the formula sheet); the size of
the difference should be mentioned in the appendix.

## 4. DALY model sensitivity (B5, optional)

Mean-preserving log-normal fitted to the IHME Global value and 95% bounds; causes independent; 2,000 draws;
seed 20261203; research counts held fixed. These are assumed dependence models, **not confidence intervals**.

| | 22: change 2010–2023 (2.5–97.5%) | 16: change 2010–2023 |
|---|---|---|
| Independent across years | −9.6% to +14.7% | −25.9% to −1.4% |
| Shared across years | −4.8% to +9.4% | −20.1% to −8.7% |

Publication bootstrap: **NOT PERFORMED.** The formula sheet requires the owner to specify the inferential model
(resampling unit, dependence between related publications) first.

## 5. Trend diagnostics (B6), economic evaluations 2010–2023

- Disease coding is complete for 80.6–83.0% of evaluations each year, with no trend. The coding share for the
  16 causes rises slightly (64.7% → 69.4%).
- Hybrid reviews (kept because they report an original evaluation) are 0.1–0.6% each year, which is negligible.
- Multi-cause studies are 2.7–3.9% of coded studies (about 1.0 cause per study). The independence assumption
  behind the bias diagnostic is therefore only slightly violated.
- Country coding rises from 66.7% (2010) to 74.5% (2023). This affects 4a coverage, not the global 4b/4c series.

## 6. Discussion points for writing (agreed in discussion with the owner, 3 Dec 2026)

Pick up here when drafting the results, caption and appendix text for Figure 4.

1. **22-cause headline depends on the endpoints.** The 2010 vs 2023 change is +1.2%, but 2023 jumps from 0.192 (2022).
   Summaries using all years show about −12% (3-year windows −12.2%; linear trend −11.5%). Owner/team to decide:
   keep 2010 vs 2023 with a caveat, or add a whole-period summary.
2. **DALY uncertainty spans zero for 22 causes** (−10% to +15%). Describe the result as "no clear change", not stable
   or rising. The 16-cause decline (−15%) is robust under every check; do not substitute it for the main message.
3. **Panel 4c scenarios are the most robust finding.** Research fixed: −21% to −40%; DALYs fixed: +20% to +39%.
   Message: research is catching up with a burden distribution that is itself moving. Scenarios, not causal
   contributions.
4. **Global vs within-setting alignment.** Divergence rises within upper-middle- and high-income settings (+15% to
   +28%). Low- and lower-middle-income settings are too sparse for the unsmoothed measure (infinite); add-one
   suggests a rise, but smoothing drives it. Possible limitation sentence; keep the numbers out of the main text.
5. **Panel 4a income groups.** See the box below.
6. **Population is not driving results.** Including standalone reviews gives slightly larger declines; coding
   completeness, hybrid share and multi-cause share are flat.
7. **Open decisions:** 22-cause wording (points 1–2); whether to run the publication bootstrap (needs the
   inferential model); framing of the Schmallenbach et al. comparison (their 0.18 in 2021 vs our 0.172, 16 causes;
   context only).

### Box: World Bank income groups in panel 4a (clarified with the owner)

- **We use World Bank groups throughout, always the July release.** The World Bank publishes new groups each July
  under the next fiscal-year label (July 2015 = FY16), hence FY(Y+1) in the code. It is the same July rule, in
  the World Bank's naming. The same rule is used for research and burden, with no gap-filling
  (`build_income_pubyear_v2.py`).
- **Main analysis:** each country-year takes that year's July group (a 2015 study and 2015 DALYs use July 2015).
- **Fixed-2010 sensitivity:** every country keeps its July 2010 group (FY11) for all years. It is **prespecified**
  (plan v3 B4; formula sheet v4, panel 4a) to show how much 4a depends on countries changing group (pool
  composition). It is not a preferred alternative. Fixed at 2010 because 2010 is the Figure 4 baseline.
- **Not related to population data.** Population enters only through the 154-country set (manuscript list,
  at least 1 million people). The 204-location check shows that cutoff changes ratios by under 1%.
- **Result:** the low- and lower-middle-income pool shifts by a median of about 23%, mainly in size, not direction.
  The ordering is stable (Spearman ≥0.95). Large gaps persist under both rules: chronic respiratory,
  musculoskeletal, cardiovascular, injuries and mental disorders are under-researched; HIV/AIDS, NTDs and malaria,
  and nutritional deficiencies are over-researched. Only causes near parity cross 1: 22 causes, substance use
  1.07→0.71; 16 causes, respiratory infections & TB 0.95→1.04 and sense organ 1.16→0.92. The upper-middle- and
  high-income pool changes about 8%, with no crossings.
- **Does it weaken the main figure?** No. Report it in the appendix, because it was prespecified and reviewers will
  ask about countries changing group. In the text: do not call ratios of about 0.9–1.1 clearly over- or
  under-researched ("close to proportional"), and treat exact low- and lower-middle-income magnitudes as
  approximate.
- **Draft appendix sentence:** "Holding countries in their July 2010 World Bank group changed low- and lower-middle-income ratios by a
  median of 23%, mainly in size. Causes remained on the same side of parity except those already close to it
  (22 causes: substance use disorders; 16 causes: respiratory infections and tuberculosis, sense organ
  diseases). Ratios for upper-middle- and high-income countries changed by a median of 8%, with no cause
  crossing parity."

## Not covered

Publication bootstrap (needs an owner decision on the inferential model). Independent code review of this script
(A6). This script is not part of `run_figure4_validation_v2.py`: Tier 2 checks do not block the figures.
