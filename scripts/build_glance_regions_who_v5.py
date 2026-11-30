"""Build the "(Un)equal weight" at-a-glance infographic for the HEE evidence map.

Version 5 (30 Nov 2026, HEE dataset v3; phase 3 of methods/data_update_v3_plan.md): version 4 with the
v3 inputs (scripts/hee_paths_v3.py: outcomes, geo long site copy) and the top three diseases on GBD causes
from build_region_disease_gbd_v3.py (owner decision, 30 Nov 2026; was topic-based). Same design; writes the same file
docs/figures/fig_glance_regions_who_v4.html so the site needs no change.

Version 4: version 3 (build_glance_regions_who_v3.py, kept) revised after
reviewer comments: new title ("Health Economic Evaluations") and panel A title;
the overview stats sit under the title, without the reviews share; the
economic-evaluation stats sit under the regional profile; and the map and the
region cards count full economic evaluations only (reviews that report no evaluation of their own left out), with
top diseases from scripts/region_disease_themes_who_ee.json. Writes
docs/figures/fig_glance_regions_who_v4.html.

Version 3: version 2 (build_glance_regions_who_v2.py, kept) with the disease
focus row on the GBD 2023 disease coding of the team share v2.1
(docs/data/disease_gbd.json, from build_disease_gbd_data.py): each study's
GBD level-1 groups, in place of the 14 MeSH-based groups mapped to level 1.

Version 2 of build_glance_regions_who.py, revised to match the design
mockup: two stat rows ("Study stats" and "Health economic evaluations: study
composition") and a "Utility measure as an outcome" row on the region cards.
A utility measure is a QALY or a DALY, and those shares count economic
evaluations only (not reviews).

Reads the web build in docs/data, scripts/who_regions.csv (WHO regions,
UN M49 fallback; from build_who_regions.py) and the outcomes in the team
export (data/raw/hee_outcomes_long.csv, for DALYs), and writes one
self-contained interactive page, docs/figures/fig_glance_regions_who_v3.html.
The site still embeds the version 1 page until it is switched over.

Values the web data cannot supply are shown as "xx"; every "xx" (and every
figure that needs a caveat) carries a "?" button explaining why.

Usage:
    python scripts/build_glance_regions_who_v3.py [--start 2010] [--end 2026]
"""
import argparse
import csv
import datetime
import html
import json
import math
import os
from collections import defaultdict

import sys as _sys  # v3 rebuild
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import hee_paths_v3 as P  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "docs", "data")
OUT = os.path.join(ROOT, "docs", "figures", "fig_glance_regions_who_v4.html")
REGIONS_CSV = os.path.join(ROOT, "scripts", "who_regions.csv")
# One row per study outcome, with a harmonised outcome family (team export).
OUTCOMES_CSV = str(P.OUTCOMES_LONG)
UTILITY_FAMILIES = {"QALYs", "DALYs"}
# Every country each study names (team export), and the 204 countries and
# territories with GBD 2023 burden data: the base for the country count and
# trend lines, which the map's 155-country list would make circular (it holds
# almost only countries that already have a study).
GEO_LONG_CSV = str(P.GEO_LONG_SITE)
GBD_CSV = str(P.DENOM_GBD)
# Top disease themes by region, from scripts/build_region_disease_themes_who.py
# (needs the internal team export). All publication years only.
# The _ee file comes from build_region_disease_themes_who_ee.py: economic evaluations only.
THEMES_JSON = os.path.join(ROOT, "scripts", "region_disease_themes_who_ee.json")

REGION_ORDER = ["AFR", "AMR", "SEAR", "EUR", "EMR", "WPR"]
# Approximate label positions (lon, lat) for the black region tags on the map.
REGION_TAG_POS = {
    "AMR": (-90, 30), "EUR": (62, 56), "EMR": (45, 24), "AFR": (20, -6),
    "SEAR": (80, 20), "WPR": (110, 32),
}
# Shape-only additions for the card silhouettes: WHO members missing from the
# map's country data, so the outlines have no holes. Not counted.
SILHOUETTE_EXTRA = {
    "AFR": ["CPV", "COM", "STP", "SYC"],
    "AMR": ["CUB", "GUY", "SUR", "BLZ", "BHS", "PRI"],
    "SEAR": ["BTN", "MDV"],
    "EUR": ["KAZ", "ISL", "LUX", "MNE", "ISR", "MLT"],
    "EMR": ["PSE"],
    "WPR": ["FJI", "BRN", "SLB", "VUT"],
}
# Fixed (lon, lat) windows for the silhouettes; fitting to the countries
# misbehaves where Russia and the Pacific cross the 180° meridian.
SILHOUETTE_VIEW = {
    "AFR": ((-26, 58), (-35, 38)), "AMR": ((-170, -34), (-56, 72)), "SEAR": ((66, 132), (-10, 43)),
    "EUR": ((-25, 180), (29, 78)), "EMR": ((-18, 76), (-2, 40)), "WPR": ((70, 180), (-48, 55)),
}
# GBD level 1 (disease_gbd.json "l1") -> card category.
DISEASE_CATEGORY = {
    "Communicable, maternal, neonatal & nutritional": "Communicable",
    "Non-communicable": "Non-communicable", "Injuries": "Injuries",
}
CATEGORIES = ["Communicable", "Non-communicable", "Injuries"]
CAT_COLOURS = {"Communicable": "#3f8f80", "Non-communicable": "#8a63a8", "Injuries": "#d8a03c"}
# Diverging map ramp, read like a heat map: low (blue) -> median (sand) -> high (red).
MAP_COLOURS = [[0, "#4b64b4"], [0.25, "#8d9fd3"], [0.5, "#efe4d6"], [0.75, "#e58c6c"], [1, "#c2412d"]]
PLOTLY_SRC = "https://cdn.jsdelivr.net/npm/plotly.js-dist-min@2.35.2/plotly.min.js"
PLOTLY_SRI = "sha384-cCVCZkAjYNxaYKbM8lsArLznDF/SvMFr1jcZrvOpSTCa0W40ZAdLzHCEulnUa5i7"

