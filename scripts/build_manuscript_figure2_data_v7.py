"""Manuscript Figure 2 data, v7 (3 Dec 2026): panel 2b on ECONOMIC EVALUATIONS ONLY; 2a, 2c, 2d as v5.

Owner, 3 Dec 2026: only 2b (the country bubble map) excludes standalone reviews. 2a and 2d keep all 56,349 v3b
studies, reviews included; 2c shows evaluation types and so already uses the 46,261 evaluations. (An all-panel
evaluations-only v6 was built and withdrawn the same day; it is not used.)

Evaluation = review_type == "Not identified as a review" OR review_has_original_evaluation == "Yes" (46,261; the
same IDs as Figures 3 and 4). Counting rules are those of the v5 panel builders (build_manuscript_panel_a_v5,
_b_v5, _c_v4, _d_v1), via build() below. Checks: 2a, 2c and 2d must equal the v5 source CSVs exactly; 2b on all
studies must equal v5 2b exactly (so only the population differs).

Writes exports/manuscript_figure2_v7/source_data/panel_{a,b,c,d}_source.csv and figure2_numbers.json.

    HEE_BASE=v3b python scripts/build_manuscript_figure2_data_v7.py
"""
import io
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hee_paths_v3b import GEO_LONG_SITE, ROOT, read_master  # noqa: E402

V5 = ROOT / "exports" / "manuscript_figure2_v5" / "source_data"
OUT = ROOT / "exports" / "manuscript_figure2_v7" / "source_data"
INCOME = ROOT / "data" / "wb_income_classification.csv"
OVERRIDE = {"TWN": "High income"}  # manuscript rule (panel b v5)
INC = ["High income", "Upper middle income", "Lower middle income", "Low income"]
TYPES = ["Cost-utility", "Cost-effectiveness", "Cost-consequence", "Cost-benefit"]
Y0, Y1 = 2010, 2025


def is_evaluation(m):
    return (m.review_type == "Not identified as a review") | (m.review_has_original_evaluation == "Yes")


def build(m):
    """Return the four panel tables and summary numbers for population m (one row per record)."""
    m = m.copy()
    m["year"] = m.year.astype(int)
    ids = set(m.record_id)
    num = {"n_records": len(m)}

    # 2a (panel_a_v5): records per publication year, 2010-2025 shown
    counts = m.year.value_counts().sort_index()
    a = counts.loc[2010:2025].rename_axis("year").rename("studies")
    num["a"] = dict(n_2010_2025=int(a.sum()), n_2026=int(counts.get(2026, 0)), base_2010_12=float(counts.loc[2010:2012].mean()),
                    share_2020_25_of_shown=100 * int(a.loc[2020:2025].sum()) / int(a.sum()),
                    share_2020_on_of_all=100 * float((m.year >= 2020).mean()), n_2025=int(a.loc[2025]))

    # 2b (panel_b_v5): record-country pairs, current WB income group; drop special codes and blanks
    geo = pd.read_csv(GEO_LONG_SITE, dtype=str, keep_default_na=False,
                      usecols=["record_id", "iso3", "is_special", "income_group_pubyear"])
    g = geo[geo.record_id.isin(ids) & (geo.is_special.str.upper() != "TRUE") & ~geo.iso3.isin(["", "NA"])]
    gb = g.drop_duplicates(["record_id", "iso3"])
    inc = pd.read_csv(INCOME, comment="#", dtype=str)
    income = dict(zip(inc.iso3, inc.income_group)) | OVERRIDE
    bc = gb.iso3.value_counts()
    b = pd.DataFrame({"iso3": bc.index, "studies": bc.values.astype(int)})
    b["income"] = b.iso3.map(lambda i: income.get(i, "Not classified"))
    # v5 keeps only countries with a map position; the figure builder asserts every iso3 has one
    from build_manuscript_panel_b_v5 import GEOJSON, SMALL
    gj = json.loads(GEOJSON.read_text(encoding="utf-8"))
    placed = set(SMALL)
    for f in gj["features"]:
        p = f["properties"]
        if p.get("CONTINENT") == "Antarctica":
            continue
        placed |= {c for c in (p["ISO_A3"], p["ADM0_A3"], p["ISO_A3_EH"], p["WB_A3"]) if c and c != "-99"}
    dropped = sorted(set(b.iso3) - placed)
    b = b[b.iso3.isin(placed)].sort_values("studies", ascending=False, kind="stable").reset_index(drop=True)
    num["b"] = dict(pairs=int(b.studies.sum()), countries=len(b), records_naming_country=int(gb.record_id.nunique()),
                    high_income_share=100 * b[b.income == "High income"].studies.sum() / b.studies.sum(),
                    dropped_no_map_position=dropped)

    # 2c (panel_c_v4): evaluation types 2010-2025, row shares
    o = m[is_evaluation(m) & m.year.between(2010, 2025)]
    tab = o.groupby(["year", "econ_eval_type"]).size().unstack(fill_value=0)[TYPES]
    c = (tab.div(tab.sum(axis=1), axis=0) * 100).round(2).assign(evaluations=tab.sum(axis=1))
    num["c"] = dict(n=int(tab.values.sum()), cu_2010=float(c.loc[2010, "Cost-utility"]),
                    cu_2025=float(c.loc[2025, "Cost-utility"]))

    # 2d (panel_d_v1): share of the year's records naming >= 1 country in each pub-year income group
    yr = dict(zip(m.record_id, m.year))
    gd = g.copy()
    gd["year"] = gd.record_id.map(yr)
    rows = []
    for y in (Y0, Y1):
        n = int((m.year == y).sum())
        s = gd[gd.year == y].drop_duplicates(["record_id", "income_group_pubyear"])
        for k in INC:
            k_n = int((s.income_group_pubyear == k).sum())
            rows.append(dict(year=y, group=k, studies=k_n, all_studies=n, share=100 * k_n / n))
        k_n = s[s.income_group_pubyear.isin(INC[1:])].record_id.nunique()
        rows.append(dict(year=y, group="Any low- or middle-income", studies=k_n, all_studies=n, share=100 * k_n / n))
    d = pd.DataFrame(rows).round(2)
    num["d"] = {f"{r.group}|{r.year}": dict(n=int(r.studies), denom=int(r.all_studies), share=float(r.share))
                for r in d.itertuples()}
    return a, b, c, d, num


