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
scenario rises (about +20% to +39%). The only exceptions are the income-setting rows. Reading (definitions:
R[t]=KLD(p_t‖q_2010), research held at 2010 and burden varying; H[t]=KLD(p_2010‖q_t), burden held at 2010 and
research varying):
- **Burden shifts alone would have reduced divergence.** The 2023 burden distribution is closer to the 2010
  research distribution than the 2010 burden was.
- **Research shifts alone, judged against the 2010 burden, would have increased it.**
- For both cause sets, 2010 research fits 2023 burden better than 2023 research does (22 causes: R_2023 0.164 vs
  D_2023 0.226; 16 causes: 0.128 vs 0.176).

Scenarios, not additive or causal contributions. *(Corrected 3 Dec 2026 after the A6 review: an earlier draft of
this note had the reading reversed.)*

Rare causes excluded: 22-cause set: enteric infections, nutritional deficiencies, substance use disorders,
transport injuries, self-harm and interpersonal violence. 16-cause set: nutritional deficiencies, substance use disorders.

## 2. Findings that affect interpretation

1. **The 22-cause "+1.2%" depends on the endpoint.** Annual KLD is noisy (SD 0.022; range 0.164–0.248), and 2023
   jumps from 0.192 (2022) to 0.226. Summaries that depend less on the single 2023 endpoint show declines of
   about 10–12%:
   - the linear fit across all 14 years: −11.5%;
   - pooled 3-year windows, 2010–12 vs 2021–23: −12.2%;
   - annual means for the same windows: 0.228 vs 0.206 (−9.7%).

   The two window-based summaries still compare two endpoints and use 6 of the 14 years.
   The appendix decline (−13% to −25%) holds under every global-series sensitivity. Suggested wording: "no clear change between
   2010 and 2023 in single-year comparisons, with a modest decline across the period as a whole". Do not state a
   flat or rising 22-cause trend without this caveat. The headline numbers stay as they are; the caveat is for
   the caption and text.
2. **DALY model sensitivity** (section 4): under both assumed DALY models, the 2.5–97.5% range of the 22-cause
   change includes zero (−9.6% to +14.7%; −4.8% to +9.4%). For 16 causes it stays below zero (upper ends −1.4% and
   −8.7%). These are assumed models, not uncertainty intervals: draw no sign or significance conclusion from them.
3. **Income settings are not a substitute for the global series.** Low- and lower-middle-income settings have
   only 111 (2010) to 213 (2023) links, with causes missing in some years, so the unsmoothed KLD is infinite.
   The add-one version suggests divergence increased (+29% to +32%), but at these counts the smoothing choice
   drives the level. Upper-middle- and high-income settings also show increasing divergence (+15% to +28%).
   Report only that divergence within each pool rose. This is not a decomposition and does not explain the global
   series, because:
   - the pools change membership under the publication-year rule (21 of the 154 countries switch pool between
     2010 and 2023, including China, Indonesia, Thailand and Iran);
   - the setting series use only country-coded studies (67–75%), with whole counting per pool.
4. **Putting standalone reviews back** (the pre-3 Dec population) gives 22 causes −4.6% (versus +1.2%: a change of
   sign) and 16 causes −20.3% (versus −15.4%). Excluding standalone reviews does not create the 16-cause decline.

## 3. Panel 4a sensitivities

Summarized as the median absolute change in each cause's ratio, and the number of causes whose ratio crosses 1
(on opposite sides of 1 under the two rules; "largest mover" is a separate measure). Comparators:
- **Cumulative allocation and 204 locations:** compared with the main ratios.
- **Fixed 2010:** compared with publication-year ratios on the common geography. That geography has 2,139
  country-years instead of 2,156: it drops all South Sudan years (no 2010 group) and Venezuela 2021–23, losing
  5 of 22,767 publication–country counts for 22 causes. These differ from the main ratios by under 1%.

| Sensitivity | Low + lower-middle | Upper-middle + high |
|---|---|---|
| Cumulative allocation (pool years first), 22 | 7.8%, 1 crosses (substance use 1.07→0.93); largest mover self-harm 0.095→0.130 | 2.2%, 0 |
| Cumulative allocation, 16 | 7.1%, 1 crosses (respiratory infections & TB 0.95→1.01) | 2.9%, 0 |
| Fixed 2010 income groups (common geography), 22 | **23.2%, 1 crosses** (substance use 1.07→0.71); largest mover chronic respiratory 0.160→0.346 | 7.8%, 0 |
| Fixed 2010 income groups, 16 | 22.5%, 2 cross (respiratory infections & TB 0.95→1.04; sense organ 1.16→0.92) | 9.3%, 0 |
| All 204 GBD locations instead of 154, 22 | <1% (max 3.2%, musculoskeletal), 0 | <1%, 0 |
| All 204 GBD locations, 16 | 0.8% (max 3.1%, musculoskeletal), 0 | 0.4%, 0 |

The rankings are stable: Spearman correlation is at least 0.93 in every case, and at least 0.95 except fixed-2010,
16 causes, upper-middle + high (0.932). The 154-country cutoff makes no material difference.
Group composition matters most for low- and lower-middle-income settings, because several countries changed
World Bank group after 2010. The publication-year rule is the prespecified main rule. This sensitivity shows how
much 4a depends on group composition; it gives no evidence for either rule. Report the size of the difference in
the appendix.

## 4. DALY model sensitivity (B5, optional)

Mean-preserving log-normal fitted to the IHME Global value and 95% bounds; causes independent; 2,000 draws;
seed 20261203; research counts held fixed. These are assumed dependence models, **not confidence intervals**.

