"""Infer Schmallenbach et al. (2025) KLD method from their replication files and compare with our Figure 4.

Their do-file only draws figures from pre-computed data, so the method is recovered by recomputing their published
values from their own shares. Read-only: inputs are `Schmallenbach et al/Data-Schmallenbach/csv/` (gitignored,
third-party) and our current `exports/figure4_v1/kld_*` CSVs. Writes one JSON summary to
exports/figure4_v1/schmallenbach_check/. Run from the repo root: python scripts/check_schmallenbach_method_v1.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

S = Path("Schmallenbach et al/Data-Schmallenbach/csv")
OURS = Path("exports/figure4_v1")
OUT = OURS / "schmallenbach_check"


def kl(a, b):
    return (a * np.log(a / b)).sum(axis=1)


def main():
    out = {}
    g = pd.read_csv(S / "extended_figures_global_research_daly_data.csv")
    f3 = pd.read_csv(S / "figure_3_data.csv").set_index("year").sort_index()
    R = g.pivot(index="year", columns="cause_name", values="share_pubs_cause")   # research shares
    D = g.pivot(index="year", columns="cause_name", values="mean_share_DALY")    # DALY shares (mean of draws)

    # 1. Direction and log base: published mean_kld vs KLD at mean shares.
    cand = {"KL(D||R) ln": kl(D, R), "KL(R||D) ln": kl(R, D),
            "KL(D||R) log2": kl(D, R) / np.log(2), "KL(R||D) log2": kl(R, D) / np.log(2)}
    gap = {k: float((f3.mean_kld - v).abs().max()) for k, v in cand.items()}
    out["direction_max_abs_gap"] = gap
    out["best_direction"] = min(gap, key=gap.get)
    out["mean_of_draws_minus_point_estimate"] = [float((f3.mean_kld - cand["KL(D||R) ln"]).min()),
                                                 float((f3.mean_kld - cand["KL(D||R) ln"]).max())]
    out["ci_symmetric_max_asymmetry"] = float(((f3.upper_ci_kld - f3.mean_kld) - (f3.mean_kld - f3.lower_ci_kld)).abs().max())
    out["ci_relative_halfwidth_range"] = [float(x) for x in ((f3.upper_ci_kld - f3.lower_ci_kld) / 2 / f3.mean_kld).agg(["min", "max"])]

    # 2. Scenarios: DALYs fixed = KL(D_1999 || R_t); research fixed = KL(D_t || R_1999).
    y0 = 1999
    fixD = (D.loc[y0] * np.log(D.loc[y0] / R)).sum(axis=1)
    fixR = (D * np.log(D / R.loc[y0])).sum(axis=1)
    out["scenario_max_abs_gap"] = {"dalys_fixed": float((f3.mean_kld_fixed_DALY - fixD).abs().max()),
                                   "research_fixed": float((f3.mean_kld_fixed_research - fixR).abs().max())}

    # 3. Per-cause contribution (their Figure 4): change in cause term d ln(d/r), 1999->2019, / KLD_1999.
    T = D * np.log(D / R)
    contrib = (T.loc[2019] - T.loc[y0]) / T.loc[y0].sum()
    f4 = pd.read_csv(S / "figure_4_data.csv").set_index("sorted_axis").mean_rel_contribution_KLD_change
    out["contribution_max_abs_gap"] = float((f4 - contrib.reindex(f4.index)).abs().max())

    # 4. Counting: whole counting (one link per paper per cause) reproduces their research shares exactly?
    r = pd.read_csv(S / "pmid_cause_FAcountry_year.csv", usecols=["pmid", "publication_year", "cause_name"])
    r = r.drop_duplicates(["pmid", "cause_name"])
    out["multi_cause_share_of_papers"] = float((r.groupby("pmid").size() > 1).mean())
    chk = {}
    for yr in (1999, 2010, 2019):
        s = r[r.publication_year == yr]
        chk[yr] = float((s.cause_name.value_counts(normalize=True) - R.loc[yr]).abs().max())
    out["whole_counting_max_abs_gap"] = chk

    # 5. Like-for-like comparison with our 16-cause series (point estimates; ours has no DALY draws).
    f2 = pd.read_csv(S / "figure_2_data.csv")
    pt = kl(D, R).to_dict()
    for y in (2020, 2021):
        s = f2[f2.year == y].drop_duplicates("cause_name")
        pt[y] = float((s.mean_share_DALY * np.log(s.mean_share_DALY / s.share_pubs_cause)).sum())
    band = pd.concat([f3[["mean_kld", "lower_ci_kld", "upper_ci_kld"]],
                      f2.drop_duplicates("year").set_index("year")[["mean_kld", "lower_ci_kld", "upper_ci_kld"]]])
    band = band[~band.index.duplicated()].sort_index()
    o16 = pd.read_csv(OURS / "kld_annual_16.csv").set_index("year").kld_observed
    comp = pd.DataFrame({"theirs_mean_of_draws": band.mean_kld, "theirs_lo": band.lower_ci_kld,
                         "theirs_hi": band.upper_ci_kld, "theirs_point": pd.Series(pt), "ours_16": o16}).loc[2010:2021]
    out["comparison_16_causes"] = comp.round(4).reset_index().rename(columns={"index": "year"}).to_dict("records")

    # 6. Our 22-cause per-cause contributions, Schmallenbach-style (percentage points of base-year KLD).
    d = pd.read_csv(OURS / "kld_cause_shares_22.csv")
    T22 = d.pivot(index="year", columns="cause", values="kld_term")
    K = T22.sum(axis=1)
    out["ours_22_contributions_pp"] = {
        f"{a}-{b}": {"total_pct": float(100 * (K[b] / K[a] - 1)),
                     "by_cause": {c: round(float(v), 2) for c, v in (100 * (T22.loc[b] - T22.loc[a]) / K[a]).sort_values().items()}}
        for a, b in ((2010, 2023), (2022, 2023), (2010, 2022))}

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "schmallenbach_method_check_v1.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k not in ("comparison_16_causes", "ours_22_contributions_pp")}, indent=2))
    print(comp.round(3).to_string())


if __name__ == "__main__":
    main()
