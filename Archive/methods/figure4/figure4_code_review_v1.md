# Old ver: Figure 4 step 2: code review of the October KLD scripts (v1, 2 Dec 2026)

> Archived historical material. Use CURRENT_ANALYSES.md at the repository root for current entry points. Paths and decisions below describe the earlier version.

Plan check A1 (line-by-line review against `methods/figure4_formula_sheet_v2.md`) and the data half of A2.
Scope: `scripts/build_kld_replication_v2.py` (v2, Oct 2026), its loaders and cause lists in
`scripts/build_kld_replication.py` (v1) and `build_income_pubyear.py` (v1 `group_at`), and `scripts/hee_country_base_v3.py`
(panel 4a logic). Nothing was edited. Data facts were checked with a read-only script on the v3b inputs (`HEE_BASE=v3b`).

**Verdict:** the KLD formula, link counting, scenario definitions and change denominators are correct and can be
re-implemented as they are. The loaders, zero handling, rare-cause sensitivity, income rule, group definitions and time
resolution do **not** meet the spec and must not be carried into `build_figure4_data_v1.py`. No bug was found that
changes the direction of the October global KLD trend: the global 16-cause counts have no empty cells, so the zero-handling
and p=0 issues never triggered there. That still has to be confirmed by the regression (B1).

## 1. Must not be inherited (spec violations)

| # | Where | Problem | Spec | Fix in new builder |
|---|---|---|---|---|
| R1 | v2 `q_of` L107–113 | An empty cause gets 0.5 **only in that cell**, in bootstrap draws **and** in point estimates (`ZERO_POINT` path, despite the "no smoothing" docstring). | Unsmoothed main: p>0, q=0 gives infinite KLD; never add 0.5 only to empty cells. | Return inf and record it; smoothing is the separate add-one estimator only. |
| R2 | v2 `kld_rare_excluded` L128–131 | Sums retained terms without renormalizing p and q. The keep-set is also built on 3-year windows, not annual years. | Fixed support from annual shares (p≥0.01 and q≥0.01 every year 2010–2023), renormalize both sides. | New function; report retained and excluded causes and stop if fewer than 2 are retained. |
| R3 | v1 `load_studies` (`income_broad_pubyear` in `hee_geo_long_v2_1.csv`), v1 `load_dalys` (`bp.group_at`) | Income in force on 1 Jan of Y = **FY(Y)**. | July of Y = **FY(Y+1)**, as `build_income_pubyear_v2.group_at`. | Use the v2 `group_at` for both sides. |
| R4 | v1 `BURDEN_INCOME_FALLBACK` | Gap-fills VEN 2022–23 and SSD 2010–12. | No gap-filling; exclude missing country-years on both sides and report them. | Drop the fallback and export the exclusion table. |
| R5 | v1/v2 `GROUPS` | "lmic" = low + lower-middle + upper-middle vs high. | Sensitivity and 4a groups: LICs + lower-middle vs UMICs + HICs. | New grouping and explicit labels (no "LMIC"; see income-abbreviation rule). |
| R6 | v1 `load_studies` vs `load_dalys` | Research country-years without a group are silently dropped from the income pools. Burden exclusions are only printed, and the research side is not limited to the 204 GBD locations. | Identical country-year exclusions and a matched geography on both sides. | One country-year eligibility table used by both sides. |
| R7 | v2 overall | 3-year rolling windows are the **main** series. | Annual main; windows are a predefined sensitivity. | Annual main from v1 structure; windows as sensitivity (pooling counts before normalizing, as v2 correctly does). |
| R8 | v1 `analyse` (`shares(..., 1)`) | Add-one smoothing in **every** main estimate. | Unsmoothed main; add-one only as sensitivity. | Keep the formula (it matches the spec exactly) for the sensitivity only. |
| R9 | v1 `load_studies` | Reads October `hee_analysis_master_v2.csv` (41,610 eligible) and filters `is_eligible` only, with no `is_duplicate` filter. That had no effect in October (0 duplicates), but would on other inputs. | `hee_paths_v3b.read_master()` (56,349) and explicit ID filter on every long file. | `data/v3b/gbd_disease_long.csv` contains **570 IDs outside v3b**; after an ID filter it equals `gbd_disease_long_v3b.csv` (49,531 id–cause pairs, checked). Filter explicitly regardless. |
| R10 | `hee_country_base_v3` imports `hee_paths_v3` | The base is v3b only when `HEE_BASE=v3b` is set; otherwise it silently reads v3 (59,898). | The environment variable is not proof of filtering. | Assert the ID set equals `hee_paths_v3b.read_master()`. |
| R11 | `hee_country_base_v3.countries()` | The 154-country list comes from the live, mutable `docs/data/countries.json` (155 rows), with current income and an unrecorded population snapshot. | Freeze, export and hash the list and record its population source. | Write `figure4_country_manifest.csv` plus its hash on first run, and fail if it changes. |

