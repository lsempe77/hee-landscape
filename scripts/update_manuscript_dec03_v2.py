"""v2 of update_manuscript_dec03_v1.py (3 Dec 2026): the same tracked changes, plus (owner, 3 Dec 2026)
- funder types: a Methods sentence on how funder names were grouped by sector and a Results sentence with the v3b
  shares (exports/manuscript_v3b/funder_types_summary_v3b.json, scripts/classify_funder_types_v4.py; Gates share from
  numbers_v3b.json funder_by_income); the v1 comment "funder types are missing" is dropped;
- publication bootstrap: one Methods sentence saying intervals are reported in the appendix (prespecified in
  methods/figure4_bootstrap_prompt_v1.md; results pending, so the sentence carries a comment).

Source (never modified): data/HEE_manuscript-Nov-30-2026-PRISMA-updated-Dec-03-2026.docx
Output:                  data/HEE_manuscript-Nov-30-2026-PRISMA-updated-Dec-03-2026-numbers-v2.docx

    HEE_BASE=v3b python scripts/update_manuscript_dec03_v2.py <docx skill folder>
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import update_manuscript_dec03_v1 as V1  # noqa: E402  (reads sys.argv[1] = skill folder)

ROOT = V1.ROOT
V1.DST = ROOT / "data" / "HEE_manuscript-Nov-30-2026-PRISMA-updated-Dec-03-2026-numbers-v2.docx"
V1.WORK = ROOT / "exports" / "manuscript_v3b" / "work" / V1.DST.stem

FT = json.loads((ROOT / "exports" / "manuscript_v3b" / "funder_types_summary_v3b.json").read_text(encoding="utf-8"))
A, FI = FT["all"], FT["by_income"]
N = V1.N
assert A["funded"] == N["funder_recorded"] == 14570
gates_low = N["funder_by_income"]["Low income"]["Gates"]

FUNDER_METHODS = (" We grouped funder names by sector, following the OECD Frascati sectors, into government and "
                  "multilateral, academic and non-profit (including universities, university hospitals, foundations and "
                  "charities) and private companies, using keyword rules checked by hand for the most frequent names "
                  "(appendix).")
FUNDER_RESULTS = (
    f" Grouped by sector, {A['Government and multilateral %']}% of publications with a recorded funder named a government "
    f"or multilateral funder, {A['Academic and non-profit %']}% an academic or non-profit funder and "
    f"{A['Private companies %']}% a private company; a publication can name several types, and {A['Unclassified %']}% named "
    f"a funder that could not be classified. Companies were credited on {FI['High income']['Private companies %']}% of "
    f"funded single-country publications on high-income settings but {FI['Low income']['Private companies %']}% on "
    f"low-income settings, where academic and non-profit funders appeared on {FI['Low income']['Academic and non-profit %']}%, "
    f"notably the Gates Foundation ({gates_low}%).")
BOOT = (" To describe uncertainty arising from which evaluations happened to be published, we resampled evaluations with "
        "replacement within each publication year (2000 replicates, DALYs held fixed) and report percentile intervals "
        "for the annual KLD and its change in the appendix.")

V1.KLD_METHODS = V1.KLD_METHODS.replace(
    " Prespecified sensitivity analyses", BOOT + " Prespecified sensitivity analyses", 1)
assert BOOT in V1.KLD_METHODS
V1.NEW_PARAS[0] = (V1.NEW_PARAS[0][0], V1.NEW_PARAS[0][1], V1.KLD_METHODS)

V1.INSERTS += [
    ("Bibliographic data and funders were derived", "directly from CrossRef, OpenAlex and PubMed.", FUNDER_METHODS),
    ("Finally, we present findings on authorship", "was credited most often (12%).", FUNDER_RESULTS),
]
V1.COMMENTS = [c for c in V1.COMMENTS if "Funder types are missing" not in c[2]]
V1.COMMENTS += [
    ("Finally, we present findings on authorship", "Grouped by sector",
     "Funder types restored (SME request, confirmed 1 Dec 2026). v3b, all publications with a recorded funder (14,570); "
     "shares overlap. Source: exports/manuscript_v3b/funder_types_summary_v3b.json (classify_funder_types_v4.py); "
     f"Gates share of funded low-income single-country publications: {gates_low}%."),
    ("To assess whether the disease focus of economic evaluations moved", "we resampled evaluations with replacement",
     "Bootstrap is prespecified (methods/figure4_bootstrap_prompt_v1.md) but results are pending. Keep this sentence "
     "only if the appendix will carry the bootstrap intervals; otherwise delete it."),
]

if __name__ == "__main__":
    V1.main()
