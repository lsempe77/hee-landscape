"""Manuscript overview figure, panel D: share of studies focused on each income setting, 2010 vs 2025 (1 Dec 2026).

Owner's definition: denominator = all studies in the map published that year (HEE v3b, 56,349; reviews and studies
naming no country included); numerator = studies naming at least one country in the income group, World Bank group in
the publication year (the manuscript's income-at-publication rule). A study naming countries in several groups counts
in each, and studies naming no country are in no group, so shares do not add to 100%. Slope chart (as the reference),
income colours; dashed line = any low- or middle-income setting. Style matches panels A-C.

Writes exports/manuscript_overview_v4/panel_d.{png,svg,pdf}, panel_d_source.csv and panel_d_note.txt.

    HEE_BASE=v3b python scripts/build_manuscript_panel_d_v1.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hee_paths_v3b import GEO_LONG_SITE, ROOT, read_master  # noqa: E402

OUT = ROOT / "exports" / "manuscript_figure2_v5" / "source_data"
INC = ["High income", "Upper middle income", "Lower middle income", "Low income"]
COLORS = {"High income": "#2f5597", "Upper middle income": "#62A89B", "Lower middle income": "#D6B264",
          "Low income": "#D98F7A", "Any low- or middle-income": "#555555"}
INK, MUTED, GRID = "#1a1a1a", "#7a7a7a", "#ececec"
Y0, Y1 = 2010, 2025


def spread(vals, gap):
    """Nudge label positions apart (keeping order) so labels at least `gap` units apart."""
    order = sorted(vals, key=lambda k: vals[k])
    pos, last = {}, None
    for k in order:
        y = vals[k] if last is None else max(vals[k], last + gap)
        pos[k], last = y, y
    return pos


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    m = read_master()
    m["year"] = m.year.astype(int)
    yr = dict(zip(m.record_id, m.year))
    g = pd.read_csv(GEO_LONG_SITE, dtype=str, keep_default_na=False,
                    usecols=["record_id", "iso3", "is_special", "income_group_pubyear"])
    g = g[g.record_id.isin(set(m.record_id)) & (g.is_special.str.upper() != "TRUE") & ~g.iso3.isin(["", "NA"])]
    g["year"] = g.record_id.map(yr)
    rows = []
    for y in (Y0, Y1):
        n = int((m.year == y).sum())
        s = g[g.year == y].drop_duplicates(["record_id", "income_group_pubyear"])
        for k in INC:
            c = int((s.income_group_pubyear == k).sum())
            rows.append(dict(year=y, group=k, studies=c, all_studies=n, share=100 * c / n))
        c = s[s.income_group_pubyear.isin(INC[1:])].record_id.nunique()
        rows.append(dict(year=y, group="Any low- or middle-income", studies=c, all_studies=n, share=100 * c / n))
    d = pd.DataFrame(rows)
    d.round(2).to_csv(OUT / "panel_d_source.csv", index=False)
    sh = d.pivot(index="group", columns="year", values="share")

    plt.rcParams.update({"font.family": "Arial", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    fig.subplots_adjust(left=.36, right=.74, bottom=.17, top=.78)
    fig.text(.03, .93, "D", fontsize=15, weight="bold", color="#2f5597")
    fig.text(.065, .93, "The L&MICs’ share has doubled, mostly in upper-middle-income settings", fontsize=13.5,
             weight="bold", color=INK)
    fig.text(.065, .865, f"Share of all studies published in {Y0} and {Y1} that focus on each income setting",
             fontsize=10.5, color=MUTED)

    for x in (Y0, Y1):
        ax.plot([x, x], [0, 56], color=GRID, linewidth=1, zorder=0)
    groups = INC + ["Any low- or middle-income"]
    for k in groups:
        dashed = k.startswith("Any")
        ax.plot([Y0, Y1], [sh.loc[k, Y0], sh.loc[k, Y1]], color=COLORS[k], linewidth=1.6 if dashed else 2.6,
                linestyle=(0, (4, 3)) if dashed else "-", solid_capstyle="round", zorder=3)
        ax.scatter([Y0, Y1], [sh.loc[k, Y0], sh.loc[k, Y1]], s=40, color=COLORS[k], zorder=4)
    left = spread({k: sh.loc[k, Y0] for k in groups}, 3.2)
    right = spread({k: sh.loc[k, Y1] for k in groups}, 3.2)
    for k in groups:
        bold = k in ("Upper middle income", "Any low- or middle-income")
        ax.text(Y0 - .9, left[k], f"{k}  {sh.loc[k, Y0]:.0f}%", ha="right", va="center", fontsize=9,
                color=INK if not k.startswith("Any") else "#444444", weight="bold" if bold else "normal",
                style="italic" if k.startswith("Any") else "normal")
        ax.text(Y1 + .9, right[k], f"{sh.loc[k, Y1]:.0f}%", ha="left", va="center", fontsize=9,
                color=COLORS[k] if k != "Low income" else "#b46a52", weight="bold" if bold else "normal")
    ax.set(xlim=(Y0, Y1), ylim=(-1, 56))
    ax.set_xticks([Y0, Y1])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(axis="x", length=0, pad=6, colors=INK, labelsize=10.5)
    n0, n1 = int(d[d.year == Y0].all_studies.iloc[0]), int(d[d.year == Y1].all_studies.iloc[0])
    fig.text(.065, .015, f"All studies published that year ({n0:,} in {Y0}, {n1:,} in {Y1}). A study naming countries in several groups "
             "counts in each;" + chr(10) + "studies naming no country are in no group, so shares do not add up to 100%.",
             fontsize=7.5, color=MUTED, linespacing=1.3)
    for ext in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"panel_d.{ext}", dpi=300 if ext == "png" else None, facecolor="white")
    plt.close(fig)
    note = (f"D: share of all studies published in {Y0} (n = {n0:,}) and {Y1} (n = {n1:,}) that name at least one "
            f"country in each World Bank income group, classified in the publication year; a study naming countries in "
            f"several groups counts in each, and studies naming no country are in no group, so shares do not add to 100%. "
            f"Any low- or middle-income setting: {sh.loc['Any low- or middle-income', Y0]:.1f}% to "
            f"{sh.loc['Any low- or middle-income', Y1]:.1f}%.")
    (OUT / "panel_d_note.txt").write_text(note + "\n", encoding="utf-8")
    print(sh.round(1))


if __name__ == "__main__":
    main()
