"""Top three diseases by WHO region for the at-a-glance infographic, on GBD 2023 causes (HEE dataset v3).

Replaces build_region_disease_themes_who_ee(_v2).py, which named diseases from research topics through a hand-made
topic -> disease list (owner decision, 30 Nov 2026; methods/data_update_v3_plan.md). The manuscript describes the
disease mix by region with GBD causes only (Results: "in the African Region ... HIV alone for 27%"), and the card's
disease-focus row already uses GBD causes, so this row now does too:

  * base: the region's economic evaluations (reviews that report no evaluation of their own left out, as on the
    rest of the card) with at least one GBD level-3 cause (data/gbd_by_record.csv, gbd_l3);
  * region: a publication counts in every WHO region among the countries it names (map country list, as the card's
    n; the manuscript's rule "once for each country ... in the description by WHO region");
  * share = publications with the cause / disease-coded publications in the region (broader GBD groups such as
    "Cardiovascular diseases", used when no specific cause is named, stay in the base but are not ranked); a publication with several
    causes counts once for each (shares of a region can sum to more than 100%). African Region HIV/AIDS = 27%,
    as in the manuscript.

Writes scripts/region_disease_themes_who_ee.json in the same format the infographic reads (build_glance_regions_who_v5.py):
`n` = the region's economic evaluations (checked against the card), plus `n_coded`.

    python scripts/build_region_disease_gbd_v3.py
"""
import csv
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hee_paths_v3 as P  # noqa: E402

ROOT = str(P.ROOT)
OUT = os.path.join(ROOT, "scripts", "region_disease_themes_who_ee.json")
TOP_N = 3
CATEGORY = {"Communicable, maternal, neonatal, and nutritional diseases": "Communicable",
            "Non-communicable diseases": "Non-communicable", "Injuries": "Injuries"}
# Short card labels for long GBD 2023 level-3 cause names; any other cause keeps its GBD name.
SHORT = {"Tracheal, bronchus, and lung cancer": "Lung cancer", "Diabetes mellitus": "Diabetes",
         "Cirrhosis and other chronic liver diseases": "Chronic liver disease",
         "Ischemic heart disease": "Ischaemic heart disease", "Lower respiratory infections": "Lower resp. infections",
         "Chronic obstructive pulmonary disease": "COPD", "Colon and rectum cancer": "Colorectal cancer",
         "Alzheimer's disease and other dementias": "Dementia", "Depressive disorders": "Depression",
         "Chronic kidney disease": "Chronic kidney disease", "Diarrheal diseases": "Diarrhoeal diseases",
         "Maternal disorders": "Maternal disorders", "Neonatal disorders": "Neonatal disorders"}


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    csv.field_size_limit(10 ** 9)
    with open(os.path.join(ROOT, "docs", "data", "countries.json"), encoding="utf-8") as f:
        map_isos = {c["iso3"] for c in json.load(f)}
    region_of = {r["iso3"]: r["who_region_code"] for r in read_csv(os.path.join(ROOT, "scripts", "who_regions.csv"))}
    master = read_csv(P.MASTER_SITE)
    ees = {r["record_id"] for r in master
           if r["review_type"] == "Not identified as a review" or r["review_has_original_evaluation"] == "Yes"}
    l1_of = {h["l3_name"]: h["l1_name"] for h in read_csv(P.GBD_CAUSE_HIERARCHY)}
    causes = {r["record_id"]: {c.strip() for c in r["gbd_l3"].split(";") if c.strip()}
              for r in read_csv(P.GBD_BY_RECORD) if r["gbd_l3"].strip()}
    regions_of = defaultdict(set)
    for r in read_csv(P.GEO_LONG_SITE):
        if r["record_id"] in ees and r["iso3"] in map_isos and r["is_special"].upper() != "TRUE":
            regions_of[r["record_id"]].add(region_of[r["iso3"]])

    n, n_coded, by_cause = Counter(), Counter(), defaultdict(Counter)
    for rid, regs in regions_of.items():
        cs = causes.get(rid, set())
        for reg in regs:
            n[reg] += 1
            if cs:
                n_coded[reg] += 1
                for c in cs:
                    # Broader GBD groups (e.g. "Cardiovascular diseases", cause not specified) stay in the
                    # disease-coded base but are not ranked: only level-3 causes in the hierarchy are.
                    if c in l1_of:
                        by_cause[reg][c] += 1
    broad = Counter(c for cs in causes.values() for c in cs if c not in l1_of)
    print(f"not ranked (broader GBD groups in gbd_l3): {sum(broad.values()):,} codes, e.g. "
          + ", ".join(f"{c} {k:,}" for c, k in broad.most_common(3)))
    out = {"source": "HEE dataset v3 share (30 Nov 2026): gbd_by_record.csv (GBD 2023 level-3 causes) + hee_geo_long.csv",
           "n_included": len(ees), "unit": "economic evaluations with a GBD cause (reviews with no evaluation of their own left out)",
           "regions": {}}
    for reg in sorted(n):
        top = sorted(by_cause[reg].items(), key=lambda kv: (-kv[1], kv[0]))[:TOP_N]
        out["regions"][reg] = {
            "n": n[reg], "n_coded": n_coded[reg],
            "top": [{"disease": SHORT.get(c, c), "gbd_cause": c, "category": CATEGORY[l1_of[c]], "n": k,
                     "share": k / n_coded[reg]} for c, k in top]}
        print(f"{reg} n={n[reg]:,} coded={n_coded[reg]:,}: "
              + "; ".join(f"{SHORT.get(c, c)} {100 * k / n_coded[reg]:.0f}%" for c, k in top))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
