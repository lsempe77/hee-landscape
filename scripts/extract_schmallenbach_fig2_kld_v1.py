"""Extract Schmallenbach et al. (2025) published annual KLD (Fig. 2a), 2010-2021, for the 16-cause Figure 4 appendix.

Source: their replication file `Schmallenbach et al/Data-Schmallenbach/csv/figure_2_data.csv` (gitignored, third-party),
identical to the paper's Source Data for Fig. 2 (41591_2025_3923_MOESM7_ESM). `mean_kld` is their published KLD
(mean over simulated DALY draws, 16 GBD level-2 causes, GBD 2021). The file has 17 rows per year: cardiovascular
diseases appears twice (undocumented year_indicator = 1). We take mean_kld directly; do not sum cause rows.

Writes exports/figure4_v1/schmallenbach_fig2_kld_16causes.csv (small, cited, committed). If the third-party folder is
absent, checks the existing CSV instead. Optional cross-check against the colleague's workbook in DEC-6-Manuscript/.
Run from the repo root: python scripts/extract_schmallenbach_fig2_kld_v1.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "Schmallenbach et al" / "Data-Schmallenbach" / "csv" / "figure_2_data.csv"
XLSX = ROOT / "DEC-6-Manuscript" / "Schmallenbach_Fig2 data.xlsx"
OUT = ROOT / "exports" / "figure4_v1" / "schmallenbach_fig2_kld_16causes.csv"
CITATION = ("Schmallenbach, L., Bley, M., Bärnighausen, T.W. et al. Global distribution of research efforts, disease "
            "burden, and impact of US public funding withdrawal. Nat Med 31, 3101–3109 (2025). "
            "https://doi.org/10.1038/s41591-025-03923-0")
YEARS = list(range(2010, 2022))


def main():
    if not SRC.exists():
        out = pd.read_csv(OUT, comment="#")
        assert out.year.tolist() == YEARS and out.mean_kld.between(0.1, 0.5).all()
        print("Source folder absent; existing", OUT.name, "checked")
        return
    d = pd.read_csv(SRC)
    assert d.groupby("year").size().eq(17).all(), "expected 17 rows per year (16 causes + duplicate)"
    dd = d.drop_duplicates(["year", "cause_name"])
    assert dd.groupby("year").cause_name.nunique().eq(16).all(), "expected 16 unique causes per year"
    assert dd.groupby("year").share_pubs_cause.sum().sub(1).abs().max() < 1e-6, "research shares do not sum to 1"
    per_year = d.groupby("year")[["mean_kld", "lower_ci_kld", "upper_ci_kld"]].nunique()
    assert per_year.eq(1).all().all(), "KLD not constant within year"
    out = (d.groupby("year")[["mean_kld", "lower_ci_kld", "upper_ci_kld"]].first().loc[YEARS].reset_index())
    out["source"] = "figure_2_data.csv mean_kld (Source Data Fig. 2, MOESM7)"
    if XLSX.exists():
        x = pd.read_excel(XLSX, sheet_name=0, usecols="A:H")
        xk = x.dropna(subset=["year"]).groupby("year").mean_kld.first().loc[YEARS]
        assert (xk.values - out.mean_kld.values).__abs__().max() < 1e-7, "colleague workbook mean_kld differs"
        print("Cross-check: colleague workbook mean_kld column matches")
    OUT.write_text("# " + CITATION + "\n" + out.to_csv(index=False), encoding="utf-8")
    print(out.round(4).to_string(index=False))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
