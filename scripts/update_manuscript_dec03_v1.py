"""Update the numbers in the 3 Dec 2026 manuscript text as tracked changes; add the Figure 4 KLD methods/results.

Source (never modified): data/HEE_manuscript-Nov-30-2026-PRISMA-updated-Dec-03-2026.docx
Output:                  data/HEE_manuscript-Nov-30-2026-PRISMA-updated-Dec-03-2026-numbers-v1.docx

Owner decisions (3 Dec 2026):
- text that describes Figure 2b, Figure 3 or Figure 4 uses that figure's base (economic evaluations only, 46,261);
  everything else stays on all 56,349 v3b publications (numbers_v3b.json, 1 Dec);
- Figure 2 = v7, Figure 3 = v5, Figure 4 = 22 causes with the publication-weighted mean line (main);
- rewrite the Figure 4b/4c paragraphs to match; put each figure's current footnote in the text;
- add a Methods paragraph on the KLD analysis and a results interpretation suitable for The Lancet Global Health.
Numbers: exports/manuscript_v3b/numbers_dec03.json (scripts/manuscript_numbers_dec03_v1.py) and numbers_v3b.json;
Figure 4: exports/figure4_v1/figure4_summary.json, kld_annual_22.csv, methods/figure4_sensitivity_v1.md.
Values not changed: PRISMA flow and screening-accuracy numbers (updated by the PRISMA task today), Appendix-based
country ratios (all publications, 2023 burden).

    HEE_BASE=v3b python scripts/update_manuscript_dec03_v1.py <docx skill folder>
"""
import copy
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).parent))
from docx_track_changes_v1 import Doc, q  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "HEE_manuscript-Nov-30-2026-PRISMA-updated-Dec-03-2026.docx"
DST = ROOT / "data" / "HEE_manuscript-Nov-30-2026-PRISMA-updated-Dec-03-2026-numbers-v1.docx"
SKILL = Path(sys.argv[1])
WORK = ROOT / "exports" / "manuscript_v3b" / "work" / DST.stem
AUTHOR = "Claude (numbers update 3 Dec)"
K = json.loads((ROOT / "exports" / "manuscript_v3b" / "numbers_dec03.json").read_text(encoding="utf-8"))
N = json.loads((ROOT / "exports" / "manuscript_v3b" / "numbers_v3b.json").read_text(encoding="utf-8"))
F4 = K["fig4"]
f0 = lambda x: f"{x:,}"  # noqa: E731
dot = lambda x, d: f"{x:.{d}f}".replace(".", "·")  # noqa: E731  Lancet decimal point
ST = K["eval_gbd_status"]

# sanity: values the new text relies on
assert K["eval_naming_country"] == 33348 and K["fig2b_countries"] == 187
assert ST["disease"] == 39606 and K["fig3d_pharma_n"] == 10271
assert round(F4["weighted_mean"], 4) == 0.2021 and round(F4["chg_2010_2023"]["observed"], 1) == 1.2

# ------------------------------------------------------------------ text
FIG2B_NOTE_OLD = ("2b. 40,121 study–country counts for 189 countries and territories named by 36,365 studies. "
                  "A study naming several countries counts once for each.")
FIG2B_NOTE_NEW = ("2b. 36,063 evaluation–country counts for 187 countries and territories named by 33,348 economic "
                  "evaluations (standalone reviews excluded). An evaluation naming several countries counts once for each.")

KLD_METHODS = (
    "To assess whether the disease focus of economic evaluations moved towards or away from the distribution of "
    "disease burden over time, we calculated for each year from 2010 to 2023 the Kullback–Leibler divergence (KLD) of "
    "research shares from burden shares, KLD(p‖q) = Σ p_c ln(p_c / q_c), following an approach applied to health "
    "research as a whole.12 Here p_c is cause c’s share of global DALYs (GBD 2023 global estimates, all ages, both "
    "sexes) and q_c its share of economic evaluations published that year. The analysis was restricted to economic "
    "evaluations (46,261; standalone reviews excluded) and used all 22 GBD level-2 causes, excluding unspecified injury "
    "and infection labels; each evaluation contributed one link to each cause to which it was coded. A KLD of zero "
    "means that research shares equal burden shares, and larger values mean greater divergence. We report annual, "
    "unsmoothed estimates and summarise the period by the mean of the annual values weighted by the number of "
    "evaluations contributing in each year. To distinguish changes in research from changes in burden, we computed "
    "two scenarios in which research shares, KLD(p_t‖q_2010), or burden shares, KLD(p_2010‖q_t), were held at their "
    "2010 values; these scenarios are descriptive and are not additive contributions. Because the KLD estimated from "
    "a finite number of publications is biased upwards, and the bias diminishes as publication numbers grow, we report "
    "a first-order small-sample bias adjustment alongside the observed series. Prespecified sensitivity analyses used "
    "the narrower set of 16 causes of the earlier analysis,12 fractional counting, add-one smoothing, exclusion of rare "
    "causes, three-year pooled windows, a linear trend across all years, inclusion of standalone reviews, and DALYs "
    "drawn under assumed uncertainty models (appendix). For the comparison by income group (Figure 4a), we divided "
    "each cause’s average annual share of evaluations by its average annual share of DALYs over 2010–2023, separately "
    "for low-income and lower-middle-income countries and for upper-middle-income and high-income countries, grouping "
    "countries by the World Bank classification published in July of each year, for research and burden alike, "
    "within the 154 countries described above; a publication on several causes was shared equally among them.")

