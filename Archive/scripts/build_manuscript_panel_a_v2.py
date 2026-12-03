"""Manuscript overview figure, panel A: publication volume per year (HEE v3b, 56,349 studies).

v2 (1 Dec 2026) of build_manuscript_panel_a_v1.py (kept): 2020 onwards in a darker shade with the share it holds,
average label moved off the bars, tighter axes, 2025 bar labelled. 2026 is left out (searches ran
27 July - 3 August 2026, so the year is partial) and explained in the note under the figure, not in the panel.

Writes exports/manuscript_overview_v2/panel_a.{png,svg,pdf}, panel_a_source.csv and panel_a_note.txt.

    python scripts/build_manuscript_panel_a_v2.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MultipleLocator, StrMethodFormatter  # noqa: E402

from hee_paths_v3b import read_master  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "exports" / "manuscript_overview_v2"
LIGHT, DARK, INK, MUTED, GRID = "#b9c5dc", "#4a6894", "#1f1f1f", "#666666", "#e6e6e6"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    m = read_master()
    years = m["year"].astype(int)
    counts = years.value_counts().sort_index()
    shown = counts.loc[2010:2025]
    base = float(counts.loc[2010:2012].mean())
    recent = int(shown.loc[2020:2025].sum())
    share = 100 * recent / int(shown.sum())
    shown.rename_axis("year").rename("studies").to_csv(OUT / "panel_a_source.csv")

    plt.rcParams.update({"font.family": "Arial", "font.size": 10.5, "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    fig.subplots_adjust(left=.1, right=.86, bottom=.1, top=.8)
    fig.text(.03, .935, "A  Publication volume is accelerating", fontsize=15, weight="bold", color=INK)
    fig.text(.065, .87, "Studies published per year; dashed line = 2010–2012 average", fontsize=10.5, color=MUTED)

    colors = [DARK if y >= 2020 else LIGHT for y in shown.index]
    ax.bar(shown.index, shown.values, width=.74, color=colors, zorder=3)
    ax.axhline(base, color="#5a5a5a", linestyle=(0, (4, 3)), linewidth=1.1, zorder=4)
    ax.text(2025.75, base, f"2010–2012\naverage\n{base:,.0f}", va="center", ha="left", fontsize=9.5, color="#4a4a4a")

    # 2020 onwards: bracket above the dark bars with the share of 2010-2025 studies they hold
    top = shown.max() + 520
    ax.plot([2019.63, 2019.63, 2025.37, 2025.37], [top - 120, top, top, top - 120], color=DARK, linewidth=1, zorder=4)
    ax.text(2022.5, top + 110, f"2020–2025: {share:.0f}% of studies published 2010–2025",
            ha="center", va="bottom", fontsize=10, color=DARK, weight="bold")

    ax.text(2025, shown.loc[2025] + 70, f"{shown.loc[2025]:,}", ha="center", va="bottom", fontsize=9.5, color=DARK)

    ax.set(xlim=(2009.4, 2025.6), ylim=(0, 6000))
    ax.set_xticks([2010, 2015, 2020, 2025])
    ax.yaxis.set_major_locator(MultipleLocator(1000))
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.grid(axis="y", color=GRID, linewidth=.7, zorder=0)
    for name, spine in ax.spines.items():
        spine.set_visible(name == "bottom")
        spine.set_color("#9a9a9a")
    ax.tick_params(axis="both", length=0, pad=6, colors="#555555")

    for ext in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"panel_a.{ext}", dpi=300 if ext == "png" else None, facecolor="white")
    plt.close(fig)

    note = (f"A: {int(shown.sum()):,} studies published 2010–2025. 2026 is not shown because the searches ran "
            f"27 July–3 August 2026, so the year is incomplete; its {int(counts.get(2026, 0)):,} studies are included "
            f"in all other totals (2020 onwards, including 2026: {100 * (years >= 2020).mean():.0f}% of all "
            f"{len(m):,} studies).")
    (OUT / "panel_a_note.txt").write_text(note + "\n", encoding="utf-8")
    print(note)


if __name__ == "__main__":
    main()
