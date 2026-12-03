"""Figure 4 check B1, panel 4a regression (v1, 2 Dec 2026).

Spec: methods/figure4_formula_sheet_v4.md ("Reproduce the old current-income/2023-burden/all-level-2 rule first as a
regression check; then separately reconcile changed grouping, period, cause set and burden aggregation").

Step 0 reproduces the 1 Dec 2026 v3b manuscript Figure 5 rule (hee_country_base_v3.research_vs_burden_by_cause):
current World Bank group, HIC vs pooled low- and middle-income, all publication years, 2023 burden, all 22 level-2
causes, pooled (one-period) shares. It is checked (a) against the old module itself to 1e-12 and (b) against every
value printed in data/data/HEE_manuscript-Dec-01-2026-v3b.docx (2 decimals; counts exact).

Then one rule is switched at a time, cumulatively, in the order the owner asked for:
  1   grouping: LICs + LMICs vs UMICs + HICs (current groups)
  2a  publication-year income for research (July of year Y = FY(Y+1); no gap-filling)
  2b  burden-year income for the 2023 burden (same rule)
  3a  publications restricted to 2010-2023 (still one pooled period, 2023 burden)
  3b  annual shares 2010-2023 on both sides (year-specific burden and groups), equal-year average, then ratio
  4   16-cause set (weights re-split and both sides renormalized within the 16)
Step 3b must equal exports/figure4_v1/panel_a_ratio_22.csv and step 4 panel_a_ratio_16.csv (builder outputs, 1e-12).

Pools across the grouping change are compared as poorer side (L&MIC -> LIC+LMIC) and richer side (HIC -> UMIC+HIC).
This is a diagnostic mapping: the groups are not the same countries.

Written independently of build_figure4_data_v3.py (only the World Bank history helper is shared).

    python scripts/regress_figure4_4a_v2.py
Outputs: exports/figure4_v1/regress_4a_steps.csv (one row per step/pool/cause), regress_4a_summary.json
"""
import csv
import glob
import json
import math
import os
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["HEE_BASE"] = "v3b"
from hee_paths_v3b import read_master, ROOT  # noqa: E402
import build_income_pubyear_v2 as IP  # noqa: E402

OUT = ROOT / "exports" / "figure4_v1"
GEO = ROOT / "data" / "v3b" / "hee_geo_long_v3b.csv"
DIS = ROOT / "data" / "v3b" / "gbd_disease_long_v3b.csv"
GBD = sorted(glob.glob(str(ROOT / "data" / "raw" / "GBD data" / "IHME-GBD_2023_DATA-*.csv")))
LOC = ROOT / "data" / "raw" / "denominator_gbd_source.csv"
CJSON = ROOT / "docs" / "data" / "countries.json"
MS_DOCX = ROOT / "data" / "data" / "HEE_manuscript-Dec-01-2026-v3b.docx"
YEARS = list(range(2010, 2024))
NOT_STATED = {"Infections, disease not stated", "Injuries, cause not stated"}
C16 = ["Cardiovascular diseases", "Maternal and neonatal disorders", "Respiratory infections and tuberculosis",
       "Neoplasms", "Enteric infections", "Musculoskeletal disorders", "Chronic respiratory diseases",
       "Neglected tropical diseases and malaria", "Neurological disorders", "Digestive diseases",
       "Diabetes and kidney diseases", "HIV/AIDS and sexually transmitted infections", "Nutritional deficiencies",
       "Sense organ diseases", "Skin and subcutaneous diseases", "Substance use disorders"]
C22 = C16 + ["Mental disorders", "Transport injuries", "Unintentional injuries",
             "Self-harm and interpersonal violence", "Other infectious diseases", "Other non-communicable diseases"]
GROUPS = ["Low income", "Lower middle income", "Upper middle income", "High income"]
# side "poor" / "rich" under each grouping
OLD_SIDE = {"Low income": "poor", "Lower middle income": "poor", "Upper middle income": "poor", "High income": "rich"}
NEW_SIDE = {"Low income": "poor", "Lower middle income": "poor", "Upper middle income": "rich", "High income": "rich"}
# 1 Dec v3b manuscript (Results "Several causes received less research", Figure 5 note, Discussion): (cause, side, value)
MS_TEXT_KEYS = {
    ("Transport injuries", "rich"): "0.34", ("Transport injuries", "poor"): "0.10",
    ("Self-harm and interpersonal violence", "rich"): "0.14", ("Self-harm and interpersonal violence", "poor"): "0.07",
    ("Mental disorders", "rich"): "0.75", ("Mental disorders", "poor"): "0.31",
    ("Cardiovascular diseases", "rich"): "0.70", ("Cardiovascular diseases", "poor"): "0.45",
    ("Neurological disorders", "rich"): "0.60", ("Neurological disorders", "poor"): "0.43",
    ("Musculoskeletal disorders", "rich"): "0.66", ("Musculoskeletal disorders", "poor"): "0.44",
    ("Maternal and neonatal disorders", "poor"): "0.57", ("Skin and subcutaneous diseases", "poor"): "0.57",
    ("Enteric infections", "poor"): "0.77", ("HIV/AIDS and sexually transmitted infections", "poor"): "4.02"}
