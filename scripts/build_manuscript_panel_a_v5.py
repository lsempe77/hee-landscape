"""Manuscript Figure 2, panel 2a (v5, 1 Dec 2026): A2 from build_manuscript_panel_a_v3.py with Brian's comments:
label "2a"; the 2020-25 share is a short callout with a leader line, as in the original mockup, so the blue bars
carry the message instead of a label across them; the "2010-12 average 2,042" label is dropped and the value goes
in the subtitle; a light 2,000 gridline is added. Written to exports/manuscript_figure2_v2/.

Original v3 docstring: panel A: publication volume per year (HEE v3b, 56,349 studies).

v3 (1 Dec 2026): restyled from v2 (kept) for a cleaner look: rounded bars, one accent colour from 2020, no axis
lines, three faint gridlines, direct labels instead of the bracket (the "times 2010" callout was removed at the owner's request). Same data and rules
as v2: 2010-2025 only (searches ran 27 July - 3 August 2026, so 2026 is partial and explained in the note).

Writes exports/manuscript_overview_v3/panel_a.{png,svg,pdf}, panel_a_source.csv and panel_a_note.txt.

    python scripts/build_manuscript_panel_a_v3.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from hee_paths_v3b import read_master  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "exports" / "manuscript_figure2_v5" / "source_data"
FIG = "2"
LIGHT, ACCENT, INK, MUTED, GRID = "#d5dcea", "#2f5597", "#1a1a1a", "#7a7a7a", "#ececec"
YMAX = 5300


def rounded_bar(ax, x, h, w, color):
    """Bar with rounded top corners: one rounded box started below 0, so its bottom corners fall under the axis."""
    ax.add_patch(FancyBboxPatch((x - w / 2, -400), w, h + 400, boxstyle="round,pad=0,rounding_size=0.16",
                                mutation_aspect=900, linewidth=0, facecolor=color, zorder=3, clip_on=True))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    m = read_master()
    years = m["year"].astype(int)
    counts = years.value_counts().sort_index()
    shown = counts.loc[2010:2025]
    base = float(counts.loc[2010:2012].mean())
    share = 100 * int(shown.loc[2020:2025].sum()) / int(shown.sum())
    ratio = shown.loc[2025] / shown.loc[2010]
    shown.rename_axis("year").rename("studies").to_csv(OUT / "panel_a_source.csv")

    plt.rcParams.update({"font.family": "Arial", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    fig.subplots_adjust(left=.085, right=.985, bottom=.1, top=.78)
    fig.text(.025, .93, FIG + "a", fontsize=15, weight="bold", color=ACCENT)
    fig.text(.078, .93, "Publication volume is accelerating", fontsize=15, weight="bold", color=INK)
    fig.text(.078, .865, f"Studies published per year; dashed line = 2010–2012 average ({base:,.0f})",
             fontsize=10.5, color=MUTED)

    for y, v in shown.items():
        rounded_bar(ax, y, v, .62, ACCENT if y >= 2020 else LIGHT)

    ax.plot([2009.45, 2025.42], [base, base], color="#8c8c8c", linestyle=(0, (3, 3)), linewidth=1, zorder=4)

    ax.text(2025, shown.loc[2025] + 90, f"{shown.loc[2025]:,}", ha="center", va="bottom", fontsize=10.5,
            color=ACCENT, weight="bold")
    # mockup-style callout: short text above the light bars, thin curved leader to the first blue bar
    ax.annotate(f"2020–25: {share:.0f}%\nof all studies", xy=(2020, shown.loc[2020] + 80), xytext=(2017.2, 4650),
                ha="center", va="center", fontsize=9.5, color=ACCENT, weight="bold", linespacing=1.2,
                arrowprops=dict(arrowstyle="-", color="#6b6b6b", lw=.8, shrinkA=14, shrinkB=2,
                                connectionstyle="angle3,angleA=0,angleB=-90"))

    ax.set(xlim=(2009.45, 2025.55), ylim=(0, YMAX))
    ax.set_xticks([2010, 2015, 2020, 2025])
    ax.set_yticks([0, 2000, 4000])
    ax.set_yticklabels(["0", "2,000", "4,000"])
    for g in (2000, 4000):  # light gridlines behind the bars
        ax.plot([2009.45, 2025.55], [g, g], color=GRID, linewidth=.8, zorder=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis="both", length=0, pad=5, colors=MUTED, labelsize=9.5)

    for ext in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"panel_a.{ext}", dpi=300 if ext == "png" else None, facecolor="white")
    plt.close(fig)

    note = (f"A: {int(shown.sum()):,} studies published 2010–2025. 2026 is not shown because the searches ran "
            f"27 July–3 August 2026, so the year is incomplete; its {int(counts.get(2026, 0)):,} studies are included "
            f"in all other totals (2020 onwards, including 2026: {100 * (years >= 2020).mean():.0f}% of all "
            f"{len(m):,} studies).")
    (OUT / "panel_a_note.txt").write_text(note + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
