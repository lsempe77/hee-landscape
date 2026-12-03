"""Manuscript overview figure 'the global health research gap', v2 (1 Dec 2026): butterfly + topics, HEE v3b.

A simpler two-panel alternative to v1 (build_research_gap_figure_v1.py, kept) for the manuscript:
  A  butterfly (back-to-back bars): for each GBD level-2 cause shown in v1 (>= 1% of disease-coded studies), its
     share of HIC/UMIC single-country disease-coded studies (left) and of LIC/LMIC ones (right), one 0-25% scale on
     both sides; rows sorted by the gap (HIC/UMIC-leaning first). A study coded to several causes counts in each,
     so each side adds up to more than 100%. Replaces v1's panels A (overall share) and B (log ratio).
  B  v1's panel C: topics with the highest and lowest share of single-country studies in LICs/LMICs.
  C  v1's panel D: LIC/LMIC share by intervention type (kept for reference at the owner's request, 1 Dec 2026).

Numbers come from v1's compute(), so both versions always agree. Income: World Bank group of the country studied in
the publication year; HICs/UMICs = high + upper-middle income, LICs/LMICs = lower-middle + low income (team request,
1 Dec 2026). Titles: suggestions in titles() (the owner is writing the final wording).

Usage (no API calls):
    HEE_BASE=v3b python scripts/build_research_gap_figure_v2.py [--out exports/manuscript_overview_v5]
"""
import argparse
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_research_gap_figure_v1 as v1  # noqa: E402  (data, helpers, palette)
from build_research_gap_figure_v1 import el, text, pct, fit, text_w, esc, LO_NAME, HI_NAME, LO_ADJ, HI_ADJ  # noqa: E402

C = dict(v1.C, hi="#2F6B9A")      # HIC/UMIC bars need a real colour in a butterfly (v1's grey was 'the rest')
A_MAX = 0.25
SIMILAR = 1.10        # ratio band counted as "similar in both" (1/1.1 to 1.1)
DOTS_HI = "#A9C1D6"   # light tint of the HIC/UMIC blue for the unfilled dots in panel C


def titles(d):
    """Suggested figure and panel titles (1 Dec 2026, for the owner to edit); numbers filled from the data."""
    it = {x["cause"]: x for g in d["A_B"]["groups"] for x in g["items"]}
    ri, hiv, ntd, ca = (it[k] for k in ("Respiratory infections and tuberculosis",
                                       "HIV/AIDS and sexually transmitted infections",
                                       "Neglected tropical diseases and malaria", "Neoplasms"))
    lead_lo = max(it.values(), key=lambda x: x["p_lo"])
    lead_hi = max(it.values(), key=lambda x: x["p_hi"])
    assert lead_lo is ri and lead_hi is ca, (lead_lo["cause"], lead_hi["cause"])
    iv = [x["p_lo"] for x in d["D"]["interventions"]]
    return {
        "title": "Where a study is set shapes which diseases it covers",
        "subtitle": (f"Infections lead research in {LO_NAME} (respiratory infections and TB {pct(ri['p_lo'])}, "
                     f"HIV {pct(hiv['p_lo'])}, malaria and neglected tropical diseases {pct(ntd['p_lo'])} of studies), "
                     f"while cancer leads in {HI_NAME} ({pct(ca['p_hi'])}). Only {100 * d['D']['p_lo_all']:.1f}% of "
                     f"the {d['D']['n_single']:,} single-country studies are set in {LO_NAME}."),
        "A": f"Cancer dominates {HI_ADJ} research; infections lead in {LO_NAME}",
        "B": f"A few topics are mostly {LO_ADJ}; many have almost none",
        "C": f"{LO_NAME} make up {pct(min(iv))}–{pct(max(iv))} of every intervention type",
    }


