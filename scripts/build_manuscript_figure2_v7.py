"""Manuscript Figure 2 v7 (3 Dec 2026): as v5, but panel 2b counts ECONOMIC EVALUATIONS ONLY (owner, 3 Dec 2026);
2a and 2d still count all 56,349 v3b studies and 2c the evaluations, exactly as v5. Data from
build_manuscript_figure2_data_v7.py (exports/manuscript_figure2_v7/source_data/). The 2b note and the Base line say
which panels are evaluations only; 2b note numbers come from figure2_numbers.json; a rounding sentence is added
to the footer (owner, 3 Dec 2026). Layout and style unchanged. (v6, all panels on evaluations, was withdrawn.)
Run: HEE_BASE=v3b python scripts/build_manuscript_figure2_data_v7.py && python scripts/build_manuscript_figure2_v7.py

v5 (HEE v3b, 56,349 studies; 2 Dec 2026): as v4, but the footer notes 2a-2d use the
author's shortened wording (NOTES below) instead of the panel _note.txt files.

v4: as v3, but 2c no longer has the floating 2010
cost-utility share (37%) inside the plot, as it was not clearly linked to cost-utility.

v3: Brian Hutchinson's second round of comments.

- Thematically aligned with Figure 3 (the research gap figure, build_research_gap_figure_v1.py): same fonts (Inter for
  panels and notes; the headline serif is Georgia, Figure 3's CSS fallback for Newsreader, which is not installed),
  same text sizes at the same 1,560 px width (headline 40, subtitle 18, panel titles 13, panel subtitles 11, notes
  12), same paper colour, and each panel on a rounded card in Figure 3's card tint and outline.
- Same blues, oranges and golds as Figure 3: high income #1F5A7A (Figure 3's blue), lower middle income #B07A12
  (its gold), low income #C2592B (its orange); upper middle income keeps its green (Figure 3 has purple; agreed).
  Single-colour panels (2a, 2c) use the same blue and its tints.
- 2a pulled tighter: wider bars with less space between them, and the plot stays inside its card.
- Overall title: "Health economic evidence is growing fast, and LMIC share is increasing".
- Panel notes are in the footer as 2a.-2d. (as Figure 3); 2d's note is no longer repeated inside the panel.
- Earlier comments kept: 2a callout and "(2,042)" in the subtitle, light 2,000 gridline; 2c y axis by 25s; 2d without
  the "any low- or middle-income" row and with no bold row label.

Draws all four panels in one matplotlib figure (vector PDF/SVG and a 300 dpi PNG) from the saved panel data; nothing
is recomputed from the master file:
  exports/manuscript_figure2_v5/source_data/panel_{a,b,c}_source.csv and _note.txt   (build_manuscript_panel_a_v5/b_v5/c_v4)
  exports/manuscript_figure2_v5/source_data/panel_d_source.csv and panel_d_note.txt  (build_manuscript_panel_d_v1)
Rebuild those first if the data change. Writes exports/manuscript_figure2_v5/figure2.{png,pdf,svg}.

    python scripts/build_manuscript_figure2_v5.py
"""
import json
import sys
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_manuscript_panel_b_v5 import GEOJSON, SMALL, equal_earth, polygons  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DATA = ROOT / "exports" / "manuscript_figure2_v7" / "source_data"
OUT = ROOT / "exports" / "manuscript_figure2_v7"
FIG = "2"

TITLE = "Health economic evidence is growing fast, and LMIC share is increasing"

# Figure 3 palette (build_research_gap_figure_v1.C)
PAPER, CARD, CARDLINE, INK, MUTED = "#FAF7F2", "#F3EEE5", "#DCD2C2", "#141414", "#5C5852"
GRID, STAND, PALE = "#E2DACD", "#2C2A27", "#C9C2B5"
BLUE = "#1F5A7A"
INC = {"High income": BLUE, "Upper middle income": "#62A89B", "Lower middle income": "#B07A12",
       "Low income": "#C2592B", "Not classified": "#B8AFA0"}
LIGHT = "#BACBD6"                                   # 2a bars before 2020 (tint of BLUE)
C_TYPES = [("Cost-utility", BLUE), ("Cost-effectiveness", "#6F93A8"), ("Cost-consequence", "#A9C0CD"),
           ("Cost-benefit", "#D3DEE4")]
LAND = "#E3DACB"