MS_COUNTS = {"rich": "23,505", "poor": "9,087"}


# ---------------------------------------------------------------- inputs
def load(all_evidence=False):
    m = read_master(usecols=["record_id", "is_duplicate", "is_eligible", "sense_check_exclude", "is_full_eval", "review_has_original_evaluation"])
    if not all_evidence:
        m = m[(m.is_full_eval == "TRUE") | (m.review_has_original_evaluation == "Yes")]
    ids = set(m.record_id.astype(str))
    assert len(ids) == (56349 if all_evidence else 46261)
    with open(CJSON, encoding="utf-8") as f:
        rows = json.load(f)
    base = {c["iso3"]: c["income"] for c in rows
            if c["income"] in GROUPS and (c["pop"] or 0) >= 1e6 and (c["dalys"] or 0) > 0}
    assert len(base) == 154
    geo = pd.read_csv(GEO, dtype=str, usecols=["record_id", "year", "iso3", "is_special"])
    geo = geo[geo.record_id.isin(ids) & (geo.is_special.str.upper() != "TRUE") & geo.iso3.isin(base)]
    assert geo.groupby(["record_id", "iso3"]).year.nunique().max() == 1, "pair with two years"
    pairs = [(r.record_id, r.iso3, int(r.year)) for r in geo.drop_duplicates(["record_id", "iso3"]).itertuples()]
    d = pd.read_csv(DIS, dtype=str)
    d = d[d.record_id.isin(ids) & ~d.grp.isin(NOT_STATED)]
    assert set(d.grp) <= set(C22), set(d.grp) - set(C22)
    causes = d.groupby("record_id")["grp"].apply(lambda s: frozenset(s)).to_dict()
    loc = dict(pd.read_csv(LOC, usecols=["location_id", "iso3"]).drop_duplicates().values)
    bur = {}
    for f in GBD:
        g = pd.read_csv(f)
        g = g[(g.measure_id == 2) & (g.metric_name == "Number") & (g.age_name == "All ages") & (g.sex_name == "Both")
              & (g.population_group_name == "All Population") & g.cause_name.isin(C22)]
        for r in g.itertuples():
            key = (int(r.year), loc[r.location_id], r.cause_name)
            assert bur.get(key, r.val) == r.val, f"conflicting duplicate {key}"
            bur[key] = float(r.val)
    for t in YEARS:
        for iso in base:
            for c in C22:
                assert (t, iso, c) in bur, f"missing burden {t} {iso} {c}"
    return ids, base, pairs, causes, bur


# ---------------------------------------------------------------- one generic calculation
def compute(pairs, causes, bur, base, hist, *, side_map, research_income, burden_income, pub_years, annual, S):
    """Returns ({(side, cause): ratio}, {(side, cause): (research share, burden share)}, counts per side).

    research_income / burden_income: "current" (countries.json) or "year" (FY(Y+1) of the publication / burden year).
    pub_years: None (all) or a set. annual: False = pooled research over pub_years vs 2023 burden;
    True = annual shares t in 2010..2023 on both sides, equal-year average, then ratio."""
    S = list(S)
    Sset = set(S)

    def grp(iso, t, rule):
        return base[iso] if rule == "current" else IP.group_at(hist, iso, t)

    R = defaultdict(float)          # (t or None, side, c)
    n = defaultdict(int)
    for rid, iso, t in pairs:
        if pub_years is not None and t not in pub_years:
            continue
        cs = causes.get(rid, frozenset()) & Sset
        if not cs:
            continue
        g = grp(iso, t, research_income)
        if g is None:
            n["no_group"] += 1
            continue
        side = side_map[g]
        n[side] += 1
        for c in cs:
            R[(t if annual else None, side, c)] += 1 / len(cs)
    burden_years = YEARS if annual else [2023]
    B = defaultdict(float)
    for t in burden_years:
        for iso in base:
            g = grp(iso, t, burden_income)
            if g is None:
                continue
            for c in S:
                B[(t if annual else None, side_map[g], c)] += bur[(t, iso, c)]
    ratio, sh = {}, {}
    for side in ("poor", "rich"):
        keys = YEARS if annual else [None]
        rs, bs = defaultdict(float), defaultdict(float)
        for t in keys:
            tr = sum(R[(t, side, c)] for c in S)
            tb = sum(B[(t, side, c)] for c in S)
            assert tr > 0 and tb > 0, (side, t)
            for c in S:
                rs[c] += R[(t, side, c)] / tr / len(keys)
                bs[c] += B[(t, side, c)] / tb / len(keys)
        for c in S:
            ratio[(side, c)] = rs[c] / bs[c] if bs[c] > 0 else None
            sh[(side, c)] = (rs[c], bs[c])
    return ratio, sh, dict(n)


