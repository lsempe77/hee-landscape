"""Independent re-implementation check of exports/figure4_v1 (2 Dec 2026).

Recomputes panels 4b/4c (KLD, scenarios, % change, bias) and 4a (ratio of average annual research share to
average annual DALY share) from the raw inputs by a different code path (pandas groupby / pivot, vectorised numpy),
and compares every exported number with the builder's output to an absolute tolerance of 1e-9.

Shares nothing with build_figure4_data_v3.py except the mandated data access layer (hee_paths_v3b.read_master)
and the input file paths. The income rule FY(Y+1), Taiwan override and no gap-filling are re-implemented here from
scripts/wb_income_history.csv; the 154-country manifest is rebuilt from docs/data/countries.json and its hash compared.

Spec: methods/figure4_formula_sheet_v4.md.
Usage:  python scripts/verify_figure4_v3.py [--export exports/figure4_v1]
"""
import argparse
import glob
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("HEE_BASE", "v3b")
from hee_paths_v3b import read_master, ROOT  # noqa: E402

TOL = 1e-9
YEARS = np.arange(2010, 2024)
C16 = ["Cardiovascular diseases", "Maternal and neonatal disorders", "Respiratory infections and tuberculosis",
       "Neoplasms", "Enteric infections", "Musculoskeletal disorders", "Chronic respiratory diseases",
       "Neglected tropical diseases and malaria", "Neurological disorders", "Digestive diseases",
       "Diabetes and kidney diseases", "HIV/AIDS and sexually transmitted infections", "Nutritional deficiencies",
       "Sense organ diseases", "Skin and subcutaneous diseases", "Substance use disorders"]
C22 = C16 + ["Mental disorders", "Transport injuries", "Unintentional injuries",
             "Self-harm and interpersonal violence", "Other infectious diseases", "Other non-communicable diseases"]
SETS = {"16": C16, "22": C22}
WB = {"L": "low_lowermiddle", "LM": "low_lowermiddle", "UM": "uppermiddle_high", "H": "uppermiddle_high"}

FAILS = []


def check(label, ok, detail=""):
    print(f"  {'PASS' if ok else 'FAIL'}  {label}{('  ' + detail) if detail else ''}")
    if not ok:
        FAILS.append(label)


def cmp_frame(label, mine, theirs, keys, cols):
    """Join on keys and compare numeric columns to TOL (inf == inf allowed)."""
    m = mine[keys + cols].merge(theirs[keys + cols], on=keys, how="outer", suffixes=("_v", "_b"), indicator=True)
    ok_rows = (m["_merge"] == "both").all()
    worst, where = 0.0, ""
    for c in cols:
        a, b = m[f"{c}_v"].astype(float).to_numpy(), m[f"{c}_b"].astype(float).to_numpy()
        both_inf = np.isinf(a) & np.isinf(b) & (np.sign(a) == np.sign(b))
        both_nan = np.isnan(a) & np.isnan(b)
        d = np.where(both_inf | both_nan, 0.0, np.abs(a - b))
        d = np.nan_to_num(d, nan=np.inf)
        if d.max() > worst:
            worst, where = float(d.max()), c
    check(f"{label}: {len(m)} rows x {len(cols)} cols", ok_rows and worst <= TOL,
          f"max |diff| = {worst:.2e}" + (f" ({where})" if worst else "") + ("" if ok_rows else "  ROW MISMATCH"))
    return worst


# ---------------- inputs ----------------
def gbd_filter(g):
    return g[(g.measure_id == 2) & (g.metric_name == "Number") & (g.age_name == "All ages")
             & (g.sex_name == "Both") & (g.population_group_name == "All Population")]


