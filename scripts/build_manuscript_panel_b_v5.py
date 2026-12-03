"""Manuscript Figure 2, panel 2b (v5, 1 Dec 2026): B1 from build_manuscript_panel_b_v1.py, labelled "2b" and
written to exports/manuscript_figure2_v2/ (Brian's comments); otherwise unchanged.

Original v1 docstring: panel B: where the studies are (HEE v3b, 56,349 studies; 1 Dec 2026).

Bubble map: bubble area = studies naming the country (all publications in the map; a study naming several countries
counts for each); colour = the country's current World Bank income group (as the manuscript's country-level
comparisons; Taiwan high income). Equal Earth projection, drawn with matplotlib from the Natural Earth 110m countries
(manuscript figures Oct 19/source data/natural_earth_countries.geojson); bubbles sit at Natural Earth label points.
Small countries without a 110m outline are placed at approximate centroids (SMALL). Style matches panel A
(build_manuscript_panel_a_v3/v4.py).

Writes exports/manuscript_overview_v4/panel_b.{png,svg,pdf}, panel_b_source.csv and panel_b_note.txt.

    python scripts/build_manuscript_panel_b_v1.py
"""
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hee_paths_v3b import GEO_LONG_SITE, ROOT, read_master  # noqa: E402

OUT = ROOT / "exports" / "manuscript_figure2_v5" / "source_data"
FIG = "2"  # figure number in the panel labels (2a, 2b, ...)
GEOJSON = ROOT / "exports" / "manuscript_figure2_v5" / "source_data" / "natural_earth_countries.geojson"
INCOME = ROOT / "data" / "wb_income_classification.csv"
GROUPS = ["High income", "Upper middle income", "Lower middle income", "Low income"]
COLORS = {"Low income": "#D98F7A", "Lower middle income": "#D6B264", "Upper middle income": "#62A89B",
          "High income": "#2f5597", "Not classified": "#b5b5b5"}
INK, MUTED, LAND, BORDER = "#1a1a1a", "#7a7a7a", "#e8eaee", "#ffffff"
OVERRIDE = {"TWN": "High income"}  # manuscript rule
SMALL = {"SGP": (103.8, 1.35), "HKG": (114.17, 22.32), "BHR": (50.55, 26.05), "MLT": (14.4, 35.9),
         "XKX": (20.9, 42.6), "MDV": (73.5, 4.2), "BRB": (-59.55, 13.15), "CPV": (-23.6, 15.1),
         "WSM": (-172.1, -13.75), "TON": (-175.2, -21.2), "SYC": (55.5, -4.6), "VCT": (-61.2, 13.25),
         "STP": (6.6, 0.25), "COM": (43.3, -11.7), "MCO": (7.42, 43.74), "FSM": (158.2, 6.9),
         "VIR": (-64.8, 18.3), "TUV": (179.2, -8.5), "ASM": (-170.7, -14.3), "GUF": (-53.1, 3.9),
         "KIR": (173.0, 1.4), "LCA": (-61.0, 13.9)}
K = 0.13  # marker area (points^2) per study


def equal_earth(lon, lat):
    a1, a2, a3, a4 = 1.340264, -0.081106, 0.000893, 0.003796
    t = math.asin(math.sqrt(3) / 2 * math.sin(math.radians(lat)))
    t2, t6 = t * t, t ** 6
    x = 2 * math.sqrt(3) * math.radians(lon) * math.cos(t) / (3 * (a1 + 3 * a2 * t2 + t6 * (7 * a3 + 9 * a4 * t2)))
    y = t * (a1 + a2 * t2 + t6 * (a3 + a4 * t2))
    return x, y