STEPS = [  # (id, label, settings) cumulative
    ("0", "Manuscript rule: current groups, HIC vs L&MIC, all years, 2023 burden, 22 causes",
     dict(side_map=OLD_SIDE, research_income="current", burden_income="current", pub_years=None, annual=False, S=C22)),
    ("1", "Grouping: LIC+LMIC vs UMIC+HIC",
     dict(side_map=NEW_SIDE, research_income="current", burden_income="current", pub_years=None, annual=False, S=C22)),
    ("2a", "Publication-year income for research",
     dict(side_map=NEW_SIDE, research_income="year", burden_income="current", pub_years=None, annual=False, S=C22)),
    ("2b", "Burden-year (2023) income for burden",
     dict(side_map=NEW_SIDE, research_income="year", burden_income="year", pub_years=None, annual=False, S=C22)),
    ("3a", "Publications 2010-2023 only (pooled, 2023 burden)",
     dict(side_map=NEW_SIDE, research_income="year", burden_income="year", pub_years=set(YEARS), annual=False, S=C22)),
    ("3b", "Annual shares 2010-2023 both sides, equal-year average",
     dict(side_map=NEW_SIDE, research_income="year", burden_income="year", pub_years=set(YEARS), annual=True, S=C22)),
    ("4", "16-cause set (Figure 4 main)",
     dict(side_map=NEW_SIDE, research_income="year", burden_income="year", pub_years=set(YEARS), annual=True, S=C16)),
]
BUILDER_POOL = {"low_lowermiddle": "poor", "uppermiddle_high": "rich"}


def manuscript_text():
    """Text of the v3b manuscript with tracked deletions removed (insertions kept)."""
    x = zipfile.ZipFile(MS_DOCX).read("word/document.xml").decode("utf-8")
    x = re.sub(r"<w:del\b.*?</w:del>", "", x, flags=re.S)
    return " ".join(re.sub(r"<[^>]+>", "", p) for p in re.findall(r"<w:p[ >].*?</w:p>", x, flags=re.S))


