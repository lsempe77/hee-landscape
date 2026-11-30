"""Build the Wellcome priority-themes view on the GBD 2023 disease coding.

v6_v3data (30 Nov 2026, HEE dataset v3; phase 3 of methods/data_update_v3_plan.md): v6 with the v3 inputs
only, so build_wellcome_analysis_gbd_v16.py (the final v3.9 design on v3 data) and build_funder_figures_v3.py
can import it. load_inputs() reads the v3 base (scripts/hee_paths_v3.py: master site copy with
income_broad_pubyear under the paper's rule, and the v3 GBD files); `raw` is ignored. The v3 master has no
`url` column (left blank; pages link the DOI). Reviewed Climate & Health records that are not in the v3 base
are dropped with a note (Climate & Health is out of the final scope). Added-on-review records (REVIEW_ADDED)
are checked only if they are still Wellcome-funded and outside every theme on v3; any that are not are
dropped with a note (the final page counts none of them). Rules, themes and rendering are unchanged.

Version 5 of build_wellcome_analysis_gbd.py (v4 kept): the Mental Health theme covers all mental
health (GBD 2023 mental and substance use disorders), since Wellcome also funds work beyond its
stated focus; that focus (anxiety, depression, psychosis: GBD level-3 depressive and anxiety
disorders, schizophrenia, bipolar disorder) is shown as a sourced subset. The page
drops repeated blocks and links each theme card to how the theme was matched.

Version 4 of build_wellcome_analysis_gbd.py (v3 kept): same data and counts, redesigned page.
One hero number and bar replace the four summary counts; the outside-themes list is a
closed drawer; theme cards replace the overview table; each theme combines its settings
and top funders in one panel; the publication-year table becomes a chart styled after
the Overview trend; a purple-led palette checked for colour-vision separation. When
embedded in the site the page hides its own title, which the section already shows.

Version 3 of build_wellcome_analysis_gbd.py (v2 kept): reads the final v2.1
analysis master (41,610 eligible studies) and splits HIC/LMIC settings by the
World Bank income group in force at publication year (income_broad_pubyear)
instead of the fixed income_broad. Theme and funder counts are unchanged. The general funder figure's caption in
content.json is left as published: this script does not redraw that figure.

Version 2 of build_wellcome_analysis_gbd.py (kept): same themes; the source
line now names the GBD share and the date the analysis was rebuilt, in place
of the web-data export date. Earlier notes follow.

Copy of build_wellcome_analysis.py (kept) in which the Infectious Diseases and
Mental Health themes use the team share v2.1 GBD 2023 coding
(data/raw/hee_share_v2_1/gbd_disease_long.csv) instead of the 14 MeSH-based
disease groups: Infectious Diseases = any GBD infectious cause (HIV/AIDS & STIs,
respiratory infections & TB, enteric infections, malaria & neglected tropical
diseases, other infectious diseases, or an infection with the type not stated);
Mental Health = GBD mental disorders or substance use disorders. Only the
Wellcome outputs are replaced (fig_wellcome_priorities.*, wellcome_analysis.*,
wellcome_theme_funders.csv, and the section in content.json); the general
funder figures the original script also draws are left as published.

Version 6 (v5 kept): 17 Wellcome-funded publications that GBD codes to other conditions, judged on title-and-abstract
review to fit a theme (REVIEW_ADDED), are counted in their theme and marked ◆ in the theme lists; --toggle instead renders
a GBD-only / added-on-review toggle. v6 builds the standalone export only (exports/wellcome_themes_v6_build/, packed by
export_wellcome_standalone_v2.py); it writes nothing to docs/.

Run: python scripts/build_wellcome_analysis_gbd_v6.py [--raw data/raw] [--toggle]
Requires matplotlib. All inputs are validated and all outputs staged before
replacing published files. Raw records stay in data/raw; public outputs contain
aggregate counts and a title-screen audit of already-public publications.
"""
import argparse
from collections import Counter, defaultdict
import csv
import datetime
import hashlib
import html
import json
import os
from pathlib import Path
import re
import tempfile
import textwrap

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "docs" / "data"
OUT = ROOT / "docs" / "figures"
BUILD_OUT = ROOT / "exports" / "wellcome_themes_v6_build"  # v6 writes here only; export_wellcome_standalone_v2.py packs it
SECTION = "Wellcome priority themes"
INCOMES = ["High-income setting", "Low- & middle-income setting", "Other scope / income unavailable"]
try:
    from figure_style import BACKGROUND, FUNDER_COLORS, LAVENDER, shade_bars, tidy_svg
except ModuleNotFoundError:
    from scripts.figure_style import BACKGROUND, FUNDER_COLORS, LAVENDER, shade_bars, tidy_svg

COLORS = FUNDER_COLORS
PRIORITIES = {
    "infectious": ("Infectious Diseases", "https://wellcome.org/our-priorities/infectious-disease",
                   "Broad proxy: studies whose title and abstract were coded to a Global Burden of Disease (GBD 2023) infectious cause: HIV/AIDS and sexually transmitted infections, respiratory infections and tuberculosis, enteric infections, malaria and neglected tropical diseases, other infectious diseases, or an infection of unstated type. Studies without a disease code are not treated as evidence of absence."),
    "mental": ("Mental Health", "https://wellcome.org/our-priorities/mental-health",
               "This theme covers all mental health research in the map: publications coded to the GBD 2023 causes mental disorders or substance use disorders. Wellcome's stated focus within mental health is anxiety, depression and psychosis; those publications (GBD depressive disorders, anxiety disorders, schizophrenia and bipolar disorder, which Wellcome's funding calls list among psychotic disorders) are shown as a subset. The theme is broad because Wellcome also funds mental health work beyond its stated focus."),



    "climate": ("Climate & Health", "https://wellcome.org/our-priorities/climate-and-health",
                "Reviewed keyword screen: the titles and abstracts of all eligible studies were searched for climate, extreme heat and weather, air pollution, emissions and related terms, and every candidate was reviewed against Wellcome's Climate & Health framing (health impacts of climate change, climate-sensitive infectious disease, air pollution, and mitigation with health co-benefits). Studies of health care's own emissions are included and shown separately. The GBD cause list has no climate category, so this theme does not use disease codes."),
}
# Reviewed Climate & Health list (scripts/build_climate_candidates.py, then a review of every candidate).
CLIMATE_REVIEW = ROOT / "exports" / "climate_health_review_decisions_2026-10-12.csv"
CLIMATE_SECTOR = "Health-sector emissions"
# Parent funders for the merged treemap view only; the bar chart keeps names as normalised.
# NIHR: its programmes (HTA, PHR, HS&DR, PGfAR, EME, RfPB), BRCs, ARCs/CLAHRCs, schools and fellowships.
NIHR_FAMILY = re.compile(r"\bnihr\b|national institute (for|of) health (and care )?research|health technology assessment|"
                         r"public health research programme|health (services|and social care) (and )?delivery research|"
                         r"programme grants for applied research|efficacy and mechanism evaluation|research for patient benefit|"
                         r"biomedical research centre|applied research collaboration|clahrc|"
                         r"collaboration for leadership in applied health research|school for primary care research", re.I)
# US NIH: the agency and its institutes and centres. Same-named bodies in other countries stay separate.
NIH_FAMILY = re.compile(r"^us nih$|national institutes of health|\bnih\b|national cancer institute|"
                        r"national heart,? lung,? and blood institute|national institute of allergy and infectious disease|"
                        r"national institute (on|of) drug abuse|national center for advancing translational sciences|"
                        r"national institute of mental health|national institute of diabetes and digestive and kidney disease|"
                        r"child health and human development|eunice kennedy shriver|national institute on aging|"
                        r"national institute of general medical sciences|national institute of arthritis and musculoskeletal|"
                        r"national institute on minority health|fogarty international center|national institute on alcohol abuse|"
                        r"national institute of neurologic(al)? disorders|national human genome research institute|"
                        r"national institute of nursing research|national institute of dental and craniofacial|"
                        r"national institute of biomedical imaging|national institute of environmental health sciences|"
                        r"national institute on deafness|national center for complementary and integrative health|"
                        r"national library of medicine|national eye institute", re.I)
NON_US = re.compile(r"\b(korea\w*|french|france|colombia\w*|malaysia\w*|brazil\w*|japan\w*|ital(y|ian)|thai\w*|india\w*|"
                    r"canad\w*|mexic\w*|china|chinese|iran\w*|pakistan\w*|nigeria\w*|vietnam\w*|peru\w*|chile\w*|"
                    r"argentin\w*|taiwan\w*|egypt\w*)\b", re.I)
TREEMAP_N = 15


def parent_funder(name):
    """Parent organisation for the merged view; NIHR and US NIH absorb their programmes and institutes."""
    if NON_US.search(name):
        return name
    if NIHR_FAMILY.search(name):
        return "NIHR"
    if NIH_FAMILY.search(name):
        return "US NIH"
    return name
MENTAL_FOCUS = re.compile(r"\banxiet\w*|\bdepress\w*|\bpsychos\w*|\bpsychoti\w*|\bschizophren\w*", re.I)
# Indicative title-keyword groups for Wellcome-funded studies outside all three themes.
# First match wins; unmatched studies fall into the final catch-all group.
# Why infection-related research such as HPV vaccination is outside the GBD-based Infectious Diseases theme.
GBD_RULE_TITLE = "How HPV vaccine and hepatitis C studies are classified"
GBD_RULE = ("GBD counts each illness once, under the disease people suffer or die from rather than under its cause, so totals never double-count. "
            "HPV, for example, is counted under cervical cancer, just as smoking-related lung cancer is counted as lung cancer. "
            "The map follows the same rule: each study is coded to the condition its intervention aims to prevent or treat. "
            "So HPV vaccine studies are coded to cervical cancer (Neoplasms), hepatitis C treatment to cirrhosis and other chronic liver diseases, "
            "and maternal Group B strep vaccination to neonatal disorders. These classifications follow GBD's rules. Because this theme is defined by "
            "GBD infectious causes, and these conditions are not among them, such studies are reported separately rather than counted in the theme. "
            "The same rule applies to every publication in the map, whoever funds it; "
            "no publication was moved in or out of the theme by hand.")
OUTSIDE_GROUPS = [
    ("infectious", "Vaccines, hepatitis C and antibiotic use",
     re.compile(r"malaria|tubercul|\bhiv\b|antiretroviral|hepatitis|cryptococc|talaromyc|shigella|strep|sars-cov|coronavirus|covid|dengue|wolbachia|\bhpv\b|sepsis|febrile|antibiotic|cephalosporin|infection", re.I),
     "Following GBD 2023 rules, each study is classified under the condition its intervention prevents or treats, shown beside each title: "
     "HPV vaccination to cervical cancer (Neoplasms); hepatitis C treatment to cirrhosis and other chronic liver diseases (Digestive diseases), "
     "where GBD counts the lasting harm of chronic hepatitis C; maternal Group B strep vaccination to neonatal disorders, the newborn illness it prevents; "
     "antibiotic prophylaxis in miscarriage surgery to maternal disorders; and an antibiotic stewardship programme to no single disease. "
     "These conditions are not GBD infectious causes, so the studies are reported here rather than in the Infectious Diseases theme."),
    ("mental", "Alcohol policy and wellbeing programmes",
     re.compile(r"alcohol|\bdrug\b|mindfulness|mental health", re.I),
     "These studies address alcohol policy, such as minimum pricing and taxation, or include mental health among the outcomes of a wider programme. "
     "Under the map's coding rules, each study is classified under the condition its intervention mainly targets; alcohol policies act on a risk factor "
     "(alcohol use) that affects many conditions, so they are recorded under that risk factor. These are not GBD mental or substance-use causes, "
     "so the studies are reported here rather than in the Mental Health theme."),
    ("food", "Food systems and diet",
     re.compile(r"food|diet|meals?\b|salt|palm oil|meat|tariff|undernutrition", re.I), None),
    ("cardiometabolic", "Cardiometabolic disease and obesity",
     re.compile(r"diabet|hypertens|cardiovascular|obes|weight management|stroke|retinopathy", re.I), None),
    ("mnch", "Maternal, newborn and child health",
     re.compile(r"maternal|newborn|neonat|caesarean|post-partum|fertility|life-saving practices", re.I), None),
    ("cancer", "Cancer screening and care", re.compile(r"cancer|melanoma", re.I), None),
    ("activity", "Physical activity", re.compile(r"physical activity|walking|dance", re.I), None),
    ("systems", "Health systems, policy and methods",
     re.compile(r"benefits package|development assistance|basic income|tobacco|frailty|falls|life table|childhood policy|non-communicable", re.I), None),
]
OUTSIDE_OTHER = ("other", "Other clinical care", None)
PLACEHOLDERS = re.compile(r"^(?:na|n/a|none\.?|unknown|not (?:reported|available|applicable|stated)|no (?:funding|funder|external funding)|self[ -]funded|self[ -]funding)[.!]?$", re.I)


def clean(value):
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def normalize_funder(value):
    value = clean(value)
    if not value or PLACEHOLDERS.fullmatch(value):
        return None
    low = value.casefold()
    if re.match(r"^(?:none\b|no (?:specific |external )?funding\b|self[ -]funded\b|not funded\b|not available\b)", low):
        return None
    # This is a separate US foundation, not Wellcome Trust.
    if re.search(r"burroughs[ -]+wellcome", low):
        return "Burroughs Wellcome Fund"
    if re.search(r"\bwellcome\b", low):
        return "Wellcome Trust"
    rules = [
        (r"health technology assessment", "NIHR HTA Programme"),
        (r"national institute for health(?: and care)? research|^nihr$", "NIHR"),
        (r"national institutes of health|^nih$", "US NIH"),
        (r"gates foundation", "Gates Foundation"),
        (r"^medical research council$|medical research council.*(?:uk|united kingdom)", "UK MRC"),
        (r"national natural science foundation of china", "NSFC (China)"),
        (r"national health and medical research council|^nhmrc$", "NHMRC (Australia)"),
        (r"health research council of new zealand", "HRC (New Zealand)"),
        (r"^pfizer(?: inc\.?)?$", "Pfizer"),
        (r"^astrazeneca(?: ab| uk| plc)?$", "AstraZeneca"),
        (r"^zonmw$", "ZonMw"),
    ]
    for pattern, name in rules:
        if re.search(pattern, low):
            return name
    return value


def funders_of(value):
    names = set()
    for item in value.split(";"):
        normalized = normalize_funder(item)
        if normalized:
            names.add(normalized)
        # Keep explicitly named cofunders in joint Wellcome strings.
        if normalized == "Wellcome Trust":
            for pattern, name in [(r"\broyal society\b", "Royal Society"),
                                  (r"\bmedical research council\b", "UK MRC"),
                                  (r"\bnihr\b|national institute for health", "NIHR")]:
                if re.search(pattern, item, re.I):
                    names.add(name)
    return names


def load_climate_review(path):
    """Included record IDs and sub-areas from the reviewed Climate & Health decisions, plus the number reviewed."""
    if not path.is_file():
        raise ValueError(f"Missing reviewed Climate & Health decisions: {path}")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        decisions = list(csv.DictReader(handle))
    if not decisions or any(d["decision"] not in ("Include", "Exclude") for d in decisions):
        raise ValueError("Climate & Health decisions must be complete: every candidate marked Include or Exclude.")
    included = {d["record_id"]: d["subarea"] for d in decisions if d["decision"] == "Include"}
    if any(not subarea for subarea in included.values()):
        raise ValueError("Every included Climate & Health study needs a sub-area.")
    return included, len(decisions)