def build_svg(d, per=10):
    T = titles(d)
    # rows in v1's order (owner, 1 Dec 2026): GBD level-1 group, then overall share of disease-coded studies
    groups = d["A_B"]["groups"]
    for g in groups:
        for it in g["items"]:
            # bold the larger share unless the two are within 10% of each other (e.g. Eye and ear, 2.0% vs 2.1%)
            it["band"] = 0 if it["ratio"] < 1 / SIMILAR else (1 if it["ratio"] <= SIMILAR else 2)
    n_rows = sum(len(g["items"]) for g in groups)

    W = 1440
    TOP, ROW, HEAD, GAP = 112, 28, 32, 12
    BOTTOM = TOP + n_rows * ROW + len(groups) * HEAD + (len(groups) - 1) * GAP
    H = BOTTOM + 48
    out = []

    # ---------- A: butterfly
    LX, LW = 12, 900
    CEN = LX + LW / 2
    LAB_W = 244
    SP_L, SP_R = CEN - LAB_W / 2, CEN + LAB_W / 2
    BW = 286
    xl = lambda p: SP_L - p / A_MAX * BW  # noqa: E731
    xr = lambda p: SP_R + p / A_MAX * BW  # noqa: E731
    out.append(el("rect", x=LX, y=8, width=LW, height=H - 16, rx=10, fill=C["card"], stroke=C["cardline"],
                  stroke_width=1.2))
    out.append(text(LX + 16, 34, "A", 15, 700))
    out.append(text(LX + 34, 34, T["A"], 13, 700))
    out.append(text(LX + 34, 52, "Share of each setting's single-country disease-coded studies on each GBD cause; a study "
                                 "coded to several causes counts in each", 11, 500, C["muted"]))
    nb = d["A_B"]["n_single_coded"]
    out.append(text(SP_L - 4, 80, f"{HI_NAME}", 12.5, 700, C["hi"], "end"))
    out.append(text(SP_L - 4, 94, f"n = {nb['hi']:,} studies", 10.5, 500, C["muted"], "end"))
    out.append(text(SP_R + 4, 80, f"{LO_NAME}", 12.5, 700, C["lo"]))
    out.append(text(SP_R + 4, 94, f"n = {nb['lo']:,} studies", 10.5, 500, C["muted"]))
    ticks = (0, .05, .10, .15, .20, .25)
    for p in ticks:
        for x in (xl(p), xr(p)):
            out.append(el("line", x1=x, x2=x, y1=TOP - 4, y2=BOTTOM, stroke=C["axis"] if p == 0 else C["grid"],
                          stroke_width=1.2 if p == 0 else 1, stroke_dasharray=None if p == 0 else "3,3"))
            out.append(text(x, BOTTOM + 16, f"{p * 100:.0f}%", 10.5, 600, C["muted"], "middle"))
    y = TOP
    items = []
    for gi, grp in enumerate(groups):
        if gi:
            y += GAP
        out.append(el("rect", x=LX + 12, y=y, width=LW - 24, height=24, rx=4, fill=C["ink"], fill_opacity=.07))
        out.append(el("rect", x=LX + 12, y=y, width=5, height=24, rx=2, fill=C["ink"]))
        out.append(text(LX + 26, y + 16, grp["title"].upper(), 11, 700, C["ink"], letter_spacing="0.06em"))
        y += HEAD
        for it in grp["items"]:
            items.append(it)
            mid = y + ROW / 2
            tip = (f"{it['name']}: {100 * it['p_hi']:.1f}% of {HI_ADJ} studies (n = {it['n_hi']:,}) vs "
                   f"{100 * it['p_lo']:.1f}% of {LO_ADJ} studies (n = {it['n_lo']:,})")
            wl, wr = max(SP_L - xl(it["p_hi"]), 2), max(xr(it["p_lo"]) - SP_R, 2)
            g = [el("title", tip),
                 el("rect", x=LX + 12, y=y + 1, width=LW - 24, height=ROW - 2, rx=3, fill=C["strip"], fill_opacity=.45),
                 el("rect", x=SP_L - wl, y=mid - 8, width=wl, height=16, rx=2.5, fill=C["hi"]),
                 el("rect", x=SP_R, y=mid - 8, width=wr, height=16, rx=2.5, fill=C["lo"]),
                 text(SP_L - wl - 5, mid + 4, pct(it["p_hi"]), 11, 700 if it["band"] == 0 else 500, C["ink"], "end", class_="num"),
                 text(SP_R + wr + 5, mid + 4, pct(it["p_lo"]), 11, 700 if it["band"] == 2 else 500, C["ink"], class_="num"),
                 text(CEN, mid + 4, fit(it["name"], 11.5, LAB_W - 12), 11.5, 500, C["ink"], "middle")]
            out.append("<g class=\"row\">" + "".join(g) + "</g>")
            y += ROW

    # ---------- B: topics (v1 panel C), C below: intervention types (v1 panel D)
    RX, RW = 932, 496
    D_H = 262
    C_H = H - 16 - D_H - 14
    out.append(el("rect", x=RX, y=8, width=RW, height=C_H, rx=10, fill=C["card"], stroke=C["cardline"],
                  stroke_width=1.2))
    out.append(text(RX + 16, 34, "B", 15, 700))
    out.append(text(RX + 34, 34, T["B"], 13, 700))
    out.append(text(RX + 34, 52, f"Share of each topic's single-country studies in {LO_NAME}", 11, 500, C["muted"]))
    tp = d["C"]["topics"]
    top = sorted(tp, key=lambda t: (-t["p_lo"], -t["n"]))[:per]
    low = sorted(tp, key=lambda t: (t["p_lo"], -t["n"]))[:per]
    low.sort(key=lambda t: (-t["p_lo"], -t["n"]))   # shown from ~1% down to 0% last (owner, 1 Dec 2026)
    LBL_R, DX0, DX1 = RX + 276, RX + 290, RX + RW - 40
    dx = lambda p: DX0 + p * (DX1 - DX0)  # noqa: E731
    head_h, list_gap = 22, 12
    y0, yb = TOP - 8, 8 + C_H - 26
    step = (yb - y0 - 2 * head_h - list_gap) / (2 * per)
    for p in (0, .25, .5, .75, 1):
        out.append(el("line", x1=dx(p), x2=dx(p), y1=y0 - 4, y2=yb, stroke=C["axis"] if p == 0 else C["grid"],
                      stroke_dasharray=None if p == 0 else "3,3"))
        out.append(text(dx(p), y0 - 12, f"{p * 100:.0f}%", 10.5, 600, C["muted"], "middle"))
        out.append(text(dx(p), yb + 16, f"{p * 100:.0f}%", 10.5, 600, C["muted"], "middle"))
    base = d["C"]["p_lo_all_topics"]
    out.append(el("line", x1=dx(base), x2=dx(base), y1=y0 - 4, y2=yb, stroke=C["lo"], stroke_width=1.3,
                  stroke_dasharray="4,3"))
    out.append(text(dx(base) + 5, y0 + 14, f"all topics {pct(base)}", 9.5, 700, C["lo"]))
    out.append(text(LBL_R, y0 - 12, "n", 10, 600, C["muted"], "end"))
    y = y0
    for title, lst in ((f"HIGHEST {LO_ADJ} SHARE", top), (f"LOWEST {LO_ADJ} SHARE", low)):
        out.append(text(RX + 16, y + 14, title, 10.5, 700, C["ink"], letter_spacing="0.06em"))
        y += head_h
        for t in lst:
            mid = y + step / 2
            nw = text_w(f" {t['n']:,}", 10)
            lab = fit(t["label"], 11, LBL_R - RX - 20 - nw)
            px = dx(t["p_lo"])
            tip = f"{t['label']}: {100 * t['p_lo']:.1f}% in {LO_NAME} ({t['n_lo']:,} of {t['n']:,} single-country studies)"
            out.append("<g class=\"row\">" + el("title", tip) +
                       el("rect", x=RX + 10, y=y + 1, width=RW - 20, height=step - 2, fill="transparent") +
                       text(LBL_R - nw - 4, mid + 4, lab, 11, 500, C["ink"], "end") +
                       text(LBL_R, mid + 4, f"{t['n']:,}", 10, 500, C["muted"], "end", class_="num") +
                       el("line", x1=dx(0), x2=px, y1=mid, y2=mid, stroke=C["lo"], stroke_width=1.6,
                          stroke_opacity=.45) +
                       el("circle", cx=px, cy=mid, r=4.2, fill=C["lo"], stroke=C["card"], stroke_width=1.5) +
                       text(px + 8, mid + 4, pct(t["p_lo"]), 10.5, 700, C["ink"], class_="num") + "</g>")
            y += step
        y += list_gap
    v1.draw_interventions(d, out, RX, RW, 8 + C_H + 14, D_H, "C", T["C"], {"hi": DOTS_HI})
    return W, H, "\n".join(out)