## 2. Latent defects (data currently fine; turn into assertions)

- v2 `terms` (L124): p=0 gives 0·ln0 = NaN, not 0 (v1 `kld` correctly skips p=0). It is not triggered, since every global p>0.
  It could be in income subsets. The new KLD must define p=0 as contributing 0.
- v1 `load_dalys`: no `population_group_name` filter, duplicate keys keep the first value with no conflict check, there is no 204-location,
  complete-grid or no-aggregate check, and `p_of` uses `.get(c, 0)`, so missing data becomes zero. **Current exports pass all of these**:
  204 locations mapped 1:1 to ISO3, years 2010–2023, 0 duplicate keys, full grid for all 20 causes, All Population only,
  no Global or regional rows. Assert each one.
- `hee_country_base_v3.burden_l2` skips unmapped locations silently (`c in base` with `c=None`) and has no population filter.
- `hee_country_base_v3.l2_weights` / `l2_level1` read the disease file without an ID filter (harmless because `pairs()` is
  filtered, but against the spec).
- v2 docstring (L13–16) describes an additive Shapley decomposition with 95% intervals, but the box it draws shows the
  non-additive scenario changes, and `decomp["burden"]`/`["research"]` are scenario changes. Do not reuse the wording.
- v2 returns `n` = studies, not links. The decision-11 bias diagnostic needs links Nₜ.
- `hee_paths_v3b.py` docstring still says 56,373 / 3,525. The code returns 56,349 / 3,549, which is correct. The docstring is stale; it was not edited here.

## 3. Correct and reusable (re-implement independently; A4 still required)

| Item | Code | Spec (paper page) |
|---|---|---|
| KLD(p‖q)=Σ p ln(p/q), p = DALY shares, natural log | v1 `kld`, v2 `terms` | p. 11 ✓ |
| One link per study per cause (set-deduplicated); studies without a retained cause leave the denominator | v1 `links`, v2 `matrix` | p. 11 ✓ |
| Global research includes studies with no named country | v1 `load_studies` (`groups | {"all"}`) | formula sheet ✓ |
| Scenarios R=KLD(pₜ‖q_base), H=KLD(p_base‖qₜ) | v1/v2 `analyse` | p. 3, Fig. 3 ✓ |
| Change = 100·(L/D_base − 1), shared D_base | v2 `changes`; v1 `change` is equivalent because R and H equal D at base | p. 3 ✓ |
| Base-year scenarios equal observed in points and each replicate | v2 (same `boot_q[BASE_W]`) | plan A3 ✓ |
| Window pooling: counts and DALYs pooled before normalizing | v2 `q_of`, `p_of` | formula sheet ✓ (sensitivity) |
| Add-one q=(N+1)/(ΣN+|S|) | v1 `shares(…, 1)` | formula sheet ✓ (sensitivity only) |
| Two-factor Shapley per cause, exactly additive | v2 `shapley` | formula sheet ✓ (optional) |
| GBD filter measure_id 2 (DALYs), Number, All ages, Both | v1 `load_dalys`, `burden_l2` | ✓ (+ add All Population) |
| CAUSES_16 / CAUSES_20 | v1 | match the formula sheet and GBD `cause_name` exactly ✓ |
| 4a fractional level-2 weights sum to one; unspecified labels excluded; both sides normalized on one cause set; zero burden gives None | `hee_country_base_v3` | ✓. Use `research_vs_burden_by_cause` to reproduce the old current-income/2023 rule first (B1) |

