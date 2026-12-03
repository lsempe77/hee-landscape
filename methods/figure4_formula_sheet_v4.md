> Current population decision (owner, 3 Dec 2026): all KLD figures and Figure 4 panels use
> economic evaluations only: `is_full_eval == "TRUE"` OR `review_has_original_evaluation == "Yes"`.
> Exclude standalone reviews. The subset is 46,261 of the 56,349 v3b studies before time/cause restrictions.
> This supersedes any earlier all-evidence population instruction below. See `figure4_current_decisions.md`.
> Weighted companions use sum(N_year * observed_KLD_year) / sum(N_year), 2010–2023;
> N_year counts unique contributing evaluations within each cause set, not cause links.

# Figure 4 formula sheet (v4, 2 Dec 2026)

The specification every Figure 4 calculation is reviewed and re-implemented against (plan:
`methods/figure4_kld_plan_v3.md`, step 1). "Paper" = Schmallenbach et al., *Nature Medicine* 31, 3101–3109 (2025),
`data/Schmallenbach .pdf`; page numbers are PDF pages.

## Current team decision (2 Dec 2026): read first

**22 causes are MAIN; 16 causes are APPENDIX, for all three panels.** This supersedes the earlier 16-main
choice. Use the same cause set for research and burden within a version. The team chose the broader set as
the manuscript's main analysis; this is not a change to the KLD formula or underlying calculated values.
Both KLD panels cover 2010-2023 without pandemic shading or a source-paper marker. Keep the 2010 baseline.
The 16-cause reference-paper comparison remains contextual and belongs in the appendix/discussion.
See `figure4_current_decisions.md` for output locations, plotting versions and handoff instructions.

## Earlier changes from v2 (superseded where noted by the team decision below)

1. **Global DALYs for 4b/4c** come from the IHME Global export `data/data/IHME-GBD_2023_DATA-a30bdec8-1.csv`
   (`location_name` Global, `val`), not the sum of 204 countries. Country files remain for the income-group
   analyses and the country-sum cross-check (stop rule: fail if any cause–year differs from Global by >1%).
   See `archive/figure4/figure4_own_decisions_v2.md` section 6.
2. **One cause set across all panels.** Main: all 22 GBD level-2 causes for 4a, 4b and 4c. Appendix:
   the source paper's 16 causes, shown as a separate version for every panel. The 20-cause set is kept as an additional KLD sensitivity.
3. **Figure 4 leads; the manuscript follows.** The manuscript will be revised to match Figure 4 (cause set,
   income groups, income-year rule, period). The old current-income / 2023-burden / all-level-2 chart is
   reproduced only as a regression check, not as a target. "Panel A is the chart we already have" no longer holds.
4. **Wording:** the base includes reviews, so figure text says "economic evidence" / "studies", not
   "economic evaluations" (house rule; flag to authors for the uppermost title).

This revision builds on v2, which implemented the owner's agreement to the final methodological recommendations in the conversation.
The plan was finalized after preliminary data inspection; it is not a preregistration. References below support
general principles, not every study-specific window, estimator or country restriction.

## KLD (panels 4b, 4c)

| Item | Paper | Figure 4 | Source |
|---|---|---|---|
| Formula | KLD(p‖q) = Σₓ p(x) ln(p(x)/q(x)) | same, natural log | p. 11 |
| p (reference) | share of DALYs per cause | share of global DALYs per cause, year t | p. 11 |
| q | share of research articles per cause | share of study–cause links per cause, year t | p. 11 |
| Causes | 16 GBD level-2 causes; hard-to-assign causes (e.g. "other NCDs") excluded | Main: all 22 reconciled GBD level-2 causes; appendix: the paper's 16; optional 20-cause sensitivity | p. 10; legends pp. 3, 5 |
| Counting | an article linked to several causes gives one link per cause (7.5 M articles → 9.7 M links) | one link per study per selected cause; studies with no cause in that version's set leave its denominator | p. 11 |
| Research geography for global series | final sample restricted to geolocated first-author affiliations: 8.6 M publication–cause links (approximately 89% of initial articles) | all included v3b economic evidence with a retained cause, whatever the country (including none); this differs from the paper's selection | p. 11; Fig. 2a, Fig. 3, p. 4 |
| DALYs | GBD, year-specific, global | GBD 2023, DALYs, Number, all ages, both sexes, All Population, IHME Global location, year t (v3 change 1) | p. 11 |
| Time unit | annual, 1999–2021 | annual 2010–2023 main; predefined three-year windows as sensitivity, not a result-dependent replacement | Fig. 2a |
| Main period | 1999–2019; 2020–21 shown separately (COVID-19) | Both panels: 2010-2023, baseline 2010, no COVID shading | p. 3 |
| Scenarios | research fixed to 1999 (only DALYs vary); DALYs fixed to 1999 (only research varies) | the same with base 2010: KLD(pₜ‖q₂₀₁₀) and KLD(p₂₀₁₀‖qₜ) | p. 3, Fig. 3 |
| Change reported | % of base-year divergence | % change from 2010 to 2023, = 100·(KLDₜ/KLD₂₀₁₀ − 1) | p. 3 |
| Zero handling | sensitivity excludes near-zero values and uses Laplace smoothing; exact implementation not fully specified in this passage | unsmoothed main; explicit zero and sensitivity rules below | p. 11 |

