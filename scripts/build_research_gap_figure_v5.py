"""Manuscript Figure 3 (formerly 'the global health research gap'), v5 (2 Dec 2026), on HEE v3b.

v5 = v4 without the "none of N in LICs/LMICs" wording on the 3c rows (owner, 2 Dec 2026); larger 3c text and the
narrower 3a/3b card are kept. Writes exports/manuscript_figure3_v5/.

v4 = v3 with panel 3c easier to read (owner, 2 Dec 2026):
- larger topic labels, n and value labels;
- topics with no LIC/LMIC evaluation say so on the row ("none of 153 in LICs/LMICs"), so a bare 100% does not
  read as a claim that no such study exists anywhere; the "100%" stays at the end of the line.
- 3a/3b card narrower (owner): 3b axis starts at 1/4x (lowest cause is about 1/4.2x; 1/8x was empty) with
  tighter spacing, 3b pulled closer to 3a; the 88 px saved go to the 3c/3d column (wider plot, longer labels).
Same data as v3. Writes exports/manuscript_figure3_v4/.


v3 = v1 with Brian Hutchinson's comments (2 Dec 2026), agreed by the owner ("align with what Brian asks"):
- base: economic evaluations only (not a review, or a review that reports its own evaluation; as manuscript Figure
  2c), so "economic evaluations" in the titles is accurate; every number is recomputed on that base;
- panel labels 3a-3d; kicker "Health economic evaluations" (no base in the upper right: each panel's base is in the
  footer "Base" line instead, so the cited bases are consistent); Brian's title, standfirst, panel titles,
  subtitles and footer notes; UMIC/HIC order in names;
- 3c: no "all topics" line; the bottom list is the highest UMIC/HIC share (the inverse of the lowest LIC/LMIC
  share), drawn in the UMIC/HIC grey;
- legend group headings larger, bold and in ink.
Writes exports/manuscript_figure3_v3/ (HTML, numbers JSON, panel CSVs; PNG made separately with headless Chrome).

v1 docstring follows.

Manuscript overview figure 'the global health research gap', v1 (1 Dec 2026), on HEE v3b (56,349 studies).

Redraws the hand-made draft exports/manuscript_overview_v4/the_global_health_research_gap.html from the data, with
every aggregated income comparison as HICs + UMICs versus LICs + LMICs (team request, 1 Dec 2026). The draft's
panel B values and intervention counts were not reproducible from v3b (its panel A shares were), so all numbers here
are computed. Titles: suggestions in titles() (the owner is writing the final wording).

Panels (same layout as the draft):
  A  share of disease-coded studies (47,096 of 56,349) on each GBD level-2 cause shown (>= 1%); a study coded to
     several causes counts in each, so shares add up to more than 100%. Income plays no part.
  B  income lean: log2( share of LIC/LMIC single-country disease-coded studies on the cause
                        / share of HIC/UMIC single-country disease-coded studies on the cause ),
     as in the site's disease figure (build_gbd_figures_v3.circular) but with the new grouping. Drawn on a ratio
     axis. Open dot: fewer than 30 LIC/LMIC studies on the cause.
  C  topics (topic_map clusters, labels = first two keywords as in manuscript Figure 4) with the highest and the
     lowest share of single-country studies in LICs/LMICs; topics with >= 30 single-country studies with an income
     group. One shared axis (the HIC/UMIC side sits at 98-100% for most topics, so two separate scales say little).
  D  LIC/LMIC share of single-country studies by intervention type (10 x 10 dots = 100%).

Income group: World Bank group of the country studied in the publication year (income_group_pubyear, the paper
rule). "Single-country" = geo_scope single_country with an income group.

Usage (no API calls):
    HEE_BASE=v3b python scripts/build_research_gap_figure_v1.py [--out exports/manuscript_overview_v5]
Writes the figure with and without panel D, the numbers (JSON) and one CSV per panel.
"""
import argparse
import csv
import html
import json
import math
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hee_paths_v3 as P  # noqa: E402

if P.BASE != "v3b":
    sys.exit("Run with HEE_BASE=v3b (the analysis base since 1 Dec 2026).")
# data/v3b has the intervention classes under a v3b name
P.INTERVENTION_CLASS = P.DATA / "hee_intervention_class_v3b.csv"
import income_pubyear_figure_data_v2 as fd  # noqa: E402

COL = fd.CODINGS["pubyear"]
HI = {"High income", "Upper middle income"}          # HICs + UMICs
LO = {"Lower middle income", "Low income"}           # LICs + LMICs
MIN_SHARE_A = 0.0095   # v3 (2 Dec 2026): 1% after rounding, so Nutritional deficiencies (0.97%) stays
MIN_N_TOPIC = 30
SMALL_N_B = 30

