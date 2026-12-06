# Figure 4: sensitivity analyses, DALY-uncertainty ranges and trend checks (3 Dec 2026, updated 6 Dec)

Script: `scripts/sensitivity_figure4_v1.py` (`HEE_BASE=v3b`). Outputs: `exports/figure4_v1/sensitivity/`
(`kld_sensitivity_summary.csv`, `rolling_windows.csv`, `rare_cause_support.csv`, `panel_a_sensitivity_{22,16}.csv`,
`trend_diagnostics.csv`, `sensitivity_summary.json`). Specification: formula sheet v4 and plan v3.

Same base as the figures: 46,261 economic evaluations, 2010–2023, IHME Global GBD 2023 DALYs. The script first
reproduces the main 22- and 16-cause results and all 4a ratios exactly, then changes one rule at a time. It writes
only to `sensitivity/` and is not part of the figure validation run. Sensitivity ranges are not confidence intervals.

Checks: an independent review (3 Dec 2026) found no errors in the script and recomputed the pooled-window,
linear-trend, fractional and fixed-2010 results from raw data (agreement within 10⁻¹²); its wording comments on
this note were applied. On 6 Dec 2026 all outputs were rebuilt from raw data and matched exactly.

## 1. KLD, change from 2010 to 2023 (observed series)

| Analysis | 22 causes (main) | 16 causes (appendix) |
|---|---|---|
| **Main** | **0.223 → 0.226, +1.2%** | **0.208 → 0.176, −15.4%** |
| 20-cause set (16 plus mental disorders and three injury causes) | +0.3% | – |
| Fractional counting | +3.4% | −14.7% |
| Add-one smoothing of research counts | +2.9% | −14.3% |
| Rare causes excluded (<1% of research or burden in any year) | −1.6% (17 causes kept) | −13.4% (14 kept) |
| All evidence, including standalone reviews (56,349) | −4.6% | −20.3% |
| Pooled 3-year windows, 2010–12 vs 2021–23 | −12.2% | −22.9% |
| Linear trend across all 14 years | −11.5% | −25.1% |
| Upper-middle- and high-income settings | +15.3% | +27.7% |
| Low- and lower-middle-income settings, observed shares (no pseudo-counts) | infinite (50 cause-years without research) | infinite (24) |
| Low- and lower-middle-income settings, add-one | +32.0% | +28.8% |

Rare causes excluded: for 22 causes, enteric infections, nutritional deficiencies, substance use disorders,
transport injuries, and self-harm and interpersonal violence; for 16 causes, nutritional deficiencies and
substance use disorders.

**Scenarios.** In every global variant, the research-fixed scenario falls (−21% to −40%) and the burden-fixed
scenario rises (+20% to +39%). R[t] = KLD(p_t‖q_2010) holds research at 2010 while burden changes;
H[t] = KLD(p_2010‖q_t) holds burden at 2010 while research changes.
- Burden shifts alone would have reduced divergence: 2023 burden is closer to 2010 research than 2010 burden was.
- Research shifts alone, judged against 2010 burden, would have increased it.
- 2010 research fits 2023 burden better than 2023 research does (22 causes: 0.164 vs 0.226; 16 causes: 0.128 vs 0.176).
- These are scenarios, not additive or causal contributions. Do not write that research is "catching up".

## 2. What this means for interpretation

1. **The 22-cause +1.2% depends on the end years.** Annual KLD varies (SD 0.022; range 0.164–0.247), and 2023 rises
   from 0.192 in 2022. Summaries that rely less on single years show declines of about 10–12%: linear trend
   −11.5%; pooled 3-year windows −12.2%; annual means for the same windows 0.228 vs 0.206 (−9.7%). The window
   summaries still use 6 of the 14 years. The 16-cause decline (−13% to −25%) holds in every global variant.
2. **DALY uncertainty (section 4).** Under both assumed DALY models the 22-cause range includes zero (−9.6% to
   +14.7%; −4.8% to +9.4%); the 16-cause range stays below zero (upper ends −1.4% and −8.7%). These are assumed
   models, not intervals, so they support no sign or significance claim.
3. **Income settings do not explain the global series.** Low- and lower-middle-income settings have 111 (2010) to
   213 (2023) links and some causes without research in some years, so the KLD from observed shares is infinite;
   with add-one smoothing the level depends on the smoothing. Divergence rose within both pools (+15% to +32%).
   This is not a decomposition: 21 of the 154 countries change pool between 2010 and 2023 (including China,
   Indonesia, Thailand and Iran), and the pools use only country-coded evaluations (67–75%), whole counting per pool.
4. **Population.** Including standalone reviews gives −4.6% for 22 causes (vs +1.2%) and −20.3% for 16 (vs −15.4%).
   Excluding reviews does not create the 16-cause decline.