def page(d):
    W, H, svg = build_svg(d)
    T = titles(d)
    ab, cc = d["A_B"], d["C"]
    nb = ab["n_single_coded"]
    notes = [
        f"<b>Base:</b> HEE v3b, {d['n_studies']:,} studies. <b>Income groups:</b> {HI_NAME} = high and upper-middle "
        f"income; {LO_NAME} = lower-middle and low income; World Bank group of the country studied in the publication "
        "year. All panels use single-country studies.",
        f"<b>A.</b> GBD 2023 level-2 causes coded from each study’s title and abstract. Single-country disease-coded "
        f"studies: {HI_ADJ} n = {nb['hi']:,}, {LO_ADJ} n = {nb['lo']:,}. A study coded to several causes counts in "
        f"each, so each side adds up to more than 100%. Causes under 1% of all {d['n_disease_coded']:,} disease-coded "
        f"studies not shown ({', '.join(ab['left_out_below_1pct'])}). Rows as in v1: GBD level-1 group, then "
        f"share of all disease-coded studies. Bold: the larger share, unless the two are within {100 * (SIMILAR - 1):.0f}% of each other.",
        f"<b>B.</b> Topics from clustering titles and abstracts; labels are each topic’s first two keywords; n = "
        f"single-country studies on the topic. {cc['n_topics']} topics with at least {cc['min_n']} such studies "
        f"({cc['n_single_with_topic']:,} studies). Dashed line: all topics ({pct(cc['p_lo_all_topics'])} {LO_NAME}).",
        f"<b>C.</b> Main intervention type; {d['D']['n_single']:,} single-country studies; each block of 100 dots "
        f"shows the {LO_ADJ} share (ochre) and the {HI_ADJ} share (blue).",
    ]
    sw = lambda c: f'<span class="sw" style="background:{c}"></span>'  # noqa: E731
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Global health research gap</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,600;6..72,700&display=swap" rel="stylesheet"/>
<style>
:root {{ --paper:{C['paper']}; --ink:{C['ink']}; --muted:{C['muted']}; --rule:{C['cardline']}; }}
html, body {{ margin:0; background:var(--paper); color:var(--ink); font-family:Inter, system-ui, sans-serif; }}
.sheet {{ max-width:1460px; margin:0 auto; padding:28px 16px 32px; box-sizing:border-box; }}
header {{ border-bottom:2px solid var(--ink); padding-bottom:16px; margin-bottom:14px; }}
.kicker {{ display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; font-size:11px; font-weight:600;
  letter-spacing:.14em; text-transform:uppercase; color:var(--muted); margin-bottom:10px; }}
