"""Classify the v3 funder names into the four types the Overview funder card shows (keyword rules).

v1 (30 Nov 2026, HEE dataset v3; phase 4 of methods/data_update_v3_plan.md). The v2.1 card counts were a one-off
hand classification with no script; the owner chose a rule-based keyword classification for v3 (30 Nov 2026).

Types follow OECD Frascati sectors, as the v2.1 card: university hospitals sit with universities; other public
hospitals, health services and public research funders (NIH, NSFC, research councils, ministries, national
"science foundations") with government; multilateral agencies (WHO, World Bank, European Commission, ...) with
government. Companies are "Private companies". Foundations, charities, societies, associations and universities
are "Academic and non-profit". Names no rule matches are "Unclassified".

Base: eligible, non-duplicate publications whose `funders` field records a funder (scripts/funder_rule_v3.py),
names normalised as on the map (build_wellcome_analysis.funders_of; recorded self-funding = "Self-funded", classed
Unclassified, as it names no organisation). A publication counts once per type it has at least one funder of, so
type shares overlap. Keyword rules are approximate: check exports/data_v3_check/funder_types_v3.csv before reuse.

Writes exports/data_v3_check/funder_types_v3.csv (name, studies, type, rule) and prints the counts for
FUNDER_STUDIES / FUNDER_TYPE_COUNTS in docs/app.js.

    python scripts/classify_funder_types_v3.py
"""
import collections
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hee_paths_v3 as P  # noqa: E402
from build_wellcome_analysis import funders_of  # noqa: E402
from funder_rule_v3 import SELF_FUNDED, funder_names  # noqa: E402

GOV, ACAD, PRIV, UNCL = ("Government and multilateral", "Academic and non-profit", "Private companies",
                         "Unclassified")
TYPES = [GOV, ACAD, PRIV, UNCL]
OUT = P.ROOT / "exports" / "data_v3_check" / "funder_types_v3.csv"

# Exact names (the most frequent funders and abbreviations that keywords cannot place).
EXACT = {
    GOV: ["NIHR HTA Programme", "NIHR", "US NIH", "NSFC (China)", "NHMRC (Australia)", "UK MRC", "ZonMw",
          "HRC (New Zealand)", "Public Health Research programme", "Programme Grants for Applied Research",
          "Health Services and Delivery Research (HS&DR) Programme", "Health Services and Delivery Research Programme",
          "Health and Social Care Delivery Research (HSDR) Programme", "Horizon 2020", "Horizon 2020 Framework Programme",
          "Instituto de Salud Carlos III", "Conselho Nacional de Desenvolvimento Científico e Tecnológico",
          "Coordenação de Aperfeiçoamento de Pessoal de Nível Superior", "Bundesministerium für Bildung und Forschung",
          "Fogarty International Center", "Health and Medical Research Fund", "European Commission",
          "Netherlands Organisation for Health Research and Development", "Australian Research Council",
          "Economic and Social Research Council", "Japan Society for the Promotion of Science",
          "Medical Research Council", "Medical Research Future Fund", "Unitaid", "Gavi", "UNICEF", "UNAIDS",
          "Global Fund to Fight AIDS, Tuberculosis and Malaria", "European Research Council", "FAPESP",
          "Fundação de Amparo à Pesquisa do Estado de São Paulo", "Deutsche Forschungsgemeinschaft",
          "Swiss National Science Foundation", "Agence Nationale de la Recherche", "Vetenskapsrådet",
          "Forte", "Innovation Fund Denmark", "Research Council of Norway", "Academy of Finland",
          "Canadian Institutes of Health Research", "Patient-Centered Outcomes Research Institute"],
    ACAD: ["Gates Foundation", "Wellcome Trust", "Cancer Research UK", "British Heart Foundation",
           "Michael J. Fox Foundation", "Robert Wood Johnson Foundation", "Rockefeller Foundation",
           "Children's Investment Fund Foundation", "Arnold Ventures", "Movember", "Versus Arthritis",
           "Arthritis Research UK", "Diabetes UK", "Asthma UK", "Stroke Association", "Alzheimer's Society",
           "Kidney Research UK", "Bloomberg Philanthropies", "Open Society Foundations", "PATH",
           "Clinton Health Access Initiative", "Médecins Sans Frontières", "KWF Kankerbestrijding",
           "Dutch Cancer Society", "American Cancer Society", "American Heart Association"],
    PRIV: ["Pfizer", "AstraZeneca", "Gilead Sciences", "Medtronic", "Merck", "Bristol-Myers Squibb", "Novo Nordisk",
           "GlaxoSmithKline", "GSK", "Sanofi", "Novartis", "AbbVie", "Eli Lilly and Company", "Boehringer Ingelheim",
           "Amgen", "Roche", "Boston Scientific Corporation", "Edwards Lifesciences", "Merck Sharp and Dohme",
           "Bayer", "Genentech", "Janssen", "Johnson & Johnson", "Takeda", "Biogen", "Astellas", "Daiichi Sankyo",
           "Otsuka", "Eisai", "MSD", "Abbott", "Allergan", "Shire", "Celgene", "Regeneron", "Vertex",
           "Teva", "Ipsen", "Servier", "Lundbeck", "UCB", "Grifols", "CSL Behring", "Baxter", "Siemens Healthineers",
           "Philips", "Becton Dickinson", "Stryker", "Zimmer Biomet", "Smith & Nephew", "Abbott Laboratories",
           "Seqirus", "Moderna", "BioNTech", "Hologic", "Intuitive Surgical", "Illumina", "Qiagen", "Cepheid",
           "Kaiser Permanente", "Optum", "IQVIA"],
}
EXACT_TYPE = {name.casefold(): t for t, names in EXACT.items() for name in names}