Bootstrap code is not carried forward: the plan makes it supplementary pending an inferential model. If it is ever
used, note that v2 resamples overlapping windows independently, which breaks the "reuse annual resamples across
overlapping windows" rule.

## 4. Data-loader facts verified (A2, partial)

| Check | Result |
|---|---|
| v3b base / flagged / evaluations-only | 56,349 / 3,549 / 46,261 ✓ |
| GBD export | 204 locations, 2010–2023, 22 level-2 causes, 0 duplicate keys, complete grid, All Population only ✓ |
| HEE cause labels vs GBD `cause_name` | all match except the two unspecified level-1 labels (Injuries 1,375 rows; Infections 732), which are excluded by design ✓ |
| Global export comparison | **NOT PERFORMED**: there are no Global rows; the GBD Results tool export is still to be obtained (plan A2) |
| 16-cause studies / links, v3b | 2010: 1,187 / 1,233; 2019: 2,314 / 2,399; 2023: 2,783 / 2,880 (≈1.04 links per study), the same as the decision-11 numbers. Multi-cause dependence in the bias approximation is therefore small. |
| 154-country list | reproduced (154 from 155 rows) but not yet frozen; see R11 |

Not yet done in A2: complete accounting of the 56,349 IDs through exclusions, income test cases (FY(Y+1), no gap-fill,
fixed-2010), and population-snapshot provenance. These belong in `build_figure4_data_v1.py` and `verify_figure4_v1.py`.

## 4b. How much each October issue changed the October results (October inputs, point estimates)

| Issue | Effect |
|---|---|
| 3-year windows as main (R7) | Global 16-cause change 2010→2019: **−36.6%** annual vs **−20.1%** windows (2010–12→2017–19). |
| "lmic" includes upper-middle (R5) | Upper-middle = 64% of October "lmic" study–country rows. |
| Rare-cause not renormalized (R2) | Dropped: nutritional deficiencies, substance use. 2010–12: 0.159 reported vs 0.196 correct; 2017–19: 0.133 vs 0.163. |
| 0.5 zero-cell top-up (R1) | Never fired in 16-cause points; fired in 20-cause windows (transport injuries; self-harm in lmic). Annual 20-cause has many empty cause-years in income groups. |
| Add-one in main (R8) | Global 2010: 0.241 unsmoothed vs 0.231; 2010→2019 change −36.6% vs −35.2%. |
| FY(Y) vs FY(Y+1) (R3) | 45 of 24,444 study–country rows switch side. |
| VEN/SSD gap-fill (R4) | 0.30–0.39% of lmic 16-cause DALYs in affected years. |
| Reproducibility | Rerunning October code on current October files: global 2010 0.2306 vs 0.2310 in the October export (lmic 0.2729 vs 0.2687; hic exact). Inputs were rewritten 14 Oct 16:30, apparently after the run. |

**Decision (owner, 2 Dec 2026): drop the October code.** Write `build_figure4_data_v1.py` fresh from the formula
sheet (not by copying October functions); leave the October scripts unused, not deleted. Order: KLD panels 4b/4c +
bias diagnostic + assertions + unit tests first, then panel 4a.

## 5. Next

1. Unit tests (A3) and an independent point-estimate re-implementation (A4) from the formula sheet.
2. Regression (B1): rerun the October settings on the October inputs, compare with `exports/kld_replication_2026-10-14/`
   and `exports/kld_replication_v2_2026-10-14/`, then switch one fix at a time (R1, R3+R4, R8, data base) to
   attribute each difference.
3. Write `build_figure4_data_v1.py` with the fixes above and the section 2 assertions.
