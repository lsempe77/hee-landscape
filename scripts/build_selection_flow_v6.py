"""Manuscript Figure 1 with consolidated eligibility exclusions, 3 Dec 2026.

Uses the established screening-stage counts from build_selection_flow_v4.py;
checks arithmetic and the included master independently. Writes exports only.
The original shorthand 'Not a study' is displayed as 'No research study reported';
this is a label clarification, not reclassification of the 2,170 records.
"""
import json
import os
from pathlib import Path

os.environ.setdefault("HEE_BASE", "v3b")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import build_selection_flow_v4 as S
from hee_paths_v3b import read_master

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "exports/manuscript_figure1_v1"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    m = read_master()
    evaluations = (m.is_full_eval == "TRUE") | (m.review_has_original_evaluation == "Yes")
    screened, excluded_screen = sum(S.SCREENED.values()), sum(S.SCREEN_EXCL.values())
    excluded_eligibility, excluded_followup = sum(S.ELIG_EXCL.values()), sum(S.SENSE.values())
    excluded_total = excluded_eligibility + excluded_followup
    assert excluded_total == 15254
    combined_reasons = {
        "No comparison of alternatives": 5297,
        "Costs not evaluated": 2707,
        "No research study reported": 2170,
        "Review without economic evidence": 933,
        "Non-clinical consequences": 250,
        "Eligibility not confirmed": 2245,
        "No usable evaluation type": 69,
        "Excluded evaluation types": 348 + 1235,
    }
    assert sum(combined_reasons.values()) == excluded_total
    assert S.KEPT - excluded_total + S.RECOVERED - S.DUP_PUBS == 56349
    after_eligibility = S.KEPT - excluded_eligibility
    after_recovery = after_eligibility + S.RECOVERED
    assert S.IDENTIFIED - S.DUP_EPPI - S.DUP_FURTHER == S.UNIQUE
    assert S.UNIQUE - S.PRE_2010 == S.AVAILABLE
    assert S.AVAILABLE - sum(S.NOT_READ.values()) == screened == 417894
    assert screened - excluded_screen == S.KEPT
    assert after_eligibility == 56872 and after_recovery == 60575
    assert after_recovery - S.DUP_PUBS == S.INCLUDED_V3
    assert S.INCLUDED_V3 - excluded_followup == S.INCLUDED == len(m) == 56349
    assert int(evaluations.sum()) == 46261 and int((~evaluations).sum()) == 10088
    plt.rcParams.update({"font.family": "Arial", "svg.fonttype": "none", "pdf.fonttype": 42})
    width, height = 6.4, 8.90
    fig = plt.figure(figsize=(width, height), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width)
    ax.set_ylim(height, 0)
    ax.axis("off")
    black, muted = "#151515", "#454545"
    blue, grey, orange = "#edf3fa", "#f3f3f3", "#fcf0e6"
    text_checks = []
    boxes = []

    def box(key, x, y, w, h, title, number, lines=(), color=blue, body_size=8.5):
        patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=.035",
                               facecolor=color, edgecolor="#777777", linewidth=.65)
        ax.add_patch(patch)
        title_lines = title.split("\n")
        roles = [(t, 9.5, "normal") for t in title_lines] + [(f"n = {number:,}", 10.5, "bold")]
        roles += [(t, body_size, "normal") for t in lines]
        # Baseline distances are in physical inches; keep minimum internal padding.
        line_h = min(.142, (h - .11) / len(roles))
        yy = y + (h - line_h * len(roles)) / 2 + line_h / 2
        for text, size, weight in roles:
            artist = ax.text(x + w / 2, yy, text, ha="center", va="center", fontsize=size,
                             color=black if weight == "bold" else muted, fontweight=weight)
            text_checks.append((artist, (x, y, w, h), key))
            yy += line_h
        boxes.append({"id": key, "title": title.replace("\n", " "), "n": number, "detail": list(lines)})

    def arrow(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops={"arrowstyle": "-|>", "color": black, "lw": .7,
                                "shrinkA": 0, "shrinkB": 0, "mutation_scale": 7})

    lx, lw, rx, rw = .09, 3.04, 3.43, 2.88
    cx = lx + lw / 2
    main = [
        ("identified", .12, .40, "Records identified", S.IDENTIFIED, []),
        ("unique", .96, .40, "Unique records after de-duplication", S.UNIQUE, []),
        ("available", 1.76, .50, "Records available for both maps", S.AVAILABLE,
         ["Health economic evaluations and health financing"]),
        ("screened", 2.86, .88, "Records screened by LLM", screened,
         ["Included in the first screening: 41,610", "Other highest-ranked records: 353,025", "Recovered abstracts: 23,259"]),
        ("kept", 4.20, .40, "Records retained after screening", S.KEPT, []),
        ("included", 7.70, .73, "Publications included in the map", S.INCLUDED,
         ["46,261 economic evaluations", "10,088 standalone reviews"]),
    ]
    for key, y, h, title, n, lines in main:
        box(key, lx, y, lw, h, title, n, lines, color=orange if key == "included" else blue)
    for a, b in zip(main, main[1:]):
        arrow(cx, a[1] + a[2], cx, b[1])

    sides = [
        ("duplicates", .47, .63, .75, "Duplicate records removed", S.DUP_EPPI + S.DUP_FURTHER,
         ["EPPI-Reviewer check: 446,036", "Further de-duplication: 5,200"]),
        ("before2010", 1.36, .40, 1.55, "Records published before 2010", S.PRE_2010, []),
        ("not_read", 2.24, .86, 2.56, "Records not screened by LLM", sum(S.NOT_READ.values()),
         ["Below the reading depth: 664,443", "No usable abstract: 67,603", "Duplicate title and year: 3,967", "No usable year: 143"]),
        ("screen_exclusions", 3.65, 1.02, 3.97, "Excluded at screening", excluded_screen,
         ["Not on topic: 230,506", "Partial evaluation: 56,242", "No empirical data: 31,472", "Review without economic evidence: 22,395", "Non-clinical consequences: 8,702"]),
        ("eligibility_exclusions", 4.75, 1.60, 4.89, "Excluded following additional\neligibility and scope checks", excluded_total,
         [f"{key}: {value:,}" for key, value in combined_reasons.items()]),
        ("publication_duplicates", 7.15, .40, 7.35, "Duplicate publications removed", S.DUP_PUBS, []),
    ]
    for key, y, h, branch, title, n, lines in sides:
        box(key, rx, y, rw, h, title, n, lines, color=grey)
        arrow(cx, branch, rx, branch)
    # A full-width recovery box replaces the clipped bottom-left inset.
    box("recovered", rx, 6.48, rw, .55, "Additional records recovered", S.RECOVERED,
        ["After re-reading 64,944 exclusions"], color=orange)
    arrow(rx, 6.69, cx, 6.69)
    ax.text(.09, 8.60, "Excluded types: cost-minimisation, budget impact and cost of illness.",
            fontsize=7.5, color=muted, va="center")
    ax.text(.09, 8.76, "LLM = large language model. Eligibility exclusions are reported as one combined total.",
            fontsize=7.2, color=muted, va="center")

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    bad = []
    for artist, (x, y, w, h), key in text_checks:
        bb = artist.get_window_extent(renderer).transformed(ax.transData.inverted())
        xx0, xx1 = sorted([bb.x0, bb.x1]); yy0, yy1 = sorted([bb.y0, bb.y1])
        if xx0 < x + .025 or xx1 > x + w - .025 or yy0 < y + .012 or yy1 > y + h - .012:
            bad.append((key, artist.get_text(), [xx0, yy0, xx1, yy1]))
    assert not bad, f"Text outside box: {bad}"
    for ext in ("png", "pdf", "svg"):
        fig.savefig(OUT / f"figure1_prisma.{ext}", dpi=400, facecolor="white")
    plt.close(fig)
    result = {"base": "HEE v3b", "included": len(m), "evaluations": int(evaluations.sum()),
              "standalone_reviews": int((~evaluations).sum()), "all_stage_arithmetic": "passed",
              "text_within_boxes": "passed", "boxes": boxes,
              "combined_eligibility_exclusions": excluded_total,
              "combined_exclusion_reasons": combined_reasons,
              "underlying_checks_for_provenance_only": {"extraction": excluded_eligibility, "followup_eligibility_checks": excluded_followup},
              "label_change": {"original": "Not a study", "display": "No research study reported", "n": 2170},
              "source": "Established screening counts from build_selection_flow_v4.py; included population checked with hee_paths_v3b.read_master()."}
    (OUT / "verification.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("Wrote readable Figure 1; arithmetic, included population and all text bounds verified.")


if __name__ == "__main__":
    main()