# layout in CSS px at 1x (as Figure 3: 1,560 px wide)
W, PAD, GAP = 1560, 26, 20
CW = (W - 2 * PAD - GAP) / 2
CH = 470
TOP = 104                                         # first card row
PT = .75                                            # 1 px = 0.75 pt at 96 px per inch
K = 0.13                                            # 2b marker area (pt^2) per study


NUM = json.loads((SOURCE_DATA / "figure2_numbers.json").read_text(encoding="utf-8"))
ROUNDING = ("Percentages are rounded to the nearest whole number; changes in 2d are differences between the "
            "rounded shares.")

# Footer notes: author's wording (2 Dec 2026), used as given.
NOTES = {
    "a": "52,902 studies published 2010–2025. 2026 is not shown because the searches ran 27 July–3 August 2026, "
         "so the year is incomplete. Its 3,447 studies are included in all other totals.",
    "b": (f"{NUM['b']['pairs']:,} evaluation–country counts for {NUM['b']['countries']} countries and territories "
          f"named by {NUM['b']['records_naming_country']:,} economic evaluations (standalone reviews excluded). An "
          "evaluation naming several countries counts once for each."),
    "c": "43,520 primary economic evaluations published 2010–2025. Reviews that report no evaluation of their own "
         "have no type and are left out. 2026 is partial and not shown. Cost-utility analyses rose from 37% of "
         "evaluations in 2010 to 46% in 2025.",
    "d": "Share of all studies published in 2010 (n = 1,870) and 2025 (n = 4,813) that name at least one country in "
         "each World Bank income group, classified in the publication year. A study naming countries in several "
         "groups counts in each, and studies naming no country are in no group, so shares may not add to 100%.",
}