The appendix's 16 causes: cardiovascular diseases; maternal and neonatal disorders; respiratory infections and tuberculosis;
neoplasms; enteric infections; musculoskeletal disorders; chronic respiratory diseases; neglected tropical diseases
and malaria; neurological disorders; digestive diseases; diabetes and kidney diseases; HIV/AIDS and sexually
transmitted infections; nutritional deficiencies; sense organ diseases; skin and subcutaneous diseases; substance use
disorders.

The main 22-cause set comprises those 16 plus Mental disorders, Transport injuries, Unintentional injuries,
Self-harm and interpersonal violence, Other infectious diseases, and Other non-communicable diseases.

### Population, normalization and scenarios

- Main population is economic evaluations only; standalone reviews are excluded (owner, 3 Dec 2026). Read the included base with
  `hee_paths_v3b.read_master()` (56,349 unique IDs at specification date); filter every long input to these IDs.
  Do not read the flagged master directly as an included-only file.
- Required evaluations-only filter within the included base: `is_full_eval == "TRUE"` OR
  `review_has_original_evaluation == "Yes"` (46,261 before time/cause restrictions). Count each record once.
- Deduplicate study–cause links. For fixed cause set S, q[t,c]=N[t,c]/ΣS N[t,c] and
  p[t,c]=B[t,c]/ΣS B[t,c]. Use proportions summing to 1, not values summing to 100.
  Export included studies, excluded studies, links and fraction of all-cause DALYs covered, per year.
  KLD=0 means alignment conditional on S, not across all disease burden.
- Observed D[t]=KLD(p[t]‖q[t]); research-fixed R[t]=KLD(p[t]‖q[2010]);
  DALY-fixed H[t]=KLD(p[2010]‖q[t]). For L in {D,R,H}, change=100×(L[t]/D[2010]−1).
  Require D[2010]>0 for percentage changes. These are scenarios, not additive contributions or causal effects:
  their changes need not sum to the observed change. Additive attribution is optional and specified separately below.

### Small-sample bias diagnostic (required)

- The plug-in KLD(p‖q̂) with q̂ estimated from Nₜ links is biased upwards. To first order (multinomial q̂, p fixed):
  bias[t] ≈ (1/(2Nₜ))·Σc∈S p[t,c](1−q[t,c])/q[t,c]. Because Nₜ grows over time, this alone produces a decline.
- Report bias[t] per year for D, R and H (for R use N₂₀₁₀ and q[2010]; for H use Nₜ and p[2010]), and the
  bias-subtracted series and 2010–2023 changes alongside the observed ones. Do not replace the observed series.
- Approximation: links from multi-cause studies are not independent draws; state this. A full simulation is only
  needed if the approximation is in question (see optional inference below).

### Uncertainty and sensitivity: distinct interpretations

- **Paper (p. 11):** simulates DALYs from log-normal distributions parameterized from IHME means and bounds,
  averages divergences and uses simulation SD for 95% intervals. This passage does not specify the exact fitting
  algorithm or joint dependence across countries, causes and years. Do not claim an invented algorithm replicates it.
- **Default output:** observed descriptive estimates, without a mandatory confidence band. This does not imply
  absence of uncertainty. Captions must state which uncertainty sources are unquantified. Do not replace observed
  estimates with simulation means or infer statistical significance from sensitivity ranges.
- **DALY uncertainty:** use suitable IHME draws only after checking the source's documented dependence structure
  across countries, causes and years. Matching draw numbers alone does not establish coherence. Aggregate and
  normalize within each suitable joint draw; reuse its baseline across scenarios. Any resulting intervals quantify
  burden uncertainty conditional on the observed research corpus and coding. If suitable draws are unavailable,
  retain point estimates and explicitly disclose the unpropagated burden uncertainty.
