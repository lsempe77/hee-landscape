"""Independent verification of manuscript Figure 3 (research gap, v5) on HEE v3b (3 Dec 2026).

Recomputes every count in exports/manuscript_figure3_v5/research_gap_numbers.json from the raw inputs WITHOUT
importing the builder (build_research_gap_figure_v5.py) or its data helper (income_pubyear_figure_data_v2.py), and
by a deliberately different route:
  - population: the canonical v3b reader read_master() (not the site master file) and the Figure 4 evaluation rule
    (is_full_eval == "TRUE" OR review_has_original_evaluation == "Yes"), not the builder's review_type rule;
  - income of a single-country study: income_group_pubyear of its one country in the geo long file, not the
    record-level column on the master row;
  - pandas group-bys instead of Python Counters.
Also asserts that no standalone review enters any panel.

    HEE_BASE=v3b python scripts/verify_figure3_v1.py        (prints PASS/FAIL per check; exit 1 on any FAIL)
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hee_paths_v3 as P  # noqa: E402
from hee_paths_v3b import ROOT, read_master  # noqa: E402

if P.BASE != "v3b":
    sys.exit("Run with HEE_BASE=v3b")

NUMS = ROOT / "exports" / "manuscript_figure3_v5" / "research_gap_numbers.json"
LO = {"Low income", "Lower middle income"}
HI = {"Upper middle income", "High income"}
fails = []


def check(name, got, want):
    ok = got == want if not isinstance(want, float) else abs(got - want) < 1e-9
    print(f"{'PASS' if ok else 'FAIL'}  {name}: recomputed {got} vs figure {want}")
    if not ok:
        fails.append(name)


def main():
    fig = json.loads(NUMS.read_text(encoding="utf-8"))
    m = read_master()
    check("v3b records", len(m), fig["n_records"])
    ev = m[(m.is_full_eval == "TRUE") | (m.review_has_original_evaluation == "Yes")]
    reviews = set(m.record_id) - set(ev.record_id)
    check("evaluations (population)", len(ev), fig["n_studies"])
    check("standalone reviews excluded", len(reviews), 10088)

    # single-country income from the geo long file (one country, income known)
    geo = pd.read_csv(P.GEO_LONG_SITE, dtype=str, keep_default_na=False,
                      usecols=["record_id", "iso3", "is_special", "income_group_pubyear"])
    geo = geo[geo.record_id.isin(set(ev.record_id))]
    sc_ids = set(ev.loc[ev.geo_scope == "single_country", "record_id"])
    g1 = geo[geo.record_id.isin(sc_ids) & (geo.is_special.str.upper() != "TRUE") & ~geo.iso3.isin(["", "NA"])]
    g1 = g1.drop_duplicates(["record_id", "iso3"])
    n_iso = g1.groupby("record_id").iso3.nunique()
    multi = n_iso[n_iso > 1]
    print(f"info  single_country evaluations with >1 country row in geo file: {len(multi)}")
    inc = g1.drop_duplicates("record_id").set_index("record_id").income_group_pubyear
    inc = inc[inc.isin(LO | HI)]
    side = inc.map(lambda x: "lo" if x in LO else "hi")
    single = set(side.index)

    # D: interventions among single-country evaluations
    iv = pd.read_csv(P.DATA / "hee_intervention_class_v3b.csv", dtype=str, keep_default_na=False)
    iv = iv.drop_duplicates("record_id").set_index("record_id").intervention_class
    d = pd.DataFrame({"side": side}).join(iv.rename("interv"))
    check("D single-country evaluations", len(d), fig["D"]["n_single"])
    for it in fig["D"]["interventions"]:
        sub = d[d.interv.fillna("") == (it["key"] or "")]
        check(f"D {it['key']} n", len(sub), it["n"])
        check(f"D {it['key']} n_lo", int((sub.side == "lo").sum()), it["n_lo"])

    # A/B: single-country disease-coded evaluations, GBD level-2 causes
    gbd = pd.read_csv(P.GBD_DISEASE_LONG, dtype=str, keep_default_na=False)
    gbd = gbd[gbd.grp != ""].drop_duplicates(["record_id", "grp"])
    coded_any = set(gbd.record_id) & set(ev.record_id)
    check("disease-coded evaluations, any geography", len(coded_any), fig["n_disease_coded_any_geo"])
    gs = gbd[gbd.record_id.isin(single)].assign(side=lambda x: x.record_id.map(side))
    sc = gs.record_id.nunique()
    check("A/B single-country disease-coded evaluations", sc, fig["n_disease_coded"])
    nside = gs.drop_duplicates("record_id").side.value_counts()
    for k in ("lo", "hi"):
        check(f"A/B n_single_coded {k}", int(nside.get(k, 0)), fig["A_B"]["n_single_coded"][k])
    per = gs.groupby(["grp", "side"]).record_id.nunique().unstack(fill_value=0)
    for grp in fig["A_B"]["groups"]:
        for it in grp["items"]:
            c = it["cause"]
            check(f"A/B {c} n", int(per.loc[c].sum()), it["n"])
            check(f"A/B {c} n_lo", int(per.loc[c, "lo"]), it["n_lo"])
            check(f"A/B {c} n_hi", int(per.loc[c, "hi"]), it["n_hi"])

    # C: topics among single-country evaluations
    tm = pd.read_csv(P.TOPIC_MAP, dtype=str, keep_default_na=False).drop_duplicates("record_id")
    tm = tm[tm.record_id.isin(single) & ~tm.cluster.isin(["", "-1"])]
    tm = tm.assign(side=tm.record_id.map(side))
    check("C single-country evaluations with a topic", len(tm), fig["C"]["n_single_with_topic"])
    bt = tm.groupby("cluster").side.agg(n="size", n_lo=lambda s: int((s == "lo").sum()))
    shown = bt[bt.n >= fig["C"]["min_n"]]
    check("C topics with >= min_n", len(shown), fig["C"]["n_topics"])
    for t in fig["C"]["topics"]:
        check(f"C topic {t['cluster']} n", int(bt.loc[t["cluster"], "n"]), t["n"])
        check(f"C topic {t['cluster']} n_lo", int(bt.loc[t["cluster"], "n_lo"]), t["n_lo"])

    # no standalone review in any panel's base
    used = single | coded_any
    check("standalone reviews in any panel base", len(used & reviews), 0)

    n_checks_failed = len(fails)
    print("\nFIGURE 3 VERIFICATION", "PASS" if not fails else f"FAIL ({n_checks_failed}): {fails[:10]}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
