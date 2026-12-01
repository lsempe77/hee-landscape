"""Update the 30 Nov 2026 manuscript and appendix to the HEE v3b base (56,349) as tracked changes (1 Dec 2026).

Works on copies, never the originals:
  data/data/HEE_manuscript-Dec-01-2026-v3b.docx            (copy of HEE_manuscript-Nov-30-2026.docx)
  data/data/Appendix-HEE-manuscript-12-01-2026-v3b.docx    (copy of Appendix-HEE-manuscript-11-30-2026.docx)
Every new value comes from scripts/manuscript_numbers_v3b.py, hee_country_base_v3.py or key_numbers_manuscript_v1.py
run with HEE_BASE=v3b; each was first checked to reproduce the draft's printed value on v3. Values that could not be
reproduced on v3, figures and image tables get a comment instead. methods/sense_check_v3b.md.

    python scripts/update_manuscript_v3b.py
"""
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from docx_track_changes_v1 import Doc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DD = ROOT / "data" / "data"
SKILL = Path(sys.argv[1]) if len(sys.argv) > 1 else None   # docx skill folder (merge_runs.py, comment.py)
WORK = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "exports" / "manuscript_v3b" / "work"
AUTHOR = "Claude (HEE v3b update)"
N = json.loads((ROOT / "exports" / "manuscript_v3b" / "numbers_v3b.json").read_text(encoding="utf-8"))
INC = ["Low income", "Lower middle income", "Upper middle income", "High income"]
f0 = lambda x: f"{x:,}"

SENSE = ("the 1 Dec 2026 sense check (3,549 publications excluded: eligibility not confirmed at extraction 2,245, "
         "no usable evaluation type 69, cost-minimisation / budget impact / cost of illness 1,235)")
REGEN = "This image still shows the v3 data (59,898 publications); it needs regenerating on v3b (56,349) after " + SENSE + "."
RECALL = ("Recall and precision were estimated on the labelled records before the sense check and were not "
          "re-estimated. The sense check removed 3,549 publications the map had held, so these estimates may need a note.")

t1 = "; ".join(
    f"{g}: {f0(N['by_income'][g]['n'])} ({N['by_income'][g]['pct_of']}%), QALY/DALY {N['by_income'][g]['generic_pct']}%, "
    f"CUA {N['by_income'][g]['cua_pct']}%, pharma {N['by_income'][g]['pharma_pct']}%, local author "
    f"{N['by_income'][g]['local_pct']}%, open access {N['by_income'][g]['oa_pct']}%, funder {N['by_income'][g]['funded_pct']}%, "
    f"{N['country_by_income'][g]['per_10m']} per 10 million, research/burden {N['country_by_income'][g]['ratio']}"
    for g in INC)

