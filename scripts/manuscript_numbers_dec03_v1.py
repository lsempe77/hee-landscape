"""Numbers for the 3 Dec 2026 manuscript text update (HEE v3b), on the base of the figure each sentence describes.

Owner decisions (3 Dec 2026):
- text describing Figure 2b, Figure 3 or Figure 4 uses the figure's base: ECONOMIC EVALUATIONS ONLY (46,261 =
  review_type "Not identified as a review" OR review_has_original_evaluation "Yes"); all other text stays on all
  56,349 v3b publications (exports/manuscript_v3b/numbers_v3b.json, scripts/manuscript_numbers_v3b.py);
- Figure 2: v7 (2a, 2d all publications; 2b, 2c evaluations); Figure 3: v5; Figure 4: 22 causes, weighted version.

Every value here is recomputed from the v3b inputs with HEE_BASE=v3b; the figure-derived values are read back from the
figures' own exports and cross-checked where the definition overlaps. Writes exports/manuscript_v3b/numbers_dec03.json.

    HEE_BASE=v3b python scripts/manuscript_numbers_dec03_v1.py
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
INC = ["Low income", "Lower middle income", "Upper middle income", "High income"]
rd = lambda p, **kw: pd.read_csv(p, dtype=str, keep_default_na=False, **kw)  # noqa: E731
pct = lambda a, b, d=1: round(100 * a / b, d)  # noqa: E731
k = {}

m = read_master()
assert len(m) == 56349
m["year"] = m.year.astype(int)
ev = m[(m.review_type == "Not identified as a review") | (m.review_has_original_evaluation == "Yes")]
assert len(ev) == 46261
eid = set(ev.record_id)
k["n_all"], k["n_eval"] = len(m), len(ev)

# ---- Figure 2a paragraph (all publications): share published 2020 onwards (incl. 2026)
k["all_2020_on"] = int((m.year >= 2020).sum())
k["all_2020_on_pct"] = pct(k["all_2020_on"], len(m))

# ---- Figure 2b paragraph (evaluations): countries named, coverage, concentration
geo = rd(P.GEO_LONG_SITE, usecols=["record_id", "iso3", "is_special"])
geo = geo[(geo.is_special.str.upper() != "TRUE") & ~geo.iso3.isin(["", "NA"])]
ge = geo[geo.record_id.isin(eid)].drop_duplicates(["record_id", "iso3"])
f2 = json.loads((ROOT / "exports" / "manuscript_figure2_v7" / "source_data" / "figure2_numbers.json").read_text(encoding="utf-8"))
k["eval_naming_country"] = int(ge.record_id.nunique())
assert k["eval_naming_country"] == f2["b"]["records_naming_country"]
k["eval_naming_country_pct"] = pct(k["eval_naming_country"], len(ev))
k["eval_geo_scope_not_none"] = int((ev.geo_scope != "none").sum())
k["eval_geo_scope_not_none_pct"] = pct(k["eval_geo_scope_not_none"], len(ev))
k["fig2b_countries"] = f2["b"]["countries"]
cj = json.loads((P.DOCS_DATA / "countries.json").read_text(encoding="utf-8"))
gbd204 = {c["iso3"] for c in cj}
named = set(ge.iso3)
k["countries_json_n"] = len(gbd204)
k["gbd_locations_with_eval"] = len(named & gbd204)
k["named_not_in_gbd_list"] = sorted(named - gbd204)
big = {c["iso3"]: c["country"] for c in cj if (c.get("pop") or 0) >= 1e6}
k["over_1m_countries"] = len(big)
k["over_1m_without_eval"] = sorted(big[c] for c in big if c not in named)
cnt = ge.iso3.value_counts()
order = list(cnt.index)
names = {c["iso3"]: c["country"] for c in cj}
k["top10"] = [(names.get(c, c), int(cnt[c])) for c in order[:10]]
for n_ in (3, 5, 10):
    k[f"top{n_}_pct"] = pct(ge[ge.iso3.isin(order[:n_])].record_id.nunique(), k["eval_naming_country"])
# same on all publications (Summary/1 Dec definition), for the record
ga = geo[geo.record_id.isin(set(m.record_id))].drop_duplicates(["record_id", "iso3"])
ca = ga.iso3.value_counts()
k["all_top3_pct"] = pct(ga[ga.iso3.isin(list(ca.index[:3]))].record_id.nunique(), ga.record_id.nunique())

# ---- Figure 3 paragraph (evaluations): GBD coding status, top causes
gb = rd(P.GBD_BY_RECORD)
gbe = gb[gb.record_id.isin(eid)]
k["eval_gbd_status"] = gbe.gbd_status.value_counts().to_dict()
dis = gbe[gbe.gbd_status == "disease"]
k["eval_gbd_disease"] = len(dis)
k["eval_gbd_disease_pct"] = pct(len(dis), len(ev))
gl = rd(P.GBD_DISEASE_LONG)
gl = gl[gl.record_id.isin(set(dis.record_id))].drop_duplicates(["record_id", "grp"])
c2 = gl.grp.value_counts()
k["eval_l2_top"] = {a: int(b) for a, b in c2.head(6).items()}
k["eval_l2_pct_of_coded"] = {a: pct(b, len(dis), 0) for a, b in c2.head(3).items()}
f3 = json.loads((ROOT / "exports" / "manuscript_figure3_v5" / "research_gap_numbers.json").read_text(encoding="utf-8"))
items = sorted((i for g in f3["A_B"]["groups"] for i in g["items"]), key=lambda i: -i["n"])
k["fig3a_top"] = [(i["cause"], i["n"], round(100 * i["share"], 1)) for i in items[:4]]
k["fig3a_base"] = f3["n_disease_coded"]

# ---- Figure 3d paragraph (single-country evaluations, income at publication, 4 groups)
iv = rd(P.DATA / "hee_intervention_class_v3b.csv").drop_duplicates("record_id")
ivm = dict(zip(iv.record_id, iv.intervention_class))
sc = ev[(ev.geo_scope == "single_country")].copy()
site = rd(P.MASTER_SITE, usecols=["record_id", "income_group_pubyear", "country_iso3"])
site = site.set_index("record_id")
sc["inc"] = sc.record_id.map(site.income_group_pubyear)
sc["iso"] = sc.record_id.map(site.country_iso3)
sc = sc[sc.inc.isin(INC)]
assert len(sc) == f3["D"]["n_single"], (len(sc), f3["D"]["n_single"])
sc["iv"] = sc.record_id.map(ivm).fillna("")
k["fig3d_pharma_n"] = int((sc.iv == "pharma").sum())
k["pharma_pct_by_income_eval"] = {g: pct(((sc.inc == g) & (sc.iv == "pharma")).sum(), (sc.inc == g).sum(), 3)
                                  for g in INC}
k["pharma_china_eval"] = int(((sc.iso == "CHN") & (sc.iv == "pharma")).sum())
k["pharma_china_share_of_umic_pharma"] = pct(k["pharma_china_eval"], ((sc.inc == "Upper middle income") & (sc.iv == "pharma")).sum())

# ---- authorship / funders / open access (all publications, as numbers_v3b.json)
N = json.loads((ROOT / "exports" / "manuscript_v3b" / "numbers_v3b.json").read_text(encoding="utf-8"))
bi = N["by_income"]
lo, hi = ["Low income", "Lower middle income"], ["Upper middle income", "High income"]
k["oa_lo"] = pct(sum(bi[g]["oa"] for g in lo), sum(bi[g]["oa_n"] for g in lo))
k["oa_hi"] = pct(sum(bi[g]["oa"] for g in hi), sum(bi[g]["oa_n"] for g in hi))
oa = m.is_oa
k["oa_known"], k["oa_free"] = int(oa.isin(["0", "1"]).sum()), int((oa == "1").sum())
k["oa_free_pct"] = pct(k["oa_free"], k["oa_known"])

# ---- synthesis counts (all publications, as key_numbers_manuscript_v1)
geoall = geo[geo.record_id.isin(set(m.record_id))]
syn = lambda s: {"publications": len(s), "countries": int(geoall[geoall.record_id.isin(s)].iso3.nunique())}  # noqa: E731
ivall = iv[iv.record_id.isin(set(m.record_id))]
k["synth_vaccines"] = syn(set(ivall.loc[ivall.intervention_class == "vaccine", "record_id"]))
gr = gb[gb.record_id.isin(set(m.record_id))]
l3 = gr.assign(l3=gr.gbd_l3.str.split(r"\s*[;|]\s*")).explode("l3")
k["synth_tb"] = syn(set(l3.loc[l3.l3 == "Tuberculosis", "record_id"]))
k["synth_malaria"] = syn(set(l3.loc[l3.l3 == "Malaria", "record_id"]))
k["synth_tb_single_l3"] = syn(set(gr.loc[gr.gbd_l3 == "Tuberculosis", "record_id"]))
k["synth_malaria_single_l3"] = syn(set(gr.loc[gr.gbd_l3 == "Malaria", "record_id"]))
tx = rd(P.DATA / "hee_included_titles_abstracts_for_review_screening_v3b.csv")
tx = tx[tx.record_id.isin(set(m.record_id))]
hpv = tx[(tx.title + " " + tx.abstract).str.contains(r"papillomavirus|\bHPV\b", case=False, regex=True)]
k["synth_hpv_mention"] = syn(set(hpv.record_id))

# ---- Figure 4 (22 causes, weighted, evaluations only)
s4 = json.loads((ROOT / "exports" / "figure4_v1" / "figure4_summary.json").read_text(encoding="utf-8"))["versions"]["22"]
a4 = pd.read_csv(ROOT / "exports" / "figure4_v1" / "kld_annual_22.csv")
k["fig4"] = dict(weighted_mean=s4["publication_weighted_mean_annual_kld"], weight_n=s4["weight_publications"],
                 kld_2010=s4["kld_2010"], kld_2023=s4["kld_2023"],
                 kld_min=float(a4.kld_observed.min()), kld_min_year=int(a4.loc[a4.kld_observed.idxmin(), "year"]),
                 weighted_vs_2010_pct=100 * (s4["publication_weighted_mean_annual_kld"] / s4["kld_2010"] - 1),
                 chg_2010_2023=s4["chg_2010_2023_pct"], chg_2010_2023_bias_adj=s4["chg_2010_2023_bias_adj_pct"],
                 links_2010=s4["links_2010"], links_2023=s4["links_2023"])

out = ROOT / "exports" / "manuscript_v3b" / "numbers_dec03.json"
out.write_text(json.dumps(k, indent=1, default=str), encoding="utf-8")
print(json.dumps(k, indent=1, default=str))
