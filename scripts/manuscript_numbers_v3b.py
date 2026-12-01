"""Manuscript and appendix numbers on the current base (1 Dec 2026), for updating the paper to HEE v3b.

Run twice: `python scripts/manuscript_numbers_v3b.py` (v3, must reproduce the 30 Nov draft) and
`HEE_BASE=v3b python scripts/manuscript_numbers_v3b.py` (v3b). Writes exports/manuscript_v3b/numbers_<base>.json.
Each key names the manuscript sentence or appendix table it reproduces; DRAFT holds the printed value, and the v3 run
reports every key whose value differs from the draft (those are not changed in the paper; they get a comment).
Covers what key_numbers_manuscript_v1.py and hee_country_base_v3.py do not. methods/sense_check_v3b.md.
"""
import json
import os
import re
import sys
from collections import Counter

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hee_paths_v3 as P  # noqa: E402
from funder_rule_v3 import funder_recorded  # noqa: E402

INC = ["Low income", "Lower middle income", "Upper middle income", "High income"]
SYS = ["Private health system (United States)", "National health service or insurance",
       "Etatist social health insurance", "Social health insurance", "Out-of-pocket financed", "Donor financed"]
pct = lambda a, b, d=1: round(100 * a / b, d) if b else None
rd = lambda p, **kw: pd.read_csv(p, dtype=str, keep_default_na=False, **kw)

m = rd(P.MASTER_SITE)
m = m[(m.is_eligible == "TRUE") & (m.is_duplicate == "FALSE")].copy()
ids = set(m.record_id)
m["orig"] = (m.review_type == "Not identified as a review") | (m.review_has_original_evaluation == "Yes")
import build_authorship_figures_v2 as A  # noqa: E402  (the paper's local-author rule, e.g. 21,902 / 22,881)
_aff, _year, _single, _ = A.load()
_known = {r: v for r, v in _aff.items() if v}
localmap = {r: row["iso3"] in _known[r] for r, row in _single.items() if _known.get(r)}
m["aff_known"] = m.record_id.isin(set(localmap))
m["local"] = m.record_id.map(localmap).fillna(False).astype(bool)
m["oa_known"] = m.is_oa.isin(["0", "1"])
m["oa"] = m.is_oa == "1"
m["funded"] = m.funders.map(funder_recorded)
out = rd(P.OUTCOMES_LONG, usecols=["record_id", "family"])
out = out[out.record_id.isin(ids)]
fam = out.groupby("family").record_id.apply(set)
m["qaly"] = m.record_id.isin(fam.get("QALYs", set()))
m["daly"] = m.record_id.isin(fam.get("DALYs", set()))
m["generic"] = m.qaly | m.daly
iv = rd(P.INTERVENTION_CLASS, usecols=["record_id", "intervention_class"])
m["iclass"] = m.record_id.map(dict(zip(iv.record_id, iv.intervention_class))).fillna("")
m["pharma"] = m.iclass == "pharma"
m["cua"] = m.econ_eval_type == "Cost-utility"
single = m[m.geo_scope == "single_country"]
k = {"base": P.BASE, "n": len(m), "single": len(single), "single_classified": int(single.income_group_pubyear.isin(INC).sum()),
     "single_unclassified": int((~single.income_group_pubyear.isin(INC)).sum())}

# ---- by income at publication (manuscript para 60, 63, 64, 69, 70, 71; Table 1; appendix Table E1) ----
def group_table(col, groups, sub):
    rows = {}
    for g in groups:
        s = sub[sub[col] == g]
        o = s[s.orig]
        a = s[s.aff_known]
        ok = s[s.oa_known]
        f = s[s.funded]
        cls = s[s.iclass.isin([c for c in iv.intervention_class.unique() if c not in ("", "PARSE_FAIL")])]
        rows[g] = dict(n=len(s), pct_of=pct(len(s), len(sub[sub[col].isin(groups)])), orig=len(o), aff=len(a), oa_n=len(ok),
                       funded=len(f), local=int(a.local.sum()), local_pct=pct(a.local.sum(), len(a)),
                       oa=int(ok.oa.sum()), oa_pct=pct(ok.oa.sum(), len(ok)), funded_pct=pct(len(f), len(s)),
                       qaly_pct=pct(s.qaly.sum(), len(s)), daly_pct=pct(s.daly.sum(), len(s)),
                       generic_pct=pct(s.generic.sum(), len(s)), cua_pct=pct(o.cua.sum(), len(o)),
                       pharma_pct=pct(s.pharma.sum(), len(s)), pharma_pct_cls=pct(cls.pharma.sum(), len(cls)))
    return rows

