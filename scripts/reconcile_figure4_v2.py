"""Figure 4 base reconciliation (plan v2, checks A2 "all IDs accounted for" and B2), 2 Dec 2026.

Part 1 (4b/4c): every one of the 46,261 v3b studies is placed in exactly one category per cause set:
  outside 2010-2023 | no level-2 disease row | only "not stated" causes | only causes outside the set | >=1 cause in set
  per year, with cause-coding completeness and review share, and checked against exports/figure4_v1/kld_annual_*.csv.
Part 2 (4a): a step-by-step bridge from Figure 3 v5's base (research_gap_numbers.json: single-country economic
  evaluations coded to a disease, 2,317 LIC/LMIC and 25,148 UMIC/HIC) to 4a's publication-country counts, changing
  one restriction at a time.
Also compares the disease and geo files used by Figure 3 (hee_paths_v3, site copies) and Figure 4 (*_v3b).

Writes exports/figure4_v1/reconcile_base_by_year_{16,22}.csv and reconcile_4a_bridge.csv; prints PASS/FAIL.
Usage:  python scripts/reconcile_figure4_v2.py
"""
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("HEE_BASE", "v3b")
import build_figure4_data_v3 as B  # noqa: E402  (paths, cause sets and the frozen manifest only)
import build_income_pubyear_v2 as IP  # noqa: E402
import hee_paths_v3 as P  # noqa: E402
import income_pubyear_figure_data_v2 as fd  # noqa: E402
from hee_paths_v3b import read_master  # noqa: E402

EXP = B.ROOT / "exports" / "figure4_v1"
FIG3 = B.ROOT / "exports" / "manuscript_figure3_v5" / "research_gap_numbers.json"
LO = {"Low income", "Lower middle income"}
HI = {"Upper middle income", "High income"}
FAILS = []


def check(label, ok, detail=""):
    print(f"  {'PASS' if ok else 'FAIL'}  {label}{('  ' + detail) if detail else ''}")
    if not ok:
        FAILS.append(label)


def side(g):
    return "lo" if g in LO else ("hi" if g in HI else None)


