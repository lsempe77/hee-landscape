"""Manuscript overview figure, panel B, v2 (1 Dec 2026): top regions and countries instead of a world map.

Same counts as the map version (build_manuscript_panel_b_v1.py, kept): studies naming a country (all publications in
the HEE v3b base, 56,349). Left: studies naming at least one country in each WHO region (a study naming countries in
several regions counts for each). Right: the 10 countries named by most studies, coloured by current World Bank income
group (Taiwan high income, as the manuscript). Style matches panels A and B v1.

Writes exports/manuscript_overview_v4/panel_b_v2.{png,svg,pdf}, panel_b_v2_source.csv and panel_b_v2_note.txt.

    HEE_BASE=v3b python scripts/build_manuscript_panel_b_v2.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hee_paths_v3b import GEO_LONG_SITE, ROOT, read_master  # noqa: E402

OUT = ROOT / "exports" / "manuscript_overview_v4"
INCOME = ROOT / "data" / "wb_income_classification.csv"
GROUPS = ["High income", "Upper middle income", "Lower middle income", "Low income"]
COLORS = {"Low income": "#D98F7A", "Lower middle income": "#D6B264", "Upper middle income": "#62A89B",
          "High income": "#2f5597"}
REGION = "#9aa6b8"
INK, MUTED, GRID = "#1a1a1a", "#7a7a7a", "#ececec"
SHORT = {"Region of the Americas": "Americas", "European Region": "Europe", "Western Pacific Region": "Western Pacific",
         "African Region": "Africa", "South-East Asia Region": "South-East Asia",
         "Eastern Mediterranean Region": "Eastern Mediterranean"}
NAMES = {"USA": "United States", "GBR": "United Kingdom", "CHN": "China", "CAN": "Canada", "AUS": "Australia",
         "NLD": "Netherlands", "DEU": "Germany", "ESP": "Spain", "ITA": "Italy", "JPN": "Japan", "FRA": "France",
         "IND": "India", "KOR": "South Korea", "BRA": "Brazil", "SWE": "Sweden", "CHE": "Switzerland"}


def bars(ax, labels, values, colors, total, title, xmax):
    y = range(len(labels))[::-1]
    ax.barh(list(y), values, height=.62, color=colors, zorder=3)
    for yy, v in zip(y, values):
        ax.text(v + xmax * .02, yy, f"{v:,}", va="center", fontsize=8, color="#3a3a3a")
        ax.text(v + xmax * .02 + xmax * (.045 + .043 * len(f"{v:,}")), yy, f"{100 * v / total:.0f}%", va="center",
                fontsize=8, color=MUTED)
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=8.5, color=INK)
    ax.set_xlim(0, xmax)
    ax.set_xticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(axis="y", length=0, pad=4)
    ax.set_title(title, loc="left", fontsize=10, weight="bold", color=INK, pad=6)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ids = set(read_master().record_id)
    g = pd.read_csv(GEO_LONG_SITE, dtype=str, keep_default_na=False,
                    usecols=["record_id", "iso3", "is_special", "who_region"])
    g = g[g.record_id.isin(ids) & (g.is_special.str.upper() != "TRUE") & ~g.iso3.isin(["", "NA"])]
    g = g.drop_duplicates(["record_id", "iso3"])
    naming = g.record_id.nunique()
    reg = g.drop_duplicates(["record_id", "who_region"]).who_region.value_counts()
    top = g.iso3.value_counts().head(10)
    inc = pd.read_csv(INCOME, comment="#", dtype=str)
    income = dict(zip(inc.iso3, inc.income_group)) | {"TWN": "High income"}
    pd.concat([reg.rename("studies").rename_axis("name").reset_index().assign(kind="WHO region"),
               top.rename("studies").rename_axis("name").reset_index().assign(kind="country")]).to_csv(
        OUT / "panel_b_v2_source.csv", index=False)

    plt.rcParams.update({"font.family": "Arial", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig = plt.figure(figsize=(7.2, 4.6))
    fig.text(.03, .93, "B", fontsize=15, weight="bold", color="#2f5597")
    fig.text(.065, .93, "Look north for economic evidence (mostly)", fontsize=15, weight="bold", color=INK)
    fig.text(.065, .865, "Studies naming a country, by WHO region and for the 10 most-named countries",
             fontsize=10.5, color=MUTED)
    inc_h = [Line2D([], [], marker="s", linestyle="", markersize=6.5, markerfacecolor=COLORS[k], markeredgecolor="none",
                    label=k) for k in GROUPS]
    fig.legend(handles=inc_h, loc="center left", bbox_to_anchor=(.062, .8), ncol=4, frameon=False, fontsize=7.5,
               labelcolor="#4a4a4a", handletextpad=.3, columnspacing=1.1, borderaxespad=0, borderpad=0)

    ax1 = fig.add_axes([.215, .1, .25, .6])
    bars(ax1, [SHORT[r] for r in reg.index], reg.values, [REGION] * len(reg), naming, "By WHO region", 21000)
    ax2 = fig.add_axes([.68, .1, .25, .6])
    bars(ax2, [NAMES.get(c, c) for c in top.index], top.values, [COLORS[income.get(c, "High income")] for c in top.index],
         naming, "Top 10 countries", 15500)
    fig.text(.065, .025, f"Percent of the {naming:,} studies that name a country; a study can name several.",
             fontsize=7.5, color=MUTED)

    for ext in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"panel_b_v2.{ext}", dpi=300 if ext == "png" else None, facecolor="white")
    plt.close(fig)
    top3 = g[g.iso3.isin(top.index[:3])].record_id.nunique()
    note = (f"B: {naming:,} of {len(ids):,} studies name at least one country. Region bars count studies naming at least "
            f"one country in the WHO region; country bars count studies naming the country (a study naming several "
            f"counts for each). Colour: current World Bank income group (Taiwan high income). The United States, the "
            f"United Kingdom and China are named by {100 * top3 / naming:.1f}% of studies that name a country.")
    (OUT / "panel_b_v2_note.txt").write_text(note + "\n", encoding="utf-8")
    print(note)


if __name__ == "__main__":
    main()