k["by_income"] = group_table("income_group_pubyear", INC, single)
cls_all = single[single.income_group_pubyear.isin(INC) & ~single.iclass.isin(["", "PARSE_FAIL"])]
k["pharma_pct_single_classified"] = pct(cls_all.pharma.sum(), len(cls_all))
k["pharma_pct_single_incgroup"] = pct(single[single.income_group_pubyear.isin(INC)].pharma.sum(), k["single_classified"])
k["by_system"] = group_table("health_system", SYS, single)
k["system_classified"] = int(single.health_system.isin(SYS).sum())
k["system_orig"] = {g: int(((single.health_system == g) & single.orig).sum()) for g in SYS}

# ---- funders (para 70) ----
f_all = m[m.funded]
low = m.funders.str.lower()
pats = {"NIHR": r"national institute for health (?:and care )?research|\bnihr\b|health technology assessment programme|hta programme",
        "NSFC": r"national natural science foundation of china|\bnsfc\b", "NIH": r"national institutes of health",
        "Gates": r"gates foundation|bill (?:&|and) melinda gates|\bbmgf\b", "Gates_any": r"gates"}
k["funder_recorded"] = len(f_all)
k["no_funder"] = len(m) - len(f_all)
k["funder_pct"] = {n: pct(low[m.funded].str.contains(p).sum(), len(f_all), 0) for n, p in pats.items()}
fs = single[single.funded]
fl = fs.funders.str.lower()
k["funder_by_income"] = {g: {n: pct(fl[fs.income_group_pubyear == g].str.contains(p).sum(), int((fs.income_group_pubyear == g).sum()))
                             for n, p in pats.items()} for g in INC}

# ---- GBD causes (para 65) ----
gb = rd(P.GBD_BY_RECORD)
gb = gb[gb.record_id.isin(ids)]
k["gbd_status"] = gb.gbd_status.value_counts().to_dict()
dis = gb[gb.gbd_status == "disease"]
k["gbd_disease_pubs"] = len(dis)
k["gbd_disease_pct"] = pct(len(dis), len(m))
gl = rd(P.GBD_DISEASE_LONG)
gl = gl[gl.record_id.isin(set(dis.record_id))]
l2col = [c for c in gl.columns if "l2" in c.lower() and "name" in c.lower()] or [c for c in gl.columns if c.lower().endswith("l2")]
k["gbd_long_cols"] = list(gl.columns)
if l2col:
    c2 = gl.drop_duplicates(["record_id", l2col[0]])[l2col[0]].value_counts()
    k["gbd_l2_top"] = {a: int(b) for a, b in c2.head(8).items()}
    k["gbd_l2_pct_of_coded"] = {a: pct(b, len(dis), 0) for a, b in c2.head(3).items()}

# ---- topics (para 66-68) ----
tm = rd(P.TOPIC_MAP)
tm = tm[tm.record_id.isin(ids)]
lab = rd(P.TOPIC_LABELS)
k["topics"] = int(tm[tm.cluster != "-1"].cluster.nunique())
k["topic_unassigned_pct"] = pct((tm.cluster == "-1").sum(), len(m))
st = single.merge(tm, on="record_id")
st = st[(st.cluster != "-1") & st.income_group_pubyear.isin(INC)]
st["hic"] = st.income_group_pubyear == "High income"
k["topic_base"] = len(st)
k["topic_hic_pct"] = pct(st.hic.sum(), len(st))
t = st.groupby("cluster").agg(n=("hic", "size"), hic=("hic", "sum"))
t = t[t.n >= 30]
t["hic_pct"] = (100 * t.hic / t.n).round(1)
t["lmic_pct"] = (100 - 100 * t.hic / t.n).round(1)
names = dict(zip(lab.cluster, lab.label))
k["topics_ge30"] = len(t)
k["topic_top_hic"] = [(names.get(c, c), r.hic_pct, int(r.n)) for c, r in t.sort_values("hic_pct", ascending=False).head(4).iterrows()]
k["topic_top_lmic"] = [(names.get(c, c), r.lmic_pct, int(r.n)) for c, r in t.sort_values("lmic_pct", ascending=False).head(4).iterrows()]

