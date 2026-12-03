"""Figure 4 data, two cause-set versions (v1, 2 Dec 2026).

Spec: methods/figure4_formula_sheet_v4.md (decisions: methods/figure4_own_decisions_v2.md).
Written fresh from the formula sheet.

Versions (owner, 2 Dec 2026): "16" = the paper's 16 GBD level-2 causes (appendix); "22" = all level-2 causes
(main). Economic evaluations only; standalone reviews excluded. The same set is used in every panel of a version.

  4b  observed global KLD(p_t || q_t), annual 2010-2023, unsmoothed, natural log
  4c  scenarios 2010-2023: observed D, research fixed at 2010 R, DALYs fixed at 2010 H; % change vs D_2010
      + first-order small-sample bias diagnostic (reported next to, not instead of, the observed series)
  4a  ratio of average annual research share to average annual DALY share, 2010-2023, low + lower-middle vs
      upper-middle + high income (World Bank group published July of year Y = FY(Y+1), both sides, no gap-filling),
      manuscript's 154 countries (frozen manifest + hash)

p = DALY shares (Global: IHME Global export; 4a: country files), q = research shares.
Inputs: v3b base via hee_paths_v3b.read_master() with explicit ID filters on every long file.

Usage:  python scripts/build_figure4_data_v3.py [--out exports/figure4_v1]
"""
import argparse
import csv
import glob
import hashlib
import json
import math
import os
import sys
from collections import defaultdict

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("HEE_BASE", "v3b")
from hee_paths_v3b import read_master, ROOT  # noqa: E402
import build_income_pubyear_v2 as IP  # noqa: E402

DISEASE_LONG = ROOT / "data" / "v3b" / "gbd_disease_long_v3b.csv"
GEO_LONG = ROOT / "data" / "v3b" / "hee_geo_long_v3b.csv"
GLOBAL_GBD = ROOT / "data" / "data" / "IHME-GBD_2023_DATA-a30bdec8-1.csv"
COUNTRY_GBD = sorted(glob.glob(str(ROOT / "data" / "raw" / "GBD data" / "IHME-GBD_2023_DATA-*.csv")))
LOC_ISO = ROOT / "data" / "raw" / "denominator_gbd_source.csv"
COUNTRIES_JSON = ROOT / "docs" / "data" / "countries.json"

YEARS = list(range(2010, 2024))
BASE, END = 2010, 2023
N_BASE = 46261
NOT_STATED = {"Infections, disease not stated", "Injuries, cause not stated"}
CAUSES_16 = [
    "Cardiovascular diseases", "Maternal and neonatal disorders", "Respiratory infections and tuberculosis",
    "Neoplasms", "Enteric infections", "Musculoskeletal disorders", "Chronic respiratory diseases",
    "Neglected tropical diseases and malaria", "Neurological disorders", "Digestive diseases",
    "Diabetes and kidney diseases", "HIV/AIDS and sexually transmitted infections", "Nutritional deficiencies",
    "Sense organ diseases", "Skin and subcutaneous diseases", "Substance use disorders"]
EXTRA_6 = ["Mental disorders", "Transport injuries", "Unintentional injuries",
           "Self-harm and interpersonal violence", "Other infectious diseases", "Other non-communicable diseases"]
CAUSE_SETS = {"16": CAUSES_16, "22": CAUSES_16 + EXTRA_6}
POOLS = {"Low income": "low_lowermiddle", "Lower middle income": "low_lowermiddle",
         "Upper middle income": "uppermiddle_high", "High income": "uppermiddle_high"}
POOL_LABEL = {"low_lowermiddle": "Low- and lower-middle-income countries",
              "uppermiddle_high": "Upper-middle- and high-income countries"}
PAPER = {"kld_2021": 0.18, "change_1999_2019_pct": -48, "change_1999_2021_pct": -60}
GBD_FILTER = {"measure_id": 2, "metric_name": "Number", "age_name": "All ages", "sex_name": "Both",
              "population_group_name": "All Population"}


# ---------- KLD ----------
def kld(p, q):
    """KLD(p||q) = sum p ln(p/q); p=0 contributes 0; p>0, q=0 -> inf. p, q dicts of proportions."""
    s = 0.0
    for c, pc in p.items():
        if pc == 0:
            continue
        if q.get(c, 0) == 0:
            return math.inf
        s += pc * math.log(pc / q[c])
    return s


def shares(counts, causes):
    tot = sum(counts.get(c, 0) for c in causes)
    if tot <= 0:
        raise SystemExit("zero total in shares()")
    return {c: counts.get(c, 0) / tot for c in causes}


