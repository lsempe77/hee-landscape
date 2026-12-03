# Old ver: Figure 4: decisions the source papers did not settle (v2, 2 Dec 2026)

> Archived historical material. Use CURRENT_ANALYSES.md at the repository root for current entry points. Paths and decisions below describe the earlier version.

> **Superseded cause-set priority (team, 2 Dec 2026): 22 causes MAIN, 16 causes APPENDIX.**
> Read `figure4_current_decisions.md`, plan v3 and formula sheet v4 before implementation.
> Earlier 16-main/22-sensitivity statements below record prior decisions and must not be reinstated.

This note lists every Figure 4 choice that was **not** taken directly from the source paper or from the KLD
literature, with what we decided and why. It summarizes `figure4_formula_sheet_v3.md` and `figure4_kld_plan_v2.md`.

**New in v2 (owner, 2 Dec 2026), responding to the co-author comments on Figure 4:**
- **16 causes are the main set for every panel, including 4a**; all level-2 causes (22) are a sensitivity for
  every panel. Reason: one cause set and one denominator across 4a–4c, and a clean comparison with the paper.
  Cost: mental disorders and the injury groups drop out of the main 4a, so the caption points to the sensitivity.
- **The manuscript will be revised to fit Figure 4** (groups LICs + lower-middle vs upper-middle + high, income
  group of each year, 2010–2023, 16 causes). The earlier "needs agreement with Lucas" items are settled by this.
- **End year stays 2023** (last GBD year); the co-authors' "final 2025 number" is answered with 2023 for our
  trend and 2021 for the comparison with the paper's 0.18.
Those two files remain the specification; page numbers are PDF pages of the paper.

- **Source paper:** Schmallenbach et al., *Nature Medicine* 31, 3101–3109 (2025).
- **KLD literature:** Cover & Thomas, ch. 2 (definition of relative entropy).
- **Methods references:** Davison & Hinkley (bootstrap); Morris et al. (simulation studies); Shorrocks (additive
  attribution); World Bank classification methodology.

## 1. What we did take directly from the sources

- **Formula:** KLD(p‖q) = Σ p ln(p/q) with natural logs. p is the share of DALYs, the reference distribution; q is
  the share of research (paper p. 11).
- **Counting:** one link per study per cause (p. 11).
- **Cause set:** the paper's 16 GBD level-2 causes (p. 10; legends pp. 3, 5).
- **Scenarios:** research held fixed (only DALYs change) and DALYs held fixed (only research changes) (p. 3, Fig. 3).
  The change is shown as a % of the base-year value (p. 3).
- **Pre-pandemic window:** the main period stops at 2019, and later years are shown separately (p. 3).
- **Zero cases (Cover & Thomas):** a cause with zero burden share adds 0. A cause with burden but no research makes
  the KLD infinite. KLD is never negative.

## 2. Where the paper was unclear or silent, and what we decided

| Topic | What the paper says | Our decision | Why |
|---|---|---|---|
| Causes with no research | Its sensitivity check leaves out "near-zero" values and uses Laplace smoothing; the exact rule is not given (p. 11). | **Main:** no smoothing. If a cause has burden but no studies, record infinity and stop plotting that point; never invent counts. **Sensitivity:** add one study to every cause, q=(N+1)/(ΣN+number of causes), with DALY shares unchanged. | Smoothing changes the estimate, so it is a separate estimator. Adding a pseudo-count only to empty cells would mix the two estimators. |
| Rare causes | "Near-zero" causes left out; no threshold or method given. | Keep causes whose burden and research shares are both ≥1% in **every** year 2010–2023. The same set is used for all years and scenarios, and both distributions are rescaled to sum to 1. Report which causes drop out; fewer than 2 retained causes is uninformative. | A fixed set stops the line jumping when a cause crosses 1%. Rescaling is required for a valid KLD. |
| Uncertainty | Simulates DALYs from log-normal distributions built from IHME means and bounds (p. 11). It does not say how the distributions were fitted or how countries, causes and years were linked. | **No compulsory uncertainty band.** Show the observed values and say in the caption which uncertainty is not measured. Optional extras are allowed but labelled for what they are (below). | We cannot copy a method that isn't fully described, and an invented version should not be presented as the paper's. |
| GBD round | Reference 28 says GBD 2019, yet its data run to 2021, which GBD 2019 does not cover (p. 8). | We use GBD 2023. Captions do not name the paper's GBD round. | The round cannot be confirmed. |
| Headline decline | About 48% to 2019 (Fig. 2a, p. 4); "about 50%" in the text (p. 3); about 60% to 2021. | Quote 48% to 2019 and 60% to 2021, and compare our 2021 value with the paper's 0.18 (p. 5) as **context only**, not as a test. | The corpus, coding and geography differ too much for a like-for-like test. |

