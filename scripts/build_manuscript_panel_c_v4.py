"""Manuscript Figure 2, panel 2c (v4, 1 Dec 2026): C1 from build_manuscript_panel_c_v1.py with Brian's comments
(label "2c", y axis every 25%); written to exports/manuscript_figure2_v2/.

Original v1 docstring: panel C: share of evaluation types per year (HEE v3b, 56,349 studies; 1 Dec 2026).

Manuscript definition: original evaluations (not a review, or a review that also reports its own evaluation; standalone
reviews have no type), four types, 2010-2025 (2026 partial, as panel A). 100% stacked area, cost-utility at the
bottom in the accent colour so its growth reads directly (manuscript: 37% in 2010 to 46% in 2025); direct labels at
the right edge instead of a legend. Style matches panel A v3/v4.

Writes exports/manuscript_overview_v4/panel_c.{png,svg,pdf}, panel_c_source.csv and panel_c_note.txt.

    python scripts/build_manuscript_panel_c_v1.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from hee_paths_v3b import read_master  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "exports" / "manuscript_figure2_v5" / "source_data"
FIG = "2"
TYPES = [("Cost-utility", "Cost-utility", "#2f5597"), ("Cost-effectiveness", "Cost-effectiveness", "#8fa3c8"),
         ("Cost-consequence", "Cost-consequence", "#c3cde0"), ("Cost-benefit", "Cost-benefit", "#e3e8f1")]
INK, MUTED = "#1a1a1a", "#7a7a7a"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    m = read_master()
    o = m[(m.review_type == "Not identified as a review") | (m.review_has_original_evaluation == "Yes")].copy()
    o["year"] = o.year.astype(int)
    o = o[o.year.between(2010, 2025)]
    tab = o.groupby(["year", "econ_eval_type"]).size().unstack(fill_value=0)[[t for t, _, _ in TYPES]]
    share = tab.div(tab.sum(axis=1), axis=0) * 100
    pd_out = share.round(2).assign(evaluations=tab.sum(axis=1))
    pd_out.to_csv(OUT / "panel_c_source.csv")

    plt.rcParams.update({"font.family": "Arial", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    fig.subplots_adjust(left=.085, right=.81, bottom=.1, top=.78)
    fig.text(.025, .93, FIG + "c", fontsize=15, weight="bold", color="#2f5597")
    fig.text(.078, .93, "Cost-utility analyses hold a growing share", fontsize=15, weight="bold", color=INK)
    fig.text(.078, .865, "Share of economic evaluations by type, per year", fontsize=10.5, color=MUTED)

    yrs = share.index.values
    ax.stackplot(yrs, *[share[t].values for t, _, _ in TYPES], colors=[c for _, _, c in TYPES],
                 edgecolor="white", linewidth=.8, zorder=2)
    # direct labels at the right edge, centred in each band (2025)
    bottom = 0
    for t, label, c in TYPES:
        v = share.loc[2025, t]
        ax.text(2025.35, bottom + v / 2, label + "\n" + f"{v:.0f}%", va="center", ha="left", fontsize=8.5,
                linespacing=1.15,
                color=c if t == "Cost-utility" else "#4a4a4a", weight="bold" if t == "Cost-utility" else "normal")
        bottom += v
    # cost-utility start and end values inside its band
    cu0, cu1 = share.loc[2010, "Cost-utility"], share.loc[2025, "Cost-utility"]
    ax.text(2010.3, cu0 / 2, f"{cu0:.0f}%", va="center", ha="left", fontsize=10, color="white", weight="bold")

    ax.set(xlim=(2010, 2025), ylim=(0, 100))
    ax.set_xticks([2010, 2015, 2020, 2025])
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(axis="both", length=0, pad=5, colors=MUTED, labelsize=9.5)

    for ext in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"panel_c.{ext}", dpi=300 if ext == "png" else None, facecolor="white")
    plt.close(fig)
    note = (f"C: {int(tab.sum().sum()):,} original economic evaluations published 2010–2025 (reviews that report no "
            f"evaluation of their own have no type and are left out; 2026 is partial and not shown). Cost-utility "
            f"analyses rose from {cu0:.0f}% of evaluations in 2010 to {cu1:.0f}% in 2025; cost-effectiveness analyses "
            f"reporting QALYs or DALYs are counted as cost-utility.")
    (OUT / "panel_c_note.txt").write_text(note + "\n", encoding="utf-8")
    print(note)


if __name__ == "__main__":
    main()