L1_ORDER = [("Non-communicable diseases", "ncd", "Non-communicable diseases"),
            ("Communicable, maternal, neonatal, and nutritional diseases", "cmnn",
             "Communicable, maternal, neonatal & nutritional"),
            ("Injuries", "inj", "Injuries")]
LABEL = {
    "HIV/AIDS and sexually transmitted infections": "HIV/AIDS & STIs",
    "Respiratory infections and tuberculosis": "Respiratory infections & TB",
    "Enteric infections": "Enteric (diarrhoeal) infections",
    "Neglected tropical diseases and malaria": "Malaria & neglected tropical diseases",
    "Other infectious diseases": "Other infectious",
    "Infections, disease not stated": "Infection, type not stated",
    "Maternal and neonatal disorders": "Maternal & neonatal",
    "Nutritional deficiencies": "Nutritional deficiencies",
    "Neoplasms": "Cancers (neoplasms)",
    "Cardiovascular diseases": "Cardiovascular",
    "Chronic respiratory diseases": "Chronic respiratory",
    "Digestive diseases": "Digestive",
    "Neurological disorders": "Neurological",
    "Mental disorders": "Mental disorders",
    "Substance use disorders": "Substance use",
    "Diabetes and kidney diseases": "Diabetes & kidney",
    "Skin and subcutaneous diseases": "Skin",
    "Sense organ diseases": "Eye and ear",
    "Musculoskeletal disorders": "Musculoskeletal",
    "Other non-communicable diseases": "Other non-communicable",
    "Transport injuries": "Transport injuries",
    "Unintentional injuries": "Unintentional injuries",
    "Self-harm and interpersonal violence": "Self-harm & violence",
    "Injuries, cause not stated": "Injury, cause not stated",
}

C = {"paper": "#FAF7F2", "card": "#F3EEE5", "cardline": "#DCD2C2", "strip": "#ECE5D9", "ink": "#141414",
     "muted": "#5C5852", "grid": "#E2DACD", "axis": "#B8AFA0",
     "ncd": "#1F5A7A", "cmnn": "#C2592B", "inj": "#5E4B7A",
     "lo": "#EE9572", "lo_line": "#C95A30", "hi": "#8DB2E0", "hi_line": "#2F68B0"}  # v3 (owner, 2 Dec 2026): blue/orange income
LO_NAME, HI_NAME = "LICs/LMICs", "UMICs/HICs"
LO_ADJ, HI_ADJ = "LIC/LMIC", "UMIC/HIC"  # as adjectives ("LIC/LMIC studies")


def titles(d):
    """Suggested figure and panel titles (1 Dec 2026, for the owner to edit); numbers filled from the data."""
    items = {it["cause"]: it for g in d["A_B"]["groups"] for it in g["items"]}
    top = max(items.values(), key=lambda it: it["share"])
    assert top["cause"] == "Neoplasms", top["cause"]
    iv = d["D"]["interventions"]
    assert iv[0]["key"] == "pharmaceutical" or iv[0]["name"].startswith("Pharma"), iv[0]
    p = f"{100 * d['D']['p_lo_all']:.1f}".replace(".", "·")
    return {
        "kicker": "Health economic evaluations",
        "title": "Context shapes the focus of health research: diseases, topics, and interventions",
        "subtitle": (f"Of {d['D']['n_single']:,} economic evaluations of interventions delivered in a single country, "
                     f"{p}% are in {LO_NAME}. Research there leans toward communicable diseases, nutrition, and "
                     f"maternal and newborn health. Certain topics (e.g., {EXAMPLES}) have almost no {LO_ADJ} "
                     "evaluations."),
        "A": "Cancer is the most frequently studied disease area",
        "B": f"Communicable causes lean toward {LO_NAME}",
        "C": "Higher income countries dominate certain topics, lower income countries dominate few",
        "D": "Pharmaceuticals are the most evaluated intervention",
        "A_sub": "Targeted disease. A study can be coded to more than one (% sum >100)",
        "B_sub": f"Cause’s share of {LO_ADJ} evaluations ÷ its share of {HI_ADJ} evaluations",
        "C_sub": "Among topics, the share of evaluations in specified income groups; n = total evaluations",
        "D_sub": "Number of evaluations of intervention types, and income group shares; 100 dots = 100%",
    }


EXAMPLES = "dementia, pancreatic cancer and pain relief"   # checked against panel C's lowest topics in main()


def is_evaluation(r):
    """Economic evaluation: not a review, or a review that reports its own evaluation (as manuscript Figure 2c)."""
    return r["review_type"] == "Not identified as a review" or r["review_has_original_evaluation"] == "Yes"