FIG4B_PARA = (
    "Figure 4b shows how the divergence between the disease focus of economic evaluations and the global burden of "
    f"disease changed between 2010 and 2023, the last year with GBD estimates. The KLD fell from {dot(F4['kld_2010'], 3)} "
    f"in 2010 to a low of {dot(F4['kld_min'], 3)} in {F4['kld_min_year']}, varied between 0·17 and 0·23 thereafter, and "
    f"was {dot(F4['kld_2023'], 3)} in 2023. In single-year comparisons, divergence was therefore similar in 2010 and 2023 "
    f"(+{dot(F4['chg_2010_2023']['observed'], 1)}%; +{dot(F4['chg_2010_2023_bias_adj'], 1)}% after adjustment for "
    "small-sample bias). Across the whole period, the publication-weighted mean annual KLD was "
    f"{dot(F4['weighted_mean'], 3)}, {abs(F4['weighted_vs_2010_pct']):.0f}% below the 2010 value, and summaries less "
    "dependent on single years showed a modest decline (−11·5% for a linear trend across all 14 years and −12·2% "
    "comparing 2010–12 with 2021–23). For the narrower set of 16 causes the decline was clearer (−15·4% between 2010 "
    "and 2023; appendix). Taken together, research showed no clear convergence towards burden between 2010 and 2023 in "
    "single-year comparisons, and at most a modest convergence across the period as a whole.")

FIG4C_PARA = (
    "Figure 4c compares the observed trend (black line) with two scenarios in which either the distribution of research "
    "or the distribution of DALYs is held at its 2010 level (green and purple lines, respectively). Had research "
    f"remained distributed as in 2010, changes in the burden of disease alone would have reduced divergence by "
    f"{abs(F4['chg_2010_2023']['research_fixed']):.0f}% by 2023; had burden remained as in 2010, changes in research alone "
    f"would have increased it by {F4['chg_2010_2023']['dalys_fixed']:.0f}%. The research distribution of 2010 was thus "
    "closer to the burden of 2023 than was the research published in 2023 (KLD 0·164 vs 0·226). Both scenarios moved "
    "in the same direction in every sensitivity analysis (research held at 2010, −21% to −40%; burden held at 2010, +20% "
    "to +39%). The scenarios are descriptive and not additive, but they suggest that whatever convergence occurred "
    "reflected shifts in the burden of disease towards causes that were already well researched, consistent with the "
    "epidemiological transition, rather than a reallocation of research towards causes with a growing share of DALYs.")

FIG4_CAPTION = "Figure 4. Does research align with disease burden? Research shares and trends in alignment over time"
FIG4_NOTE = (
    "Note: Base: 46,261 economic evaluations; standalone reviews excluded. 22 GBD level-2 causes. 4a. Each pair of dots "
    "shows one cause: its average annual share of publications divided by its average annual share of DALYs, 2010–2023, "
    "within LICs/LMICs or UMICs/HICs. 1× = research proportional to burden. Countries are grouped by the World Bank "
    "classification published in July of each year, for research and DALYs alike, within the same countries with at "
    "least one million people. Research: 2,363 LICs/LMICs and 20,404 UMICs/HICs publication–country counts with a cause "
    "in the set, each shared equally across its causes; years weighted equally. Burden: GBD 2023, all ages, both sexes. "
    "LICs/LMICs = low- and lower-middle-income countries; UMICs/HICs = upper-middle- and high-income. 4b–c. "
    "Kullback–Leibler divergence (KLD) of research shares from global DALY shares (GBD 2023, IHME Global) over the 22 "
    "causes; one link per study per cause; annual, unsmoothed; 0 = research shares equal burden shares. Links: "
    f"{f0(F4['links_2010'])} (2010) to {f0(F4['links_2023'])} (2023). 4c shows KLD scenarios, not an additive split. "
    f"Weighted mean: publication-weighted mean annual KLD, 2010–2023 = {F4['weighted_mean']:.4f}. Each year is weighted "
    "by the number of unique evaluations contributing to that cause set; study–cause links are not the weights.")

