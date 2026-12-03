"""Figure 4 draft in the Figure 2 / Figure 3 visual system (v2, 2 Dec 2026).

Same numbers as plot_figure4_v1.py (reads the verified exports/figure4_v1/ written by build_figure4_data_v1.py;
nothing is recomputed). Only the styling changes, to match manuscript Figures 2 and 3:
- Figure 2 layout: 1,560 px canvas, paper colour, rounded cards, Georgia headline with an ink rule, Inter text,
  "4a" panel labels with bold title and muted subtitle, footer notes with bold labels (build_manuscript_figure2_v5).
- Figure 3 income colours and names (owner, 2 Dec 2026): LICs/LMICs orange #EE9572, UMICs/HICs blue #8DB2E0;
  Figure 3's short cause labels and level-1 group bands, and its "1/4x 1/2x 1x 2x" log-ratio axis
  (build_research_gap_figure_v5).
- 4b/4c lines avoid the income colours: observed in near-black, scenarios in Figure 2's green and the shared lavender.

Writes exports/figure4_v1/figure4_styled_{16,22}causes.{png,pdf,svg}.

Usage:  python scripts/plot_figure4_v2.py
"""
import json
import math
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "exports" / "figure4_v1"
FIG = "4"

# Figure 3 palette (build_research_gap_figure_v5.C)
PAPER, CARD, CARDLINE, STRIP = "#FAF7F2", "#F3EEE5", "#DCD2C2", "#ECE5D9"
INK, MUTED, GRID, AXIS = "#141414", "#5C5852", "#E2DACD", "#B8AFA0"
L1_COL = {"ncd": "#1F5A7A", "cmnn": "#C2592B", "inj": "#5E4B7A"}
LO, LO_LINE, HI, HI_LINE = "#EE9572", "#C95A30", "#8DB2E0", "#2F68B0"
LO_NAME, HI_NAME = "LICs/LMICs", "UMICs/HICs"
OBS, RFIX, HFIX, GOLD = "#2C2A27", "#62A89B", "#9B87B8", "#B07A12"

L1 = [("ncd", "Non-communicable diseases"), ("cmnn", "Communicable, maternal, neonatal & nutritional"),
      ("inj", "Injuries")]
L1_OF = {"ncd": ["Neoplasms", "Cardiovascular diseases", "Diabetes and kidney diseases", "Digestive diseases",
                 "Other non-communicable diseases", "Musculoskeletal disorders", "Mental disorders",
                 "Neurological disorders", "Chronic respiratory diseases", "Sense organ diseases",
                 "Skin and subcutaneous diseases", "Substance use disorders"],
         "cmnn": ["Respiratory infections and tuberculosis", "Other infectious diseases",
                  "HIV/AIDS and sexually transmitted infections", "Maternal and neonatal disorders",
                  "Neglected tropical diseases and malaria", "Enteric infections", "Nutritional deficiencies"],
         "inj": ["Unintentional injuries", "Transport injuries", "Self-harm and interpersonal violence"]}
LABEL = {  # Figure 3 short labels
    "HIV/AIDS and sexually transmitted infections": "HIV/AIDS & STIs",
    "Respiratory infections and tuberculosis": "Respiratory infections & TB",
    "Enteric infections": "Enteric (diarrhoeal) infections",
    "Neglected tropical diseases and malaria": "Malaria & neglected tropical diseases",
    "Other infectious diseases": "Other infectious", "Maternal and neonatal disorders": "Maternal & neonatal",
    "Nutritional deficiencies": "Nutritional deficiencies", "Neoplasms": "Cancers (neoplasms)",
    "Cardiovascular diseases": "Cardiovascular", "Chronic respiratory diseases": "Chronic respiratory",
    "Digestive diseases": "Digestive", "Neurological disorders": "Neurological", "Mental disorders": "Mental disorders",
    "Substance use disorders": "Substance use", "Diabetes and kidney diseases": "Diabetes & kidney",
    "Skin and subcutaneous diseases": "Skin", "Sense organ diseases": "Eye and ear",
    "Musculoskeletal disorders": "Musculoskeletal", "Other non-communicable diseases": "Other non-communicable",
    "Transport injuries": "Transport injuries", "Unintentional injuries": "Unintentional injuries",
    "Self-harm and interpersonal violence": "Self-harm & violence"}
PAPER_KLD_2021 = 0.18

TITLE = "Does research align with disease burden?"
SUBTITLE = "Research shares relative to burden by income group, and trends in alignment over time"
VERSION = {"16": "16 GBD level-2 causes, as in the source paper (main)",
           "22": "All 22 GBD level-2 causes (sensitivity)"}