MS = [  # (paragraph context, old, new)
    ("about half published from 2020 onwards", "59,898 publications, including 49,810 original",
     "56,349 publications, including 46,261 original"),
    ("about half published from 2020 onwards", "49.6%", "49.9%"),
    ("about half published from 2020 onwards", "70.5%", "70.2%"),
    ("To our knowledge, this is the first global map", "59,898", "56,349"),
    ("The searches returned 1,625,938", "the map holds 59,898 publications.",
     "59,898 publications remained. A sense check then excluded 3,549 of them: 2,245 whose eligibility the check at "
     "extraction had not confirmed, 69 with no usable evaluation type and 1,235 of types outside our criteria "
     "(cost-minimisation, budget impact or cost of illness). The map holds 56,349 publications."),
    ("are published full economic evaluations", "Of 59,898 publications, 49,810 (83.2%)",
     "Of 56,349 publications, 46,261 (82.1%)"),
    ("are published full economic evaluations", "10,088 publications (16.8%)", "10,088 publications (17.9%)"),
    ("are published full economic evaluations", "Among the 49,810 original", "Among the 46,261 original"),
    ("are published full economic evaluations", "39.1%", "42.0%"),
    ("are published full economic evaluations", "30.8%", "31.4%"),
    ("are published full economic evaluations", "19.3%", "20.6%"),
    ("are published full economic evaluations", "5.8%", "5.9%"),
    ("are published full economic evaluations", "The remainder identified as health economic evaluations but could not be "
     "classified by type based on information in the title and abstract (5.1%). ", ""),
    ("are published full economic evaluations", "from 35% of those published in 2010 to 43% in 2025",
     "from 37% of those published in 2010 to 46% in 2025"),
    ("named one or more countries", "71.9%", "73.6%"),
    ("named one or more countries", "One hundred ninety-one", "One hundred eighty-nine"),
    ("named one or more countries", "49.6%", "49.9%"),
    ("named one or more countries", "58.7%", "59.1%"),
    ("named one or more countries", "71.3%", "71.5%"),
    ("Grouping single-country publications", "26,845 of 36,323 classified publications",
     "25,637 of 34,706 classified publications"),
    ("Grouping single-country publications", "733 (2.0%)", "695 (2.0%)"),
    ("Grouping single-country publications", "2,143 (5.9%)", "2,030 (5.8%)"),
    ("Grouping single-country publications", "6,602 (18.2%)", "6,344 (18.3%)"),
    ("Grouping single-country publications", "had 219 publication", "had 209 publication"),
    ("Grouping single-country publications", "9 in lower-middle-income and 25 in upper",
     "8 in lower-middle-income and 24 in upper"),
    ("Set against disease burden", "upper-middle-income countries 0.56", "upper-middle-income countries 0.57"),
    ("Country-level columns use current income", "41,569", "39,772"),
    ("Country-level columns use current income", "36,323 single-country publications (nine have",
     "34,706 single-country publications (seven have"),
    ("Pharmaceuticals were the most common", "32.0%", "32.3%"),
    ("Pharmaceuticals were the most common", "14.7%", "15.1%"),
    ("Pharmaceuticals were the most common", "25.7%", "25.9%"),
    ("Pharmaceuticals were the most common", "42.0%", "42.4%"),
    ("Pharmaceuticals were the most common", "30.5%", "30.7%"),
    ("About a third of all publications", "(34.0%)", "(36.1%)"),
    ("About a third of all publications", "(16%)", "(17%)"),
    ("About a third of all publications", "42.0% of publications on high-income settings, 39.8%",
     "43.9% of publications on high-income settings, 41.3%"),
    ("About a third of all publications", "18.7% on lower-middle-income settings and 5.9%",
     "19.7% on lower-middle-income settings and 6.2%"),
    ("About a third of all publications", "0.7%, 4.7%, 16.8% and 29.7%", "0.8%, 4.8%, 17.7% and 31.2%"),
    ("Titles and abstracts were specific enough", "49,681 publications (82.9%)", "47,096 publications (83.6%)"),
    ("Titles and abstracts were specific enough", "(6,024)", "(5,304)"),
    ("Titles and abstracts were specific enough", "(2,610)", "(2,475)"),
    ("Titles and abstracts were specific enough", "(1,483)", "(1,377)"),
    ("Titles and abstracts were specific enough", "for 100 the coding", "for 97 the coding"),
    ("Titles and abstracts were specific enough",
     "(10,554 publications), cardiovascular diseases (5,338), diabetes and kidney diseases (3,544), respiratory "
     "infections and tuberculosis (3,520), other non-communicable diseases (3,508) and digestive diseases (3,270)",
     "(10,108 publications), cardiovascular diseases (5,048), diabetes and kidney diseases (3,324), other "
     "non-communicable diseases (3,317), respiratory infections and tuberculosis (3,274) and digestive diseases (3,102)"),
    ("Titles and abstracts were specific enough", "accounted for 79%", "accounted for 80%"),
    ("The topic model sorted", "15.2%", "15.1%"),
    ("The topic model sorted", "31,080", "29,692"),
    ("Dementia and Alzheimer disease", "(95.9% of 390 publications), opioids and naloxone (95.7% of 162) and weight "
     "and physical activity (94.8% of 174)", "(96.0% of 372 publications), opioids and naloxone (95.6% of 160) and "
     "weight and physical activity (95.3% of 171)"),
    ("Dementia and Alzheimer disease", "(86.7% of 241), malaria and dengue (83.0% of 411) and tuberculosis (68.7% of 485)",
     "(87.6% of 226), malaria and dengue (82.5% of 394) and tuberculosis (68.5% of 467)"),
    ("Bars show the share of each topic", "31,080", "29,692"),
    ("Most publications on a single country",
     "70.5% in low-income settings (461/654), 81.6% in lower-middle-income settings (1,438/1,762), 95.3% in "
     "upper-middle-income settings (4,691/4,922) and 95.7% in high-income settings (21,902/22,881)",
     "70.2% in low-income settings (439/625), 81.4% in lower-middle-income settings (1,367/1,680), 95.4% in "
     "upper-middle-income settings (4,525/4,742) and 95.7% in high-income settings (20,997/21,935)"),
    ("Funding is hard to trace", "(44,744)", "(41,779)"),
    ("Funding is hard to trace", "Among the 15,154", "Among the 14,570"),
    ("Funding is hard to trace", "17.9%", "18.3%"),
    ("Funding is hard to trace", "23.0% in low-income and 18.8%", "24.6% in low-income and 19.2%"),
    ("Funding is hard to trace", "34.4%, 27.6%, 25.8% and 29.1%", "35.1%, 28.7%, 26.1% and 29.4%"),
    ("with a known open-access status, as recorded", "51,655", "48,774"),
    ("with a known open-access status, as recorded", "34,180 (66.2%)", "32,218 (66.1%)"),
    ("with a known open-access status, as recorded",
     "85.4% in low-income settings (568/665), 79.7% in lower-middle-income settings (1,477/1,854), 73.9% in "
     "upper-middle-income settings (3,757/5,084) and 67.6% in high-income settings (15,922/23,555)",
     "85.2% in low-income settings (540/634), 79.8% in lower-middle-income settings (1,408/1,765), 73.8% in "
     "upper-middle-income settings (3,613/4,893) and 67.4% in high-income settings (15,210/22,562)"),
    ("Several causes received less research", "0.33 and 0.11", "0.34 and 0.10"),
    ("Several causes received less research", "mental disorders 0.74 and 0.31", "mental disorders 0.75 and 0.31"),
    ("Several causes received less research", "(0.65 and 0.43)", "(0.66 and 0.44)"),
    ("Several causes received less research", "enteric infections 0.76", "enteric infections 0.77"),
    ("Each dot shows a GBD level-2", "24,525", "23,505"),
    ("Each dot shows a GBD level-2", "9,415", "9,087"),
    ("This map brings together", "59,898", "56,349"),
    ("Our findings extend earlier", "(25% of original evaluations)", "(27% of original evaluations)"),
    ("Our findings extend earlier", "here (39%)", "here (42%)"),
    ("We treat the ratio of research", "4.04", "4.02"),
    ("In some areas the evidence",
     "2,736 evaluations of vaccines from 155 countries, 740 on tuberculosis from 85, 301 on malaria from 57 and 741",
     "2,610 evaluations of vaccines from 155 countries, 713 on tuberculosis from 84, 285 on malaria from 56 and 715"),
    ("Income-group comparisons are descriptive", "Nine single-country publications", "Seven single-country publications"),
]
# Funder types (restored 1 Dec 2026 at the SME's request; scripts/classify_funder_types_v4.py, HEE_BASE=v3b)
FT = json.loads((ROOT / "exports" / "manuscript_v3b" / "funder_types_summary_v3b.json").read_text(encoding="utf-8"))
FTI = FT["by_income"]
FT_TYPES = ["Government and multilateral", "Academic and non-profit", "Private companies", "Unclassified"]
MS.append(("Funding is hard to trace", "We did not code funders by type (government, non-profit or industry).",
           f"Grouped by sector, {FT['all']['Government and multilateral %']}% of publications with a recorded funder "
           f"named a government or multilateral funder, {FT['all']['Academic and non-profit %']}% an academic or "
           f"non-profit funder and {FT['all']['Private companies %']}% a private company; a publication can name "
           f"several types, and {FT['all']['Unclassified %']}% named a funder that could not be classified. Companies "
           f"were credited on {FTI['High income']['Private companies %']}% of funded single-country publications on "
           f"high-income settings but {FTI['Low income']['Private companies %']}% on low-income settings, where academic "
           f"and non-profit funders, chiefly the Gates Foundation, appeared on {FTI['Low income']['Academic and non-profit %']}%."))