GBD_LONG = Path("hee_share_v2_1") / "gbd_disease_long.csv"
GBD_BY_RECORD = Path("hee_share_v2_1") / "gbd_by_record.csv"  # level-3 causes, for the Mental Health focus
GBD_HIERARCHY = Path("hee_share_v2_1") / "gbd2023_cause_hierarchy_l3_l2_l1.csv"  # level 3 -> level 2, for theme breakdowns
GBD_INFECTIOUS = {"HIV/AIDS and sexually transmitted infections", "Respiratory infections and tuberculosis", "Enteric infections", "Neglected tropical diseases and malaria", "Other infectious diseases", "Infections, disease not stated"}
GBD_MENTAL = {"Mental disorders", "Substance use disorders"}
# How each theme's publications were matched, shown beside each theme and in the technical details.
# Keyword lists summarise scripts/build_climate_candidates.py (the regular expressions are in its "Keyword list" sheet).
INFECTIOUS_GROUPS = ["HIV/AIDS and sexually transmitted infections", "Respiratory infections and tuberculosis", "Enteric infections",
                     "Neglected tropical diseases and malaria", "Other infectious diseases", "Infections, disease not stated"]
# Wellcome's mental health focus: anxiety, depression and psychosis. Wellcome counts bipolar disorder among
# psychotic disorders; GBD has no separate psychosis cause, so schizophrenia and bipolar disorder stand in for it.
MENTAL_GROUPS = ["Depressive disorders", "Anxiety disorders", "Schizophrenia", "Bipolar disorder"]
MENTAL_BROAD_GROUPS = ["Mental disorders", "Substance use disorders"]
# Sources for the focus: Wellcome's Mental Health priority page, and a funding call that lists bipolar disorder among psychotic disorders.
MENTAL_SOURCE = "https://wellcome.org/our-priorities/mental-health"
MENTAL_BIPOLAR_SOURCE = "https://wellcome.org/research-funding/schemes/mental-health-award-transforming-early-intervention"
CLIMATE_KEYWORDS = [
    ("Health impacts of climate change", "climate change, global warming, climate crisis, climate-sensitive, climate adaptation or resilience, "
     "extreme heat, heatwaves, heat stress, extreme weather, floods, drought, wildfires, cyclones and hurricanes, sea-level rise, natural disasters"),
    ("Air pollution", "air pollution, air quality, particulate matter (PM2.5, PM10), black carbon, household or indoor air, cookstoves, solid or biomass fuels"),
    ("Mitigation with health co-benefits", "greenhouse gas, carbon or CO2 emissions, carbon footprint, carbon tax or pricing, decarbonisation, net zero, "
     "low carbon, sustainable diets, planetary health, environmental sustainability, active travel, clean or renewable energy"),
    ("Climate-sensitive infectious disease", "a climate or weather term (climate, weather, rainfall, seasonal temperature) together with dengue, malaria, "
     "cholera, vector-borne disease, Zika, chikungunya, leishmaniasis, schistosomiasis or diarrhoeal disease"),
    ("Health-sector emissions", "an emissions term together with a health-care setting (hospitals, surgery, inhalers, anaesthesia, dialysis, telemedicine)"),
]
CLIMATE_EXCLUSIONS = "non-environmental uses such as 'organisational climate', 'current climate', 'positron emission' or 'flooding with fluid'"
CLIMATE_NO_GBD = ("The GBD cause list classifies diseases and injuries; it has no climate category. Climate affects health through many "
                  "causes at once (heat, air pollution, infections, injuries), so no set of GBD causes identifies climate-and-health research.")
GBD_SHARE_RECEIVED = "30 November 2026"  # v3 share
# Added on review (v6): Wellcome-funded publications outside every theme under the GBD-based definitions that a
# title-and-abstract review judged to fit a Wellcome theme. They count only in the "Include studies added on review"
# view and carry REVIEW_MARK wherever they are listed. Only Wellcome-funded publications were reviewed this way.
# record_id -> (theme, why it fits); climate additions also need a sub-area.
REVIEW_MARK = "◆"
REVIEW_PHRASE = "Added on review"
REVIEW_GROUP = "Added on review (GBD codes another condition)"
REVIEW_ADDED = {
    "131199142": ("infectious", "antimicrobial stewardship (drug-resistant infection)"),
    "131973623": ("infectious", "HPV vaccination"),
    "131972588": ("infectious", "HPV vaccination"),
    "131545348": ("infectious", "HPV vaccination"),
    "131654304": ("infectious", "HPV vaccination"),
    "131222628": ("infectious", "hepatitis C"),
    "131404704": ("infectious", "hepatitis C"),
    "131447734": ("infectious", "hepatitis C"),
    "131566130": ("infectious", "hepatitis C"),
    "131707323": ("infectious", "hepatitis C"),
    "131160186": ("infectious", "Group B streptococcus vaccination"),
    "131387335": ("infectious", "Group B streptococcus vaccination"),
    "131117012": ("infectious", "antibiotic prophylaxis against infection"),
    "132325525": ("mental", "mental health problems are a primary outcome"),
    "132096369": ("climate", "environmental and carbon effects of a food tax"),
    "132103605": ("climate", "health and environmental co-benefits of a meat tax"),
    "132530578": ("climate", "active travel (walking to work)"),
}
REVIEW_CLIMATE_SUBAREA = "Mitigation with health co-benefits"


def gbd_label(r, status, risk):
    """Plain label for a publication's GBD code, shown beside each study outside the themes."""
    if r["gbd_l3"]:
        return "; ".join(sorted(r["gbd_l3"]))
    if r["gbd"]:
        return "; ".join(sorted(r["gbd"]))
    if status == "risk_factor_only" and risk:
        return f"risk factor: {risk.replace(';', ',')}"
    if status == "no_specific_disease":
        return "not specific to one disease"
    return "not linked to a specific disease"


def load_inputs(raw):
    import hee_paths_v3 as P  # v3: every input from the v3 share; `raw` is ignored
    from funder_rule_v3 import funder_names
    master_path = P.MASTER_SITE
    gbd_long, gbd_by_record, gbd_hierarchy = P.GBD_DISEASE_LONG, P.GBD_BY_RECORD, P.GBD_CAUSE_HIERARCHY
    required = [master_path, gbd_long, gbd_by_record, gbd_hierarchy, DATA / "dict.json", DATA / "content.json"]
    missing = [str(p) for p in required if not p.is_file() or p.stat().st_size == 0]
    if missing:
        raise ValueError("Missing or empty inputs: " + ", ".join(missing))
    meta = json.loads((DATA / "dict.json").read_text(encoding="utf-8"))["meta"]
    content = json.loads((DATA / "content.json").read_text(encoding="utf-8"))
    with master_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = {"record_id", "is_eligible", "title", "year", "funders", "income_broad_pubyear", "geo_scope", "disease_groups"}
        if not fields.issubset(reader.fieldnames or []):
            raise ValueError("The analysis master lacks required columns: " + ", ".join(sorted(fields - set(reader.fieldnames or []))))
        all_rows = list(reader)
    for r in all_rows:
        r.setdefault("url", "")  # v3 master has no url column
    if len({r["record_id"] for r in all_rows}) != len(all_rows) or any(not r["record_id"] for r in all_rows):
        raise ValueError("Analysis-master record IDs must be present and unique.")
    rows = [r for r in all_rows if r["is_eligible"] == "TRUE"]
    gbd = defaultdict(set)
    with gbd_long.open(encoding="utf-8", newline="") as handle:
        for g in csv.DictReader(handle):
            gbd[g["record_id"]].add(g["grp"])
    gbd_l3, gbd_status, gbd_risk = defaultdict(set), {}, {}
    with gbd_hierarchy.open(encoding="utf-8", newline="") as handle:
        l3_to_l2 = {h["l3_name"]: h["l2_name"] for h in csv.DictReader(handle)}
    with gbd_by_record.open(encoding="utf-8", newline="") as handle:
        for g in csv.DictReader(handle):
            gbd_l3[g["record_id"]].update(c.strip() for c in g["gbd_l3"].split(";") if c.strip())
            gbd_status[g["record_id"]], gbd_risk[g["record_id"]] = g["gbd_status"], g["gbd_risk_l3"]
    climate, reviewed = load_climate_review(CLIMATE_REVIEW)
    unknown = set(climate) - {r["record_id"] for r in rows}
    if unknown:  # v3: Climate & Health is out of the final scope; drop reviewed records not in the v3 base
        print(f"note: {len(unknown)} reviewed Climate & Health records are not in the v3 base; dropped")
        climate = {k: v for k, v in climate.items() if k not in unknown}
    meta = {**meta, "climate_reviewed": reviewed}
    if len(rows) != meta["n_studies"] or not rows:
        raise ValueError(f"Eligible count {len(rows)} does not match web data {meta['n_studies']}; rebuild the matching dataset first.")
    for r in rows:
        if not r["title"] or not r["year"].isdigit() or not meta["years"][0] <= int(r["year"]) <= meta["years"][1]:
            raise ValueError("Invalid title or publication year for " + r["record_id"])
        if r["income_broad_pubyear"] not in ("NA", "", "High income", "Low & middle income"):
            raise ValueError("Unrecognised income classification for " + r["record_id"])
        # v3: corrected "no funder" rule (funder_rule_v3: manuscript rule + fixes; 30 Nov 2026)
        r["named_funders"] = funder_names(r["funders"], funders_of)
        r["wellcome"] = "Wellcome Trust" in r["named_funders"]
        r["setting"] = (0 if r["income_broad_pubyear"] == "High income" else 1) if r["geo_scope"] == "single_country" and r["income_broad_pubyear"] in ("High income", "Low & middle income") else 2
        r["gbd"] = gbd.get(r["record_id"], set())
        r["gbd_l3"] = gbd_l3.get(r["record_id"], set())
        r["mental_broad"] = bool(r["gbd"] & GBD_MENTAL)
        r["mental_conditions"] = ({c for c in r["gbd_l3"] if l3_to_l2.get(c) in GBD_MENTAL}
                                  or {f"{g} (condition not specified)" for g in r["gbd"] & GBD_MENTAL})
        r["gbd_label"] = gbd_label(r, gbd_status.get(r["record_id"], ""), gbd_risk.get(r["record_id"], ""))
        r["climate_keyword"] = climate.get(r["record_id"])
        r["themes_gbd"] = {k for k, match in [("infectious", bool(r["gbd"] & GBD_INFECTIOUS)),
                                               ("mental", r["mental_broad"]),
                                               ("climate", r["climate_keyword"] is not None)] if match}
        r["review"] = REVIEW_ADDED.get(r["record_id"], (None, None))[0]
        r["review_reason"] = REVIEW_ADDED.get(r["record_id"], (None, None))[1]
    by_id = {r["record_id"]: r for r in rows}
    dropped = []
    for rid, (theme, _) in list(REVIEW_ADDED.items()):
        r = by_id.get(rid)
        if r is None or theme not in PRIORITIES or not r["wellcome"] or r["themes_gbd"]:
            dropped.append(rid)  # v3: no longer eligible, Wellcome-funded or outside the themes
            del REVIEW_ADDED[rid]
            if r is not None:
                r["review"] = r["review_reason"] = None
    if dropped:
        print(f"note: {len(dropped)} added-on-review records no longer qualify on v3 and are dropped: {', '.join(dropped)}")
    set_themes(rows, include_review=False)
    entries = [f for s in content["gallery"] for f in s["figs"] if f["file"] in ("fig_funder_funders.webp", "fig_funder_funders.svg")]
    if not entries:
        raise ValueError("The gallery has no general funder figure to update.")
    return rows, meta, content, entries, hashlib.sha256(master_path.read_bytes()).hexdigest()


def set_themes(rows, include_review):
    """Theme membership for one view: the GBD-based definitions, optionally plus the publications added on review."""
    for r in rows:
        added = include_review and r["review"] is not None
        r["added"] = added
        r["themes"] = r["themes_gbd"] | ({r["review"]} if added else set())
        r["climate_subarea"] = r["climate_keyword"] or (REVIEW_CLIMATE_SUBAREA if added and r["review"] == "climate" else None)


def donor_counts(rows):
    counts = defaultdict(lambda: [0, 0, 0])
    for r in rows:
        for name in r["named_funders"]:
            counts[name][r["setting"]] += 1
    return sorted(({"funder": name, "n": sum(values), "income_counts": values} for name, values in counts.items()), key=lambda d: (-d["n"], d["funder"].casefold()))


def parent_donor_counts(rows):
    """Unique studies per parent funder, with the names merged into each parent and the HTA share of NIHR."""
    counts, merged = defaultdict(set), defaultdict(set)
    for r in rows:
        for name in r["named_funders"]:
            parent = parent_funder(name)
            counts[parent].add(r["record_id"])
            merged[parent].add(name)
    hta = sum("NIHR HTA Programme" in r["named_funders"] for r in rows)
    ranked = sorted(counts, key=lambda p: (-len(counts[p]), p.casefold()))
    return [{"funder": p, "n": len(counts[p]), "merged_names": len(merged[p]),
             **({"hta": hta} if p == "NIHR" else {})} for p in ranked[:50]]


def stats(rows):
    return {"n": len(rows), "named_funder": sum(bool(r["named_funders"]) for r in rows),
            "wellcome": sum(r["wellcome"] for r in rows),
            "income_counts": [sum(r["setting"] == i for r in rows) for i in range(3)],
            "wellcome_income_counts": [sum(r["wellcome"] and r["setting"] == i for r in rows) for i in range(3)]}