W, PAD, GAP = 1560, 26, 20
PT = .75
TOP = 132
CW_A = 800
CH = 800


def minus(s):
    return s.replace("-", "−")


def tint(hex_col, a):
    """Blend a colour into the card tint (a = share of the colour)."""
    c = [int(hex_col[i:i + 2], 16) for i in (1, 3, 5)]
    k = [int(CARD[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(a * x + (1 - a) * y):02x}" for x, y in zip(c, k))


def ratio_label(v):
    if v >= 1:
        return f"{v:g}×"
    return f"1/{round(1 / v):d}×"


def dodge(vals, min_gap):
    """Spread label positions so neighbours are at least min_gap apart (keeps order and centre)."""
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    pos = [vals[i] for i in order]
    for _ in range(50):
        moved = False
        for j in range(1, len(pos)):
            if pos[j] - pos[j - 1] < min_gap:
                d = (min_gap - (pos[j] - pos[j - 1])) / 2
                pos[j - 1] -= d
                pos[j] += d
                moved = True
        if not moved:
            break
    out = [0.0] * len(vals)
    for i, p in zip(order, pos):
        out[i] = p
    return out


def draw(v, summ):
    a = pd.read_csv(EXP / f"panel_a_ratio_{v}.csv")
    k = pd.read_csv(EXP / f"kld_annual_{v}.csv")
    sv = summ["versions"][v]
    S = sv["causes"]
    acc = sv["panel_a_accounting"]
    n_set = len(S)

    notes = [
        ("Base:", f"HEE v3b, 56,349 studies. Version: {VERSION[v]}. Causes are GBD level-2; unspecified causes are "
                  "excluded and shares are renormalised over the causes shown."),
        (FIG + "a.", f"Each pair of dots shows one cause: its average annual share of publications divided by its average "
                     f"annual share of DALYs, 2010–2023, within {LO_NAME} or {HI_NAME}. 1× = research proportional to "
                     f"burden. Countries are grouped by the World Bank classification published in July of each year, "
                     f"for research and DALYs alike, within the same 154 countries with at least one million people. "
                     f"Research: {acc['counts_low_lowermiddle']:,} {LO_NAME} and {acc['counts_uppermiddle_high']:,} "
                     f"{HI_NAME} publication–country counts with a cause in the set, each shared equally across its "
                     f"causes; years weighted equally. Burden: GBD 2023, all ages, both sexes. "
                     f"{LO_NAME} = low- and lower-middle-income countries; {HI_NAME} = upper-middle- and high-income."),
        (FIG + "b–c.", f"Kullback–Leibler divergence of research shares from global DALY shares (GBD 2023, IHME Global) "
                       f"over the {n_set} causes; one link per study per cause; annual, unsmoothed; 0 = research "
                       f"shares equal burden shares. Links: {sv['links_2010']:,} (2010) to {sv['links_2019']:,} (2019). "
                       f"2010–2019 change: observed {minus(f'{sv['chg_2010_2019_pct']['observed']:+.1f}')}%, after "
                       f"removing the small-sample bias {minus(f'{sv['chg_2010_2019_bias_adj_pct']:+.1f}')}%. "
                       f"4c shows scenarios, not an additive split. The source paper (Schmallenbach et al. 2025) covers "
                       f"all PubMed disease research from 1999, so its value is context, not a like-for-like comparison."),
    ]
    if v == "16":
        # Owner's footnote wording, 2 Dec 2026; numbers and other versions unchanged.
        notes[0] = ("Base:", "56,349 studies. 16 GBD level-2 causes.")
        notes[1] = (notes[1][0], notes[1][1].replace("the same 154 countries", "the same countries"))
        notes[2] = (notes[2][0], notes[2][1]
                    .replace("Kullback–Leibler divergence of", "Kullback–Leibler divergence (KLD) of")
                    .replace("so its value is context, not a like-for-like comparison.",
                             "so its value is context, and does not intend to be a like-for-like comparison."))
    WRAP = 250
    foot = []
    for lab, t in notes:
        first, *rest = textwrap.wrap(t, WRAP - len(lab) - 2)
        rest = textwrap.wrap(" ".join(rest), WRAP) if rest else []
        foot.append((lab, first, rest))
    n_lines = sum(1 + len(r) for _, _, r in foot)
    foot_y = TOP + CH + 22
    H = int(foot_y + 18 + 19 * n_lines + 14)

    plt.rcParams.update({"font.family": "Inter", "svg.fonttype": "none", "pdf.fonttype": 42,
                         "axes.unicode_minus": True})
    fig = plt.figure(figsize=(W / 96, H / 96), facecolor=PAPER)
    bg = fig.add_axes([0, 0, 1, 1], zorder=0)
    bg.set_xlim(0, W)
    bg.set_ylim(H, 0)
    bg.axis("off")

    def T(x, y, s, px, **kw):
        kw.setdefault("color", INK)
        kw.setdefault("va", "baseline")
        return bg.text(x, y, s, fontsize=px * PT, **kw)

    def axes(x0, y0, x1, y1):
        ax = fig.add_axes([x0 / W, 1 - y1 / H, (x1 - x0) / W, (y1 - y0) / H], zorder=2)
        ax.set_facecolor("none")
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(axis="both", length=0, pad=5, colors=MUTED, labelsize=11 * PT)
        return ax

    def card(x, y, w, h):
        bg.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=10", facecolor=CARD,
                                    edgecolor=CARDLINE, lw=1 * PT, zorder=0))

    def head(x, y, key, title, sub):
        T(x + 16, y + 28, FIG + key, 13, weight="bold")
        T(x + 40, y + 28, title, 13, weight="bold")
        T(x + 40, y + 46, sub, 11, color=MUTED)

    def chip_dot(x, y, fill, edge, label):
        bg.scatter([x + 5], [y - 4], s=60, color=fill, edgecolor=edge, lw=1, zorder=3)
        return T(x + 15, y, label, 11, color=INK)

    def chip_line(x, y, col, label, ls="-", lw=2.2, marker=None):
        bg.plot([x, x + 22], [y - 4, y - 4], color=col, lw=lw * PT, ls=ls, solid_capstyle="round", zorder=3)
        if marker:
            bg.scatter([x + 11], [y - 4], s=22, marker=marker, color=col, zorder=4)
        T(x + 29, y, label, 11, color=INK)

    def text_w(px, s):
        return 0.56 * px * len(s)  # Inter at these sizes: ~0.56 em per character

    # ---------- header ----------
    T(PAD, 58, TITLE, 40, family="Georgia", weight="bold")
    T(PAD, 92, SUBTITLE, 18, family="Georgia", color=MUTED)
    T(W - PAD, 92, f"DRAFT · {VERSION[v]}", 11, color=LO_LINE, ha="right", weight="bold")
    bg.plot([PAD, W - PAD], [TOP - 20, TOP - 20], color=INK, lw=1.5 * PT, solid_capstyle="butt")

    # ---------- 4a ----------
    xa, ya = PAD, TOP
    card(xa, ya, CW_A, CH)
    head(xa, ya, "a", "Research share relative to disease burden, by income group",
         "Average annual research share ÷ average annual DALY share, 2010–2023 (log scale)")
    chip_dot(xa + 40, ya + 76, LO, LO_LINE, LO_NAME)
    chip_dot(xa + 160, ya + 76, HI, HI_LINE, HI_NAME)

    piv = a.pivot(index="cause", columns="pool", values="ratio")
    rows = []
    for key, name in L1:
        cs = [c for c in L1_OF[key] if c in S]
        if not cs:
            continue
        rows.append(("band", key, name))
        for c in sorted(cs, key=lambda c: -piv.loc[c, "low_lowermiddle"]):
            rows.append(("cause", key, c))
    assert sorted(r[2] for r in rows if r[0] == "cause") == sorted(S)

    lab_x = xa + 268                     # right edge of cause labels
    px0, px1 = lab_x + 22, xa + CW_A - 30
    ry0, ry1 = ya + 128, ya + CH - 58
    rh = min(34, (ry1 - ry0) / len(rows))
    yrow = [ry0 + (i + .5) * rh for i in range(len(rows))]
    ry1 = ry0 + rh * len(rows)

    vals = piv[["low_lowermiddle", "uppermiddle_high"]].to_numpy().ravel()
    pos = vals[vals > 0]
    lo_e = 2 ** math.floor(math.log2(pos.min()) - 0.05)
    hi_e = 2 ** math.ceil(math.log2(pos.max()) + 0.05)
    ax = axes(px0, ry0, px1, ry1)
    ax.set_xscale("log", base=2)
    ax.set_xlim(lo_e, hi_e)
    ax.set_ylim(ry1, ry0)
    ax.set_yticks([])
    ticks = [2.0 ** e for e in range(int(math.log2(lo_e)), int(math.log2(hi_e)) + 1)]
    ax.set_xticks(ticks)
    ax.set_xticklabels([ratio_label(t) for t in ticks])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.xaxis.tick_top()
    ax.tick_params(axis="x", labelsize=11 * PT, colors=MUTED, pad=4)
    for lab in ax.get_xticklabels():
        if lab.get_text() == "1×":
            lab.set_color(INK)
            lab.set_weight("bold")
    for t in ticks:
        if t != 1:
            ax.axvline(t, color=GRID, lw=.8, ls=(0, (3, 3)), zorder=0)

    for (kind, key, name), yy in zip(rows, yrow):
        if kind == "band":
            bg.add_patch(Rectangle((xa + 14, yy - rh * .42), CW_A - 28, rh * .84, facecolor=tint(L1_COL[key], .18),
                                   edgecolor="none", zorder=1))
            bg.add_patch(Rectangle((xa + 14, yy - rh * .42), 4, rh * .84, facecolor=L1_COL[key], edgecolor="none",
                                   zorder=1))
            T(xa + 28, yy + 4, name.upper(), 10.5, color=L1_COL[key], weight="bold")
            continue
        bg.add_patch(Rectangle((xa + 14, yy - rh * .4), CW_A - 28, rh * .8, facecolor=STRIP, alpha=.55,
                               edgecolor="none", zorder=1))
        T(lab_x, yy + 4, LABEL[name], 12, ha="right")
        lo_v, hi_v = piv.loc[name, "low_lowermiddle"], piv.loc[name, "uppermiddle_high"]
        shown = [x for x in (lo_v, hi_v) if x > 0]
        if len(shown) == 2:
            ax.plot([lo_v, hi_v], [yy, yy], color=AXIS, lw=1.6, zorder=2, solid_capstyle="butt")
        for val, fill, edge in ((hi_v, HI, HI_LINE), (lo_v, LO, LO_LINE)):
            if val > 0:
                ax.scatter([val], [yy], s=58, color=fill, edgecolor=edge, lw=1, zorder=4)
            else:  # zero research: no finite log position (spec: label separately, no pseudocount)
                ax.text(lo_e * 1.03, yy, "0 (no research)", va="center", ha="left", fontsize=9.5 * PT, color=edge)
    ax.axvline(1, color=INK, lw=1.4, zorder=3)
    T(px0 + (px1 - px0) * (0 - math.log2(lo_e)) / (math.log2(hi_e) - math.log2(lo_e)) - 8, ry1 + 30,
      "← less research than burden", 11, color=INK, ha="right", weight="bold")
    T(px0 + (px1 - px0) * (0 - math.log2(lo_e)) / (math.log2(hi_e) - math.log2(lo_e)) + 8, ry1 + 30,
      "more research than burden →", 11, color=INK, ha="left", weight="bold")

    # ---------- right column ----------
    xr = PAD + CW_A + GAP
    CWR = W - PAD - xr
    CHR = (CH - GAP) / 2

    # 4b
    yb = TOP
    card(xr, yb, CWR, CHR)
    head(xr, yb, "b", "Divergence between research and disease burden",
         "Kullback–Leibler divergence of research shares from global DALY shares; 0 = aligned")
    cx = xr + 40
    chip_line(cx, yb + 76, OBS, "Observed", marker="o")
    cx += 29 + text_w(11, "Observed") + 26
    chip_line(cx, yb + 76, MUTED, "Minus small-sample bias", ls=(0, (2, 2)), lw=1.6)
    cx += 29 + text_w(11, "Minus small-sample bias") + 26
    if v == "16":
        bg.scatter([cx + 6], [yb + 72], s=44, marker="D", color=GOLD, edgecolor=PAPER, lw=.8, zorder=3)
        T(cx + 18, yb + 76, "Source paper, 2021", 11)
    ax = axes(xr + 62, yb + 104, xr + CWR - 28, yb + CHR - 36)
    ymax = 0.3 if k.kld_observed.max() < 0.26 else 0.35
    ax.axvspan(2019.5, 2023.5, color=STRIP, zorder=0, lw=0)
    ax.text(2021.5, ymax * .955, "2020–23 (COVID-19)", ha="center", va="top", fontsize=10 * PT, color=MUTED)
    for g in [i * 0.05 for i in range(1, int(ymax / 0.05) + 1)]:
        ax.axhline(g, color=GRID, lw=.8, zorder=0)
    ax.axhline(0, color=AXIS, lw=1, zorder=1)
    ax.plot(k.year, k.kld_observed_bias_adj, color=MUTED, lw=1.6 * PT, ls=(0, (2, 2)), zorder=3)
    ax.plot(k.year, k.kld_observed, color=OBS, lw=2.4 * PT, zorder=4, marker="o", ms=4.2,
            markerfacecolor=OBS, markeredgecolor=CARD, markeredgewidth=.8)
    last = k.iloc[-1]
    ax.text(2023.25, last.kld_observed, f"{last.kld_observed:.2f}", va="center", ha="left", fontsize=11 * PT,
            color=OBS, weight="bold")
    first = k.iloc[0]
    ax.text(2009.75, first.kld_observed, f"{first.kld_observed:.2f}", va="center", ha="right", fontsize=11 * PT,
            color=OBS, weight="bold")
    if v == "16":
        ax.scatter([2021], [PAPER_KLD_2021], marker="D", s=46, color=GOLD, edgecolor=CARD, lw=.8, zorder=5)
        ax.text(2021, PAPER_KLD_2021 + ymax * .045, f"{PAPER_KLD_2021:.2f}", ha="center", va="bottom",
                fontsize=10.5 * PT, color=GOLD, weight="bold")
    ax.set_xlim(2009.2, 2023.9)
    ax.set_ylim(0, ymax)
    ax.set_xticks([2010, 2013, 2016, 2019, 2022])
    ax.set_yticks([0, 0.1, 0.2, 0.3] if ymax <= 0.3 else [0, 0.1, 0.2, 0.3])
    ax.set_yticklabels(["0", "0.10", "0.20", "0.30"])

    # 4c
    yc = TOP + CHR + GAP
    card(xr, yc, CWR, CHR)
    head(xr, yc, "c", "What drives the change since 2010?",
         "% change from the observed 2010 divergence, 2010–2019; scenarios, not an additive split")
    chip_line(xr + 40, yc + 76, OBS, "Observed")
    chip_line(xr + 40 + 29 + text_w(11, "Observed") + 26, yc + 76, RFIX, "Research fixed at 2010 (only DALYs change)")
    chip_line(xr + 40, yc + 96, HFIX, "DALYs fixed at 2010 (only research changes)")
    ax = axes(xr + 62, yc + 120, xr + CWR - 78, yc + CHR - 36)
    kk = k[k.year <= 2019]
    series = [("observed", OBS, 2.4), ("research_fixed", RFIX, 2.2), ("dalys_fixed", HFIX, 2.2)]
    allv = pd.concat([kk[f"chg_{s}_pct"] for s, _, _ in series])
    lo_y = 10 * math.floor(allv.min() / 10 - 0.05)
    hi_y = max(10, 10 * math.ceil(allv.max() / 10 + 0.05))
    for g in range(int(lo_y), int(hi_y) + 1, 10):
        ax.axhline(g, color=AXIS if g == 0 else GRID, lw=1 if g == 0 else .8, zorder=0)
    for key, col, lw in series[::-1]:
        ax.plot(kk.year, kk[f"chg_{key}_pct"], color=col, lw=lw * PT, zorder=4 if key == "observed" else 3,
                marker="o", ms=3.6, markerfacecolor=col, markeredgecolor=CARD, markeredgewidth=.7)
    ends = [kk[f"chg_{key}_pct"].iloc[-1] for key, _, _ in series]
    axh_px = (yc + CHR - 36) - (yc + 120)
    lab_y = dodge(ends, 15 * (hi_y - lo_y) / axh_px)
    for (key, col, _), e, ly in zip(series, ends, lab_y):
        ax.text(2019.3, ly, minus(f"{e:+.0f}%"), va="center", ha="left", fontsize=11.5 * PT, color=col,
                weight="bold")
    ax.set_xlim(2009.6, 2019.4)
    ax.set_ylim(lo_y, hi_y)
    ax.set_xticks([2010, 2013, 2016, 2019])
    yt = list(range(int(lo_y), int(hi_y) + 1, 10))
    ax.set_yticks(yt)
    ax.set_yticklabels([minus(f"{t:+d}%") if t else "0" for t in yt])

    # ---------- footer ----------
    bg.plot([PAD, W - PAD], [foot_y, foot_y], color=CARDLINE, lw=1 * PT)
    ly = foot_y + 3
    for lab, first_line, rest in foot:
        ly += 19
        T(PAD, ly, lab, 12, weight="bold")
        T(PAD + text_w(12, lab) + 10, ly, first_line, 12, color=MUTED)
        for line in rest:
            ly += 19
            T(PAD, ly, line, 12, color=MUTED)

    for ext in ("png", "pdf", "svg"):
        fig.savefig(EXP / f"figure4_styled_{v}causes.{ext}", dpi=300 if ext == "png" else None, facecolor=PAPER)
    plt.close(fig)
    print("wrote", EXP / f"figure4_styled_{v}causes.png", f"({W} x {H} px at 1x)")


def main():
    summ = json.loads((EXP / "figure4_summary.json").read_text(encoding="utf-8"))
    for v in ("16", "22"):
        draw(v, summ)


if __name__ == "__main__":
    main()