def load():
    m = read_master(usecols=["record_id", "year", "is_duplicate", "is_eligible", "sense_check_exclude", "is_full_eval", "review_has_original_evaluation"])
    assert len(m) == 56349
    m = m[(m.is_full_eval == "TRUE") | (m.review_has_original_evaluation == "Yes")]
    m = m.assign(record_id=m.record_id.astype(str), year=m.year.astype(int))[["record_id", "year"]]
    assert m.record_id.is_unique and len(m) == 46261

    d = pd.read_csv(ROOT / "data" / "v3b" / "gbd_disease_long_v3b.csv", dtype=str)
    links = (d[d.record_id.isin(m.record_id) & d.grp.isin(C22)][["record_id", "grp"]]
             .drop_duplicates().merge(m, on="record_id"))

    glob_raw = gbd_filter(pd.read_csv(ROOT / "data" / "data" / "IHME-GBD_2023_DATA-a30bdec8-1.csv"))
    gl = glob_raw.pivot_table(index="year", columns="cause_name", values="val", aggfunc="sum").loc[YEARS, C22]
    assert glob_raw.groupby(["year", "cause_name"]).size().max() == 1

    files = sorted(glob.glob(str(ROOT / "data" / "raw" / "GBD data" / "IHME-GBD_2023_DATA-*.csv")))
    ct = gbd_filter(pd.concat([pd.read_csv(f) for f in files]))
    ct = ct[ct.cause_name.isin(C22)].drop_duplicates(["year", "location_id", "cause_id", "val"])
    assert not ct.duplicated(["year", "location_id", "cause_id"]).any()
    loc = pd.read_csv(ROOT / "data" / "raw" / "denominator_gbd_source.csv",
                      usecols=["location_id", "iso3"]).drop_duplicates()
    ct = ct.merge(loc, on="location_id")[["year", "iso3", "cause_name", "val"]]
    assert ct.iso3.nunique() == 204 and len(ct) == 204 * 22 * 14

    geo = pd.read_csv(ROOT / "data" / "v3b" / "hee_geo_long_v3b.csv", dtype=str,
                      usecols=["record_id", "year", "iso3", "is_special"])
    geo = geo[geo.record_id.isin(m.record_id) & (geo.is_special != "TRUE")].assign(year=lambda x: x.year.astype(int))

    # income: long table iso3 x calendar year Y -> code in FY(Y+1); blanks/'..' stay missing (no gap-filling)
    h = pd.read_csv(ROOT / "scripts" / "wb_income_history.csv", dtype=str, keep_default_na=False)
    inc = h.drop(columns="country").melt(id_vars="iso3", var_name="fy", value_name="code")
    inc["year"] = 2000 + inc.fy.str[2:].astype(int) - 1
    inc = inc[inc.code.isin(WB)]
    inc = inc[inc.iso3 != "TWN"]
    inc = pd.concat([inc, pd.DataFrame({"iso3": "TWN", "year": np.arange(2009, 2027), "code": "H"})])
    inc["pool"] = inc.code.map(WB)
    inc = inc[["iso3", "year", "pool"]]

    with open(ROOT / "docs" / "data" / "countries.json", encoding="utf-8") as f:
        cj = pd.DataFrame(json.load(f))
    keep = cj[cj.income.isin(["Low income", "Lower middle income", "Upper middle income", "High income"])
              & (cj["pop"].fillna(0) >= 1e6) & (cj["dalys"].fillna(0) > 0)].iso3.sort_values().tolist()
    sha = hashlib.sha256(("iso3\n" + "\n".join(keep) + "\n").encode()).hexdigest()
    return m, links, gl, ct, geo, inc, set(keep), sha


# ---------------- 4b / 4c ----------------
def kld_rows(p, q):
    """Row-wise KLD for aligned arrays; p=0 -> 0; p>0 & q=0 -> inf."""
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(p > 0, p * np.log(p / q), 0.0)
    return t.sum(axis=1), t