# Explanations behind the "?" buttons.
NOTES = {
    "full_ee": "Share of studies that are full economic evaluations: they compare both the costs and consequences of "
               "two or more alternative methods of delivering health care (i.e. cost-utility, cost-effectiveness, "
               "cost-consequence or cost-benefit analyses). This includes {n_rev_eval} reviews that also report a full evaluation of the authors' own. The rest are reviews (systematic or otherwise) that contain "
               "evidence on cost-effectiveness or value for money.",
    "period": "2026 is a partial year: the literature searches ran until August 2026. "
              "Studies published later in 2026 are not included.",
    "countries": "All countries and territories named by at least one eligible study in the period, "
                 "including places without a matching national Global Burden of Disease 2023 row. "
                 "Panel A counts full economic evaluations without requiring burden data.",
    "open_access": "Share of studies with a known open-access status that are open access, meaning they are free to read "
                   "(from OpenAlex, matched by DOI). {n_oa_unknown} studies whose status could not be found are left out of the base.",
    "funder": "Share of studies whose publication metadata (Crossref) names at least one funder. "
              "Studies without one may still acknowledge funding in the full text, which this map did not screen, "
              "so this is a lower bound on the share that were funded.",
    "ee_rate": "Number of economic evaluations naming at least one country, divided by the combined disease burden of all "
               "countries on the map, including those with no evaluation. The disease burden is measured in disability-adjusted "
               "life years (DALYs) as reported by IHME's 2023 Global Burden of Disease study. Reviews that report no evaluation of their own, and evaluations naming only "
               "places without burden data (such as Hong Kong), are left out. Evaluations published over the whole period are "
               "divided by one year's burden. {n_ee_nocountry} economic evaluations ({pct_ee_nocountry}) did not specify a country. "
               "If these are included, the number of economic evaluations per 100,000 DALYs rises to {ee_rate_incl}.",
    "utility": "Share of economic evaluations that report a utility measure as an outcome: quality-adjusted life years "
               "(QALYs) or disability-adjusted life years (DALYs). Reviews that report no evaluation of their own are left out.",
    "model": "Share of economic evaluations that contain at least some modelled analysis (e.g. using decision trees, "
             "Markov/state-transition models or dynamic transmission models) rather than basing the analysis solely on trial "
             "or real-world data. Reviews that report no evaluation of their own, and evaluations whose approach is unclear, are left out of the base.",
    "intensity": "Economic evaluations naming at least one country in the region, divided by the region's disease burden: the healthy years of life lost to illness and early death (DALYs, Global Burden of Disease 2023), per 100,000 DALYs. "
                 "Reviews that report no evaluation of their own, and evaluations naming only places without burden data (such as Hong Kong), are left out of this rate. "
                 "Evaluations published over the whole period are divided by one year's burden. "
                 "This regional rate scale is separate from Panel A's study-count scale.",
    "disease": "Share of the region's disease-coded economic evaluations (reviews that report no evaluation of their own left out), split into the Global Burden of Disease (GBD 2023) top-level groups: "
               "communicable, maternal, neonatal and nutritional conditions; non-communicable diseases; and injuries. "
               "Each study's diseases were coded to GBD causes from its title and abstract (the condition the evaluated intervention targets). "
               "An evaluation in several of these groups is split equally between them. About nine in ten studies name a disease.",
    "top_diseases": "The three GBD 2023 causes most often evaluated in the region, coded from each study's title and "
                    "abstract (the condition the evaluated intervention targets), as in the disease focus row above. "
                    "The percentage is the share of the region's disease-coded economic evaluations about that cause "
                    "(reviews that report no evaluation of their own left out). An evaluation about several causes counts "
                    "once for each, and a multi-country evaluation counts in every region it names. The dot colour shows "
                    "communicable, non-communicable or injury.",
    "utility_region": "Share of the region's economic evaluations that report a utility measure (a QALY or a DALY) as an outcome. "
                      "Reviews that report no evaluation of their own are left out. The red line is the global average.",
    "global_avg": "The global average is the share of all economic evaluations naming at least one country, in any region, "
                  "that report a QALY or a DALY. Each evaluation counts once, so larger regions weigh more; it is not a "
                  "simple average of the six regional figures. Evaluations naming no country are left out, as they "
                  "belong to no region; they report a utility measure less often, which is why the overall share in "
                  "the study composition row above is lower.",
    "trend": "Cumulative share of the region's countries and territories (all {n_gbd} with Global Burden of Disease 2023 data, "
             "assigned to WHO regions) named by at least one economic evaluation, or by two or more, by each year (reviews that report no evaluation of their own left out). The grey line is the same for all regions combined. "
             "The final, partial year of data is left out.",
}


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def fmt_int(n):
    return f"{n:,}"