- **Publication-process uncertainty:** bootstrap is supplementary and conditional on a separately documented
  inferential model. Before implementation, specify the hypothetical repeated publication process, target,
  resampling unit, exchangeability assumptions and handling of related publications. Do not automatically treat
  studies as independent. If study resampling is justified, retain complete cause vectors, draw the baseline
  once per replicate and reuse it across scenarios/change denominators, and reuse annual resamples across
  overlapping windows. Specify interval construction, seed, replicate count and numerical precision target before
  running it. No arbitrary 10%-of-width threshold or fixed replicate count is mandated by this sheet.
- Report any bootstrap's interpretation as conditional on its model, corpus selection, disease coding and DALYs;
  it does not address missing records or screening/coding error. Assess numerical precision separately from the
  statistical interval width. Percentile intervals need not contain the observed estimate.
- **Sensitivity analyses** vary cause sets, coding/counting or eligibility conventions. They assess dependence
  on assumptions and are not probability-calibrated uncertainty intervals. A simulation assessment can evaluate
  an estimator under stated sparse-count models, but cannot establish that those models represent this corpus.
- Optional **model sensitivity**, not a calibrated confidence interval: use independently obtained Global
  cause/year means and bounds. A mean-preserving log-normal approximation uses
  σ=[ln(upper)−ln(lower)]/(2×1.96), μ=ln(val)−σ²/2. Require positive ordered inputs; report the implied
  mean and quantiles against the source values because this two-parameter fit need not reproduce all three.
  Show independent-year versus shared-across-years normal draws per cause, with causes independent in both
  models; reuse baseline draws across scenarios. These are assumed dependence models, not uncertainty bounds.
  Never sum country bounds to fabricate global bounds or assume perfect country correlation as the default.

### Time, zeros and sensitivity definitions

- Annual is the main specification. Three-year rolling sensitivity windows run 2010–2012 through 2021–2023,
  labelled by middle year; pool counts/DALYs before normalization. For pooled scenarios use base 2010-2012,
  endpoint 2021-2023 and all intervening windows, without a pandemic cutoff. Overlapping-window estimates are dependent.
- Main points are unsmoothed: p=0 contributes 0; p>0,q=0 implies infinite KLD and stops finite plotting.
  Count zero-support bootstrap draws; never discard them silently or add 0.5 only to their empty cells.
  Retain infinite values and report their frequency and consequences for interval endpoints. One infinite draw
  does not automatically invalidate a percentile interval or trigger a switch of estimator. Empirical q=0 does
  not establish an underlying probability of zero. Define any smoothing in advance as a separate estimator,
  applied consistently to points and draws; do not mix smoothed draws into an unsmoothed interval.
- 20-cause sensitivity adds Mental disorders, Transport injuries, Unintentional injuries, and Self-harm and
  interpersonal violence. The 22-cause main analysis additionally includes Other infectious diseases and Other
  non-communicable diseases after explicit name/hierarchy reconciliation. Renormalize both sides on each set.
  All level-2 (22) is the main analysis for every panel (team update); 16 is the appendix comparison and 20 is supplementary.
- Fractional sensitivity: split each study's weight equally across its distinct retained causes, total weight one.
- Rare-cause sensitivity is our explicit adaptation: retain causes with p>=0.01 AND q>=0.01 in every annual
  year 2010–2023, based on observed shares; keep this support fixed across years/scenarios/draws and renormalize
  both distributions. Report excluded and retained causes; fewer than two retained causes is uninformative. Summing retained terms without
  renormalizing is not a KLD.
- Add-one sensitivity: q[c]=(N[c]+1)/(ΣS N+|S|), applied to every cause in observed and bootstrap counts;
  retain unsmoothed p. This research-count smoothing rule is our adaptation, not a documented exact replication.
- LIC/lower-middle-income sensitivity: same country-year rule and matched burden universe as panel 4a below,
  but unique study–cause links per setting. A cross-pool study can enter each pool once. Spell out these groups;
  they differ from the conventional all-low-and-middle-income pool.

### Comparison with the paper

- Paper: KLD 0.18 in 2021 (p. 5); about 48% decline 1999–2019 (Fig. 2a, p. 4; about 50% in p. 3 text),
  and about 60% through 2021.
- Ours: KLD in 2021 (same 16 causes, same formula) and the 2010–2023 change. Differences to state: GBD 2023 vs the
  paper's GBD round; economic evaluations excluding standalone reviews vs PubMed disease research; geography-availability
  selection; 2010 vs 1999 base; title/abstract coding vs MeSH/LLM matching. This is a contextual benchmark,
  not a like-for-like replication or a significance test against 0.18. Do not name the paper's GBD round in captions:
  its data reference (ref. 28, p. 8) is GBD 2019, yet its DALYs run to 2021, which GBD 2019 does not cover.