# ------------------------------------------------------------------ edits: (paragraph context, old, new)
EDITS = [
    # Summary (follows the body: Figure 2b / Figure 3 sentences on evaluations)
    ("about half published from 2020 onwards", "49.9% of publications naming a country",
     f"{K['top3_pct']}% of economic evaluations naming a country"),
    ("about half published from 2020 onwards", "(21% of publications with a GBD cause)",
     "(21% of economic evaluations with a GBD cause)"),
    # Figure 2a paragraph (all publications)
    ("The production rate of health economic evidence", "XX percent of all publications in the map were",
     f"Half of all publications in the map ({dot(K['all_2020_on_pct'], 1)}%; {f0(K['all_2020_on'])} of "
     f"{f0(K['n_all'])}) were"),
    # Figure 2 note (v7)
    ("Its 3,447 studies are included in all other totals", "Note: Note: 2a.",
     "Note: Base: HEE v3b, 56,349 studies; 2b and 2c: 46,261 economic evaluations (standalone reviews excluded). 2a."),
    ("Its 3,447 studies are included in all other totals", FIG2B_NOTE_OLD, FIG2B_NOTE_NEW),
    # Figure 2b paragraph (evaluations)
    ("named one or more countries as the focus", "34,065 (74%)",
     f"{f0(K['eval_naming_country'])} ({K['eval_naming_country_pct']:.0f}%)"),
    ("named one or more countries as the focus", "One hundred eighty-nine of the world’s 204 countries or territories were",
     "One hundred eighty-seven countries and territories were"),
    ("named one or more countries as the focus", "49·9% of the publications that name a country",
     f"{dot(K['top3_pct'], 1)}% of the economic evaluations that name a country"),
    ("named one or more countries as the focus", "for 59·1%", f"for {dot(K['top5_pct'], 1)}%"),
    ("named one or more countries as the focus", "for 71·5%", f"for {dot(K['top10_pct'], 1)}%"),
    # Figure 3 paragraph (evaluations)
    ("for LLMs to assign a Global Burden of Disease cause", "47,113 economic evaluations (83·6%)",
     f"{f0(ST['disease'])} economic evaluations ({dot(K['eval_gbd_disease_pct'], 1)}%)"),
    ("for LLMs to assign a Global Burden of Disease cause", "(5,307)", f"({f0(ST['no_specific_disease'])})"),
    ("for LLMs to assign a Global Burden of Disease cause", "(2,476)", f"({f0(ST['risk_factor_only'])})"),
    ("for LLMs to assign a Global Burden of Disease cause", "(1,380)", f"({f0(ST['disease_unattributable'])})"),
    ("for LLMs to assign a Global Burden of Disease cause", "could not be coded (97)",
     f"could not be coded ({ST['none_coded'] + ST['not_coded']})"),
    ("for LLMs to assign a Global Burden of Disease cause",
     "Figure 3a shows that neoplasms (10,112), cardiovascular diseases (5,050), and XX (XX) are the most targeted diseases.",
     "Among single-country evaluations coded to a disease (Figure 3a), neoplasms (6,167), cardiovascular diseases "
     "(2,958), and diabetes and kidney diseases (2,151) are the most targeted causes."),
    # Figure 3 note: stray text
    ("economic evaluations delivered in a single country. 3a–3b", "Note: A single \"Base:\" 32,074", "Note: Base: 32,074"),
    # Figure 3d paragraph (single-country evaluations, income at publication)
    ("Pharmaceuticals (Figure 3d) were the most common intervention",
     "15% of publications in low-income settings, 26% on lower-middle-income settings, 42% on upper-middle-income "
     "settings—with XX studies in China—and 31% on high-income settings",
     "15% of evaluations in low-income settings, 27% in lower-middle-income settings, 43% in upper-middle-income "
     f"settings—with {f0(K['pharma_china_eval'])} evaluations in China—and 30% in high-income settings"),
    # Figure 4 paragraphs
    ("Figure 4 compares economic evaluations published between", "published between 2010-2025",
     "published between 2010 and 2023"),
    # authorship, funders, open access (all publications; v3b, replacing values on the interim 56,373 base)
    ("Finally, we present findings on authorship", "(20,999/21,937)", "(20,997/21,935)"),
    ("Finally, we present findings on authorship", "(41,801)", f"({f0(N['no_funder'])})"),
    ("Finally, we present findings on authorship", "Among the 14,572", f"Among the {f0(N['funder_recorded'])}"),
    ("Finally, we present findings on authorship", "Of the 48,796 publications", f"Of the {f0(K['oa_known'])} publications"),
    ("Finally, we present findings on authorship", "32,229 (66.0%)", f"{f0(K['oa_free'])} ({K['oa_free_pct']}%)"),
    ("Finally, we present findings on authorship", "(XX% versus XX%)", f"({K['oa_lo']}% versus {K['oa_hi']}%)"),
    # Discussion: synthesis candidates (all publications)
    ("In some areas the evidence is already sufficient",
     "2,612 vaccine evaluations from 155 countries; 713 on tuberculosis from 84,285; 56 on malaria from 715; and 91 "
     "mentioning human papillomavirus",
     f"{f0(K['synth_vaccines']['publications'])} vaccine evaluations from {K['synth_vaccines']['countries']} countries; "
     f"{K['synth_tb_single_l3']['publications']} on tuberculosis from {K['synth_tb_single_l3']['countries']}; "
     f"{K['synth_malaria_single_l3']['publications']} on malaria from {K['synth_malaria_single_l3']['countries']}; and "
     f"{K['synth_hpv_mention']['publications']} mentioning human papillomavirus from {K['synth_hpv_mention']['countries']}"),
    # Limitations
    ("For resource feasibility", "600,000 plus articles", "more than 700,000 records (736,156)"),
    ("Income-group comparisons are descriptive",
     "We compared publications from 2010 to 2026 with disease burden in a single year, 2023.",
     "Country-level comparisons set publications from 2010 to 2026 against disease burden in a single year, 2023; "
     "Figure 4 compares annual research and burden shares from 2010 to 2023."),
]

