"""Apply the owner's reader-facing wording corrections without changing analysis.

v2 (7 Dec 2026): v1 plus rules that remove internal references (manuscript rule, file names, pipeline terms,
"sense check", build-date badge on the at-a-glance page) and use L&MIC for the low- and middle-income group.

Run with --render to rebuild affected charts using their existing calculations.
Source builders are retained; the same wording rules are applied before rendering
and to the resulting caption files. Private inputs require HEE_BASE=v3b.
"""
import argparse
import json
import os
import re
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
REPLACEMENTS = (
    ("Falling in lower-income research", "Falling share"),
    ("Rising in lower-income research", "Rising share"),
    ("Lower-income research has shifted toward non-communicable disease", "Research in low- and middle-income countries has shifted toward non-communicable diseases"),
    ("Studies in richer and poorer countries measure health gains differently", "Health outcome reporting differs by country income group"),
    ("Lower-income share of studies", "LMIC share of studies"),
    ("richer or poorer countries", "high-income or low- and middle-income countries"),
    ("higher-income settings", "upper-middle- and high-income settings"),
    ("lower-income and high-income countries", "low- and middle-income and high-income countries"),
    ("Disease priorities are changing", "The diseases studied are changing"),
    ("Disease priorities are shifting", "The diseases studied are changing"),
    ("shifting towards long-term illnesses", "shifting towards non-communicable diseases"),
    ("Topical focus by country income group, as in the manuscript's Figure 4:", "Topical focus by country income group:"),
    (", as in the manuscript's Figure 5", ""),
    (" as in the manuscript's Figure 5", ""),
    ("The metric flips with income:", "QALY and DALY reporting differs by country income group:"),
    ("so rich and poor settings are measured in different units.", "reporting patterns differ across income groups."),
    ("so rich and poor ", "reporting patterns differ across income groups. "),
    ("settings are measured in different units.", ""),
    ("Only these two evaluation types report thresholds and incremental ratios.", "This chart includes cost-utility and cost-effectiveness studies."),
    ("Only these two types report thresholds and incremental ratios.", "This chart includes cost-utility and cost-effectiveness studies."),
    ("the cost-effectiveness threshold most, from", "threshold reporting increased most, from"),
    ("The cost-effectiveness threshold rose most,", "The share of abstracts mentioning a cost-effectiveness threshold increased,"),
    (", so country size does not drive the ranking", "; the ratio compares research share with disease-burden share"),
    ("Because the comparison uses shares, large countries do not dominate the ranking.", "The ratio compares research share with disease-burden share."),
    ("utility measures (QALYs, DALYs)", "health outcome measures (QALYs, DALYs)"),
    ("a utility measure", "a health outcome measure"),
    ("Replaces the earlier topic map, whose dot positions came from abstract wording and had no meaningful axes.", ""),
    ("The four main figures from our forthcoming manuscript, as they will appear in the paper.", "The four main figures from the current manuscript."),
    ("economic evaluations of interventions delivered in a single country", "economic evaluations concerning a single country"),
    ("lower-income countries", "low- and middle-income countries"),
    ("lower-income settings", "low- and middle-income settings"),
    ("lower-income research", "research in low- and middle-income countries"),
    ("lower-income burden", "burden in low- and middle-income countries"),
    ("lower-income shortfalls", "shortfalls in low- and middle-income countries"),
    ("lower-income gaps", "gaps in low- and middle-income countries"),
    ("Leans lower-income", "Leans LMIC"),
    # v2 (7 Dec 2026): remove internal references and pipeline jargon from reader-facing text.
    (" (manuscript rule for country-level comparisons)", ""),
    (" (manuscript rule for country-level burden comparisons)", ""),
    ("the manuscript's 154 countries", "the 154 countries"),
    ("Study-selection flow, as in the manuscript's Figure 1:", "Study-selection flow:"),
    ("The four main figures from the current manuscript.", "The four main figures from the paper that accompanies this map."),
    ("A sense check then excluded", "Additional eligibility and scope checks then excluded"),
    ("excluded at the sense check (", "excluded at additional eligibility and scope checks ("),
    ("Excluded — sense check (", "Excluded — additional eligibility and scope checks ("),
    ("Taiwan uses the recorded high-income override.", "Taiwan is counted as high income."),
    ("solid lines cover 153 classified countries from the 155-country website list (2 unreached); dashed lines cover "
     "196 classified/overridden Natural Earth Sovereign country/Country entities (19 unreached), with no population floor.",
     "the solid lines cover the 153 countries with an income group among the 155 countries profiled on this map "
     "(2 not yet reached); the dashed lines cover all 196 countries and territories on the world map with an income "
     "group, with no minimum population (19 not yet reached)."),
    (" Full country values: research_burden_ratios.csv.", ""),
    (" Full country values: fig_funder_scorecard_v2.csv.", ""),
    (" Full country values: fig_funder_scorecard_absolute.csv.", ""),
    ("included records with a model-use flag", "included records with known model use"),
    ("including records with an unavailable flag", "including records where an item could not be determined"),
    ("Dashed reference: 58.3 %,", "Dashed reference: 58.3%,"),
    (" — reporting patterns differ across income groups.  ", ". "),
    # LMIC = lower-middle income only; the whole low- and middle-income group is L&MIC (house convention, 2 Dec 2026).
    # Plural: no single country is both low and middle income (owner, 7 Dec 2026).
    ("LMIC share of studies", "L&MICs' share of studies"),
    ("Leans LMIC", "Toward L&MICs"),
    ("Leans high-income", "Toward high income"),
    ("low- and middle-income countries (LMICs)", "low- and middle-income countries (L&MICs)"),
    ("Lower-income countries' share of studies", "Low- and middle-income countries' share of studies"),
)