def verify_kld(name, S, m, links, gl, exp):
    print(f"\n[{name} causes] 4b/4c")
    L = links[links.grp.isin(S) & links.year.isin(YEARS)]
    N = L.groupby(["year", "grp"]).size().unstack(fill_value=0).reindex(index=YEARS, columns=S, fill_value=0)
    n = N.sum(axis=1).to_numpy()
    Q = N.to_numpy() / n[:, None]
    P = gl[S].to_numpy() / gl[S].to_numpy().sum(axis=1, keepdims=True)
    P0, Q0 = np.broadcast_to(P[0], P.shape), np.broadcast_to(Q[0], Q.shape)
    D, terms = kld_rows(P, Q)
    R, _ = kld_rows(P, Q0)
    H, _ = kld_rows(P0, Q)

    def bias(p, q, nn):
        return (p * (1 - q) / q).sum(axis=1) / (2 * nn)
    bD, bR, bH = bias(P, Q, n), bias(P, Q0, n[0]), bias(P0, Q, n)
    mine = pd.DataFrame({
        "year": YEARS, "links": n,
        "studies_in_base": m[m.year.isin(YEARS)].groupby("year").size().reindex(YEARS).to_numpy(),
        "studies_with_cause": L.groupby("year").record_id.nunique().reindex(YEARS).to_numpy(),
        "dalys_in_set_share_of_level2": gl[S].sum(axis=1).to_numpy() / gl[C22].sum(axis=1).to_numpy(),
        "kld_observed": D, "kld_research_fixed": R, "kld_dalys_fixed": H,
        "chg_observed_pct": 100 * (D / D[0] - 1), "chg_research_fixed_pct": 100 * (R / D[0] - 1),
        "chg_dalys_fixed_pct": 100 * (H / D[0] - 1),
        "bias_observed": bD, "bias_research_fixed": bR, "bias_dalys_fixed": bH,
        "kld_observed_bias_adj": D - bD, "kld_research_fixed_bias_adj": R - bR, "kld_dalys_fixed_bias_adj": H - bH})
    theirs = pd.read_csv(exp / f"kld_annual_{name}.csv")
    cmp_frame(f"kld_annual_{name}.csv", mine, theirs, ["year"], [c for c in mine.columns if c != "year"])
    zr = theirs.zero_research_causes.fillna("")
    check(f"zero_research_causes empty in every year ({name})", (zr == "").all() and (N.to_numpy() > 0).all())

    sh = pd.DataFrame({"year": np.repeat(YEARS, len(S)), "cause": np.tile(S, len(YEARS)),
                       "links": N.to_numpy().ravel(), "q_research": Q.ravel(), "p_dalys": P.ravel(),
                       "kld_term": terms.ravel()})
    cmp_frame(f"kld_cause_shares_{name}.csv", sh, pd.read_csv(exp / f"kld_cause_shares_{name}.csv"),
              ["year", "cause"], ["links", "q_research", "p_dalys", "kld_term"])
    return dict(zip(YEARS, D)), {"D": D, "R": R, "H": H, "bD": bD, "n": n}