# ------------------------------------------------------------------ data
def compute():
    rows, _, _ = fd.load(None)
    n_records = len(rows)
    rows = [r for r in rows if is_evaluation(r)]
    gbd, l1 = defaultdict(set), {}
    for r in fd.read(str(P.GBD_DISEASE_LONG)):
        gbd[r["record_id"]].add(r["grp"])
        l1[r["grp"]] = r["l1"]
    for r in rows:
        r["gbd"] = gbd.get(r["record_id"], set())
    n_all = len(rows)
    coded = [r for r in rows if r["gbd"]]
    single = fd.single(rows, COL)
    side = lambda r: "lo" if r[COL] in LO else "hi"  # noqa: E731

    # A + B (v3, owner 2 Dec 2026: 3a uses the same single-country disease-coded evaluations as 3b, one base throughout)
    sc = [r for r in single if r["gbd"]]
    share = Counter(g for r in sc for g in r["gbd"])
    nb = Counter(side(r) for r in sc)
    cb = {k: Counter() for k in ("lo", "hi")}
    for r in sc:
        for g in r["gbd"]:
            cb[side(r)][g] += 1
    groups = []
    for l1_name, key, title in L1_ORDER:
        items = []
        for g in sorted((g for g in share if l1[g] == l1_name and share[g] / len(sc) >= MIN_SHARE_A),
                        key=lambda g: -share[g]):
            pl, ph = cb["lo"][g] / nb["lo"], cb["hi"][g] / nb["hi"]
            items.append({"cause": g, "name": LABEL[g], "n": share[g], "share": share[g] / len(sc),
                          "n_lo": cb["lo"][g], "n_hi": cb["hi"][g], "p_lo": pl, "p_hi": ph,
                          "lean": math.log2(pl / ph), "ratio": pl / ph})
        groups.append({"key": key, "title": title, "items": items})
    left_out_a = sorted((LABEL[g] for g in share if share[g] / len(sc) < MIN_SHARE_A))

    # C
    st = [r for r in single if r["cluster"] not in ("", "-1")]
    by = defaultdict(lambda: [0, 0])
    for r in st:
        by[r["cluster"]][0] += 1
        by[r["cluster"]][1] += side(r) == "lo"
    terms = {r["cluster"]: r["terms"] for r in fd.read(str(P.TOPIC_LABELS))}
    topics = [{"cluster": c, "label": "; ".join(t.strip() for t in terms[c].split(";")[:2]), "n": n, "n_lo": k,
               "p_lo": k / n} for c, (n, k) in by.items() if n >= MIN_N_TOPIC]
    p_lo_topics = sum(v[1] for v in by.values()) / len(st)

    # D
    ni = Counter(r["interv"] for r in single)
    nl = Counter(r["interv"] for r in single if side(r) == "lo")
    interv = [{"key": k, "name": fd.INTERVENTIONS.get(k, k), "n": ni[k], "n_lo": nl[k], "p_lo": nl[k] / ni[k]}
              for k, _ in ni.most_common()]
    p_lo_single = sum(nl.values()) / len(single)

    return {
        "base": "HEE v3b, economic evaluations", "n_records": n_records, "n_studies": n_all,
        "n_disease_coded": len(sc), "n_disease_coded_any_geo": len(coded), "n_topics_formed": len(terms),
        "grouping": {"hi": sorted(HI), "lo": sorted(LO), "income_column": COL},
        "A_B": {"groups": groups, "left_out_below_1pct": left_out_a, "n_single_coded": dict(nb)},
        "C": {"topics": topics, "n_single_with_topic": len(st), "p_lo_all_topics": p_lo_topics,
              "n_topics": len(topics), "min_n": MIN_N_TOPIC},
        "D": {"interventions": interv, "n_single": len(single), "p_lo_all": p_lo_single},
    }


# ------------------------------------------------------------------ svg helpers
def esc(s):
    return html.escape(str(s), quote=True)


def el(tag, text=None, title=None, **a):
    attrs = " ".join(f'{k.rstrip("_").replace("_", "-")}="{esc(v)}"' for k, v in a.items() if v is not None)
    inner = (f"<title>{esc(title)}</title>" if title else "") + (esc(text) if text is not None else "")
    return f"<{tag} {attrs}>{inner}</{tag}>" if inner else f"<{tag} {attrs}/>"


def text(x, y, s, size=12, weight=500, fill=C["ink"], anchor="start", **a):
    return el("text", s, x=round(x, 1), y=round(y, 1), font_size=size, font_weight=weight, fill=fill,
              text_anchor=anchor, **a)


def pct(p, small=True):
    v = 100 * p
    if small and 0 < v < 0.5:
        return "<1%"
    return f"{v:.0f}%"


def ratio_label(e):
    return f"{2 ** e:.0f}×" if e >= 0 else f"1/{2 ** -e:.0f}×"


def text_w(s, size):
    """Rough Inter width (px) for layout decisions."""
    return len(s) * size * 0.54


