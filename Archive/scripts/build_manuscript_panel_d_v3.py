"""Manuscript overview figure, panel D, v3 (1 Dec 2026): yearly lines 2010-2025 instead of two end years (v1, v2 kept).

Same definition as v1 (manuscript rules): for each publication year, the share of all studies published that year
(HEE v3b) that name at least one country in each World Bank income group (group in the publication year, no carrying
forward); dashed = any low- or middle-income setting. Lines show the path between 2010 and 2025; end labels give
2010 -> 2025. Style matches panel C v2.

Writes exports/manuscript_overview_v4/panel_d_v3.{png,svg,pdf} and panel_d_v3_source.csv.

    HEE_BASE=v3b python scripts/build_manuscript_panel_d_v3.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hee_paths_v3b import GEO_LONG_SITE, ROOT, read_master  # noqa: E402

OUT = ROOT / "exports" / "manuscript_overview_v4"
INC = ["High income", "Upper middle income", "Lower middle income", "Low income"]
ANY = "Any L&MIC setting"
COLORS = {"High income": "#2f5597", "Upper middle income": "#62A89B", "Lower middle income": "#D6B264",
          "Low income": "#D98F7A", ANY: "#4a4a4a"}
INK, MUTED, GRID = "#1a1a1a", "#7a7a7a", "#ececec"


def main():
    m = read_master()
    m["year"] = m.year.astype(int)
    yr = dict(zip(m.record_id, m.year))
    g = pd.read_csv(GEO_LONG_SITE, dtype=str, keep_default_na=False,
                    usecols=["record_id", "iso3", "is_special", "income_group_pubyear"])
    g = g[g.record_id.isin(set(m.record_id)) & (g.is_special.str.upper() != "TRUE") & ~g.iso3.isin(["", "NA"])]
    g["year"] = g.record_id.map(yr)
    g = g[g.year.between(2010, 2025)]
    n = m[m.year.between(2010, 2025)].groupby("year").size()
    d = g.drop_duplicates(["record_id", "income_group_pubyear"])
    share = (d[d.income_group_pubyear.isin(INC)].groupby(["year", "income_group_pubyear"]).size().unstack(fill_value=0)
             .reindex(columns=INC).div(n, axis=0) * 100)
    share[ANY] = d[d.income_group_pubyear.isin(INC[1:])].groupby("year").record_id.nunique().div(n) * 100
    share.round(2).assign(all_studies=n).to_csv(OUT / "panel_d_v3_source.csv")

    plt.rcParams.update({"font.family": "Arial", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    fig.subplots_adjust(left=.085, right=.72, bottom=.17, top=.78)
    fig.text(.03, .93, "D", fontsize=15, weight="bold", color="#2f5597")
    fig.text(.065, .93, "The L&MICs’ share has doubled, mostly in upper-middle-income settings", fontsize=13.5,
             weight="bold", color=INK)
    fig.text(.065, .865, "Share of all studies published each year that focus on each income setting",
             fontsize=10.5, color=MUTED)
    for y in (25, 50):
        ax.plot([2009.6, 2025.4], [y, y], color=GRID, linewidth=.8, zorder=0)
    order = ["High income", ANY, "Upper middle income", "Lower middle income", "Low income"]
    for k in order[::-1]:
        s = share[k]
        dashed, hi = k == ANY, k in ("Upper middle income", ANY)
        ax.plot(s.index, s.values, color=COLORS[k], linewidth=2.6 if k == "Upper middle income" else 1.9,
                linestyle=(0, (4, 3)) if dashed else "-", solid_capstyle="round", solid_joinstyle="round", zorder=3)
        ax.scatter([2010, 2025], [s.loc[2010], s.loc[2025]], color=COLORS[k], s=26, zorder=4)
    # end labels, nudged apart
    ends = {k: share.loc[2025, k] for k in order}
    pos, last = {}, None
    for k in sorted(ends, key=ends.get, reverse=True):
        y = ends[k] if last is None or last - ends[k] >= 5.5 else last - 5.5
        pos[k], last = y, y
    for k in order:
        bold = k in ("Upper middle income", ANY)
        ax.text(2025.9, pos[k], f"{k}\n{share.loc[2010, k]:.0f}% → {share.loc[2025, k]:.0f}%", va="center", ha="left",
                fontsize=8.5, color=COLORS[k] if bold else "#4a4a4a", weight="bold" if bold else "normal",
                style="italic" if k == ANY else "normal", linespacing=1.15, clip_on=False)
    ax.set(xlim=(2009.6, 2025.4), ylim=(-1, 55))
    ax.set_xticks([2010, 2015, 2020, 2025])
    ax.set_yticks([0, 25, 50])
    ax.set_yticklabels(["0%", "25%", "50%"])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(axis="both", length=0, pad=5, colors=MUTED, labelsize=9.5)
    fig.text(.065, .015, "All studies published each year (1,870 in 2010 to 4,813 in 2025). A study naming countries in "
             "several groups counts in each;\nstudies naming no country are in no group, so shares do not add up to "
             "100%. Income group in the publication year.", fontsize=7.5, color=MUTED, linespacing=1.3)
    for ext in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"panel_d_v3.{ext}", dpi=300 if ext == "png" else None, facecolor="white")
    plt.close(fig)
    print(share.loc[[2010, 2015, 2020, 2025]].round(1))


if __name__ == "__main__":
    main()
