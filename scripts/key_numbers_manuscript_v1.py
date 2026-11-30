"""Site key numbers computed the way the manuscript computes them (HEE v3 paper draft, 30 Nov 2026).

Used by rebuild_v3_v2.py. Each key notes the manuscript sentence it reproduces. Definitions:
- base: is_eligible & !is_duplicate (59,898 in v3);
- originals: not a review, or a review that also reports an original evaluation (49,810);
  reviews = the rest (10,088), so the 135 reviews with an original evaluation count as evaluations;
- generic measure: a QALY or DALY outcome in hee_outcomes_long (34.0%), not uses_qaly;
- "named a country": geo_scope is not "none" (single, multi-country or region/global), among originals (71.9%);
  the stricter share that names a specific country is kept as named_specific_country_pct_orig;
- country concentration: share of publications naming a country that name any of the top k (union);
- growth: 5-year blocks (2010-14 vs 2020-24), since 2025-26 are incomplete;
- syntheses: all publications (reviews included) coded to the single GBD level-3 cause / primary vaccine
  class / HPV in title or abstract; countries counted over the same publications.
Funder names use build_wellcome_analysis.funders_of (the site's cleaning): 15,153 with a funder. The
paper gives 15,172: it treats 50 more of the 15,222 non-empty funder strings as no funder (its rule is
not in the data share), so this one number differs slightly.
"""
from collections import Counter

import pandas as pd

import hee_paths_v3 as P

REVIEWS = ["Systematic review", "Review (non-systematic)"]


def _pct(a, b, d=1):
    return round(100 * a / b, d) if b else None


def _read(path, ids, **kw):
    if not path.exists():
        return None
    d = pd.read_csv(path, dtype=str, keep_default_na=False, **kw)
    return d[d["record_id"].isin(ids)]