MS_INSERT = [
    ("Bibliographic data and funders were derived", "directly from CrossRef, OpenAlex and PubMed.",
     " We grouped funder names by sector, following the OECD Frascati sectors, into government and multilateral, "
     "academic and non-profit (including universities, university hospitals, foundations and charities) and private "
     "companies, with keyword rules checked by hand for the most frequent names (Appendix B)."),
    ("From each title and abstract, GLM", "and added those it judged eligible.",
     " After extraction, a sense check excluded publications whose eligibility the check could not confirm, that had "
     "no usable evaluation type, or whose type falls outside our criteria (cost-minimisation, budget impact and "
     "cost-of-illness analyses)."),
]
MS_COMMENTS = [  # (paragraph context, anchor, comment)
    ("about half published from 2020 onwards", "90.1% (95% CI 85.6–94.1)", RECALL),
    ("Titles and abstracts were specific enough", "16–41%",
     "Not changed. Recomputed with the map's region rule this range is 16–39% on both v3 and v3b (the draft's 41% "
     "could not be reproduced), and only the African Region changed (79% to 80%). Please check against the analysis code."),
    ("Funding is hard to trace", "18.3%",
     "Funder shares by income use the map's funder rule (scripts/funder_rule_v3.py). On v3 that rule gives NIHR 18.0% "
     "(high income) and Gates 23.8% / 19.1% (low / lower-middle income), against the draft's 17.9%, 23.0% and 18.8%, "
     "so the draft matched funder names slightly differently. The v3b values here use the map's rule."),
    ("Figure 1: Study selection", "Figure 1: Study selection",
     "This image still shows 59,898. Replace it with the v3b flow, which adds the sense-check box: "
     "docs/figures/fig_selection_v3b.png (or .svg) in the hee-landscape repo."),
    ("Figure 2: Health economic evidence at a glance", "Figure 2", REGEN),
    ("Figure 3: Health economic evidence by World Bank income", "Figure 3", REGEN),
    ("Table 1: Health economic evidence by World Bank income group", "Table 1",
     REGEN + " v3b values by income at publication: " + t1 + "."),
    ("Figure 4: Topical focus", "Figure 4", REGEN),
    ("Figure 5: Research share relative to disease burden", "Figure 5", REGEN),
]