# whole-paragraph rewrites (Figure 4b, 4c): (context, new text)
REWRITES = [
    ("Figure 4b shows that the alignment", FIG4B_PARA),
    ("Figure 4c tests whether changes over time", FIG4C_PARA),
]

# insert-at-end of paragraph: (context, after, new)
INSERTS = [
    ("Its 3,447 studies are included in all other totals", "so shares may not add to 100%.",
     " Percentages are rounded to the nearest whole number; changes in 2d are differences between the rounded shares."),
]

# new paragraphs: (paragraph to follow, template paragraph for formatting, text)
NEW_PARAS = [
    ("Finally, we sought to measure whether research meets need", "Finally, we sought to measure whether research meets need",
     KLD_METHODS),
    ("Figure 4 compares economic evaluations published between", "Figure 3. Context shapes the focus", FIG4_CAPTION),
    ("Figure 4. Does research align", "economic evaluations delivered in a single country. 3a–3b", FIG4_NOTE),
]

# comments: (context, anchor, text)
C_BASE = ("Base switched to economic evaluations only (46,261), to match Figure {f} (owner, 3 Dec 2026). "
          "Values: scripts/manuscript_numbers_dec03_v1.py.")
COMMENTS = [
    ("about half published from 2020 onwards", f"{K['top3_pct']}% of economic evaluations naming a country",
     "Summary follows the body (Figure 2b sentence, now on evaluations). On all 56,349 publications this is 49.9%."),
    ("named one or more countries as the focus", f"{f0(K['eval_naming_country'])} ({K['eval_naming_country_pct']:.0f}%)",
     C_BASE.format(f="2b") + " Count = evaluations naming at least one specific country, as in Figure 2b "
     f"(33,348). Counting regional/global scope as well gives {f0(K['eval_geo_scope_not_none'])} "
     f"({K['eval_geo_scope_not_none_pct']}%)."),
    ("named one or more countries as the focus", "One hundred eighty-seven countries and territories were",
     "Figure 2b shows 187 countries and territories. Some (eg, Puerto Rico, Greenland, French Guiana) are not among "
     "GBD's 204 locations, so 'of the world's 204' was removed. Eritrea and Mauritius remain the only countries with "
     "over one million people and no economic evaluation."),
    ("for LLMs to assign a Global Burden of Disease cause", f"{f0(ST['disease'])} economic evaluations",
     C_BASE.format(f="3") + " The previous values (47,113 etc.) were on all publications of an interim base (56,373). "
     "The 'African Region 80%, 16–41% elsewhere' sentence (appendix figure, all publications) is unchanged; on v3b "
     "the range is 16–39% (held at the owner's request on 1 Dec)."),
    ("for LLMs to assign a Global Burden of Disease cause", "Among single-country evaluations coded to a disease",
     "These are Figure 3a's numbers (27,465 single-country disease-coded evaluations). Across all 39,606 "
     "disease-coded evaluations: neoplasms 8,458, cardiovascular 4,285, respiratory infections and TB 2,800."),
    ("Pharmaceuticals (Figure 3d) were the most common intervention", "15% of evaluations in low-income settings",
     C_BASE.format(f="3d") + " Single-country evaluations, income at publication (32,074; pharmaceuticals 10,271). "
     "China: 1,518 of the 2,639 upper-middle-income pharmaceutical evaluations (58%)."),
    ("Figure 4 compares economic evaluations published between", "published between 2010 and 2023",
     "Figure 4 covers 2010–2023 (last GBD year), evaluations only, 22 causes. The 4a statements below still hold on the "
     "current ratios (closest to 1: substance use 1.07, respiratory infections & TB 1.08, enteric 0.90 in LICs/LMICs; "
     "maternal & neonatal 0.93, chronic respiratory 0.84 in UMICs/HICs; all injuries < 1 in both)."),
    ("Geographically, research is also uneven", "4·3 times",
     "Not changed: these country ratios use all 56,349 publications, current income groups and 2023 burden (Methods, "
     "Appendix figure), not Figure 4a. Values verified on v3b (4.32, 0.17, 0.16, 0.57; India, China, Nigeria; North "
     "Korea, Angola, Yemen). Switch to evaluations only if this paragraph should match Figure 4."),
    ("Figure 4b shows how the divergence", "Figure 4b shows how the divergence",
     "Rewritten for the main Figure 4 (22 causes, weighted line), following the agreed reading in "
     "methods/figure4_sensitivity_v1.md section 6. A publication bootstrap is being run separately; add its interval "
     "for the 2010–2023 change here if it is used."),
    ("Figure 4c compares the observed trend", "Figure 4c compares the observed trend",
     "Rewritten: the earlier text said divergence fell and the observed line follows the research-fixed scenario, "
     "which no longer holds for 22 causes (observed +1.2%). Scenario values: research fixed −26.3%, DALYs fixed "
     "+34.4% (2010–2023); ranges across sensitivities from figure4_sensitivity_v1.md."),
    ("To assess whether the disease focus of economic evaluations moved", "following an approach applied to health",
     "Suggested Methods paragraph (new). Ref 12 (Schmallenbach et al.) is cited only as the method source; adjust as "
     "you prefer. The appendix should carry the sensitivity table (figure4_sensitivity_v1.md) and the 16-cause figure."),
    ("Figure 4. Does research align", "Figure 4. Does research align",
     "Caption and note from the current main figure (exports/figure4_v1/figure4_styled_22causes_weighted). The figure "
     "image still carries a 'DRAFT' label in its header."),
    ("Finally, we present findings on authorship", "(20,997/21,935)",
     "Values in this paragraph were on an interim base (56,373); now v3b (56,349), all publications."),
    ("Finally, we present findings on authorship", f"({K['oa_lo']}% versus {K['oa_hi']}%)",
     "Single-country publications with known open-access status, income at publication: low- and lower-middle-income "
     "(1,948/2,399) versus upper-middle- and high-income (18,823/27,455)."),
    ("Finally, we present findings on authorship", f"Among the {f0(N['funder_recorded'])}",
     "Funder types are missing from this text. CLAUDE.md: the manuscript should show funders by type (SME request, "
     "1 Dec). Suggested sentence (v3b): 'Grouped by sector, 60.6% of publications with a recorded funder named a "
     "government or multilateral funder, 32.1% an academic or non-profit funder and 20.3% a private company; companies "
     "were credited on 27.0% of funded single-country publications on high-income settings but 3.7% on low-income "
     "settings, where academic and non-profit funders appeared on 61.9%.'"),
    ("In some areas the evidence is already sufficient", f"{f0(K['synth_vaccines']['publications'])} vaccine evaluations",
     "The previous numbers were garbled ('84,285; 56 on malaria from 715; and 91'). v3b values, all publications "
     "(as 1 Dec): TB and malaria = publications whose single level-3 cause is TB / malaria."),
    ("For resource feasibility", "more than 700,000 records (736,156)",
     "1,154,050 unique records − 417,894 screened = 736,156 not read by the LLM."),
]


