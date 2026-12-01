"""Funder types on the HEE v3b base (1 Dec 2026), overall and by income group at publication.

Same keyword classification as classify_funder_types_v3.py (owner's choice, 30 Nov 2026; OECD Frascati sectors:
government and multilateral, academic and non-profit, private companies, unclassified), imported from it unchanged.
Restored because funder types were dropped from the v3 map and manuscript by mistake (SME request).
A publication counts once per type it has at least one funder of, so shares overlap.

Writes exports/manuscript_v3b/funder_types_<base>.csv (name, publications, type, rule) and
funder_types_summary_<base>.json. Run with HEE_BASE=v3b.
"""
import collections
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402

import hee_paths_v3 as P  # noqa: E402
from build_wellcome_analysis import funders_of  # noqa: E402
from classify_funder_types_v3 import TYPES, UNCL, classify  # noqa: E402
from funder_rule_v3 import funder_names  # noqa: E402

INC = ["Low income", "Lower middle income", "Upper middle income", "High income"]
OUT = P.ROOT / "exports" / "manuscript_v3b"

# v4 corrections (1 Dec 2026, spot check of the 400 most frequent names): public research funders and agencies
# that the v3 keywords filed as academic / non-profit because of "foundation", "research", "fund" or "university".
import re  # noqa: E402
from classify_funder_types_v3 import GOV, ACAD  # noqa: E402
GOV_NAMES = {n.casefold() for n in [
    "National Research Foundation of Korea", "Health Research Board", "UK Research and Innovation",
    "Research Trainees Coordinating Centre", "Fundação para a Ciência e a Tecnologia",
    "Netherlands Organization for Health Research and Development", "European Regional Development Fund",
    "Canada Research Chairs", "International Development Research Centre", "Health Services Research and Development",
    "CAMS Innovation Fund for Medical Sciences", "Health Systems Research Institute",
    "Office of Behavioral and Social Sciences Research", "Cancer Prevention and Research Institute of Texas",
    "Health and Care Research Wales", "Cancer Institute NSW", "Ministero dell’Istruzione, dell’Università e della Ricerca",
    "Ministero dell'Istruzione, dell'Università e della Ricerca", "Institute of Education Sciences",
    "National Research Foundation", "Carlos III Health Institute", "Thai Health Promotion Foundation",
    "Fundação Carlos Chagas Filho de Amparo à Pesquisa do Estado do Rio de Janeiro"]}
GOV_RX = re.compile(r"fundamental research funds|biomedical research cent(re|er)|\bnihr\b|research and innovation$|"
                    r"amparo à pesquisa|ministero|ministry", re.I)
ACAD_NAMES = {"bill &"}  # split fragment of "Bill & Melinda Gates Foundation"


def classify_v4(name):
    t, rule = classify(name)
    if name.casefold() in GOV_NAMES or (t != GOV and GOV_RX.search(name)):
        return GOV, "v4 override"
    if name.casefold() in ACAD_NAMES:
        return ACAD, "v4 override"
    return t, rule


def main():
    m = pd.read_csv(P.MASTER_SITE, dtype=str, keep_default_na=False,
                    usecols=["record_id", "funders", "is_duplicate", "is_eligible", "geo_scope", "income_group_pubyear"])
    m = m[(m.is_eligible == "TRUE") & (m.is_duplicate == "FALSE")]
    names = {r: funder_names(v, funders_of) for r, v in zip(m.record_id, m.funders)}
    names = {r: n for r, n in names.items() if n}
    counts = collections.Counter(x for n in names.values() for x in n)
    kind = {x: classify_v4(x) for x in counts}
    types_of = {r: {kind[x][0] for x in n} for r, n in names.items()}

    def shares(ids):
        ids = [r for r in ids if r in types_of]
        c = collections.Counter(t for r in ids for t in types_of[r])
        return {"funded": len(ids), **{t: c[t] for t in TYPES},
                **{f"{t} %": round(100 * c[t] / len(ids), 1) if ids else None for t in TYPES},
                "only unclassified": sum(1 for r in ids if types_of[r] == {UNCL})}

    single = m[m.geo_scope == "single_country"]
    out = {"base": P.BASE, "publications": len(m), "all": shares(m.record_id),
           "by_income": {g: shares(single[single.income_group_pubyear == g].record_id) for g in INC},
           "distinct_names": len(counts),
           "top_unclassified": [(x, counts[x]) for x in sorted(counts, key=counts.get, reverse=True)
                                if kind[x][0] == UNCL][:15]}
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f"funder_types_{P.BASE}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["funder", "publications", "type", "rule"])
        for x, k in sorted(counts.items(), key=lambda z: (-z[1], z[0].casefold())):
            w.writerow([x, k, *kind[x]])
    (OUT / f"funder_types_summary_{P.BASE}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