# Keyword rules, tried in order; the first match wins.
COMPANY_PREFIX = (r"^(pfizer|sanofi|roche|f\. hoffmann|hoffmann|abbott|gsk|glaxo|glaxosmithkline|johnson|janssen|"
                  r"bristol|merck|msd|boston scientific|smith (and|&) nephew|ge healthcare|varian|biotronik|arthrex|"
                  r"medtronic|novartis|bayer|astrazeneca|astra zeneca|novo nordisk|lilly|eli lilly|boehringer|amgen|"
                  r"gilead|takeda|biogen|astellas|daiichi|otsuka|eisai|allergan|shire|celgene|regeneron|vertex|teva|"
                  r"ipsen|servier|lundbeck|ucb|grifols|csl|baxter|baxalta|siemens|philips|becton|bd|stryker|zimmer|"
                  r"seqirus|moderna|biontech|hologic|intuitive|illumina|qiagen|cepheid|abbvie|genentech|chugai|kyowa|"
                  r"mundipharma|menarini|chiesi|almirall|ferring|fresenius|b\. braun|cook medical|coloplast|convatec|"
                  r"dexcom|insulet|tandem|ypsomed|sandoz|mylan|viatris|sun pharma|cipla|dr\. reddy|lupin|zydus|biocon|"
                  r"organon|haleon|kenvue|perrigo|bausch|alcon|essilor|sonova|cochlear|oticon|demant|resmed|"
                  r"fisher & paykel|edwards|abiomed|lifescan|danone|nestl[eé]|unilever|emd serono|w\. l\. gore|achmea|"
                  r"microsoft|google|ibm|amazon|apple|viiv|biom[ée]rieux|biosense|celltrion|covidien|depuy|ethicon|"
                  r"exact sciences|genzyme|st\. jude medical|cardinal health|gedeon richter|lantheus|nuvasive|"
                  r"radius health|santen|shionogi|terumo|veridex|cilag|cordis|dentsply|beigene|atricure|avanos|avita)\b")
