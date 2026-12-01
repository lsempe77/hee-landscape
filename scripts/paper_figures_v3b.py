"""Redraw manuscript Figures 3, 4 and 5 on the HEE v3b base (1 Dec 2026), in the draft's layout and colours.

The draft's figures were drawn outside this repo; these copies reproduce their layout (panels, labels, colours, notes)
from the same numbers as the text (scripts/manuscript_numbers_v3b.py, hee_country_base_v3.py). Run with
HEE_BASE=v3b. Writes exports/manuscript_v3b/figures/fig3_income_v3b.png, fig4_topics_v3b.png, fig5_burden_v3b.png.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hee_paths_v3 as P  # noqa: E402
import hee_country_base_v3 as CB  # noqa: E402

OUT = P.ROOT / "exports" / "manuscript_v3b" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
N = json.loads((P.ROOT / "exports" / "manuscript_v3b" / f"numbers_{P.BASE}.json").read_text(encoding="utf-8"))
INC = ["Low income", "Lower middle income", "Upper middle income", "High income"]
COL = ["#b65d43", "#c18b28", "#368b74", "#416b9b"]
LMIC, HIC = "#b65d43", "#416b9b"
DPI = 200


def axstyle(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def fig3():
    fig, axs = plt.subplots(1, 3, figsize=(2169 / DPI, 847 / DPI), dpi=DPI)
    a = [N["by_income"][g]["n"] / 1000 for g in INC]
    b = [N["country_by_income"][g]["per_10m"] for g in INC]
    c = [N["country_by_income"][g]["ratio"] for g in INC]
    specs = [(a, "A  Single-country publications", "Publications (thousands)", "{:.1f}", 33, [0, 10, 20, 30]),
             (b, "B  Publications per population", "Publications per 10 million people", "{:.1f}", 270,
              [0, 50, 100, 150, 200, 250]),
             (c, "C  Research relative to burden", "Research share / DALY share", "{:.2f}", 5.35, [0, 1, 2, 3, 4, 5])]
    for i, (ax, (v, title, xl, fmt, xmax, ticks)) in enumerate(zip(axs, specs)):
        y = range(len(INC))[::-1]
        ax.barh(list(y), v, color=COL, height=0.6, zorder=2)
        for yy, vv in zip(y, v):
            ax.text(vv + xmax * 0.02, yy, fmt.format(vv), va="center", fontsize=7)
        ax.set_xlim(0, xmax)
        ax.set_xticks(ticks)
        ax.set_yticks(list(y))
        ax.set_yticklabels(INC if i == 0 else [""] * 4, fontsize=8.5)
        ax.set_xlabel(xl, fontsize=7.5)
        ax.tick_params(axis="x", labelsize=8.5)
        ax.set_title(title, fontsize=9.5, fontweight="bold", loc="left")
        ax.grid(axis="x", color="#eeeeee", zorder=0)
        axstyle(ax)
        if i == 2:
            ax.axvline(1, color="#555555", ls="--", lw=0.8, zorder=3)
    fig.text(0.155, 0.075, f"A: income at publication (n = {N['single_classified']:,}). B–C: current income; 154 countries "
             f"≥1 million people;\n{N['country_pairs']:,} publication–country counts. Population: supplied snapshot; "
             "burden: GBD 2023.", fontsize=7.5, va="top")
    fig.subplots_adjust(left=0.155, right=0.98, top=0.93, bottom=0.25, wspace=0.25)
    fig.savefig(OUT / "fig3_income_v3b.png", facecolor="white")
    plt.close(fig)


def topic_table():
    rd = lambda p, **kw: pd.read_csv(p, dtype=str, keep_default_na=False, **kw)
    m = rd(P.MASTER_SITE)
    m = m[(m.is_eligible == "TRUE") & (m.is_duplicate == "FALSE") & (m.geo_scope == "single_country")
          & m.income_group_pubyear.isin(INC)]
    tm = rd(P.TOPIC_MAP)
    st = m.merge(tm, on="record_id")
    st = st[st.cluster != "-1"]
    st["hic"] = st.income_group_pubyear == "High income"
    t = st.groupby("cluster").agg(n=("hic", "size"), hic=("hic", "sum"))
    t = t[t.n >= 30]
    t["hic_share"] = t.hic / t.n
    lab = rd(P.TOPIC_LABELS)
    names = {c: "; ".join([w.strip() for w in l.split("/")][:2]) for c, l in zip(lab.cluster, lab.label)}
    t["label"] = [names.get(c, c) for c in t.index]
    return t, st.hic.mean()


def fig4():
    t, base = topic_table()
    fig, axs = plt.subplots(2, 1, figsize=(1768 / DPI, 1965 / DPI), dpi=DPI)
    for ax, (title, col, share, ref) in zip(axs, [
            ("A  Topics with the highest high-income share", HIC, t.hic_share, base),
            ("B  Topics with the highest low- and middle-income share", LMIC, 1 - t.hic_share, 1 - base)]):
        top = share.sort_values(ascending=False).head(12)[::-1]
        lbl = [f"{t.loc[c, 'label']}  (n = {int(t.loc[c, 'n']):,})" for c in top.index]
        ax.barh(range(len(top)), top.values * 100, color=col, height=0.65)
        for i, v in enumerate(top.values):
            ax.text(v * 100 + 1, i, f"{v * 100:.0f}%", va="center", fontsize=7.5)
        ax.axvline(ref * 100, color="#555555", ls="--", lw=0.8)
        ax.set_yticks(range(len(top)))
        ax.set_yticklabels(lbl, fontsize=7.5)
        ax.set_xlim(0, 112)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=8.5)
        ax.set_title(title, fontsize=10, fontweight="bold", loc="left")
        axstyle(ax)
    fig.subplots_adjust(left=0.335, right=0.985, top=0.975, bottom=0.03, hspace=0.18)
    fig.savefig(OUT / "fig4_topics_v3b.png", facecolor="white")
    plt.close(fig)


def fig5():
    r = CB.research_vs_burden_by_cause()
    causes = [c for c in r["lmic"]["causes"] if r["lmic"]["ratio"].get(c) and r["hic"]["ratio"].get(c)]
    causes.sort(key=lambda c: r["lmic"]["ratio"][c])
    fig, ax = plt.subplots(figsize=(1817 / DPI, 1530 / DPI), dpi=DPI)
    ax.axvspan(0.03, 1, color="#f4f0e9", zorder=0)
    for i, c in enumerate(causes):
        lo, hi = r["lmic"]["ratio"][c], r["hic"]["ratio"][c]
        ax.plot([lo, hi], [i, i], color="#c4c4c4", lw=1.2, zorder=1)
        ax.scatter([lo], [i], color=LMIC, s=28, zorder=3)
        ax.scatter([hi], [i], color=HIC, s=28, zorder=3)
    ax.axvline(1, color="#777777", ls="--", lw=0.9)
    ax.set_xscale("log")
    ax.set_xlim(0.03, 14)
    ax.set_xticks([0.03, 0.1, 0.3, 1, 3, 10])
    ax.set_xticklabels(["0.03", "0.1", "0.3", "1", "3", "10"], fontsize=8.5)
    ax.set_yticks(range(len(causes)))
    ax.set_yticklabels(causes, fontsize=8)
    ax.set_ylim(-1, len(causes))
    ax.set_xlabel("Research share / DALY share (log scale; 1 = proportional)", fontsize=8.5)
    ax.scatter([], [], color=LMIC, label="Low- and middle-income")
    ax.scatter([], [], color=HIC, label="High-income")
    ax.legend(loc="lower center", bbox_to_anchor=(0.55, 1.0), ncol=2, frameon=False, fontsize=8)
    axstyle(ax)
    fig.subplots_adjust(left=0.32, right=0.99, top=0.94, bottom=0.075)
    fig.savefig(OUT / "fig5_burden_v3b.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    fig3()
    fig4()
    fig5()
    print("wrote", OUT)
