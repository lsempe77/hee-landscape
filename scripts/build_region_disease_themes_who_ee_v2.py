"""Top disease themes by WHO region, for the at-a-glance infographic (economic evaluations only).

v2 (30 Nov 2026, HEE dataset v3; phase 3 of methods/data_update_v3_plan.md): reads the v3 share via
scripts/hee_paths_v3.py and the v3 topic map scripts/topic_disease_map_v3.csv (105 new clusters; DRAFT,
owner to confirm). Otherwise unchanged.

Copy of build_region_disease_themes_who.py (kept) that counts only full economic
evaluations (studies with an evaluation type in docs/data/studies.json, including reviews that report their own evaluation,
the same definition build_glance_regions_who_v4.py uses), so the region cards can
show economic evaluations only. Writes scripts/region_disease_themes_who_ee.json.

WHO-region version of build_region_disease_themes.py (World Bank regions,
kept as the archive). Regions come from scripts/who_regions.csv, written by
build_who_regions.py.

Reads the internal team export in data/raw (not in the repository) plus
scripts/topic_disease_map.csv, which maps the topic model's research themes
to plain disease names (themes about a procedure or setting rather than a
disease are left out). Writes aggregate shares only, to
scripts/region_disease_themes_who.json, which build_glance_regions_who.py reads.

A study counts for a region if it names at least one of the region's countries
(the countries in the map's country data). The share is the region's included
studies whose research theme maps to the disease; each study has at most one
theme, so a disease's share is a plain proportion of the region's studies.

Usage:
    python scripts/build_region_disease_themes_who.py [--raw data/raw]
"""
import argparse
import csv
import json
import os
from collections import Counter, defaultdict

import sys as _sys  # v3 rebuild
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import hee_paths_v3 as P  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "scripts", "region_disease_themes_who_ee.json")
TOP_N = 3


def read_csv(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", default=os.path.join(ROOT, "data", "raw"), help="folder with the team export")
    args = ap.parse_args()
    csv.field_size_limit(10 ** 9)

    with open(os.path.join(ROOT, "docs", "data", "countries.json"), encoding="utf-8") as f:
        map_isos = {c["iso3"] for c in json.load(f)}
    region_of = {r["iso3"]: r["who_region_code"] for r in read_csv(os.path.join(ROOT, "scripts", "who_regions.csv"))}
    themes = {r["cluster"]: r for r in read_csv(os.path.join(ROOT, "scripts", "topic_disease_map_v3.csv"))}

    master = read_csv(str(P.MASTER_SITE))
    included = {r["record_id"] for r in master if r["is_eligible"] == "TRUE"}
    # Keep full economic evaluations only (drop reviews), as on the glance page.
    with open(os.path.join(ROOT, "docs", "data", "studies.json"), encoding="utf-8") as f:
        st = json.load(f)
    with open(os.path.join(ROOT, "docs", "data", "dict.json"), encoding="utf-8") as f:
        no_type = json.load(f)["levels"]["econ_eval_type"].index("Review (no evaluation type)")
    # Any study with an evaluation type, incl. reviews that report their own evaluation (as on the glance page).
    ees = {str(rid) for rid, et in zip(st["record_id"], st["econ_eval_type"]) if et != no_type}
    included &= ees
    cluster_of = {r["record_id"]: r["cluster"] for r in read_csv(str(P.TOPIC_MAP))}

    regions_of_study = defaultdict(set)
    for r in read_csv(str(P.GEO_LONG_SITE)):
        if r["record_id"] in included and r["iso3"] in map_isos:
            regions_of_study[r["record_id"]].add(region_of[r["iso3"]])

    n = Counter()
    by_disease = defaultdict(Counter)
    for rid, regs in regions_of_study.items():
        theme = themes.get(cluster_of.get(rid, ""))
        for reg in regs:
            n[reg] += 1
            if theme:
                by_disease[reg][theme["disease"]] += 1

    category = {t["disease"]: t["category"] for t in themes.values()}
    out = {"source": "HEE dataset v3 share (30 Nov 2026): topic_map.csv + hee_geo_long.csv; topic_disease_map_v3.csv",
           "n_included": len(included), "unit": "full economic evaluations (reviews left out)", "regions": {}}
    for reg in sorted(n):
        top = by_disease[reg].most_common(TOP_N)
        out["regions"][reg] = {
            "n": n[reg],
            "top": [{"disease": d, "category": category[d], "n": k, "share": k / n[reg]} for d, k in top],
        }
        print(f"{reg} n={n[reg]:,}: " + "; ".join(f"{d} {100 * k / n[reg]:.1f}%" for d, k in top))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
