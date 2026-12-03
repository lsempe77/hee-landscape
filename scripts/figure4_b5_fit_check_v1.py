"""Figure 4 B5 fit check (v1, 3 Dec 2026): how well the mean-preserving log-normal reproduces IHME bounds.

Formula sheet v4 ("Optional model sensitivity"): sigma=(ln U - ln L)/3.92, mu=ln val - sigma^2/2; report the implied
mean and 2.5/97.5% quantiles against the source value and bounds, because a two-parameter fit need not reproduce all
three. Companion to scripts/sensitivity_figure4_v1.py (section 9). Writes a new file only:
exports/figure4_v1/sensitivity/b5_lognormal_fit_check.csv

Usage:  python scripts/figure4_b5_fit_check_v1.py
"""
import math
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("HEE_BASE", "v3b")
import build_figure4_data_v3 as B  # noqa: E402

OUT = B.ROOT / "exports" / "figure4_v1" / "sensitivity" / "b5_lognormal_fit_check.csv"


def main():
    g = B._gbd_filter(pd.read_csv(B.GLOBAL_GBD))
    g = g[g.year.isin(B.YEARS) & g.cause_name.isin(B.CAUSE_SETS["22"])]
    assert len(g) == 22 * 14
    rows = []
    for r in g.itertuples():
        assert 0 < r.lower <= r.val <= r.upper
        s = (math.log(r.upper) - math.log(r.lower)) / 3.92
        mu = math.log(r.val) - s * s / 2
        mean, lo, hi = math.exp(mu + s * s / 2), math.exp(mu - 1.96 * s), math.exp(mu + 1.96 * s)
        rows.append({"year": int(r.year), "cause": r.cause_name, "in_16": r.cause_name in B.CAUSES_16, "sigma": s,
                     "mean_err_pct": 100 * (mean / r.val - 1), "q025_err_pct": 100 * (lo / r.lower - 1),
                     "q975_err_pct": 100 * (hi / r.upper - 1)})
    d = pd.DataFrame(rows)
    d.to_csv(OUT, index=False)
    for lab, x in (("all 14 years", d), ("2010 and 2023", d[d.year.isin([2010, 2023])])):
        print(f"{lab}: max sigma {x.sigma.max():.3f}; max |mean err| {x.mean_err_pct.abs().max():.2e}%; "
              f"2.5% err {x.q025_err_pct.min():+.1f}% to {x.q025_err_pct.max():+.1f}%; "
              f"97.5% err {x.q975_err_pct.min():+.1f}% to {x.q975_err_pct.max():+.1f}%")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
