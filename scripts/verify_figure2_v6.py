"""Independent check of manuscript Figure 2 v6 (evaluations only) on HEE v3b (3 Dec 2026).

Recomputes the v6 source CSVs (exports/manuscript_figure2_v6/source_data/) without importing the data builder,
by a different route: Figure 4's evaluation rule (is_full_eval == "TRUE" OR review_has_original_evaluation == "Yes")
and groupby/merge instead of the builder's loops. Also checks the figure notes quote the same numbers and that no
standalone review is counted.

    HEE_BASE=v3b python scripts/verify_figure2_v6.py
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hee_paths_v3b import GEO_LONG_SITE, ROOT, read_master  # noqa: E402

SRC = ROOT / "exports" / "manuscript_figure2_v6" / "source_data"
NOTES = ROOT / "exports" / "manuscript_figure2_v6" / "figure2_notes.txt"
fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name} {detail}")
    if not ok:
        fails.append(name)


m = read_master()
ev = m[(m.is_full_eval == "TRUE") | (m.review_has_original_evaluation == "Yes")].copy()
ev["year"] = ev.year.astype(int)
check("population 46,261", len(ev) == 46261, len(ev))

a = pd.read_csv(SRC / "panel_a_source.csv").set_index("year").studies
a2 = ev.groupby("year").size().loc[2010:2025]
check("2a annual counts", a.equals(a2.rename("studies")), f"sum {a.sum()} vs {a2.sum()}")

geo = pd.read_csv(GEO_LONG_SITE, dtype=str, keep_default_na=False)
geo = geo[(geo.is_special.str.upper() != "TRUE") & ~geo.iso3.isin(["", "NA"])]
ge = geo.merge(ev[["record_id", "year"]].rename(columns={"year": "y"}), on="record_id")
pairs = ge.drop_duplicates(["record_id", "iso3"])
b = pd.read_csv(SRC / "panel_b_source.csv").set_index("iso3").studies
b2 = pairs.groupby("iso3").size()
check("2b country counts", b.sort_index().equals(b2.reindex(b.index).sort_index()) and set(b2.index) == set(b.index),
      f"pairs {b.sum()} vs {b2.sum()}, countries {len(b)} vs {len(b2)}")
check("2b standalone reviews counted", not (set(pairs.record_id) - set(ev.record_id)))

c = pd.read_csv(SRC / "panel_c_source.csv").set_index("year")
t = ev[ev.year.between(2010, 2025)].groupby("year").econ_eval_type.value_counts(normalize=True).unstack() * 100
check("2c type shares", (c[t.columns].sub(t).abs().max().max()) < 0.006)
check("2c totals = 2a", c.evaluations.equals(a2.rename("evaluations")))

d = pd.read_csv(SRC / "panel_d_source.csv")
for y in (2010, 2025):
    den = int((ev.year == y).sum())
    s = ge[ge.y == y]
    for k in ["High income", "Upper middle income", "Lower middle income", "Low income"]:
        n = s.loc[s.income_group_pubyear == k, "record_id"].nunique()
        row = d[(d.year == y) & (d.group == k)].iloc[0]
        check(f"2d {y} {k}", row.studies == n and row.all_studies == den and abs(row.share - 100 * n / den) < .006,
              f"{n}/{den}")
    n = s.loc[s.income_group_pubyear.isin(["Upper middle income", "Lower middle income", "Low income"]), "record_id"].nunique()
    row = d[(d.year == y) & (d.group == "Any low- or middle-income")].iloc[0]
    check(f"2d {y} any L&MIC", row.studies == n, f"{n}/{den} = {100 * n / den:.1f}%")

txt = NOTES.read_text(encoding="utf-8")
for s_ in [f"{a.sum():,} economic evaluations", f"{int((ev.year == 2026).sum()):,} evaluations",
           f"{b.sum():,} evaluation–country", f"named by {pairs.record_id.nunique():,} evaluations",
           f"n = {int((ev.year == 2010).sum()):,}", f"n = {int((ev.year == 2025).sum()):,}"]:
    check(f"note quotes '{s_}'", s_ in txt)
check("notes do not say 'studies'", "studies" not in txt.lower())

print("\nFIGURE 2 v6 VERIFICATION", "PASS" if not fails else f"FAIL: {fails}")
sys.exit(1 if fails else 0)