def same_as_v5(name, df, index):
    old = pd.read_csv(V5 / f"panel_{name}_source.csv")
    new = pd.read_csv(io.StringIO(df.to_csv(index=index)))
    return old.shape == new.shape and old.equals(new[old.columns])


def main():
    m = read_master()
    assert len(m) == 56349, len(m)
    ev = m[is_evaluation(m)]
    assert len(ev) == 46261, len(ev)
    f4 = m[(m.is_full_eval == "TRUE") | (m.review_has_original_evaluation == "Yes")]
    assert set(ev.record_id) == set(f4.record_id), "evaluation definition differs from Figure 4"

    a, b_all, c, d, num_all = build(m)        # all studies: 2a, 2c (evaluations inside), 2d
    _, b, _, _, num_ev = build(ev)            # evaluations: 2b
    checks = {"2a = v5": same_as_v5("a", a, True), "2c = v5": same_as_v5("c", c, True),
              "2d = v5": same_as_v5("d", d, False), "2b on all studies = v5": same_as_v5("b", b_all, False)}
    for k_, ok in checks.items():
        print("PASS" if ok else "FAIL", k_)
    assert all(checks.values()), "v7 must leave 2a, 2c, 2d and the 2b counting rule unchanged"

    OUT.mkdir(parents=True, exist_ok=True)
    a.to_csv(OUT / "panel_a_source.csv")
    b.to_csv(OUT / "panel_b_source.csv", index=False)
    c.to_csv(OUT / "panel_c_source.csv")
    d.to_csv(OUT / "panel_d_source.csv", index=False)
    num = {"population": {"2a": "all v3b studies", "2b": "economic evaluations", "2c": "economic evaluations",
                          "2d": "all v3b studies"},
           "n_studies": num_all["n_records"], "n_evaluations": num_ev["n_records"],
           "a": num_all["a"], "b": num_ev["b"], "c": num_all["c"], "d": num_all["d"],
           "b_all_studies_v5": num_all["b"]}
    (OUT / "figure2_numbers.json").write_text(json.dumps(num, indent=1), encoding="utf-8")
    print(json.dumps(num["b"], indent=1))


if __name__ == "__main__":
    main()