def main():
    m = read_master(usecols=["record_id", "year", "is_duplicate", "is_eligible", "sense_check_exclude",
                             "review_type", "review_has_original_evaluation", "geo_scope", "is_full_eval"])
    m = m[(m.is_full_eval == "TRUE") | (m.review_has_original_evaluation == "Yes")]
    m = m.assign(record_id=m.record_id.astype(str), year=m.year.astype(int))
    ids = set(m.record_id)
    m["is_eval"] = (m.review_type == "Not identified as a review") | (m.review_has_original_evaluation == "Yes")
    m["is_review"] = m.review_type != "Not identified as a review"

    print("[files: Figure 3 vs Figure 4 inputs]")
    d3 = pd.read_csv(P.GBD_DISEASE_LONG, dtype=str)
    d4 = pd.read_csv(B.DISEASE_LONG, dtype=str)
    k3 = set(map(tuple, d3[d3.record_id.isin(ids)][["record_id", "grp"]].values))
    d4 = d4[d4.record_id.isin(ids)]
    k4 = set(map(tuple, d4[["record_id", "grp"]].values))
    check("disease file: Figure 4 = Figure 3 restricted to the base", k3 == k4,
          f"{len(k4):,} pairs; Figure 3 file has {int((~d3.record_id.isin(ids)).sum())} rows outside the base")
    g3 = pd.read_csv(P.GEO_LONG_SITE, dtype=str, usecols=["record_id", "year", "iso3", "is_special"])
    g4 = pd.read_csv(B.GEO_LONG, dtype=str, usecols=["record_id", "year", "iso3", "is_special"])
    s3 = set(map(tuple, g3[g3.record_id.isin(ids)].fillna("").values))
    s4 = set(map(tuple, g4[g4.record_id.isin(ids)].fillna("").values))
    check("geo file: Figure 4 = Figure 3 restricted to the base", s3 == s4,
          f"{len(s4):,} rows; only-in-3 {len(s3 - s4)}, only-in-4 {len(s4 - s3)}")
    check("evaluations-only subset = 46,261", int(m.is_eval.sum()) == 46261, f"{int(m.is_eval.sum()):,}")

    # ---------------- Part 1 ----------------
    lvl2 = d4[~d4.grp.isin(B.NOT_STATED)].groupby("record_id").grp.apply(set)
    any_row = set(d4.record_id)
    for name, S in B.CAUSE_SETS.items():
        print(f"\n[Part 1: 4b/4c base accounting, {name} causes]")
        Sset = set(S)

        def cat(r):
            if r.year not in B.YEARS:
                return "outside_2010_2023"
            if r.record_id not in any_row:
                return "no_disease_row"
            cs = lvl2.get(r.record_id, set())
            if not cs:
                return "only_not_stated"
            return "with_cause_in_set" if cs & Sset else "only_outside_set"
        m["cat"] = [cat(r) for r in m.itertuples()]
        tot = m.cat.value_counts()
        check(f"all 46,261 IDs in exactly one category ({name})", int(tot.sum()) == 46261 and m.record_id.is_unique,
              "; ".join(f"{k} {v:,}" for k, v in tot.items()))
        inyr = m[m.year.isin(B.YEARS)]
        t = inyr.groupby("year").agg(studies=("record_id", "size"), reviews=("is_review", "sum"),
                                     evaluations=("is_eval", "sum"))
        t = t.join(pd.crosstab(inyr.year, inyr.cat)).fillna(0).astype(int)
        for c in ("no_disease_row", "only_not_stated", "only_outside_set", "with_cause_in_set"):
            if c not in t:
                t[c] = 0
        t["pct_any_level2_cause"] = 100 * (t.only_outside_set + t.with_cause_in_set) / t.studies
        t["pct_cause_in_set"] = 100 * t.with_cause_in_set / t.studies
        t["pct_reviews"] = 100 * t.reviews / t.studies
        ka = pd.read_csv(EXP / f"kld_annual_{name}.csv").set_index("year")
        check(f"per-year studies and studies-with-cause match kld_annual_{name}.csv",
              (t.studies == ka.studies_in_base).all() and (t.with_cause_in_set == ka.studies_with_cause).all())
        t.reset_index().to_csv(EXP / f"reconcile_base_by_year_{name}.csv", index=False, float_format="%.3f")
        print(t[["studies", "with_cause_in_set", "pct_any_level2_cause", "pct_cause_in_set", "pct_reviews"]]
              .round(1).to_string())

    # ---------------- Part 2 ----------------
    print("\n[Part 2: 4a bridge from Figure 3 v5]")
    f3 = json.loads(FIG3.read_text(encoding="utf-8"))
    # Figure 3's loader (fd.load) reads these columns from the site master (is_eligible TRUE); it also needs an
    # intervention file that is not in data/v3b, so read the two columns directly.
    col = fd.CODINGS["pubyear"]
    site = pd.read_csv(P.MASTER_SITE, dtype=str, usecols=["record_id", "is_eligible", col])
    site = site[site.is_eligible == "TRUE"].rename(columns={col: "inc3"})[["record_id", "inc3"]]
    check("evaluation IDs are a subset of the site master", ids <= set(site.record_id), f"{len(site):,}")
    m = m.merge(site, on="record_id", how="left")
    anycause = set(d4.record_id)                                   # Figure 3: any GBD row, incl. "not stated"
    hist = IP.load_history()
    geo = g4[g4.is_special.str.upper() != "TRUE"].drop_duplicates(["record_id", "iso3"]).assign(
        year=lambda x: x.year.astype(int))
    print(f"  note  non-special geo rows with blank iso3 (no country; never counted in 4a): {int(geo.iso3.isna().sum())}")
    geo = geo[geo.iso3.notna()].copy()
    geo["inc4"] = [IP.group_at(hist, i, y) for i, y in zip(geo.iso3, geo.year)]
    n_iso = geo.groupby("record_id").iso3.nunique()
    with open(EXP / "figure4_country_manifest.csv", encoding="utf-8") as f:
        base154 = set(f.read().split()[1:])

    bridge = []

    def add(step, desc, unit, lo, hi, cset="any"):
        bridge.append({"step": step, "change": desc, "unit": unit, "causes": cset, "lo": int(lo), "hi": int(hi)})
        print(f"  {step:>3}  {desc:<72} {cset:>4}  LIC/LMIC {int(lo):>6,}  UMIC/HIC {int(hi):>6,}  ({unit})")

    sc = m[(m.geo_scope == "single_country") & m.inc3.isin(LO | HI)]
    s0 = sc[sc.is_eval & sc.record_id.isin(anycause)]
    lo0, hi0 = (s0.inc3.map(side) == "lo").sum(), (s0.inc3.map(side) == "hi").sum()
    add("S0", "Figure 3 v5 base: single-country evaluations with a GBD row, master income", "studies", lo0, hi0)
    check("S0 reproduces Figure 3 v5 (2,317 / 25,148)",
          (lo0, hi0) == (f3["A_B"]["n_single_coded"]["lo"], f3["A_B"]["n_single_coded"]["hi"]))

    # S1: income from the geo file with the 4a rule (FY(Y+1), Taiwan, no gap-fill), single-country studies
    one = geo[geo.record_id.isin(n_iso[n_iso == 1].index)].set_index("record_id")
    sc1 = m[m.geo_scope == "single_country"].copy()
    sc1["iso3"] = sc1.record_id.map(one.iso3)
    sc1["inc4"] = sc1.record_id.map(one.inc4)
    both = sc1[sc1.inc3.isin(LO | HI) | sc1.inc4.isin(LO | HI)]
    agree = (both.inc3 == both.inc4).mean()
    multi = int((sc1.record_id.map(n_iso).fillna(0) != 1).sum())
    check("single-country: master income_group_pubyear = 4a FY(Y+1) lookup", agree == 1.0,
          f"agreement {100 * agree:.3f}% of {len(both):,}; single-country studies without exactly one country row: {multi}")
    s1 = sc1[sc1.is_eval & sc1.record_id.isin(anycause) & sc1.inc4.isin(LO | HI)]
    add("S1", "income from geo file with the 4a FY(Y+1) rule", "studies",
        (s1.inc4.map(side) == "lo").sum(), (s1.inc4.map(side) == "hi").sum())
    s2 = sc1[sc1.record_id.isin(anycause) & sc1.inc4.isin(LO | HI)]
    add("S2", "retain evaluations only (standalone reviews excluded)", "studies",
        (s2.inc4.map(side) == "lo").sum(), (s2.inc4.map(side) == "hi").sum())
    s3_ = s2[s2.year.isin(B.YEARS)]
    add("S3", "restrict to publication years 2010-2023", "studies",
        (s3_.inc4.map(side) == "lo").sum(), (s3_.inc4.map(side) == "hi").sum())
    s4_ = s3_[s3_.iso3.isin(base154)]
    add("S4", "restrict to the 154 countries (>=1 million people)", "studies",
        (s4_.inc4.map(side) == "lo").sum(), (s4_.inc4.map(side) == "hi").sum())
    summ = json.loads((EXP / "figure4_summary.json").read_text(encoding="utf-8"))
    for name, S in B.CAUSE_SETS.items():
        inset = set(d4[d4.grp.isin(S)].record_id)
        s5 = s4_[s4_.record_id.isin(inset)]
        add("S5", "restrict to studies with >=1 cause in the set (drops 'not stated')", "studies",
            (s5.inc4.map(side) == "lo").sum(), (s5.inc4.map(side) == "hi").sum(), name)
        g6 = geo[geo.record_id.isin(ids) & geo.year.isin(B.YEARS) & geo.iso3.isin(base154)
                 & geo.inc4.isin(LO | HI) & geo.record_id.isin(inset)]
        lo6, hi6 = (g6.inc4.map(side) == "lo").sum(), (g6.inc4.map(side) == "hi").sum()
        add("S6", "+ multi-country studies: one count per study per country (4a unit)", "pub-country counts",
            lo6, hi6, name)
        acc = summ["versions"][name]["panel_a_accounting"]
        check(f"S6 equals 4a counts in figure4_summary.json ({name})",
              (lo6, hi6) == (acc["counts_low_lowermiddle"], acc["counts_uppermiddle_high"]),
              f"{acc['counts_low_lowermiddle']:,} / {acc['counts_uppermiddle_high']:,}")
    pd.DataFrame(bridge).to_csv(EXP / "reconcile_4a_bridge.csv", index=False)

    print(f"\n{'ALL PASS' if not FAILS else 'FAILED: ' + '; '.join(FAILS)}")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
