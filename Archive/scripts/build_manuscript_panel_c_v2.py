"""Manuscript overview figure, panel C, v2 (1 Dec 2026): evaluation-type shares as lines instead of a stacked area.

Same data and rules as v1 (kept): original evaluations (HEE v3b), four types, 2010-2025. One line per type so each
type's trend reads directly (a stacked area only shows the bottom band's trend well); cost-utility highlighted,
others muted; end labels give "2010 -> 2025" values. Style matches panels A-C.

Writes exports/manuscript_overview_v4/panel_c_v2.{png,svg,pdf} (source data and note as panel_c_*).

    python scripts/build_manuscript_panel_c_v2.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from hee_paths_v3b import read_master  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "exports" / "manuscript_overview_v4"
TYPES = [("Cost-utility", "#2f5597", 2.8), ("Cost-effectiveness", "#7f93bd", 1.8),
         ("Cost-consequence", "#a3b1cf", 1.8), ("Cost-benefit", "#c3cbdd", 1.8)]
INK, MUTED, GRID = "#1a1a1a", "#7a7a7a", "#ececec"


def main():
    m = read_master()
    o = m[(m.review_type == "Not identified as a review") | (m.review_has_original_evaluation == "Yes")].copy()
    o["year"] = o.year.astype(int)
    o = o[o.year.between(2010, 2025)]
    tab = o.groupby(["year", "econ_eval_type"]).size().unstack(fill_value=0)[[t for t, _, _ in TYPES]]
    share = tab.div(tab.sum(axis=1), axis=0) * 100

    plt.rcParams.update({"font.family": "Arial", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    fig.subplots_adjust(left=.085, right=.74, bottom=.1, top=.78)
    fig.text(.03, .93, "C", fontsize=15, weight="bold", color="#2f5597")
    fig.text(.065, .93, "Cost-utility analyses hold a growing share", fontsize=15, weight="bold", color=INK)
    fig.text(.065, .865, "Share of economic evaluations by type, per year", fontsize=10.5, color=MUTED)

    for y in (25, 50):
        ax.plot([2010, 2025], [y, y], color=GRID, linewidth=.8, zorder=0)
    ends = {}
    for t, c, lw in TYPES[::-1]:
        s = share[t]
        ax.plot(s.index, s.values, color=c, linewidth=lw, solid_capstyle="round", solid_joinstyle="round", zorder=3)
        ax.scatter([2010, 2025], [s.loc[2010], s.loc[2025]], color=c, s=22 if t != "Cost-utility" else 34, zorder=4)
        ends[t] = s.loc[2025]
    # end labels, nudged apart where lines finish close together
    ys = sorted(((v, t) for t, v in ends.items()), reverse=True)
    placed = []
    for v, t in ys:
        y = v if not placed or placed[-1] - v >= 6 else placed[-1] - 6
        placed.append(y)
        c = dict((tt, cc) for tt, cc, _ in TYPES)[t]
        bold = t == "Cost-utility"
        ax.text(2025.9, y, f"{t}\n{share.loc[2010, t]:.0f}% → {v:.0f}%", va="center", ha="left", fontsize=8.5,
                color=c if bold else "#4a4a4a", weight="bold" if bold else "normal", linespacing=1.15, clip_on=False)

    ax.set(xlim=(2009.6, 2025.4), ylim=(0, 52))
    ax.set_xticks([2010, 2015, 2020, 2025])
    ax.set_yticks([0, 25, 50])
    ax.set_yticklabels(["0%", "25%", "50%"])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(axis="both", length=0, pad=5, colors=MUTED, labelsize=9.5)
    for ext in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"panel_c_v2.{ext}", dpi=300 if ext == "png" else None, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
