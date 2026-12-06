# Figure 4 and Schmallenbach et al.: method check and manuscript changes (6 Dec 2026)

Schmallenbach, L., Bley, M., Bärnighausen, T.W. et al., Nat Med 31, 3101–3109 (2025), is the reference paper for
our KLD. Their replication files (`Schmallenbach et al/`, third-party, not in git) include a Stata do-file and data,
but the do-file contains no KLD calculation: it only plots values they computed elsewhere. We therefore recovered
their method by recomputing their published values from their own research and DALY shares.

Check script: `scripts/check_schmallenbach_method_v1.py` →
`exports/figure4_v1/schmallenbach_check/schmallenbach_method_check_v1.json`.

## How their method compares with ours

| Item | Schmallenbach et al. | Our Figure 4 | Same? |
|---|---|---|---|
| Formula | KL(DALY ‖ research), natural log (their values reproduced within 0.006; other directions or bases are off by ≥0.06) | KLD(p‖q), p = DALY shares, q = research shares, natural log | Yes |
| Counting | One link per paper per cause (reproduces their research shares exactly); 25.6% of their papers have several causes | One link per study per cause; 2.7–3.9% have several causes | Yes |
| Scenarios | DALYs fixed = KL(D₁₉₉₉‖Rₜ); research fixed = KL(Dₜ‖R₁₉₉₉) | H[t] = KL(p₂₀₁₀‖qₜ); R[t] = KL(pₜ‖q₂₀₁₀) | Yes; base year differs |
| Plotted value | Mean KLD over simulated DALY draws (0.004–0.006 above the KLD at mean shares) | KLD at IHME point estimates | No |
| Uncertainty | "Bootstrapped 95% CI based on DALY estimates": symmetric, half-width 10–15% of KLD; publications not resampled | No band; the appendix reports DALY-uncertainty ranges, which are not intervals | No |
| Per-cause contribution | Their Fig. 4: change in each cause's term d·ln(d/r), divided by the base KLD; sums to the relative change (reproduced within 0.003) | Not reported (option B below) | No |
| Other robustness | Hellinger, PSI, Jensen–Shannon; deaths and prevalence instead of DALYs; 10-year DALY lag; level-3 causes; research-type subsets | Cause set, counting, smoothing, rare causes, time windows, trend, income pools, reviews | Partly |
| COVID | 2020–21 plotted separately | No shading (owner decision); COVID-19 is counted in respiratory infection DALYs (share 0.107 in 2020 and 0.142 in 2021 vs 0.062 in 2019) | Different by decision |

Their published KLD and ours, 16 causes (point estimates unless stated):

| | 2010 | 2015 | 2019 | 2020 | 2021 |
|---|---|---|---|---|---|
| Schmallenbach, KLD at mean shares | 0.313 | 0.269 | 0.231 | 0.179 | 0.177 |
| Schmallenbach, published mean of draws [95% band] | 0.318 [0.278–0.358] | 0.274 | 0.237 [0.201–0.273] | 0.185 | 0.182 [0.150–0.215] |
| Ours | 0.208 | 0.160 | 0.149 | 0.163 | 0.172 |

The two differ in literature (all PubMed research with geolocated first authors vs economic evaluations), GBD
round (2021 vs 2023) and plotted value, so the comparison is descriptive.

## Manuscript and appendix changes (6 Dec 2026)

Tracked changes in new copies in `DEC-6-Manuscript/` (not in git; originals untouched), author
"Claude (Schmallenbach update)". Round 1, `update_manuscript_schmallenbach_v1.py` → `*-schmallenbach-v1.docx`;
round 2, `update_manuscript_schmallenbach_v2.py` → `*-schmallenbach-v2.docx` (includes round 1, and a Word comment
on each change giving the reason). All KLD numbers in the text and Tables S20–S21 were recomputed and matched.

- **Figure 4c paragraph.** The observed trend followed the research-fixed scenario until 2021 (0.199 vs 0.204) but
  not in 2023 (0.226 vs 0.164). "More attributable to" read causally; it now says "consistent with", and that the
  scenarios describe how alignment changed, not why.
- **Discussion.** Economic evaluations aligned more closely than the wider literature from 2010 to 2019 (ours lower
  by 0.05–0.11 each year); by 2021 the two were similar (0.172 vs 0.182). The sentence now says so.