def main():
    ids, base, pairs, causes, bur = load()
    hist = IP.load_history()
    res = {}
    _, old_base, old_pairs, old_causes, old_bur = load(all_evidence=True)
    if not any(x[0] == "0e" for x in STEPS):
        STEPS.insert(1, ("0e", "Exclude standalone reviews: economic evaluations only", dict(STEPS[0][2])))
    for sid, label, kw in STEPS:
        if sid == "0":
            res[sid] = compute(old_pairs, old_causes, old_bur, old_base, hist, **kw)
        else:
            res[sid] = compute(pairs, causes, bur, base, hist, **kw)
    checks = []

    def check(name, ok, detail):
        checks.append({"check": name, "result": "PASS" if ok else "FAIL", "detail": detail})
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")

    # --- step 0 vs old module (independent code path: old module reads hee_geo_long_v3_site.csv / gbd_disease_long.csv)
    import hee_country_base_v3 as HCB
    old = HCB.research_vs_burden_by_cause()
    r0, _, n0 = res["0"]
    diffs = [abs(old["hic" if s == "rich" else "lmic"]["ratio"][c] - r0[(s, c)]) for s in ("poor", "rich") for c in C22]
    check("B1.0a step 0 = hee_country_base_v3 (44 ratios)", max(diffs) < 1e-12, f"max |diff| {max(diffs):.2e}")
    check("B1.0b step 0 counts = old module", (old["hic"]["n_pairs"], old["lmic"]["n_pairs"]) == (n0["rich"], n0["poor"]),
          f"HIC {n0['rich']:,}, L&MIC {n0['poor']:,}")
    # --- step 0 vs printed manuscript
    txt = manuscript_text()
    bad = [f"{c} {s} {r0[(s, c)]:.4f}->{v}" for (c, s), v in MS_TEXT_KEYS.items() if f"{r0[(s, c)]:.2f}" != v]
    present = all(v in txt for v in MS_TEXT_KEYS.values())
    check("B1.0c step 0 = 1 Dec v3b manuscript printed ratios (16 values, 2 dp)", not bad and present,
          "all match" if not bad else "; ".join(bad))
    cnt_ok = all(f"{n0[s]:,}" == v and v in txt for s, v in MS_COUNTS.items())
    check("B1.0d step 0 = manuscript counts (23,505 / 9,087)", cnt_ok, f"{n0['rich']:,} / {n0['poor']:,}")
    # --- end steps vs builder
    for sid, name in (("3b", "22"), ("4", "16")):
        b = pd.read_csv(OUT / f"panel_a_ratio_{name}.csv")
        dd = [abs(row.ratio - res[sid][0][(BUILDER_POOL[row.pool], row.cause)]) for row in b.itertuples()]
        check(f"B1.{sid} step {sid} = builder panel_a_ratio_{name}.csv ({len(dd)} ratios)",
              len(dd) == 2 * len(STEPS[[s[0] for s in STEPS].index(sid)][2]["S"]) and max(dd) < 1e-12,
              f"max |diff| {max(dd):.2e}")

    # --- movement table
    rows, moves = [], {}
    ids_ = [s[0] for s in STEPS]
    for k, (sid, label, kw) in enumerate(STEPS):
        ratio, sh, n = res[sid]
        prev = res[ids_[k - 1]][0] if k else None
        for side in ("poor", "rich"):
            for c in C22:
                if c not in kw["S"]:
                    continue
                r = ratio[(side, c)]
                step_log = math.log(r / prev[(side, c)]) if prev and prev.get((side, c)) and r else None
                rows.append({"step": sid, "label": label, "side": side, "cause": c,
                             "research_share": sh[(side, c)][0], "daly_share": sh[(side, c)][1], "ratio": r,
                             "ratio_prev_step": prev[(side, c)] if prev else None,
                             "fold_change_vs_prev": math.exp(step_log) if step_log is not None else None,
                             "abs_log_change_vs_prev": abs(step_log) if step_log is not None else None,
                             "n_counts_side": n.get(side), "n_no_income_group": n.get("no_group", 0)})
        if k:
            sel = [r for r in rows if r["step"] == sid]
            moves[sid] = {
                "label": label,
                "counts": {"poor": n.get("poor"), "rich": n.get("rich"), "no_income_group": n.get("no_group", 0)},
                **{f"{side}_median_abs_pct_change": 100 * (math.exp(sorted(x["abs_log_change_vs_prev"] for x in sel
                                                                    if x["side"] == side)[len([x for x in sel if x["side"] == side]) // 2]) - 1)
                   for side in ("poor", "rich")},
                **{f"{side}_max": max(((x["cause"], x["ratio_prev_step"], x["ratio"]) for x in sel if x["side"] == side),
                                      key=lambda z: abs(math.log(z[2] / z[1])))
                   for side in ("poor", "rich")},
                "n_crossing_1": sum((x["ratio_prev_step"] - 1) * (x["ratio"] - 1) < 0 for x in sel)}
    with open(OUT / "regress_4a_steps.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(OUT / "regress_4a_summary.json", "w", encoding="utf-8") as f:
        json.dump({"spec": "methods/figure4_formula_sheet_v4.md (B1, panel 4a)", "checks": checks,
                   "step0_counts": n0, "moves": moves,
                   "october_kld_regression": "NOT PERFORMED: October KLD work archived 2 Dec 2026; not used or compared"},
                  f, indent=1)

    print("\nStep-by-step movement (cumulative; median |% change| per cause vs previous step; largest mover)")
    for sid, m in moves.items():
        print(f" {sid:3s} {m['label']}")
        print(f"     counts poor {m['counts']['poor']:,} rich {m['counts']['rich']:,} no group {m['counts']['no_income_group']:,}"
              f"   median |chg| poor {m['poor_median_abs_pct_change']:.1f}% rich {m['rich_median_abs_pct_change']:.1f}%"
              f"   crossing 1: {m['n_crossing_1']}")
        for side in ("poor", "rich"):
            c, a, b = m[f"{side}_max"]
            print(f"     largest {side}: {c} {a:.3f} -> {b:.3f} ({100 * (b / a - 1):+.0f}%)")
    print("\nPer-cause ratios (poor side | rich side):")
    print(f" {'cause':45s}" + "".join(f"{s:>7s}" for s in ids_) + " |" + "".join(f"{s:>7s}" for s in ids_))
    for c in C22:
        line = f" {c[:45]:45s}"
        for side in ("poor", "rich"):
            for sid in ids_:
                v = res[sid][0].get((side, c))
                line += f"{v:7.2f}" if v is not None else "      -"
            line += " |" if side == "poor" else ""
        print(line)
    n_fail = sum(c["result"] == "FAIL" for c in checks)
    print(f"\n{len(checks) - n_fail}/{len(checks)} PASS; October KLD regression NOT PERFORMED (archived).")
    sys.exit(1 if n_fail else 0)


if __name__ == "__main__":
    main()