## Research share / DALY share (panel 4a)

- Unit: one publication–country count per study and country studied (each country counted once per study).
- Income group: World Bank group of the country **in the publication year** (`income_group_pubyear` rule) for
  research; group of the country **in the burden year** for DALYs. Groups pooled: LICs + LMICs vs UMICs + HICs.
- Years: publications and DALYs 2010–2023; compute annual shares using year-specific country groups, then
  average each side with equal year weights before taking the ratio (equations below).
- Causes (v3 change 2): **main = all 22 level-2 causes**; appendix = the 16 source-paper causes. Unspecified level-1
  labels are excluded in both. Each count is shared equally across the study's identified causes **within the
  set in use**, so weights sum to one per count and research shares sum to one per setting. A study whose only
  causes fall outside the set leaves that version's denominator; report how many counts this drops. Burden is
  normalized on the same set.
- Countries: retain the manuscript's fixed 154-country set as the reference specification, document its rationale
  for disease-share comparisons, and quantify excluded research and burden. Compare a broader matched geography,
  all 204 GBD locations with a World Bank group in that year (no population cutoff); manuscript consistency alone does not scientifically justify the population cutoff.
- Label: **Ratio of average annual research share to average annual DALY share** (log scale).
  This summarizes relative average allocation, not consistency of annual alignment; annual deviations can cancel.
- Differs from the 1 Dec v3b manuscript (current income groups, 2023 burden, all level-2 causes, HIC vs pooled
  low- and middle-income). The manuscript will be revised to match this specification (v3 change 3).

### Required loading and panel 4a details

- Burden filters also require All Population. Validate exactly 204 disjoint country/territory locations for
  global KLD. Never sum countries together with regional/global aggregates. Deduplicate identical
  year/location_id/cause_id keys; conflicting duplicates fail. Missing rows are not zero.
- The five current local exports contain no Global rows. An independent matching Global export is required
  for the country-sum comparison; mark it NOT PERFORMED until obtained. Declare numerical rounding tolerance.
- Panel 4a freezes the manuscript's 154-country list from `hee_country_base_v3.countries()`; export/hash it
  and record the population snapshot used for the >=1-million rule. Do not change the cutoff annually.
- Income classification is July of calendar year Y, FY(Y+1), matching `build_income_pubyear_v2.py`, for BOTH
  research and burden. No gap-filling; preserve the documented Taiwan override. Exclude missing country-year
  groups on both sides and report lost studies/counts/DALYs, including shares excluded. This is our calendar-year
  assignment convention, not a classification in force throughout the year. Matching exclusions does not ensure
  absence of selection bias. Do not reuse older FY(Y) or fallback rules. A fixed-2010-income-group sensitivity
  examines changing group composition; it is not inherently preferable and does not identify causal effects.
  Compare it on the common geography available under both rules and report resulting coverage differences.
- Export the fixed cause sets used in 4a (22 main; 16 appendix), excluding unspecified level-1 labels; use the
  same set for burden normalization. The 4a main set equals the KLD 22-cause set. Fail on unmapped labels.
- For each group g, cause c and year t, form fractional publication–country–cause counts R[t,g,c] and DALYs
  B[t,g,c] over the matched country-year coverage. Normalize within group/year on the fixed retained cause set:
  r[t,g,c]=R[t,g,c]/Σc R[t,g,c]; b[t,g,c]=B[t,g,c]/Σc B[t,g,c]. Primary ratio is
  (Σt r[t,g,c]/14)/(Σt b[t,g,c]/14), t=2010,...,2023. Require positive group/year totals on both sides;
  missing annual coverage fails the 14-year summary rather than becoming zero or silently shortening the period.
  This ratio of averages is neither the average annual ratio nor average annual divergence. Report annual ratios
  separately to reveal variation and cancellation across years.
- Cumulative-allocation sensitivity: pool R and B over years first, then normalize each and take the ratio.
  It weights research years by publication totals and burden years by DALY totals; it answers a different
  question and can depart from one even if the annual research and burden shares match in every year.
- Multi-country studies count once in each country, so receive more total weight than single-country studies.
  Report unique studies and publication–country counts. Explain differences from Figure 3's single-country base.
- Zero research ratios cannot be shown at finite log coordinates: label separately without pseudocounts.
  Positive research with zero burden is undefined/infinite and must be flagged.
- Reproduce the old current-income/2023-burden/all-level-2 rule first as a regression check; then separately
  reconcile changed grouping, period, cause set and burden aggregation. Do not assert equality to old manuscript
  values under the new estimand.