def replace_robust(doc, ctx, old, new):
    """doc.replace, or, if `old` spans several tracked-change wrappers, delete it piece by piece (one piece per
    wrapper, last piece first so earlier offsets stay valid) and put `new` in with the last piece."""
    try:
        doc.replace(ctx, old, new)
        return
    except ValueError as e:
        if "different parents" not in str(e):
            raise
    p = doc.find_p(ctx)
    chars, text = doc._chars(p)
    assert text.count(old) == 1, (old[:60], text.count(old))
    s0 = text.index(old)
    groups = []
    for i in range(s0, s0 + len(old)):
        par = chars[i][0].getparent()
        if groups and groups[-1][0] is par:
            groups[-1][2] = i + 1
        else:
            groups.append([par, i, i + 1])
    for gi, (_, a, b) in reversed(list(enumerate(groups))):
        piece = text[a:b]
        nth = sum(1 for j in range(len(text)) if text.startswith(piece, j) and j < a)
        doc.replace(p, piece, new if gi == len(groups) - 1 else "", nth=nth)
    doc.log.append(("replace_split", old[:40], len(groups)))


def new_paragraph(doc, after_ctx, template_ctx, text):
    """Insert a tracked new paragraph after the paragraph containing after_ctx, formatted like template_ctx."""
    after, tmpl = doc.find_p(after_ctx), doc.find_p(template_ctx)
    stamp = lambda: {q("id"): doc._id(), q("author"): doc.author, q("date"): doc.date}  # noqa: E731
    p = etree.Element(q("p"))
    tppr = tmpl.find(q("pPr"))
    ppr = copy.deepcopy(tppr) if tppr is not None else etree.Element(q("pPr"))
    for e in list(ppr):
        if e.tag in (q("rPr"), q("sectPr"), q("pPrChange")):
            ppr.remove(e)
    rpr_mark = etree.SubElement(ppr, q("rPr"))
    rpr_mark.append(etree.Element(q("ins"), stamp()))
    p.append(ppr)
    runs = [r for r in tmpl.iter(q("r")) if r.find(q("t")) is not None]
    longest = max(runs, key=lambda r: len("".join(t.text or "" for t in r.findall(q("t"))))) if runs else None
    ins = etree.SubElement(p, q("ins"), stamp())
    r = etree.SubElement(ins, q("r"))
    if longest is not None and longest.find(q("rPr")) is not None:
        rp = copy.deepcopy(longest.find(q("rPr")))
        for e in list(rp):
            if e.tag in (q("ins"), q("del"), q("rPrChange")):
                rp.remove(e)
        r.append(rp)
    t = etree.SubElement(r, q("t"))
    t.text = text
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    after.addnext(p)
    doc.log.append(("new_paragraph", after_ctx, text[:60]))


