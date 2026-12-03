"""Draft Figure 4 for team discussion: one PNG per cause-set version (16 = main, 22 = all level-2).

Reads exports/figure4_v1/ (written by build_figure4_data_v1.py). Draft styling, not the final manuscript figure.

Usage:  python scripts/plot_figure4_v1.py
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_figure4_data_v1 import POOL_LABEL, PAPER  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(ROOT, "exports", "figure4_v1")
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e3e3e3"
POOL_COL = {"low_lowermiddle": "#f47230", "uppermiddle_high": "#257de0"}
SCEN = {"observed": ("Observed", INK), "research_fixed": ("Research fixed at 2010 (only DALYs change)", "#00b894"),
        "dalys_fixed": ("DALYs fixed at 2010 (only research changes)", "#e24d8b")}
SET_NAME = {"16": "16 GBD level-2 causes (as in the source paper)",
            "22": "All 22 GBD level-2 causes (sensitivity)"}


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelcolor=INK, labelsize=8.5)
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def draw(v, summ):
    a = pd.read_csv(os.path.join(EXP, f"panel_a_ratio_{v}.csv"))
    k = pd.read_csv(os.path.join(EXP, f"kld_annual_{v}.csv"))
    sv = summ["versions"][v]
    fig = plt.figure(figsize=(15, 8.4))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1], height_ratios=[1, 1], hspace=0.32, wspace=0.42,
                          left=0.2, right=0.97, top=0.84, bottom=0.27)
    fig.text(0.015, 0.965, "Health economic evidence", fontsize=10, color=INK2, weight="bold")
    fig.text(0.015, 0.925, "Does research align with disease burden? Research shares and trends in alignment over time",
             fontsize=14, color=INK, weight="bold")
    fig.text(0.015, 0.89, f"DRAFT for team discussion · Version: {SET_NAME[v]} · v3b base (56,349)",
             fontsize=9.5, color="#b3261e")

    # 4a
    ax = fig.add_subplot(gs[:, 0])
    piv = a.pivot(index="cause", columns="pool", values="ratio").sort_values("low_lowermiddle")
    y = range(len(piv))
    for pool, col in POOL_COL.items():
        ax.scatter(piv[pool], y, s=46, color=col, edgecolor="white", linewidth=1.2, zorder=3,
                   label=POOL_LABEL[pool])
    for i, (_, r) in enumerate(piv.iterrows()):
        ax.plot([r.min(), r.max()], [i, i], color=GRID, lw=1.6, zorder=2)
    ax.axvline(1, color=INK2, lw=1, ls="--", zorder=1)
    ax.set_xscale("log")
    ax.set_xticks([0.05, 0.1, 0.25, 0.5, 1, 2, 4, 8])
    ax.set_xticklabels(["0.05", "0.1", "0.25", "0.5", "1", "2", "4", "8"])
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xlim(0.05, 10)
    ax.set_yticks(list(y))
    ax.set_yticklabels(piv.index, fontsize=8.5)
    style(ax)
    ax.grid(axis="y", visible=False)
    ax.set_title("a. Research share relative to disease burden, by income group", loc="left", fontsize=10.5,
                 color=INK, weight="bold")
    ax.set_xlabel("Average research share divided by average DALY share, 2010–2023 (log scale)", fontsize=8.5,
                  color=INK)
    ax.text(1.05, len(piv) - 0.45, "research proportional to burden", fontsize=7.5, color=INK2)
    ax.set_ylim(-0.7, len(piv) - 0.2)
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.085), ncol=2, fontsize=8, frameon=False)

    # 4b
    ax = fig.add_subplot(gs[0, 1])
    ax.axvspan(2019.5, 2023.4, color="#f3f3f3", zorder=0)
    ax.text(2019.65, 0.012, "COVID-19 years", fontsize=7.5, color=INK2)
    ax.plot(k.year, k.kld_observed, color=INK, lw=2, marker="o", ms=4, label="Observed")
    ax.plot(k.year, k.kld_observed_bias_adj, color=INK2, lw=1.2, ls=":",
            label="Observed minus small-sample bias")
    if v == "16":
        ax.scatter([2021], [PAPER["kld_2021"]], marker="D", s=40, color="#f2a600", edgecolor=INK, lw=0.6, zorder=4,
                   label="Source paper, all health research, 2021 (0.18)")
    ax.set_ylim(0, max(0.3, k.kld_observed.max() * 1.15))
    ax.set_xticks(range(2010, 2024, 2))
    style(ax)
    ax.set_title("b. Divergence between research and disease burden", loc="left", fontsize=10.5, color=INK,
                 weight="bold")
    ax.set_ylabel("KL divergence (0 = aligned)", fontsize=8.5, color=INK)
    ax.legend(fontsize=7.5, frameon=False, loc="lower left")

    # 4c
    ax = fig.add_subplot(gs[1, 1])
    kk = k[k.year <= 2019]
    for key, (lab, col) in SCEN.items():
        end = kk[f"chg_{key}_pct"].iloc[-1]
        ax.plot(kk.year, kk[f"chg_{key}_pct"], color=col, lw=2, marker="o", ms=3.5, label=f"{lab}: {end:+.0f}% by 2019")
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xlim(2009.6, 2019.4)
    ax.set_xticks(range(2010, 2020, 1))
    ax.tick_params(axis="x", labelsize=7.5)
    style(ax)
    ax.set_title("c. What drives the change since 2010?", loc="left", fontsize=10.5,
                 color=INK, weight="bold")
    ax.set_ylabel("% change vs observed 2010", fontsize=8.5, color=INK)
    ax.legend(fontsize=7.5, frameon=False, loc="upper left", bbox_to_anchor=(0, -0.13), ncol=1)

    acc = sv["panel_a_accounting"]
    n_set = len(sv["causes"])
    note = (
        f"a. Each dot shows one of {n_set} GBD level-2 causes: its average annual share of publications divided by its "
        f"average annual share of DALYs, 2010–2023, within each income group. Countries grouped by the World Bank group of "
        f"each year (July of Y), for research and DALYs alike, within the same 154 countries with ≥1 million people. "
        f"Research: {acc['counts_low_lowermiddle']:,} low/lower-middle and {acc['counts_uppermiddle_high']:,} "
        f"upper-middle/high-income publication–country counts with a cause in the set; each shared equally across its "
        f"causes; years weighted equally.\n"
        f"b–c. KL divergence of research shares from global DALY shares (GBD 2023, IHME Global) over the {n_set} causes; "
        f"one link per study per cause; annual, unsmoothed. Links {sv['links_2010']:,} (2010) to {sv['links_2019']:,} "
        f"(2019). 2010–19 change: observed {sv['chg_2010_2019_pct']['observed']:+.1f}%, bias-adjusted "
        f"{sv['chg_2010_2019_bias_adj_pct']:+.1f}%. c shows scenarios, not an additive split. The source paper "
        f"(Schmallenbach et al. 2025) covers all PubMed disease research from 1999, so it is context, not a like-for-like "
        f"comparison.")
    fig.text(0.015, 0.025, note, fontsize=7.6, color=INK2, wrap=True, va="bottom")
    path = os.path.join(EXP, f"figure4_draft_{v}causes.png")
    fig.savefig(path, dpi=170)
    plt.close(fig)
    print("wrote", path)


def main():
    with open(os.path.join(EXP, "figure4_summary.json"), encoding="utf-8") as f:
        summ = json.load(f)
    for v in ("16", "22"):
        draw(v, summ)


if __name__ == "__main__":
    main()
