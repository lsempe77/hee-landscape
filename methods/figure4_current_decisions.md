# Figure 4: start here (updated 6 Dec 2026)

Figure 4 compares economic evaluations with global disease burden. 4a: research share relative to DALY share by
cause and income group. 4b: Kullback–Leibler divergence (KLD) of research shares from DALY shares, each year
2010–2023. 4c: the same with research or burden held at 2010.

## Current files

| Role | Files |
|---|---|
| Main text: 22 causes | `exports/figure4_v1/figure4_styled_22causes.{png,pdf,svg}`; with weighted mean: `…_22causes_weighted.*` |
| Appendix (Figure S2): 16 causes | `figure4_styled_16causes_schmallenbach_weighted.*` (with the Schmallenbach line); the word version uses `…_nofootnote.png` |
| Appendix, without the Schmallenbach line | `figure4_styled_16causes.*`, `…_16causes_weighted.*` |
| Data | `kld_annual_{22,16}.csv`, `kld_cause_shares_{22,16}.csv`, `panel_a_ratio_{22,16}.csv`; sensitivities in `sensitivity/` |

`figure4_v1` is a fixed folder name, not a script version.

## Decisions and reasons

These are settled (owner and team, 2–6 Dec 2026). Do not revert them without the owner.

| Decision | Reason |
|---|---|
| Economic evaluations only: 46,261 records (`is_full_eval == "TRUE"` or `review_has_original_evaluation == "Yes"`); 10,088 standalone reviews excluded | Reviews summarise other studies rather than add evaluations, so counting them would count well-reviewed topics twice. Reviews that report their own evaluation stay. All-evidence results are in Table S21. |
| 22 GBD level-2 causes in the main text, the reference paper's 16 in the appendix; same set for research and burden | 22 covers every level-2 cause, including mental disorders and injuries, which carry large burden. 16 matches Schmallenbach et al. so the two can be compared. |
| 2010–2023, baseline 2010 | 2010 is where the map starts; 2023 is the last year with GBD estimates. Burden is not carried forward to later years. |
| One link per study per cause | Same counting as the reference paper. Splitting each study's weight across its causes is a sensitivity analysis and changes little (+3.4% vs +1.2%). |
| Annual values from the observed shares, with no pseudo-counts | Pseudo-counts are only needed when a cause has no research in a year (the KLD is then infinite), which never happens in either cause set. Adding them would shift shares towards rare causes. Annual values keep the year-to-year variation visible. Add-one and pooled 3-year versions are sensitivity analyses. |
| IHME Global DALYs (GBD 2023, number, all ages, both sexes) | IHME's own global total. Country sums agree with it within 0.4%. |
| DALY point estimates | IHME's published estimates. DALY uncertainty is reported as sensitivity ranges (appendix). The reference paper plots the mean over simulated DALY draws, which differs by 0.004–0.006. |
| Absolute KLD on the 4c axis | Shows how far each line is from perfect alignment (zero) and keeps all three lines on one scale. Percentage changes are in the footer. |
| No COVID shading | Shows every year with both research and burden data. COVID-19 is already counted in respiratory infection DALYs. |
| Publication-weighted mean annual KLD (weighted versions) | One summary for the whole period, less sensitive to single years. Each year is weighted by its number of evaluations with a cause in the set; a study with several causes counts once. It is not the KLD of pooled data. |
| 4a: income group in the year of publication (World Bank July list, FY Y+1), same rule for burden | Income at the time the research was published. Holding countries in their 2010 groups is a sensitivity analysis. |
| 4a: the manuscript's 154 countries | The same set as the manuscript's country comparisons: at least 1 million people, GBD data, an income group. Using all 204 GBD locations changes the ratios by under 1%. |
| No publication bootstrap | See below. |
| Titles: "Health economic evaluations" (top); "Does research align with disease burden? Research shares and trends in alignment over time" | Owner, 3 Dec 2026. |

### Why no publication bootstrap

The KLD is descriptive: it measures how far the observed spread of evaluations across causes is from the burden
spread. It does not generalise from a sample, and the paper makes no significance claims. A bootstrap would not
address the larger sources of error (incomplete coverage, LLM screening and coding errors, publication bias). It
would also treat publications within a year as independent, which related papers (same team, model or trial) are
not, so its intervals could look more precise than they are. Describe changes in words, with the bias adjustment
and sensitivity ranges as the robustness evidence; do not report confidence intervals or significance.
`figure4_bootstrap_prompt_v1.md` is an earlier brief, kept for the record; it was not run.