def wrap(s, size, maxw):
    lines, cur = [], ""
    for w_ in s.split():
        if cur and text_w(cur + " " + w_, size) > maxw:
            lines.append(cur)
            cur = w_
        else:
            cur = (cur + " " + w_).strip()
    return lines + [cur]


def fit(s, size, maxw):
    if text_w(s, size) <= maxw:
        return s
    while s and text_w(s + "…", size) > maxw:
        s = s[:-1]
    return s.rstrip("; ") + "…"


# ------------------------------------------------------------------ figure
def build_svg(d, with_d=True):
    T = titles(d)
    W = 1520
    out = []
    groups = d["A_B"]["groups"]
    n_rows = sum(len(g["items"]) for g in groups)

    # vertical grid of the left card
    TOP = 92                     # body starts
    ROW, HEAD, GAP = 28, 34, 14
    body = len(groups) * HEAD + (len(groups) - 1) * GAP + n_rows * ROW
    BOTTOM = TOP + body
    H = BOTTOM + 52

    # left card: A + B
    LX, LW = 12, 904                 # v4: was 992
    LABEL_X, BAR_X, BAR_W, A_MAX = 246, 258, 236, 0.25
    BX0, BX1 = 584, 896          # panel B plot range (v4: was 612-984)
    E_MIN, E_MAX = -2.25, 4      # log2 domain (v4: 1/4x .. 16x, a little room left of 1/4x; was 1/8x .. 16x)
    E_TICKS = range(-2, E_MAX + 1)
    bx = lambda e: BX0 + (e - E_MIN) / (E_MAX - E_MIN) * (BX1 - BX0)  # noqa: E731
    ax = lambda p: BAR_X + p / A_MAX * BAR_W  # noqa: E731

    out.append(el("rect", x=LX, y=8, width=LW, height=H - 16, rx=10, fill=C["card"], stroke=C["cardline"],
                  stroke_width=1.2))
    # headings
    out.append(text(LX + 16, 34, "3a", 13, 700, C["ink"]))
    out.append(text(LX + 40, 34, T["A"], 13, 700))
    out.append(text(LX + 40, 52, T["A_sub"], 11, 500, C["muted"]))
    out.append(text(BX0 - 24, 34, "3b", 13, 700, C["ink"]))
    out.append(text(BX0, 34, T["B"], 13, 700))
    for i, ln in enumerate(wrap(T["B_sub"], 11, LX + LW - BX0 - 14)):
        out.append(text(BX0, 52 + 13 * i, ln, 11, 500, C["muted"]))
    # axis labels (top)
    for p in (0, .05, .10, .15, .20, .25):
        out.append(text(ax(p), TOP - 12, f"{p * 100:.0f}%", 10.5, 600, C["muted"], "middle"))
    for e in E_TICKS:
        out.append(text(bx(e), TOP - 12, ratio_label(e), 10.5, 700 if e == 0 else 600,
                        C["ink"] if e == 0 else C["muted"], "middle"))
    # grids
    for p in (0, .05, .10, .15, .20, .25):
        out.append(el("line", x1=ax(p), x2=ax(p), y1=TOP - 4, y2=BOTTOM + 2,
                      stroke=C["axis"] if p == 0 else C["grid"], stroke_width=1.2 if p == 0 else 1,
                      stroke_dasharray=None if p == 0 else "3,3"))
    for e in E_TICKS:
        if e:
            out.append(el("line", x1=bx(e), x2=bx(e), y1=TOP - 4, y2=BOTTOM + 2, stroke=C["grid"],
                          stroke_dasharray="3,3"))

    y = TOP
    rows_g = []
    for gi, g in enumerate(groups):
        if gi:
            y += GAP
        col = C[g["key"]]
        rows_g.append(el("rect", x=LX + 12, y=y, width=LW - 24, height=24, rx=4, fill=col, fill_opacity=.17))
        rows_g.append(el("rect", x=LX + 12, y=y, width=5, height=24, rx=2, fill=col))
        rows_g.append(text(LX + 26, y + 16, g["title"].upper(), 11, 700, col, letter_spacing="0.06em"))
        y += HEAD
        for it in g["items"]:
            mid = y + ROW / 2
            tip = (f"{it['name']}: {pct(it['share'])} of disease-coded studies (n = {it['n']:,}). "
                   f"{LO_NAME}: {100 * it['p_lo']:.1f}% of studies (n = {it['n_lo']:,}); {HI_NAME}: "
                   f"{100 * it['p_hi']:.1f}% (n = {it['n_hi']:,}); ratio {it['ratio']:.2f}.")
            r = [el("rect", x=LX + 12, y=y + 2, width=LW - 24, height=ROW - 4, rx=3, fill=C["strip"],
                    fill_opacity=.45),
                 text(LABEL_X, mid + 4, it["name"], 12, 500, C["ink"], "end")]
            w = max(ax(it["share"]) - BAR_X, 3)
            r.append(el("rect", x=BAR_X, y=mid - 8, width=w, height=16, rx=2.5, fill=col))
            r.append(text(BAR_X + w + 6, mid + 4, pct(it["share"]), 11.5, 700, C["ink"], class_="num"))
            ex = bx(max(E_MIN, min(E_MAX, it["lean"])))
            r.append(el("line", x1=bx(0), x2=ex, y1=mid, y2=mid, stroke=C["ink"], stroke_width=1.8))
            small = it["n_lo"] < SMALL_N_B
            r.append(el("circle", cx=ex, cy=mid, r=4.6, fill=C["card"] if small else C["ink"], stroke=C["ink"],
                        stroke_width=1.6))
            rows_g.append(f"<g class=\"row\">{el('title', tip)}{''.join(r)}</g>")
            y += ROW
    out += rows_g
    out.append(el("line", x1=bx(0), x2=bx(0), y1=TOP - 4, y2=BOTTOM + 2, stroke=C["ink"], stroke_width=1.4))
    # bottom axis captions
    out.append(text(bx(0) - 8, BOTTOM + 24, f"← more in {HI_NAME}", 11, 700, C["ink"], "end"))
    out.append(text(bx(0) + 8, BOTTOM + 24, f"more in {LO_NAME} →", 11, 700, C["lo_line"], "start"))
    out.append(text(BAR_X, BOTTOM + 24, "Share of disease-coded evaluations", 11, 600, C["muted"]))

    # right column
    RX, RW = LX + LW + 20, W - (LX + LW + 20) - 12   # v4: 936, 572 (was 1024, 484)
    R_TOP, R_BOT = 8, H - 8
    D_H = 314 if with_d else 0
    C_H = (R_BOT - R_TOP) - (D_H + 14 if with_d else 0)
    out.append(el("rect", x=RX, y=R_TOP, width=RW, height=C_H, rx=10, fill=C["card"], stroke=C["cardline"],
                  stroke_width=1.2))
    out.append(text(RX + 16, 34, "3c", 13, 700))
    hy = 34
    for ln in wrap(T["C"], 13, RW - 56):
        out.append(text(RX + 40, hy, ln, 13, 700))
        hy += 16
    hy += 2
    for ln in wrap(T["C_sub"], 11, RW - 56):
        out.append(text(RX + 40, hy, ln, 11, 500, C["muted"]))
        hy += 14
    per = 10 if with_d else 13
    tp = d["C"]["topics"]
    top = sorted(tp, key=lambda t: (-t["p_lo"], -t["n"]))[:per]
    low = sorted(tp, key=lambda t: (t["p_lo"], -t["n"]))[:per]   # = highest UMIC/HIC share, highest first
    LBL_R, DX0, DX1 = RX + 300, RX + 314, RX + RW - 44
    dx = lambda p: DX0 + p * (DX1 - DX0)  # noqa: E731
    head_h, list_gap, axis_h = 20, 14, 30
    y0 = max(TOP, hy + 26)
    avail = C_H - (y0 - R_TOP) - 2 * head_h - list_gap - axis_h
    step = min(26, avail / (2 * per))
    yb = R_TOP + C_H - axis_h + 4
    for p in (0, .25, .5, .75, 1):
        out.append(el("line", x1=dx(p), x2=dx(p), y1=y0 - 4, y2=yb, stroke=C["axis"] if p == 0 else C["grid"],
                      stroke_dasharray=None if p == 0 else "3,3"))
        out.append(text(dx(p), y0 - 12, f"{p * 100:.0f}%", 10.5, 600, C["muted"], "middle"))
        out.append(text(dx(p), yb + 16, f"{p * 100:.0f}%", 10.5, 600, C["muted"], "middle"))
    y = y0
    for title, lst, hi_side in ((f"HIGHEST {LO_ADJ} SHARE", top, False), (f"HIGHEST {HI_ADJ} SHARE", low, True)):
        out.append(text(RX + 16, y + 13, title, 11.5, 700, C["ink"], letter_spacing="0.06em"))
        y += head_h
        for t in lst:
            mid = y + step / 2
            lab = fit(t["label"], 12.5, LBL_R - RX - 16 - text_w(f"  {t['n']:,}", 12))
            tip = f"{t['label']}: {100 * t['p_lo']:.1f}% in {LO_NAME} ({t['n_lo']:,} of {t['n']:,} single-country evaluations)"
            v = 1 - t["p_lo"] if hi_side else t["p_lo"]
            px = dx(v)
            lab_v = (">99%" if hi_side and t["p_lo"] > 0 and round(100 * v) == 100 else pct(v))
            dot, line = (C["hi"], C["hi_line"]) if hi_side else (C["lo"], C["lo_line"])
            none = ""
            if False and hi_side and t["n_lo"] == 0:  # v5: wording dropped (owner); kept for reference
                msg = f"none of {t['n']:,} in {LO_NAME}"
                mw = text_w(msg, 11)
                none = (el("rect", x=px - 12 - mw - 4, y=mid - 8, width=mw + 8, height=16, fill=C["card"]) +
                        text(px - 12, mid + 4, msg, 11, 600, C["hi_line"], "end"))
            out.append("<g class=\"row\">" + el("title", tip) +
                       el("rect", x=RX + 10, y=y + 1, width=RW - 20, height=step - 2, fill="transparent") +
                       text(LBL_R - text_w(f" {t['n']:,}", 12) - 4, mid + 4.5, lab, 12.5, 500, C["ink"], "end") +
                       text(LBL_R, mid + 4.5, f"{t['n']:,}", 12, 500, C["muted"], "end", class_="num") +
                       el("line", x1=dx(0), x2=px, y1=mid, y2=mid, stroke=line, stroke_width=1.6,
                          stroke_opacity=.45) +
                       el("circle", cx=px, cy=mid, r=4.2, fill=dot,
                          stroke=C["hi_line"] if hi_side else C["card"], stroke_width=1.3 if hi_side else 1.5) +
                       none +
                       text(px + 8, mid + 4.5, lab_v, 12, 700, C["ink"], class_="num") + "</g>")
            y += step
        y += list_gap
    out.append(text(LBL_R, y0 - 12, "n", 12, 600, C["muted"], "end"))

    # D
    if with_d:
        draw_interventions(d, out, RX, RW, R_TOP + C_H + 14, D_H, "3d", T["D"], subtitle=T["D_sub"])

    return W, H, "\n".join(out)