# ---------------- 4a ----------------
def verify_a(name, S, links, ct, geo, inc, base154, exp):
    print(f"\n[{name} causes] 4a")
    g = geo[geo.iso3.isin(base154) & geo.year.isin(YEARS)].drop_duplicates(["record_id", "iso3"])
    g = g.merge(inc, on=["iso3", "year"], how="left")
    ls = links[links.grp.isin(S)][["record_id", "grp"]]
    ls = ls.assign(w=1.0 / ls.groupby("record_id").grp.transform("size"))
    has_cause = g.record_id.isin(ls.record_id)
    acct = {"counts_no_income_group": int(g.pool.isna().sum()),
            "counts_no_cause_in_set": int((g.pool.notna() & ~has_cause).sum()),
            "counts_low_lowermiddle": int(((g.pool == "low_lowermiddle") & has_cause).sum()),
            "counts_uppermiddle_high": int(((g.pool == "uppermiddle_high") & has_cause).sum()),
            "unique_studies_counted": int(g[g.pool.notna() & has_cause].record_id.nunique())}
    x = g[g.pool.notna()].merge(ls, on="record_id")
    # weights sum to one per publication-country count
    wsum = x.groupby(["record_id", "iso3"]).w.sum()
    check(f"4a weights sum to 1 per count ({name}, {len(wsum)} counts)", bool(np.allclose(wsum, 1.0, atol=1e-12)))

    idx = pd.MultiIndex.from_product([YEARS, ["low_lowermiddle", "uppermiddle_high"], S],
                                     names=["year", "pool", "cause"])
    R = x.rename(columns={"grp": "cause"}).groupby(["year", "pool", "cause"]).w.sum().reindex(idx, fill_value=0.0)
    cb = ct[ct.iso3.isin(base154) & ct.cause_name.isin(S)].merge(inc, on=["iso3", "year"], how="left")
    excl = sorted(f"{r.iso3} {r.year}" for r in cb[cb.pool.isna()][["iso3", "year"]].drop_duplicates().itertuples())
    Bu = (cb[cb.pool.notna()].rename(columns={"cause_name": "cause"}).groupby(["year", "pool", "cause"]).val.sum()
          .reindex(idx, fill_value=0.0))
    r = R / R.groupby(level=["year", "pool"]).transform("sum")
    b = Bu / Bu.groupby(level=["year", "pool"]).transform("sum")
    ann = pd.DataFrame({"research_share": r, "daly_share": b, "ratio": r / b}).reset_index()
    cmp_frame(f"panel_a_annual_{name}.csv", ann, pd.read_csv(exp / f"panel_a_annual_{name}.csv"),
              ["year", "pool", "cause"], ["research_share", "daly_share", "ratio"])
    avg = ann.groupby(["pool", "cause"])[["research_share", "daly_share"]].mean()
    out = pd.DataFrame({"avg_research_share": avg.research_share, "avg_daly_share": avg.daly_share,
                        "ratio": avg.research_share / avg.daly_share}).reset_index()
    cmp_frame(f"panel_a_ratio_{name}.csv", out, pd.read_csv(exp / f"panel_a_ratio_{name}.csv"),
              ["pool", "cause"], ["avg_research_share", "avg_daly_share", "ratio"])
    return acct, excl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", default=str(ROOT / "exports" / "figure4_v1"))
    from pathlib import Path
    exp = Path(ap.parse_args().export)
    summ = json.loads((exp / "figure4_summary.json").read_text(encoding="utf-8"))

    assert summ["presentation"] == {"main": "22", "appendix": "16", "panel_c_axis": "KLD", "baseline": 2010, "endpoint": 2023}
    m, links, gl, ct, geo, inc, base154, sha = load()
    print("[inputs]")
    check("base n = 46,261", len(m) == summ["base_n"] == 46261)
    check("154-country manifest hash", sha == summ["country_manifest_sha256"], sha[:12])
    gap = (ct.groupby(["year", "cause_name"]).val.sum().unstack()[C22].loc[YEARS] / gl - 1).abs().max().max()
    check("max country-sum vs Global gap", abs(100 * gap - summ["max_abs_country_sum_gap_pct"]) <= TOL,
          f"{100 * gap:.6f}%")

    for name, S in SETS.items():
        s = summ["versions"][name]
        D, arr = verify_kld(name, S, m, links, gl, exp)
        weights = links[links.grp.isin(S) & links.year.isin(YEARS)].groupby("year").record_id.nunique().reindex(YEARS)
        weighted = sum(float(weights.loc[y]) * D[y] for y in YEARS) / weights.sum()
        check(f"publication-weighted mean annual KLD ({name})", abs(weighted - s["publication_weighted_mean_annual_kld"]) <= TOL)
        check(f"unique evaluation weights ({name})", int(weights.sum()) == s["weight_publications"])
        i19 = 2019 - 2010
        bias_adj = 100 * ((arr["D"][i19] - arr["bD"][i19]) / (arr["D"][0] - arr["bD"][0]) - 1)
        diffs = [abs(D[y] - s[f"kld_{y}"]) for y in (2010, 2019, 2021, 2023)]
        diffs += [abs(100 * (arr[k][i19] / arr["D"][0] - 1) - s["chg_2010_2019_pct"][lab])
                  for k, lab in (("D", "observed"), ("R", "research_fixed"), ("H", "dalys_fixed"))]
        diffs += [abs(bias_adj - s["chg_2010_2019_bias_adj_pct"]), abs(arr["bD"][0] - s["bias_2010"]),
                  abs(arr["bD"][i19] - s["bias_2019"]), abs(arr["n"][0] - s["links_2010"]),
                  abs(arr["n"][i19] - s["links_2019"])]
        check(f"summary.json 4b/4c headline numbers ({name})", max(diffs) <= TOL, f"max |diff| = {max(diffs):.2e}")
        i23 = 2023 - 2010
        end_diffs = [abs(100 * (arr[k][i23] / arr["D"][0] - 1) - s["chg_2010_2023_pct"][lab])
                     for k, lab in (("D", "observed"), ("R", "research_fixed"), ("H", "dalys_fixed"))]
        end_diffs += [abs(arr["n"][i23] - s["links_2023"]),
                      abs(100 * ((arr["D"][i23]-arr["bD"][i23]) / (arr["D"][0]-arr["bD"][0]) - 1)
                          - s["chg_2010_2023_bias_adj_pct"])]
        check(f"2023 main endpoint and bias summary ({name})", max(end_diffs) <= TOL, f"max |diff| = {max(end_diffs):.2e}")
        check(f"main/appendix role ({name})", s["role"] == ("main" if name == "22" else "appendix"))
        acct, excl = verify_a(name, S, links, ct, geo, inc, base154, exp)
        ba = {k: v for k, v in s["panel_a_accounting"].items() if k != "excluded_country_years_burden"}
        mine = {k: v for k, v in acct.items() if v or k in ba}
        check(f"summary.json 4a accounting ({name})", mine == ba, json.dumps(mine))
        check(f"burden country-years excluded ({name})", excl == s["panel_a_accounting"]["excluded_country_years_burden"],
              ", ".join(excl))
        print(f"  headline: KLD 2010 {D[2010]:.6f}  2019 {D[2019]:.6f}  2021 {D[2021]:.6f}  2023 {D[2023]:.6f}")

    print(f"\n{'ALL PASS' if not FAILS else 'FAILED: ' + '; '.join(FAILS)}")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