def key_numbers(paths):
    """paths: dict with master, geo, outcomes, gbd_long, gbd_rec, topics, interv, texts (Path or None)."""
    from build_wellcome_analysis import funders_of

    m = P.read_master(paths["master"])
    ids = set(m["record_id"])
    n = len(m)
    is_rev = m["review_type"].isin(REVIEWS)
    orig = m[~is_rev | (m["review_has_original_evaluation"] == "Yes")]
    oid = set(orig["record_id"])
    no = len(orig)
    k = {"publications": n, "original_evaluations": no, "original_pct": _pct(no, n),
         "reviews": n - no, "reviews_pct": _pct(n - no, n),
         "reviews_with_original_evaluation": int((is_rev & (m["review_has_original_evaluation"] == "Yes")).sum())}

    # Evaluation types among originals (paper: 39.1% CUA, 30.8% CEA, 19.3% CCA, 5.8% CBA, 5.1% other)
    et = orig["econ_eval_type"].value_counts()
    main = {"Cost-utility": "cua_pct", "Cost-effectiveness": "cea_pct", "Cost-consequence": "cca_pct",
            "Cost-benefit": "cba_pct"}
    for t, key in main.items():
        k[key] = _pct(et.get(t, 0), no)
    k["other_type_pct"] = _pct(no - sum(et.get(t, 0) for t in main), no)
    mb = orig["model_based"]
    k["model_based_pct_orig_known"] = _pct((mb == "TRUE").sum(), mb.isin(["TRUE", "FALSE"]).sum(), 0)

    # Time (paper: 51% from 2020; 2010-14 -> 2020-24 "nearly doubled"; CUA 35% in 2010 -> 43% in 2025)
    y = pd.to_numeric(m["year"], errors="coerce")
    k["years"] = [int(y.min()), int(y.max())]
    k["from_2020_pct"] = _pct((y >= 2020).sum(), n, 0)
    b1, b2 = int(y.between(2010, 2014).sum()), int(y.between(2020, 2024).sum())
    k["pubs_2010_14"], k["pubs_2020_24"], k["growth_2010_14_to_2020_24"] = b1, b2, round(b2 / b1, 2)
    oy = pd.to_numeric(orig["year"], errors="coerce")
    for yr in (2010, 2025):
        s = orig[oy == yr]
        k[f"cua_pct_{yr}"] = _pct((s["econ_eval_type"] == "Cost-utility").sum(), len(s), 0)

    # Geography (paper: 71.9% of originals; 191 countries; top 3/5/10 = 49.6/58.7/71.3% of naming pubs)
    k["named_country_pct_orig"] = _pct((orig["geo_scope"].replace("", "none") != "none").sum(), no)
    geo = _read(paths["geo"], ids)
    geo = geo[(geo["is_special"].str.upper() != "TRUE") & (geo["iso3"] != "")].drop_duplicates(["record_id", "iso3"])
    named = set(geo["record_id"])
    k["named_specific_country_pct_orig"] = _pct(len(named & oid), no)
    k["publications_naming_a_country"] = len(named)
    k["countries_with_studies"] = int(geo["iso3"].nunique())
    vc = geo["iso3"].value_counts()
    k["top_countries"] = {c: int(v) for c, v in vc.head(10).items()}
    for top in (3, 5, 10):
        u = geo[geo["iso3"].isin(vc.head(top).index)]["record_id"].nunique()
        k[f"top{top}_countries_share_pct"] = _pct(u, len(named))
    k["pct_naming_lmic_of_named"] = _pct(
        geo.loc[geo["income_broad"] == "Low & middle income", "record_id"].nunique(), len(named))

    # Outcomes (paper: 34.0% QALY or DALY; adverse events 23%, survival 21%, symptoms 16%)
    out = _read(paths["outcomes"], ids, usecols=["record_id", "family"])
    fam = out.groupby("family")["record_id"].nunique()
    k["qaly_or_daly_pct"] = _pct(out.loc[out["family"].isin(["QALYs", "DALYs"]), "record_id"].nunique(), n)
    k["qaly_pct"] = _pct(fam.get("QALYs", 0), n)
    k["daly_pct"] = _pct(fam.get("DALYs", 0), n)
    for f, key in [("Adverse events / harms", "adverse_events_pct"), ("Survival / mortality", "survival_pct"),
                   ("Symptoms / clinical scores", "symptoms_pct")]:
        k[key] = _pct(fam.get(f, 0), n, 0)

    # GBD causes (paper: 49,681 with a cause; neoplasms 21%, CVD 11%; AFR 79% communicable, HIV 27%)
    gl = _read(paths["gbd_long"], ids).drop_duplicates(["record_id", "grp"])
    n_cause = gl["record_id"].nunique()
    k["gbd_cause_publications"], k["gbd_cause_pct"] = n_cause, _pct(n_cause, n)
    k["top_diseases_gbd"] = {g: int(v) for g, v in gl["grp"].value_counts().head(10).items()}
    k["neoplasms_pct_of_coded"] = _pct(k["top_diseases_gbd"].get("Neoplasms", 0), n_cause, 0)
    gr = _read(paths["gbd_rec"], ids) if paths.get("gbd_rec") else None
    if gr is not None:
        k["gbd_status"] = {s: int(v) for s, v in gr["gbd_status"].value_counts().items()}
    if "who_region" in m.columns:
        afr = set(m.loc[m["who_region"] == "African Region", "record_id"])
        ga = gl[gl["record_id"].isin(afr)]
        na = ga["record_id"].nunique()
        k["afr_communicable_pct"] = _pct(ga.loc[ga["l1"].str.startswith("Communicable"), "record_id"].nunique(), na, 0)
        if gr is not None:
            hiv = gr[gr["record_id"].isin(afr) & gr["gbd_l3"].str.split("; ").apply(lambda x: "HIV/AIDS" in x)]
            k["afr_hiv_pct"] = _pct(hiv["record_id"].nunique(), na, 0)

    # Topics (paper: 105 topics, 15% unassigned)
    tp = _read(paths["topics"], ids) if paths.get("topics") else None
    if tp is not None:
        k["topics"] = int(tp.loc[tp["cluster"] != "-1", "cluster"].nunique())
        k["topic_unassigned_pct"] = _pct((tp["cluster"] == "-1").sum(), n, 0)

    # Funders and open access (paper: 15,172 with a funder; NIHR incl. HTA 12%; OA 51,655 known, 66.2% free)
    fund, with_f = Counter(), 0
    for v in m["funders"]:
        if v and v != "NA":
            names = funders_of(v)
            with_f += bool(names)
            fund.update(names)
    k["funder_recorded"], k["funder_recorded_pct"] = with_f, _pct(with_f, n)
    k["top_funders_pct_of_funded"] = {f: _pct(c, with_f) for f, c in fund.most_common(10)}
    oa = m["is_oa"]
    known, free = int(oa.isin(["0", "1", "TRUE", "FALSE"]).sum()), int(oa.isin(["1", "TRUE"]).sum())
    k["oa_known"], k["oa_known_pct"], k["oa_free"], k["oa_free_pct_of_known"] = known, _pct(known, n), free, _pct(free, known)

    # Synthesis counts (paper: vaccines 2,736 / 155; TB 740 / 85; malaria 301 / 57; HPV 741 / 91)
    def syn(sel):
        return {"publications": len(sel), "countries": int(geo[geo["record_id"].isin(sel)]["iso3"].nunique())}
    iv = _read(paths["interv"], ids) if paths.get("interv") else None
    if iv is not None:
        k["synth_vaccines"] = syn(set(iv.loc[iv["intervention_class"] == "vaccine", "record_id"]))
    if gr is not None:
        k["synth_tb"] = syn(set(gr.loc[gr["gbd_l3"] == "Tuberculosis", "record_id"]))
        k["synth_malaria"] = syn(set(gr.loc[gr["gbd_l3"] == "Malaria", "record_id"]))
    tx = _read(paths["texts"], ids) if paths.get("texts") else None
    if tx is not None:
        hpv = tx[(tx["title"] + " " + tx["abstract"]).str.contains(r"papillomavirus|\bHPV\b", case=False, regex=True)]
        k["synth_hpv_mention"] = syn(set(hpv["record_id"]))
    return k