def draw_interventions(d, out, RX, RW, dy, D_H, letter, title, colours=None, subtitle=None):
    """Intervention-type panel (10 x 10 dots = 100%); also used by v2."""
    C_ = dict(C, **(colours or {}))
    out.append(el("rect", x=RX, y=dy, width=RW, height=D_H, rx=10, fill=C_["card"], stroke=C_["cardline"],
                  stroke_width=1.2))
    out.append(text(RX + 16, dy + 26, letter, 13, 700))
    out.append(text(RX + 40, dy + 26, title, 13, 700))
    sy = dy + 43
    for ln in wrap(subtitle, 11, RW - 56):
        out.append(text(RX + 40, sy, ln, 11, 500, C_["muted"]))
        sy += 14
    # v3 (owner, 2 Dec 2026): in-panel key so the two coloured shares and the dots are explained where they are read
    ky = sy + 2
    out.append(el("circle", cx=RX + 44, cy=ky - 3.5, r=4, fill=C_["lo"]))
    out.append(f'<text x="{RX + 52:.1f}" y="{ky:.1f}" font-size="10.5" font-weight="700" fill="{C_["lo_line"]}">'
               f'{LO_NAME}</text>')
    kx2 = RX + 52 + text_w(LO_NAME, 10.5) + 18
    out.append(el("circle", cx=kx2, cy=ky - 3.5, r=4, fill=C_["hi"], stroke=C_["hi_line"], stroke_width=.8))
    out.append(f'<text x="{kx2 + 8:.1f}" y="{ky:.1f}" font-size="10.5" font-weight="700" fill="{C_["hi_line"]}">'
               f'{HI_NAME}</text>')
    kx3 = kx2 + 8 + text_w(HI_NAME, 10.5) + 14
    out.append(text(kx3, ky, "share of each type’s evaluations", 10.5, 500,
                    C_["muted"]))
    sy += 18
    pad, gx, gy = 14, 8, 8
    cw = (RW - 2 * pad - 2 * gx) / 3
    gy0 = sy - 3
    ch = (D_H - (gy0 - dy) - pad - 2 * gy) / 3
    pitch, rad = 4.6, 1.6
    for i, iv in enumerate(d["D"]["interventions"]):
        cx = RX + pad + (i % 3) * (cw + gx)
        cy = gy0 + (i // 3) * (ch + gy)
        k = round(100 * iv["p_lo"])
        tip = f"{iv['name']}: {100 * iv['p_lo']:.1f}% in {LO_NAME} ({iv['n_lo']:,} of {iv['n']:,} single-country evaluations)"
        g = [el("title", tip), el("rect", x=cx, y=cy, width=cw, height=ch, rx=5, fill=C_["paper"],
                                  stroke=C_["cardline"], stroke_width=.9)]
        mx, my = cx + 8, cy + (ch - 9 * pitch) / 2
        for j in range(100):
            c_, r_ = j % 10, j // 10
            filled = (9 - r_) * 10 + c_ < k     # fill from the bottom row up
            g.append(el("circle", cx=round(mx + c_ * pitch, 2), cy=round(my + r_ * pitch, 2), r=rad,
                        fill=C_["lo"] if filled else C_["hi"]))
        tx = mx + 9 * pitch + 9
        lines = wrap(iv["name"], 10.5, cx + cw - tx - 4)
        ty = cy + 15
        for ln in lines[:2]:
            g.append(text(tx, ty, ln, 10.5, 700))
            ty += 12.5
        # v3 (owner, 2 Dec 2026): lead with how many evaluations (supports the title), then both income shares
        share_all = iv["n"] / d["D"]["n_single"]
        g.append(text(tx, ty + 4, f"{iv['n']:,} ({pct(share_all)})", 12, 700, C_["ink"], class_="num"))
        lo = round(100 * iv["p_lo"])
        g.append(f'<text x="{tx:.1f}" y="{ty + 18:.1f}" font-size="10.5" font-weight="700" class="num">'
                 f'<tspan fill="{C_["lo_line"]}">{lo}%</tspan><tspan fill="{C_["muted"]}" font-weight="500"> · </tspan>'
                 f'<tspan fill="{C_["hi_line"]}">{100 - lo}%</tspan></text>')
        out.append('<g class="row">' + "".join(g) + "</g>")


def legend_html():
    sw = lambda c, rnd=False: (f'<span class="sw" style="background:{c};{"border-radius:50%" if rnd else ""}"></span>')  # noqa: E731
    return (
        '<div class="legend">'
        f'<div><b>3a–3b DISEASE GROUPS</b>{sw(C["ncd"])}Non-communicable{sw(C["cmnn"])}Communicable, maternal, '
        f'neonatal &amp; nutritional{sw(C["inj"])}Injuries</div>'
        f'<div><b>3b LEAN</b><span class="sw dot"></span>ratio of shares'
        f'<span class="sw dot open"></span>fewer than {SMALL_N_B} {LO_ADJ} evaluations</div>'
        f'<div><b>3c–3d INCOME</b>{sw(C["lo"], True)}{LO_NAME}{sw(C["hi"], True)}{HI_NAME}</div>'
        '</div>')


def page(d, with_d):
    W, H, svg = build_svg(d, with_d)
    T = titles(d)
    ab, cc, dd = d["A_B"], d["C"], d["D"]
    n_lo = ab["n_single_coded"]["lo"]
    n_hi = ab["n_single_coded"]["hi"]
    # v3 (owner, 2 Dec 2026): the owner's footnote wording, one paragraph
    notes = [
        f"Base: {dd['n_single']:,} economic evaluations delivered in a single country. 3a–3b: the {n_lo + n_hi:,} of "
        f"them coded to a disease; 3c: the {cc['n_single_with_topic']:,} assigned to a topic; 3d: all {dd['n_single']:,}.",
        f"Income groups: {HI_ADJ} = upper-middle- and high-income countries; {LO_ADJ} = low- and lower-middle-income "
        "countries. Income groups are applied based on the status of the country in the study’s publication year. "
        "Income comparisons use single-country evaluations.",
        f"3a. GBD 2023 level-2 causes coded by LLMs from each study’s title and abstract. Causes under 1% not shown "
        f"({', '.join(ab['left_out_below_1pct'])}).",
        f"3b. A cause’s share of {LO_ADJ} evaluations (n = {n_lo:,}) divided by its share of {HI_ADJ} ones "
        f"(n = {n_hi:,}), on a ratio (log) scale; 2× means twice as common in {LO_NAME}.",
        f"3c. Unsupervised topic modelling from study titles and abstracts. {d['n_topics_formed']} topics formed; "
        "labels are each topic’s first two keywords."
        + (f" Topics with at least {cc['min_n']} single-country evaluations are included ({cc['n_topics']})."
           if cc["n_topics"] < d["n_topics_formed"] else ""),
    ]
    if with_d:
        notes.append(f"3d. Primary intervention type, one per study. Bold: number of evaluations of each type and its "
                     f"share of all {dd['n_single']:,}. Below: share of the type’s evaluations in {LO_NAME} (orange) and "
                     f"{HI_NAME} (blue); each block of 100 dots shows the same split.")
    notes = ["<b>Note:</b> " + " ".join(notes)]
    desc = ("Figure. A: share of disease-coded studies by GBD cause. B: income lean of each cause, LICs/LMICs vs "
            "HICs/UMICs. C: topics with the highest and lowest LIC/LMIC share." +
            (" D: LIC/LMIC share by intervention type." if with_d else ""))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>HEE Figure 3</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,600;6..72,700&display=swap" rel="stylesheet"/>
<style>
:root {{ --paper:{C['paper']}; --ink:{C['ink']}; --muted:{C['muted']}; --rule:{C['cardline']}; }}
html, body {{ margin:0; background:var(--paper); color:var(--ink); font-family:Inter, system-ui, sans-serif; }}
.sheet {{ max-width:1540px; margin:0 auto; padding:28px 16px 32px; box-sizing:border-box; }}
header {{ border-bottom:2px solid var(--ink); padding-bottom:16px; margin-bottom:14px; }}
.kicker {{ display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; font-size:11px; font-weight:600;
  letter-spacing:.14em; text-transform:uppercase; color:var(--muted); margin-bottom:10px; }}
h1 {{ font-family:Newsreader, Georgia, serif; font-size:40px; line-height:1.1; margin:0 0 8px; letter-spacing:-.01em; }}
.standfirst {{ font-family:Newsreader, Georgia, serif; font-size:18px; line-height:1.45; margin:0; color:#2C2A27; max-width:1100px; }}
.placeholder {{ background:#EFE6D2; border:1px dashed #C9B98F; border-radius:4px; padding:0 6px; }}
.legend {{ display:flex; flex-wrap:wrap; gap:8px 28px; font-size:12px; color:var(--ink); margin:0 0 14px; }}
.legend > div {{ display:flex; align-items:center; flex-wrap:wrap; gap:6px; }}
.legend b {{ font-size:12.5px; font-weight:700; letter-spacing:.06em; color:var(--ink); margin-right:4px; }}
.sw {{ display:inline-block; width:12px; height:12px; border-radius:2px; margin-left:8px; }}
.sw.dot {{ border-radius:50%; background:var(--ink); width:9px; height:9px; }}
.sw.dot.open {{ background:transparent; border:1.6px solid var(--ink); }}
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
  <div class="kicker"><span>{esc(T["kicker"])}</span></div>
  <h1>{esc(T["title"])}</h1>
  <p class="standfirst">{esc(T["subtitle"])}</p>
</header>
{legend_html()}
<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(desc)}">
<rect width="{W}" height="{H}" fill="{C['paper']}"/>
{svg}
</svg>
<footer>{''.join(f'<p>{n}</p>' for n in notes)}</footer>
</article>
</body>
</html>
"""


def write_csvs(d, out):
    with open(os.path.join(out, "panel_ab_source.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["l1", "cause", "label", "n_studies", "share_of_disease_coded", "n_single_lo", "n_single_hi",
                    "share_lo", "share_hi", "ratio_lo_hi", "log2_ratio"])
        for g in d["A_B"]["groups"]:
            for it in g["items"]:
                w.writerow([g["title"], it["cause"], it["name"], it["n"], f"{it['share']:.4f}", it["n_lo"],
                            it["n_hi"], f"{it['p_lo']:.4f}", f"{it['p_hi']:.4f}", f"{it['ratio']:.3f}",
                            f"{it['lean']:.3f}"])
    with open(os.path.join(out, "panel_c_source.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cluster", "label", "n_single", "n_single_lo", "share_lo"])
        for t in sorted(d["C"]["topics"], key=lambda t: -t["p_lo"]):
            w.writerow([t["cluster"], t["label"], t["n"], t["n_lo"], f"{t['p_lo']:.4f}"])
    with open(os.path.join(out, "panel_d_source.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["intervention_class", "label", "n_single", "n_single_lo", "share_lo"])
        for iv in d["D"]["interventions"]:
            w.writerow([iv["key"], iv["name"], iv["n"], iv["n_lo"], f"{iv['p_lo']:.4f}"])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(P.ROOT, "exports", "manuscript_figure3_v5"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    d = compute()
    with open(os.path.join(a.out, "research_gap_numbers.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, indent=1)
    write_csvs(d, a.out)
    low = sorted(d["C"]["topics"], key=lambda t: (t["p_lo"], -t["n"]))[:10]
    print("lowest LIC/LMIC topics:", [(t["label"], round(100 * t["p_lo"], 1)) for t in low])
    for with_d, name in ((True, "figure3_v5.html"),):
        with open(os.path.join(a.out, name), "w", encoding="utf-8") as f:
            f.write(page(d, with_d))
        print("wrote", os.path.join(a.out, name))
    print(f"studies {d['n_studies']:,}; disease-coded {d['n_disease_coded']:,}; single-coded {d['A_B']['n_single_coded']}; "
          f"topics {d['C']['n_topics']} (base {d['C']['n_single_with_topic']:,}, lo {100 * d['C']['p_lo_all_topics']:.1f}%); "
          f"single {d['D']['n_single']:,} (lo {100 * d['D']['p_lo_all']:.1f}%)")


if __name__ == "__main__":
    main()