def bias(p, q, n):
    """First-order upward bias of plug-in KLD(p||q_hat), q_hat from n multinomial links."""
    if any(q[c] == 0 for c in q):
        return math.inf
    return sum(p[c] * (1 - q[c]) / q[c] for c in p) / (2 * n)


# ---------- loaders ----------
def load_base():
    m = read_master(usecols=["record_id", "year", "is_duplicate", "is_eligible", "sense_check_exclude", "is_full_eval", "review_has_original_evaluation"])
    assert len(m) == 56349
    m = m[(m.is_full_eval == "TRUE") | (m.review_has_original_evaluation == "Yes")]
    ids = set(m["record_id"].astype(str))
    assert len(ids) == len(m) == N_BASE, f"v3b base is {len(ids)}, expected {N_BASE}"
    year = dict(zip(m["record_id"].astype(str), m["year"].astype(int)))
    return ids, year


def load_causes(ids):
    d = pd.read_csv(DISEASE_LONG, dtype=str)
    n_out = (~d.record_id.isin(ids)).sum()
    d = d[d.record_id.isin(ids)]
    known = set(CAUSE_SETS["22"]) | NOT_STATED
    bad = set(d.grp) - known
    assert not bad, f"unmapped cause labels: {bad}"
    d = d[~d.grp.isin(NOT_STATED)].drop_duplicates(["record_id", "grp"])
    causes = d.groupby("record_id")["grp"].apply(set).to_dict()
    return causes, int(n_out)


def _gbd_filter(g):
    for k, v in GBD_FILTER.items():
        g = g[g[k] == v]
    return g


def load_global():
    g = _gbd_filter(pd.read_csv(GLOBAL_GBD))
    assert set(g.location_name) == {"Global"}
    assert g.duplicated(["year", "cause_name"]).sum() == 0
    assert set(g.cause_name) == set(CAUSE_SETS["22"]) and set(range(2010, 2024)) <= set(g.year)
    assert len(g) == 22 * 14
    return {(int(r.year), r.cause_name): float(r.val) for r in g.itertuples()}


def load_country():
    frames = [_gbd_filter(pd.read_csv(f)) for f in COUNTRY_GBD]
    g = pd.concat(frames)
    g = g[g.cause_name.isin(CAUSE_SETS["22"])]
    key = ["year", "location_id", "cause_id"]
    dup = g[g.duplicated(key, keep=False)]
    if len(dup):
        assert dup.groupby(key)["val"].nunique().max() == 1, "conflicting duplicate GBD keys"
    g = g.drop_duplicates(key)
    loc = pd.read_csv(LOC_ISO, usecols=["location_id", "iso3"]).drop_duplicates()
    assert loc.location_id.is_unique
    g = g.merge(loc, on="location_id", how="left")
    assert g.iso3.notna().all(), "unmapped GBD locations"
    assert g.location_id.nunique() == 204 and g.iso3.nunique() == 204
    assert len(g) == 204 * 22 * 14, f"incomplete country grid: {len(g)}"
    return {(int(r.year), r.iso3, r.cause_name): float(r.val) for r in g.itertuples()}


def cross_check(glob_b, ctry_b):
    rows = [(t, c) for t in YEARS for c in CAUSE_SETS["22"]]
    agg = defaultdict(float)
    for (y, _, c), v in ctry_b.items():
        agg[(y, c)] += v
    out = []
    for (t, c) in rows:
        gap = agg[(t, c)] / glob_b[(t, c)] - 1
        out.append({"year": t, "cause": c, "global": glob_b[(t, c)], "country_sum": agg[(t, c)], "gap_pct": 100 * gap})
        assert abs(gap) <= 0.01, f"country sum differs from Global by >1%: {t} {c} {gap:.4f}"
    return out


def frozen_countries(out_dir):
    with open(COUNTRIES_JSON, encoding="utf-8") as f:
        rows = json.load(f)
    groups = set(POOLS)
    keep = sorted(c["iso3"] for c in rows
                  if c["income"] in groups and (c["pop"] or 0) >= 1e6 and (c["dalys"] or 0) > 0)
    assert len(keep) == 154, f"country list has {len(keep)}, expected 154"
    path = out_dir / "figure4_country_manifest.csv"
    text = "iso3\n" + "\n".join(keep) + "\n"
    h = hashlib.sha256(text.encode()).hexdigest()
    if path.exists():
        old = path.read_text(encoding="utf-8")
        assert hashlib.sha256(old.encode()).hexdigest() == h, "154-country list changed since frozen"
    else:
        path.write_text(text, encoding="utf-8")
    return set(keep), h


