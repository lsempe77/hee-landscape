"""Figure 4 Tier 2 checks: sensitivities (B4), DALY model sensitivity (B5) and trend diagnostics (B6). v1, 3 Dec 2026.

Spec: methods/figure4_formula_sheet_v4.md ("Time, zeros and sensitivity definitions", "Uncertainty and sensitivity",
panel 4a "Cumulative-allocation sensitivity" / fixed-2010 / broader geography) and methods/figure4_kld_plan_v3.md B4-B6.

Reuses the verified loaders and KLD function of scripts/build_figure4_data_v3.py (same base, same filters) and first
reproduces the current main outputs exactly, so every sensitivity differs from the main analysis by one rule only.
Writes only to exports/figure4_v1/sensitivity/ ; never touches the current figure outputs.

Sensitivities are not uncertainty intervals and do not certify the main result; all are reported, favourable or not.

Usage:  python scripts/sensitivity_figure4_v1.py [--draws 2000]
"""
import argparse
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("HEE_BASE", "v3b")
import build_figure4_data_v3 as B  # noqa: E402
from hee_paths_v3b import read_master, ROOT  # noqa: E402
import build_income_pubyear_v2 as IP  # noqa: E402

EXP = ROOT / "exports" / "figure4_v1"
OUT = EXP / "sensitivity"
YEARS, BASE, END = B.YEARS, B.BASE, B.END
SETS = {"22": B.CAUSE_SETS["22"], "16": B.CAUSE_SETS["16"], "20": B.CAUSES_16 + B.EXTRA_6[:4]}
TOL = 1e-12


# ---------- generic KLD scenarios ----------
def scenarios(N, Bd, S, keys=YEARS, base=BASE, end=END):
    """N[k][c] research weights, Bd[(k, c)] burden. Returns per-key D/R/H and the end-vs-base changes."""
    p = {k: B.shares({c: Bd[(k, c)] for c in S}, S) for k in keys}
    q = {k: B.shares(N[k], S) for k in keys}
    D = {k: B.kld(p[k], q[k]) for k in keys}
    R = {k: B.kld(p[k], q[base]) for k in keys}
    H = {k: B.kld(p[base], q[k]) for k in keys}
    d0 = D[base]
    pct = lambda x: 100 * (x / d0 - 1) if math.isfinite(x) else math.inf  # noqa: E731
    return {"D": D, "R": R, "H": H, "p": p, "q": q,
            "kld_base": d0, "kld_end": D[end], "chg_observed_pct": pct(D[end]),
            "chg_research_fixed_pct": pct(R[end]), "chg_dalys_fixed_pct": pct(H[end]),
            "zero_research_cells": sum(1 for k in keys for c in S if N[k].get(c, 0) == 0)}


def counts(causes, year, S, mode="links"):
    N = {t: defaultdict(float) for t in YEARS}
    S = set(S)
    for rid, cs in causes.items():
        t = year.get(rid)
        keep = cs & S
        if t not in N or not keep:
            continue
        for c in keep:
            N[t][c] += 1 / len(keep) if mode == "fractional" else 1
    return N


def row(analysis, cause_set, r, note=""):
    return {"analysis": analysis, "cause_set": cause_set, "kld_base": r["kld_base"], "kld_end": r["kld_end"],
            "chg_observed_pct": r["chg_observed_pct"], "chg_research_fixed_pct": r["chg_research_fixed_pct"],
            "chg_dalys_fixed_pct": r["chg_dalys_fixed_pct"], "zero_research_cells": r["zero_research_cells"],
            "note": note}


