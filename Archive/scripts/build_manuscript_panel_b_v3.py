"""Manuscript overview figure, panel B, v3 (1 Dec 2026): v2 (kept) restyled as "progress bar" rows.

Each row: name above a thin rounded bar on a pale full-width track; share (bold) and count (muted) right-aligned on the
name line. Left: studies naming at least one country in each WHO region. Right: the 10 countries named by most studies,
coloured by current World Bank income group (Taiwan high income). Same counts as v1/v2 (HEE v3b, 56,349 studies).

Writes exports/manuscript_overview_v4/panel_b_v3.{png,svg,pdf} (source data and note as panel_b_v2_*).

    HEE_BASE=v3b python scripts/build_manuscript_panel_b_v3.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_manuscript_panel_b_v2 import COLORS, GROUPS, INCOME, NAMES, SHORT  # noqa: E402
from hee_paths_v3b import GEO_LONG_SITE, ROOT, read_master  # noqa: E402

OUT = ROOT / "exports" / "manuscript_overview_v4"
INK, MUTED, TRACK, REGION = "#1a1a1a", "#8a8a8a", "#eef1f6", "#7d8db0"


def pill(ax, x0, x1, y, color, z, lw=5.5):
    """Thin bar with round ends: a thick line with round caps (true semicircles whatever the axes' aspect)."""
    ax.plot([x0, x1], [y, y], color=color, linewidth=lw, solid_capstyle="round", zorder=z, clip_on=False)


def rows(ax, labels, values, colors, total, title, scale):
    """Rows of name / share + count / thin bar. Axes units: x 0-1 (bar width = value / scale), y = row index."""
    n = len(labels)
    ax.set_xlim(0, 1)
    ax.set_ylim(n - .35, -1.05)
    ax.axis("off")
    ax.text(0, -.95, title, fontsize=10, weight="bold", color=INK, va="center")
    for i, (lab, v, c) in enumerate(zip(labels, values, colors)):
        ax.text(0, i - .17, lab, fontsize=8.5, color=INK, va="center")
        ax.text(1, i - .17, f"{100 * v / total:.0f}%", fontsize=8.5, color=INK, weight="bold", va="center", ha="right")
        ax.text(.885, i - .17, f"{v:,}", fontsize=8, color=MUTED, va="center", ha="right")
        pill(ax, .006, .994, i + .22, TRACK, 2)
        pill(ax, .006, max(.006, .006 + (.988 * v / scale)), i + .22, c, 3)


def main():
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

    plt.rcParams.update({"font.family": "Arial", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig = plt.figure(figsize=(7.2, 4.6))
    fig.text(.03, .93, "B", fontsize=15, weight="bold", color="#2f5597")
    fig.text(.065, .93, "Look north for economic evidence (mostly)", fontsize=15, weight="bold", color=INK)
    fig.text(.065, .865, "Share of studies naming a country, by WHO region and for the 10 most-named countries",
             fontsize=10.5, color=MUTED)
    inc_h = [Line2D([], [], marker="o", linestyle="", markersize=6, markerfacecolor=COLORS[k], markeredgecolor="none",
                    label=k) for k in GROUPS]
    fig.legend(handles=inc_h, loc="center left", bbox_to_anchor=(.062, .8), ncol=4, frameon=False, fontsize=7.5,
               labelcolor="#4a4a4a", handletextpad=.25, columnspacing=1.0, borderaxespad=0, borderpad=0)

    scale = max(reg.max(), top.max()) * 1.0
    ax1 = fig.add_axes([.065, .1, .38, .62])
    rows(ax1, [SHORT[r] for r in reg.index], reg.values, [REGION] * len(reg), naming, "By WHO region", reg.max() * 1.08)
    ax2 = fig.add_axes([.555, .1, .41, .62])
    rows(ax2, [NAMES.get(c, c) for c in top.index], top.values,
         [COLORS[income.get(c, "High income")] for c in top.index], naming, "Top 10 countries", top.max() * 1.08)
    fig.text(.065, .035, f"Share of the {naming:,} studies that name a country (count in grey); a study can name several, "
             "so shares overlap.", fontsize=7.5, color=MUTED)

    for ext in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"panel_b_v3.{ext}", dpi=300 if ext == "png" else None, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
