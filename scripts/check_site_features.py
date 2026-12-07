"""Check that the site's recent design features are still in place.

Anything pushed to `main` goes live, and docs/app.js is edited by several
people and AI agents. An edit made on an old copy of the file, or a merge
that keeps the wrong side, can quietly undo a feature someone added on
purpose. This script lists those features and, for each one, a few pieces of
code it depends on. If any piece is missing, the feature has probably been
overwritten, and the script says which one and when it was added.

It also checks that the BUILD token in docs/app.js matches the ?v= token
docs/index.html loads app.js with (a mismatch serves visitors a stale file).

Exit status 1 if anything is missing, so it can gate a push.
The git pre-push hook in .githooks/ runs it; see README "Before you push".

ADDING A FEATURE: when you ship a design change colleagues should not lose,
add an entry to FEATURES below (newest first) and run the script once.
REMOVING A FEATURE ON PURPOSE: delete or edit its entry in the same commit,
and say so in the commit message and README "Latest updates".

Usage:
    python scripts/check_site_features.py
    python scripts/check_site_features.py --docs path/to/other/docs   # check a copy
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
if "--docs" in sys.argv:
    DOCS = sys.argv[sys.argv.index("--docs") + 1]

# Each feature: what it does (in plain words), when and where it was added,
# and the code it needs. "needs" maps a file under docs/ to text that must
# appear in it verbatim. Optional "forbids" maps a file to text that must NOT
# appear in it (e.g. internal wording that should never reach readers), and
# optional "fix" tells the person what to run when the check fails.
# Internal details readers must not see (owner, 7 Dec 2026). Checked in the site's caption and page files;
# docs/app.js is checked only for exact reader strings, because its code comments may name scripts and dates.
_READER_FORBIDDEN = [
    "manuscript rule", "manuscript's", "sense check", "Data as of", "data as of", "scripts/", ".py",
    "analysis master", "team GBD", "website list", "override", "unreached", "Full country values",
    "current manuscript", "Leans LMIC", "LMIC share of", "(LMICs)", "L&MIC ", "L&MIC'",
]
_READER_FILES = ["data/content.json", "data/figure_copy.json", "data/figure_updates.json",
                 "figures/fig_glance_regions_who_v4.html", "figures/wellcome_priority_themes.html"]

FEATURES = [
    {
        "name": "Reader-facing text has no internal details (script names, build dates, 'manuscript rule', "
                "'sense check', pipeline terms) and uses plural L&MICs",
        "added": "7 Dec 2026 (owner request, reader-text check)",
        "fix": "Run `HEE_BASE=v3b python scripts/clean_map_wording_v2.py --render` after any builder (not v1). "
               "For the Wellcome page, use builder v19 or later. For docs/app.js, restore the text from "
               "`git log -p docs/app.js`.",
        "needs": {
            "figures/fig_glance_regions_who_v4.html": ['<span class="badge">Searches run July–August 2026</span>'],
            "figures/wellcome_priority_themes.html": ["Data: HEE evidence map ("],
            "app.js": [
                'funder names by keyword rules."',
                "Alignment is measured by the Kullback–Leibler divergence (KLD)",
                "norm(figure.summary) === norm(figure.title)",
                'a.download = "hee_studies_" + fmtNum(studies.length).replace(/,/g, "") + ".csv";',
            ],
        },
        "forbids": {
            **{name: _READER_FORBIDDEN for name in _READER_FILES},
            "app.js": ["keyword rules (scripts/", "from the current manuscript", '"_" + db.dict.meta.built + ".csv"'],
        },
    },
    {
        "name": "Manuscript figures: first Thematic analysis section and full-width Overview card with the four manuscript figures",
        "added": "4 Dec 2026 (owner request)",
        "needs": {"app.js": ['const PAPER_SECTION_TITLE = "Manuscript figures";', "GALLERY.unshift({ ...PAPER_FIGURES_SECTION",
                             "overview-paper-card", "manuscript_fig1_selection.webp", "manuscript_fig2_publication_patterns.webp",
                             "manuscript_fig3_research_focus.webp", "manuscript_fig4_burden_alignment.webp"]},
    },
    {
        "name": "KLD figures use evaluations only and offer publication-weighted mean views",
        "added": "3 Dec 2026 (owner request)",
        "needs": {"app.js": ["figure4_styled_22causes.png", "figure4_styled_16causes.png", "figure4_styled_22causes_weighted.png", "figure4_styled_16causes_weighted.png", "Economic evaluations only; standalone reviews excluded."]},
    },
    {
        "name": "Wellcome Trust naming in the current priority-themes analysis",
        "added": "2 Dec 2026 (owner request)",
        "needs": {
            "app.js": ['title: "Wellcome Trust priority themes"'],
            "figures/wellcome_priority_themes.html": [
                "<title>Wellcome Trust priority themes</title>",
                "WT = Wellcome Trust.",
                "WT-funded",
            ],
        },
    },
    {
        "name": "Funder types: Overview card by funder type, and 'by type of funder' figure on Research funding",
        "added": "1 Dec 2026 (restored at the SME's request)",
        "needs": {
            "app.js": [
                "const FUNDER_TYPE_COUNTS = [",
                "FUNDER_TYPE_COUNTS.map(([label, n]) => [label, 100 * n / FUNDER_STUDIES])",
                "const FUNDER_TYPES_FIGURE = {",
                'file: "fig_funder_types_v1.svg"',
                "fundSec.figs.splice(at < 0 ? 0 : at + 1, 0, FUNDER_TYPES_FIGURE);",
            ],
        },
    },
    {
        "name": "Overview country card uses the manuscript's 154-country base (countries with GBD burden data)",
        "added": "7 Dec 2026 (site denominators match the manuscript)",
        "needs": {
            "app.js": [
                "const burdenCountries = db.countries.filter(r => Number(r.dalys) > 0);",
                "const nWithData = burdenCountries.filter(r => r.studies > 0).length;",
                '"Of " + fmtNum(burdenCountries.length) + " countries with at least one million people, an income group "',
            ],
        },
    },
    {
        "name": "v3 research topic map is its own figure on 'What the research covers', after the intervention circles",
        "added": "30 Nov 2026",
        "needs": {
            "app.js": [
                "const TOPIC_MAP_FIGURE = {",
                'file: "fig_intervention_map_reconciled.webp"',
                '"fig_intervention_map.webp", "fig_intervention_map_reconciled.webp", "fig_intervention_mix.webp"',
                "topicSec.figs.splice(at < 0 ? topicSec.figs.length : at + 1, 0, TOPIC_MAP_FIGURE);",
            ],
        },
    },
    {
        "name": "Wellcome priority themes (final v3.9 page) is the last Thematic analysis section",
        "added": "30 Nov 2026",
        "needs": {
            "app.js": [
                "const WELLCOME_FINAL_SECTION = {",
                '"wellcome_priority_themes.html", html: true, bare: true',
                "GALLERY.push({ ...WELLCOME_FINAL_SECTION",
                '"fig_wellcome_priority_themes_thumb.png"]',
            ],
        },
    },
    {
        "name": "Studies Overview card jumps to the cumulative publication trend",
        "added": "2 Nov 2026 (commit c0267d3)",
        "needs": {
            "app.js": [
                "[STUDIES_CARD]: () => {",
                '[data-trend-mode="cumulative"]',
                ": go to cumulative publication trend",
            ],
            "index.html": ["overview-trend-card", "data-trend-mode"],
        },
    },
    {
        "name": "Other Overview cards link to their Thematic analysis page (TILE_THEME)",
        "added": "23 Oct 2026 (commit 9a787f4)",
        "needs": {
            "app.js": [
                "const TILE_THEME = {",
                '[ACCESS_CARD]: "Authorship & access"',
                '[GEO_CARD]: "Geography"',
                '[METRICS_CARD]: "Methods & metrics"',
                '[MEASURE_CARD]: "Methods & metrics"',
                '[FUNDERS_CARD]: "Research funding"',
                "openOverviewTheme(theme)",
                "overview-nav-card",
                ": open related analysis",
            ],
        },
    },
    {
        "name": "Thematic analysis pages open with their Overview card(s)",
        "added": "23 Oct 2026 (commit 9a787f4)",
        "needs": {
            "app.js": ["function renderSectionTiles(title)", "renderSectionTiles(group ? null : sec.title)"],
            "index.html": ['id="gal-sec-tiles"'],
        },
    },
    {
        "name": "Explorer HALY type filter has 'All' and opens on it",
        "added": "23 Oct 2026 (commit f9b82d5)",
        "needs": {
            "app.js": [
                '["All", "No HALY", "Any HALY", "QALY only", "DALY only", "Both QALY and DALY"]',
                'qaly: "All"',
            ],
        },
    },
    {
        "name": "DOI / publication links in Countries study lists",
        "added": "23 Oct 2026 (commit 9a787f4)",
        "needs": {
            "app.js": [
                "export function studyReference(",
                '"https://doi.org/" + doi',
                'label: "Publication link"',
            ],
        },
    },
    {
        "name": "Progress bar for 'Download filtered studies (CSV)'",
        "added": "23 Oct 2026 (commit 9a787f4)",
        "needs": {
            "app.js": ['$("x-download-progress")', "Building the CSV file"],
            "index.html": ['id="x-download-progress"'],
        },
    },
    {
        "name": "Explorer download has every title plus abstracts (docs/data/text/)",
        "added": "22 Oct 2026 (commit c929906)",
        "needs": {
            "app.js": ['fetch("data/text/index.json', "abstract: payload.a[i]"],
        },
    },
]


def read(name):
    path = os.path.join(DOCS, name)
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return f.read()


def main():
    texts = {}
    problems = []

    for feature in FEATURES:
        missing = []
        for name, snippets in feature["needs"].items():
            if name not in texts:
                texts[name] = read(name)
            text = texts[name]
            if text is None:
                missing.append(f"docs/{name} is missing")
                continue
            missing += [f"docs/{name}: {s}" for s in snippets if s not in text]
        for name, phrases in feature.get("forbids", {}).items():
            if name not in texts:
                texts[name] = read(name)
            text = texts[name]
            if text is None:
                missing.append(f"docs/{name} is missing")
                continue
            missing += [f"docs/{name} must not contain: {p}" for p in phrases if p in text]
        if missing:
            problems.append((feature, missing))

    app = texts.get("app.js") or read("app.js") or ""
    html = texts.get("index.html") or read("index.html") or ""
    build = re.search(r'const BUILD = "([^"]+)"', app)
    loaded = re.search(r'src="app\.js\?v=([^"]+)"', html)
    build_ok = build and loaded and build.group(1) == loaded.group(1)

    if not problems and build_ok:
        print(f"OK: all {len(FEATURES)} protected design features are in place; "
              f"BUILD token {build.group(1)} matches index.html.")
        return 0

    print("PROTECTED SITE FEATURES CHECK FAILED\n")
    for feature, missing in problems:
        print(f"x {feature['name']}")
        print(f"  added {feature['added']}; problems:")
        for m in missing:
            print(f"    - {m}")
        if feature.get("fix"):
            print(f"  fix: {feature['fix']}")
        print()
    if not build_ok:
        print("x BUILD token mismatch: app.js has "
              f"{build.group(1) if build else '(none)'}, index.html loads app.js?v="
              f"{loaded.group(1) if loaded else '(none)'}. Bump both to the same value.\n")
    print("This usually means docs/app.js or docs/index.html was edited from an old copy,\n"
          "or a merge kept the older side. Run `git pull`, compare with `git log -p docs/app.js`,\n"
          "and restore the feature. If you are removing it on purpose, edit FEATURES in\n"
          "scripts/check_site_features.py in the same commit and say so in the commit message.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
