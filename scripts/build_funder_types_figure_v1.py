"""Site figure: funder types by income group at publication (HEE v3b, 1 Dec 2026).

Funder types were dropped from the v3 map by mistake and are restored at the SME's request (owner, 1 Dec 2026).
Reads exports/manuscript_v3b/funder_types_summary_v3b.json (scripts/classify_funder_types_v4.py, run with
HEE_BASE=v3b) and draws docs/figures/fig_funder_types_v1.svg / .png in the map's style (build_authorship_figures_v2
helpers). The gallery entry (title, summary, caption) is FUNDER_TYPES_FIGURE in docs/app.js.

    HEE_BASE=v3b python scripts/classify_funder_types_v4.py && python scripts/build_funder_types_figure_v1.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import build_authorship_figures_v2 as A  # noqa: E402

S = json.loads((A.ROOT / "exports" / "manuscript_v3b" / "funder_types_summary_v3b.json").read_text(encoding="utf-8"))
TYPES = ["Government and multilateral", "Academic and non-profit", "Private companies"]
ROWS = [("All with a funder", S["all"], "#8a8f99")] + [
    (g, S["by_income"][g], A.COLOR[g]) for g in A.GROUPS]


def main():
    fig = A.new_fig(14, 6.8)
    A.header(fig, "Who funds the evidence, by type of funder",
             "Share of studies with a recorded funder that name at least one funder of each type")
    for i, t in enumerate(TYPES):
        ax = fig.add_axes([.2 + i * .265, .22, .225, .54])
        A.tidy_axes(ax)
        for y, (label, d, col) in enumerate(ROWS):
            v = d[f"{t} %"]
            ax.barh(-y, v, height=.66, color=col, zorder=3)
            ax.text(v + 2, -y, f"{v:.0f}%", va="center", fontsize=12, color=A.INK)
        ax.set_xlim(0, 100)
        ax.set_xticks([0, 50, 100], ["0%", "50%", "100%"], fontsize=11, color=A.MUTED)
        ax.set_yticks([-y for y in range(len(ROWS))],
                      [f"{r[0]}\n(n = {r[1]['funded']:,})" if i == 0 else "" for r in ROWS], fontsize=12, color=A.INK)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color=A.GRID, zorder=0)
        ax.set_title(t, fontsize=14, fontweight="bold", color=A.INK, loc="left")
    A.footer(fig, f"{S['all']['funded']:,} of {S['publications']:,} studies name a funder in Crossref. Income rows: "
             "single-country studies, World Bank group in the publication year.\nA study can name several types, so "
             f"shares add to more than 100%; {S['all']['Unclassified %']:.0f}% name a funder no rule could classify.")
    print(A.save(fig, "fig_funder_types_v1"))


if __name__ == "__main__":
    main()
