"""Manuscript overview figure, panel C, v3 (1 Dec 2026): dumbbell chart, 2010-2012 vs 2023-2025.

Same base as v1/v2 (kept): original evaluations (HEE v3b), four types. Each row compares a type's pooled share in
2010-2012 with 2023-2025 (3-year periods smooth single-year blips such as 2011), with the change in percentage points between the shown (rounded) shares.
Rows ordered by change; cost-utility highlighted. Style matches panels A-C.

Writes exports/manuscript_overview_v4/panel_c_v3.{png,svg,pdf} and panel_c_v3_source.csv.

    python scripts/build_manuscript_panel_c_v3.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from hee_paths_v3b import read_master  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "exports" / "manuscript_overview_v4"
TYPES = ["Cost-utility", "Cost-effectiveness", "Cost-consequence", "Cost-benefit"]
ACCENT, PALE, MID, INK, MUTED, GRID = "#2f5597", "#c3cde0", "#7f93bd", "#1a1a1a", "#7a7a7a", "#ececec"
EARLY, LATE = (2010, 2012), (2023, 2025)


def main():
    m = read_master()
    o = m[(m.review_type == "Not identified as a review") | (m.review_has_original_evaluation == "Yes")].copy()
    o["year"] = o.year.astype(int)

    def shares(a, b):
        p = o[o.year.between(a, b) & o.econ_eval_type.isin(TYPES)]
        return (p.econ_eval_type.value_counts(normalize=True) * 100).reindex(TYPES), len(p)

    s0, n0 = shares(*EARLY)
    s1, n1 = shares(*LATE)
    d = pd.DataFrame({"early": s0, "late": s1})
    # change between the shares as shown (whole percents), so the labels always add up for the reader
    d["change"] = d.late.map(lambda v: int(f"{v:.0f}")) - d.early.map(lambda v: int(f"{v:.0f}"))
    d = d.sort_values("change", ascending=False)
    d.round(2).assign(n_early=n0, n_late=n1).to_csv(OUT / "panel_c_v3_source.csv")

    plt.rcParams.update({"font.family": "Arial", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    fig.subplots_adjust(left=.22, right=.86, bottom=.12, top=.7)
    fig.text(.03, .93, "C", fontsize=15, weight="bold", color=ACCENT)
    fig.text(.065, .93, "Cost-utility analyses hold a growing share", fontsize=15, weight="bold", color=INK)
    fig.text(.065, .865, "Share of economic evaluations by type, 2010–2012 vs 2023–2025", fontsize=10.5, color=MUTED)
    # legend for the two dots
    fig.text(.065, .79, "●", fontsize=11, color=PALE, va="center")
    fig.text(.085, .79, "2010–2012", fontsize=8.5, color="#4a4a4a", va="center")
    fig.text(.19, .79, "●", fontsize=11, color=MID, va="center")
    fig.text(.21, .79, "2023–2025", fontsize=8.5, color="#4a4a4a", va="center")

    for x in (0, 25, 50):
        ax.plot([x, x], [-.6, len(d) - .4], color=GRID, linewidth=.8, zorder=0)
    for i, (t, r) in enumerate(d.iterrows()):
        y = len(d) - 1 - i
        hi = t == "Cost-utility"
        late_c = ACCENT if hi else MID
        ax.annotate("", xy=(r.late - (.9 if r.change > 0 else -.9), y), xytext=(r.early, y),
                    arrowprops=dict(arrowstyle="-|>", color=late_c, lw=2.4 if hi else 1.6, mutation_scale=9,
                                    shrinkA=4, shrinkB=0), zorder=2)
        ax.scatter([r.early], [y], s=70, color=PALE, zorder=3)
        ax.scatter([r.late], [y], s=95 if hi else 70, color=late_c, zorder=4)
        ax.text(min(r.early, r.late) - 1.6, y, f"{min(r.early, r.late):.0f}%", ha="right", va="center", fontsize=8.5,
                color=MUTED)
        ax.text(max(r.early, r.late) + 1.6, y, f"{max(r.early, r.late):.0f}%", ha="left", va="center", fontsize=8.5,
                color=MUTED)
        sign = "+" if r.change >= 0 else "−"
        pts = f"{abs(r.change):.0f}"
        ax.text(58, y, f"{sign}{pts} {'pt' if pts == '1' else 'pts'}", ha="left", va="center", fontsize=10,
                color=late_c if hi else "#4a4a4a", weight="bold" if hi else "normal", clip_on=False)
    ax.set_yticks(range(len(d)))
    ax.set_yticklabels(list(d.index)[::-1], fontsize=10)
    for lab in ax.get_yticklabels():
        lab.set_color(ACCENT if lab.get_text() == "Cost-utility" else INK)
        lab.set_weight("bold" if lab.get_text() == "Cost-utility" else "normal")
    ax.set(xlim=(0, 56), ylim=(-.6, len(d) - .4))
    ax.set_xticks([0, 25, 50])
    ax.set_xticklabels(["0%", "25%", "50%"])
    ax.text(58, len(d) - .35, "Change", ha="left", va="bottom", fontsize=8.5, color=MUTED, clip_on=False)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(axis="both", length=0, pad=6, labelsize=9.5)
    ax.tick_params(axis="x", colors=MUTED)
    for lab in ax.get_yticklabels():
        lab.set_fontsize(10)
        lab.set_color(ACCENT if lab.get_text() == "Cost-utility" else INK)
    fig.text(.065, .03, f"Pooled shares of {n0:,} original evaluations published 2010–2012 and {n1:,} published "
             "2023–2025; change in percentage points.", fontsize=7.5, color=MUTED)
    for ext in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"panel_c_v3.{ext}", dpi=300 if ext == "png" else None, facecolor="white")
    plt.close(fig)
    print(d.round(1))


if __name__ == "__main__":
    main()