def polygons(geom):
    rings = geom["coordinates"] if geom["type"] == "Polygon" else [p[0] for p in geom["coordinates"]]
    if geom["type"] == "Polygon":
        rings = [rings[0]]
    return [[equal_earth(lon, lat) for lon, lat in ring] for ring in rings]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ids = set(read_master().record_id)
    g = pd.read_csv(GEO_LONG_SITE, dtype=str, keep_default_na=False, usecols=["record_id", "iso3", "is_special"])
    g = g[g.record_id.isin(ids) & (g.is_special.str.upper() != "TRUE") & ~g.iso3.isin(["", "NA"])]
    g = g.drop_duplicates(["record_id", "iso3"])
    counts = g.iso3.value_counts()
    inc = pd.read_csv(INCOME, comment="#", dtype=str)
    income = dict(zip(inc.iso3, inc.income_group)) | OVERRIDE

    gj = json.loads(GEOJSON.read_text(encoding="utf-8"))
    polys, label = [], {}
    for f in gj["features"]:
        p = f["properties"]
        if p.get("CONTINENT") == "Antarctica":
            continue
        polys += [r for r in polygons(f["geometry"]) if max(x for x, _ in r) > equal_earth(-168, 0)[0]]
        for code in {p["ISO_A3"], p["ADM0_A3"], p["ISO_A3_EH"], p["WB_A3"]}:
            if code and code != "-99":
                label.setdefault(code, (p["LABEL_X"], p["LABEL_Y"]))
    label.update(SMALL)

    rows = []
    for iso, n in counts.items():
        if iso in label:
            x, y = equal_earth(*label[iso])
            rows.append(dict(iso3=iso, studies=int(n), income=income.get(iso, "Not classified"), x=x, y=y))
    df = pd.DataFrame(rows).sort_values("studies", ascending=False)
    df.drop(columns=["x", "y"]).to_csv(OUT / "panel_b_source.csv", index=False)

    plt.rcParams.update({"font.family": "Arial", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig = plt.figure(figsize=(7.2, 4.6))
    fig.text(.025, .93, FIG + "b", fontsize=15, weight="bold", color="#2f5597")
    fig.text(.078, .93, "Look north for economic evidence (mostly)", fontsize=15, weight="bold", color=INK)
    fig.text(.078, .865, "Bubble area = studies naming the country; colour = World Bank income group",
             fontsize=10.5, color=MUTED)
    ax = fig.add_axes([.0, .0, 1.0, .725])
    ax.add_collection(PolyCollection(polys, facecolor=LAND, edgecolor=BORDER, linewidth=.35, zorder=1))
    ax.scatter(df.x, df.y, s=df.studies * K, c=[COLORS[i] for i in df.income], alpha=.78, edgecolor="white",
               linewidth=.5, zorder=3)
    ax.set_xlim(equal_earth(-168, 0)[0], equal_earth(180, 0)[0])
    ax.set_ylim(equal_earth(0, -56)[1], equal_earth(0, 78)[1])
    ax.set_aspect("equal")
    ax.set_anchor("N")
    ax.axis("off")

    # legend block under the subtitle, left-aligned: income groups (row 1), bubble sizes at map scale (row 2)
    from matplotlib.lines import Line2D
    LEG = dict(frameon=False, fontsize=7.5, labelcolor="#4a4a4a", borderaxespad=0, borderpad=0)
    inc_h = [Line2D([], [], marker="o", linestyle="", markersize=6, markerfacecolor=COLORS[g], alpha=.85,
                    markeredgecolor="white", label=g) for g in GROUPS]
    leg1 = fig.legend(handles=inc_h, loc="center left", bbox_to_anchor=(.062, .825), ncol=4, columnspacing=1.1,
                      handletextpad=.3, **LEG)
    # size key, drawn in points so circles match the map's bubbles and labels never touch them
    PT_W, PT_H = 7.2 * 72 * .6, 4.6 * 72 * .085
    key = fig.add_axes([.065, .728, .6, .085])
    key.set_xlim(0, PT_W)
    key.set_ylim(0, PT_H)
    key.axis("off")
    key.text(0, PT_H / 2, "Studies", fontsize=7.5, color=MUTED, weight="bold", va="center")
    x = 42
    for n in (100, 1000, 5000):
        r = (n * K) ** .5 / 2
        key.add_patch(plt.Circle((x + r, PT_H / 2), r, facecolor="none", edgecolor="#8a8a8a", lw=.7, clip_on=False))
        key.text(x + 2 * r + 4, PT_H / 2, f"{n:,}", fontsize=7.5, color="#4a4a4a", va="center")
        x += 2 * r + 34
    key.set_aspect("equal", adjustable="datalim")
    key.set_anchor("W")
    fig.add_artist(leg1)
    for ext in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"panel_b.{ext}", dpi=300 if ext == "png" else None, facecolor="white")
    plt.close(fig)
    hic = df[df.income == "High income"].studies.sum() / df.studies.sum()
    note = (f"B: {int(df.studies.sum()):,} study–country counts for {len(df)} countries and territories named by "
            f"{g.record_id.nunique():,} studies; a study naming several countries counts once for each. Colour: current "
            f"World Bank income group (Taiwan high income); high-income countries hold {100 * hic:.0f}% of the counts. "
            f"Small countries without a map outline are placed at approximate centroids.")
    (OUT / "panel_b_note.txt").write_text(note + "\n", encoding="utf-8")
    print(note)


if __name__ == "__main__":
    main()