def main():
    if WORK.exists():
        shutil.rmtree(WORK)
    zipfile.ZipFile(SRC).extractall(WORK)
    subprocess.run([sys.executable, str(SKILL / "scripts" / "merge_runs.py"), str(WORK)], check=True, capture_output=True)
    doc = Doc(WORK / "word" / "document.xml", AUTHOR)
    for ctx, old, new in EDITS:
        replace_robust(doc, ctx, old, new)
    for ctx, new in REWRITES:
        p = doc.find_p(ctx)
        replace_robust(doc, ctx, doc.text(p).rstrip(), new)
    for ctx, after, new in INSERTS:
        doc.insert_after(ctx, after, new)
    for after_ctx, tmpl_ctx, text in NEW_PARAS:
        new_paragraph(doc, after_ctx, tmpl_ctx, text)
    doc.save()
    for ctx, anchor, text in COMMENTS:
        doc.comment(str(WORK), [sys.executable, str(SKILL / "scripts" / "comment.py")], ctx, anchor, text)
    doc.save()
    if DST.exists():
        sys.exit(f"{DST.name} exists; not overwriting")
    with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(WORK.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(WORK).as_posix())
    print(f"{DST.name}: {len(EDITS)} replacements, {len(REWRITES)} paragraph rewrites, {len(INSERTS)} insertions, "
          f"{len(NEW_PARAS)} new paragraphs, {len(COMMENTS)} comments")


if __name__ == "__main__":
    main()