# ---- appendix extras ----
o = m[m.orig]
k["orig_no_country_pct"] = pct((o.geo_scope == "none").sum(), len(o))
k["orig_no_country_nomodel_pct"] = pct(((o.geo_scope == "none") & (o.model_based != "TRUE")).sum(), (o.model_based != "TRUE").sum(), 0)
k["orig_no_country_model_pct"] = pct(((o.geo_scope == "none") & (o.model_based == "TRUE")).sum(), (o.model_based == "TRUE").sum(), 0)
k["reviews_with_orig"] = int(((m.review_type != "Not identified as a review") & m.orig).sum())
geo = rd(P.GEO_LONG_SITE)
geo = geo[geo.record_id.isin(set(single.record_id)) & (geo.who_region == "AMR")] if "who_region" in geo else geo
amr = single[single.who_region == "Region of the Americas"]
k["amr_us_pct"] = pct((amr.country_iso3 == "USA").sum(), len(amr), 0)
dz = gb[gb.gbd_status == "disease"]
l2 = dz.assign(l2=dz.gbd_l2.str.split(r"\s*[;|]\s*")).explode("l2")
l2 = l2[l2.l2 != ""].drop_duplicates(["record_id", "l2"])
k["gbd_l2_counts"] = {a: int(b) for a, b in l2.l2.value_counts().head(8).items()}
l1 = dz.assign(l1=dz.gbd_l1.str.split(r"\s*[;|]\s*")).explode("l1")
l1["reg"] = l1.record_id.map(dict(zip(m.record_id, m.who_region)))
k["communicable_pct_by_region"] = {r: pct(x[x.l1.str.startswith("Communicable")].record_id.nunique(), x.record_id.nunique(), 0)
                                   for r, x in l1.groupby("reg")}

# ---- country level (para 60-61, appendix Tables E2 and H2) ----
import hee_country_base_v3 as CB  # noqa: E402
base = CB.countries()
pr = CB.pairs(base)
rates = CB.income_group_rates(base, pr)
k["country_by_income"] = {g: dict(countries=sum(1 for v in base.values() if v["income"] == g), pairs=r["pairs"],
                                  pop=int(r["pop"]), dalys=int(round(r["dalys"])), per_10m=round(r["per_10m"], 1),
                                  ratio=round(r["ratio"], 2)) for g, r in rates.items()}
k["country_pairs"] = len(pr)
cnt = Counter(c for _, c in pr)
tc, td = len(pr), sum(v["dalys"] for v in base.values())
gap = {c: tc * v["dalys"] / td - cnt[c] for c, v in base.items()}
rel = {c: (cnt[c] / tc) / (v["dalys"] / td) for c, v in base.items() if cnt[c]}
k["largest_abs_gaps"] = [base[c]["country"] for c in sorted(gap, key=gap.get, reverse=True)[:3]]
k["largest_rel_gaps"] = [base[c]["country"] for c in sorted(rel, key=rel.get)[:3]]
k["zero_pub_countries"] = sorted(base[c]["country"] for c in base if not cnt[c])
_obs = dict(m[(m.geo_scope == "single_country") & m.health_system.isin(SYS)].groupby("country_iso3").health_system
            .agg(lambda x: x.mode().iat[0]))
_w = rd(P.DATA / "wesis_hc_current_cluster_2022.csv")
_code = dict(zip(_w.iso3c_abb, _w.iloc[:, -1]))
_name = {}
for c, s in _obs.items():  # WeSIS cluster code -> the paper's system name, learnt from the coded publications
    if c != "USA" and _code.get(c) not in ("", None):
        _name.setdefault(_code[c], Counter())[s] += 1
_name = {code: cn.most_common(1)[0][0] for code, cn in _name.items()}
sysmap = {c: ("Private health system (United States)" if c == "USA" else _name.get(_code.get(c))) for c in base}
sysmap.update({c: s for c, s in _obs.items() if c in base})
sbase = {c: v for c, v in base.items() if sysmap.get(c) in SYS}
spr = [(r, c) for r, c in pr if c in sbase]
scnt = Counter(sysmap[c] for _, c in spr)
spop, sdal = Counter(), Counter()
for c, v in sbase.items():
    spop[sysmap[c]] += v["pop"]
    sdal[sysmap[c]] += v["dalys"]
k["system_countries"] = len(sbase)
k["system_pairs"] = len(spr)
k["country_by_system"] = {g: dict(countries=sum(1 for c in sbase if sysmap[c] == g), pairs=scnt[g],
                                  per_10m=round(scnt[g] / spop[g] * 1e7, 1) if spop[g] else None,
                                  ratio=round((scnt[g] / len(spr)) / (sdal[g] / sum(sdal.values())), 2) if sdal[g] else None)
                          for g in SYS}

os.makedirs(P.ROOT / "exports" / "manuscript_v3b", exist_ok=True)
(P.ROOT / "exports" / "manuscript_v3b" / f"numbers_{P.BASE}.json").write_text(json.dumps(k, indent=1, default=str), encoding="utf-8")
print(json.dumps(k, indent=None, default=str)[:6000])