## Schmallenbach line on the appendix version (6 Dec 2026)

Suggested by a colleague and approved by the owner. Panel 4b of the 16-cause figure also shows "KLD – all life
science and medical literature (Schmallenbach)", our line is labelled "KLD – economic evaluation literature", and
the footer cites Schmallenbach, L., Bley, M., Bärnighausen, T.W. et al., Nat Med 31, 3101–3109 (2025),
https://doi.org/10.1038/s41591-025-03923-0.

- Values: their published `mean_kld` (Source Data Fig. 2), 2010–2021, in
  `exports/figure4_v1/schmallenbach_fig2_kld_16causes.csv`. Their file repeats the cardiovascular row each year, so
  summing cause rows overstates KLD by about 15%; use `mean_kld` directly.
- Their DALY band is not drawn, as our line has none. Panel 4c is unchanged (their scenarios start in 1999).
- Shown for context, not as a matched comparison: all PubMed research vs economic evaluations, GBD 2021 vs 2023,
  mean of DALY draws vs point estimates. See `figure4_schmallenbach_method_check_v1.md`, which also records the
  owner's hand check of the key facts and the manuscript edits.

## Rebuild and checks

From the repository root, with the private data:

```powershell
python scripts/run_figure4_validation_v2.py
python scripts/extract_schmallenbach_fig2_kld_v1.py
python scripts/plot_figure4_v8.py
python scripts/verify_figure4_render_v3.py
```

The first command sets `HEE_BASE=v3b`, stops on any failure and writes `exports/figure4_v1/validation_report.json`
with logs in `validation_logs/`. Rerun after any code or data change; the report's hashes show which files it checked.

| Step | Script | What it does |
|---|---|---|
| Data | `build_figure4_data_v3.py` | All KLD and 4a values, both cause sets |
| Unit tests | `test_figure4_v3.py` | KLD, bias, counting and income rules on small known cases |
| Independent check | `verify_figure4_v3.py` | Recomputes from raw data without the builder's code |
| Reconciliation | `reconcile_figure4_v2.py` | Accounts for the base and links it to Figure 3 |
| Regression | `regress_figure4_4a_v2.py` | Explains changes from the older manuscript's 4a rules |
| Sensitivities | `sensitivity_figure4_v1.py` | Table S21, trend, DALY ranges; see `figure4_sensitivity_v1.md` |
| Plots | `plot_figure4_v7.py` (standard), `plot_figure4_v8.py` (Schmallenbach line) | Draw the figures; no new analysis |
| Figure checks | `verify_figure4_render_v2.py`, `verify_figure4_render_v3.py`, `test_figure4_render_v2.py` | Read the plotted curves back from the SVGs and compare with the data |

On 6 Dec 2026 the data and sensitivity outputs were rebuilt from raw data and matched the current files exactly.

## Reading the results

- 22 causes: KLD 0.223 in 2010 and 0.226 in 2023 (+1.2%; +4.3% after bias adjustment). This depends on the end
  years: the linear trend is −11.5% and pooled 2010–12 vs 2021–23 is −12.2%. 16 causes: −15.4%. The 22-cause
  result is the main finding; do not substitute the 16-cause decline.
- 4c scenarios describe how each distribution's change relates to the observed series. They are not additive and
  do not show causes.
- The bias adjustment is first-order and assumes links are independent; studies with several causes (3–4% a year)
  bend that slightly, so treat it as approximate.
- Specifications: `figure4_kld_plan_v3.md` (plan) and `figure4_formula_sheet_v4.md` (formulas).
- JSON fields ending `_2019` are historical; current summaries end `_2023`.

## Archive

Earlier scripts, specs and figures are in `Archive/scripts/figure4/`, `Archive/methods/figure4/` and
`Archive/exports/figure4/` (hashes in `Archive/methods/figure4/archive_manifest.json`); all-evidence outputs from
before 3 Dec are in `Archive/exports/figure4/all_evidence_before_evaluations_only_20261203/`. Keep them for the
record, not as alternatives. Update this file, the formula sheet and the validation report together when a
decision or the code changes.