# ---------- panel 4a, generic ----------
def panel_a_generic(causes, geo, ctry_b, countries, group_fn, S, keep_cy=None):
    """Same maths as builder panel_a; group_fn(iso, year) -> WB group or None; keep_cy optional country-year filter."""
    S = list(S)
    Sset = set(S)
    R, Bb = defaultdict(float), defaultdict(float)
    n_counts = 0
    for rid, t, iso in geo:
        if iso not in countries or (keep_cy and (iso, t) not in keep_cy):
            continue
        g = group_fn(iso, t)
        cs = causes.get(rid, set()) & Sset
        if g is None or not cs:
            continue
        n_counts += 1
        for c in cs:
            R[(t, B.POOLS[g], c)] += 1 / len(cs)
    for (t, iso, c), v in ctry_b.items():
        if iso not in countries or c not in Sset or (keep_cy and (iso, t) not in keep_cy):
            continue
        g = group_fn(iso, t)
        if g is not None:
            Bb[(t, B.POOLS[g], c)] += v
    ann, cum = {}, {}
    for pool in B.POOL_LABEL:
        rs, bs = defaultdict(float), defaultdict(float)
        for t in YEARS:
            tr, tb = sum(R[(t, pool, c)] for c in S), sum(Bb[(t, pool, c)] for c in S)
            assert tr > 0 and tb > 0, f"empty {pool} {t}"
            for c in S:
                rs[c] += R[(t, pool, c)] / tr / len(YEARS)
                bs[c] += Bb[(t, pool, c)] / tb / len(YEARS)
        TR = sum(R[(t, pool, c)] for t in YEARS for c in S)
        TB = sum(Bb[(t, pool, c)] for t in YEARS for c in S)
        for c in S:
            ann[(pool, c)] = rs[c] / bs[c]
            cum[(pool, c)] = (sum(R[(t, pool, c)] for t in YEARS) / TR) / (sum(Bb[(t, pool, c)] for t in YEARS) / TB)
    return ann, cum, n_counts


