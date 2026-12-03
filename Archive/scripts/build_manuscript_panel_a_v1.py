"""Build manuscript panel A from the cleaned v3b base; omit partial 2026."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, StrMethodFormatter
from hee_paths_v3b import read_master

OUT = Path(__file__).resolve().parents[1] / "exports" / "manuscript_overview_v1"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    master = read_master()
    master["year"] = master["year"].astype(int)
    counts = master.groupby("year").size().reindex(range(2010, 2026), fill_value=0)
    baseline = float(counts.loc[2010:2012].mean())
    counts.rename_axis("year").rename("studies").to_csv(OUT / "panel_a_source.csv")
    plt.rcParams.update({"font.family": "Arial", "font.size": 11,
                         "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    fig.subplots_adjust(left=.105, right=.98, bottom=.13, top=.77)
    fig.text(.03, .94, "A  Publication volume is accelerating", fontsize=16, weight="bold")
    fig.text(.105, .867, "Studies published per year; dashed line = 2010–2012 average",
             fontsize=10.5, color="#606060")
    ax.bar(counts.index, counts.values, width=.76, color="#4c6d9b", zorder=3)
    ax.axhline(baseline, color="#626262", linestyle=(0, (4, 3)), linewidth=1.2, zorder=4)
    ax.text(2010, baseline + 110, f"2010–2012 average: {baseline:,.0f}",
            fontsize=10, color="#505050", bbox=dict(facecolor="white", edgecolor="none", pad=2), zorder=5)
    ax.set(xlim=(2009.35, 2025.7), ylim=(0, 5300))
    ax.set_xticks([2010, 2013, 2016, 2019, 2022, 2025])
    ax.yaxis.set_major_locator(MultipleLocator(1000))
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.grid(axis="y", color="#e5e5e5", linewidth=.7, zorder=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis="both", length=0, pad=7, colors="#555555")
    ax.text(2025, counts.loc[2025] + 120, f"{counts.loc[2025]:,}",
            ha="center", fontsize=11, weight="bold", color="#344e73")
    for ext in ("png", "pdf", "svg"):
        fig.savefig(OUT / f"panel_a.{ext}", dpi=300, facecolor="white")
    plt.close(fig)
    (OUT / "panel_a_caption.txt").write_text(
        "Panel A shows studies published annually from 2010 to 2025. "
        "The dashed line marks the 2010–2012 annual average. "
        "Studies published in 2026 are omitted because ascertainment is incomplete; "
        "literature searches ended in August 2026.\n", encoding="utf-8")
    (OUT / "panel_a_provenance.json").write_text(json.dumps({
        "base": "v3b", "base_studies": len(master), "displayed_studies": int(counts.sum()),
        "period": [2010, 2025], "baseline": baseline,
        "omitted_2026": int((master.year == 2026).sum())}, indent=2), encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