## 3. Panel 4a sensitivities

Median absolute change in each cause's ratio, and the number of causes that move to the other side of 1.
Cumulative allocation and 204 locations are compared with the main ratios. Fixed 2010 is compared on the common
geography: 2,139 country-years instead of 2,156 (South Sudan has no 2010 group; Venezuela has none for 2021–23),
which loses 5 of 22,767 publication–country counts for 22 causes and changes the main ratios by under 1%.

| Sensitivity | Low- and lower-middle-income | Upper-middle- and high-income |
|---|---|---|
| Cumulative allocation (pool years first), 22 | 7.8%; 1 crosses (substance use 1.07→0.93); largest change self-harm 0.095→0.130 | 2.2%; 0 |
| Cumulative allocation, 16 | 7.1%; 1 crosses (respiratory infections & TB 0.95→1.01) | 2.9%; 0 |
| Countries kept in their 2010 income group, 22 | 23.2%; 1 crosses (substance use 1.07→0.71); largest change chronic respiratory 0.160→0.346 | 7.8%; 0 |
| Countries kept in their 2010 income group, 16 | 22.5%; 2 cross (respiratory infections & TB 0.95→1.04; sense organ 1.16→0.92) | 9.3%; 0 |
| All 204 GBD locations instead of 154, 22 | <1% (largest 3.2%, musculoskeletal); 0 | <1%; 0 |
| All 204 GBD locations, 16 | 0.8% (largest 3.1%, musculoskeletal); 0 | 0.4%; 0 |

The ranking of causes is stable (Spearman ≥0.93 in every case; ≥0.95 except fixed 2010, 16 causes, upper-middle-
and high-income, 0.932). The 154-country cutoff makes no material difference.

**Income groups in 4a.** World Bank groups throughout, always the July release, which the World Bank labels with
the next fiscal year (July 2015 = FY16, hence FY(Y+1) in the code). Each country-year takes that year's group, for
research and burden alike, with no gap-filling (`build_income_pubyear_v2.py`). Keeping every country in its July
2010 group was prespecified to show how much 4a depends on countries changing group; it is not an alternative main
rule. It changes low- and lower-middle-income ratios by a median of about 23%, mainly in size, not direction.
Large gaps persist under both rules: chronic respiratory, musculoskeletal, cardiovascular, injuries and mental
disorders are under-researched; HIV/AIDS, NTDs and malaria, and nutritional deficiencies are over-researched.
Ratios of about 0.9–1.1 are best called close to proportional, and low- and lower-middle-income magnitudes
approximate. The appendix (section 17.5) reports this.

## 4. DALY-uncertainty ranges

Mean-preserving log-normal fitted to the IHME Global value and 95% bounds of each cause and year; causes
independent; 2,000 draws; seed 20261203; research held fixed. Two assumed models, not confidence intervals.

| Change 2010–2023, 2.5th–97.5th percentile | 22 causes | 16 causes |
|---|---|---|
| Draws independent across years | −9.6% to +14.7% | −25.9% to −1.4% |
| Draws shared across years | −4.8% to +9.4% | −20.1% to −8.7% |

Fit check (`scripts/figure4_b5_fit_check_v1.py` → `sensitivity/b5_lognormal_fit_check.csv`, 22 causes × 14 years):
the fitted mean reproduces the IHME value exactly; the fitted 2.5% and 97.5% points are within −4.0% to +3.6% of the
IHME bounds (exact −3.95% to +3.62%); the largest σ is 0.26.

No publication bootstrap (owner decision, 3 Dec 2026); reasons in `figure4_current_decisions.md`.

## 5. Trend checks, 2010–2023

- Disease coding is complete for 80.6–83.0% of evaluations each year, with no trend; coding to the 16 causes rises
  slightly (64.7% → 69.4%).
- Reviews that also report an original evaluation are 0.1–0.6% of evaluations each year.
- Evaluations with several causes are 2.7–3.9% of coded evaluations, so the bias adjustment's independence
  assumption holds closely.
- Country coding rises from 66.7% (2010) to 74.5% (2023). This affects 4a coverage, not the global 4b/4c series.

## 6. How the manuscript reports these (6 Dec 2026 drafts)

- 22 causes: the 2010 and 2023 values are given, with the year-to-year variation and the linear trend; the
  16-cause decline is reported as the appendix result, not as the main finding.
- DALY-uncertainty ranges and Table S21 are in the appendix, described as sensitivity analyses, not intervals.
- The 4c scenarios are described as descriptive, not causal.
- Income settings: within-pool rises are in the appendix only.
- Schmallenbach et al.: their published KLD is shown on the appendix figure since 6 Dec (decisions file).

Minor: window labels in `rolling_windows.csv` use start–end years ("2010-2012"); the formula sheet uses the middle
year (2011). The windows themselves are correct.