- **Figure S2.** Replaced by the version with the Schmallenbach line, cropped above its footer as before
  (`figure4_styled_16causes_schmallenbach_weighted_nofootnote.png`); new "Schmallenbach:" entry in the note; two
  sentences in the results comparing the series.
- **Figure 4b paragraph.** It listed two of the six annual rises (2011, 2014, 2016, 2020, 2021, 2023) and did not
  say that 2023 (0.226) is slightly above 2010 (0.223). The weighted mean was called a "reduction" (it is an average,
  9% below 2010), and the 16-cause decline "persistent" (it rose after 2019).
- **Methods.** The scenarios were said to show "which factor contributed"; q was defined as a share of evaluations
  rather than evaluation–cause links; the subscript and possessive were fixed; one clause states that we use DALY
  point estimates where Schmallenbach et al. use simulated draws.
- **Other.** Figure 4 caption numbered "Figure 3"; "not actively shifting" implied intent; chronic respiratory (0.84)
  was listed as close alignment in higher-income settings; the Figure 4 note now gives the base and says 4c shows
  scenarios; "assess" → "assesses"; minus signs in the appendix.
- **"Unsmoothed".** Defined in the notes and the appendix as a design choice; reasons in
  `figure4_current_decisions.md` ("Decisions and reasons").

## What drives the 22-cause endpoint

Changes in each cause's KLD term, as percentage points of the 2010 KLD (`kld_cause_shares_22.csv`, `kld_term`):

- **2022 to 2023 (+17 points).** Not COVID-related: respiratory infections lowered the KLD (−8.7). The rise comes
  from mental disorders (+10.7) and the three injury causes (+17.4 together), which have few links.
- **2010 to 2023 (+1.2% in total).** Decreases from respiratory infections and TB (−20.0), maternal and neonatal
  (−19.2), enteric infections (−13.8) and neoplasms (−11.2); increases from mental disorders (+19.4), cardiovascular
  (+17.8), chronic respiratory (+8.8) and diabetes and kidney (+7.7).

## Checked by the owner (6 Dec 2026)

Confirmed by the owner in the source files, without our scripts:

| # | Fact | Where |
|---|---|---|
| 1 | Their Fig. 2 data have 17 rows per year: cardiovascular diseases appears twice (the second with `year_indicator` = 1), so research shares sum to about 1.148. Summing share × `mean_kld` over all 17 rows gives about 0.365 for 2010; the published value is 0.318. | `DEC-6-Manuscript/Schmallenbach_Fig2 data.xlsx`, year 2010 |
| 2 | `mean_kld` (column F) is their published KLD: 0.182 in 2021, matching the paper's "0.18 in 2021" and Fig. 2a (about 0.32 in 2010 to 0.18 in 2021). | Same file; paper text and Fig. 2a |
| 3 | `year_indicator` and the duplicate row are not documented in their do-file or readme. | `Schmallenbach et al/` do-file and `ReadeMe.txt` |
| 4 | Their Methods (pp. 10–11): affiliations geolocated with ChatGPT (200 checked, all correct); 6.7 million articles and 8.6 million links (about 89% of the sample); intervals from DALY estimates, not from resampling publications. | Paper PDF in `data/` |
| 5 | The 2022–2023 rise comes mostly from mental disorders and the injury causes; respiratory infections lowered it. | `kld_cause_shares_22.csv` |

The figure uses the published values; `verify_figure4_render_v3.py` rejects the summed ones.

## Open options (owner to decide)

- **A. DALY-uncertainty band on 4b**, as Schmallenbach et al. show. This would revisit the 3 Dec "no intervals"
  decision; the appendix DALY-uncertainty code could supply it, labelled "uncertainty in GBD DALY estimates only".
  The no-bootstrap decision is unaffected (they did not resample publications either).
- **B. Per-cause contribution table** (their Fig. 4) in the appendix; it would explain the 22-cause endpoint.
- **C. Jensen–Shannon and Hellinger** as robustness checks. They stay finite when a cause has no research, so they
  would also give a usable low- and lower-middle-income series without pseudo-counts.
- Optional: 10-year DALY lag (needs GBD DALYs from 2000); deaths instead of DALYs (needs a GBD deaths extract).