RULES = [
    (PRIV, COMPANY_PREFIX),
    # Public funders whose names the keywords below would miss or misplace.
    (GOV, r"forskningsr[åa]d|nationalfonds|fonds de (la )?recherche|fonds wetenschappelijk|chief scientist|"
          r"^region\b|innovate uk|kakenhi|rijksinstituut|bundesausschuss|administration\b|global affairs|"
          r"emergency plan for aids|pepfar|genome (canada|british columbia|quebec|alberta|ontario)|g[ée]nome qu[ée]bec|"
          r"alberta (innovates|health)|queensland health|\bprogramme\b|\bprogram\b|clinical trials partnership|"
          r"cooperation in science|cancer australia|chinese academy|academy of sciences|innovationsfonden|"
          r"grand challenges canada|landsting|kementerian|minist[eé]rio|generalitat|folkhälsomyndigheten|"
          r"grundforskningsfond|marie sk[łl]odowska|\bh2020\b|\bmitacs\b|nederlandse organisatie|"
          r"republic of china|key laborator|national laborator|ames laboratory|\bnhs\b|\bmrc\b|\binserm\b|\bcnrs\b|"
          r"\bisciii\b|\bconacyt\b|\bcolciencias\b|\bconicet\b|\bnwo\b|\bvinnova\b|\bformas\b|\bfwf\b|\bdfg\b|"
          r"\bbmbf\b|\bsnsf\b|\bsnf\b|\banr\b|\bphrc\b|\bahrq\b|\bpcori\b|\bhrsa\b|\bsamhsa\b|\bnimh\b|\bnci\b|"
          r"\bnhlbi\b|\bniaid\b|\bnida\b|\bniddk\b|\bnia\b|\bnichd\b|\bncats\b|\bnigms\b|\bniaaa\b|\bnimhd\b|"
          r"\bninr\b|\bnccih\b|\bveterans\b|\bbureau\b|\bembassy\b|\bgobierno\b|\bregierung\b|"
          r"^(who|nsf|jsps|fct|feder|anrs)$|^(nsw|act|vic|qld|sa|wa) ?health$|vichealth|"
          r"ministarstvo|ministerie|ministerstvo|regione\b|regionen\b|sairaanhoitopiiri|^helse |zorginstituut|"
          r"staatssekretariat|agentschap|myndigheten|direktoratet|direktion f[üu]r|departamento administrativo|"
          r"consejer[íi]a|junta de|caisse nationale|assistance publique|hospices civils|eusko jaurlaritza|"
          r"javna agencija|lembaga|insurance review|fondo de investigaci[óo]n|municipality|project of medicine|"
          r"key medical discipline|technology (achievements|promotion)|deutscher akademischer|deutsches zentrum"),
    # Universities and university hospitals.
    (ACAD, r"universit|universidad|universidade|università|universität|université|\bcollege\b|école|"
           r"\bschool of\b|\bacademy of medical sciences\b|\bfaculty\b|hochschule|polytechnic|\bkarolinska\b|"
           r"\bimperial\b|\binstitut pasteur\b|\bmedical cent(er|re)\b|\bumc\b|medical school|medisch centrum|"
           r"u[čc]en[íi] technick"),
    # Public "science foundations" and regional science and technology funds (before the foundation rule).
    (GOV, r"\bnatural science foundation\b|\bnational (natural )?science foundation\b|"
          r"\bpostdoctoral science foundation\b|\bscience foundation of\b|science and technology (program|plan|project|"
          r"department|commission|bureau|fund)|\bkey (research and development|r&d)\b|\bnational key\b|"
          r"\bfive-year plan\b|\bprovinc(e|ial)\b|\bmunicipal\b|\bcity\b|\bprefecture\b"),
    # Foundations, charities, societies and trial groups, even when registered as companies (Inc, Ltd).
    (ACAD, r"foundation|fundación|fundação|fondation|fondazione|stiftung|stichting|\btrust\b|charit|"
           r"\bsociety\b|\bassociation\b|\btrials group\b|^bmgf$|s[äa][äa]ti[öo]|stiftelsen|foreningen|"
           r"genootschap|s[äa]llskapet|krebshilfe|krebsliga|reumafonds|endowment|rotary|breakthrough t1d|"
           r"community jameel|elrha|beyondblue|surgeons|aospine|aids united|coalition for epidemic|"
           r"fysioterapeuter|bloodcenter|allergen"),
    # Companies.
    (PRIV, r"\b(inc|incorporated|ltd|limited|llc|l\.l\.c|plc|gmbh|ag|s\.?a\.?s?|s\.?p\.?a|b\.?v|n\.?v|co\.?|corp|"
           r"corporation|company|k\.?k|pty|oy|ab|a/s|srl|s\.r\.l|lp|llp)\b\.?$"),
    (PRIV, r"\bpharma\b|pharmaceutical|therapeutics|biotech|bioscience|biologics|healthcare (inc|ltd)|"
           r"medical devices|diagnostics|consulting|consultants|insurance company|\bholdings?\b|"
           r"\bindustr(y|ies)\b"),
    # Public research funders, agencies, ministries and multilaterals.
    (GOV, r"\bministr|\bminister\b|\bdepartment of\b|\bdepartment for\b|\bgovernment\b|\bfederal\b|\bstate of\b|"
          r"\bcommonwealth\b|\bagency\b|\bagence\b|\bagencia\b|\bauthority\b|\bcommission\b|\bcouncil\b|"
          r"\bnational institutes? (of|for|on)\b|\binstitutes? of health\b|\bnih\b|\bnihr\b|"
          r"\bhealth service\b|\bpublic health\b|\bcenters? for disease control\b|\bcentres? for disease\b|"
          r"\bcdc\b|\bworld health organi[sz]ation\b|\bworld bank\b|\bunited nations\b|\bun\b|\bunicef\b|"
          r"\bunaids\b|\busaid\b|\bunited states agency\b|\beuropean (union|commission|research)\b|\bhorizon\b|"
          r"\bseventh framework\b|\bfp7\b|\binterreg\b|\bnational cancer institute\b|\bnational heart\b|"
          r"\bva\b|\bmedicare\b|\bmedicaid\b|\bfood and drug\b|\bfda\b|\bhealth canada\b|\bsecretar[iy]a\b|"
          r"\bsecretariat\b|\bconselho\b|\bconsejo\b|\bconsiglio\b|\bfapesp\b|\bfapemig\b|\bfundação de amparo\b|"
          r"\bcnpq\b|\bcapes\b|\binstituto de salud\b|\bbundesministerium\b|\bministerio\b|\bministère\b|"
          r"\bministero\b|\bdirectorate\b|\bregional health\b|\bhealth board\b|\bhealth region\b|\bcounty\b|"
          r"\bdistrict\b|\bresearch fund\b|\bnational research foundation\b|\bresearch council\b|\bzonmw\b|"
          r"\bnhmrc\b|\bcihr\b|\bnsfc\b|\bdfid\b|\bfcdo\b|\bglobal fund\b|\bgavi\b|\bunitaid\b|"
          r"\bpan american health\b|\bpaho\b|\binter-american\b|\bdevelopment bank\b|\bhospital authority\b|"
          r"\bpublic hospital\b|\bhealth (and|&) (medical|social)\b|\bhealth technology assessment\b|\bnational\b"),
    # Institutes, centres, hospitals, networks and disease charities not caught above.
    (ACAD, r"\binstitute\b|\binstitut\b|\binstituto\b|\bistituto\b|\bcentre\b|\bcenter\b|\bhospital\b|\bclinic\b|"
           r"\bnetwork\b|\bconsortium\b|\binitiative\b|\balliance\b|\bphilanthrop|\bfund\b|\bnon-profit\b|"
           r"\bnonprofit\b|\bngo\b|\bresearch\b|fonden\b|\bfonds\b|\bacademy\b|\bmedical board\b|^bill &|"
           r"\bliga\b|\bligue\b|kreftforeningen|\brti international\b|\bcancer\b|\bdiabetes\b|\barthritis\b|"
           r"\bheart\b|\bkidney\b|\blung\b|\bstroke\b|\balzheimer|\bparkinson|\bleuk[a]?emia|\bpartnership\b|"
           r"\bcollaborat|\bcommittee\b|\bfederation\b|\bunion\b|\bcolleg|\bsociet[àé]\b|\bassociazione\b"),
]
RULES = [(t, re.compile(p, re.I)) for t, p in RULES]


