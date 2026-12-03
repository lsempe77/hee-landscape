"""Manuscript overview figure, panel A in three chart styles (HEE v3b, 56,349 studies; 1 Dec 2026).

v4: the v3 panel (kept) redrawn as (1) a line with a soft area, (2) a lollipop chart and (3) thin columns with a
3-year average line, all with v3's frame (callout removed at the owner's request): title, subtitle, 2010-2012 average line and label,
2020-2025 share and the 2025 value. 2010-2025 only (searches ran 27 July - 3 August 2026, so 2026 is partial and
explained in the note).

Writes exports/manuscript_overview_v4/panel_a_{area,lollipop,columns}.{png,svg,pdf}, panel_a_source.csv and
panel_a_note.txt.

    python scripts/build_manuscript_panel_a_v4.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from hee_paths_v3b import read_master  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "exports" / "manuscript_overview_v4"
ACCENT, LIGHT, PALE, INK, MUTED, GRID, TREND = "#2f5597", "#9fb0cf", "#d5dcea", "#1a1a1a", "#7a7a7a", "#ececec", "#d9822b"
YMAX, XMIN, XMAX = 5300, 2009.45, 2026.6


def frame(d, base, share, ratio):
    plt.rcParams.update({"font.family": "Arial", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    fig.subplots_adjust(left=.085, right=.985, bottom=.1, top=.78)
    fig.text(.03, .93, "A", fontsize=15, weight="bold", color=ACCENT)
    fig.text(.065, .93, "Publication volume is accelerating", fontsize=15, weight="bold", color=INK)
    fig.text(.065, .865, "Studies published per year; dashed line = 2010–2012 average", fontsize=10.5, color=MUTED)
    ax.plot([XMIN, 2025.42], [base, base], color="#8c8c8c", linestyle=(0, (3, 3)), linewidth=1, zorder=4)
    ax.text(2025.55, base, "2010–12\naverage\n" + f"{base:,.0f}", fontsize=9, color="#6b6b6b", va="center",
            ha="left", linespacing=1.15, zorder=5)
    ax.plot([XMIN, XMAX], [4000, 4000], color=GRID, linewidth=.8, zorder=0)
    ax.text(2025, d.loc[2025] + 140, f"{d.loc[2025]:,}", ha="center", va="bottom", fontsize=10.5, color=ACCENT,
            weight="bold", zorder=6)
    ax.text(2021.9, 4520, f"2020–25: {share:.0f}% of studies", ha="center", va="bottom", fontsize=9.5,
            color=ACCENT, weight="bold", zorder=6)
    ax.set(xlim=(XMIN, XMAX), ylim=(0, YMAX))
    ax.set_xticks([2010, 2015, 2020, 2025])
    ax.set_yticks([0, 2000, 4000])
    ax.set_yticklabels(["0", "2,000", "4,000"])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis="both", length=0, pad=5, colors=MUTED, labelsize=9.5)
    return fig, ax


def area(ax, d):
    early, late = d.loc[:2020], d.loc[2020:]
    ax.fill_between(early.index, early.values, color=ACCENT, alpha=.10, linewidth=0, zorder=2)
    ax.fill_between(late.index, late.values, color=ACCENT, alpha=.24, linewidth=0, zorder=2)
    ax.plot(d.index, d.values, color=ACCENT, linewidth=2.6, solid_capstyle="round", zorder=3)
    ax.scatter([2025], [d.loc[2025]], color=ACCENT, s=42, zorder=5)
    ax.scatter([2010], [d.loc[2010]], color="white", edgecolor=ACCENT, linewidth=1.8, s=42, zorder=5)


def lollipop(ax, d):
    for y, v in d.items():
        c = ACCENT if y >= 2020 else LIGHT
        ax.plot([y, y], [0, v], color=c, linewidth=2.2, solid_capstyle="butt", zorder=3)
        ax.scatter([y], [v], color=c, s=62, zorder=5)


def columns(ax, d):
    ax.bar(d.index, d.values, width=.36, color=[ACCENT if y >= 2020 else PALE for y in d.index], zorder=3)
    roll = d.rolling(3, center=True, min_periods=1).mean()
    ax.plot(roll.index, roll.values, color=TREND, linewidth=2.2, solid_capstyle="round", zorder=4)
    ax.text(2014.2, roll.loc[2014] + 420, "3-year average", color=TREND, fontsize=9.5, ha="center", zorder=6)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    m = read_master()
    years = m["year"].astype(int)
    counts = years.value_counts().sort_index()
    d = counts.loc[2010:2025]
    base = float(counts.loc[2010:2012].mean())
    share = 100 * int(d.loc[2020:2025].sum()) / int(d.sum())
    ratio = d.loc[2025] / d.loc[2010]
    d.rename_axis("year").rename("studies").to_csv(OUT / "panel_a_source.csv")
    for name, draw in (("area", area), ("lollipop", lollipop), ("columns", columns)):
        fig, ax = frame(d, base, share, ratio)
        draw(ax, d)
        for ext in ("png", "svg", "pdf"):
            fig.savefig(OUT / f"panel_a_{name}.{ext}", dpi=300 if ext == "png" else None, facecolor="white")
        plt.close(fig)
    note = (f"A: {int(d.sum()):,} studies published 2010–2025. 2026 is not shown because the searches ran "
            f"27 July–3 August 2026, so the year is incomplete; its {int(counts.get(2026, 0)):,} studies are included "
            f"in all other totals (2020 onwards, including 2026: {100 * (years >= 2020).mean():.0f}% of all "
            f"{len(m):,} studies).")
    (OUT / "panel_a_note.txt").write_text(note + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