def compare_ratios(main, alt):
    out = {}
    for pool in B.POOL_LABEL:
        keys = [k for k in main if k[0] == pool]
        lm = np.array([math.log(main[k]) if main[k] > 0 else np.nan for k in keys])
        la = np.array([math.log(alt[k]) if alt[k] > 0 else np.nan for k in keys])
        ok = ~np.isnan(lm) & ~np.isnan(la)
        side = sum(1 for k in keys if (main[k] > 1) != (alt[k] > 1))
        big = max(keys, key=lambda k: abs(math.log(alt[k] / main[k])) if main[k] > 0 and alt[k] > 0 else -1)
        out[pool] = {"causes": len(keys), "causes_crossing_1": side,
                     "median_abs_pct_change": float(np.median(np.abs(np.exp(la[ok] - lm[ok]) - 1)) * 100),
                     "spearman_log_ratio": float(pd.Series(lm[ok]).corr(pd.Series(la[ok]), method="spearman")),
                     "largest_mover": f"{big[1]} {main[big]:.3f} -> {alt[big]:.3f}"}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=2000)
    draws = ap.parse_args().draws
    OUT.mkdir(parents=True, exist_ok=True)
    summ = json.load(open(EXP / "figure4_summary.json", encoding="utf-8"))

    ids, year = B.load_base()
    causes, _ = B.load_causes(ids)
    glob_b = B.load_global()
    ctry_b = B.load_country()
    base154, _ = B.frozen_countries(EXP)
    hist = IP.load_history()
    rows, report = [], {"spec": "methods/figure4_formula_sheet_v4.md", "plan": "methods/figure4_kld_plan_v3.md B4-B6",
                        "base_n": len(ids), "not_uncertainty_intervals": True}

    # 0. reproduce main exactly (guards against silent divergence from the verified builder)
    for name in ("22", "16"):
        r = scenarios(counts(causes, year, SETS[name]), glob_b, SETS[name])
        v = summ["versions"][name]
        assert abs(r["kld_base"] - v["kld_2010"]) < TOL and abs(r["kld_end"] - v["kld_2023"]) < TOL
        for k in ("observed", "research_fixed", "dalys_fixed"):
            assert abs(r[f"chg_{k}_pct"] - v["chg_2010_2023_pct"][k]) < 1e-9
        rows.append(row("main (reproduced)", name, r, "matches figure4_summary.json"))
    print("PASS  main 22/16 reproduced from builder functions")

    # 1. 20-cause set
    rows.append(row("20-cause set", "20", scenarios(counts(causes, year, SETS["20"]), glob_b, SETS["20"]),
                    "16 + mental, transport, unintentional, self-harm/violence"))

    rare_rows = []
    for name in ("22", "16"):
        S = SETS[name]
        main_r = scenarios(counts(causes, year, S), glob_b, S)
        # 2. fractional counting
        rows.append(row("fractional counting", name, scenarios(counts(causes, year, S, "fractional"), glob_b, S),
                        "each study weight 1 split equally across its retained causes"))
        # 3. add-one smoothing on research counts
        N1 = counts(causes, year, S)
        N1 = {t: defaultdict(float, {c: N1[t][c] + 1 for c in S}) for t in YEARS}
        rows.append(row("add-one smoothing (research)", name, scenarios(N1, glob_b, S), "q=(N+1)/(sum N+|S|)"))
        # 4. rare-cause exclusion, fixed support
        keep = [c for c in S if all(main_r["p"][t][c] >= .01 and main_r["q"][t][c] >= .01 for t in YEARS)]
        drop = [c for c in S if c not in keep]
        for c in S:
            rare_rows.append({"cause_set": name, "cause": c, "retained": c in keep,
                              "min_p_dalys": min(main_r["p"][t][c] for t in YEARS),
                              "min_q_research": min(main_r["q"][t][c] for t in YEARS)})
        assert len(keep) >= 2
        rows.append(row("rare-cause exclusion (>=1% both, every year)", name,
                        scenarios(counts(causes, year, keep), glob_b, keep),
                        f"{len(keep)} retained; excluded: {'; '.join(drop) or 'none'}"))
    pd.DataFrame(rare_rows).to_csv(OUT / "rare_cause_support.csv", index=False)

    # 5. all evidence (standalone reviews put back): the pre-3-Dec population
    m = read_master(usecols=["record_id", "year", "is_duplicate", "is_eligible", "sense_check_exclude"])
    assert len(m) == 56349
    ids_all = set(m.record_id.astype(str))
    year_all = dict(zip(m.record_id.astype(str), m.year.astype(int)))
    causes_all, _ = B.load_causes(ids_all)
    for name in ("22", "16"):
        rows.append(row("all evidence incl. standalone reviews", name,
                        scenarios(counts(causes_all, year_all, SETS[name]), glob_b, SETS[name]),
                        "56,349 v3b studies; previous population"))

    # 6. three-year rolling windows (pooled before normalisation)
    win = [(a, a + 2) for a in range(2010, 2022)]
    wkey = [f"{a}-{b}" for a, b in win]
    roll_rows = []
    for name in ("22", "16"):
        S = SETS[name]
        N = counts(causes, year, S)
        Nw = {k: defaultdict(float) for k in wkey}
        Bw = {}
        for k, (a, b) in zip(wkey, win):
            for t in range(a, b + 1):
                for c in S:
                    Nw[k][c] += N[t][c]
            for c in S:
                Bw[(k, c)] = sum(glob_b[(t, c)] for t in range(a, b + 1))
        r = scenarios(Nw, Bw, S, keys=wkey, base=wkey[0], end=wkey[-1])
        rows.append(row("3-year pooled windows", name, r, "2010-2012 vs 2021-2023"))
        for k in wkey:
            roll_rows.append({"cause_set": name, "window": k, "kld_observed": r["D"][k],
                              "kld_research_fixed": r["R"][k], "kld_dalys_fixed": r["H"][k]})
    pd.DataFrame(roll_rows).to_csv(OUT / "rolling_windows.csv", index=False)

    # 7. income-setting KLD (154 countries, publication-year group both sides, unique study-cause links per setting)
    geo = pd.read_csv(B.GEO_LONG, dtype=str, usecols=["record_id", "year", "iso3", "is_special"])
    geo = geo[geo.record_id.isin(ids) & (geo.is_special.str.upper() != "TRUE") & geo.year.isin([str(y) for y in YEARS])]
    geo = geo.drop_duplicates(["record_id", "iso3"])
    geo_t = [(r.record_id, int(r.year), r.iso3) for r in geo.itertuples()]
    for name in ("22", "16"):
        S = SETS[name]
        for pool, label in B.POOL_LABEL.items():
            links = {t: defaultdict(set) for t in YEARS}
            for rid, t, iso in geo_t:
                g = IP.group_at(hist, iso, t) if iso in base154 else None
                if g is None or B.POOLS[g] != pool:
                    continue
                for c in causes.get(rid, set()) & set(S):
                    links[t][c].add(rid)
            N = {t: defaultdict(float, {c: len(v) for c, v in links[t].items()}) for t in YEARS}
            Bp = defaultdict(float)
            for (t, iso, c), v in ctry_b.items():
                g = IP.group_at(hist, iso, t) if iso in base154 else None
                if g is not None and B.POOLS[g] == pool and c in S:
                    Bp[(t, c)] += v
            r = scenarios(N, Bp, S)
            rows.append(row(f"income setting: {label}", name, r,
                            f"links 2010 {int(sum(N[BASE].values()))}, 2023 {int(sum(N[END].values()))}"))
            if r["zero_research_cells"]:  # unsmoothed KLD infinite: report the prespecified add-one estimator too
                N1 = {t: defaultdict(float, {c: N[t][c] + 1 for c in S}) for t in YEARS}
                rows.append(row(f"income setting, add-one: {label}", name, scenarios(N1, Bp, S),
                                f"unsmoothed is infinite ({r['zero_research_cells']} zero cause-years); add-one q"))

    # 8. panel 4a sensitivities
    pa = {}
    allgbd = {iso for (_, iso, _) in ctry_b}
    by_pub = lambda iso, t: IP.group_at(hist, iso, t)  # noqa: E731
    fixed = lambda iso, t: IP.group_at(hist, iso, 2010)  # noqa: E731
    for name in ("22", "16"):
        S = SETS[name]
        ann, cum, n = panel_a_generic(causes, geo_t, ctry_b, base154, by_pub, S)
        ref = pd.read_csv(EXP / f"panel_a_ratio_{name}.csv")
        for r in ref.itertuples():
            assert abs(ann[(r.pool, r.cause)] - r.ratio) < 1e-12, "generic 4a does not reproduce builder"
        common = {(iso, t) for iso in base154 for t in YEARS if by_pub(iso, t) and fixed(iso, t)}
        ann_c, _, n_c = panel_a_generic(causes, geo_t, ctry_b, base154, by_pub, S, common)
        ann_f, _, n_f = panel_a_generic(causes, geo_t, ctry_b, base154, fixed, S, common)
        ann_b, _, n_b = panel_a_generic(causes, geo_t, ctry_b, allgbd, by_pub, S)
        pa[name] = {
            "main_counts": n,
            "cumulative_allocation_vs_main": compare_ratios(ann, cum),
            "fixed_2010_income_vs_publication_year_on_common_geography": {
                "counts_common": n_c, "counts_fixed": n_f, "common_country_years": len(common),
                "compare": compare_ratios(ann_c, ann_f)},
            "broader_204_locations_vs_154": {"counts_204": n_b, "compare": compare_ratios(ann, ann_b)}}
        pd.DataFrame([{"pool": k[0], "cause": k[1], "main": ann[k], "cumulative": cum[k],
                       "common_geo_pubyear": ann_c[k], "common_geo_fixed2010": ann_f[k], "geo_204": ann_b[k]}
                      for k in ann]).to_csv(OUT / f"panel_a_sensitivity_{name}.csv", index=False)
    print("PASS  generic 4a reproduces builder panel_a_ratio_{22,16}.csv")
    report["panel_a"] = pa

    # 9. B5 DALY model sensitivity (optional): mean-preserving log-normal from Global bounds, causes independent
    g = B._gbd_filter(pd.read_csv(B.GLOBAL_GBD))
    gb = {(int(r.year), r.cause_name): (r.val, r.lower, r.upper) for r in g.itertuples()}
    assert all(0 < lo <= v <= up for v, lo, up in gb.values())
    rng = np.random.default_rng(20261203)
    b5 = {}
    for name in ("22", "16"):
        S = SETS[name]
        N = counts(causes, year, S)
        sig = {k: (math.log(up) - math.log(lo)) / (2 * 1.96) for k, (v, lo, up) in gb.items()}
        mu = {k: math.log(gb[k][0]) - sig[k] ** 2 / 2 for k in gb}
        res = {}
        for model in ("independent_years", "shared_across_years"):
            d0s, d1s, chg = [], [], []
            for _ in range(draws):
                zc = {c: rng.standard_normal() for c in S}
                Bd = {(t, c): math.exp(mu[(t, c)] + sig[(t, c)] * (zc[c] if model == "shared_across_years"
                                                                     else rng.standard_normal()))
                      for t in (BASE, END) for c in S}
                r = scenarios(N, Bd, S, keys=[BASE, END])
                d0s.append(r["kld_base"]); d1s.append(r["kld_end"]); chg.append(r["chg_observed_pct"])
            q = lambda x: [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]  # noqa: E731
            res[model] = {"kld_2010_2.5_97.5": q(d0s), "kld_2023_2.5_97.5": q(d1s), "chg_pct_2.5_97.5": q(chg)}
        b5[name] = res
    report["b5_daly_model_sensitivity"] = {
        "draws": draws, "seed": 20261203, "fit": "sigma=(ln U - ln L)/3.92, mu=ln val - sigma^2/2; causes independent",
        "interpretation": "assumed dependence models for burden only, conditional on research counts; NOT confidence intervals",
        "results": b5}

    # 10. B6 trend diagnostics
    mm = read_master(usecols=["record_id", "year", "is_duplicate", "is_eligible", "sense_check_exclude", "is_full_eval", "review_has_original_evaluation"])
    mm = mm[mm.record_id.astype(str).isin(ids)]
    hybrid = set(mm[(mm.is_full_eval != "TRUE") & (mm.review_has_original_evaluation == "Yes")].record_id.astype(str))
    geo_ids = defaultdict(set)
    for rid, t, iso in geo_t:
        geo_ids[t].add(rid)
    diag = []
    for t in YEARS:
        ys = [rid for rid, y in year.items() if y == t]
        cs = [causes.get(r, set()) for r in ys]
        coded = [c for c in cs if c]
        d = {"year": t, "evaluations": len(ys),
             "pct_any_level2_cause": 100 * len(coded) / len(ys),
             "pct_hybrid_reviews": 100 * sum(r in hybrid for r in ys) / len(ys),
             "pct_with_country": 100 * len(geo_ids[t]) / len(ys),
             "pct_multi_cause_among_coded": 100 * sum(len(c) > 1 for c in coded) / len(coded),
             "mean_causes_per_coded": float(np.mean([len(c) for c in coded]))}
        for name in ("22", "16"):
            d[f"pct_cause_in_{name}"] = 100 * sum(bool(c & set(SETS[name])) for c in cs) / len(ys)
        diag.append(d)
    pd.DataFrame(diag).to_csv(OUT / "trend_diagnostics.csv", index=False)

    # descriptive linear trend across all 14 annual points (endpoint-free summary; not a significance test)
    trend = {}
    for name in ("22", "16"):
        a = pd.read_csv(EXP / f"kld_annual_{name}.csv")
        out = {}
        for col in ("kld_observed", "kld_research_fixed", "kld_dalys_fixed"):
            slope, icpt = np.polyfit(a.year, a[col], 1)
            fit0, fit1 = icpt + slope * BASE, icpt + slope * END
            out[col] = {"slope_per_year": float(slope), "fitted_2010": float(fit0), "fitted_2023": float(fit1),
                        "fitted_chg_pct": float(100 * (fit1 / fit0 - 1))}
        out["annual_sd_observed"] = float(a.kld_observed.std())
        out["mean_2010_2012"] = float(a.kld_observed[a.year <= 2012].mean())
        out["mean_2021_2023"] = float(a.kld_observed[a.year >= 2021].mean())
        trend[name] = out
    report["b6_linear_trend"] = trend

    pd.DataFrame(rows).to_csv(OUT / "kld_sensitivity_summary.csv", index=False)
    report["kld_sensitivities"] = rows
    with open(OUT / "sensitivity_summary.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1, default=float)

    pd.set_option("display.width", 200, "display.max_colwidth", 70)
    print(pd.DataFrame(rows).drop(columns="note").round(4).to_string(index=False))
    print(json.dumps(pa, indent=1))
    print(json.dumps(b5, indent=1))
    print(pd.DataFrame(diag).round(1).to_string(index=False))
    print(json.dumps(trend, indent=1))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