APP = [
    ("Three results of the extraction drew questions", "28.1%", "26.4%"),
    ("Three results of the extraction drew questions", "Second, 135 reviews", "Second, 111 reviews"),
    ("Three results of the extraction drew questions", "(39%)", "(37%)"),
    ("Three results of the extraction drew questions", "(47%)", "(48%)"),
    ("Publications that were also in the first map", "82.9%", "83.6%"),
    ("All analyses are descriptive", "Nine of 36,332 single-country publications", "Seven of 34,713 single-country publications"),
    ("All analyses are descriptive", "seven on Ethiopia in 2025, one on French Guiana and one on Réunion",
     "six on Ethiopia in 2025 and one on French Guiana"),
    ("Research relative to burden uses publication", "41,569", "39,772"),
    ("Research relative to burden uses publication", "33,940", "32,592"),
    ("Research relative to burden uses publication", "24,525", "23,505"),
    ("Research relative to burden uses publication", "9,415", "9,087"),
    ("Intervention type is a primary category", "36,323", "34,706"),
    ("Intervention type is a primary category", "733, 2,143, 6,602 and 26,845", "695, 2,030, 6,344 and 25,637"),
    ("Regional classifications follow", "73%", "72%"),
    ("Figures 5 and 6 use original evaluations only",
     "9,008 United States, 14,415 national service or insurance, 8,181 etatist social insurance, 1,310 social "
     "insurance, 70 out-of-pocket-financed and 521",
     "8,562 United States, 13,692 national service or insurance, 7,859 etatist social insurance, 1,225 social "
     "insurance, 67 out-of-pocket-financed and 491"),
    ("Generic outcomes, pharmaceutical and funder-recorded", "36,135", "34,526"),
    ("Panel A: classified single-country", "41,557", "39,760"),
]
APP_INSERT = [
    ("The check removed 11,705", "then the lowest record number.",
     " Finally, a sense check excluded 3,549 publications: 2,245 whose eligibility the check had not confirmed, 69 with "
     "no usable evaluation type and 1,235 of types outside the criteria (cost-minimisation, budget impact or cost of "
     "illness). Each is counted once, under the first of these that applies; 56,349 publications remain."),
    ("All analyses are descriptive", "Every proportion uses an explicit counting base.",
     " Funder names recorded in Crossref were grouped by sector, following the OECD Frascati sectors, with keyword "
     "rules: government and multilateral (public research funders, ministries, agencies and multilateral bodies such as "
     "the WHO, the World Bank and the European Commission), academic and non-profit (universities, university "
     "hospitals, foundations, charities and societies) and private companies. The 400 most frequent names were checked "
     "by hand and public research funders whose names contain “foundation” or “fund” were moved to "
     "government. Names no rule matched are unclassified. A publication counts once for each type it has a funder of, "
     f"so shares overlap (Table E4). Of the {FT['all']['funded']:,} publications with a recorded funder, "
     f"{FT['all']['only unclassified']:,} ({100 * FT['all']['only unclassified'] / FT['all']['funded']:.1f}%) name only "
     "unclassified funders."),
]
E4_CAPTION = "Table E4. Funder types by World Bank income group at publication"
E4_ROWS = [["Income group at publication", "With a funder", "Government and multilateral", "Academic and non-profit",
            "Private companies", "Unclassified"],
           ["All publications with a funder"] + [f"{FT['all']['funded']:,}"] + [f"{FT['all'][t + ' %']}%" for t in FT_TYPES]] + [
          [g, f"{FTI[g]['funded']:,}"] + [f"{FTI[g][t + ' %']}%" for t in FT_TYPES] for g in INC]