## 3. Choices forced by our data being different

| Topic | Paper | Our decision | Why |
|---|---|---|---|
| What counts as research | PubMed disease research | All included v3b economic evidence (56,349), **including reviews**. Sensitivity: evaluations only (46,261). | This is the HEE base. Reviews add publications, not new independent evaluations, so we test without them. |
| Geography | Only articles with a geolocated first-author affiliation (about 89%) | Global series uses **all** studies with a retained cause, including those with no country named. | We code the country studied, not author location; leaving studies out would shrink the base. |
| Start year | 1999 | **2010** | Our data and the GBD exports start in 2010. |
| End year | 2021 | **2023**, with no burden carried forward to 2024–25. | 2023 is the last GBD year. Carrying burden forward would create years where only research changes. |
| Periods for scenarios | 1999 → 2019 | 2010 to 2023. Pooled sensitivity: 2010-2012 to 2021-2023 (owner update). | These are our study choices, not prescribed by any source. |
| Main time unit | Annual | **Annual is the main result.** Three-year rolling windows (labelled by middle year, counts pooled before shares are taken) are a sensitivity. | Matches the year-by-year question. The window choice can change the answer materially, so it must not be picked after seeing results. |
| % change base | Base-year divergence | Every line's change is divided by the same observed 2010 value. | The three lines start equal in 2010, so they are comparable. |
| Income groups | Not used in the global analysis; regional analyses use first-author country | Sensitivity: low-income + lower-middle-income countries vs upper-middle + high, by country studied, with burden matched to the same countries. | A pooled low- and middle-income group is dominated by upper-middle-income countries, which hides the poorest settings. |
| Cause-set extensions | 16 causes main | 20 causes (adds mental disorders and three injury groups) and 22 causes (adds the two "other" groups) as sensitivities; fractional counting (each study's weight split across its causes) as a sensitivity. | Tests whether the result depends on which diseases are included. |

## 4. Additions that are entirely ours

- **Small-sample bias check (required).** The estimated KLD is pushed upwards when there are few studies, roughly by
  (1/2N)·Σ p(1−q)/q. Because study numbers roughly double from 2010 to 2019 (1,233 → 2,399 links), part of any fall
  could come from this alone: on v3b the bias is 0.0089 (2010) and 0.0041 (2019) for 16 causes, about 1 percentage point of the 2010–2019 change. We report the bias each year and the
  trend after removing it, next to the observed trend; it does not replace the observed trend. The check treats
  links as independent, which they nearly are: about 1.04 links per study.
- **Additive split (optional).** If someone needs "how much is research vs burden" to add up exactly, use the
  two-factor Shapley split (Shorrocks). It is accounting, not cause and effect, and it does not replace panel 4c.
- **Optional uncertainty extras**, each labelled for what it is:
  - **IHME draws:** used only if their documentation shows how draws are linked across countries, causes and years.
    Any band from them is conditional on our research corpus.
  - **Log-normal model:** fitted from a Global GBD export with σ=[ln(upper)−ln(lower)]/3.92 and μ=ln(val)−σ²/2.
    Show draws that are independent across years and draws shared across years. Call it a model sensitivity,
    never a confidence interval, and never add up country bounds to make global bounds.
  - **Study-resampling bootstrap:** only after writing down what repeated "publication process" it assumes.
    Neither Davison & Hinkley nor Morris et al. fixes a number of draws or a stopping rule for us.

## 5. Panel 4a (not in the paper at all)

| Topic | Decision | Why |
|---|---|---|
| Measure | Average annual research share ÷ average annual DALY share, 2010–2023, each year weighted equally (log scale). | Describes average allocation. Annual ratios and cumulative pooling are sensitivities, because each answers a different question. |
| Income year | World Bank group published in **July of year Y (FY Y+1)**, for both studies and burden. No gap-filling (Venezuela and South Sudan gaps stay excluded). Taiwan kept as high income. | World Bank methodology gives the July timing; mapping it to a calendar year is our convention. Gap-filling would invent data. |
| Groups | Low + lower-middle vs upper-middle + high. | Owner's design. |
| Countries | Reference: the manuscript's 154 countries (≥1 million people), frozen and hashed. Comparison: all 204 GBD locations with a World Bank group in that year. | Matching the manuscript does not by itself justify the population cutoff, so we show both. |
| Group changes over time | Sensitivity with every country kept in its 2010 group. | Shows how much countries moving between groups matters. |
| Counting | One count per study per country, split equally across the study's level-2 causes; unspecified labels excluded. | Same rule as the manuscript. |
| Zeros | Zero research is labelled separately, without adding fake counts; zero burden is flagged as undefined. | Avoids invented values on a log scale. |
| Causes | **Main: the 16 KLD causes. Sensitivity: all level-2 (22).** | Same set as 4b/4c (owner, 2 Dec 2026). |
| Manuscript difference | The 1 Dec manuscript uses current income groups, 2023 burden and all level-2 causes. Reproduce that first as a regression check, then switch. | The manuscript will be revised to match Figure 4 (owner, 2 Dec 2026). |

## 6. Still open

- ~~Global GBD export~~ **Obtained 2 Dec 2026**: `data/data/IHME-GBD_2023_DATA-a30bdec8-1.csv` (GBD 2023; 308 rows
  = 22 level-2 causes × 2010–2023; DALYs, Number, all ages, both sexes, All Population; bounds ordered in every row).
  Country-sum check: the 204 countries sum to 99.90–99.92% of Global all-cause DALYs each year. The largest cell gap
  is −0.39% (2010, unintentional injuries); most are about −0.1%. KLD with Global instead of country-sum shares differs
  by ≤0.00012 (2010) and about 0.00005 in other years.
  **Decision (owner, 2 Dec 2026): the main global KLD (4b/4c) uses this IHME Global export** (`location_name`
  Global, `val`). This replaces "sum of 204 locations" in formula sheet v2 (carried into formula sheet v3). It is
  IHME's own global estimate and matches the paper's "global DALYs". Country files are still used for the
  income-group sensitivities (no Global row exists for them) and for the country-sum cross-check.
  **Cross-check of the country files against Global (owner, 2 Dec 2026).** There is no published standard
  tolerance, so the check has four parts:
  1. **Exact structural checks, no tolerance:** exactly 204 unique locations; no duplicate keys; complete
     country × cause × year grid; filters DALYs / Number / All ages / Both / All Population. All pass.
  2. **IHME's own uncertainty as the yardstick:** the country sum lies inside the Global 95% uncertainty interval in
     308/308 cause–years, and the largest gap is 2.7% of the interval half-width. This is supporting evidence, not a
     sole test, because the intervals are wide (half-width 4–51% of the value).
  3. **Full reporting:** the country sum is 99.90–99.92% of Global all-cause DALYs each year; the largest cell gap
     is 0.39%; switching between Global and the country sum changes the KLD by ≤0.00012.
  4. **Safety-net stop rule:** the builder fails if any cause–year country sum differs from Global by more than
     **1%**. This threshold was set after inspecting the data. Rationale: it is about ten times IHME's usual gap
     (about 0.1%), and the errors it guards against (duplicated countries, wrong measure or metric) are far larger. Keep the file **out of** `data/raw/GBD data/`: loaders
  read every `IHME-GBD_2023_DATA-*.csv` there and expect country rows only.
- ~~Whether the manuscript should also move to the publication-year income rule~~ **Settled 2 Dec 2026**: the
  manuscript is revised to match Figure 4.
- Uppermost title says "Health economic evaluations"; the house wording rule asks for "economic evidence" because
  the base includes reviews. **To flag to the co-authors.**

## Owner update (2 Dec 2026): main figure endpoint

Both KLD panels now use the full matched 2010-2023 period, without COVID shading. The
pre-pandemic restriction described above belongs to the source paper, not our main analysis.
The scenario baseline remains 2010; 2019 numbers above are historical diagnostics.