def v3_paths():
    return dict(master=P.MASTER, geo=P.GEO_LONG, outcomes=P.OUTCOMES_LONG, gbd_long=P.GBD_DISEASE_LONG,
                gbd_rec=P.GBD_BY_RECORD, topics=P.TOPIC_MAP, interv=P.INTERVENTION_CLASS, texts=P.TITLES_ABSTRACTS)


def v21_paths():
    return dict(master=P.V21_MASTER, geo=P.V21_GEO_LONG, outcomes=P.V21_OUTCOMES_LONG,
                gbd_long=P.V21_GBD_DISEASE_LONG, gbd_rec=P.V21_GBD_BY_RECORD, topics=P.V21_TOPIC_MAP,
                interv=P.V21_INTERVENTION_CLASS, texts=None)


# Manuscript values (draft of 30 Nov 2026) to check v3 against; differences are printed by the driver.
MANUSCRIPT = {
    "publications": 59898, "original_evaluations": 49810, "reviews": 10088, "reviews_with_original_evaluation": 135,
    "cua_pct": 39.1, "cea_pct": 30.8, "cca_pct": 19.3, "cba_pct": 5.8, "other_type_pct": 5.1,
    "model_based_pct_orig_known": 56, "from_2020_pct": 51, "cua_pct_2010": 35, "cua_pct_2025": 43,
    "named_country_pct_orig": 71.9, "countries_with_studies": 191,
    "top3_countries_share_pct": 49.6, "top5_countries_share_pct": 58.7, "top10_countries_share_pct": 71.3,
    "qaly_or_daly_pct": 34.0, "adverse_events_pct": 23, "survival_pct": 21, "symptoms_pct": 16,
    "gbd_cause_publications": 49681, "neoplasms_pct_of_coded": 21, "afr_communicable_pct": 79, "afr_hiv_pct": 27,
    "topics": 105, "topic_unassigned_pct": 15, "funder_recorded": 15172,
    "oa_known": 51655, "oa_free": 34180, "oa_free_pct_of_known": 66.2,
    "synth_vaccines": {"publications": 2736, "countries": 155}, "synth_tb": {"publications": 740, "countries": 85},
    "synth_malaria": {"publications": 301, "countries": 57}, "synth_hpv_mention": {"publications": 741, "countries": 91},
}