RETAINED = ("This figure is retained from the 30 November v3 analysis and was not rebuilt on v3b (56,349 after "
            + SENSE + "). Re-run it, or note that it uses v3.")
APP_COMMENTS = [
    ("Publications that were also in the first map", "The 260 added publications",
     "Not recomputed: the per-publication hepatitis re-check counts are not in the data share. On v3b the hepatitis "
     "recode column holds 748 chronic, 181 prevention and 56 acute (v3: 790, 191, 57) across all publications."),
    ("On the 2164 human-labelled records, weighted", "90.1%", RECALL),
    ("Table 3: Records of the pooled search", "Table 3", REGEN + " Add a row for the sense check (−3,549; 56,349 included)."),
    ("Figure 1: Growth of health economic", "Figure 1", REGEN),
    ("Figure 2: Interventions evaluated", "Figure 2", REGEN),
    ("Figure 3: Consequences measured", "Figure 3", REGEN),
    ("Figure 4: Profile of health economic", "Figure 4", REGEN),
    ("Figure 5: Types of original economic", "Figure 5", REGEN),
    ("Figure 6: Evidence base of original", "Figure 6", REGEN),
    ("Retained from the 30 November analysis", "30,917", RETAINED),
    ("Retained 30 November system-type growth", "Retained 30 November", RETAINED),
    ("primary intervention categories sum to one", "36,135", RETAINED),
    ("Each outcome family is counted once per publication; families may overlap", "36,135", RETAINED),
    ("Income at publication", "Income at publication",
     "Funder recorded column: funder counts use the map's funder rule; on v3 it gives 1,703 and 7,800 for upper-middle and high income "
     "against the draft's 1,704 and 7,806."),
]
E1 = {g: [N["by_income"][g][k] for k in ("n", "orig", "aff", "oa_n", "funded")] for g in INC}
E2 = {g: N["country_by_income"][g]["pairs"] for g in INC}
SYSN = ["Private health system (United States)", "National health service or insurance", "Etatist social health insurance",
        "Social health insurance", "Out-of-pocket financed", "Donor financed"]