### Panel 4a caption (draft; numbers filled by the builder)

> Each dot shows one of 22 GBD level-2 causes: its average annual share of publications divided by its average
> annual share of DALYs, 2010–2023, within low- and lower-middle-income or upper-middle- and high-income
> countries. A ratio of 1 indicates research proportional to burden. Countries are grouped by the World Bank
> classification of each year, for research and DALYs alike, within the same 154 countries with at least one
> million people. Research includes [N] low- and lower-middle-income and [N] upper-middle- and high-income
> publication–country counts with at least one of the 22 causes. Each publication is counted once per country and
> shared equally across its causes, so research shares sum to one within each setting; years are weighted equally.
> Burden is GBD 2023, all ages, both sexes. Results for the reference paper's 16 causes are in the appendix.

Subtitle: "Average research share divided by average DALY share (log scale)".

## Interpretation, diagnostics and methodological references

- Before interpreting trends, report annual cause-coding completeness, review composition, country coverage,
  identifiable changes in source/retrieval coverage, and selected-cause coverage of research and DALYs. Distinguish
  unavailable diagnostics from reassuring results. Compare all evidence with original evaluations; reviews add
  publications, not additional independent original evaluations. Report the 22-cause main analysis alongside
  the restricted 16-cause appendix comparison; do not substitute the stronger restricted-set decline for the main result.
- Fixed-distribution scenarios remain the primary panel 4c specification. Only if additive attribution is needed,
  specify a separate two-factor Shapley calculation: D_ij=KLD(p_i||q_j), baseline i=j=0, endpoint i=j=1;
  research contribution=[(D_01-D_00)+(D_11-D_10)]/2; burden contribution=[(D_10-D_00)+(D_11-D_01)]/2.
  Verify their sum equals D_11-D_00. Report KLD units first. Baseline-relative percentages differ from percentages
  of total change, which are unstable near zero and may be negative or exceed 100%. This is accounting attribution,
  not causal identification; it is optional, not authorization to replace the agreed scenario figure.
- [Davison & Hinkley (1997), Bootstrap Methods and their Application](https://doi.org/10.1017/CBO9780511802843):
  bootstrap foundations; does not itself validate our corpus-specific resampling assumptions.
- [Morris, White & Crowther (2019), Statistics in Medicine](https://doi.org/10.1002/sim.8086): explicit simulation
  targets and performance assessment; does not prescribe our temporal windows or an interval-width cutoff.
- [Cover & Thomas, Chapter 2, relative entropy](https://onlinelibrary.wiley.com/doi/10.1002/0471200611.ch2):
  KLD definition and support conditions, not validation of a sparse-data correction.
- [World Bank classification methodology](https://datahelpdesk.worldbank.org/knowledgebase/articles/378834-how-does-the-world-bank-classify-countries):
  July classification timing; the calendar-year mapping and population cutoff are study-specific conventions.
- [Shorrocks (2013), Journal of Economic Inequality](https://doi.org/10.1007/s10888-011-9214-z):
  order-averaged additive accounting, not causal attribution.

## Owner update: full matched period (2 Dec 2026)

Both KLD panels use annual 2010-2023 data without COVID shading, baseline 2010 and endpoint 2023.
For D=observed, R=research fixed, H=DALYs fixed, report 100*(D_2023/D_2010-1),
100*(R_2023/D_2010-1) and 100*(H_2023/D_2010-1). Bias-diagnostic change is
100*(D_adj_2023/D_adj_2010-1). Report 2023 study-cause links in the footer.
The pooled sensitivity endpoint is 2021-2023. The original paper's pre-pandemic restriction is not
adopted for our main figure. Plotting version v6 derives endpoints directly from the annual CSVs.
Legacy summary JSON fields ending in `_2019` remain historical diagnostics and must not supply
main-figure endpoints. Do not relabel those fields as 2023.

## Adopted y-axis for panel 4c (owner, 2 Dec 2026)

Use absolute research-disease divergence (KLD), not percentage change, on panel 4c's y-axis in BOTH
versions: 22-cause main and 16-cause appendix. Plot D[t], R[t] and H[t] directly for 2010-2023;
all start at observed D[2010], not zero. Percentage-change formulas remain valid for footer summaries.
Current renderer is `scripts/plot_figure4_v7.py`, writing standard `figure4_styled_{22,16}causes`
PNG/PDF/SVG files. The old percentage-axis exports are preserved with `_pct_change` suffix.
See `figure4_current_decisions.md`. This supersedes treating the KLD axis as an undecided preview.
