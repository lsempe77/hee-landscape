"""Manuscript overview figure, panel D, v2 (1 Dec 2026): dumbbell chart instead of v1's slope chart (kept).

Same data and rules as v1 (manuscript rules: World Bank group in the publication year, no carrying forward):
share of all studies published in 2010 and in 2025 that name at least one country in each income group, plus any
low- or middle-income setting. Rows: 2010 dot (pale) -> 2025 dot (income colour), change in percentage points from the
shown (rounded) shares. Style matches panel C v3.

Writes exports/manuscript_overview_v4/panel_d_v2.{png,svg,pdf} (source data and note as panel_d_*).

    HEE_BASE=v3b python scripts/build_manuscript_panel_d_v2.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hee_paths_v3b import ROOT  # noqa: E402

OUT = ROOT / "exports" / "manuscript_overview_v4"
ROWS = ["High income", "Any low- or middle-income", "Upper middle income", "Lower middle income", "Low income"]
LABEL = {"Any low- or middle-income": "Any low- or middle-\nincome setting", "Upper middle income": "– Upper middle income",
         "Lower middle income": "– Lower middle income", "Low income": "– Low income"}
COLORS = {"High income": "#2f5597", "Upper middle income": "#62A89B", "Lower middle income": "#D6B264",
          "Low income": "#D98F7A", "Any low- or middle-income": "#4a4a4a"}
PALE, INK, MUTED, GRID = "#cfd5df", "#1a1a1a", "#7a7a7a", "#ececec"


def main():
    import subprocess
    # the numbers come from v1's source file; rebuild it first so both versions use the same calculation
    subprocess.run([sys.executable, str(Path(__file__).with_name("build_manuscript_panel_d_v1.py"))], check=True,
                   capture_output=True)
    d = pd.read_csv(OUT / "panel_d_source.csv")
    sh = d.pivot(index="group", columns="year", values="share").reindex(ROWS)
    n0, n1 = int(d[d.year == 2010].all_studies.iloc[0]), int(d[d.year == 2025].all_studies.iloc[0])
    r0 = sh[2010].map(lambda v: int(f"{v:.0f}"))
    r1 = sh[2025].map(lambda v: int(f"{v:.0f}"))

    plt.rcParams.update({"font.family": "Arial", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    fig.subplots_adjust(left=.27, right=.84, bottom=.15, top=.7)
    fig.text(.03, .93, "D", fontsize=15, weight="bold", color="#2f5597")
    fig.text(.065, .93, "The L&MICs’ share has doubled, mostly in upper-middle-income settings", fontsize=13.5,
             weight="bold", color=INK)
    fig.text(.065, .865, "Share of all studies published in 2010 and 2025 that focus on each income setting",
             fontsize=10.5, color=MUTED)
    fig.text(.065, .79, "●", fontsize=11, color=PALE, va="center")
    fig.text(.085, .79, "2010", fontsize=8.5, color="#4a4a4a", va="center")
    fig.text(.15, .79, "●", fontsize=11, color="#7a7a7a", va="center")
    fig.text(.17, .79, "2025 (income colour)", fontsize=8.5, color="#4a4a4a", va="center")

    n = len(ROWS)
    ys = {k: n - 1 - i + (.35 if k == "High income" else 0) for i, k in enumerate(ROWS)}  # gap after high income
    for x in (0, 25, 50):
        ax.plot([x, x], [-.6, n - .05], color=GRID, linewidth=.8, zorder=0)
    ax.plot([-6, 56], [ys["High income"] - .68] * 2, color="#dddddd", linewidth=.8, zorder=0)
    ax.plot([-6, 56], [ys["Any low- or middle-income"] - .5] * 2, color="#dddddd", linewidth=.8, zorder=0)  # total | parts
    for k in ROWS:
        y, a, b, c = ys[k], sh.loc[k, 2010], sh.loc[k, 2025], COLORS[k]
        hi = k in ("Upper middle income", "Any low- or middle-income")
        if abs(b - a) > 1.2:
            ax.annotate("", xy=(b - (.9 if b > a else -.9), y), xytext=(a, y),
                        arrowprops=dict(arrowstyle="-|>", color=c, lw=2.4 if hi else 1.6, mutation_scale=9,
                                        shrinkA=4, shrinkB=0), zorder=2)
        else:
            ax.plot([a, b], [y, y], color=c, lw=1.6, zorder=2)
        ax.scatter([a], [y], s=70, color=PALE, zorder=3)
        ax.scatter([b], [y], s=95 if hi else 75, color=c, zorder=4)
        lo, up = (r0[k], r1[k]) if a <= b else (r1[k], r0[k])
        ax.text(min(a, b) - 1.6, y, f"{lo}%", ha="right", va="center", fontsize=8.5, color=MUTED)
        ax.text(max(a, b) + 1.6, y, f"{up}%", ha="left", va="center", fontsize=8.5, color=MUTED)
        ch = r1[k] - r0[k]
        unit = "pt" if abs(ch) == 1 else "pts"
        txt = "no change" if ch == 0 else f"{'+' if ch > 0 else '−'}{abs(ch)} {unit}"
        ax.text(60, y, txt, ha="left", va="center",
                fontsize=10, color=c if hi else "#4a4a4a", weight="bold" if hi else "normal", clip_on=False)
    ax.set_yticks([ys[k] for k in ROWS])
    ax.set_yticklabels([LABEL.get(k, k) for k in ROWS])
    ax.tick_params(axis="both", length=0, pad=6, labelsize=9.5)
    ax.tick_params(axis="x", colors=MUTED)
    for lab, k in zip(ax.get_yticklabels(), ROWS):
        lab.set_color(INK)
        lab.set_fontsize(10)
        if k in ("Upper middle income", "Any low- or middle-income"):
            lab.set_weight("bold")
        if k.startswith("Any"):
            lab.set_style("italic")
    ax.set(xlim=(-6, 56), ylim=(-.6, n - .05))
    ax.set_xticks([0, 25, 50])
    ax.set_xticklabels(["0%", "25%", "50%"])
    ax.text(60, n + .02, "Change", ha="left", va="bottom", fontsize=8.5, color=MUTED, clip_on=False)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.text(.065, .015, f"All studies published that year ({n0:,} in 2010, {n1:,} in 2025). A study naming countries in "
             "several groups counts in each;\nstudies naming no country are in no group, so shares do not add up to "
             "100%. Change in percentage points.", fontsize=7.5, color=MUTED, linespacing=1.3)
    for ext in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"panel_d_v2.{ext}", dpi=300 if ext == "png" else None, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
