"""Redraw fig_equity_time_pubyear.webp with its burden reference computed from data.

Manuscript rule (owner decision 30 Nov 2026, edited before first commit): the burden reference is the low- and
middle-income share of DALYs among the manuscript's 154 countries grouped by CURRENT income (hee_country_base_v3);
the study line keeps income at publication (single-country publications).

v4 (30 Nov 2026, HEE dataset v3; phase 3 of methods/data_update_v3_plan.md), from v2: v3 data
(income_pubyear_figure_data_v2), style from build_income_pubyear_figures_v3, and the paper's income rule
(build_income_pubyear_v2: year Y -> classification published in July of Y, FY(Y+1)) for both the studies
and the burden year (2023 -> FY24; Venezuela, unclassified, keeps its last upper-middle-income group).
The caption no longer carries the Ethiopia/Venezuela gap-filling note and is written to
docs/data/figure_updates.json (fig_equity_time.webp) instead of being printed for a hand sync.

Version 2 of build_income_pubyear_figures.py (kept; other scripts import it for its
house style). Only the equity-over-time figure changes: the dashed reference was a
hardcoded 83%, which matches the current (July 2026) income groups. It is now the
share of GBD 2023 all-cause DALYs across the 204 national GBD locations carried by
countries that were low or middle income on 1 January 2023 (FY23), the burden year,
as in the other burden figures. Venezuela, unclassified in FY23, uses its last
upper-middle-income group (as build_gbd_figures.py does); Cook Islands, Niue and
Tokelau have no World Bank group and are left out of both sides.

The other four figures are untouched. This version does not write
docs/data/figure_updates.json: it prints the caption to sync by hand.

Usage:
    python scripts/build_income_pubyear_figures_v2.py [--raw data/raw]
"""
import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_income_pubyear_figures_v3 as b  # noqa: E402
import income_pubyear_figure_data_v2 as fd  # noqa: E402
import hee_paths_v3  # noqa: E402,F401  (v3 rebuild marker)
from build_income_pubyear_v2 import group_at, load_history  # noqa: E402

BURDEN_YEAR = 2023
BURDEN_FALLBACK = {"VEN": "Upper middle income"}  # Unclassified in FY23; matches build_gbd_figures.py.


def lmic_burden_share(raw):
    """Manuscript rule (edited 30 Nov 2026 before first commit): share of GBD 2023 all-cause DALYs carried by low- and
    middle-income countries among the manuscript's 154 countries, grouped by CURRENT income (hee_country_base_v3)."""
    import hee_country_base_v3 as hcb
    base = hcb.countries()
    total = sum(v["dalys"] for v in base.values())
    lmic = sum(v["dalys"] for v in base.values() if v["income"] != "High income")
    return lmic / total


def equity_time(rows, share):
    data, n = fd.equity_time(rows, b.COL)
    years = sorted(data)
    vals = [data[y] for y in years]
    ref = b.pct(share)
    fig = b.plt.figure(figsize=(9, 5.75))
    b.header(fig, "Studies of lower-income countries are growing but lag their health needs",
             "Share of each year's studies of a single country that are about low- and middle-income countries.",
             f"It rose from {b.pct(vals[0])} in {years[0]} to {b.pct(vals[-1])} in {years[-1]}, still far below the {ref} "
             "of the world's disease burden those countries carry (dashed line).")
    ax = fig.add_axes([.09, .19, .88, .55])
    b.style(ax)
    ax.grid(axis="x", color=b.GRID, lw=.6)
    ax.fill_between(years, vals, share, color="#f2ddd0", alpha=.55, lw=0)
    ax.axhline(share, color=b.MUTED, ls=(0, (2, 2)), lw=1)
    ax.text(years[0], share - .03, f"low- and middle-income countries' share of the world's disease burden: {ref}",
            fontsize=10, color="#8a857c", va="top")
    ax.plot(years, vals, color=b.ORANGE, lw=3.2, marker="o", ms=5.5)
    ax.text(years[-1] + .25, vals[-1], b.pct(vals[-1]), color="#c0442a", fontsize=11, fontweight="bold", va="center")
    ax.set_ylim(0, 1)
    ax.set_xlim(years[0] - .8, years[-1] + 2)
    ax.set_yticks([0, .25, .5, .75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_xticks(years[::2])
    ax.set_ylabel("Share about low- and middle-income countries", fontsize=11)
    b.footer(fig, f"Studies of a single country with a known income group, by year of publication ({n:,} studies); "
                  f"2026 is incomplete and left out. {b.RULE} Disease burden: healthy years lost to illness and early "
                  f"death (DALYs), Global Burden of Disease 2023, across the 154 countries with at least one million people, "
                  "grouped by current income. The shaded band is the gap to that share.", width=135)
    b.save(fig, "fig_equity_time_pubyear.webp")
    return {"caption": f"Share of each year's single-country studies about low- and middle-income countries (LMICs): "
                       f"{b.pct(vals[0])} in {years[0]} → {b.pct(vals[-1])} in {years[-1]}, against the {ref} of global "
                       "disease burden (GBD 2023 all-cause DALYs) those countries carry (dashed line; the manuscript's 154 countries "
                       "with at least one million people, a current income group and GBD data, grouped by current "
                       f"income). Studies naming a single country with a known income group ({n:,}); 2026 is partial and "
                       "left out. Income group: the World Bank group of the country studied, as classified in July "
                       "of the publication year (World Bank historical classifications); publications from a country "
                       "with no classification that year are left out."}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", default=os.path.join(b.ROOT, "data", "raw"))
    args = ap.parse_args()
    rows, _, _ = fd.load(args.raw)
    share = lmic_burden_share(args.raw)
    print(f"LMIC share of GBD 2023 all-cause DALYs (154 countries, current income groups): {share:.4f}")
    import json
    cap = equity_time(rows, share)["caption"]
    captions = json.load(open(b.CAPTIONS, encoding="utf-8"))
    captions["fig_equity_time.webp"] = {"file": "fig_equity_time_pubyear.webp", "caption": cap}
    with open(b.CAPTIONS, "w", encoding="utf-8", newline="\n") as f:
        json.dump(captions, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("wrote", b.CAPTIONS, "(fig_equity_time.webp caption)")


if __name__ == "__main__":
    main()