def build_analysis(rows, meta, source_hash):
    themes = {}
    for key, (label, url, definition) in PRIORITIES.items():
        subset = [r for r in rows if key in r["themes"]]
        themes[key] = {"label": label, "url": url, "definition": definition, **stats(subset), "donors": donor_counts(subset),
                       "added": sum(r["added"] for r in subset)}
    focus_rows = [r for r in rows if r["gbd_l3"] & set(MENTAL_GROUPS)]
    themes["mental"]["focus"] = {"n": len(focus_rows), "wellcome": sum(r["wellcome"] for r in focus_rows),
                                 "named_funder": sum(bool(r["named_funders"]) for r in focus_rows)}
    def subgroups(subset, groups_of, focus=()):
        """Publications per group (a publication can be in several), with the Wellcome-funded ones listed."""
        members = defaultdict(list)
        for r in subset:
            for g in groups_of(r):
                members[g].append(r)
        return [{"label": g, "n": len(rs), "wellcome": sum(r["wellcome"] for r in rs), "focus": g in focus,
                 "studies": [{"title": r["title"], "year": r["year"], "url": r["url"], "added": r["added"], "reason": r["review_reason"], "gbd": r["gbd_label"]}
                             for r in sorted((r for r in rs if r["wellcome"]), key=lambda r: (r["year"], r["title"]))]}
                for g, rs in sorted(members.items(), key=lambda kv: (-len(kv[1]), kv[0]))]

    inf_rows = [r for r in rows if "infectious" in r["themes"]]
    themes["infectious"]["subgroups"] = subgroups(inf_rows, lambda r: (r["gbd"] & GBD_INFECTIOUS) or ({REVIEW_GROUP} if r["added"] else set()))
    mh_rows = [r for r in rows if "mental" in r["themes"]]
    themes["mental"]["subgroups"] = subgroups(mh_rows, lambda r: (r["mental_conditions"] if r["mental_broad"] else set()) or ({REVIEW_GROUP} if r["added"] else set()), set(MENTAL_GROUPS))
    climate = [r for r in rows if "climate" in r["themes"]]
    themes["climate"]["reviewed"] = meta.get("climate_reviewed", 0)
    themes["climate"]["keyword_included"] = sum(r["climate_keyword"] is not None for r in rows)
    themes["climate"]["subareas"] = [
        {"label": label, "n": n, "wellcome": sum(r["wellcome"] for r in climate if r["climate_subarea"] == label)}
        for label, n in Counter(r["climate_subarea"] for r in climate).most_common()]
    wellcome = [r for r in rows if r["wellcome"]]
    focus = [r for r in rows if MENTAL_FOCUS.search(r["title"])]
    labels = {key: label for key, (label, _, _) in PRIORITIES.items()}

    def overlaps(subset):
        pairs = Counter(" + ".join(labels[k] for k in sorted(r["themes"], key=list(PRIORITIES).index))
                        for r in subset if len(r["themes"]) > 1)
        return {"n": sum(pairs.values()), "combinations": dict(pairs.most_common())}

    def mix(subset):
        """Unique publications in any theme, split into single-theme counts and those in more than one."""
        return {"n": len(subset), "only": {k: sum(r["themes"] == {k} for r in subset) for k in PRIORITIES},
                "multi": sum(len(r["themes"]) > 1 for r in subset)}

    in_any = [r for r in rows if r["themes"]]
    groups = {key: [] for key, *_ in OUTSIDE_GROUPS + [OUTSIDE_OTHER]}
    for r in wellcome:
        if not r["themes"]:
            key = next((k for k, _, pattern, _ in OUTSIDE_GROUPS if pattern.search(r["title"])), OUTSIDE_OTHER[0])
            groups[key].append(r)
    outside_groups = []
    for key, label, *rest in OUTSIDE_GROUPS + [OUTSIDE_OTHER]:
        note = rest[-1]
        studies = sorted(groups[key], key=lambda r: (r["year"], r["title"]))
        outside_groups.append({"key": key, "label": label, "note": note, "n": len(studies),
                               "studies": [{"title": r["title"], "year": r["year"], "url": r["url"], "gbd": r["gbd_label"],
                                           "review": PRIORITIES[r["review"]][0] if r["review"] else None, "reason": r["review_reason"]} for r in studies]})
    return {"meta": {"years": meta["years"], "data_built": meta["built"], "master_sha256": source_hash,
                      "unit": "Unique eligible studies reporting each funder; no grant amounts or causal attribution.",
                      "theme_overlap": True, "sources_accessed": "2026-10-12",
                      "gbd_share": f"team GBD 2023 coding, share v2.1 (received {GBD_SHARE_RECEIVED})",
                      "analysis_built": f"{datetime.date.today():%d %B %Y}".lstrip("0")},
            "global": stats(rows), "wellcome": stats(wellcome), "themes": themes,
            "themes_union": {"all": mix(in_any), "funded": mix([r for r in in_any if r["named_funders"]]),
                             "wellcome": mix([r for r in in_any if r["wellcome"]])},
            "mental_focus_title_screen": stats(focus),
            "wellcome_outside_themes": sum(not r["themes"] for r in wellcome),
            "wellcome_outside_groups": sorted((g for g in outside_groups if g["n"]), key=lambda g: (g["key"] == "other", g["label"].casefold())),
            "wellcome_theme_overlap": overlaps(wellcome), "all_theme_overlap": overlaps(rows),
            "disease_tagged": sum(bool(r["gbd"]) for r in rows),
            "donors": donor_counts(rows), "parent_donors": parent_donor_counts(rows),
            "wellcome_by_year": [{"year": y, "n": sum(int(r["year"]) == y for r in wellcome)} for y in range(meta["years"][0], meta["years"][1] + 1)]}


def squarify(sizes, x, y, dx, dy):
    """Squarified treemap layout (Bruls et al.); sizes sorted descending and summing to dx * dy."""
    def worst(row, side):
        total = sum(row)
        return max(max(side * side * r / (total * total), total * total / (side * side * r)) for r in row)
    rects, sizes = [], list(sizes)
    while sizes:
        side = min(dx, dy)
        row = [sizes.pop(0)]
        while sizes and worst(row + [sizes[0]], side) <= worst(row, side):
            row.append(sizes.pop(0))
        total = sum(row)
        if dx >= dy:  # Fill a column down the left edge.
            width, top = total / dy, y
            for r in row:
                rects.append((x, top, width, r / width))
                top += r / width
            x, dx = x + width, dx - width
        else:  # Fill a row along the top edge.
            height, left = total / dx, x
            for r in row:
                rects.append((left, y, r / height, height))
                left += r / height
            y, dy = y + height, dy - height
    return rects


TREEMAP_COLORS = ["#6D91BE", "#62A89B", "#D98F7A", "#D6B264", "#9B87B8", "#8FB3C9", "#B9A58C", "#A7BF8E",
                  "#C99BB0", "#7FA7A0", "#D4A373", "#9AA5C4", "#B8B08A", "#A0B8B0", "#C4A7A0"]


def plot_treemap(analysis, staging, plt, background):
    """Top parent funders as a treemap; NIHR and US NIH absorb their programmes and institutes."""
    import textwrap as tw
    from matplotlib.patches import Rectangle
    donors = analysis["parent_donors"][:TREEMAP_N]
    width, height = 100.0, 58.0
    total = sum(d["n"] for d in donors)
    rects = squarify([d["n"] * width * height / total for d in donors], 0, 0, width, height)
    fig = plt.figure(figsize=(14, 9.6), facecolor=background)
    ax = fig.add_axes([.025, .13, .95, .69])
    ax.set_xlim(0, width)
    ax.set_ylim(height, 0)
    ax.axis("off")
    points_per_unit = .95 * 14 * 72 / width
    for d, (x, y, w, h), color in zip(donors, rects, TREEMAP_COLORS):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor=background, linewidth=3))
        name = {"NIHR": "NIHR", "US NIH": "US NIH"}.get(d["funder"], d["funder"])
        detail = (f"incl. HTA Programme: {d['hta']:,}" if d["funder"] == "NIHR" else
                  "incl. institutes (e.g. NCI, NIAID, NIDA)" if d["funder"] == "US NIH" else "")
        size = max(8, min(24, (w * h) ** .5 * .95))
        chars = max(8, int((w - 2.4) * points_per_unit / (size * .68)))
        label = tw.fill(name, chars)
        pad = min(1.2, w * .06)
        ax.text(x + pad, y + pad * .9, label, ha="left", va="top", fontsize=size, fontweight="bold", color="#10243e", linespacing=1.05)
        if detail and h > 8:
            lines = label.count("\n") + 1
            ax.text(x + pad, y + pad * .9 + lines * size * 1.25 / points_per_unit, tw.fill(detail, int(chars * 1.6)),
                    ha="left", va="top", fontsize=max(8, size * .5), color="#10243e")
        ax.text(x + pad, y + h - pad * .7, f"{d['n']:,}", ha="left", va="bottom", fontsize=min(34, size * 1.45),
                fontweight="bold", color="#10243e")
    top = donors[0]
    fig.text(.025, .95, "Top funders by organisation: who funds the most studies?", fontsize=22, fontweight="bold", color="#10243e")
    fig.text(.025, .905, f"{top['funder']} is named in {top['n']:,} studies, more than any other funder. Bigger box = more studies.",
             fontsize=13.5, color="#33475f")
    fig.text(.025, .865, "Programmes and institutes are counted under the organisation they belong to, "
             "such as NIHR's HTA Programme or the NIH's National Cancer Institute.", fontsize=11.5, color="#5a564d")
    notes = ("NIHR includes its programmes (HTA, Public Health Research, HS&DR, Programme Grants for Applied Research, EME, Research for Patient Benefit),\n"
             "Biomedical Research Centres, ARCs/CLAHRCs and fellowships. US NIH includes its institutes and centres (e.g. NCI, NIAID, NIDA, NHLBI, NIMH, NCATS).\n"
             "Same-named bodies in other countries stay separate. Each study counts once per funder. Counts describe recorded acknowledgements, not funding amounts.")
    fig.text(.025, .03, notes, fontsize=10, color="#5a564d", linespacing=1.6)
    fig.savefig(staging / "fig_funder_treemap.svg", facecolor=background)
    tidy_svg(staging / "fig_funder_treemap.svg")
    fig.savefig(staging / "fig_funder_treemap.png", dpi=110, facecolor=background)
    plt.close(fig)


def plots(analysis, staging):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator
    background = BACKGROUND
    donors = analysis["donors"][:15]
    fig, ax = plt.subplots(figsize=(14, 9), facecolor=background)
    ax.set_facecolor(background)
    left = [0] * len(donors)
    for i, (label, color) in enumerate(zip(INCOMES, COLORS)):
        values = [d["income_counts"][i] for d in donors]
        bars = ax.barh(range(len(donors)), values, left=left, color=color, height=.7, label=label)
        shade_bars(ax, bars, color)
        left = [a + b for a, b in zip(left, values)]
    ax.set_yticks(range(len(donors)), [textwrap.fill(d["funder"], 38) for d in donors], fontsize=10)
    for y, d in enumerate(donors):
        ax.text(d["n"] + 8, y, f"{d['n']:,}", va="center", fontsize=10)
    ax.invert_yaxis()
    ax.set_xlim(0, max(d["n"] for d in donors) * 1.15)
    ax.set_xlabel("Studies reporting the funder (a study may report several)", fontsize=11, labelpad=12)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="x", alpha=.16)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis="y", length=0)
    # Legend sits directly under the subtitle, aligned with the title.
    fig.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(.019, .885), ncol=3, frameon=False, fontsize=10)
    fig.subplots_adjust(left=.31, right=.96, top=.83, bottom=.2)
    fig.text(.025, .95, "Top funders: who funds economic evidence, and where?", fontsize=22, fontweight="bold", color="#10243e")
    fig.text(.025, .905, "Top 15 recorded funders, ranked by unique eligible studies", fontsize=14, color="#33475f")
    n = analysis["global"]["n"]
    known = analysis["global"]["named_funder"]
    notes = (f"Base: {n:,} eligible studies, including reviews; {known:,} ({100 * known / n:.1f}%) have a funder identified in Crossref metadata. "
             "Counts describe recorded acknowledgements, not funding amounts.\n"
             "Blue and coral: single-country studies with known publication-year income. Grey: other geographic scope or unavailable income.\n"
             "Names are lightly normalised and counted once per study; funding coverage is incomplete.\n"
             f"Publication years {analysis['meta']['years'][0]}–{analysis['meta']['years'][1]} (final year partial).")
    fig.text(.025, .04, notes, fontsize=10, color="#5a564d", linespacing=1.6)
    fig.savefig(staging / "fig_funder_funders.svg", facecolor=background)
    tidy_svg(staging / "fig_funder_funders.svg")
    fig.savefig(staging / "fig_funder_funders.png", dpi=110, facecolor=background)
    plt.close(fig)
    plot_treemap(analysis, staging, plt, background)

    fig, ax = plt.subplots(figsize=(13, 6.6), facecolor=background)
    ax.set_facecolor(background)
    themes = list(analysis["themes"].values())
    total = analysis["wellcome"]["n"]
    outside = analysis["wellcome_outside_themes"]
    # The muted final bar accounts for the rest of the Wellcome cohort.
    values = [t["wellcome"] for t in themes] + [outside]
    labels = ["Infectious Diseases", "Mental Health", "Climate & Health", "Outside these three themes"]
    untagged = next((g["n"] for g in analysis["wellcome_outside_groups"] if g["key"] == "infectious"), 0)
    notes = [f"{pct(t['wellcome'], t['n'])} of {t['n']:,} theme studies · {wellcome_rank(t['donors'])}" for t in themes] + [
        f"Includes {untagged} studies on vaccines, hepatitis C or antibiotic use coded to other GBD conditions" if untagged else "No theme tag and not on the reviewed climate list"]
    # Explain the small Climate & Health count where readers see it.
    climate = analysis["themes"]["climate"]
    notes[2] += (f"\nSmall because few studies in the map address climate: "
                 f"{climate['n']:,} of {analysis['global']['n']:,} studies ({pct(climate['n'], analysis['global']['n'])})")
    colors = list(THEME_COLORS.values()) + ["#CDC6DA"]
    bars = ax.barh(range(4), values, color=colors, height=.58)
    for bar, color in zip(bars, colors):
        shade_bars(ax, [bar], color)
    ax.set_yticks(range(4), labels, fontsize=13, color="#10243e")
    ax.get_yticklabels()[-1].set_color("#5a564d")
    ax.invert_yaxis()
    step = max(1, max(values)) * .015
    for y, (value, note) in enumerate(zip(values, notes)):
        ax.text(value + step, y - .1, f"{value} {'study' if value == 1 else 'studies'}", va="center", fontsize=13,
                fontweight="bold", color="#10243e" if y < 3 else "#5a564d")
        ax.text(value + step, y + .1, note, va="top", fontsize=10.5, color="#5a564d", linespacing=1.5)
    ax.set_xlim(0, max(1, max(values)) * 1.75)
    ax.set_xticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis="y", length=0, pad=10)
    ax.axhline(2.65, color="#ded9ce", linewidth=1)  # below the two-line Climate & Health note
    fig.subplots_adjust(left=.23, right=.97, top=.76, bottom=.24)
    fig.text(.025, .93, "Wellcome-funded studies: which priority themes do they cover?", fontsize=22, fontweight="bold", color="#10243e")
    fig.text(.025, .85, f"{total:,} eligible studies report Wellcome Trust as a funder; {total - outside} fall in at least one priority theme",
             fontsize=15, color="#705a84")
    fig.text(.025, .035, f"{overlap_text(analysis['wellcome_theme_overlap'], 'Wellcome-funded')}\n"
             "Infectious Diseases and Mental Health use GBD 2023 disease codes, so studies without a matching code fall outside. Climate & Health is a reviewed title-and-abstract screen.\n"
             "Rank compares studies reporting each funder within the theme. A funder is identified (Crossref metadata) for about a quarter of studies, so counts are a lower bound,\n"
             "not grant value, exclusive support or Wellcome programme membership.", fontsize=10, color="#5a564d", linespacing=1.6)
    fig.savefig(staging / "fig_wellcome_priorities.svg", facecolor=background)
    tidy_svg(staging / "fig_wellcome_priorities.svg")
    fig.savefig(staging / "fig_wellcome_priorities.png", dpi=110, facecolor=background)
    plt.close(fig)


def escape(value):
    return html.escape(str(value), quote=True)


def pct(n, total):
    return f"{100 * n / total:.1f}%" if total else "Not estimable"