h1 {{ font-family:Newsreader, Georgia, serif; font-size:40px; line-height:1.1; margin:0 0 8px; letter-spacing:-.01em; }}
.standfirst {{ font-family:Newsreader, Georgia, serif; font-size:18px; line-height:1.45; margin:0; color:#2C2A27; max-width:1100px; }}
.placeholder {{ background:#EFE6D2; border:1px dashed #C9B98F; border-radius:4px; padding:0 6px; }}
.legend {{ display:flex; flex-wrap:wrap; align-items:center; gap:6px; font-size:12px; margin:0 0 14px; }}
.sw {{ display:inline-block; width:12px; height:12px; border-radius:2px; margin-left:10px; }}
svg {{ display:block; width:100%; height:auto; font-family:Inter, system-ui, sans-serif; }}
svg text {{ user-select:none; }}
svg .num {{ font-variant-numeric:tabular-nums; }}
svg g.row:hover > rect:first-of-type {{ fill:#E3D9C7; fill-opacity:1; }}
footer {{ margin-top:14px; padding-top:10px; border-top:1px solid var(--rule); font-size:12px; line-height:1.55; color:var(--muted); }}
footer p {{ margin:0 0 4px; }} footer b {{ color:var(--ink); }}
</style>
</head>
<body>
<article class="sheet">
<header>
  <div class="kicker"><span>HEE evidence map · draft overview figure (v2) · suggested titles</span><span>Base: {d['n_studies']:,} studies (v3b)</span></div>
  <h1>{esc(T["title"])}</h1>
  <p class="standfirst">{esc(T["subtitle"])}</p>
</header>
<div class="legend">{sw(C['hi'])}{HI_NAME} (high and upper-middle income){sw(C['lo'])}{LO_NAME} (lower-middle and low income)</div>
<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc('Figure. A: share of each income setting’s studies on each GBD cause, HICs/UMICs left and LICs/LMICs right. B: topics with the highest and lowest LIC/LMIC share. C: LIC/LMIC share by intervention type.')}">
<rect width="{W}" height="{H}" fill="{C['paper']}"/>
{svg}
</svg>
<footer>{''.join(f'<p>{n}</p>' for n in notes)}</footer>
</article>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(v1.P.ROOT, "exports", "manuscript_overview_v5"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    d = v1.compute()
    path = os.path.join(a.out, "research_gap_figure_v2_butterfly.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(page(d))
    items = sorted((it for g in d["A_B"]["groups"] for it in g["items"]), key=lambda it: -(it["p_hi"] - it["p_lo"]))
    with open(os.path.join(a.out, "panel_v2_butterfly_source.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cause", "label", "n_single_hi", "share_hi", "n_single_lo", "share_lo", "diff_lo_minus_hi_pp"])
        for it in items:
            w.writerow([it["cause"], it["name"], it["n_hi"], f"{it['p_hi']:.4f}", it["n_lo"], f"{it['p_lo']:.4f}",
                        f"{100 * (it['p_lo'] - it['p_hi']):.1f}"])
    print("wrote", path)


if __name__ == "__main__":
    main()
