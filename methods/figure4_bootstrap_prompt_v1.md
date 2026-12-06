# Task for an AI coding agent: Figure 4 publication bootstrap (v1, 3 Dec 2026)

> **NOT USED.** The owner decided on 3 Dec 2026 not to run a bootstrap (see `figure4_current_decisions.md`,
> "No publication bootstrap"). Kept for provenance only; do not run it.

You are working in the `hee-landscape` repository. Read `CLAUDE.md` (or `AGENTS.md`) first and follow it.
Then read, in this order: `methods/figure4_current_decisions.md`, `methods/figure4_formula_sheet_v4.md`
(section "Publication-process uncertainty" and "Time, zeros and sensitivity definitions"),
`methods/figure4_sensitivity_v1.md`, `scripts/build_figure4_data_v3.py`, `scripts/sensitivity_figure4_v1.py`.

## Why

Figure 4 reports a global Kullback–Leibler divergence KLD(p_t || q_t) between GBD DALY shares p_t and research
shares q_t (economic evaluations linked to GBD level-2 causes), 2010–2023, for 22 causes (main) and 16 causes
(appendix). The 22-cause change 2010→2023 is +1.2% but endpoint-dependent (pooled/linear summaries ≈ −12%). The
existing DALY-model sensitivity is not a sampling interval. The owner asked for a publication bootstrap to show how
much of the year-to-year movement and of the 2010→2023 change is compatible with sampling variation in which
evaluations were published.

## Inferential model (pre-specified by the owner, 3 Dec 2026; do not change it)

- Target: the KLD a hypothetical repeat of each year's publication process would produce, given the same DALYs.
- Resampling unit: one economic evaluation (record_id) with its COMPLETE set of cause links within the cause set.
  Resample with replacement WITHIN each publication year (stratified by year), keeping each year's number of
  evaluations in the base (`studies_in_base`) fixed; evaluations with no cause in the set are part of the draw and
  simply contribute no links (so the number of links varies across replicates, as in reality).
- DALYs (p_t) are fixed at the IHME Global point estimates; burden uncertainty is not propagated (state this).
- Years are resampled independently. In each replicate, the 2010 baseline is drawn ONCE and reused for the observed
  change, research-fixed R_t = KLD(p_t || q_2010) and DALY-fixed H_t = KLD(p_2010 || q_t). Reuse the same annual
  draws for any 3-year pooled window.
- Main analysis treats evaluations as exchangeable within a year. Dependence sensitivity: repeat with journal-year
  clusters (resample journals within year, take all their evaluations) using the master's `journal` column; report
  both and say which is wider. About 14% of records have a blank journal: treat each as its own
  singleton cluster. The linear-trend summary is computed inline in `sensitivity_figure4_v1.py` `main()` (section
  "b6_linear_trend"); copy that definition exactly.
- Population and inputs exactly as the current builder: `read_master()` from `scripts/hee_paths_v3b.py` with
  `HEE_BASE=v3b`; economic evaluations only (`is_full_eval == "TRUE"` OR `review_has_original_evaluation == "Yes"`,
  46,261); cause links from `data/v3b/gbd_disease_long_v3b.csv` excluding "not stated" groups; Global DALYs from
  `data/data/IHME-GBD_2023_DATA-a30bdec8-1.csv`. Import the builder's loaders, `kld`, `shares`, `bias` and cause sets
  from `scripts/build_figure4_data_v3.py` rather than re-writing them.
- Replicates B = 2,000, seed 20261203 (numpy `default_rng`), 95% percentile intervals. Precision check: rerun with
  B = 4,000 (seed 20261204) and report the change in each interval endpoint; flag any endpoint moving > 0.002 KLD
  or > 1 percentage point of change.
- Zero support: if a resampled year has a cause with q = 0, that replicate's KLD is +inf. Count and report these per
  year and cause set; keep them in the percentile calculation (never drop or smooth them silently). Do not add an
  add-one version unless as a clearly separate, labelled sensitivity.

## Quantities to report (22 and 16 causes, each)

1. Annual observed KLD D_t, 2010–2023: observed value, bootstrap mean, bootstrap bias (mean − observed, compare with
   the analytic `bias_observed` column in `exports/figure4_v1/kld_annual_{22,16}.csv`), SD, 95% interval.
2. Change 2010→2023 in % (D_2023 / D_2010 − 1), with interval and share of replicates below zero.
3. Linear-trend % change and pooled 3-year window change (2010–12 vs 2021–23), using EXACTLY the definitions in
   `scripts/sensitivity_figure4_v1.py` (reuse its functions if importable), with intervals.
4. Panel 4c: R_2023 and H_2023 % change vs D_2010, with intervals.
5. Publication-weighted mean annual KLD (definition in `figure4_current_decisions.md`), with interval.
6. Year-to-year: compare the bootstrap SD of D_t with the observed SD of annual D_t (0.022 for 22 causes) — how much
   of the annual noise is sampling noise?

## Validation (must pass before you report results)

- With the identity "resample" (each evaluation drawn exactly once) every statistic reproduces the observed values in
  `exports/figure4_v1/kld_annual_{22,16}.csv` to ≤ 1e-12. Write this as an assertion.
- Same seed → identical output on a second run.
- Per replicate, assert number of drawn evaluations per year == `studies_in_base`.
- Unit tests in a new file `scripts/test_figure4_bootstrap_v1.py` (unittest; pytest is not installed): identity
  resample, stratification, baseline reuse across D/R/H, inf handling.

## Outputs (new files only)

- Script: `scripts/bootstrap_figure4_v1.py` (docstring: purpose, model, how to run).
- Results: `exports/figure4_v1/bootstrap/` — `bootstrap_annual_{22,16}.csv`, `bootstrap_summary.json` (all
  quantities above, B, seeds, inf counts, precision check, runtime), `bootstrap_replicates_{22,16}.csv.gz`.
- Write-up: `methods/figure4_bootstrap_v1.md`, plain English: model, what it does and does not cover (DALY
  uncertainty, missing records, coding error, between-year dependence), results table, precision check, and a
  short "what this means for the 22-cause wording" paragraph. Interpret intervals as conditional on the model.

## Rules

- Do NOT edit, regenerate or delete any existing file (builders, figures, CSVs, `docs/`, methods notes). Only
  create the new files above. Do not modify `run_figure4_validation_v2.py`.
- Do not use or cite anything under `Archive/`, nor any "October" KLD code or numbers.
- Do not mention Schmallenbach et al. in outputs intended for the figure note.
- No external API calls; no network access needed. Never write keys or secrets anywhere.
- Do not `git commit` or `git push`. Run `python scripts/check_secrets.py` at the end; it must print OK.
- Say "economic evaluations" for this population (reviews are excluded here).
- Finish with a short report: files created, validation results, headline intervals for the 22- and 16-cause
  2010→2023 change, runtime, and anything you were unsure about.