def overlap_text(overlap, who):
    """One sentence on how many studies sit in more than one theme, and which ones."""
    n = overlap["n"]
    if not n:
        return f"No {who} publication falls in more than one theme."
    items = list(overlap["combinations"].items())
    combos = ("all in " + items[0][0].replace(" + ", " and ") if len(items) == 1 else
              "; ".join(f"{count:,} in {combo.replace(' + ', ' and ')}" for combo, count in items))
    return f"{n:,} {who} {'publication falls' if n == 1 else 'publications fall'} in more than one theme ({combos})."


def ordinal(n):
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def ranks(donors):
    """Competition ranks: tied counts share a rank, so ties are never broken alphabetically."""
    return [1 + sum(other["n"] > d["n"] for other in donors) for d in donors]


def wellcome_rank(donors):
    w = next((d for d in donors if d["funder"] == "Wellcome Trust"), None)
    if not w:
        return "not named in this theme"
    rank = 1 + sum(d["n"] > w["n"] for d in donors)
    tied = sum(d["n"] == w["n"] for d in donors) > 1
    return f"{'joint ' if tied else ''}{ordinal(rank)} of {len(donors):,} identified funders"


def rounded_shares(counts, total, decimals=0):
    """Percentages rounded so they sum to exactly 100 (largest-remainder method)."""
    scale = 10 ** decimals
    exact = [100 * scale * c / total for c in counts]
    floors = [int(x) for x in exact]
    by_remainder = sorted(range(len(exact)), key=lambda i: exact[i] - floors[i], reverse=True)
    for i in by_remainder[:100 * scale - sum(floors)]:
        floors[i] += 1
    return [f / scale for f in floors]


# Purple-led palette, checked for colour-vision separation (OKLab, Machado 2009) on white.
THEME_COLORS = {"infectious": "#5B3F8F", "mental": "#E59AB2", "climate": "#23766E"}
THEME_INK = {"infectious": "#ffffff", "mental": "#3a1426", "climate": "#ffffff"}
MULTI_FILL = "repeating-linear-gradient(45deg,#cdbfe3 0 4px,#efe9f7 4px 8px)"
SETTING_COLORS = ["#4B3A8C", "#E39A4E", "#CDC6DA"]  # high income, low & middle income, other scope or unknown
SETTING_INK = ["#ffffff", "#2b1d05", "#2d2840"]
SETTING_LABELS = ["High-income setting", "Low- & middle-income setting", "Multi-country, regional or income unavailable"]
# Last search date, so the final publication year is partial.
SEARCH_END = "3 August 2026"
SEARCH_END_SHORT = "3 Aug 2026"
SIGNPOST = {"infectious": "any of 6 GBD 2023 infectious cause groups (HIV/AIDS and STIs, respiratory infections and TB, enteric infections, "
                          "malaria and neglected tropical diseases, other infectious diseases, infections not further specified)"
                          ". GBD codes studies such as HPV vaccination under the disease they prevent (cervical cancer), so they are not in this theme.",
            "mental": "all mental health: GBD 2023 mental disorders or substance use disorders. Wellcome’s stated focus within it, anxiety, depression and psychosis, is shown as a subset",
            "climate": "keyword screen of titles and abstracts (GBD has no climate category); every candidate checked by hand"}
INFO_ICON = ('<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><circle cx="8" cy="8" r="7" fill="none" stroke="currentColor" stroke-width="1.5"/>'
             '<rect x="7.25" y="7" width="1.5" height="4.5" rx=".75" fill="currentColor"/><circle cx="8" cy="4.8" r=".95" fill="currentColor"/></svg>')
BLURB = ("Economic evidence by Wellcome's three priority themes: Infectious Diseases, Mental Health and Climate & Health. "
         "It separates all evidence in each theme from publications that report Wellcome Trust funding, ranks the funders reported "
         "within each theme, and sets out how each theme was defined.")


def stacked_bar(counts, total):
    """Inline 100% bar split by setting, with readable labels on wide segments."""
    if not total:
        return '<div class="stack empty">No publications</div>'
    parts = []
    whole, tenths = rounded_shares(counts, total), rounded_shares(counts, total, 1)
    for count, color, ink, label, label_pct, title_pct in zip(counts, SETTING_COLORS, SETTING_INK, SETTING_LABELS, whole, tenths):
        share = 100 * count / total
        text = f"{label_pct:.0f}%" if share >= 9 else ""
        parts.append(f'<span style="width:{share:.4f}%;background:{color};color:{ink}" title="{escape(label)}: {count:,} ({title_pct:.1f}%)">{text}</span>')
    return '<div class="stack">' + "".join(parts) + "</div>"


STYLE = '''
:root{--ink:#1d1a2e;--muted:#5d5870;--soft:#8a849c;--line:#e8e3ef;--paper:#fbfaf8;--card:#ffffff;
--violet:#5B3F8F;--violet-2:#8A6FBF;--lav:#efe9f7;--lav-2:#f7f4fb;--rose:#E59AB2;--teal:#23766E;--amber:#E39A4E;--focus:#1f5fa8}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.6 Inter,system-ui,sans-serif}
main{padding:24px 28px 40px;max-width:1120px}
.embedded main{padding-top:4px}
.embedded .page-head{display:none}
h1,h2{font-family:Newsreader,Georgia,serif;font-weight:600;letter-spacing:-.01em;color:var(--ink)}
h1{font-size:clamp(28px,4vw,40px);line-height:1.1;margin:8px 0 10px}
h2{font-size:26px;line-height:1.2;margin:0 0 6px}
h3{font-size:16px;margin:0 0 4px}
a{color:var(--violet)}
.lede{color:var(--muted);margin:0 0 8px;max-width:820px}
.hint{color:var(--muted);font-size:13.5px;margin:2px 0 12px}
.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.block{margin:40px 0 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px 24px}
button:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid var(--focus);outline-offset:3px}
/* Hero: one number and one bar instead of four separate counts */
.hero{display:grid;grid-template-columns:minmax(190px,auto) 1fr;gap:28px;align-items:center;
background:linear-gradient(135deg,#f3eefa 0%,#ffffff 70%);border:1px solid #e2d9f0;border-radius:16px;padding:24px 28px;margin-top:10px}
.hero-num strong{display:block;font:600 64px/1 Newsreader,Georgia,serif;color:var(--violet)}
.hero-num>span{display:block;color:var(--muted);font-size:14px;margin-top:6px;max-width:220px}
.split{display:flex;height:44px;border-radius:10px;overflow:hidden;background:var(--lav)}
.split>*{display:flex;align-items:center;padding:0 14px;font-weight:600;font-size:14px;white-space:nowrap;overflow:hidden;border:0}
.split .in{background:linear-gradient(90deg,var(--violet),var(--violet-2));color:#fff}
.split .out{background:#ddd6e8;color:#3b3550;cursor:pointer;font:600 14px Inter,system-ui,sans-serif;border-left:2px solid #fff}
.split .out:hover{background:#d2c9e1}
.split-key{display:flex;flex-wrap:wrap;gap:6px 22px;margin:10px 0 0;font-size:13.5px;color:var(--muted)}
.split-key i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:7px;vertical-align:-1px}
.split-key button{all:unset;cursor:pointer;color:var(--violet);font-weight:600}
.split-key button:hover{text-decoration:underline}
.hero .hint{margin:10px 0 0}
/* Small hoverable mark for the partial final year */
.pmark{position:relative;display:inline-flex;align-items:center;justify-content:center;width:15px;height:15px;margin-left:2px;border-radius:50%;background:#fbf5e6;border:1px solid #dcc48f;color:#6f5420;font-size:11px;font-weight:700;line-height:1;cursor:help;vertical-align:2px}
/* Outside-themes drawer, closed by default */
/* Outside-themes pop-up: opened only from the hero card */
dialog.pop{position:fixed;inset:auto 0 auto 0;margin:0 auto;width:min(760px,calc(100% - 32px));max-height:560px;overflow:auto;border:1px solid #ddd3ec;border-radius:16px;padding:0;box-shadow:0 18px 50px rgba(40,25,80,.25);color:var(--ink);background:#fff}
dialog.pop::backdrop{background:rgba(29,26,46,.35)}
.pop-head{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;padding:18px 22px 6px;position:sticky;top:0;background:#fff;z-index:1}
.pop-head h2{font-size:22px;margin:0}
.pop-close{all:unset;cursor:pointer;font-size:22px;line-height:1;color:var(--muted);padding:2px 6px;border-radius:6px}
.pop-close:hover{background:var(--lav)}
.pop-body{padding:0 22px 18px}
.sens{display:block;margin-top:8px;font-size:13px;color:var(--muted)}
.viewbar{display:flex;align-items:center;flex-wrap:wrap;gap:8px 10px;margin:12px 0 14px}
.vb-lab{font-size:13px;font-weight:600;color:var(--muted)}
.rvm{display:inline-block;margin-left:3px;color:#8a5a12;font-size:12px;line-height:1;cursor:help;vertical-align:1px}
.rvm:focus-visible{outline:2px solid var(--focus);outline-offset:2px;border-radius:2px}
.rvm-tag{color:#8a5a12;font-size:12px}
.tcard .t-add{font-size:12.5px;color:var(--muted)}
.focus-tag{display:inline-block;margin-left:6px;background:var(--lav);color:#4a3577;border-radius:999px;padding:1px 8px;font-size:11px;font-weight:700;vertical-align:1px}
.subareas .num small.wn{display:block;font-size:11px;font-weight:500;color:var(--muted)}
.subareas .group summary{grid-template-columns:minmax(220px,40%) 1fr 92px}
.rule-note{margin:12px 0 0;font-size:13.5px;color:var(--ink);border-left:3px solid var(--c);padding:2px 0 2px 14px}
.pop-note{margin:6px 0 10px;background:var(--lav-2);border-left:3px solid var(--violet-2);border-radius:6px;padding:8px 12px;font-size:13px}
.pop-lead{margin:0 0 6px;font-size:14px}
.qmark[data-open-outside]{cursor:pointer}
.groups{border-top:1px solid var(--line)}
.group{border-bottom:1px solid var(--line)}
.group:last-child{border-bottom:0}
.group summary{display:grid;grid-template-columns:minmax(220px,38%) 1fr 44px;gap:16px;align-items:center;padding:11px 0;font-weight:500;list-style:none;cursor:pointer}
.group summary::-webkit-details-marker{display:none}
.group summary .g-label::before{content:"\\25B8";display:inline-block;width:16px;color:var(--soft);transition:transform .15s}
.group[open] summary .g-label::before{transform:rotate(90deg)}
.group ol{margin:4px 0 14px;padding-left:40px;font-size:13.5px}
.group .hint{margin:0 0 6px 16px}
.meter{position:relative;height:8px;background:var(--lav);border-radius:4px;min-width:100px}
.meter i{position:absolute;inset:0 auto 0 0;background:var(--violet-2);border-radius:4px}
/* Combined total across the three themes */
.total{display:grid;grid-template-columns:minmax(220px,290px) 1fr;gap:26px;align-items:center;margin-top:14px}
.tot-nums strong{display:block;font:600 42px/1 Newsreader,Georgia,serif;color:var(--ink)}
.tot-nums span{display:block;font-size:13.5px;color:var(--muted);margin-top:4px}
.tot-nums div+div{margin-top:16px;padding-top:14px;border-top:1px solid var(--line)}
.tot-nums .w strong{color:var(--violet)}
.tot-nums .fbar{display:block;height:7px;border-radius:4px;margin-top:8px;min-width:4px}
.wfoot{grid-column:1/-1;display:grid;grid-template-columns:minmax(220px,290px) 1fr;gap:26px;align-items:center;border-top:1px solid var(--line);padding-top:18px;margin-top:4px}
.wf-num strong{display:block;font:600 42px/1 Newsreader,Georgia,serif;color:var(--violet)}
.wf-num>span{display:block;font-size:13.5px;color:var(--muted);margin-top:4px}
.qmark{position:relative;display:inline-flex;align-items:center;justify-content:center;width:15px;height:15px;border-radius:50%;background:var(--lav);border:1px solid #d8cdea;color:#5b4691;font:700 10px/1 Inter,system-ui,sans-serif;cursor:help;vertical-align:1px;margin-left:2px}
.step{padding:12px 0}.step+.step{border-top:1px solid var(--line)}
.step strong{display:block;font:600 40px/1 Newsreader,Georgia,serif;color:var(--ink)}
.step.w strong{color:var(--violet)}
.s-lab{display:block;font-size:14px;font-weight:600;color:var(--ink);margin-top:4px}
.s-note{display:block;font-size:12.5px;color:var(--muted)}
.wfoot .split{height:40px}.wfoot .step{padding:0}
.sp-title{font-weight:700;margin-right:6px}
.signpost{display:flex;flex-wrap:wrap;align-items:center;gap:8px 18px}
.sp-item{display:inline-flex;align-items:center;gap:6px}.sp-item i{width:9px;height:9px;border-radius:50%}
.sp-item .src{font-size:12px}
.t-foot{display:flex;justify-content:space-between;align-items:center;margin-top:auto;border-top:1px dashed var(--line);padding-top:8px}
.vs small{color:var(--soft);font-size:11px}
/* Flow tiles: three steps side by side, joined by arrows */
.card.total{grid-template-columns:1fr;gap:20px}
.tot-nums{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.tot-nums .step{margin:0;border:0;padding:16px 18px;border-radius:12px;position:relative}
.tot-nums .step:nth-child(1){background:#f7f4fb}.tot-nums .step:nth-child(2){background:#efe8f8}.tot-nums .step:nth-child(3){background:#e4daf4}
.tot-nums .step:not(:last-child)::after{content:'\\203A';position:absolute;right:-16px;top:50%;transform:translateY(-50%);width:22px;height:22px;border-radius:50%;background:#fff;border:1px solid #d8cdea;color:var(--violet);font:700 16px/20px Inter,system-ui,sans-serif;text-align:center;z-index:2}
.tot-nums .qmark{display:inline-flex}
.tot-nums .fbar{background:#fff}
.tot-nums .step strong{font-size:44px}
.tot-nums .step-note{font-size:12px;color:var(--soft)}
.mixrow{display:grid;grid-template-columns:170px 1fr 64px;gap:12px;align-items:center;margin-bottom:12px;font-size:13.5px}
.mix{display:flex;height:30px;border-radius:8px;overflow:hidden;background:var(--lav)}
.mix span{display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:600;min-width:4px;border-right:2px solid #fff;white-space:nowrap;overflow:hidden}
.mix span:last-child{border-right:0}
.tot-nums .step{display:flex;flex-direction:column}
.tot-nums .mini-lab{margin-top:auto;padding-top:14px;font-size:10.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--soft)}
.mix.mini{height:22px;border-radius:6px;margin-top:5px;background:#fff}
.mix.mini span{display:flex;margin-top:0;min-width:4px;border-right:2px solid #fff;font-size:11px;font-weight:700}
.total .tile-key{margin:2px 0 0;padding:0 18px;align-items:center;gap:8px 18px}
.tile-key>span:not(.qmark){display:inline-flex;align-items:center;gap:6px}
.tile-key i{margin-right:0;flex-shrink:0}
.qtip-link{all:unset;display:block;margin-top:7px;color:#e6dcff;font-weight:700;cursor:pointer;text-decoration:underline}
.qtip.rich{max-width:400px;padding:10px 13px}
.qtip a{color:#e6dcff}
.rt-h{display:block;margin-bottom:4px;font-size:12.5px}
.rt{list-style:none;margin:0 0 6px;padding:0}.rt li{position:relative;padding-left:15px;margin:4px 0}
.rt li i{position:absolute;left:0;top:5px;width:8px;height:8px;border-radius:50%}
.rt-note{display:block;color:#cfc7e2}
.qtip{position:fixed;z-index:50;max-width:300px;background:#2d2840;color:#fff;font:500 12px/1.45 Inter,system-ui,sans-serif;padding:7px 10px;border-radius:8px;box-shadow:0 6px 18px rgba(30,20,60,.25)}
.fund .mixrow{grid-template-columns:200px 1fr 70px;gap:10px 14px}
/* Theme cards */
.theme-cards{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:14px}
.tcard{all:unset;box-sizing:border-box;cursor:pointer;display:flex;flex-direction:column;gap:10px;background:var(--card);border:1px solid var(--line);
border-top:5px solid var(--c);border-radius:14px;padding:18px 20px;transition:box-shadow .15s,transform .15s}
.tcard:hover{box-shadow:0 6px 20px rgba(60,40,100,.10);transform:translateY(-1px)}
.tcard[aria-pressed=true]{box-shadow:0 0 0 2px var(--c) inset,0 6px 20px rgba(60,40,100,.10)}
.tcard .t-name{font:600 20px/1.2 Newsreader,Georgia,serif;color:var(--ink)}
.tcard .t-big{font:600 34px/1 Newsreader,Georgia,serif;color:var(--ink)}
.tcard .t-big small{font:500 13px Inter,system-ui,sans-serif;color:var(--muted);margin-left:6px}
.tcard .t-w{font-size:14px;color:var(--ink)}
.tcard .t-w strong{color:var(--violet);font-size:16px}
.tcard .t-note{display:block;font-size:12px;color:var(--soft);margin-top:2px}
.cov{display:flex;flex-direction:column;gap:5px;font-size:12.5px;color:var(--muted)}
.cov-bar{display:block;height:8px;border-radius:4px;background:#ece8f2;overflow:hidden}
.cov-bar i{display:block;height:100%;border-radius:4px}
.chip{display:inline-block;align-self:flex-start;background:var(--lav);color:#4a3577;border-radius:999px;padding:3px 10px;font-size:12px;font-weight:600}
.vs{display:grid;grid-template-columns:auto 1fr auto;gap:4px 10px;align-items:center;font-size:12.5px;color:var(--muted)}
.vs .b{height:8px;border-radius:4px;background:var(--lav)}
.vs .b i{display:block;height:100%;border-radius:4px}
.first{margin-top:8px}
.signpost{margin:12px 0 0;background:var(--lav-2);border:1px solid #e2d9f0;border-radius:12px;padding:12px 18px;font-size:13.5px}
.signpost ul{list-style:none;margin:6px 0 6px;padding:0}.signpost li{margin:3px 0;padding-left:18px;position:relative}
.signpost li i{position:absolute;left:0;top:7px;width:9px;height:9px;border-radius:50%}
.linkbtn{all:unset;cursor:pointer;color:var(--violet);font-weight:600;font-size:13px}.linkbtn:hover{text-decoration:underline}
.cards-h{margin:30px 0 2px;font:600 21px/1.2 Newsreader,Georgia,serif}
.tcard .how{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;font-weight:600;color:var(--violet)}.tcard .how:hover span{text-decoration:underline}
.t-focus{font-size:12.5px;color:var(--muted);margin-top:-4px}.focusline{margin:12px 0 0;font-size:13.5px}
aside.focus{border-left:4px solid var(--c)}
.rankline{font-size:12.5px;font-weight:600;color:#4a3577}
.match{margin:14px 0 0;background:#fff;border:1px solid var(--line);border-left:4px solid var(--c);border-radius:10px;padding:14px 18px;font-size:13.5px;color:var(--ink)}
.match small{display:block;color:var(--muted);margin-top:8px;font-size:12.5px}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 0}
.gbd{background:var(--lav-2);border:1px solid #e2d9f0;border-radius:999px;padding:3px 10px;font-size:12.5px;color:#3b2b63}
.kw{margin:8px 0 0;padding-left:18px}.kw li{margin-bottom:4px}
.verified{margin:10px 0 0;background:#eef7f5;border:1px solid #bfe0da;color:#16544e;border-radius:8px;padding:8px 12px;font-size:13px}
.tcard .go{font-size:13px;font-weight:600;color:var(--violet);margin-top:auto}
/* Theme detail */
nav.tabs{display:flex;gap:8px;flex-wrap:wrap;margin:22px 0 0;position:sticky;top:0;background:var(--paper);padding:12px 0;z-index:1;border-bottom:1px solid var(--line)}
nav.tabs button{background:#fff;color:var(--ink);border:1px solid var(--line);border-radius:999px;padding:8px 16px 8px 12px;font:600 14px Inter,system-ui,sans-serif;cursor:pointer;display:inline-flex;align-items:center;gap:8px}
nav.tabs button i{width:10px;height:10px;border-radius:50%;background:var(--c)}
nav.tabs button[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:#fff}
.theme{padding-top:22px}
.theme-head{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.theme-head .dot{width:14px;height:14px;border-radius:50%;background:var(--c)}
.theme-head h2{margin:0}
details.def{margin:8px 0 0}
details.def summary{cursor:pointer;color:var(--violet);font-weight:600;font-size:13.5px}
details.def p{border-left:3px solid var(--c);padding:2px 0 2px 14px;color:var(--muted);font-size:14px;margin:8px 0 0}
.strip{display:grid;grid-template-columns:1fr 2fr;margin:18px 0 0;background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}
.strip>div{padding:16px 20px}
.strip>div+div{border-left:1px solid var(--line)}
.strip strong{display:block;font:600 30px/1.1 Newsreader,Georgia,serif}
.strip span{display:block;font-size:13px;color:var(--muted);margin-top:4px}
.strip .w{background:var(--lav-2)}
.strip .w strong{color:var(--violet)}
.legend{display:flex;gap:18px;flex-wrap:wrap;font-size:12.5px;color:var(--muted);margin:6px 0 14px}
.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.fund{margin-top:16px}
.compare{display:grid;grid-template-columns:200px 1fr 70px;gap:10px 14px;align-items:center;font-size:13.5px}
.stack{display:flex;height:26px;border-radius:6px;overflow:hidden;background:var(--lav);min-width:200px}
.stack span{display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:600}
.stack.empty{color:var(--muted);font-size:12.5px;align-items:center;padding-left:8px}
.sub{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--soft);margin:22px 0 8px;border-top:1px solid var(--line);padding-top:16px}
.donors{display:grid;grid-template-columns:30px minmax(150px,240px) 1fr 56px;gap:7px 14px;align-items:center;font-size:13.5px}
.donors .rank{color:var(--soft);text-align:right;font-variant-numeric:tabular-nums}
.donors .bar{display:flex;height:16px;border-radius:4px;overflow:hidden}
.donors .bar span{display:block;height:100%}
.donors .wl{font-weight:700;color:var(--violet)}
.donors .hl{background:var(--lav-2);margin:0 -10px;padding:4px 10px;border-radius:8px;display:contents}
.donors .gap{grid-column:1/-1;text-align:center;color:var(--soft);font-size:12px;line-height:1}
.wrow{background:var(--lav-2);border-radius:6px}
aside{background:var(--lav-2);border:1px solid #e6def2;padding:14px 16px;border-radius:10px;font-size:14px;margin:18px 0 0}
.subareas{margin-top:18px}
/* Publication-year trend */
.trend-head{display:flex;justify-content:space-between;align-items:flex-end;gap:12px;flex-wrap:wrap}
.toggle{display:inline-flex;border:1px solid var(--line);border-radius:999px;overflow:hidden;background:#fff}
.toggle button{all:unset;cursor:pointer;padding:6px 14px;font-size:13px;font-weight:600;color:var(--muted)}
.toggle button[aria-pressed=true]{background:var(--violet);color:#fff}
#trend{position:relative;margin-top:10px}
#trend .chart-q{position:absolute;margin:0}
#trend svg{display:block;width:100%;height:auto;overflow:visible}
#trend .tip{position:absolute;pointer-events:none;background:#fff;border:1px solid var(--line);border-radius:8px;padding:6px 10px;font-size:12.5px;box-shadow:0 4px 14px rgba(40,30,70,.12);white-space:nowrap;transform:translate(-50%,-115%)}
.trend-note{font-size:12.5px;color:var(--muted);margin:6px 0 0}
details.method{border:1px solid var(--line);background:var(--card);padding:14px 18px;border-radius:12px;margin:36px 0 0;font-size:13.5px;color:var(--muted)}
details.method summary{cursor:pointer;font-weight:600;color:var(--ink)}
li{margin-bottom:8px}
small{color:var(--muted)}
.png-status{font-size:13px;color:var(--muted)}
.download{display:flex;gap:18px;flex-wrap:wrap;margin:18px 0 8px;font-size:14px}
[hidden]{display:none!important}
@media(max-width:820px){main{padding:16px}.hero{grid-template-columns:1fr;gap:14px;padding:18px}.theme-cards{grid-template-columns:1fr}
.strip{grid-template-columns:1fr}.strip>div+div{border-left:0;border-top:1px solid var(--line)}
.total{grid-template-columns:1fr;gap:16px}.tot-nums{grid-template-columns:1fr}.tot-nums .step:not(:last-child)::after{content:'\\2193';right:50%;top:auto;bottom:-16px;transform:translateX(50%)}.mixrow,.fund .mixrow{grid-template-columns:1fr 56px}.wfoot{grid-template-columns:1fr;gap:12px}.total .legend{margin-left:0!important}.mixrow .lab{grid-column:1/-1;margin-bottom:-6px}.compare{grid-template-columns:1fr 60px}.compare .lab{grid-column:1/-1;margin-bottom:-6px}
.donors{grid-template-columns:24px 1fr 48px}.donors .bar{grid-column:2/4}.group summary{grid-template-columns:1fr 40px}.group summary .meter{display:none}}
@media print{nav.tabs{display:none}.theme[hidden]{display:block!important}.theme{break-before:page}}
'''