def pct(x):
    return f"{round(100 * x)}%"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--start", type=int, default=None, help="first publication year (default: first in data)")
    ap.add_argument("--end", type=int, default=None, help="last publication year (default: last in data)")
    args = ap.parse_args()

    dic = load("dict.json"); lv = dic["levels"]; meta = dic["meta"]
    st = load("studies.json"); geo = load("geo.json"); dis = load("disease_gbd.json")
    countries = load("countries.json")
    first_year, last_year = meta["years"]
    start = args.start or first_year
    end = args.end or last_year
    full_range = (start, end) == (first_year, last_year)

    with open(REGIONS_CSV, encoding="utf-8") as f:
        wb = {r["iso3"]: r for r in csv.DictReader(f)}
    region_name = {r["who_region_code"]: r["who_region"] for r in wb.values()}
    iso_of = lv["iso3"]
    cinfo = {c["iso3"]: c for c in countries}
    missing = [c["iso3"] for c in countries if c["iso3"] not in wb]
    if missing:
        raise SystemExit("No WHO region for: " + ", ".join(missing))

    years = st["year"]
    in_range = [start <= y <= end for y in years]
    studies = [s for s in range(len(years)) if in_range[s]]
    n_studies = len(studies)

    # Study -> countries, restricted to the year range.
    s_isos = defaultdict(set)
    for s, c in zip(geo["s"], geo["c"]):
        if in_range[s]:
            s_isos[s].add(iso_of[c])
    s_groups = defaultdict(set)
    for s, g in zip(dis["s"], dis["g"]):
        if in_range[s]:
            s_groups[s].add(DISEASE_CATEGORY[dis["l1"][g]])

    def share(col, label, pool, base_labels=None):
        code = lv[col].index(label)
        if base_labels:
            base_codes = {lv[col].index(b) for b in base_labels}
            pool = [s for s in pool if st[col][s] in base_codes]
        return (sum(1 for s in pool if st[col][s] == code) / len(pool)) if pool else None

    # Economic evaluations (EEs): every study that is not a review.
    # A full economic evaluation is any study with an evaluation type, as elsewhere on the site:
    # reviews that also report their own evaluation keep its type and count (n_rev_eval of them).
    no_type = lv["econ_eval_type"].index("Review (no evaluation type)")
    is_ee = [c != no_type for c in st["econ_eval_type"]]
    not_review = lv["review_label"].index("Not a review")
    n_rev_eval = sum(1 for s in range(len(years)) if in_range[s] and is_ee[s] and st["review_label"][s] != not_review)
    NOTES["full_ee"] = NOTES["full_ee"].format(n_rev_eval=fmt_int(n_rev_eval))
    ees = [s for s in studies if is_ee[s]]
    ee_share = len(ees) / n_studies
    review_share = 1 - ee_share

    # Utility measure as an outcome: QALYs (study flag) or DALYs (outcome family).
    if not os.path.exists(OUTCOMES_CSV):
        raise SystemExit(f"Needs the team export's outcomes file: {OUTCOMES_CSV}")
    index_of = {str(r): i for i, r in enumerate(st["record_id"])}
    has_utility = [False] * len(years)
    with open(OUTCOMES_CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            i = index_of.get(r["record_id"])
            if i is not None and r["family"] in UTILITY_FAMILIES:
                has_utility[i] = True
    uses_qaly = lv["qaly_label"].index("Uses QALY")
    for i, c in enumerate(st["qaly_label"]):
        has_utility[i] = has_utility[i] or c == uses_qaly

    def utility_share(pool):
        pool = [s for s in pool if is_ee[s]]
        return sum(1 for s in pool if has_utility[s]) / len(pool) if pool else None

    utility_all = utility_share(studies)
    # Base: EEs with a clear model/measured label, as on the site's Overview.
    model_all = share("model_label", "Model-based", ees, ["Model-based", "Measured"])
    oa_known = share("oa_label", "Open access", studies, ["Open access", "Not open"])
    funded = set(load("funders.json")["any"])
    funder_share = sum(1 for s in studies if s in funded) / n_studies
    linked = [s for s in studies if s_isos[s]]
    # Rates count only studies naming a country with burden data (not, e.g., Hong Kong alone).
    burden_isos = {c["iso3"] for c in countries if c["dalys"]}
    # EEs per 100,000 DALYs across all countries on the map.
    ee_linked = [s for s in linked if is_ee[s] and s_isos[s] & burden_isos]
    total_dalys = sum(c["dalys"] or 0 for c in countries)
    ee_rate = 1e5 * len(ee_linked) / total_dalys
    # For the "?" notes: evaluations stating no country, and studies without an open-access status.
    no_country = lv["geo_scope"].index("No country stated")
    ee_nocountry = [s for s in ees if st["geo_scope"][s] == no_country]
    ee_rate_incl = 1e5 * (len(ee_linked) + len(ee_nocountry)) / total_dalys
    oa_unknown = lv["oa_label"].index("Unknown")
    n_oa_unknown = sum(1 for s in studies if st["oa_label"][s] == oa_unknown)
    NOTES["open_access"] = NOTES["open_access"].format(n_oa_unknown=fmt_int(n_oa_unknown))
    NOTES["ee_rate"] = NOTES["ee_rate"].format(n_ee_nocountry=fmt_int(len(ee_nocountry)),
                                               pct_ee_nocountry=pct(len(ee_nocountry) / len(ees)),
                                               ee_rate_incl=f"{ee_rate_incl:.1f}")
    # Red line on the region cards: the same pool as the regions (EEs naming a country).
    utility_linked = utility_share(linked)

    # ---- Map: economic evaluations per 100k DALYs per country (reviews that report no evaluation of their own left out) ----
    per_country = defaultdict(int)
    for s in linked:
        if not is_ee[s]:
            continue
        for i in s_isos[s]:
            per_country[i] += 1
    map_rows = []
    for c in countries:
        if not c["dalys"]:
            continue
        n = per_country.get(c["iso3"], 0)
        map_rows.append({"iso3": c["iso3"], "country": c["country"], "n": n,
                         "rate": 1e5 * n / c["dalys"] if n else 0})
    rated = sorted(r["rate"] for r in map_rows if r["rate"] > 0)
    median = rated[len(rated) // 2]
    logs = [math.log10(r) for r in rated]
    half = max(abs(math.log10(median) - logs[int(0.05 * len(logs))]),
               abs(logs[int(0.95 * len(logs)) - 1] - math.log10(median)))
    zmin, zmax = math.log10(median) - half, math.log10(median) + half

    def scale_pos(rate):
        if not rate:
            return 0.0
        return min(1.0, max(0.0, (math.log10(rate) - zmin) / (zmax - zmin)))

    # ---- Full geography: all GBD countries, for the country count and trends ----
    for path in (GEO_LONG_CSV, GBD_CSV):
        if not os.path.exists(path):
            raise SystemExit(f"Needs the team export file: {path}")
    with open(GBD_CSV, encoding="utf-8") as f:
        gbd_isos = {r["iso3"] for r in csv.DictReader(f)}
    missing = sorted(gbd_isos - set(wb))
    if missing:
        raise SystemExit("No WHO region for: " + ", ".join(missing))
    n_gbd = len(gbd_isos)
    for k in ("countries", "trend"):
        NOTES[k] = NOTES[k].format(n_gbd=n_gbd)
    named_isos = set()  # Full study geography, before matching to burden data.
    full_ee_counts = defaultdict(int)
    with open(GEO_LONG_CSV, encoding="utf-8") as f:
        country_names = {r["iso3"]: r["place"] for r in csv.DictReader(f) if r["iso3"] not in ("", "NA")}
    pairs_by_year = defaultdict(lambda: defaultdict(int))  # iso3 -> year -> new studies
    ee_pairs_by_year = defaultdict(lambda: defaultdict(int))  # the same, economic evaluations only
    with open(GEO_LONG_CSV, encoding="utf-8") as f:
        for r in {(r["record_id"], r["iso3"]) for r in csv.DictReader(f)
                  if r["is_special"] == "FALSE" and r["iso3"] not in ("", "NA")}:
            s = index_of.get(r[0])
            if s is not None and in_range[s]:
                named_isos.add(r[1])
                if is_ee[s]:
                    full_ee_counts[r[1]] += 1
                if r[1] not in gbd_isos:
                    continue
                pairs_by_year[r[1]][years[s]] += 1
                if is_ee[s]:
                    ee_pairs_by_year[r[1]][years[s]] += 1
    n_named = len(named_isos)
    n_named_gbd = len(named_isos & gbd_isos)
    unmatched_names = {"HKG": "Hong Kong", "CYM": "Cayman Islands", "GUF": "French Guiana", "GLP": "Guadeloupe"}
    unmatched = ", ".join(unmatched_names.get(i, i) for i in sorted(named_isos - gbd_isos))
    burden_coverage_note = (
        f"The evidence base covers {n_named} countries and territories. Of these, {n_named_gbd} have matching "
        f"national GBD 2023 disease-burden data; {unmatched} have no separate row in this export, "
        "so burden comparisons exclude them. "
        f"Panel B's regional rates use the {len(map_rows)} countries in the regional country-data file "
        "with available burden data, including countries with no evaluation. Panel A uses full study geography and does not require burden data."
    )
    rate_rows = map_rows
    map_rows = [{"iso3": i, "country": country_names.get(i, i), "n": full_ee_counts[i]} for i in sorted(named_isos)]
    count_zmin = 0.0
    count_zmax = math.log10(max(r["n"] for r in map_rows))
    count_colours = [[0, "#cde2fb"], [0.5, "#2a78d6"], [1, "#0d366b"]]

    # ---- Regions ----
    reg_countries = defaultdict(list)  # map countries, for the card silhouettes
    for c in countries:
        reg_countries[wb[c["iso3"]]["who_region_code"]].append(c["iso3"])
    reg_gbd = defaultdict(list)
    for i in sorted(gbd_isos):
        reg_gbd[wb[i]["who_region_code"]].append(i)
    trend_end = min(end, last_year - 1)  # final data year is partial
    trend_years = list(range(start, trend_end + 1))

    def coverage(isos, min_n):
        out = []
        for y in trend_years:
            k = sum(1 for i in isos if sum(v for yy, v in ee_pairs_by_year[i].items() if yy <= y) >= min_n)
            out.append(100 * k / len(isos))
        return out

    trend_all = coverage(sorted(gbd_isos), 1)
    regions = []
    for code in REGION_ORDER:
        isos = set(reg_countries[code])
        rs = [s for s in linked if is_ee[s] and s_isos[s] & isos]
        rate_isos = isos & burden_isos
        dalys = sum(cinfo[i]["dalys"] for i in rate_isos)
        rate = 1e5 * sum(1 for s in rs if s_isos[s] & rate_isos) / dalys if dalys else None
        cat = defaultdict(float)
        coded = [s for s in rs if s_groups[s]]
        for s in coded:
            cats = s_groups[s]
            for c in cats:
                cat[c] += 1 / len(cats)
        dshare = {c: (cat[c] / len(coded) if coded else None) for c in CATEGORIES}
        regions.append({
            "code": code, "name": region_name[code], "n": len(rs), "rate": rate,
            "pos": scale_pos(rate), "disease": dshare, "n_coded": len(coded),
            "utility": utility_share(rs),
            "trend1": coverage(reg_gbd[code], 1), "trend2": coverage(reg_gbd[code], 2),
        })

    themes = {}
    if full_range and os.path.exists(THEMES_JSON):
        with open(THEMES_JSON, encoding="utf-8") as f:
            themes = json.load(f)["regions"]
        for r in regions:
            t = themes.get(r["code"])
            if t and t["n"] != r["n"]:
                raise SystemExit(f"{THEMES_JSON}: {r['code']} n={t['n']} but the web data gives n={r['n']}; re-run build_region_disease_themes_who.py")
    top_max = max((d["share"] for t in themes.values() for d in t["top"]), default=0)

    page = render(locals())
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    print(f"wrote {OUT}: {n_studies:,} studies {start}-{end}")
    for r in regions:
        print(f"  {r['code']} n={r['n']:,} rate={r['rate']:.2f} utility={r['utility']:.0%} "
              + " ".join(f"{c[:4]}={v:.0%}" for c, v in r["disease"].items() if v is not None))


def help_btn(key):
    return (f'<button class="q" type="button" aria-label="What does this mean?" '
            f'data-note="{html.escape(NOTES[key], quote=True)}">?</button>')


def waffle(dshare):
    if dshare["Communicable"] is None:
        return '<div class="waffle-empty">xx</div>'
    raw = {c: 100 * dshare[c] for c in CATEGORIES}
    counts = {c: int(raw[c]) for c in CATEGORIES}
    for c in sorted(CATEGORIES, key=lambda c: raw[c] - counts[c], reverse=True)[:100 - sum(counts.values())]:
        counts[c] += 1
    dots = "".join(f'<i style="background:{CAT_COLOURS[c]}"></i>' for c in CATEGORIES for _ in range(counts[c]))
    labels = "".join(f'<span style="color:{CAT_COLOURS[c]}">{counts[c]}%</span>' for c in CATEGORIES)
    return f'<div class="waffle">{dots}</div><div class="waffle-labels">{labels}</div>'


def sparkline(years, r1, r2, rall):
    w, h, pad = 150, 74, 4
    def path(vals):
        n = len(vals)
        pts = [(pad + (w - 2 * pad) * i / max(1, n - 1), h - pad - (h - 2 * pad) * v / 100) for i, v in enumerate(vals)]
        return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts), pts[-1]
    pa, _ = path(rall)
    p1, e1 = path(r1)
    p2, e2 = path(r2)
    return (f'<svg class="spark" viewBox="0 0 {w + 34} {h + 14}" role="img" aria-label="Coverage trend">'
            f'<line x1="{pad}" x2="{w - pad}" y1="{h - pad}" y2="{h - pad}" stroke="#d9d3c7"/>'
            f'<line x1="{pad}" x2="{w - pad}" y1="{pad}" y2="{pad}" stroke="#ece6da"/>'
            f'<path d="{pa}" fill="none" stroke="#b3ada3" stroke-width="2"/>'
            f'<path d="{p2}" fill="none" stroke="#1d1d1d" stroke-width="1.6" stroke-dasharray="4 3"/>'
            f'<path d="{p1}" fill="none" stroke="#1d1d1d" stroke-width="1.8"/>'
            f'<text x="{e1[0] + 4:.1f}" y="{e1[1] + 3:.1f}">{round(r1[-1])}%</text>'
            f'<text x="{e2[0] + 4:.1f}" y="{e2[1] + 9:.1f}">{round(r2[-1])}%</text>'
            f'<text x="{pad}" y="{h + 12}">{years[0]}</text>'
            f'<text x="{w - pad}" y="{h + 12}" text-anchor="end">{years[-1]}</text></svg>')


def render(v):
    start, end, regions = v["start"], v["end"], v["regions"]
    period = f"{start}–{end}"
    partial = end == v["last_year"]  # the final data year is partial
    study_kpis = [
        (fmt_int(v["n_studies"]), f"studies, {period}", "period" if partial else None),
        (pct(v["ee_share"]), "are full economic evaluations (EE). The rest are reviews that contain value-for-money evidence.", "full_ee"),
        (fmt_int(v["n_named"]), "countries or territories with at least one study", "countries"),
        (pct(v["oa_known"]), "of studies are open access (i.e. free to read)", "open_access"),
        (pct(v["funder_share"]), "of studies have a funder identified", "funder"),
    ]
    ee_kpis = [
        (f"{v['ee_rate']:.1f}", "economic evaluations per 100,000 DALYs", "ee_rate"),
        (pct(v["utility_all"]), "of economic evaluations report a utility measure (QALY, DALY)", "utility"),
        (pct(v["model_all"]), "of economic evaluations are conducted using at least some degree of modelling", "model"),
    ]

    def kpi_html(kpis):
        return "".join(
            f'<div class="kpi"><div class="kpi-v">{html.escape(val)}{help_btn(k) if k else ""}</div>'
            f'<div class="kpi-l">{html.escape(lab)}</div></div>' for val, lab, k in kpis)

    utility_global = v["utility_linked"]
    cards = []
    for r in regions:
        top = v["themes"].get(r["code"], {}).get("top", [])
        if top:
            # Bars share one scale: the largest top-three share across regions.
            top3 = "".join(
                f'<div class="dz on"><span class="dz-icon" style="background:{CAT_COLOURS[d["category"]]}"></span>'
                f'<span class="dz-name">{html.escape(d["disease"])}</span><span class="dz-v">{pct(d["share"])}</span>'
                f'<div class="dz-bar"><b style="width:{100 * d["share"] / v["top_max"]:.1f}%"></b></div></div>' for d in top)
        else:
            top3 = "".join(
                '<div class="dz"><span class="dz-icon"></span><span class="dz-name">xx</span>'
                '<span class="dz-v">xx%</span><div class="dz-bar"><b style="width:0"></b></div></div>' for _ in range(3))
        utility = r["utility"]
        cards.append(f"""
      <div class="card" style="--accent:{_accent(r['pos'])}">
        <div class="sil" id="sil-{r['code']}" aria-hidden="true"></div>
        <h3>{html.escape(r['name'])}</h3>
        <div class="tagline"><span class="tag">{r['code']}</span> n = {fmt_int(r['n'])}</div>
        <div class="row row-scale">
          <div class="scale"><span class="marker" style="left:{100 * r['pos']:.1f}%"></span></div>
          <div class="scale-v">{r['rate']:.2f} per 100,000 DALYs</div>
        </div>
        <div class="row row-waffle">{waffle(r['disease'])}</div>
        <div class="row row-top3">{top3}</div>
        <div class="row row-utility">
          <div class="big">{pct(utility)}</div>
          <div class="ubar"><b style="width:{100 * utility:.1f}%"></b><span class="avg" style="left:{100 * utility_global:.1f}%"></span><span class="avg-l" style="left:{100 * utility_global:.1f}%">{pct(utility_global)}</span></div>
        </div>
        <div class="row row-trend">{sparkline(v['trend_years'], r['trend1'], r['trend2'], v['trend_all'])}</div>
      </div>""")

    map_data = {
        "rows": v["map_rows"], "zmin": v["count_zmin"], "zmax": v["count_zmax"],
        "colours": v["count_colours"],
        "tags": [{"code": c, "lon": REGION_TAG_POS[c][0], "lat": REGION_TAG_POS[c][1]} for c in REGION_ORDER],
        "silhouettes": {c: {"isos": sorted(v["reg_countries"][c]) + SILHOUETTE_EXTRA[c],
                            "lon": SILHOUETTE_VIEW[c][0], "lat": SILHOUETTE_VIEW[c][1]} for c in REGION_ORDER},
    }
    # "Data as of": the newest input file, so the badge moves whenever any data behind the page changes.
    inputs = [os.path.join(DATA, n) for n in ("dict.json", "studies.json", "geo.json", "disease_gbd.json",
                                              "countries.json", "funders.json")]
    inputs += [REGIONS_CSV, OUTCOMES_CSV, GEO_LONG_CSV, GBD_CSV, THEMES_JSON]
    newest = max(os.path.getmtime(f) for f in inputs if os.path.exists(f))
    built = f"{datetime.date.fromtimestamp(newest):%d %B %Y}".lstrip("0")
    return TEMPLATE.format(
        period=period, q_period=help_btn("period") if partial else "", study_kpis=kpi_html(study_kpis), ee_kpis=kpi_html(ee_kpis), cards="".join(cards), built=built,
        median=f"{v['median']:.2f}",
        map_json=json.dumps(map_data, separators=(",", ":")),
        plotly_src=PLOTLY_SRC, plotly_sri=PLOTLY_SRI,
        q_intensity=help_btn("intensity"), q_ee_rate=help_btn("ee_rate"), q_disease=help_btn("disease"),
        q_top=help_btn("top_diseases"), q_utility=help_btn("utility_region"), q_global=help_btn("global_avg"),
        q_trend=help_btn("trend"),
        burden_coverage_note=html.escape(v["burden_coverage_note"]),
        n_map=len(v["map_rows"]), n_gbd=v["n_gbd"], trend_end=v["trend_end"], n_ee=fmt_int(len(v["ees"])),
    )


def _accent(pos):
    # Card top border follows the region's place on the map scale.
    stops = MAP_COLOURS
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if pos <= p1:
            t = (pos - p0) / (p1 - p0) if p1 > p0 else 0
            a = [int(c0[i:i + 2], 16) for i in (1, 3, 5)]
            b = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
            return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))
    return stops[-1][1]


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Research and health needs by region</title>
<style>
:root {{ --ink:#1d1d1d; --muted:#6b665d; --line:#d9d3c7; --bg:#f7f3ec; --card:#ece6dc; --red:#c2412d; }}
* {{ box-sizing: border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:14px/1.45 Inter, "Segoe UI", Arial, sans-serif; }}
.wrap {{ max-width:1200px; margin:0 auto; padding:28px 24px 32px; }}
.eyebrow {{ display:flex; justify-content:space-between; align-items:center; font-size:11px; letter-spacing:.12em; text-transform:uppercase; color:var(--red); font-weight:700; }}
.badge {{ background:#f2dc9b; color:#5c4a12; padding:4px 10px; border-radius:4px; letter-spacing:.04em; }}
h1 {{ font:800 34px/1.12 "Arial Narrow", "Roboto Condensed", Inter, sans-serif; font-stretch:condensed; margin:14px 0 10px; }}
.lede {{ color:#3b3832; font-size:16px; max-width:820px; margin:0 0 26px; }}
.sec {{ display:flex; align-items:center; gap:10px; margin:22px 0 6px; }}
.sec b {{ background:var(--ink); color:#fff; font-size:11px; width:20px; height:20px; display:inline-flex; align-items:center; justify-content:center; border-radius:3px; }}
.sec h2 {{ font:800 20px/1 "Arial Narrow", "Roboto Condensed", Inter, sans-serif; font-stretch:condensed; text-transform:uppercase; margin:0; }}
.sec span {{ color:var(--muted); font-size:12px; }}
.scope {{ display:flex; align-items:center; gap:12px; margin:30px 0 4px; color:var(--ink); font-size:12px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; white-space:nowrap; }}
.scope::before, .scope::after {{ content:""; flex:1; border-top:1.5px solid var(--ink); }}
.coverage-note {{ margin:20px 0 12px; max-width:100%; color:var(--muted); font-size:13px; line-height:1.6; overflow-wrap:anywhere; }}
#map {{ height:520px; }}
.kpis {{ display:grid; grid-template-columns:repeat(5, minmax(0, 1fr)); border-top:1.5px solid var(--ink); border-bottom:1px solid var(--line); margin-top:8px; }}
.kpis.k3 {{ grid-template-columns:repeat(3, minmax(0, 1fr)); }}
.kh {{ font:800 16px/1 "Arial Narrow", "Roboto Condensed", Inter, sans-serif; font-stretch:condensed; text-transform:uppercase; margin:26px 0 10px; }}
.kpi {{ padding:16px 14px 14px; border-left:1px solid var(--line); }}
.kpi:first-child {{ border-left:0; padding-left:0; }}
.kpi-v {{ font:800 36px/1 "Arial Narrow", "Roboto Condensed", Inter, sans-serif; font-stretch:condensed; display:flex; align-items:flex-start; gap:4px; }}
.kpi-l {{ color:var(--muted); font-size:12px; margin-top:8px; }}
.regions {{ display:grid; grid-template-columns:150px repeat(6, minmax(118px, 1fr)); gap:10px; overflow-x:auto; padding-bottom:6px; }}
.labels {{ display:grid; grid-template-rows:var(--rows); padding-top:17px; }}
.lab {{ font-size:11px; color:var(--muted); padding-right:6px; }}
.lab strong {{ display:block; color:var(--ink); font:800 15px/1.1 "Arial Narrow", "Roboto Condensed", Inter, sans-serif; text-transform:uppercase; margin-bottom:4px; }}
.lab .key {{ display:flex; align-items:center; gap:5px; }}
.lab .key i {{ width:9px; height:9px; border-radius:2px; display:inline-block; }}
.wrap {{ --rows: 62px 52px 24px 58px 150px 140px 128px 104px; }}
.sil {{ height:58px; }}
.card {{ display:grid; grid-template-rows:var(--rows); background:var(--card); border-radius:10px; border-top:5px solid var(--accent); padding:12px 10px; min-width:0; }}
.card h3 {{ font:800 14px/1.15 "Arial Narrow", "Roboto Condensed", Inter, sans-serif; text-transform:uppercase; text-align:center; margin:0; align-self:center; }}
.tag {{ background:var(--ink); color:#fff; font-size:10px; font-weight:700; padding:2px 5px; border-radius:3px; }}
.row-scale, .tagline {{ font-size:11px; text-align:center; color:#3b3832; }}
.scale {{ position:relative; height:6px; margin:10px 6px 6px; border-radius:3px; background:linear-gradient(90deg,#c2412d,#e58c6c,#efe4d6,#8d9fd3,#4b64b4); }}
.marker {{ position:absolute; top:-4px; width:9px; height:14px; margin-left:-4.5px; background:var(--ink); border-radius:4px; border:1.5px solid #fff; }}
.scale-v {{ font-size:10.5px; color:var(--muted); }}
.waffle {{ display:grid; grid-template-columns:repeat(10, 1fr); gap:2px; width:100%; max-width:112px; margin:6px auto 0; }}
.waffle i {{ display:block; aspect-ratio:1; border-radius:50%; }}
.waffle-labels {{ display:flex; justify-content:space-around; font-size:11px; font-weight:700; margin-top:5px; }}
.waffle-empty, .xx {{ font-weight:700; color:var(--muted); text-align:center; }}
.dz {{ display:grid; grid-template-columns:22px 1fr auto; gap:2px 6px; align-items:center; font-size:11px; margin-bottom:6px; }}
.dz-icon {{ width:20px; height:20px; border-radius:50%; background:#d6d0c5; grid-row:span 2; }}
.dz-name, .dz-v {{ color:var(--muted); font-weight:700; }}
.dz-bar {{ grid-column:2 / 4; height:4px; background:#d6d0c5; border-radius:2px; }}
.dz-bar b {{ display:block; height:100%; border-radius:2px; background:var(--ink); }}
.dz.on .dz-name, .dz.on .dz-v {{ color:var(--ink); }}
.dz.on .dz-name {{ font-weight:600; line-height:1.15; }}
.big {{ font:800 26px/1 "Arial Narrow", "Roboto Condensed", Inter, sans-serif; text-align:center; margin:8px 0 8px; }}
.ubar {{ position:relative; height:16px; border-radius:8px; background:#cbc5ba; overflow:visible; }}
.ubar b {{ display:block; height:100%; border-radius:8px; background:var(--ink); }}
.ubar .avg-l {{ position:absolute; top:22px; transform:translateX(-50%); font-size:10px; font-weight:700; color:var(--red); white-space:nowrap; }}
.ubar .avg {{ position:absolute; top:-3px; width:2.5px; height:22px; margin-left:-1.25px; background:var(--red); }}
.spark {{ width:100%; height:auto; overflow:visible; }}
.spark text {{ font-size:9px; fill:#3b3832; }}
.foot {{ display:flex; justify-content:space-between; gap:24px; border-top:1px solid var(--line); margin-top:22px; padding-top:12px; font-size:11px; color:var(--muted); }}
.foot p {{ margin:0 0 4px; }}
.q {{ display:inline-flex; align-items:center; justify-content:center; width:16px; height:16px; flex:0 0 16px; padding:0; border:1px solid #8a8378; border-radius:50%; background:#fff; color:#5d574e; font:700 10px/1 Inter, Arial, sans-serif; cursor:pointer; vertical-align:middle; }}
.q:hover, .q[aria-expanded="true"] {{ background:var(--ink); color:#fff; border-color:var(--ink); }}
#pop {{ position:absolute; z-index:10; max-width:300px; padding:10px 12px; background:#fff; border:1px solid var(--line); border-radius:8px; box-shadow:0 8px 24px rgba(0,0,0,.14); font-size:12px; line-height:1.45; color:#2e2b26; display:none; }}
@media (max-width: 900px) {{ .kpis, .kpis.k3 {{ grid-template-columns:repeat(3, minmax(0, 1fr)); }} .kpi {{ border-top:1px solid var(--line); }} #map {{ height:360px; }} h1 {{ font-size:26px; }} }}
</style>
</head>
<body>
<div class="wrap">
  <div class="eyebrow"><span>3ie evidence map · studies published {period}</span><span class="badge">Data as of {built}</span></div>
  <h1>Health Economic Evaluations</h1>
  <p class="lede">Where full economic evaluations have been conducted, followed by regional profiles of research and health needs.</p>

  <div class="kh">The evidence at a glance</div>
  <div class="kpis">{study_kpis}</div>

  <div class="scope">Full economic evaluations only ({n_ee})</div>
  <div class="sec"><b>A</b><h2>Geographic distribution of full economic evaluations</h2><span>Number of evaluations per country or territory; no disease-burden matching</span></div>
  <div id="map"></div>

  <div class="sec"><b>B</b><h2>Profile of studies by region</h2><span>Each card matches the black region tag on the map</span></div>
  <p class="coverage-note"><strong>Why the burden comparison covers fewer countries.</strong> {burden_coverage_note}</p>
  <div class="kh">Health economic evaluations: study composition</div>
  <div class="kpis k3">{ee_kpis}</div>

  <div class="regions">
    <div class="labels">
      <div></div><div></div><div></div>
      <div class="lab">Regional evaluations per 100,000 DALYs; a separate rate scale from Panel A's counts {q_intensity}</div>
      <div class="lab"><strong>Disease focus {q_disease}</strong>Share of disease-coded evaluations. 1 dot = 1%
        <span class="key"><i style="background:#3f8f80"></i>Communicable</span>
        <span class="key"><i style="background:#8a63a8"></i>Non-communicable</span>
        <span class="key"><i style="background:#d8a03c"></i>Injuries</span></div>
      <div class="lab"><strong>Top three diseases {q_top}</strong>Bar = share of disease-coded evaluations</div>
      <div class="lab"><strong>Utility measure as an outcome {q_utility}</strong>Share of economic evaluations
        <span class="key"><i style="background:#1d1d1d"></i>QALY or DALY</span>
        <span class="key"><i style="background:#cbc5ba"></i>Other outcome</span>
        <span class="key"><i style="background:#c2412d; width:3px"></i>Global average {q_global}</span></div>
      <div class="lab"><strong>Trend over time {q_trend}</strong>% of the region's countries with an economic evaluation: solid = at least 1, dashed = 2 or more, grey = all regions (at least 1)</div>
    </div>
    {cards}
  </div>

  <div class="foot">
    <div>
      <p>Data: 3ie Health Economic Evaluation (HEE) Evidence Map, data as of {built}; studies published {period} {q_period}</p>
      <p>Regions: the WHO's six regions (AFR Africa, AMR Americas, SEAR South-East Asia, EUR Europe, EMR Eastern Mediterranean, WPR Western Pacific), with Indonesia in the Western Pacific since 2025. Taiwan and Hong Kong, which the WHO does not assign, are placed in the Western Pacific. The United States and Argentina left the WHO in 2026 but stay in the Americas region on the WHO's list. Panel A uses full evaluation counts across the {n_map} countries and territories in the study geography, without matching to burden data. The headline country count uses the full study geography, before matching to burden data. Trend denominators use all {n_gbd} countries and territories in the Global Burden of Disease; trends run to {trend_end}.</p>
      <p>Disease burden: healthy years lost to illness and early death (DALYs), Global Burden of Disease 2023. Disease focus: diseases coded to Global Burden of Disease 2023 causes from each study's title and abstract, grouped into communicable (with maternal, neonatal and nutritional), non-communicable and injuries. Top three diseases: the region's most often evaluated GBD 2023 causes (level 3), as a share of its disease-coded economic evaluations. Utility measure: a QALY or a DALY reported as an outcome, counting economic evaluations only (not reviews). Panel A and the regional profile count full economic evaluations only (reviews that report no evaluation of their own left out); the overview stats count all studies. Panel A colours show counts, without a DALY denominator; each multi-country evaluation counts once per named country. Regional rates per 100,000 DALYs divide evaluations published over the whole period by one year's burden (2023). Grey on Panel A: no recorded full economic evaluation. Small territories may not be visible at this map scale.</p>
    </div>
  </div>
</div>
<div id="pop" role="dialog"></div>
<script src="{plotly_src}" integrity="{plotly_sri}" crossorigin="anonymous"></script>
<script>
const MAP = {map_json};
(function () {{
  const rows = MAP.rows;
  const z = rows.map(r => r.n > 0 ? Math.log10(r.n) : null);
  const text = rows.map(r => r.country + "<br>" + r.n.toLocaleString("en-GB") + " full economic evaluations");
  const none = rows.filter(r => r.n === 0);
  window.Plotly.newPlot("map", [
    {{ type: "choropleth", locations: rows.filter(r => r.n > 0).map(r => r.iso3),
       z: z.filter(v => v !== null), text: text.filter((t, i) => rows[i].n > 0), hoverinfo: "text",
       zmin: MAP.zmin, zmax: MAP.zmax, colorscale: MAP.colours,
       marker: {{ line: {{ color: "#ffffff", width: 0.4 }} }},
       colorbar: {{ title: {{ text: "Full economic<br>evaluations", font: {{ size: 11 }} }}, thickness: 10, len: 0.55, x: 0.02, y: 0.3,
         tickvals: [0, 1, 2, 3], ticktext: ["1", "10", "100", "1,000"] }} }},
    {{ type: "choropleth", locations: none.map(r => r.iso3), z: none.map(() => 0), showscale: false,
       text: none.map(r => r.country + "<br>no economic evaluation"), hoverinfo: "text",
       colorscale: [[0, "#dcd6cc"], [1, "#dcd6cc"]], marker: {{ line: {{ color: "#ffffff", width: 0.4 }} }} }},
    // Region tags: black boxes, then their white codes on top.
    {{ type: "scattergeo", lon: MAP.tags.map(t => t.lon), lat: MAP.tags.map(t => t.lat), mode: "markers",
       marker: {{ symbol: "square", size: 30, color: "#1d1d1d" }}, hoverinfo: "skip" }},
    {{ type: "scattergeo", lon: MAP.tags.map(t => t.lon), lat: MAP.tags.map(t => t.lat), mode: "text",
       text: MAP.tags.map(t => "<b>" + t.code + "</b>"), hoverinfo: "skip",
       textfont: {{ color: "#ffffff", size: 11 }} }}
  ], {{
    margin: {{ t: 0, b: 0, l: 0, r: 0 }}, showlegend: false, paper_bgcolor: "rgba(0,0,0,0)",
    font: {{ family: "Inter, Segoe UI, Arial, sans-serif" }},
    geo: {{ projection: {{ type: "robinson" }}, showframe: false, showcoastlines: false, showland: true,
           landcolor: "#e6e1d8", showcountries: true, countrycolor: "#ffffff", bgcolor: "rgba(0,0,0,0)",
           lataxis: {{ range: [-58, 85] }} }}
  }}, {{ responsive: true, displayModeBar: false }});
}})();
// Region silhouettes above each card: the region's countries filled black
// in a fixed window (same country outlines as the main map).
for (const [code, sil] of Object.entries(MAP.silhouettes)) {{
  window.Plotly.newPlot("sil-" + code, [{{
    type: "choropleth", locations: sil.isos, z: sil.isos.map(() => 1), showscale: false, hoverinfo: "skip",
    colorscale: [[0, "#1d1d1d"], [1, "#1d1d1d"]], marker: {{ line: {{ color: "#1d1d1d", width: 0.4 }} }}
  }}], {{
    margin: {{ t: 0, b: 0, l: 0, r: 0 }}, paper_bgcolor: "rgba(0,0,0,0)",
    geo: {{ visible: false, projection: {{ type: "mercator" }}, bgcolor: "rgba(0,0,0,0)",
           lonaxis: {{ range: sil.lon }}, lataxis: {{ range: sil.lat }} }}
  }}, {{ staticPlot: true, responsive: true }});
}}
// "?" notes: click to open, click elsewhere or Esc to close.
(function () {{
  const pop = document.getElementById("pop");
  let open = null;
  const close = () => {{ pop.style.display = "none"; if (open) open.setAttribute("aria-expanded", "false"); open = null; }};
  document.addEventListener("click", e => {{
    const b = e.target.closest(".q");
    if (!b) {{ if (!pop.contains(e.target)) close(); return; }}
    if (open === b) {{ close(); return; }}
    close();
    pop.textContent = b.dataset.note;
    pop.style.display = "block";
    const r = b.getBoundingClientRect();
    const left = Math.min(window.scrollX + r.left, window.scrollX + document.documentElement.clientWidth - pop.offsetWidth - 12);
    pop.style.left = Math.max(8, left) + "px";
    pop.style.top = (window.scrollY + r.bottom + 6) + "px";
    b.setAttribute("aria-expanded", "true");
    open = b;
  }});
  document.addEventListener("keydown", e => {{ if (e.key === "Escape") close(); }});
}})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