# ---------- panels ----------
def kld_panels(causes, year, glob_b, S):
    N = {t: defaultdict(int) for t in YEARS}
    studies = {t: 0 for t in YEARS}
    total = {t: 0 for t in YEARS}
    for rid, cs in causes.items():
        t = year.get(rid)
        if t not in N:
            continue
        keep = cs & set(S)
        if keep:
            studies[t] += 1
            for c in keep:
                N[t][c] += 1
    for rid, t in year.items():
        if t in total:
            total[t] += 1
    p = {t: shares({c: glob_b[(t, c)] for c in S}, S) for t in YEARS}
    q = {t: shares(N[t], S) for t in YEARS}
    links = {t: sum(N[t].values()) for t in YEARS}
    all_dalys = {t: sum(glob_b[(t, c)] for c in CAUSE_SETS["22"]) for t in YEARS}
    D = {t: kld(p[t], q[t]) for t in YEARS}
    R = {t: kld(p[t], q[BASE]) for t in YEARS}
    H = {t: kld(p[BASE], q[t]) for t in YEARS}
    bD = {t: bias(p[t], q[t], links[t]) for t in YEARS}
    bR = {t: bias(p[t], q[BASE], links[BASE]) for t in YEARS}
    bH = {t: bias(p[BASE], q[t], links[t]) for t in YEARS}
    d0 = D[BASE]
    assert d0 > 0 and math.isfinite(d0)
    rows = []
    for t in YEARS:
        rows.append({
            "year": t, "studies_in_base": total[t], "studies_with_cause": studies[t], "links": links[t],
            "dalys_in_set_share_of_level2": sum(glob_b[(t, c)] for c in S) / all_dalys[t],
            "zero_research_causes": ";".join(c for c in S if N[t][c] == 0),
            "kld_observed": D[t], "kld_research_fixed": R[t], "kld_dalys_fixed": H[t],
            "chg_observed_pct": 100 * (D[t] / d0 - 1), "chg_research_fixed_pct": 100 * (R[t] / d0 - 1),
            "chg_dalys_fixed_pct": 100 * (H[t] / d0 - 1),
            "bias_observed": bD[t], "bias_research_fixed": bR[t], "bias_dalys_fixed": bH[t],
            "kld_observed_bias_adj": D[t] - bD[t], "kld_research_fixed_bias_adj": R[t] - bR[t],
            "kld_dalys_fixed_bias_adj": H[t] - bH[t]})
    shares_rows = [{"year": t, "cause": c, "links": N[t][c], "q_research": q[t][c], "p_dalys": p[t][c],
                    "kld_term": (p[t][c] * math.log(p[t][c] / q[t][c])) if q[t][c] > 0 else math.inf}
                   for t in YEARS for c in S]
    return rows, shares_rows


def panel_a(causes, ids, ctry_b, base154, hist, S):
    geo = pd.read_csv(GEO_LONG, dtype=str, usecols=["record_id", "year", "iso3", "is_special"])
    geo = geo[geo.record_id.isin(ids) & (geo.is_special.str.upper() != "TRUE") & geo.iso3.isin(base154)]
    geo = geo[geo.year.isin([str(y) for y in YEARS])].drop_duplicates(["record_id", "iso3"])
    R = defaultdict(float)
    acct = defaultdict(int)
    for r in geo.itertuples():
        t = int(r.year)
        g = IP.group_at(hist, r.iso3, t)
        cs = causes.get(r.record_id, set()) & set(S)
        if g is None:
            acct["counts_no_income_group"] += 1
            continue
        if not cs:
            acct["counts_no_cause_in_set"] += 1
            continue
        pool = POOLS[g]
        acct[f"counts_{pool}"] += 1
        for c in cs:
            R[(t, pool, c)] += 1 / len(cs)
    B = defaultdict(float)
    burden_excl = defaultdict(float)
    for (t, iso, c), v in ctry_b.items():
        if iso not in base154 or c not in S:
            continue
        g = IP.group_at(hist, iso, t)
        if g is None:
            burden_excl[(t, iso)] += v
            continue
        B[(t, POOLS[g], c)] += v
    out, annual = [], []
    for pool in POOL_LABEL:
        r_sh, b_sh = defaultdict(list), defaultdict(list)
        for t in YEARS:
            tr = sum(R[(t, pool, c)] for c in S)
            tb = sum(B[(t, pool, c)] for c in S)
            assert tr > 0 and tb > 0, f"empty {pool} {t}"
            for c in S:
                r_sh[c].append(R[(t, pool, c)] / tr)
                b_sh[c].append(B[(t, pool, c)] / tb)
                annual.append({"year": t, "pool": pool, "cause": c, "research_share": R[(t, pool, c)] / tr,
                               "daly_share": B[(t, pool, c)] / tb,
                               "ratio": (R[(t, pool, c)] / tr) / (B[(t, pool, c)] / tb) if B[(t, pool, c)] else None})
        for c in S:
            rs, bs = sum(r_sh[c]) / len(YEARS), sum(b_sh[c]) / len(YEARS)
            out.append({"pool": pool, "cause": c, "avg_research_share": rs, "avg_daly_share": bs,
                        "ratio": rs / bs if bs > 0 else None, "zero_research": rs == 0})
    acct["unique_studies_counted"] = geo[geo.record_id.map(lambda x: bool(causes.get(x, set()) & set(S)))
                                       & geo.apply(lambda r: IP.group_at(hist, r.iso3, int(r.year)) is not None,
                                                   axis=1)].record_id.nunique()
    acct["excluded_country_years_burden"] = sorted(f"{iso} {t}" for (t, iso) in burden_excl)
    return out, annual, dict(acct)


