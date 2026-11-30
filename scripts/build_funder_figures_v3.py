"""Redraw the site's general funder figure (bar chart + "Grouped by organisation" treemap) on HEE dataset v3.

New in phase 3 of methods/data_update_v3_plan.md (30 Nov 2026). Before v3 these two figures and their gallery
entry came from build_wellcome_analysis_gbd_v5.py, which also rewrites the hidden, superseded Wellcome section
(content.json, wellcome_analysis.html, fig_wellcome_priorities.*); that must not happen on v3. This script runs
only the funder part, with v6's rules on the v3 inputs (build_wellcome_analysis_gbd_v6_v3data):

  * docs/figures/fig_funder_funders.svg/.png and fig_funder_treemap.svg/.png (v6 plots());
  * the "Top funders" gallery entries in docs/data/content.json: caption and the treemap tab's summary,
    with the code block copied verbatim from v6's main().

    python scripts/build_funder_figures_v3.py
"""
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hee_paths_v3 as P  # noqa: E402,F401  (v3 rebuild marker)
import build_wellcome_analysis_gbd_v6_v3data as v6  # noqa: E402

FILES = ("fig_funder_funders.svg", "fig_funder_funders.png", "fig_funder_treemap.svg", "fig_funder_treemap.png")


def main():
    rows, meta, content, general_entries, source_hash = v6.load_inputs(None)
    v6.set_themes(rows, include_review=False)
    analysis = v6.build_analysis(rows, meta, source_hash)
    if not analysis["donors"]:
        raise SystemExit("No identified funders; refusing to draw an empty figure.")
    for entry in general_entries:
        entry.update(file="fig_funder_funders.svg", title="Top funders: who funds economic evidence, and where?",
                     caption=f"Top 15 recorded funders by unique eligible studies. {analysis['global']['named_funder']:,} of {len(rows):,} studies have a funder identified in Crossref metadata; studies without one may still acknowledge funding in the full text. Blue/coral identify single-country studies by the income group of the country studied in its publication year; grey retains other scope or unavailable income. Names are lightly normalised; counts describe acknowledgements, not funding amounts.")
        nihr = next(d for d in analysis["parent_donors"] if d["funder"] == "NIHR")
        # Alternative views shown as tabs in the figure pop-up; the bar chart stays the default.
        entry["views"] = [
            {"label": "Funders as named", "file": "fig_funder_funders.svg"},
            {"label": "Grouped by organisation", "file": "fig_funder_treemap.svg",
             "title": "Top funders by organisation: who funds the most studies?",
             "summary": (f"The same funders, with programmes and institutes counted under the organisation they belong to. NIHR (incl. HTA Programme: {nihr['hta']:,}) "
                         f"is named in {nihr['n']:,} studies, and the US NIH including its institutes in "
                         f"{next(d['n'] for d in analysis['parent_donors'] if d['funder'] == 'US NIH'):,}. Bigger box = more studies. "
                         "Counts are studies that name a funder, not amounts of money."),
             "caption": ("NIHR includes its programmes (HTA, Public Health Research, HS&DR, Programme Grants for Applied Research, EME, "
                         "Research for Patient Benefit), Biomedical Research Centres, ARCs/CLAHRCs and fellowships. US NIH includes its "
                         "institutes and centres (e.g. NCI, NIAID, NIDA, NHLBI, NIMH, NCATS). Same-named bodies in other countries stay "
                         "separate. Each study counts once per funder; other funders are counted as in the bar chart.")}]
    with tempfile.TemporaryDirectory(dir=v6.OUT) as temporary:
        staging = Path(temporary)
        v6.plots(analysis, staging)
        for name in FILES:
            os.replace(staging / name, v6.OUT / name)
    path = v6.DATA / "content.json"
    path.write_text(json.dumps(content, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    top = ", ".join(f"{d['funder']} ({d['n']:,})" for d in analysis["donors"][:3])
    print(f"{analysis['global']['named_funder']:,} of {len(rows):,} studies name a funder; top: {top}; "
          f"{len(general_entries)} gallery entries updated; wrote {', '.join(FILES)}")


if __name__ == "__main__":
    main()
