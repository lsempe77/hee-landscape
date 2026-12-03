"""Manuscript overview figure, panel B, v4 (1 Dec 2026): treemap of WHO regions with their top countries nested.

No income groups (owner's request): tiles show where the evidence is, region by region. Tile area = study-country
mentions (a study naming several countries counts once for each, so nested areas add up; HEE v3b, 56,349 studies).
A country gets its own tile if it has at least 2% of all mentions or 10% of its region's (up to 5 per region) and the
tile can carry its name; the rest is "Other". Squarified layout (Bruls et al. 2000) implemented here (no extra package). Style matches panels A and B.

Writes exports/manuscript_overview_v4/panel_b_v4.{png,svg,pdf}, panel_b_v4_source.csv and panel_b_v4_note.txt.

    HEE_BASE=v3b python scripts/build_manuscript_panel_b_v4.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import to_rgb  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_manuscript_panel_b_v2 import NAMES, SHORT  # noqa: E402
from hee_paths_v3b import GEO_LONG_SITE, ROOT, read_master  # noqa: E402

OUT = ROOT / "exports" / "manuscript_overview_v4"
INK, MUTED = "#1a1a1a", "#7a7a7a"
HUE = {"Americas": "#2f5597", "Europe": "#6c5b9c", "Western Pacific": "#3f8f86", "Africa": "#c46f55",
       "South-East Asia": "#b8913a", "Eastern Mediterranean": "#94647f"}
ABBR = {"South-East Asia": "SE Asia", "Eastern Mediterranean": "E. Mediterranean", "Western Pacific": "W. Pacific"}
NAMES = NAMES | {"MEX": "Mexico", "THA": "Thailand", "ZAF": "South Africa", "IRN": "Iran", "KEN": "Kenya",
                 "NGA": "Nigeria", "UGA": "Uganda", "BGD": "Bangladesh", "PAK": "Pakistan", "SGP": "Singapore",
                 "TWN": "Taiwan", "VNM": "Viet Nam", "COL": "Colombia", "NOR": "Norway", "DNK": "Denmark",
                 "FRA": "France", "ETH": "Ethiopia", "TZA": "Tanzania", "MWI": "Malawi", "SAU": "Saudi Arabia",
                 "EGY": "Egypt", "IDN": "Indonesia", "NPL": "Nepal", "LKA": "Sri Lanka", "HKG": "Hong Kong",
                 "IRL": "Ireland", "BEL": "Belgium", "FIN": "Finland", "POL": "Poland", "PRT": "Portugal",
                 "TUR": "Türkiye", "NZL": "New Zealand", "PHL": "Philippines", "MYS": "Malaysia", "ARG": "Argentina",
                 "CHL": "Chile", "PER": "Peru", "ZMB": "Zambia", "ZWE": "Zimbabwe", "MOZ": "Mozambique",
                 "RWA": "Rwanda", "GHA": "Ghana", "LBN": "Lebanon", "JOR": "Jordan", "MAR": "Morocco",
                 "QAT": "Qatar", "ARE": "UAE", "MMR": "Myanmar", "BTN": "Bhutan"}
W, H = 100, 52
AX = [.065, .1, .91, .73]


def squarify(values, x, y, w, h):
    """Squarified treemap: values (descending) -> rectangles (x, y, w, h) filling the box."""
    total = sum(values)
    vals = [v * w * h / total for v in values]
    rects = []

    def worst(row, side):
        s = sum(row)
        return max(max(side * side * r / (s * s), s * s / (side * side * r)) for r in row)

    while vals:
        side = min(w, h)
        row, i = [vals[0]], 1
        while i < len(vals) and worst(row + [vals[i]], side) <= worst(row, side):
            row.append(vals[i])
            i += 1
        s = sum(row)
        if w >= h:
            cw, yy = s / h, y
            for r in row:
                rects.append((x, yy, cw, r / cw))
                yy += r / cw
            x, w = x + cw, w - cw
        else:
            rh, xx = s / w, x
            for r in row:
                rects.append((xx, y, r / rh, rh))
                xx += r / rh
            y, h = y + rh, h - rh
        vals = vals[i:]
    return rects


def tint(color, k):
    r, g, b = to_rgb(color)
    return (r + (1 - r) * k, g + (1 - g) * k, b + (1 - b) * k)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ids = set(read_master().record_id)
    g = pd.read_csv(GEO_LONG_SITE, dtype=str, keep_default_na=False,
                    usecols=["record_id", "iso3", "is_special", "who_region"])
    g = g[g.record_id.isin(ids) & (g.is_special.str.upper() != "TRUE") & ~g.iso3.isin(["", "NA"])]
    g = g.drop_duplicates(["record_id", "iso3"])
    g["region"] = g.who_region.map(SHORT)
    total = len(g)
    reg = g.region.value_counts()
    cty = g.groupby(["region", "iso3"]).size()

    plt.rcParams.update({"font.family": "Arial", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig = plt.figure(figsize=(7.2, 4.6))
    fig.text(.03, .93, "B", fontsize=15, weight="bold", color="#2f5597")
    fig.text(.065, .93, "Look north for economic evidence (mostly)", fontsize=15, weight="bold", color=INK)
    fig.text(.065, .865, "Studies naming each WHO region and its leading countries (tile area = share of mentions)",
             fontsize=10.5, color=MUTED)
    ax = fig.add_axes(AX)
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.set_aspect("equal")
    ax.axis("off")
    pt = AX[2] * 7.2 * 72 / W  # points per data unit

    def fits(text, size, wu, hu):
        lines = text.split("\n")
        return max(len(s) for s in lines) * size * .56 < wu * pt - 5 and len(lines) * size * 1.25 < hu * pt - 3

    rows = []
    for (x, y, w, h), r in zip(squarify(list(reg.values), 0, 0, W, H), reg.index):
        c = cty.loc[r].sort_values(ascending=False)
        keep = c[(c / total >= .02) | (c / c.sum() >= .10)].head(5)
        head = 3.2 if h > 7 else 0
        while True:  # drop the smallest named country while any named tile is too small to carry its name
            other = int(c.sum() - keep.sum())
            items = list(keep.items()) + ([("Other", other)] if other else [])
            if not head or keep.empty:
                break
            inner = squarify([v for _, v in items], x + .6, y + head + .4, w - 1.2, h - head - 1.0)
            ok = all(fits(f"{NAMES.get(k, k)} {100 * v / total:.0f}%", 7, cw, ch) or
                     fits(f"{NAMES.get(k, k)}\n{100 * v / total:.0f}%", 7, cw, ch)
                     for (cx, cy, cw, ch), (k, v) in zip(inner, items) if k != "Other")
            if ok:
                break
            keep = keep.iloc[:-1]
        rows += [dict(region=r, country=k if k == "Other" else NAMES.get(k, k), mentions=int(v)) for k, v in items]
        pct = f"{100 * reg[r] / total:.0f}%"
        short = ABBR.get(r, r)
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=HUE[r], edgecolor="white", linewidth=2.2, zorder=2))
        if head:
            lab = f"{r}  {pct}" if fits(f"{r}  {pct}", 8.5, w, 3.2) else f"{short}  {pct}"
            ax.text(x + .7, y + .45, lab, fontsize=8.5, color="white", weight="bold", va="top", zorder=4)
            inner = squarify([v for _, v in items], x + .6, y + head + .4, w - 1.2, h - head - 1.0)
            for (cx, cy, cw, ch), (k, v) in zip(inner, items):
                is_other = k == "Other"
                ax.add_patch(plt.Rectangle((cx, cy), cw, ch, facecolor=tint(HUE[r], .55 if is_other else .25),
                                           edgecolor="white", linewidth=1, zorder=3))
                name = "Other" if is_other else NAMES.get(k, k)
                share = f"{100 * v / total:.0f}%" if v / total >= .005 else "<1%"
                for lab, size in ((f"{name}\n{share}", 8), (f"{name} {share}", 7), (share, 7)):
                    if fits(lab, size, cw, ch):
                        ax.text(cx + .7, cy + .6, lab, fontsize=size, color=INK if is_other else "white",
                                va="top", ha="left", zorder=4, linespacing=1.15,
                                weight="normal" if is_other else "bold")
                        break
        else:
            for lab, size in ((f"{r}  {pct}", 7.5), (f"{short}  {pct}", 7.5), (f"{short}\n{pct}", 7), (pct, 7)):
                if fits(lab, size, w, h):
                    ax.text(x + .6, y + .5, lab, fontsize=size, color="white", weight="bold", va="top", zorder=4,
                            linespacing=1.1)
                    break
    pd.DataFrame(rows).to_csv(OUT / "panel_b_v4_source.csv", index=False)
    fig.text(.065, .015, f"Share of {total:,} study–country mentions (a study naming several countries counts for each).\n"
             "Countries with at least 2% of all mentions or 10% of their region's are named (up to five per region); the rest is 'Other'.",
             fontsize=7.5, color=MUTED, linespacing=1.3)
    for ext in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"panel_b_v4.{ext}", dpi=300 if ext == "png" else None, facecolor="white")
    plt.close(fig)
    note = (f"B: tiles show {total:,} study–country mentions by {g.record_id.nunique():,} studies that name a country, "
            "grouped by WHO region; countries with at least 2% of all mentions or 10% of their region's are named "
            "(up to five per region) and the rest is shown as 'Other'.")
    (OUT / "panel_b_v4_note.txt").write_text(note + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