| | 22: change 2010–2023 (2.5–97.5%) | 16: change 2010–2023 |
|---|---|---|
| Independent across years | −9.6% to +14.7% | −25.9% to −1.4% |
| Shared across years | −4.8% to +9.4% | −20.1% to −8.7% |

Fit check (`scripts/figure4_b5_fit_check_v1.py` → `sensitivity/b5_lognormal_fit_check.csv`, 22 causes × 14 years):
- The implied mean reproduces the IHME value exactly.
- The implied 2.5% and 97.5% quantiles differ from the IHME bounds by −4.0% to +3.6% (−3.9% to +3.0% in 2010
  and 2023).
- The largest σ is 0.26.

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
   Summaries less dependent on the single 2023 endpoint show declines of about 10–12% (linear trend over all 14
   years −11.5%; 3-year windows −12.2%). Owner/team to decide: keep 2010 vs 2023 with a caveat, or add a
   whole-period summary.
2. **The DALY model range includes zero for 22 causes** (−10% to +15%). These are assumed models, not
   intervals. Describe the result as "no clear change", not stable or rising. The 16-cause decline (−15%) holds
   under every global-series sensitivity; do not substitute it for the main message.
3. **Panel 4c scenarios are the most consistent finding.** Research fixed (burden varies): −21% to −40%.
   DALYs fixed (research varies): +20% to +39%.
   - Message: burden shifts alone would have reduced divergence. Research shifts alone, judged against 2010 burden,
     would have increased it.
   - 2010 research fits 2023 burden better than 2023 research does.
   - Scenarios, not causal contributions.
   - Do **not** write "research is catching up" (corrected 3 Dec; an earlier draft had the reading reversed).
4. **Global vs within-setting alignment.** Divergence rises within upper-middle- and high-income settings (+15% to
   +28%). Low- and lower-middle-income settings are too sparse for the unsmoothed measure (infinite); add-one
   suggests a rise, but smoothing drives it. The pools change membership and use only country-coded studies, so
   this does not explain the global series. Possible limitation sentence; keep the numbers out of the main text.
5. **Panel 4a income groups.** See the box below.
6. **Population is not driving the 16-cause decline.** Including standalone reviews changes 22 causes from +1.2% to
   −4.6% and 16 causes from −15.4% to −20.3%. Coding completeness, hybrid share and multi-cause share are flat.
7. **Open decisions:** 22-cause wording (points 1–2); whether to run the publication bootstrap (needs the
   inferential model); framing of the Schmallenbach et al. comparison (their 0.18 in 2021 vs our 0.172, 16 causes;
   context only).

   **Owner decisions, 3 Dec 2026 (later):** (a) 22-cause wording: keep as it is for now (2010 vs 2023 headline
   with the endpoint caveat); revisit when writing. (b) Schmallenbach et al.: never in the figure note; the owner
   keeps the comparison for their own writing. (c) Publication bootstrap: go ahead, run by another LLM from the
   pre-specified brief `methods/figure4_bootstrap_prompt_v1.md` (within-year evaluation resampling, DALYs fixed,
   B = 2,000, journal-cluster sensitivity). Results will go to `exports/figure4_v1/bootstrap/` and
   `methods/figure4_bootstrap_v1.md`; check them before use.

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
  at least 1 million people). The 204-location check shows that cutoff changes ratios by a median of under 1%
  (largest single change 3.2%).
- **Result:** the low- and lower-middle-income pool shifts by a median of about 23%, mainly in size, not direction.
  The ordering is stable (Spearman ≥0.95). Large gaps persist under both rules: chronic respiratory,
  musculoskeletal, cardiovascular, injuries and mental disorders are under-researched; HIV/AIDS, NTDs and malaria,
  and nutritional deficiencies are over-researched. Only causes near parity cross 1: 22 causes, substance use
  1.07→0.71; 16 causes, respiratory infections & TB 0.95→1.04 and sense organ 1.16→0.92. The upper-middle- and
  high-income pool changes about 8–9% (7.8% for 22 causes, 9.3% for 16), with no crossings.
- **Does it weaken the main figure?** No. Report it in the appendix, because it was prespecified and reviewers will
  ask about countries changing group. In the text: do not call ratios of about 0.9–1.1 clearly over- or
  under-researched ("close to proportional"), and treat exact low- and lower-middle-income magnitudes as
  approximate.
- **Draft appendix sentence:** "Holding countries in their July 2010 World Bank group changed low- and lower-middle-income ratios by a
  median of 23%, mainly in size. Causes remained on the same side of parity except those already close to it
  (22 causes: substance use disorders; 16 causes: respiratory infections and tuberculosis, sense organ
  diseases). Ratios for upper-middle- and high-income countries changed by a median of 8–9%, with no cause
  crossing parity."

## A6 independent review (3 Dec 2026)

- **Who:** a fresh agent with no access to this analysis's reasoning. It read the script, its outputs and this
  note against formula sheet v4 and plan v3.
- **Script:** no bugs. It independently recomputed from raw inputs the pooled-window, linear-trend, fractional and
  fixed-2010 results, all matching to ≤1e-12.
- **This note:** findings fixed above:
  - reversed 4c reading;
  - Spearman bound;
  - "all years" wording;
  - B5 overstatement and missing fit check (added);
  - income-setting explanation;
  - "robust under every check";
  - "supports the publication-year rule";
  - 8% vs 8–9%;
  - 204 maximum;
  - fixed-2010 comparator and coverage.
- **Not changed:** window labels in `rolling_windows.csv` use start–end years ("2010-2012"); the formula sheet
  asks for the middle-year label (2011). The windows themselves are correct.

## Not covered

Publication bootstrap (needs an owner decision on the inferential model). Independent code review of this script
(A6). This script is not part of `run_figure4_validation_v2.py`: Tier 2 checks do not block the figures.
