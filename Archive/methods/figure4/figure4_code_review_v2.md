# Old ver: Figure 4 check A6: code review of `build_figure4_data_v1.py` (v2, 2 Dec 2026)

> Archived historical material. Use CURRENT_ANALYSES.md at the repository root for current entry points. Paths and decisions below describe the earlier version.

Plan check A6 (`methods/figure4_kld_plan_v2.md`, "Verification"): written review of the new builder against
`methods/figure4_formula_sheet_v3.md`, function by function. `figure4_code_review_v1.md` (A1) reviewed the October
scripts and listed what must not be inherited (R1–R11); this file reviews the replacement. Nothing was edited.
Facts marked "checked" were confirmed with read-only queries on the v3b inputs (`HEE_BASE=v3b`) on 2 Dec 2026.

**Verdict.** No calculation error. Every formula the builder implements matches the formula sheet. Tier 1 (unit tests,
independent re-implementation to 1e-9, base reconciliation) and the B1 4a regression (`regress_figure4_4a_v1.py`,
steps 3b and 4 equal the builder's outputs to about 1e-15) agree with this. The ISSUES below are all **reporting, provenance or
robustness gaps**, not wrong numbers on the current inputs, plus the sensitivities the builder does not yet run (see
the B4 list in the session report and the v2 plan). None blocks drawing (they are Tier 2).

PASS = implements the spec item correctly. ISSUE = the spec asks for something the function does not do, or does
only under conditions the current data happen to meet. Severity: **minor** = robustness/reporting; **moderate** = a
required output missing.

## Constants (L45–65)

| Item | Result | Note |
|---|---|---|
| `YEARS` 2010–2023, `BASE` 2010, `END` 2019 | PASS | Decisions 1, 3, 4. |
| `CAUSES_16` = the paper's 16 level-2 causes | PASS | Matches the formula-sheet list word for word (p. 10; legends pp. 3, 5). |
| `EXTRA_6` / `CAUSE_SETS["22"]` | PASS | 20-cause additions plus the two "other" groups. The 20-cause set itself is **not** defined (see B4). |
| `NOT_STATED` | PASS | The two unspecified level-1 labels are excluded in both versions. |
| `POOLS` LICs+LMICs vs UMICs+HICs, spelled-out labels | PASS | No ambiguous "LMIC" label (income-abbreviation rule). |
| `GBD_FILTER` incl. All Population | PASS | `measure_id` 2 = DALYs. |
| `PAPER` 0.18 / −48% / −60% | PASS | p. 5; Fig. 2a, p. 4. |

## KLD helpers

| Function | Spec item | Result | Note |
|---|---|---|---|
| `kld` L68–77 | Σ p ln(p/q), natural log; p=0 adds 0; p>0, q=0 → ∞ | PASS | Fixes October latent p=0 → NaN. Iterates over p's keys only; callers always pass the same cause set S, so no q mass is ignored. |
| `shares` L80–84 | Proportions summing to 1 on fixed S; zero total fails | PASS | Missing causes count as 0 research, which is correct for link counts (not for burden; burden completeness is asserted in the loaders). Does not reject negative inputs (cannot occur in counts or DALYs). |
| `bias` L87–91 | (1/2N)·Σ p(1−q)/q; ∞ if any q=0 | PASS | Matches decision 11. |

## Loaders

| Function | Spec item | Result | Note |
|---|---|---|---|
| `load_base` L95–100 | Included base via `hee_paths_v3b.read_master()`; 56,349 | PASS | Fixes R9/R10. Asserts unique IDs = rows = 56,349. Publication year from master (checked: identical to the geo-file year in all 42,100 geo rows; master years 2010–2026). |
| `load_causes` L103–112 | Explicit ID filter; fail on unmapped labels; drop unspecified labels; deduplicate links | PASS | Reports rows dropped outside the base (0 on `gbd_disease_long_v3b.csv`). |
| `_gbd_filter` L115–118 | DALYs, Number, All ages, Both, All Population | PASS | Checked: all five country files are All Population only. |
| `load_global` L121–127 | IHME Global export (v3 change 1); one location; no duplicate keys; 22 causes × 14 years | PASS | Asserts are jointly exact (cause set, years ⊇ 2010–2023, 308 rows). Does not check that bounds are ordered (only needed for the optional log-normal sensitivity; checked once in own-decisions §6). |
| `load_country` L130–145 | Identical duplicates dropped, conflicts fail; 204 locations mapped 1:1; complete grid; no aggregates | PASS, ISSUE (minor) | Completeness is asserted by row **count** (204×22×14) after deduplication, without asserting that the year set is exactly 2010–2023. The current files contain exactly 2010–2023 (checked), so the count implies a complete grid. A future file with an extra year and a missing one would pass. **Fix (v2):** assert `set(g.year) == set(YEARS)` or check the full product of keys. |
| `cross_check` L148–158 | Country sum vs Global per cause–year, 1% stop rule (own decisions §6.4) | PASS | Max gap 0.39% (summary). Exports every cell. The supporting "inside IHME UI" count (§6.2) is not recomputed here; it was a one-off check. |
| `frozen_countries` L161–176 | Freeze manuscript 154 list, export + hash, fail on change | PASS, ISSUE (minor) | Fixes most of R11. Still missing: **population-snapshot provenance** ("record the population snapshot used for the ≥1-million rule"): the builder records no source or year for `countries.json` `pop`. Also, the first run writes the manifest and later runs compare with it, so nothing anchors the hash independently. **Fix (v2):** write the pop source/year and the hash into the summary, and quote the hash in the formula sheet or `methods/figure4_kld_v1.md`. |

## Panels

| Function | Spec item | Result | Note |
|---|---|---|---|
| `kld_panels` counting L181–195 | One link per study per cause; studies with no cause in S leave the denominator | PASS | `cs & set(S)` on deduplicated sets. |
| `kld_panels` p, q L196–197 | p from IHME Global on S; q from links on S | PASS | |
| `kld_panels` D, R, H L200–202 | D=KLD(pₜ‖qₜ), R=KLD(pₜ‖q₂₀₁₀), H=KLD(p₂₀₁₀‖qₜ) | PASS | Equal at 2010 by construction (unit-tested). |
| `kld_panels` % change L215–216 | 100·(Lₜ/D₂₀₁₀ − 1) for all three; D₂₀₁₀ > 0 | PASS | Asserted, including finiteness. |
| `kld_panels` bias L203–205 | D: Nₜ, qₜ; R: N₂₀₁₀, q₂₀₁₀; H: Nₜ, p₂₀₁₀ | PASS | Exactly as the formula sheet. |
| `kld_panels` bias reporting | "Report bias[t] per year for D, R and H, and the bias-subtracted series **and 2010–2019 changes**" | ISSUE (minor) | Levels for all three are in `kld_annual_*.csv`, but the summary only gives the bias-adjusted 2010–2019 change for D (−29.7% vs −30.7%, 16 causes). The R and H bias-adjusted changes are not computed, and their denominator is unspecified: D₂₀₁₀ − bias_D₂₀₁₀ is the natural choice. **Fix (v2):** add both, with that denominator stated. |
| `kld_panels` exports L210–222 | Per year: included/excluded studies, links, fraction of all-cause DALYs covered; zero-research causes | PASS | Excluded studies = `studies_in_base − studies_with_cause`. The "all-cause" fraction uses the sum of the 22 level-2 causes, which partition GBD all causes, so it is the same thing. |
| `kld_panels` infinite handling | p>0, q=0 → ∞; stops finite plotting; recorded | PASS | `zero_research_causes` column. ∞ propagates to the change columns and would fail no assertion except at 2010. Not triggered (16-cause minimum count 10). |
| `kld_panels` time scope | 4b 2010–2023; 4c 2010–2019 | PASS (builder), note | The builder computes R and H for all years and leaves the 4c restriction to the plot. `plot_figure4_v2.py` cuts 4c at 2019 (L336, L352). `plot_figure4_v3.py` (2 Dec) draws both KLD panels over 2010–2023 with no pandemic shading and reports 2010–2023 changes. **Accepted by the owner on 2 Dec 2026** (changes made with another LLM). This supersedes decision 4 / formula sheet v3 "4c: 2010–2019"; the spec should be updated to match (formula sheet v4). |
| `panel_a` geo filter L227–229 | Included IDs; no special places; frozen 154; 2010–2023; one count per study–country | PASS | |
| `panel_a` income L234 | July of Y = FY(Y+1), both sides, no gap-filling, Taiwan override | PASS | Via `build_income_pubyear_v2.group_at` (fixes R3/R4). Same function on both sides, so the country-year exclusions match (fixes R6). |
| `panel_a` research weights L239–245 | 1/|causes in S| per count; shares sum to 1 per setting | PASS | |
| `panel_a` burden L246–255 | Same 154 countries, same set S, group in the burden year | PASS | |
| `panel_a` ratio L257–272 | r, b normalized within pool/year; positive totals every year; (Σr/14)/(Σb/14) | PASS | Asserts every year present, so the period is never silently shortened. Annual ratios exported. B1 regression reproduces it independently (1e-15). |
| `panel_a` zeros | Zero research flagged; positive research with zero burden flagged undefined | PASS, ISSUE (minor) | `zero_research` flag present. Zero burden returns `ratio=None` with no separate "undefined/infinite" flag. Not triggered (all 154 countries have DALYs in every cause). **Fix (v2):** add `undefined_zero_burden`. |
| `panel_a` accounting L273–276 | Report lost studies/counts/**DALYs, including shares excluded**; unique studies and counts | ISSUE (moderate) | Reports counts by pool, counts without a cause in S, unique studies and the excluded country-years (SSD 2010–11, VEN 2021–23). It does **not** report the excluded DALYs or their share, or research/burden outside the 154 countries ("quantify excluded research and burden"). `counts_no_income_group` is omitted from the JSON when it is 0, not written as 0. **Fix (v2):** export DALYs excluded per year and as a share, outside-154 research counts and burden share, and always write zero counters. |
| `write_csv` L280–284 | — | PASS | Writes `inf` as the string "inf"; readers must handle it. |
| `main` L287–332 | Writes all outputs; summary JSON | PASS, ISSUE (minor) | The plan (step 2) names `exports/manuscript_figure4_v1/` and `figure4_numbers.json`; the builder writes `exports/figure4_v1/figure4_summary.json`. Harmless, but the plan or `figure4_kld_v1.md` should say so. No input-file hashes, settings or code version are recorded (the plan's provenance requirement; strictly mandatory only for cached draws, and nothing is cached). **Fix (v2):** record SHA-256 of each input file and the script name/version in the summary. |

## Spec items not implemented (sensitivities; not code defects)

20-cause KLD, fractional counting, rare-cause fixed-support, add-one, evaluations-only, rolling 3-year windows (and the
pooled 2010–12 → 2017–19 scenario), LIC/lower-middle KLD sensitivity, 4a cumulative-allocation ratio, fixed-2010 income
groups, broader 204-location coverage, optional Shapley split. See the B4 list and `build_figure4_data_v2.py` plan.

## Summary

| Count | |
|---|---|
| PASS items | 33 (constants 7, helpers 3, loaders 7, panels 14, output 2); 3 of these also carry a minor ISSUE |
| ISSUE (moderate) | 1: 4a exclusion accounting (DALYs/shares excluded; outside-154 coverage) |
| ISSUE (minor) | 6: year-set assertion; population-snapshot provenance and independent hash anchor; R/H bias-adjusted changes; zero-burden flag; input hashes/code version; output path differs from plan |
| Spec update needed | `plot_figure4_v3.py` runs 4b/4c to 2023 without pandemic shading (owner-accepted 2 Dec 2026); record it in formula sheet v4 |
