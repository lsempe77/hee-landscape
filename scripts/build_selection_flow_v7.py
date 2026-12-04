"""Reader-facing footer update only; render the established selection flow without dataset version labels."""
"""Study-selection flow (gallery "paper01") for HEE dataset v3b, drawn from the manuscript's Figure 1.

v4 (1 Dec 2026): adds the sense-check box (3,525 records excluded; methods/sense_check_v3b.md) before the included
total, which is now the v3b base (56,373). Run with HEE_BASE=v3b so the checks read data/v3b/. Writes
fig_selection_v3b.svg; the v3 file fig_selection_v3.svg is kept.

Phase 3 of methods/data_update_v3_plan.md (30 Nov 2026). The v2.1 diagram (fig_selection_reconciled.svg, from the
one-off reconcile_publication_methods.py / update_selection_presentation.py) described the first screening and
the October publication reconciliation; v3 comes from a second screening. The site must match the paper, so
this script redraws the paper's Figure 1 (data/data/HEE_manuscript-Nov-30-2026.docx: same boxes, same numbers,
same review counts) in the site's style. The flow numbers come from the manuscript (they are not in the data
share); every box is checked to add up, and the included total and review counts are checked against the v3
master. Writes:

  * docs/figures/fig_selection_v3.svg (+ .png); the v2.1 file is kept;
  * docs/data/figure_updates.json and figure_copy.json "paper01.webp" (file, title, summary, caption);
  * docs/data/content.json: `funnel`, `paper01_caption` and the paper01 gallery entry.

Unlike update_selection_presentation.py it does not touch the archived docs/v2 and docs/v3 bundles.

    python scripts/build_selection_flow_v3.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hee_paths_v3 as P  # noqa: E402

DATA = P.DOCS_DATA
FIG = P.ROOT / "docs" / "figures"
STEM = "fig_selection_v3b"

# ---- manuscript Figure 1 (30 Nov 2026 draft) ------------------------------------------------------------------
IDENTIFIED = 1_625_938
DUP_EPPI, DUP_FURTHER = 446_036, 5_200
UNIQUE = 1_174_702
PRE_2010 = 20_652
AVAILABLE = 1_154_050
NOT_READ = {"Ranked below the reading depth": 664_443, "No usable abstract": 67_603,
            "Duplicate title and year": 3_967, "No usable year": 143}
SCREENED = {"Included by the first screening": 41_610, "Highest-ranked other records": 353_025,
            "Abstract recovered": 23_259}
SCREEN_EXCL = {"Not on topic": 230_506, "Partial evaluation": 56_242, "No empirical data": 31_472,
               "Review without economic evidence": 22_395, "Consequences not clinical": 8_702}
KEPT = 68_577
ELIG_EXCL = {"No comparison of alternatives": 5_297, "Costs of the options not evaluated": 2_707,
             "Not a study": 2_170, "Review without economic evidence": 933, "Cost-minimisation": 348,
             "Consequences not clinical": 250}
RECOVERED, REREAD = 3_703, 64_944
DUP_PUBS = 677
INCLUDED_V3 = 59_898
# sense check, 1 Dec 2026 (scripts/sense_check_v3.py); each record counted once, under the first rule it meets
SENSE = {"Eligibility not confirmed at extraction": 2_245, "No usable evaluation type": 69,
         "Cost-minimisation, budget impact or cost of illness": 1_235}
INCLUDED = 56_349
SYSTEMATIC, NON_SYSTEMATIC = 4_672, 5_527  # v3b (1 Dec 2026, after the R2 fix): 24 reviews with no evaluation type excluded


def check():
    dup = DUP_EPPI + DUP_FURTHER
    screened, not_read = sum(SCREENED.values()), sum(NOT_READ.values())
    assert IDENTIFIED - dup == UNIQUE
    assert UNIQUE - PRE_2010 == AVAILABLE
    assert AVAILABLE - not_read == screened
    assert screened - sum(SCREEN_EXCL.values()) == KEPT
    assert KEPT - sum(ELIG_EXCL.values()) + RECOVERED - DUP_PUBS == INCLUDED_V3
    assert INCLUDED_V3 - sum(SENSE.values()) == INCLUDED
    assert P.BASE == "v3b", "run with HEE_BASE=v3b"
    m = P.read_master(usecols=["record_id", "review_type", "is_duplicate", "is_eligible"])
    import pandas as pd
    rows = pd.read_csv(P.MASTER, usecols=["is_duplicate", "is_eligible"], dtype=str, keep_default_na=False)
    rows = rows[rows["is_eligible"].str.upper() == "TRUE"]
    assert len(m) == INCLUDED, len(m)
    assert len(rows) == INCLUDED + DUP_PUBS, len(rows)
    rt = m["review_type"].value_counts()
    assert rt.get("Systematic review", 0) == SYSTEMATIC, rt.to_dict()
    assert rt.get("Review (non-systematic)", 0) == NON_SYSTEMATIC, rt.to_dict()
    return dup, screened, not_read


def f(n):
    return f"{n:,}"


def draw(dup, screened, not_read):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    try:
        from figure_style import tidy_svg
    except ModuleNotFoundError:
        tidy_svg = None
    bg, main_fc, side_fc, rec_fc = "#f7f4ee", "#e8f0fb", "#e8e6e1", "#fbeee3"
    ink, num, muted, line = "#1d1d1d", "#2b6cb0", "#4a463f", "#5e5a53"
    fig = plt.figure(figsize=(11, 14.2), facecolor=bg)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 110)
    ax.set_ylim(-10, 132)
    ax.axis("off")

    LINE, HEAD, PAD = 1.95, 4.6, 2.6

    def height(lines):
        return HEAD + LINE * len(lines) + PAD

    # Map style (as the v2.1 site diagram fig_selection_reconciled.svg): main steps in blue boxes with a bold
    # label and a large blue number; exclusions in grey boxes as plain "Label: number" lines.
    def box(x, y, w, title, n, lines=(), fc=main_fc, big=True):
        h = height(lines) if big else 2.2 + LINE * (len(lines) + 1) + PAD
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=.8",
                                    fc=fc, ec="none"))
        top = y + h / 2 - PAD / 2 - 0.9
        if big:
            ax.text(x, top, title, ha="center", va="center", fontsize=12, fontweight="bold", color=ink)
            ax.text(x, top - 2.5, f(n), ha="center", va="center", fontsize=15, color=num)
            first = top - 4.7
        else:
            ax.text(x, top - .2, f"{title}: {f(n)}", ha="center", va="center", fontsize=10.5, color=ink)
            first = top - 2.4
        for i, t in enumerate(lines):
            ax.text(x, first - LINE * i, t, ha="center", va="center", fontsize=9.3, color=muted)
        return h

    def arrow(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color=line, lw=1.1, shrinkA=0, shrinkB=0, mutation_scale=11))

    MX, MW, SX, SW = 33, 42, 84, 42
    ax.text(5, 128.5, f"Study selection: {f(INCLUDED)} publications included", fontsize=19, fontweight="bold", color=ink)
    ax.text(5, 125.3, "Searches July–August 2026; records published January 2010 to August 2026", fontsize=11.5, color=muted)
    mains = [(117, "Records identified from database searches", IDENTIFIED, []),
             (104.5, "Unique records after de-duplication", UNIQUE, []),
             (92, "Records available", AVAILABLE, ["The same records served the companion health financing map"]),
             (72, "Records screened at title and abstract (LLM)", screened, [f"{k}: {f(v)}" for k, v in SCREENED.items()]),
             (52, "Records kept by the screen", KEPT, []),
             (1, "Publications included", INCLUDED,
              [f"incl. {f(SYSTEMATIC)} systematic and {f(NON_SYSTEMATIC)} non-systematic reviews"])]
    halfh = {}
    for y, title, n, lines in mains:
        halfh[y] = box(MX, y, MW, title, n, lines) / 2
    # side (exclusion) boxes, each fed from a branch point on the main line between two main boxes
    side = [(110, "Duplicate records removed", dup,
             [f"EPPI-Reviewer duplicate check: {f(DUP_EPPI)}", f"Further de-duplication: {f(DUP_FURTHER)}"]),
            (98, "Records removed: published before 2010", PRE_2010, []),
            (84, "Records not read", not_read, [f"{k}: {f(v)}" for k, v in NOT_READ.items()]),
            (63, "Records excluded by the screen", sum(SCREEN_EXCL.values()),
             [f"{k}: {f(v)}" for k, v in SCREEN_EXCL.items()]),
            (39, "Excluded by the eligibility check (LLM)", sum(ELIG_EXCL.values()),
             [f"{k}: {f(v)}" for k, v in ELIG_EXCL.items()]),
            (23.5, "Duplicate publications removed", DUP_PUBS, ["Same DOI and title"]),
            (12, "Excluded at the sense check", sum(SENSE.values()), [f"{k}: {f(v)}" for k, v in SENSE.items()])]
    for y, title, n, lines in side:
        box(SX, y, SW, title, n, lines, fc=side_fc, big=False)
        ax.plot([MX, SX - SW / 2 - .4], [y, y], color=line, lw=1.1)
        arrow(SX - SW / 2 - 1.6, y, SX - SW / 2, y)
    # recovered records join the main line just above the included box
    rx, ry = 8.5, 30
    rh = box(rx, ry, 15, "Recovered", RECOVERED, ["from the screen's", f"exclusions ({f(REREAD)}", "re-read)"],
             fc=main_fc, big=False)
    ax.plot([rx, rx], [ry - rh / 2, 18.5], color=line, lw=1.1)
    arrow(rx, 18.5, MX - .2, 18.5)
    # main spine with arrowheads into each main box
    order = [y for y, *_ in mains]
    for a, b in zip(order, order[1:]):
        arrow(MX, a - halfh[a], MX, b + halfh[b])
    ax.text(5, -6.8, "LLM = large language model. Recovered: 3,703 of the 64,944 partial-evaluation and "
                    "consequences-not-clinical exclusions that were re-read.", fontsize=9.5, color=muted)
    ax.text(5, -8.8, "Source: manuscript Figure 1 (30 Nov 2026 draft) and the 1 Dec 2026 sense check (each record counted "
                    "once); totals checked against the included HEE studies.",
            fontsize=9.5, color=muted)
    svg = FIG / f"{STEM}.svg"
    fig.savefig(svg, facecolor=bg)
    if tidy_svg:
        tidy_svg(svg)
    fig.savefig(FIG / f"{STEM}.png", dpi=100, facecolor=bg)
    plt.close(fig)
    return svg


def texts(dup, screened, not_read):
    title = f"Study selection: {f(INCLUDED)} publications included"
    summary = (f"The searches found {f(IDENTIFIED)} records; {f(AVAILABLE)} remained after removing duplicates and records "
               f"published before 2010. A large language model screened {f(screened)} of them, selected by a ranking "
               f"classifier, and kept {f(KEPT)}. An eligibility check removed {f(sum(ELIG_EXCL.values()))}, re-reading "
               f"recovered {f(RECOVERED)}, and {f(DUP_PUBS)} duplicate publications were removed. A sense check then "
               f"excluded {f(sum(SENSE.values()))} records whose eligibility was not confirmed or whose evaluation type "
               f"was missing or outside the criteria, leaving {f(INCLUDED)}.")
    caption = (f"Study-selection flow, as in the manuscript's Figure 1: {f(IDENTIFIED)} records identified; {f(dup)} "
               f"duplicates and {f(PRE_2010)} records published before 2010 removed ({f(AVAILABLE)} available); "
               f"{f(not_read)} not read (ranked below the reading depth or without a usable abstract or year); "
               f"{f(screened)} screened at title and abstract by a large language model, {f(KEPT)} kept; "
               f"{f(sum(ELIG_EXCL.values()))} excluded by the eligibility check at extraction; {f(RECOVERED)} recovered "
               f"on re-reading {f(REREAD)} of the screen's exclusions; {f(DUP_PUBS)} duplicate publications removed; "
               f"{f(sum(SENSE.values()))} excluded at the sense check (" + "; ".join(f"{k.lower()} {f(v)}" for k, v in SENSE.items()) + "). "
               f"Included: {f(INCLUDED)} publications, including {f(SYSTEMATIC)} systematic and {f(NON_SYSTEMATIC)} "
               "non-systematic reviews.")
    funnel = [{"label": "Records identified", "records": f(IDENTIFIED), "strong": False},
              {"label": "Excluded — duplicate records", "records": "−" + f(dup), "strong": False},
              {"label": "Excluded — published before 2010", "records": "−" + f(PRE_2010), "strong": False},
              {"label": "Records available", "records": f(AVAILABLE), "strong": False},
              {"label": "Not read (below the reading depth, no usable abstract or year)", "records": "−" + f(not_read), "strong": False},
              {"label": "Screened at title/abstract (LLM)", "records": f(screened), "strong": False},
              {"label": "Excluded at screening", "records": "−" + f(sum(SCREEN_EXCL.values())), "strong": False},
              {"label": "Kept by the screen", "records": f(KEPT), "strong": False},
              {"label": "Excluded — eligibility check at extraction", "records": "−" + f(sum(ELIG_EXCL.values())), "strong": False},
              {"label": "Recovered on re-reading the screen's exclusions", "records": "+" + f(RECOVERED), "strong": False},
              {"label": "Excluded — duplicate publications (same DOI and title)", "records": "−" + f(DUP_PUBS), "strong": False},
              {"label": "Excluded — sense check (eligibility not confirmed, no usable or out-of-scope evaluation type)",
               "records": "−" + f(sum(SENSE.values())), "strong": False},
              {"label": "Analysis population", "records": f(INCLUDED), "strong": True},
              {"label": "of which systematic reviews", "records": f(SYSTEMATIC), "strong": False},
              {"label": "of which non-systematic reviews", "records": f(NON_SYSTEMATIC), "strong": False}]
    return title, summary, caption, funnel


def main():
    dup, screened, not_read = check()
    svg = draw(dup, screened, not_read)
    title, summary, caption, funnel = texts(dup, screened, not_read)
    updates = json.loads((DATA / "figure_updates.json").read_text(encoding="utf-8"))
    updates["paper01.webp"] = {"file": svg.name, "caption": caption}
    (DATA / "figure_updates.json").write_text(json.dumps(updates, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    copy = json.loads((DATA / "figure_copy.json").read_text(encoding="utf-8"))
    copy["paper01.webp"] = {"title": title, "summary": summary, "caption": caption}
    (DATA / "figure_copy.json").write_text(json.dumps(copy, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    content = json.loads((DATA / "content.json").read_text(encoding="utf-8"))
    content["funnel"] = funnel
    content["paper01_caption"] = caption
    n = 0
    for section in content["gallery"]:
        for fig in section.get("figs", []):
            if fig["file"] == "paper01.webp":
                fig.update(title=title, caption=caption, summary=summary)
                n += 1
    (DATA / "content.json").write_text(json.dumps(content, ensure_ascii=False, separators=(",", ":")) + "\n",
                                       encoding="utf-8")
    print(f"wrote {svg}; paper01 -> {svg.name}; funnel {len(funnel)} rows; {n} gallery entries; all boxes add up")


if __name__ == "__main__":
    main()
