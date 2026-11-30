"""The manuscript's country-level base for population and burden comparisons (HEE dataset v3, 30 Nov 2026).

Manuscript (30 Nov 2026 draft), methods: "Country-level population and burden comparisons use one current income
group per country." "A publication on several countries counted once for each country ... and a publication on
several diseases was shared equally among them. For the country-level comparison, research and burden are restricted
to the same 154 sovereign countries with at least one million people, a current income group and GBD data.
Cause-specific comparisons use GBD level-2 causes only, excluding unspecified level-1 injury and infection labels,
and the same current country groups on both sides. Within each publication, weights sum to one across its identified
level-2 causes."

Every map figure that compares research with population or burden imports this module (owner decision 30 Nov 2026:
the map follows the manuscript's rules). Run it to check the base against the manuscript's numbers:

    python scripts/hee_country_base_v3.py
"""
import csv
import glob
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hee_paths_v3 as P  # noqa: E402

GROUPS = ["Low income", "Lower middle income", "Upper middle income", "High income"]
HIC = "High income"
NOT_STATED = {"Infections, disease not stated", "Injuries, cause not stated"}   # unspecified level-1 labels
BURDEN_YEAR = 2023
INCOME_RULE = ("Countries grouped by their current World Bank income group; the 154 countries with at least one "
               "million people, a current income group and GBD 2023 DALYs.")


def _read(path):
    csv.field_size_limit(10 ** 9)
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def countries():
    """iso3 -> {country, income (current), pop, dalys}: the manuscript's 154 countries."""
    with open(P.DOCS_DATA / "countries.json", encoding="utf-8") as f:
        rows = json.load(f)
    out = {c["iso3"]: {"country": c["country"], "income": c["income"], "pop": c["pop"], "dalys": c["dalys"]}
           for c in rows if c["income"] in GROUPS and (c["pop"] or 0) >= 1e6 and (c["dalys"] or 0) > 0}
    return out


def pairs(base=None):
    """Distinct (record_id, iso3) publication-country counts within the 154 countries (all publications in the map)."""
    base = base or countries()
    ids = set(P.read_master(usecols=["record_id", "is_duplicate", "is_eligible"])["record_id"])
    return sorted({(r["record_id"], r["iso3"]) for r in _read(P.GEO_LONG_SITE)
                   if r["record_id"] in ids and r["iso3"] in base and r["is_special"].upper() != "TRUE"})


def l2_weights():
    """record_id -> {GBD level-2 cause: weight}, weights summing to one; unspecified labels excluded."""
    causes = defaultdict(set)
    for r in _read(P.GBD_DISEASE_LONG):
        if r["grp"] not in NOT_STATED:
            causes[r["record_id"]].add(r["grp"])
    return {rid: {c: 1 / len(cs) for c in cs} for rid, cs in causes.items() if cs}


def l2_level1():
    """GBD level-2 cause -> level-1 name (from the v3 disease file)."""
    return {r["grp"]: r["l1"] for r in _read(P.GBD_DISEASE_LONG) if r["grp"] not in NOT_STATED}


def burden_l2(base=None, year=BURDEN_YEAR):
    """iso3 -> {level-2 cause: DALYs} for the base countries (GBD Results tool export in data/raw/GBD data)."""
    base = base or countries()
    iso = {r["location_id"]: r["iso3"] for r in _read(P.DENOM_GBD)}
    out, seen = defaultdict(lambda: defaultdict(float)), set()
    for path in sorted(glob.glob(str(P.GBD_RAW_DIR / "IHME-GBD_2023_DATA-*.csv"))):
        for r in _read(path):
            if (r["measure_id"], r["metric_name"], r["age_name"], r["sex_name"]) != ("2", "Number", "All ages", "Both"):
                continue
            if int(r["year"]) != year:
                continue
            key = (r["location_id"], r["cause_name"])
            if key in seen:
                continue
            seen.add(key)
            c = iso.get(r["location_id"])
            if c in base:
                out[c][r["cause_name"]] += float(r["val"])
    return out


