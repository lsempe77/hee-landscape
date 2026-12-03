> Current population decision (owner, 3 Dec 2026): all KLD figures and Figure 4 panels use
> economic evaluations only: `is_full_eval == "TRUE"` OR `review_has_original_evaluation == "Yes"`.
> Exclude standalone reviews. The subset is 46,261 of the 56,349 v3b studies before time/cause restrictions.
> This supersedes any earlier all-evidence population instruction below. See `figure4_current_decisions.md`.
> Weighted companions use sum(N_year * observed_KLD_year) / sum(N_year), 2010–2023;
> N_year counts unique contributing evaluations within each cause set, not cause links.

# Figure 4 plan: research share vs disease burden, and alignment over time (v3, 2 Dec 2026)
## Current team decision (2 Dec 2026): read first

**22 causes are MAIN; 16 causes are APPENDIX, for all three panels.** This supersedes the earlier 16-main
choice. Use the same cause set for research and burden within a version. The team chose the broader set as
the manuscript's main analysis; this is not a change to the KLD formula or underlying calculated values.
Both KLD panels cover 2010-2023 without pandemic shading or a source-paper marker. Keep the 2010 baseline.
The 16-cause reference-paper comparison remains contextual and belongs in the appendix/discussion.
See `figure4_current_decisions.md` for output locations, plotting versions and handoff instructions.


Earlier v2 (2 Dec 2026) added to v1, as agreed with the owner: a required small-sample bias diagnostic (decision 11),
a concrete definition of broader matched coverage (decision 10), obtaining the GBD Global export, and two tiers of
verification checks. Formula sheet: `methods/figure4_formula_sheet_v4.md`.

Status: overall design and the final revised methodological recommendations agreed with the owner on
2 Dec 2026. This revision supersedes the earlier mandatory bootstrap band, automatic zero-draw switch and
cumulative primary panel 4a calculation. The plan was finalized after preliminary inspection, not preregistered.
Study-specific choices are distinguished from literature-supported principles in the formula sheet, which is
the acceptance specification. Optional inference requires additional specification before implementation.
The results and verification will be written up in
`methods/figure4_validation_v1.md` when the build is done.

## Figure

- Uppermost title: Health economic evidence (including reviews)
- Main title: Does research align with disease burden? Research shares and trends in alignment over time
- 4a: **Ratio of average annual research share to average annual DALY share** (log scale), by GBD level-2
  cause, LICs/lower-middle-income countries versus UMICs/HICs. Average each side equally across 2010–2023,
  then take the ratio. This describes relative average allocation; it does not measure consistency of annual
  alignment. Annual deviations can cancel. Annual ratios and cumulative-allocation ratios are sensitivities.
- 4b: global research–disease divergence (KLD) over time.
- 4c: observed KLD vs research held fixed vs DALYs held fixed (only DALYs change / only research changes).
  These scenarios are not additive contributions or causal effects; their changes need not sum to observed change.