def write_csv(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "exports" / "figure4_v1"))
    out = ap.parse_args().out
    from pathlib import Path
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)

    ids, year = load_base()
    causes, n_out = load_causes(ids)
    glob_b = load_global()
    ctry_b = load_country()
    xc = cross_check(glob_b, ctry_b)
    write_csv(out / "gbd_global_vs_country_sum.csv", xc)
    base154, h = frozen_countries(out)
    hist = IP.load_history()

    summary = {"spec": "methods/figure4_formula_sheet_v4.md", "base_n": len(ids), "population": "economic evaluations only; standalone reviews excluded", "v3b_n": 56349, "presentation": {"main": "22", "appendix": "16", "panel_c_axis": "KLD", "baseline": 2010, "endpoint": 2023},
               "disease_rows_outside_base_dropped": n_out, "country_manifest_sha256": h,
               "max_abs_country_sum_gap_pct": max(abs(r["gap_pct"]) for r in xc), "paper": PAPER, "versions": {}}
    for name, S in CAUSE_SETS.items():
        rows, sh = kld_panels(causes, year, glob_b, S)
        write_csv(out / f"kld_annual_{name}.csv", rows)
        write_csv(out / f"kld_cause_shares_{name}.csv", sh)
        a, a_ann, acct = panel_a(causes, ids, ctry_b, base154, hist, S)
        write_csv(out / f"panel_a_ratio_{name}.csv", a)
        write_csv(out / f"panel_a_annual_{name}.csv", a_ann)
        by = {r["year"]: r for r in rows}
        summary["versions"][name] = {
            "role": "main" if name == "22" else "appendix",
            "publication_weighted_mean_annual_kld": sum(r["studies_with_cause"] * r["kld_observed"] for r in rows) / sum(r["studies_with_cause"] for r in rows),
            "weight_publications": sum(r["studies_with_cause"] for r in rows),
            "causes": S,
            "kld_2010": by[2010]["kld_observed"], "kld_2019": by[2019]["kld_observed"],
            "kld_2021": by[2021]["kld_observed"], "kld_2023": by[2023]["kld_observed"],
            "chg_2010_2019_pct": {k: by[2019][f"chg_{k}_pct"] for k in ("observed", "research_fixed", "dalys_fixed")},
            "chg_2010_2019_bias_adj_pct": 100 * (by[2019]["kld_observed_bias_adj"] / by[2010]["kld_observed_bias_adj"] - 1),
            "bias_2010": by[2010]["bias_observed"], "bias_2019": by[2019]["bias_observed"],
            "links_2010": by[2010]["links"], "links_2019": by[2019]["links"],
            "links_2023": by[2023]["links"],
            "chg_2010_2023_pct": {k: by[2023][f"chg_{k}_pct"] for k in ("observed", "research_fixed", "dalys_fixed")},
            "chg_2010_2023_bias_adj_pct": 100 * (by[2023]["kld_observed_bias_adj"] / by[2010]["kld_observed_bias_adj"] - 1),
            "panel_a_accounting": acct}
        print(f"[{name} causes] KLD 2010 {by[2010]['kld_observed']:.4f}  2019 {by[2019]['kld_observed']:.4f}  "
              f"2021 {by[2021]['kld_observed']:.4f}  2023 {by[2023]['kld_observed']:.4f}")
        print(f"   change 2010-23: observed {by[2023]['chg_observed_pct']:+.1f}%  research fixed "
              f"{by[2023]['chg_research_fixed_pct']:+.1f}%  DALYs fixed {by[2023]['chg_dalys_fixed_pct']:+.1f}%  "
              f"(bias-adjusted observed {summary['versions'][name]['chg_2010_2023_bias_adj_pct']:+.1f}%)")
        print(f"   4a counts: {({k: v for k, v in acct.items() if k != 'excluded_country_years_burden'})}")
    with open(out / "figure4_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