H1 = {g: [f0(N["by_system"][g]["n"])] + [f"{N['by_system'][g][k]}%" for k in
                                        ("generic_pct", "cua_pct", "pharma_pct", "local_pct", "oa_pct", "funded_pct")]
      for g in SYSN}
H2 = {g: [str(N["country_by_system"][g]["countries"]), f0(N["country_by_system"][g]["pairs"]),
          f"{N['country_by_system'][g]['per_10m']:.1f}", f"{N['country_by_system'][g]['ratio']:.2f}"] for g in SYSN}


def tables(doc):
    hits = 0
    def cell(header, label, col, new):
        nonlocal hits
        p = doc.cell_p(header, label, col)
        old = doc.text(p)
        if old.strip() != new:
            doc.replace(p, old.strip(), new)
            hits += 1
    for g in INC:
        for i, v in enumerate(E1[g]):
            cell("Income at publication", g, i + 1, f0(v))
        cell("Current income", g, 2, f0(E2[g]))
    # Table 11, counting bases (funder: the map's rule, as the main text; the draft's 15,172 used an older rule)
    for label, v in (("All publications in the map", N["n"]), ("Original full economic evaluations", 46261),
                     ("Single-country publications with a publication-year income group", N["single_classified"]),
                     ("Single-country publications with a topic and publication-year income group", N["topic_base"]),
                     ("Publications with a recorded funder", N["funder_recorded"]),
                     ("Publications with a known open-access status", 48774),
                     ("Publications with a GBD cause", N["gbd_disease_pubs"])):
        cell("Base", label, 1, f0(v))
    # H1 (8 columns) and H2 (5 columns) share the header "System type": address them by width
    for tbl_cols, rows in ((8, H1), (5, H2)):
        for tbl in doc.root.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tbl"):
            trs = tbl.findall("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tr")
            tcs = lambda tr: tr.findall("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tc")
            if not trs or len(tcs(trs[0])) != tbl_cols or doc.text(next(tcs(trs[0])[0].iter(
                    "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"))).strip() != "System type":
                continue
            for tr in trs[1:]:
                c = tcs(tr)
                label = doc.text(next(c[0].iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"))).strip()
                for i, v in enumerate(rows[label]):
                    p = next(c[i + 1].iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"))
                    old = doc.text(p).strip()
                    if old != v:
                        doc.replace(p, old, v)
                        hits += 1
    return hits


def add_table_e4(doc):
    """Tracked new caption + Table E4 after Table E3's note, copying Table E2's caption and table formatting."""
    import copy
    from docx_track_changes_v1 import q
    from lxml import etree
    find = lambda hdr: next(t for t in doc.root.iter(q("tbl")) if doc.text(next(t.iter(q("p")))).strip() == hdr)
    e2, e3 = find("Income at publication"), find("Current income")
    stamp = lambda: {q("id"): doc._id(), q("author"): doc.author, q("date"): doc.date}

    def fill(par, text):
        runs = par.findall(".//" + q("r"))
        rpr = runs[0].find(q("rPr")) if runs else None
        for r in par.findall(q("r")) + par.findall(q("ins")) + par.findall(q("del")) + par.findall(q("hyperlink")):
            par.remove(r)
        ppr = par.find(q("pPr"))
        if ppr is None:
            ppr = etree.SubElement(par, q("pPr"))
            par.insert(0, ppr)
        prpr = ppr.find(q("rPr"))
        if prpr is None:
            prpr = etree.SubElement(ppr, q("rPr"))
        for old in prpr.findall(q("ins")):
            prpr.remove(old)
        prpr.insert(0, etree.Element(q("ins"), stamp()))
        ins = etree.SubElement(par, q("ins"), stamp())
        r = etree.SubElement(ins, q("r"))
        if rpr is not None:
            r.append(copy.deepcopy(rpr))
        t = etree.SubElement(r, q("t"))
        t.text = text
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")

    cap = copy.deepcopy(e2.getprevious())
    fill(cap, E4_CAPTION)
    tbl = copy.deepcopy(e2)
    rows = tbl.findall(q("tr"))
    while len(rows) < len(E4_ROWS):
        rows[-1].addnext(copy.deepcopy(rows[-1]))
        rows = tbl.findall(q("tr"))
    for tr, vals in zip(rows, E4_ROWS):
        trpr = tr.find(q("trPr"))
        if trpr is None:
            trpr = etree.Element(q("trPr"))
            pre = tr.find(q("tblPrEx"))
            (pre.addnext if pre is not None else (lambda e: tr.insert(0, e)))(trpr)
        trpr.append(etree.Element(q("ins"), stamp()))
        for tc, v in zip(tr.findall(q("tc")), vals):
            ps = tc.findall(q("p"))
            for extra in ps[1:]:
                tc.remove(extra)
            fill(ps[0], v)
    for el in list(cap.iter(q("bookmarkStart"), q("bookmarkEnd"))) + list(tbl.iter(q("bookmarkStart"), q("bookmarkEnd"))):
        el.getparent().remove(el)  # copied bookmarks would duplicate ids
    anchor = e3.getnext()
    anchor.addnext(cap)
    cap.addnext(tbl)
    return len(rows)


def run(src, dst, edits, inserts, comments, do_tables):
    work = WORK / dst.stem
    if work.exists():
        shutil.rmtree(work)
    zipfile.ZipFile(src).extractall(work)
    subprocess.run([sys.executable, str(SKILL / "scripts" / "merge_runs.py"), str(work)], check=True, capture_output=True)
    doc = Doc(work / "word" / "document.xml", AUTHOR)
    for ctx, old, new in edits:
        doc.replace(ctx, old, new)
    for ctx, after, new in inserts:
        doc.insert_after(ctx, after, new)
    n_tab = tables(doc) if do_tables else 0
    if do_tables:
        print('Table E4 rows:', add_table_e4(doc))
    doc.save()
    for ctx, anchor, text in comments:
        doc.comment(str(work), [sys.executable, str(SKILL / "scripts" / "comment.py")], ctx, anchor, text)
    doc.save()
    if dst.exists():
        dst.unlink()
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(work.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(work).as_posix())
    print(f"{dst.name}: {len(edits)} replacements, {len(inserts)} insertions, {n_tab} table cells, {len(comments)} comments")


if __name__ == "__main__":
    run(DD / "HEE_manuscript-Nov-30-2026.docx", DD / "HEE_manuscript-Dec-01-2026-v3b.docx", MS, MS_INSERT, MS_COMMENTS, False)
    run(DD / "Appendix-HEE-manuscript-11-30-2026.docx", DD / "Appendix-HEE-manuscript-12-01-2026-v3b.docx", APP, APP_INSERT,
        APP_COMMENTS, True)