SCRIPT = '''
if (window.self !== window.top) document.documentElement.classList.add('embedded');
// Tooltips for '?' and '*' marks: placed above the mark, kept inside the visible area, flipped below if needed.
const qtip = document.createElement('div'); qtip.className = 'qtip'; qtip.hidden = true; document.body.appendChild(qtip);
let hideTimer = null;
const hideSoon = () => { clearTimeout(hideTimer); hideTimer = setTimeout(() => { qtip.hidden = true; }, 250); };
qtip.addEventListener('mouseenter', () => clearTimeout(hideTimer));
qtip.addEventListener('mouseleave', hideSoon);
function showTip(el) {
  clearTimeout(hideTimer);
  qtip.classList.toggle('rich', !!el.dataset.rich);
  if (el.dataset.rich) {  // HTML content (with links) from a <template>
    qtip.innerHTML = document.getElementById(el.dataset.rich).innerHTML;
    qtip.querySelectorAll('[data-open-tech]').forEach(b => b.addEventListener('click', () => {
      qtip.hidden = true; const d = document.getElementById('tech'); d.open = true; d.scrollIntoView({behavior: 'smooth', block: 'start'});
    }));
  } else qtip.textContent = el.dataset.tip;
  if (el.dataset.more) {  // a real link inside the tooltip, e.g. to the outside-themes pop-up
    const more = document.createElement('button'); more.type = 'button'; more.className = 'qtip-link'; more.textContent = el.dataset.more;
    more.addEventListener('click', () => { qtip.hidden = true; openOutside(el); });
    qtip.appendChild(more);
  }
  qtip.hidden = false;
  const r = el.getBoundingClientRect(), w = qtip.offsetWidth, h = qtip.offsetHeight, vw = document.documentElement.clientWidth;
  qtip.style.left = Math.max(8, Math.min(vw - w - 8, r.left + r.width / 2 - w / 2)) + 'px';
  qtip.style.top = (r.top - h - 8 >= 8 ? r.top - h - 8 : r.bottom + 8) + 'px';
}
// Everything inside <main> is bound in init(), so it can run again after the view toggle swaps <main>.
function bindTips() {
  document.querySelectorAll('main .qmark, main .pmark, main .rvm').forEach(el => {
    el.addEventListener('mouseenter', () => showTip(el)); el.addEventListener('focus', () => showTip(el));
    el.addEventListener('mouseleave', hideSoon); el.addEventListener('blur', hideSoon);
  });
}
window.addEventListener('scroll', () => { qtip.hidden = true; }, {passive: true});
const DATA = JSON.parse(document.getElementById('data').textContent);
function show(key, scroll) {
  document.querySelectorAll('[data-theme]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.theme === key)));
  document.querySelectorAll('.theme').forEach(p => { p.hidden = p.id !== 'theme-' + key; });
  if (scroll) document.querySelector('nav.tabs').scrollIntoView({behavior: 'smooth', block: 'start'});
}
function init() {
bindTips();
document.querySelectorAll('[data-theme]').forEach(b => b.addEventListener('click', e => {
  const how = e.target.closest('[data-how]');
  show(b.dataset.theme, b.classList.contains('tcard') && !how);
  if (how) { const m = document.getElementById('match-' + how.dataset.how); m.closest('details').open = true; m.scrollIntoView({behavior: 'smooth', block: 'center'}); }
}));
// The pop-up opens just below the link clicked: when embedded, the frame is as tall as the page,
// so a centred dialog could open out of view.
document.querySelectorAll('button[data-view]').forEach(b => b.addEventListener('click', () => switchView(b.dataset.view)));
const pop = document.getElementById('outside');
pop.querySelector('.pop-close').addEventListener('click', () => pop.close());
pop.addEventListener('click', e => { if (e.target === pop) pop.close(); });
document.querySelectorAll('[data-open-outside]').forEach(b => b.addEventListener('click', () => { qtip.hidden = true; openOutside(b); }));
document.querySelectorAll('[data-open-tech]').forEach(b => b.addEventListener('click', () => {
  const d = document.getElementById('tech'); d.open = true; d.scrollIntoView({behavior: 'smooth', block: 'start'});
}));
bindPng();
document.querySelectorAll('[data-trend]').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('[data-trend]').forEach(o => o.setAttribute('aria-pressed', String(o === b)));
  drawTrend(b.dataset.trend);
}));
drawTrend('annual');
}
// The view toggle swaps <main> for the other pre-rendered view, keeping the open theme, Technical details and scroll position.
// A view's <main> is kept once shown, so switching back reuses it with its listeners; a new view is cloned from its template.
const VIEWS = {};
function switchView(v) {
  const main = document.querySelector('main');
  if (main.dataset.view === v) return;
  let next = VIEWS[v], fresh = false;
  if (!next) {
    const t = document.getElementById('view-' + v);
    if (!t) return;
    next = t.content.firstElementChild.cloneNode(true); fresh = true;
  }
  const theme = (document.querySelector('nav.tabs [aria-pressed="true"]') || {}).dataset?.theme, tech = document.getElementById('tech').open, y = window.scrollY;
  qtip.hidden = true;
  const open = document.getElementById('outside'); if (open && open.open) open.close();
  VIEWS[main.dataset.view] = main;
  main.replaceWith(next);
  if (fresh) init();
  if (theme) show(theme, false);
  document.getElementById('tech').open = tech;
  window.scrollTo(0, y);
  try { history.replaceState(null, '', v === 'added' ? '#added-on-review' : location.pathname + location.search); } catch (e) {}
}
function openOutside(anchor) {
  const pop = document.getElementById('outside');
  pop.style.top = Math.max(8, anchor.getBoundingClientRect().bottom + 10) + 'px';
  pop.showModal();
}
// PNG of the page as shown (current theme tab), using the site's bundled html2canvas.
function bindPng() {
document.querySelectorAll('[data-png]').forEach(link => link.addEventListener('click', async e => {
  e.preventDefault();
  const status = document.querySelector('.png-status');
  status.textContent = 'Preparing image…';
  try {
    if (!window.html2canvas) await new Promise((resolve, reject) => {
      const sc = document.createElement('script'); sc.src = '../vendor/html2canvas-1.4.1.min.js';
      sc.onload = resolve; sc.onerror = () => reject(new Error('Image renderer could not load.')); document.head.appendChild(sc);
    });
    await document.fonts.ready;
    const canvas = await window.html2canvas(document.querySelector('main'), {scale: 2, backgroundColor: '#fbfaf8', windowWidth: 1200, logging: false,
      onclone(clone) { clone.querySelectorAll('.qtip, dialog, .download, details.method').forEach(n => n.remove()); }});
    const blob = await new Promise(resolve => canvas.toBlob(resolve, 'image/png'));
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'wellcome_priority_themes.png';
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 10000);
    status.textContent = '';
  } catch (err) { status.textContent = 'Image download failed: ' + err.message; }
}));
}
// Publication-year trend, styled after the Overview chart: smooth line, light-to-deep markers, partial final year.
const NS = 'http://www.w3.org/2000/svg';
function node(tag, attrs, parent) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
function smooth(pts) {
  let d = `M${pts[0][0]},${pts[0][1]}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)], t = .45 / 3;
    d += ` C${p1[0] + (p2[0] - p0[0]) * t},${p1[1] + (p2[1] - p0[1]) * t} ${p2[0] - (p3[0] - p1[0]) * t},${p2[1] - (p3[1] - p1[1]) * t} ${p2[0]},${p2[1]}`;
  }
  return d;
}
function niceStep(v) { const s = Math.pow(10, Math.floor(Math.log10(v))); for (const m of [1, 2, 5, 10]) if (m * s >= v) return m * s; return v; }
function drawTrend(mode) {
  const host = document.getElementById('trend'); host.textContent = '';
  const years = DATA.years.map(d => d.year), annual = DATA.years.map(d => d.n);
  let run = 0; const vals = mode === 'cumulative' ? annual.map(n => (run += n)) : annual;
  const W = 760, H = 270, L = 44, R = 40, T = 18, B = 34, last = years.length - 1;
  const step = niceStep(Math.max(...vals) * 1.08 / 4), ymax = step * Math.ceil(Math.max(...vals) * 1.08 / step), x = i => L + i * (W - L - R) / last, y = v => T + (H - T - B) * (1 - v / ymax);
  const svg = node('svg', {viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': `Wellcome-funded publications by year, ${mode === 'cumulative' ? 'cumulative' : 'per year'}`}, host);
  const defs = node('defs', {}, svg), g = node('linearGradient', {id: 'fill', x1: 0, y1: 0, x2: 0, y2: 1}, defs);
  node('stop', {offset: '0%', 'stop-color': '#8A6FBF', 'stop-opacity': .32}, g); node('stop', {offset: '100%', 'stop-color': '#8A6FBF', 'stop-opacity': .03}, g);
  for (let v = 0; v <= ymax + 1e-9; v += step) {
    const yy = y(v), k = v;
    node('line', {x1: L, x2: W - R, y1: yy, y2: yy, stroke: k ? '#eee9f3' : '#cfc7dc', 'stroke-width': 1}, svg);
    node('text', {x: L - 8, y: yy + 4, 'text-anchor': 'end', 'font-size': 11, fill: '#8a849c'}, svg).textContent = Math.round(v).toLocaleString();
  }
  years.forEach((yr, i) => { if (i % 2 === 0 || i === last) node('text', {x: x(i), y: H - 12, 'text-anchor': 'middle', 'font-size': 11, fill: '#8a849c'}, svg).textContent = yr; });
  const pts = vals.map((v, i) => [x(i), y(v)]);
  node('path', {d: smooth(pts) + ` L${x(last)},${y(0)} L${x(0)},${y(0)} Z`, fill: 'url(#fill)'}, svg);
  node('path', {d: smooth(pts), fill: 'none', stroke: '#5B3F8F', 'stroke-width': 3, 'stroke-linecap': 'round'}, svg);
  const lerp = (a, b, t) => Math.round(a + (b - a) * t);
  pts.forEach(([px, py], i) => {
    if (i === last) return;
    const t = i / last;
    node('circle', {cx: px, cy: py, r: 4.5, fill: `rgb(${lerp(196, 75, t)},${lerp(181, 52, t)},${lerp(226, 140, t)})`, stroke: '#fff', 'stroke-width': 1.5}, svg);
  });
  const [lx, ly] = pts[last];
  node('path', {d: `M${lx},${ly - 8} L${lx + 7.5},${ly + 5} L${lx - 7.5},${ly + 5} Z`, fill: '#b08d3e', stroke: '#fff', 'stroke-width': 1}, svg);
  const q = document.createElement('span'); q.className = 'qmark chart-q'; q.tabIndex = 0; q.setAttribute('role', 'note'); q.textContent = '?';
  q.dataset.tip = `${years[last]} is a partial year: searches ended ${DATA.searchEndLong}.`; q.setAttribute('aria-label', q.dataset.tip);
  q.style.left = (100 * (lx + 12) / W) + '%'; q.style.top = (100 * (ly - 22) / H) + '%';
  q.addEventListener('mouseenter', () => showTip(q)); q.addEventListener('focus', () => showTip(q));
  q.addEventListener('mouseleave', () => { qtip.hidden = true; }); q.addEventListener('blur', () => { qtip.hidden = true; });
  host.appendChild(q);
  const tip = document.createElement('div'); tip.className = 'tip'; tip.hidden = true; host.appendChild(tip);
  const hit = node('rect', {x: L, y: T, width: W - L - R, height: H - T - B, fill: 'transparent'}, svg);
  const guide = node('line', {y1: T, y2: H - B, stroke: '#cfc7dc', 'stroke-dasharray': '3 3', visibility: 'hidden'}, svg);
  hit.addEventListener('mousemove', ev => {
    const box = svg.getBoundingClientRect(), sx = (ev.clientX - box.left) * W / box.width;
    const i = Math.max(0, Math.min(last, Math.round((sx - L) / ((W - L - R) / last))));
    guide.setAttribute('x1', x(i)); guide.setAttribute('x2', x(i)); guide.setAttribute('visibility', 'visible');
    tip.hidden = false; tip.style.left = (x(i) * box.width / W) + 'px'; tip.style.top = (y(vals[i]) * box.height / H) + 'px';
    tip.innerHTML = `<strong>${mode === 'cumulative' ? 'By ' : ''}${years[i]}</strong>: ${vals[i].toLocaleString()} ${vals[i] === 1 ? 'publication' : 'publications'}${i === last ? ' (partial year)' : ''}`;
  });
  hit.addEventListener('mouseleave', () => { tip.hidden = true; guide.setAttribute('visibility', 'hidden'); });
}
init();
if (location.hash === '#added-on-review') switchView('added');
'''