def notes():
    return [(FIG + k + ".", NOTES[k]) for k in "abcd"] + [("", ROUNDING)]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "Inter", "svg.fonttype": "none", "pdf.fonttype": 42,
                         "axes.unicode_minus": False})

    foot = notes()
    WRAP = 256
    foot_lines = []
    for lab, t in foot:
        first, *rest = textwrap.wrap(t, WRAP - 5)
        rest = textwrap.wrap(" ".join(rest), WRAP) if rest else []
        foot_lines.append((lab, first, rest))
    n_lines = 1 + sum(1 + len(r) for _, _, r in foot_lines)
    foot_y = TOP + 2 * CH + GAP + 22
    H = int(foot_y + 18 + 19 * n_lines + 14)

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

    # header (Figure 3: serif headline, rule below; no subtitle, removed at the owner's request 2 Dec 2026)
    T(PAD, 64, TITLE, 40, family="Georgia", weight="bold")
    bg.plot([PAD, W - PAD], [TOP - 18, TOP - 18], color=INK, lw=1.5 * PT, solid_capstyle="butt")

    cards = {}
    for k, key in enumerate("abcd"):
        r, c = divmod(k, 2)
        x, y = PAD + c * (CW + GAP), TOP + r * (CH + GAP)
        bg.add_patch(FancyBboxPatch((x, y), CW, CH, boxstyle="round,pad=0,rounding_size=10", facecolor=CARD,
                                    edgecolor=CARDLINE, lw=1 * PT, zorder=0))
        cards[key] = (x, y)

    def head(key, title, sub):
        x, y = cards[key]
        T(x + 16, y + 28, FIG + key, 13, weight="bold")
        T(x + 40, y + 28, title, 13, weight="bold")
        T(x + 40, y + 46, sub, 11, color=MUTED)

    # ---- 2a publication volume
    a = pd.read_csv(SOURCE_DATA / "panel_a_source.csv").set_index("year")["studies"]
    base = float(a.loc[2010:2012].mean())
    share = 100 * a.loc[2020:2025].sum() / a.sum()
    head("a", "Publication volume is accelerating",
         f"Studies published per year; dashed line = 2010–2012 average ({base:,.0f})")
    x, y = cards["a"]
    ax = axes(x + 64, y + 92, x + CW - 40, y + CH - 36)
    ax.bar(a.index, a.values, width=.78, color=[BLUE if yr >= 2020 else LIGHT for yr in a.index], zorder=3)
    for g in (2000, 4000):
        ax.axhline(g, color=GRID, lw=.8, zorder=0)
    ax.plot([2009.5, 2025.5], [base, base], color="#8A8274", ls=(0, (3, 3)), lw=1, zorder=4)
    ax.text(2025, a.loc[2025] + 90, f"{a.loc[2025]:,}", ha="center", va="bottom", fontsize=11 * PT, color=BLUE,
            weight="bold")
    ax.annotate(f"2020–25: {share:.0f}%\nof all studies", xy=(2020, a.loc[2020] + 80), xytext=(2017.1, 4720),
                ha="center", va="center", fontsize=11 * PT, color=BLUE, weight="bold", linespacing=1.25,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=.8, shrinkA=13, shrinkB=2,
                                connectionstyle="angle3,angleA=0,angleB=-90"))
    ax.set(xlim=(2009.5, 2025.5), ylim=(0, 5300))
    ax.set_xticks([2010, 2015, 2020, 2025])
    ax.set_yticks([0, 2000, 4000])
    ax.set_yticklabels(["0", "2,000", "4,000"])

    # ---- 2b bubble map
    b = pd.read_csv(SOURCE_DATA / "panel_b_source.csv")
    gj = json.loads(GEOJSON.read_text(encoding="utf-8"))
    polys, label = [], {}
    for f in gj["features"]:
        p = f["properties"]
        if p.get("CONTINENT") == "Antarctica":
            continue
        polys += [r for r in polygons(f["geometry"]) if max(px for px, _ in r) > equal_earth(-168, 0)[0]]
        for code in {p["ISO_A3"], p["ADM0_A3"], p["ISO_A3_EH"], p["WB_A3"]}:
            if code and code != "-99":
                label.setdefault(code, (p["LABEL_X"], p["LABEL_Y"]))
    label.update(SMALL)
    missing = sorted(set(b.iso3) - set(label))
    assert not missing, f"no map position for {missing}"
    xy = [equal_earth(*label[i]) for i in b.iso3]
    b["x"], b["y"] = [p[0] for p in xy], [p[1] for p in xy]
    b = b.sort_values("studies", ascending=False)

    head("b", "Look north for economic evidence (mostly)",
         "Bubble area = economic evaluations naming the country; colour = World Bank income group")
    x, y = cards["b"]
    lx = x + 40
    for g in ["High income", "Upper middle income", "Lower middle income", "Low income"]:
        bg.add_patch(Circle((lx + 5, y + 72), 5, facecolor=INC[g], edgecolor="none", alpha=.85))
        t = T(lx + 15, y + 76, g, 11)
        lx += 15 + 6.3 * len(g) + 22
    T(x + 40, y + 101, "Evaluations", 11, color=MUTED, weight="bold")
    kx = x + 124
    for n in (100, 1000, 5000):
        rad = (n * K) ** .5 / 2 / PT            # marker diameter in pt -> radius in px
        bg.add_patch(Circle((kx + rad, y + 97), rad, facecolor="none", edgecolor="#8A8274", lw=.7))
        T(kx + 2 * rad + 5, y + 101, f"{n:,}", 11, color=MUTED)
        kx += 2 * rad + 5 + 6.3 * len(f"{n:,}") + 20
    ax = axes(x + 10, y + 124, x + CW - 10, y + CH - 10)
    ax.add_collection(PolyCollection(polys, facecolor=LAND, edgecolor=CARD, linewidth=.35, zorder=1))
    ax.scatter(b.x, b.y, s=b.studies * K, c=[INC[i] for i in b.income], alpha=.8, edgecolor=CARD, linewidth=.5,
               zorder=3)
    ax.set_xlim(equal_earth(-168, 0)[0], equal_earth(180, 0)[0])
    ax.set_ylim(equal_earth(0, -56)[1], equal_earth(0, 78)[1])
    ax.set_aspect("equal")
    ax.set_anchor("C")
    ax.axis("off")

    # ---- 2c evaluation types
    c = pd.read_csv(SOURCE_DATA / "panel_c_source.csv").set_index("year")
    head("c", "Cost-utility analyses hold a growing share", "Share of economic evaluations by type, per year")
    x, y = cards["c"]
    ax = axes(x + 58, y + 80, x + CW - 150, y + CH - 36)
    ax.stackplot(c.index, *[c[t] for t, _ in C_TYPES], colors=[col for _, col in C_TYPES], edgecolor=CARD,
                 linewidth=.8, zorder=2)
    bottom = 0
    for t, col in C_TYPES:
        v = c.loc[2025, t]
        cu = t == "Cost-utility"
        ax.text(2025.4, bottom + v / 2, f"{t}\n{v:.0f}%", va="center", ha="left", fontsize=11 * PT,
                linespacing=1.2, color=BLUE if cu else "#3E3B37", weight="bold" if cu else "normal")
        bottom += v
    ax.set(xlim=(2010, 2025), ylim=(0, 100))
    ax.set_xticks([2010, 2015, 2020, 2025])
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])

    # ---- 2d income settings, 2010 vs 2025
    d = pd.read_csv(SOURCE_DATA / "panel_d_source.csv")
    rows = ["High income", "Upper middle income", "Lower middle income", "Low income"]
    sh = d.pivot(index="group", columns="year", values="share").reindex(rows)
    head("d", "The L&MICs’ share has doubled, mostly in upper-middle-income settings",
         "Share of all studies published in 2010 and 2025 that focus on each income setting")
    x, y = cards["d"]
    bg.add_patch(Circle((x + 45, y + 72), 5, facecolor=PALE, edgecolor="none"))
    T(x + 55, y + 76, "2010", 11)
    bg.add_patch(Circle((x + 100, y + 72), 5, facecolor="#6B665F", edgecolor="none"))
    T(x + 110, y + 76, "2025 (income colour)", 11)
    ax = axes(x + 190, y + 112, x + CW - 120, y + CH - 40)
    n = len(rows)
    for gx in (0, 25, 50):
        ax.axvline(gx, color=GRID, lw=.8, zorder=0)
    for i, k in enumerate(rows):
        yy, a0, a1, col = n - 1 - i, sh.loc[k, 2010], sh.loc[k, 2025], INC[k]
        hi = k == "Upper middle income"
        if abs(a1 - a0) > 1.2:
            ax.annotate("", xy=(a1 - (.9 if a1 > a0 else -.9), yy), xytext=(a0, yy),
                        arrowprops=dict(arrowstyle="-|>", color=col, lw=2.4 if hi else 1.6, mutation_scale=9,
                                        shrinkA=4, shrinkB=0), zorder=2)
        else:
            ax.plot([a0, a1], [yy, yy], color=col, lw=1.6, zorder=2)
        ax.scatter([a0], [yy], s=70, color=PALE, zorder=3, edgecolor="none")
        ax.scatter([a1], [yy], s=95 if hi else 75, color=col, zorder=4, edgecolor="none")
        r0, r1 = round(a0), round(a1)
        lo, up = (r0, r1) if a0 <= a1 else (r1, r0)
        ax.text(min(a0, a1) - 1.8, yy, f"{lo}%", ha="right", va="center", fontsize=11 * PT, color=MUTED)
        ax.text(max(a0, a1) + 1.8, yy, f"{up}%", ha="left", va="center", fontsize=11 * PT, color=MUTED)
        ch = r1 - r0
        txt = "no change" if ch == 0 else f"{'+' if ch > 0 else '−'}{abs(ch)} {'pt' if abs(ch) == 1 else 'pts'}"
        ax.text(61, yy, txt, ha="left", va="center", fontsize=12 * PT, color=col if hi else "#3E3B37",
                weight="bold" if hi else "normal", clip_on=False)
    ax.text(61, n - .35, "Change", ha="left", va="bottom", fontsize=11 * PT, color=MUTED, clip_on=False)
    ax.set_yticks(range(n - 1, -1, -1))
    ax.set_yticklabels(rows, fontsize=12 * PT, color=INK)
    ax.tick_params(axis="y", pad=4)
    ax.set(xlim=(-6, 56), ylim=(-.6, n - .4))
    ax.set_xticks([0, 25, 50])
    ax.set_xticklabels(["0%", "25%", "50%"])

    # ---- footer (Figure 3: rule, then one note per panel with a bold label)
    bg.plot([PAD, W - PAD], [foot_y, foot_y], color=CARDLINE, lw=1 * PT)
    ly = foot_y + 22
    T(PAD, ly, "Base:", 12, weight="bold")
    T(PAD + 38, ly, f"HEE v3b, {NUM['n_studies']:,} studies; 2b and 2c: {NUM['n_evaluations']:,} economic "
      "evaluations (standalone reviews excluded).", 12, color=MUTED)
    for lab, first, rest in foot_lines:
        ly += 19
        T(PAD, ly, lab, 12, weight="bold")
        T(PAD + (30 if lab else 0), ly, first, 12, color=MUTED)
        for line in rest:
            ly += 19
            T(PAD, ly, line, 12, color=MUTED)

    for ext in ("png", "pdf", "svg"):
        fig.savefig(OUT / f"figure2.{ext}", dpi=300 if ext == "png" else None, facecolor=PAPER)
    plt.close(fig)
    (OUT / "figure2_notes.txt").write_text("\n".join(f"{lab} {t}".strip() for lab, t in foot) + "\n", encoding="utf-8")
    print("wrote", OUT, f"({W} x {H} px at 1x)")


if __name__ == "__main__":
    main()