def clean(text):
    for before, after in REPLACEMENTS:
        text = text.replace(before, after)
    redundant = ("Income group: the World Bank group of the country studied, as classified in July of the publication year. ")
    if "Income group at publication:" in text:
        text = text.replace(redundant, "")
    return text


def walk(value):
    if isinstance(value, dict):
        return {k: (clean(v) if isinstance(v, str) and k in {"title", "summary", "caption", "blurb", "label", "paper01_caption"} else walk(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [walk(v) for v in value]
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--render-only", nargs="+", help="Names of existing builders to redraw")
    args = parser.parse_args()
    curated = {name: json.loads((ROOT / "docs" / "data" / name).read_text(encoding="utf-8")) for name in ("figure_copy.json", "figure_updates.json")}
    if args.render or args.render_only:
        if os.environ.get("HEE_BASE") != "v3b":
            raise SystemExit("Set HEE_BASE=v3b before rendering")
        sys.path.insert(0, str(ROOT / "scripts"))
        import hee_paths_v3 as paths
        if not paths.INTERVENTION_CLASS.exists():
            paths.INTERVENTION_CLASS = paths.DATA / "hee_intervention_class_v3b.csv"
        for name in (args.render_only or ("build_income_pubyear_figures_v3.py", "build_income_pubyear_figures_v4.py", "build_gbd_figures_v3.py", "build_eval_type_figures_v3.py", "build_funder_scorecard_v4.py", "build_funder_scorecard_absolute_v3.py")):
            path = ROOT / "scripts" / name
            sys.argv = [str(path)]
            source = clean(path.read_text(encoding="utf-8"))
            exec(compile(source, str(path), "exec"), {"__name__": "__main__", "__file__": str(path)})
    for name in ("content.json", "figure_copy.json", "figure_updates.json"):
        path = ROOT / "docs" / "data" / name
        raw = path.read_text(encoding="utf-8")
        value = walk(json.loads(raw))
        for key, entry in curated.get(name, {}).items():
            for field in ("title", "summary"):
                if field in entry:
                    value.setdefault(key, {})[field] = clean(entry[field])
        if "fig_theme_rank.webp" in value and name == "figure_copy.json":
            value["fig_theme_rank.webp"]["title"] = "Research topics differ between high-income and low- and middle-income countries"
            value["fig_theme_rank.webp"]["summary"] = "Compare topics with the highest shares of studies in high-income countries and in low- and middle-income countries. These are the topics most concentrated in each setting, rather than the most frequently studied topics overall."
        compact = not raw.lstrip().startswith("{\n")
        path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":") if compact else None, indent=None if compact else (1 if name == "figure_updates.json" else 2)) + "\n", encoding="utf-8")
    for name in ("docs/app.js", "docs/figures/fig_glance_regions_who_v4.html"):
        path = ROOT / name
        raw = path.read_bytes()
        updated = clean(raw.decode("utf-8"))
        if name.endswith(".html"):
            # The builder stamps the newest input file's date, which readers take for a data cut-off.
            updated = re.sub(r'<span class="badge">Data as of [^<]*</span>',
                             '<span class="badge">Searches run July–August 2026</span>', updated)
            updated = re.sub(r"Evidence Map, data as of [^;<]*; studies published", "Evidence Map; studies published",
                             updated)
        path.write_bytes(updated.encode("utf-8"))
    print("Reader-facing wording updated.")


if __name__ == "__main__":
    main()