def report(analysis, rows, view=None):
    """The page for one view. view=None renders v5's page; "gbd" / "added" add the review toggle and markers."""
    total = analysis["global"]["n"]
    wellcome = analysis["wellcome"]["n"]
    outside = analysis["wellcome_outside_themes"]
    years = analysis["meta"]["years"]
    legend = '<div class="legend">' + ''.join(f'<span><i style="background:{c}"></i>{escape(label)}</span>'
                                             for c, label in zip(SETTING_COLORS, SETTING_LABELS)) + '</div>'
    def tip(text, side="", attrs=""):
        """Small '?' that shows `text` on hover or keyboard focus; `attrs` can make it clickable."""
        return (f'<span class="qmark{side}" tabindex="0" role="note" aria-label="{escape(text)}" '
                f'data-tip="{escape(text)}"{attrs}>?</span>')

    def study_link(x):
        title = escape(x["title"])
        return f'<a href="{escape(x["url"])}" target="_blank" rel="noopener">{title}</a>' if x["url"].startswith(("https://", "http://")) else title

    def review_mark(text):
        """The small marker for publications added on review, with its explanation on hover or focus."""
        return f' <span class="rvm" tabindex="0" role="note" aria-label="{escape(text)}" data-tip="{escape(text)}">{REVIEW_MARK}</span>'

    def added_mark(x):
        return review_mark(f"{REVIEW_PHRASE}: GBD codes this publication to {x['gbd']}; included because it concerns {x['reason']}.") if x.get("added") else ''

    cards, tabs, panels = [], [], []
    MATCH_LINE = {"infectious": f"Matched by GBD 2023 cause: {len(INFECTIOUS_GROUPS)} infectious groups",
                  "mental": "Matched by GBD 2023 cause: all mental health, with Wellcome’s focus as a subset",
                  "climate": "Matched by keyword screen, every candidate reviewed by hand (no GBD category)"}
    chips = lambda groups: ''.join(f'<span class="gbd">{escape(g)}</span>' for g in groups)
    MATCH_BOX = {
        "infectious": (f'<strong>How publications were matched:</strong> by the GBD 2023 cause coded from each title and abstract (the condition the evaluated intervention targets). '
                       f'A publication counts if it has any of these GBD groups:<div class="chips">{chips(INFECTIOUS_GROUPS)}</div>'
                       '<small>GBD codes were assigned by AI from titles and abstracts under the team’s coding rules and checked against a second coder and MeSH headings; '
                       'they were not reviewed publication by publication. "Infections, disease not stated" is the team’s group for infections where the specific disease is not reported.</small>'),
        "mental": (f'<strong>How publications were matched:</strong> by the GBD 2023 cause coded from each title and abstract. A publication counts if it has either GBD group:'
                   f'<div class="chips">{chips(MENTAL_BROAD_GROUPS)}</div>'
                   f'<p class="focusline"><b>Wellcome' + '’' + 's stated focus</b>, shown as a subset: anxiety, depression and psychosis '
                   f'(<a href="{MENTAL_SOURCE}" target="_blank" rel="noopener">Wellcome: Mental Health&nbsp;↗</a>), mapped to the GBD level-3 causes</p>'
                   f'<div class="chips">{chips(MENTAL_GROUPS)}</div>'
                   '<small>The theme is broad because Wellcome also funds mental health work beyond its stated focus. Bipolar disorder is in the focus subset because Wellcome' + '’' + 's funding calls list it among psychotic disorders '
                   f'(<a href="{MENTAL_BIPOLAR_SOURCE}" target="_blank" rel="noopener">example call&nbsp;↗</a>); GBD has no separate psychosis cause. '
                   'GBD codes were assigned by AI under the team’s coding rules, not reviewed publication by publication.</small>'),
        "climate": (f'<strong>How publications were matched: no GBD code.</strong> {escape(CLIMATE_NO_GBD)} Instead, every title and abstract was searched for these keywords:'
                    '<ul class="kw">' + ''.join(f'<li><b>{escape(area)}:</b> {escape(terms)}</li>' for area, terms in CLIMATE_KEYWORDS) + '</ul>'
                    f'<small>Excluded before matching: {escape(CLIMATE_EXCLUSIONS)}.</small>'
                    '<p class="verified">✓ Human-verified: each of the {reviewed} candidates was reviewed by hand against Wellcome’s Climate &amp; Health framing; '
                    '{included} were included and {excluded} excluded, with the reason recorded for each '
                    '(exports/climate_health_review_decisions_2026-10-12.csv).</p>'),
    }
    for index, (key, t) in enumerate(analysis["themes"].items()):
        color = THEME_COLORS[key]
        top = t["donors"][0] if t["donors"] else None
        w = next((d for d in t["donors"] if d["funder"] == "Wellcome Trust"), None)
        scale = max(1, top["n"] if top else 1)
        versus = ''
        if top and top["funder"] != "Wellcome Trust":
            versus = (f'<div class="vs"><span>{escape(top["funder"])} <small>(top)</small></span><span class="b"><i style="width:{100 * top["n"] / scale:.2f}%;background:#c9bde0"></i></span><span class="num">{top["n"]:,}</span>'
                      f'<span>Wellcome <small>({ordinal(1 + sum(d["n"] > (w["n"] if w else 0) for d in t["donors"]))})</small></span><span class="b"><i style="width:{100 * (w["n"] if w else 0) / scale:.2f}%;background:{color}"></i></span><span class="num">{w["n"] if w else 0:,}</span></div>')
        cards.append(f'<button type="button" class="tcard" style="--c:{color}" data-theme="{key}" aria-pressed="false" aria-controls="theme-{key}">'
                     f'<span class="t-name">{escape(t["label"])}</span>'
                     f'<span class="t-big">{t["n"]:,}<small>publications</small>'
                     + (' ' + tip(f"Includes {t['focus']['n']:,} publications in Wellcome’s stated focus: anxiety, depression and psychosis "
                                  f"(GBD depressive and anxiety disorders, schizophrenia, bipolar disorder), {t['focus']['wellcome']:,} of them Wellcome-funded.")
                        if "focus" in t else '') + '</span>' +
                     (f'<span class="t-add">incl. {t["added"]:,} {REVIEW_PHRASE.lower()}{review_mark(f"{REVIEW_PHRASE}: Wellcome-funded publications that GBD codes to other conditions, judged from their titles and abstracts to fit this theme.")}</span>' if t.get("added") and view != "integrated" else '') +
                     f'<span class="cov"><span class="cov-lab">Funder identified <b>{pct(t["named_funder"], t["n"])}</b> '
                     + tip(f"{t['named_funder']:,} of {t['n']:,} publications have a funder identified in Crossref metadata; others may report one in the full text.") + '</span>'
                     f'<span class="cov-bar" aria-hidden="true"><i style="width:{100 * t["named_funder"] / max(1, t["n"]):.2f}%;background:{color}"></i></span></span>'
                     f'<span class="t-w"><strong>{t["wellcome"]:,}</strong> Wellcome-funded · <b>{pct(t["wellcome"], t["named_funder"])}</b> '
                     + tip(f"{pct(t['wellcome'], t['named_funder'])} of the {t['named_funder']:,} publications with a funder identified; "
                           f"{pct(t['wellcome'], t['n'])} of all {t['n']:,} theme publications. Wellcome ranks {wellcome_rank(t['donors'])}.") + '</span>'
                     f'{versus}'
                     f'<span class="t-foot"><span class="how" data-how="{key}" title="{escape(MATCH_LINE[key])}">{INFO_ICON}<span>How matched</span></span>'
                     f'<span class="go">Explore →</span></span></button>')
        tabs.append(f'<button type="button" style="--c:{color}" aria-pressed="{str(index == 0).lower()}" aria-controls="theme-{key}" data-theme="{key}"><i></i>{escape(t["label"])}</button>')
        max_n = max([d["n"] for d in t["donors"]] or [1])
        rank_of = ranks(t["donors"])
        shown = list(range(min(10, len(t["donors"]))))
        w_index = next((i for i, d in enumerate(t["donors"]) if d["funder"] == "Wellcome Trust"), None)
        donor_rows = []
        for i in shown + ([w_index] if w_index is not None and w_index not in shown else []):
            d = t["donors"][i]
            if i == w_index and i not in shown:
                donor_rows.append('<div class="gap">⋯</div>')
            hover = " · ".join(f"{label}: {c:,}" for label, c in zip(["High income", "Low & middle income", "Other / unknown"], d["income_counts"]))
            segments = ''.join(f'<span style="width:{100 * c / max_n:.4f}%;background:{col}"></span>' for c, col in zip(d["income_counts"], SETTING_COLORS))
            tied = rank_of.count(rank_of[i]) > 1
            cls = ' class="wl"' if i == w_index else ''
            donor_rows.append(f'<span class="rank">{"=" if tied else ""}{rank_of[i]}</span><span{cls}>{escape(d["funder"])}</span>'
                              f'<span class="bar" title="{escape(hover)}" style="background:linear-gradient(90deg,transparent {100 * d["n"] / max_n:.2f}%,#f4f1f8 0)">{segments}</span>'
                              f'<span class="num"><strong>{d["n"]:,}</strong></span>')
        extra = ''
        if key == "mental":
            f = t["focus"]
            extra = (f'<aside class="focus"><strong>Wellcome’s stated focus within this theme</strong> (<a href="{MENTAL_SOURCE}" target="_blank" rel="noopener">source&nbsp;↗</a>): anxiety, depression and psychosis account for <b>{f["n"]:,}</b> of the {t["n"]:,} publications, <b>{f["wellcome"]:,}</b> of them Wellcome-funded ({pct(f["wellcome"], f["named_funder"])} of the {f["named_funder"]:,} with a funder identified). The other {t["wellcome"] - f["wellcome"]:,} Wellcome-funded publications in this theme are on, for example, alcohol and drug use or eating disorders. Wellcome’s emphasis on early intervention is not something GBD codes record.</aside>')
        lead = ''
        rule_note = ''
        cover = ''
        if t.get('subgroups'):
            max_g = max(g['n'] for g in t['subgroups'])
            items = []
            for g in t['subgroups']:
                lis = ''.join(f'<li>{study_link(x)}{added_mark(x)} <small>({escape(x["year"])})</small></li>' for x in g['studies'])
                body = f'<ol>{lis}</ol>' if lis else '<p class="hint">No Wellcome-funded publications in this group.</p>'
                star = ' <span class="focus-tag">Wellcome focus</span>' if g['focus'] else (f' <span class="rvm-tag">{REVIEW_MARK}</span>' if g['label'] == REVIEW_GROUP else '')
                items.append(f'<details class="group"><summary><span class="g-label">{escape(g["label"])}{star}</span>'
                             f'<span class="meter" aria-hidden="true"><i style="width:{100 * g["n"] / max_g:.4f}%;background:{color}"></i></span>'
                             f'<span class="num"><strong>{g["n"]:,}</strong><small class="wn">{g["wellcome"]:,} Wellcome</small></span></summary>{body}</details>')
            how = ('GBD 2023 groups' if key == 'infectious' else 'GBD 2023 conditions; “Wellcome focus” marks anxiety, depression and psychosis')
            cover = (f'<div class="card subareas"><h3>What the {t["n"]:,} publications cover</h3><p class="hint">By {how}. '
                     'A publication can be in more than one group. Select a group to list its Wellcome-funded publications.</p>'
                     f'<div class="groups">{"".join(items)}</div></div>')
        if key == "infectious":  # inside the collapsed 'How this theme is defined and matched' section
            rule_note = f'<p class="rule-note"><strong>{escape(GBD_RULE_TITLE)}.</strong> {escape(GBD_RULE)}</p>'
        if key == "climate":
            rule_note = (f'<p class="rule-note"><strong>Why so few publications?</strong> This map covers health economic evaluations (cost-effectiveness and related '
                    f'studies of health interventions) and reviews of them. Most climate-and-health research is epidemiology or impact modelling, which this map does not cover. '
                    f'{t["n"]:,} of {total:,} eligible publications ({pct(t["n"], total)}) address climate. '
                    f'The {t["reviewed"]:,} candidates found by the keyword screen were each reviewed, and a broader search for related terms found almost no further publications. '
                    'The small number reflects how little economic evaluation has been published in this area so far, rather than gaps in the search.</p>')
            max_s = max([s["n"] for s in t["subareas"]] or [1])
            sub_items = []
            for s in t["subareas"]:
                items = []
                for r in rows:
                    if r["climate_subarea"] == s["label"]:
                        title = escape(r["title"])
                        if r["url"].startswith(("https://", "http://")):
                            title = f'<a href="{escape(r["url"])}" target="_blank" rel="noopener">{title}</a>'
                        mark = added_mark({"added": r["added"], "gbd": r["gbd_label"], "reason": r["review_reason"]})
                        items.append(f'<li>{title}{mark} <small>({escape(r["year"])}){" · Wellcome-funded" if r["wellcome"] else ""}</small></li>')
                tag = ' <small>(emissions of health care itself, shown separately)</small>' if s["label"] == CLIMATE_SECTOR else ''
                sub_items.append(f'<details class="group"><summary><span class="g-label">{escape(s["label"])}{tag}</span>'
                                 f'<span class="meter" aria-hidden="true"><i style="width:{100 * s["n"] / max_s:.4f}%;background:{color}"></i></span>'
                                 f'<span class="num"><strong>{s["n"]}</strong></span></summary><ol>{"".join(items)}</ol></details>')
            extra = (f'<div class="card subareas"><h3>What the {t["n"]:,} publications cover</h3><p class="hint">Sub-areas follow Wellcome\'s Climate &amp; Health framing; each publication has one. '
                     f'Select a sub-area to list its publications.</p><div class="groups">{"".join(sub_items)}</div></div>')
        panels.append(f'''<section id="theme-{key}" class="theme" style="--c:{color}" {'hidden' if index else ''}>
<div class="theme-head"><span class="dot"></span><h2>{escape(t['label'])}</h2></div>
<details class="def"><summary>How this theme is defined and matched</summary><p>{escape(t['definition'])} <a href="{escape(t['url'])}" target="_blank" rel="noopener">Wellcome programme scope&nbsp;↗</a></p>
<div class="match" id="match-{key}">{MATCH_BOX[key].replace('{reviewed}', f"{t.get('reviewed', 0):,}").replace('{included}', f"{t.get('keyword_included', t['n']):,}").replace('{excluded}', f"{t.get('reviewed', 0) - t.get('keyword_included', t['n']):,}")}</div>{rule_note}</details>
{lead}<div class="strip"><div><strong>{t['n']:,}</strong><span>Eligible publications in this theme{f" (incl. {t['added']:,} {REVIEW_PHRASE.lower()}{review_mark(REVIEW_PHRASE + ': Wellcome-funded publications that GBD codes to other conditions, judged from their titles and abstracts to fit this theme.')})" if t.get('added') and view != "integrated" else ''}</span></div>
<div class="w"><strong>{t['wellcome']:,}</strong><span>Wellcome-funded: <b>{pct(t['wellcome'], t['named_funder'])}</b> of those with a funder identified ({pct(t['wellcome'], t['n'])} of all theme publications) · {escape(wellcome_rank(t['donors']))}</span></div></div>
<div class="card fund"><h3>Who funds this theme, and where are the publications set?</h3>
<p class="hint">Settings use single-country publications by World Bank income group in their publication year. Hover a bar for its counts.</p>{legend}
<div class="compare"><span class="lab">All theme publications</span>{stacked_bar(t['income_counts'], t['n'])}<span class="num">n = {t['n']:,}</span>
<span class="lab"><strong>Wellcome-funded</strong></span>{stacked_bar(t['wellcome_income_counts'], t['wellcome'])}<span class="num">n = {t['wellcome']:,}</span></div>
<div class="sub">Top funders · among the {t['named_funder']:,} ({pct(t['named_funder'], t['n'])}) publications with a funder identified {tip(f"Only publications whose Crossref metadata names a funder are ranked; the other {t['n'] - t['named_funder']:,} may still report funding in their full text. = marks a tie. Wellcome is highlighted, and added below the top 10 when it ranks lower.")}</div>
<div class="donors">{''.join(donor_rows) or '<span></span><span>No named funder available.</span>'}</div>
</div>{extra}{cover}</section>''')
    groups = analysis["wellcome_outside_groups"]
    max_g = max([g["n"] for g in groups] or [1])
    untagged = sum(g["n"] for g in groups if g["key"] in ("infectious", "mental"))
    group_items = []
    for g in groups:
        studies = ''.join(
            f'<li>{f"""<a href="{escape(s["url"])}" target="_blank" rel="noopener">{escape(s["title"])}</a>""" if s["url"].startswith(("https://", "http://")) else escape(s["title"])}{review_mark(f"{REVIEW_PHRASE}: judged from its title and abstract to fit {s['review']} ({s['reason']}); counted there when “Include studies {REVIEW_PHRASE.lower()}” is selected.") if s.get("review") and view else ""} <small>({escape(s["year"])}) · GBD: {escape(s.get("gbd", ""))}</small></li>'
            for s in g["studies"])
        note = f'<p class="hint">{escape(g["note"])}</p>' if g["note"] else ''
        group_items.append(f'<details class="group"><summary><span class="g-label">{escape(g["label"])}</span>'
                           f'<span class="meter" aria-hidden="true"><i style="width:{100 * g["n"] / max_g:.4f}%"></i></span>'
                           f'<span class="num"><strong>{g["n"]}</strong></span></summary>{note}<ol>{studies}</ol></details>')
    inside = wellcome - outside
    sp_tips = {"infectious": SIGNPOST["infectious"], "mental": SIGNPOST["mental"], "climate": SIGNPOST["climate"]}
    sp_short = {"infectious": "GBD codes", "mental": "GBD codes · Wellcome focus shown as a subset", "climate": "Keywords, every match checked by hand"}
    signpost = ('<div class="signpost"><span class="sp-title">How themes were matched</span>' + ''.join(
        f'<span class="sp-item"><i style="background:{THEME_COLORS[k]}"></i><b>{escape(analysis["themes"][k]["label"])}</b> {escape(sp_short[k])} {tip(sp_tips[k])}'
        + (f' <a class="src" href="{MENTAL_SOURCE}" target="_blank" rel="noopener" title="Wellcome: Mental Health">source&nbsp;↗</a>' if k == "mental" else "") + '</span>'
        for k in THEME_COLORS) + '<button type="button" class="linkbtn" data-open-tech>Technical note ▸</button></div>')
    union = analysis["themes_union"]
    labels = {key: t["label"] for key, t in analysis["themes"].items()}

    def mix_bar(m):
        parts = [(labels[k], m["only"][k], f"background:{THEME_COLORS[k]};color:{THEME_INK[k]}") for k in THEME_COLORS]
        parts.append(("In more than one theme", m["multi"], f"background:{MULTI_FILL};color:#2d2840"))
        return '<div class="mix">' + ''.join(
            f'<span style="flex:{n};{style}" title="{escape(label)}: {n:,}">{f"{n:,}" if n / max(1, m["n"]) >= .06 else ""}</span>'
            for label, n, style in parts if n) + '</div>'
    key_html = ('<div class="legend tile-key">' + ''.join(f'<span><i style="background:{THEME_COLORS[k]}"></i>{escape(labels[k])}</span>' for k in THEME_COLORS)
                + f'<span><i style="background:{MULTI_FILL}"></i>In 2+ themes</span>'
                + '<span class="qmark" tabindex="0" role="note" aria-label="How themes were matched, and what the strips show" data-tip="" data-rich="match-rich">?</span></div>'
                + '<template id="match-rich"><b class="rt-h">How themes were matched</b><ul class="rt">'
                + f'<li><i style="background:{THEME_COLORS["infectious"]}"></i><b>Infectious Diseases:</b> GBD 2023 infectious causes (6 groups). GBD codes a study to the disease '
                'its intervention prevents or treats, so HPV vaccination counts under cervical cancer and hepatitis C treatment under chronic liver disease.</li>'
                + f'<li><i style="background:{THEME_COLORS["mental"]}"></i><b>Mental Health:</b> GBD 2023 mental and substance use disorders; Wellcome’s stated focus '
                f'(anxiety, depression, psychosis) is shown as a subset. <a href="{MENTAL_SOURCE}" target="_blank" rel="noopener">Wellcome source&nbsp;↗</a></li>'
                + f'<li><i style="background:{THEME_COLORS["climate"]}"></i><b>Climate &amp; Health:</b> keyword screen of titles and abstracts (GBD has no climate category); '
                'every match checked by hand.</li></ul>'
                '<span class="rt-note">Each box’s strip splits that step by theme; each publication is counted once. Hover a segment for its count.</span>'
                '<button type="button" class="qtip-link" data-open-tech>Technical note ▸</button></template>')
    u_all, u_fund, u_w = union["all"]["n"], union["funded"]["n"], union["wellcome"]["n"]

    def mini_mix(m):
        """Theme split of one step: segments sized by count, with the percentage printed where it fits."""
        parts = [(labels[k], m["only"][k], THEME_COLORS[k], THEME_INK[k]) for k in THEME_COLORS] + [("In more than one theme", m["multi"], MULTI_FILL, "#2d2840")]
        total_n = max(1, m["n"])
        return ('<span class="mini-lab">By theme</span><div class="mix mini">' + ''.join(
            f'<span style="flex:{n};background:{c};color:{ink}" title="{escape(label)}: {n:,} ({100 * n / total_n:.1f}%)">'
            f'{f"{100 * n / total_n:.0f}%" if n / total_n >= .12 else ""}</span>'
            for label, n, c, ink in parts if n) + '</div>')

    step = lambda n, label, note, text, m, cls="", attrs="": (
        f'<div class="step{cls}"><strong>{n:,}</strong><span class="s-lab">{label} {tip(text, "", attrs)}</span><span class="s-note">{note}</span>{mini_mix(m)}</div>')
    total_html = (f'<div class="card total"><div class="tot-nums">'
                  + step(u_all, "match the three themes", f"{pct(u_all, total)} of all publications",
                         f"Publications in the map ({total:,}, published {years[0]} to {SEARCH_END}, when searches ended) coded to at least one of the three themes. Each is counted once, even if it falls in two themes.",
                         union["all"])
                  + step(u_fund, "funder identified", f"{pct(u_fund, u_all)} of the {u_all:,} theme publications",
                         "Publications whose Crossref metadata names a funder. For the rest none was found there; they may still report funding in the full text, which this map did not screen.",
                         union["funded"])
                  + step(u_w, "Wellcome-funded", f"{pct(u_w, u_fund)} of the {u_fund:,} with a funder identified",
                         f"Publications with Wellcome Trust identified as a funder: {pct(u_w, u_fund)} of the {u_fund:,} with a funder identified. "
                         f"Of the {wellcome:,} Wellcome-funded publications in the whole map, {inside:,} are in the three themes and {outside:,} cover other topics.",
                         union["wellcome"], " w", f' data-open-outside data-more="See the {outside:,} beyond the three themes ▸"')
                  + f'</div>{key_html}'
                  '</div>')
    n_review = len(REVIEW_ADDED)
    viewbar = review_lead = review_tech = ''
    if view in ("gbd", "added"):
        viewbar = ('<div class="viewbar"><span class="vb-lab">Count</span><div class="toggle" role="group" aria-label="Which publications to count">'
                   f'<button type="button" data-view="gbd" aria-pressed="{str(view == "gbd").lower()}">GBD definition only</button>'
                   f'<button type="button" data-view="added" aria-pressed="{str(view == "added").lower()}">Include studies {REVIEW_PHRASE.lower()} {REVIEW_MARK}</button></div>'
                   + tip(f"GBD definition only: the themes as defined by GBD 2023 causes and the reviewed climate keyword screen, as in the manuscript. "
                         f"Include studies {REVIEW_PHRASE.lower()}: also counts {n_review} Wellcome-funded publications that GBD codes to other conditions "
                         f"but that a title-and-abstract review judged to fit a theme; they are marked {REVIEW_MARK}. Publications from other funders were not reviewed in this way.")
                   + '</div>')
        review_lead = (f' A further <b>{n_review}</b> were {REVIEW_PHRASE.lower()} and are counted in the themes, marked <span class="rvm-tag">{REVIEW_MARK}</span>.' if view == "added" else
                       f' <span class="rvm-tag">{REVIEW_MARK}</span> marks the {n_review} judged on review to fit a theme; select “Include studies {REVIEW_PHRASE.lower()}” to count them there.')
        review_tech = (f'<p><span class="rvm-tag">{REVIEW_MARK}</span> <strong>{REVIEW_PHRASE}:</strong> {n_review} Wellcome-funded publications that GBD codes to other conditions '
                       '(for example, HPV vaccination to cervical cancer) were judged from their titles and abstracts to fit a theme and count only when '
                       f'“Include studies {REVIEW_PHRASE.lower()}” is selected; other funders’ publications were not reviewed this way, so in that view Wellcome’s counts are not directly comparable with theirs.</p>')
    if view == "integrated":
        review_lead = f' The {inside:,} include <b>{n_review}</b> that GBD codes to other conditions but were judged on review to fit a theme, marked <span class="rvm-tag">{REVIEW_MARK}</span> in the theme lists.'
        review_tech = (f'<p><span class="rvm-tag">{REVIEW_MARK}</span> <strong>{REVIEW_PHRASE}:</strong> {n_review} Wellcome-funded publications that GBD codes to other conditions '
                       '(for example, HPV vaccination to cervical cancer) were judged from their titles and abstracts to fit a theme and are counted in it; '
                       'other funders’ publications were not reviewed this way, so Wellcome’s theme counts are not directly comparable with theirs.</p>')
    csv_name = "wellcome_theme_funders_incl_review.csv" if view == "added" else "wellcome_theme_funders.csv"
    csv_label = f"Download funder counts by theme, incl. studies {REVIEW_PHRASE.lower()} (CSV)" if view == "added" else "Download funder counts by theme (CSV)"
    data = json.dumps({"years": analysis["wellcome_by_year"], "searchEnd": SEARCH_END_SHORT, "searchEndLong": SEARCH_END}).replace("</", "<\\/")
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Wellcome priority themes</title><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,600&display=swap" rel="stylesheet">'
            f'<style>{STYLE}</style></head><body><main>' + f'''
<header class="page-head"><h1>{escape(SECTION)}</h1><p class="lede">{escape(BLURB)}</p></header>
<section class="block first"><h2>The three themes at a glance</h2>
<p class="hint">How many publications match Wellcome's three themes, how many name a funder, and how many are Wellcome-funded.</p>
{viewbar}{total_html}
<h3 class="cards-h">Each theme {tip(f"Select a card for the theme's funders and settings. Bars compare Wellcome with the theme's top funder. {analysis['all_theme_overlap']['n']:,} publications fall in more than one theme.")}</h3>
<div class="theme-cards">{''.join(cards)}</div></section>
<dialog class="pop" id="outside" aria-labelledby="outside-title"><div class="pop-head"><h2 id="outside-title">The {outside:,} Wellcome-funded publications beyond the three themes</h2><button type="button" class="pop-close" aria-label="Close">×</button></div><div class="pop-body">
<p class="pop-lead">Of the <b>{wellcome:,}</b> Wellcome-funded publications in the whole map, <b>{inside:,}</b> match the three themes and <b>{outside:,}</b> cover other topics, shown below.{review_lead}</p>
<p class="pop-note"><b>Studies that mention an infection:</b> GBD classifies each study under the disease its intervention prevents or treats, rather than the infection behind it. So HPV vaccination is coded to cervical cancer and hepatitis C treatment to chronic liver disease; each title below shows its GBD code.</p>
<p class="hint">Infectious Diseases and Mental Health are defined by specific GBD 2023 codes, and Climate &amp; Health by a reviewed keyword screen. Each publication below is shown with the GBD code it was given; their classifications lie beyond the definitions used for the three themes, so they are reported here. Two groups explain how studies on vaccination, hepatitis C, antibiotic use and alcohol policy are classified. Groups are formed from keywords in the titles and are indicative. Select a group to list its publications.</p>
<div class="groups">{"".join(group_items)}</div></div></dialog>
<section class="block card"><div class="trend-head"><div><h2>Wellcome-funded publications by year</h2>
<p class="hint">All {wellcome:,} Wellcome-funded publications, within and beyond the three themes. Publication counts, not grant-award dates or spending. Hover the line for each year.</p></div>
<div class="toggle" role="group" aria-label="Trend view"><button type="button" data-trend="annual" aria-pressed="true">Per year</button><button type="button" data-trend="cumulative" aria-pressed="false">Cumulative</button></div></div>
<div id="trend"></div></section>
<nav class="tabs" aria-label="Select a priority theme">{''.join(tabs)}</nav>{''.join(panels)}
<details class="method" id="tech"><summary>Technical details and sources</summary><p>Each funder is counted once per eligible publication. A publication can name multiple funders and belong to multiple themes, so counts do not sum across funders or themes. Funders come from Crossref publication metadata; this map screened titles and abstracts only. “No funder identified” means none was found there, not that the publication reports no funding: many acknowledge funders only in the full text. Funding is recorded for {pct(analysis['global']['named_funder'], total)} of the current evidence base.</p>
<p>We used the World Bank group as of 1 January of each publication's year for country income status classifications. Names are lightly normalised (NIHR, HTA, NIH, MRC, Gates and common variants). Rankings count identified funders, not funding amounts.</p>
<p><strong>Theme mapping.</strong></p>
<p>Infectious Diseases: any of the GBD 2023 groups HIV/AIDS and sexually transmitted infections; Respiratory infections and tuberculosis; Enteric infections; Neglected tropical diseases and malaria; Other infectious diseases; Infections, disease not stated. Please note GBD codes classify studies by disease, not by intervention type, so they are unable to tell us whether a study is about vaccines or drug resistance. GBD also files some infection-prevention work under non-infectious conditions (e.g. HPV vaccine under cervical cancer).</p>
<p>Mental Health covers all mental health: Mental disorders; Substance use disorders, because Wellcome also funds mental health work beyond its stated focus, considering how the Wellcome-funded studies could be grouped in GBD codes. Wellcome’s stated focus, anxiety, depression and psychosis (<a href="https://wellcome.org/our-priorities/mental-health">Wellcome: Mental Health</a>), is reported as a subset using the GBD 2023 level-3 causes Depressive disorders; Anxiety disorders; Schizophrenia; Bipolar disorder; bipolar disorder is included because Wellcome’s funding calls list it among psychotic disorders (<a href="https://wellcome.org/research-funding/schemes/mental-health-award-transforming-early-intervention">example call</a>).</p>
<p>How HPV vaccine and hepatitis C studies are classified: GBD counts each illness once, under the disease people suffer or die from rather than under its cause, so totals never double-count. HPV, for example, is counted under cervical cancer, just as smoking-related lung cancer is counted as lung cancer. The map follows the same rule: each study is coded to the condition its intervention aims to prevent or treat. So HPV vaccine studies are coded to cervical cancer (Neoplasms), hepatitis C treatment to cirrhosis and other chronic liver diseases, and maternal Group B strep vaccination to neonatal disorders. These classifications follow GBD&#x27;s rules.</p>
<p>Climate &amp; Health has no GBD mapping: The GBD cause list classifies diseases and injuries; it has no climate category. Climate affects health through many causes at once (heat, air pollution, infections, injuries), so no set of GBD causes identifies climate-and-health research. Its keyword screen covered Health impacts of climate change: climate change, global warming, climate crisis, climate-sensitive, climate adaptation or resilience, extreme heat, heatwaves, heat stress, extreme weather, floods, drought, wildfires, cyclones and hurricanes, sea-level rise, natural disasters; Air pollution: air pollution, air quality, particulate matter (PM2.5, PM10), black carbon, household or indoor air, cookstoves, solid or biomass fuels; Mitigation with health co-benefits: greenhouse gas, carbon or CO2 emissions, carbon footprint, carbon tax or pricing, decarbonisation, net zero, low carbon, sustainable diets, planetary health, environmental sustainability, active travel, clean or renewable energy; Climate-sensitive infectious disease: a climate or weather term (climate, weather, rainfall, seasonal temperature) together with dengue, malaria, cholera, vector-borne disease, Zika, chikungunya, leishmaniasis, schistosomiasis or diarrhoeal disease; Health-sector emissions: an emissions term together with a health-care setting (hospitals, surgery, inhalers, anaesthesia, dialysis, telemedicine). Excluded before matching: non-environmental uses such as &#x27;organisational climate&#x27;, &#x27;current climate&#x27;, &#x27;positron emission&#x27; or &#x27;flooding with fluid&#x27;. Every one of the candidates was then reviewed by hand (human-verified).</p>{review_tech}</details>
<div class="download"><a href="{csv_name}" download>{csv_label}</a>{'' if view == "added" else '<a href="wellcome_analysis.json" download>Download aggregate analysis (JSON)</a>'}<a href="#" data-png>Download as image (PNG)</a><span class="png-status" role="status"></span></div>
</main><script type="application/json" id="data">{data}</script><script>{SCRIPT}</script></body></html>''')