def classify(name):
    """(type, rule) for one normalised funder name."""
    if name == SELF_FUNDED:
        return UNCL, "self-funded"
    hit = EXACT_TYPE.get(name.casefold())
    if hit:
        return hit, "exact"
    for i, (t, pat) in enumerate(RULES):
        if pat.search(name):
            return t, f"rule {i + 1}"
    return UNCL, "no rule"


def main():
    m = P.read_master(usecols=["record_id", "funders", "is_duplicate", "is_eligible"])
    of_study = {rid: funder_names(v, funders_of) for rid, v in zip(m["record_id"], m["funders"])}
    of_study = {rid: names for rid, names in of_study.items() if names}
    counts = collections.Counter(n for names in of_study.values() for n in names)
    kind = {n: classify(n) for n in counts}
    by_type = collections.Counter()
    for names in of_study.values():
        for t in {kind[n][0] for n in names}:
            by_type[t] += 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["funder", "studies", "type", "rule"])
        for n, k in sorted(counts.items(), key=lambda x: (-x[1], x[0].casefold())):
            w.writerow([n, k, *kind[n]])
    n = len(of_study)
    print(f"{n:,} of {len(m):,} publications record a funder; {len(counts):,} distinct names; wrote {OUT}")
    for t in TYPES:
        names = sum(1 for v in kind.values() if v[0] == t)
        print(f"  {t:<28} {by_type[t]:>6,} publications ({100 * by_type[t] / n:.1f}%), {names:,} names")
    only_uncl = sum(1 for names in of_study.values() if {kind[x][0] for x in names} == {UNCL})
    print(f"  publications whose funders are all unclassified: {only_uncl:,} ({100 * only_uncl / n:.1f}%)")
    print("app.js: const FUNDER_STUDIES = %d; FUNDER_TYPE_COUNTS = %s"
          % (n, [[t, by_type[t]] for t in TYPES]))


if __name__ == "__main__":
    main()