Why include the KLD (owner's notes): (1) trends over time; (2) a falling divergence would be a finding, and the
2021 value provides a contextual benchmark against the source paper's PubMed disease-research estimate; (3) if a fall is driven by
DALYs rather than research (as in the paper), funders still have room to steer research.

Source paper: Schmallenbach L, et al. *Nature Medicine* 31, 3101–3109 (2025), doi:10.1038/s41591-025-03923-0;
`data/Schmallenbach .pdf` (the space in the file name is a thin space, U+2009).

The source paper reports approximately 48% decline through 2019 and 60% through 2021 (Fig. 2a, PDF p. 4),
not 60% through 2019. Proportionality to DALYs is a descriptive benchmark, not a complete rule for allocating
evaluation resources: decision needs, costs, uncertainty and existing evidence also matter. No declining result
is presumed. The paper's final sample required geolocated first-author affiliations; ours does not.

## Design decisions and review corrections (2 Dec 2026)

| # | Decision | Reason |
|---|---|---|
| 1 | Series ends in 2023; 2023 DALYs are **not** carried forward to 2024–25. | Last observed burden year; carrying burden forward creates an extension in which only research changes. The paper's 2021 KLD 0.18 (p. 5) is a contextual benchmark. |
| 2 | 4b/4c show a **global** observed series (all included evidence vs global DALYs), with the paper's causes and link counting. | Retains owner design but is not a like-for-like replication: different corpus, geography selection, coding and GBD round. Quantify income-setting composition among retained studies before claiming how much it drives this series. LIC/lower-middle-income settings are a sensitivity. |
| 3 | Annual scenarios: baseline 2010, endpoint 2023. Pooled sensitivity: baseline 2010-2012, endpoint 2021-2023. | First available period; these windows are study choices, not a literature-prescribed optimum. |
| 4 | Both KLD panels run through 2023, without COVID shading. | Owner update: show all matched research and burden years; the original brief did not request a pre-pandemic restriction. |
| 5 | **Year-specific income rule**: July classification in year Y, FY(Y+1), for studies and burden; no gap-filling. 4a uses 2010–2023 on both sides. | Owner's year-specific design, made explicit. The manuscript uses current groups and 2023 burden, so report this difference and coordinate any wider switch with Lucas. The existing population snapshot defines a fixed eligibility list; annual population rates would require additional data, not be impossible in principle. |
| 6 | Annual KLD main; predefined three-year pooling as complementary sensitivity. | Matches the year-specific time-series question. Pooling describes broader periods, not merely a more precise version of the same estimand. Do not choose resolution by interval width. Current global 16-cause counts are positive (minimum 10, 2010–2023). |
| 7 | All included evidence main; evaluations-only sensitivity (46,261 before period/cause restrictions). | Review correction: preserves the all-study design while fixing evaluation-only wording; 10,088 standalone reviews remain in the main base. |
| 8 | Descriptive estimates first; no mandatory band. Suitable DALY draws may quantify burden uncertainty conditional on the research corpus. Publication bootstrap remains supplementary pending an explicit inferential model. | Matching draw numbers alone does not prove coherence. Sensitivity ranges are not confidence intervals. No arbitrary replicate count/stability cutoff or unsupported combined band. |
| 9 | Panel 4a uses equal-year average shares, followed by their ratio; cumulative allocation is a sensitivity. | Avoid conflating average allocation with either cumulative allocation or average annual divergence. Formula sheet defines these distinct quantities. |
| 10 | Retain/document the reference 154-country list; justify its cutoff for this analysis and compare broader matched coverage: all 204 GBD locations with a World Bank group in that year (no population cutoff). Add fixed-2010-income sensitivity. | Manuscript consistency alone does not validate the cutoff. Group transitions and country-year exclusions can affect comparisons; matching exclusions is necessary but does not remove selection bias. |
| 11 | **Required small-sample bias diagnostic** for every KLD series: report the first-order bias of the plug-in estimate, ≈ (1/2Nₜ)·Σc p[t,c](1−q[t,c])/q[t,c], per year, and the observed and scenario trends after subtracting it. | Annual links rise from 1,233 (2010) to 2,399 (2019) and 2,880 (2023). With October shares the bias is about 0.009 in 2010 and 0.0045 in 2019, roughly 2 percentage points of an apparent ~20% decline, and it falls in the research-varies scenario. Approximate: it treats links as independent multinomial draws, which multi-cause studies are not. |

Caption requirements for 4b/4c: economic evidence includes reviews; global research includes studies without a
named country. KLD uses natural logs, DALY shares as reference, and study–cause-link shares conditional on the
selected 22 causes in the main figure (16 in the appendix). Zero means equal shares within that set. The source paper is a contextual benchmark with
different corpus and geography selection. State which uncertainties are unquantified; if intervals are shown,
identify their source, conditioning and assumptions. Sensitivity ranges are not confidence intervals.
Explain the 2023 cutoff (last available DALYs); panel c compares full-period fixed-distribution scenarios,
not an additive decomposition. Spell out LIC/lower-middle-income sensitivity groups. Panel 4a has a different
country universe, full level-2 cause set and fractional publication–country counting; explain those differences.
Its ratio of average annual shares is not an average of ratios or a measure of annual consistency.

## Reuse

- KLD maths: `scripts/build_kld_replication_v2.py` (Oct 2026, LLM-written; reads **v2** files). Reused only after
  the code review below; loaders replaced with v3b ones (`read_master()`, `HEE_BASE=v3b`).
  Explicitly filter every long input by included IDs; the environment variable alone is not proof of filtering.
  Do not inherit the old unnormalized rare-cause calculation, zero-only pseudocounts, FY(Y) income lookup or
  country gap-filling rules. Regression agreement does not validate a known bug.
- 4a: the logic of `scripts/build_gbd_figures_v3.py` / `hee_country_base_v3.py` (current groups), adapted to the
  publication-year rule and the LIC/LMIC vs UMIC/HIC grouping in a new versioned script.

## Steps

1. Pull the paper's method details and numbers from the PDF, with page references, into a formula sheet: KLD
   direction and log base, counting rule, cause set, DALY aggregation, scenario definitions, uncertainty method.
2. `scripts/build_figure4_data_v2.py` (`HEE_BASE=v3b`): computes everything and writes `figure4_summary.json` and
   source CSVs, inclusion/exclusion reconciliations and diagnostics to `exports/figure4_v1/`.
   Cache keys must include input hashes, cause/country manifests, settings, seed and code version; invalidate
   cached draws whenever any changes. Optional simulation requires a documented target, dependence/resampling
   unit, interval method and numerical precision criterion first; the formula sheet does not mandate a bootstrap.
3. `scripts/plot_figure4_v7.py`: draws the panels from the JSON only, in the style of Figure 3 v5.
4. `scripts/verify_figure4_v2.py`: prints PASS/FAIL/NOT PERFORMED/NOT APPLICABLE, with reasons, for the checks below.
5. `methods/figure4_validation_v1.md`: what, why, how, verification results, comparison with the paper.

## Verification

Two tiers. **Tier 1 (must PASS before any panel is drawn):** A2 data-loader checks, A3 unit tests, A4 independent
re-implementation, A5 assertions, B2 base reconciliation, B3 shares sum to 1, and the decision-11 bias diagnostic
being computed. **Tier 2 (reported, do not block drawing):** A1/A6 review write-ups, B1 regression, B4 sensitivities,
B5 uncertainty, B6 trend diagnostics. A Tier 2 result can still change the interpretation or caption.

### A. Verification and review (historical code reviews are archived)

1. Line-by-line review of every function against the formula sheet, with paper page references.
2. Data-loader checks:
   - HEE cause names match GBD `cause_name` exactly (no silent drops);
   - GBD filters: measure = DALYs, metric = Number, All ages, Both sexes, All Population;
   - identical duplicate keys may be deduplicated; conflicting duplicates fail; validate complete country/year/cause grids;
   - exactly 204 disjoint locations in global sums; compare to an independent matching Global export with a declared
     rounding tolerance. Current exports have no Global rows: **obtain the Global export (GBD Results tool: DALYs,
     Number, all ages, both sexes, 2010–2023, level-2 causes, with upper/lower bounds)**; until then mark the check
     NOT PERFORMED. The same export supplies the bounds for the optional log-normal sensitivity;
   - all 56,349 included IDs are accounted for through explicit period/cause/geography exclusions, not all retained
     in every panel; evaluations-only subset is 46,261 before those restrictions;
   - fixed 154-country manifest, population-snapshot provenance and substantive cutoff rationale; quantify
     research/burden shares excluded, and broader matched coverage where feasible. Identical country-year income
     exclusions on both sides; historical test cases verify FY(Y+1), no gap-filling and fixed-2010 sensitivity;
   - any zero-fill is counted and reported.
3. Known-answer unit tests: toy distributions with hand-calculated KLD; identical distributions give 0; at the base
   year, both scenarios equal the observed value in points AND each replicate; asymmetry tests detect reversed
   KLD; zero-support tests; rare-cause renormalization; nonnegative KLD within numerical tolerance;
   if resampling is justified, test shared baseline samples, complete multi-cause vectors and overlap reuse.
   Panel 4a: verify annual shares, equal-year averaging and ratio order; no missing year silently dropped.
   Use a toy example with matching annual distributions but changing totals to distinguish cumulative ratios.
4. Independent re-implementation of the point estimates, written from the formula sheet, not from the builder code;
   must agree to 1e-9.
5. Assertions inside the builders so broken assumptions stop the run.
6. Code review of the new scripts against the spec; this is a requirement, not a claim that a `/code-review`
   command exists or that a review has already passed.

### B. Results checks

1. Regression: diagnose agreement/differences on exact October inputs and settings; report legacy and corrected
   results separately if a bug is found. New uncertainty methods need not reproduce old intervals. For 4a,
   reproduce the current-income/2023-burden rule before switching, then separate the effects of time, grouping
   and burden aggregation. Agreement to a known bug is not acceptance.
2. Base reconciliation: 56,349 → eligible → disease-coded → per year; 4a counts reconciled with Figure 3 v5
   (`research_gap_numbers.json`) and the manuscript denominators, explaining Figure 3's single-country versus
   4a's publication–country base. Report cause-coding coverage over time; bootstrap cannot correct missing coding.
3. Shares sum to 1. If simulation is used: reproducible seed, documented dependence assumptions, finite/infinite
   draw counts and endpoint consequences, ordered intervals and numerical precision. One infinite draw does not
   trigger an estimator switch; percentile non-containment is investigated, not automatic failure.
4. Report all prespecified sensitivities, not only favourable ones: 20/22 causes, fractional counting,
   renormalized fixed-support rare-cause exclusion, add-one smoothing, evaluations-only, LIC/lower-middle-income
   settings, rolling windows, panel 4a annual/cumulative ratios, fixed-2010 income groups and broader matched
   country coverage (decision 10). Report unavailable analyses explicitly. For the rare-cause sensitivity, report how
   many causes survive the every-year 1% rule. See formula sheet for definitions.
5. If suitable documented IHME draws are unavailable, report point estimates with unpropagated DALY uncertainty.
   Any DALY-only interval is conditional on research/coding. Optional log-normal model exercises report fitting
   errors and dependence assumptions; do not call them calibrated CIs. Publication bootstrap is conditional on
   its separately specified inferential model; validation under simulated models does not establish their truth.
6. Before interpreting a trend, assess annual coding completeness, review composition, country coverage and
   identifiable source/retrieval changes. Report selected-cause coverage and broader-cause results before making
   overall alignment claims. Reviews contribute publications, not additional independent original evaluations.

## Optional attribution and references

Panel 4c remains a scenario comparison. If additive attribution is required, separately implement the two-factor
Shapley formulas in the formula sheet and test exact additivity. Report KLD-unit contributions first, distinguish
baseline-relative percentages from shares of total change, and avoid causal language. This option does not replace
the agreed panel automatically.

The formula sheet links Davison & Hinkley (1997), Morris et al. (2019), Cover & Thomas, World Bank methodology
and Shorrocks (2013), specifying what each supports. These references do not prescribe our exact window lengths,
country cutoff, averaging convention or corpus-specific inferential model.

## Owner update: full matched period (2 Dec 2026)

Both main KLD panels now run from 2010 through 2023, with the 2010 baseline retained. Remove COVID-era
shading and labels. Use 2023 for scenario endpoint labels, link counts and headline percentage changes;
2019 values remain available as historical/pre-pandemic diagnostics, not the main endpoint. Three-year
pooled sensitivity uses 2010-2012 versus 2021-2023 and includes intervening windows without a pandemic
cutoff. Plotting source: `scripts/plot_figure4_v7.py`, reading the existing verified annual CSVs through 2023.
The source paper's 1999-2019 restriction is described only as its methodological choice. No values are
projected beyond available DALYs; no causal COVID attribution is made. Earlier plotting versions are retained.

## Adopted y-axis for panel 4c (owner, 2 Dec 2026)

Use absolute research-disease divergence (KLD), not percentage change, on panel 4c's y-axis in BOTH
versions: 22-cause main and 16-cause appendix. Plot D[t], R[t] and H[t] directly for 2010-2023;
all start at observed D[2010], not zero. Percentage-change formulas remain valid for footer summaries.
Current renderer is `scripts/plot_figure4_v7.py`, writing standard `figure4_styled_{22,16}causes`
PNG/PDF/SVG files. The old percentage-axis exports are preserved with `_pct_change` suffix.
See `figure4_current_decisions.md`. This supersedes treating the KLD axis as an undecided preview.

Current execution and artifact-validation order is defined by `scripts/run_figure4_validation_v1.py`.
Validation report and logs, not old code-review snapshots, record the checks on the current outputs.