def research_vs_burden_by_cause(base=None, pr=None, w=None, burden=None):
    """Manuscript Figure 5: per side ('hic' / 'lmic'), research share (fractional publication-country counts across
    level-2 causes) and burden share by level-2 cause, both over the base countries grouped by current income."""
    base = base or countries()
    pr = pr if pr is not None else pairs(base)
    w = w if w is not None else l2_weights()
    burden = burden if burden is not None else burden_l2(base)
    out = {}
    for side in ("hic", "lmic"):
        isos = {c for c, v in base.items() if (v["income"] == HIC) == (side == "hic")}
        res, n = Counter(), 0
        for rid, c in pr:
            if c in isos and rid in w:
                n += 1
                for cause, x in w[rid].items():
                    res[cause] += x
        bur = Counter()
        for c in isos:
            for cause, v in burden.get(c, {}).items():
                bur[cause] += v
        causes = sorted(set(res) | {k for k in bur if k in l2_level1()})
        tr, tb = sum(res.values()), sum(bur[k] for k in causes)
        out[side] = {"n_pairs": n, "causes": causes,
                     "rs": {k: res[k] / tr for k in causes}, "bs": {k: bur[k] / tb for k in causes},
                     "ratio": {k: (res[k] / tr) / (bur[k] / tb) if bur[k] else None for k in causes}}
    return out


def income_group_rates(base=None, pr=None):
    """Manuscript Table 1 / Figure 3 country-level columns: per current income group, publication-country counts,
    population, DALYs, counts per 10 million people and the research-to-burden ratio."""
    base = base or countries()
    pr = pr if pr is not None else pairs(base)
    cnt = Counter(base[c]["income"] for _, c in pr)
    pop, dal = Counter(), Counter()
    for v in base.values():
        pop[v["income"]] += v["pop"]
        dal[v["income"]] += v["dalys"]
    tc, td = sum(cnt.values()), sum(dal.values())
    return {g: {"pairs": cnt[g], "pop": pop[g], "dalys": dal[g], "per_10m": cnt[g] / pop[g] * 1e7,
                "ratio": (cnt[g] / tc) / (dal[g] / td)} for g in GROUPS}


def main():
    base = countries()
    pr = pairs(base)
    print(f"countries {len(base)} (paper 154); publication-country counts {len(pr):,} (paper 41,569)")
    for g, v in income_group_rates(base, pr).items():
        print(f"  {g:22s} per 10m {v['per_10m']:6.1f}  ratio {v['ratio']:.2f}")
    print("  paper: per 10m 11 / 8.6 / 25.1 / 219; ratio 0.17 / 0.16 / 0.56 / 4.32")
    rb = research_vs_burden_by_cause(base, pr)
    print(f"Figure 5 pairs: high income {rb['hic']['n_pairs']:,} (paper 24,525), LMIC {rb['lmic']['n_pairs']:,} (paper 9,415)")
    for cause in ("Transport injuries", "Self-harm and interpersonal violence", "Mental disorders",
                  "Cardiovascular diseases", "Neurological disorders", "Musculoskeletal disorders",
                  "Maternal and neonatal disorders", "Skin and subcutaneous diseases", "Enteric infections",
                  "HIV/AIDS and sexually transmitted infections"):
        h, l = rb["hic"]["ratio"].get(cause), rb["lmic"]["ratio"].get(cause)
        print(f"  {cause:45s} HIC {h:.2f}  LMIC {l:.2f}")
    print("  paper: transport 0.33/0.11, self-harm 0.14/0.07, mental 0.74/0.31, CVD 0.70/0.45, neuro 0.60/0.43, "
          "MSK 0.65/0.43; LMIC maternal 0.57, skin 0.57, enteric 0.76, HIV 4.04")


if __name__ == "__main__":
    main()