def combine_views(gbd_page, added_page):
    """One page holding both views: the GBD view in <main>, and each view as a <template> the toggle swaps in."""
    def main_of(page):
        start, end = page.index("<main>"), page.index("</main>") + len("</main>")
        return page[start:end]
    gbd_main, added_main = main_of(gbd_page), main_of(added_page)
    tag = lambda m, v: m.replace("<main>", f'<main data-view="{v}">', 1)
    templates = f'<template id="view-added">{tag(added_main, "added")}</template>'
    return gbd_page.replace(gbd_main, tag(gbd_main, "gbd") + templates, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--raw", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument("--no-views", dest="views", action="store_false",
                        help="Render the GBD-only page, as in v5 (to check it still matches v5).")
    parser.add_argument("--toggle", action="store_true",
                        help="Render both views behind a 'GBD definition only / Include studies added on review' toggle "
                             "instead of the default single view that counts the studies added on review.")
    args = parser.parse_args()
    try:
        rows, meta, content, general_entries, source_hash = load_inputs(args.raw)
        set_themes(rows, include_review=True)
        added = build_analysis(rows, meta, source_hash)
        added_page = report(added, rows, view="added")
        set_themes(rows, include_review=False)
        analysis = build_analysis(rows, meta, source_hash)
        if not args.views:
            page = report(analysis, rows)
        elif args.toggle:
            page = combine_views(report(analysis, rows, view="gbd"), added_page)
        else:  # default: one view, with the studies added on review counted and marked in the theme lists
            set_themes(rows, include_review=True)
            page = report(added, rows, view="integrated")
            set_themes(rows, include_review=False)
        if not analysis["wellcome"]["n"] or not analysis["donors"]:
            raise ValueError("No Wellcome records or identified funders; refusing to build an empty analysis.")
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
        section = {"title": SECTION, "blurb": BLURB,
                   "figs": [{"file": "fig_wellcome_priorities.svg", "title": "Wellcome-funded studies: which priority themes do they cover?", "caption": "Studies with Wellcome Trust identified as a funder (Crossref metadata) in each priority theme, with Wellcome's share of theme studies and rank among identified funders. Uses GBD 2023 disease codes from titles and abstracts and a reviewed Climate & Health title-and-abstract screen; Climate & Health is small because few economic evaluations address climate. Themes can overlap; this is not a grant-portfolio assessment."},
                            {"file": "wellcome_analysis.html", "html": True, "bare": True, "title": "Theme explorer: who funds each priority theme, and where?", "caption": "Compare the three themes, then explore each theme's evidence, funding coverage, top funders and study settings. Definitions and denominators are provided within the view; Climate & Health is a reviewed title-and-abstract screen and is small because few economic evaluations address climate."}]}
        # v6 builds the standalone export only: nothing in docs/ (figures, content.json) is written.
        BUILD_OUT.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=BUILD_OUT) as temporary:
            staging = Path(temporary)
            (staging / "wellcome_analysis.html").write_text(page, encoding="utf-8")
            integrated = args.views and not args.toggle
            (staging / "wellcome_analysis.json").write_text(json.dumps(added if integrated else analysis, indent=2, ensure_ascii=False), encoding="utf-8")
            csvs = [("wellcome_theme_funders.csv", added)] if integrated else [("wellcome_theme_funders.csv", analysis), ("wellcome_theme_funders_incl_review.csv", added)]
            for name, a in csvs:
                with (staging / name).open("w", encoding="utf-8", newline="") as handle:
                    writer = csv.writer(handle)
                    writer.writerow(["theme", "theme_studies", "theme_studies_naming_funder", "funder", "studies", "single_country_hic", "single_country_lmic", "other_scope_or_unknown_income"])
                    for key, t in a["themes"].items():
                        for d in t["donors"]:
                            writer.writerow([t["label"], t["n"], t["named_funder"], d["funder"], d["n"], *d["income_counts"]])
            stale = BUILD_OUT / "wellcome_theme_funders_incl_review.csv"
            if integrated and stale.exists():
                stale.unlink()  # this build's own intermediate from a --toggle run; the integrated page does not link it
            for path in staging.iterdir():
                os.replace(path, BUILD_OUT / path.name)
    except (OSError, ValueError, KeyError, TypeError, ImportError) as exc:
        raise SystemExit(f"Build stopped: {exc}. Required input checks and staging protect existing outputs from invalid inputs or rendering failures.") from exc
    print(f"Success: {len(rows):,} eligible studies; {analysis['global']['named_funder']:,} report a funder; {analysis['wellcome']['n']:,} report Wellcome Trust.")
    for t in analysis["themes"].values():
        print(f"{t['label']}: {t['n']:,} theme studies; {t['named_funder']:,} report a funder; {t['wellcome']:,} report Wellcome.")
    for t in added["themes"].values():
        print(f"  incl. added on review: {t['label']}: {t['n']:,} theme studies ({t['added']:,} added); {t['wellcome']:,} report Wellcome.")
    print(BUILD_OUT / "wellcome_analysis.html")


if __name__ == "__main__":
    main()
