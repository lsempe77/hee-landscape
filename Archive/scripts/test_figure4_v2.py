"""Unit tests for scripts/build_figure4_data_v2.py (2 Dec 2026).

Spec: methods/figure4_formula_sheet_v4.md. Standard library unittest (pytest is not installed here).

Usage:  python scripts/test_figure4_v2.py [-v]
"""
import math
import os
import random
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("HEE_BASE", "v3b")
import build_figure4_data_v2 as B  # noqa: E402
import build_income_pubyear_v2 as IP  # noqa: E402

ROOT = B.ROOT
EXPORT = ROOT / "exports" / "figure4_v1"


def rand_dist(rng, k, zeros=0):
    v = [rng.random() + 0.01 for _ in range(k)]
    for i in range(zeros):
        v[i] = 0.0
    s = sum(v)
    return {f"c{i}": x / s for i, x in enumerate(v)}


class TestKLD(unittest.TestCase):
    def test_p_zero_contributes_zero(self):
        # p=0 term contributes 0 even when q=0 for that cause
        self.assertEqual(B.kld({"a": 0.0, "b": 1.0}, {"a": 0.0, "b": 1.0}), 0.0)
        # p=0 cause with q>0: result equals the remaining term only
        self.assertAlmostEqual(B.kld({"a": 0.0, "b": 1.0}, {"a": 0.5, "b": 0.5}), math.log(2), places=15)

    def test_q_zero_with_p_positive_is_inf(self):
        self.assertEqual(B.kld({"a": 0.3, "b": 0.7}, {"a": 0.0, "b": 1.0}), math.inf)
        # missing key in q is treated as q=0
        self.assertEqual(B.kld({"a": 0.3, "b": 0.7}, {"b": 1.0}), math.inf)

    def test_zero_when_p_equals_q(self):
        rng = random.Random(1)
        for k in (2, 16, 22):
            p = rand_dist(rng, k)
            self.assertAlmostEqual(B.kld(p, dict(p)), 0.0, places=15)

    def test_hand_value_and_nonnegative(self):
        p, q = {"a": 0.5, "b": 0.5}, {"a": 0.25, "b": 0.75}
        want = 0.5 * math.log(2) + 0.5 * math.log(0.5 / 0.75)
        self.assertAlmostEqual(B.kld(p, q), want, places=15)
        rng = random.Random(2)
        for _ in range(200):
            self.assertGreaterEqual(B.kld(rand_dist(rng, 16), rand_dist(rng, 16)), -1e-15)

    def test_shares_sum_to_one_and_missing_is_zero(self):
        s = B.shares({"a": 3, "b": 1}, ["a", "b", "c"])
        self.assertEqual(s, {"a": 0.75, "b": 0.25, "c": 0.0})
        with self.assertRaises(SystemExit):
            B.shares({}, ["a"])


class TestBias(unittest.TestCase):
    def test_hand_value(self):
        p, q, n = {"a": 0.6, "b": 0.4}, {"a": 0.2, "b": 0.8}, 50
        want = (0.6 * 0.8 / 0.2 + 0.4 * 0.2 / 0.8) / (2 * 50)
        self.assertAlmostEqual(B.bias(p, q, n), want, places=15)
        self.assertEqual(B.bias(p, {"a": 0.0, "b": 1.0}, n), math.inf)

    def test_bias_zero_like_when_q_degenerate_match(self):
        # p=q: bias = (1/2n) * sum(1-q) = (k-1)/(2n)  (classic chi-square / 2n result)
        k, n = 16, 1000
        p = {f"c{i}": 1 / k for i in range(k)}
        self.assertAlmostEqual(B.bias(p, dict(p), n), (k - 1) / (2 * n), places=15)

    def test_matches_monte_carlo(self):
        """First-order formula vs simulated E[KLD(p||q_hat)] - KLD(p||q), multinomial q_hat."""
        rng = np.random.default_rng(20261202)
        k, n, reps = 6, 2000, 20000
        q = np.array([0.30, 0.25, 0.20, 0.12, 0.08, 0.05])
        p = np.array([0.20, 0.20, 0.25, 0.15, 0.10, 0.10])
        true = float(np.sum(p * np.log(p / q)))
        qh = rng.multinomial(n, q, size=reps) / n
        assert (qh > 0).all()
        sim = float(np.mean(np.sum(p * np.log(p / qh), axis=1))) - true
        formula = B.bias(dict(enumerate(p)), dict(enumerate(q)), n)
        se = float(np.std(np.sum(p * np.log(p / qh), axis=1)) / math.sqrt(reps))
        # agree within 3 Monte Carlo SE plus 5% second-order slack
        self.assertLess(abs(sim - formula), 3 * se + 0.05 * formula, f"sim {sim:.6g} vs formula {formula:.6g}")


def synthetic_kld_inputs(S, seed=3):
    rng = random.Random(seed)
    glob_b = {(t, c): rng.uniform(1e5, 1e7) for t in B.YEARS for c in B.CAUSE_SETS["22"]}
    causes, year = {}, {}
    i = 0
    for t in B.YEARS:
        for _ in range(60):
            rid = f"r{i}"
            i += 1
            k = rng.choice([1, 1, 1, 2, 3])
            causes[rid] = set(rng.sample(S, k))
            year[rid] = t
        # guarantee every cause has research each year
        for c in S:
            causes[f"r{i}"] = {c}
            year[f"r{i}"] = t
            i += 1
    # a study outside the set and a study outside YEARS: must not change q
    causes["out_set"] = {"Mental disorders"}
    year["out_set"] = 2012
    causes["out_year"] = {S[0]}
    year["out_year"] = 2025
    return causes, year, glob_b


class TestScenarios(unittest.TestCase):
    S = B.CAUSES_16[:5]

    def setUp(self):
        self.causes, self.year, self.glob_b = synthetic_kld_inputs(self.S)
        self.rows, self.sh = B.kld_panels(self.causes, self.year, self.glob_b, self.S)
        self.by = {r["year"]: r for r in self.rows}

    def test_scenarios_equal_observed_in_2010(self):
        r = self.by[2010]
        self.assertEqual(r["kld_observed"], r["kld_research_fixed"])
        self.assertEqual(r["kld_observed"], r["kld_dalys_fixed"])
        for k in ("chg_observed_pct", "chg_research_fixed_pct", "chg_dalys_fixed_pct"):
            self.assertEqual(r[k], 0.0)
        self.assertEqual(r["bias_observed"], r["bias_research_fixed"])
        self.assertEqual(r["bias_observed"], r["bias_dalys_fixed"])

    def test_pct_change_formula(self):
        d0 = self.by[2010]["kld_observed"]
        for t, r in self.by.items():
            for k in ("observed", "research_fixed", "dalys_fixed"):
                self.assertAlmostEqual(r[f"chg_{k}_pct"], 100 * (r[f"kld_{k}"] / d0 - 1), places=12)

    def test_pct_change_hand_value(self):
        # D2010 = 0.2, D2019 = 0.15 -> -25%
        self.assertAlmostEqual(100 * (0.15 / 0.2 - 1), -25.0, places=12)

    def test_scenario_definitions(self):
        q = {(t, c): None for t in B.YEARS for c in self.S}
        p = {}
        for r in self.sh:
            q[(r["year"], r["cause"])] = r["q_research"]
            p[(r["year"], r["cause"])] = r["p_dalys"]
        P = lambda t: {c: p[(t, c)] for c in self.S}  # noqa: E731
        Q = lambda t: {c: q[(t, c)] for c in self.S}  # noqa: E731
        for t in B.YEARS:
            self.assertAlmostEqual(self.by[t]["kld_observed"], B.kld(P(t), Q(t)), places=14)
            self.assertAlmostEqual(self.by[t]["kld_research_fixed"], B.kld(P(t), Q(2010)), places=14)
            self.assertAlmostEqual(self.by[t]["kld_dalys_fixed"], B.kld(P(2010), Q(t)), places=14)

    def test_bias_series_uses_spec_inputs(self):
        sh = {(r["year"], r["cause"]): r for r in self.sh}
        P = lambda t: {c: sh[(t, c)]["p_dalys"] for c in self.S}  # noqa: E731
        Q = lambda t: {c: sh[(t, c)]["q_research"] for c in self.S}  # noqa: E731
        n0 = self.by[2010]["links"]
        for t in B.YEARS:
            nt = self.by[t]["links"]
            self.assertAlmostEqual(self.by[t]["bias_observed"], B.bias(P(t), Q(t), nt), places=15)
            self.assertAlmostEqual(self.by[t]["bias_research_fixed"], B.bias(P(t), Q(2010), n0), places=15)
            self.assertAlmostEqual(self.by[t]["bias_dalys_fixed"], B.bias(P(2010), Q(t), nt), places=15)

    def test_out_of_set_and_out_of_year_ignored(self):
        # 2012 links: only in-set studies of 2012 count
        want = sum(len(cs & set(self.S)) for rid, cs in self.causes.items()
                   if self.year[rid] == 2012 and rid != "out_set")
        self.assertEqual(self.by[2012]["links"], want)
        self.assertEqual(self.by[2012]["studies_in_base"],
                         sum(1 for t in self.year.values() if t == 2012))


class TestPanelAWeights(unittest.TestCase):
    """4a: fractional weights sum to one per publication-country count; shares sum to one."""

    def test_weights_and_shares(self):
        S = B.CAUSES_16[:3]
        a, b, c = S
        hist = {"LLL": {f"FY{n:02d}": "L" for n in range(10, 28)},
                "HHH": {f"FY{n:02d}": "H" for n in range(10, 28)}}
        rows, causes = [], {}
        rid = 0
        for t in B.YEARS:
            for iso in ("LLL", "HHH"):
                for cs in ({a}, {a, b}, {a, b, c}, {"Mental disorders"}):
                    causes[str(rid)] = set(cs)
                    rows.append(f"{rid},{t},{iso},FALSE")
                    rid += 1
        ids = set(causes)
        with tempfile.TemporaryDirectory() as d:
            geo = Path(d) / "geo.csv"
            geo.write_text("record_id,year,iso3,is_special\n" + "\n".join(rows) + "\n", encoding="utf-8")
            ctry_b = {(t, iso, cc): 1.0 + i for t in B.YEARS for iso in ("LLL", "HHH")
                      for i, cc in enumerate(S)}
            old = B.GEO_LONG
            B.GEO_LONG = geo
            try:
                out, annual, acct = B.panel_a(causes, ids, ctry_b, {"LLL", "HHH"}, hist, S)
            finally:
                B.GEO_LONG = old
        # each count contributes total weight 1: a gets 1 + 1/2 + 1/3, b gets 1/2 + 1/3, c gets 1/3, total 3
        want = {a: (1 + 1 / 2 + 1 / 3) / 3, b: (1 / 2 + 1 / 3) / 3, c: (1 / 3) / 3}
        for r in annual:
            self.assertAlmostEqual(r["research_share"], want[r["cause"]], places=14)
            self.assertAlmostEqual(r["daly_share"], (1 + S.index(r["cause"])) / 6, places=14)
        for pool in B.POOL_LABEL:
            for t in B.YEARS:
                s = sum(r["research_share"] for r in annual if r["pool"] == pool and r["year"] == t)
                self.assertAlmostEqual(s, 1.0, places=14)
            s = sum(r["avg_research_share"] for r in out if r["pool"] == pool)
            self.assertAlmostEqual(s, 1.0, places=14)
        self.assertEqual(acct["counts_no_cause_in_set"], 2 * len(B.YEARS))
        self.assertEqual(acct["counts_low_lowermiddle"], 3 * len(B.YEARS))

    def test_real_export_shares_sum_to_one(self):
        import pandas as pd
        for name in ("16", "22"):
            ann = pd.read_csv(EXPORT / f"panel_a_annual_{name}.csv")
            g = ann.groupby(["pool", "year"])[["research_share", "daly_share"]].sum()
            self.assertLess((g - 1).abs().max().max(), 1e-12, name)
            self.assertEqual(len(g), 2 * 14)
            r = pd.read_csv(EXPORT / f"panel_a_ratio_{name}.csv").groupby("pool")[
                ["avg_research_share", "avg_daly_share"]].sum()
            self.assertLess((r - 1).abs().max().max(), 1e-12, name)


class TestDirection(unittest.TestCase):
    """Plan A3: an asymmetry test that would detect a reversed KLD (q||p instead of p||q, p = DALYs)."""

    def test_kld_is_asymmetric(self):
        p, q = {"a": 0.9, "b": 0.1}, {"a": 0.5, "b": 0.5}
        self.assertNotAlmostEqual(B.kld(p, q), B.kld(q, p), places=3)

    def test_builder_uses_dalys_as_reference(self):
        S = B.CAUSES_16[:5]
        causes, year, glob_b = synthetic_kld_inputs(S, seed=7)
        rows, sh = B.kld_panels(causes, year, glob_b, S)
        for t in (2010, 2017):
            P = {r["cause"]: r["p_dalys"] for r in sh if r["year"] == t}
            Q = {r["cause"]: r["q_research"] for r in sh if r["year"] == t}
            D = next(r["kld_observed"] for r in rows if r["year"] == t)
            self.assertAlmostEqual(D, B.kld(P, Q), places=14)
            self.assertGreater(abs(D - B.kld(Q, P)), 1e-6)  # reversed direction would differ


class TestPanelAAnnualVsCumulative(unittest.TestCase):
    """Plan A3: matching annual distributions with changing totals: ratio of annual averages = 1,
    while a cumulative (pooled) ratio would not be; distinguishes the two estimators."""

    def test_annual_average_not_cumulative(self):
        a, b = B.CAUSES_16[:2]
        S = [a, b]
        hist = {"LLL": {f"FY{n:02d}": "L" for n in range(10, 28)},
                "HHH": {f"FY{n:02d}": "H" for n in range(10, 28)}}
        rows, causes, ctry_b = [], {}, {}
        rid = 0
        for t in B.YEARS:
            even = t % 2 == 0
            na, nb = (3, 1) if even else (10, 30)            # research counts: shares .75/.25 or .25/.75
            da, db = (3000.0, 1000.0) if even else (1.0, 3.0)  # DALYs: same shares, very different totals
            for iso in ("LLL", "HHH"):
                for c, n in ((a, na), (b, nb)):
                    for _ in range(n):
                        causes[str(rid)] = {c}
                        rows.append(f"{rid},{t},{iso},FALSE")
                        rid += 1
                ctry_b[(t, iso, a)], ctry_b[(t, iso, b)] = da, db
        with tempfile.TemporaryDirectory() as d:
            geo = Path(d) / "geo.csv"
            geo.write_text("record_id,year,iso3,is_special\n" + "\n".join(rows) + "\n", encoding="utf-8")
            old = B.GEO_LONG
            B.GEO_LONG = geo
            try:
                out, annual, _ = B.panel_a(causes, set(causes), ctry_b, {"LLL", "HHH"}, hist, S)
            finally:
                B.GEO_LONG = old
        for r in out:
            self.assertAlmostEqual(r["ratio"], 1.0, places=12)
        for r in annual:
            self.assertAlmostEqual(r["ratio"], 1.0, places=12)
        # the cumulative estimator on the same data is far from 1 (so the test can tell them apart)
        ra = 7 * 3 + 7 * 10
        cum_r = ra / (7 * 4 + 7 * 40)
        cum_b = (7 * 3000 + 7 * 1) / (7 * 4000 + 7 * 4)
        self.assertLess(cum_r / cum_b, 0.5)


class TestIncomeRule(unittest.TestCase):
    """FY(Y+1) rule, Taiwan override, no gap-filling. Expected values read off wb_income_history.csv by hand."""

    @classmethod
    def setUpClass(cls):
        cls.hist = IP.load_history()

    def g(self, iso, y):
        return IP.group_at(self.hist, iso, y)

    def test_fy_label(self):
        self.assertEqual(IP.fiscal_year(2010), "FY11")
        self.assertEqual(IP.fiscal_year(2023), "FY24")
        self.assertEqual(IP.fiscal_year(2026), "FY27")

    def test_y_plus_one_discriminating_case(self):
        # VEN: FY15 UM, FY16 H, FY17 UM. Under FY(Y+1) only 2015 is High; FY(Y) would make 2016 High.
        self.assertEqual(self.g("VEN", 2014), "Upper middle income")
        self.assertEqual(self.g("VEN", 2015), "High income")
        self.assertEqual(self.g("VEN", 2016), "Upper middle income")
        # SSD: FY13 LM, FY14 L, FY15 LM
        self.assertEqual(self.g("SSD", 2012), "Lower middle income")
        self.assertEqual(self.g("SSD", 2013), "Low income")
        self.assertEqual(self.g("SSD", 2014), "Lower middle income")

    def test_no_gap_filling(self):
        for y in (2010, 2011):  # SSD FY11, FY12 = ".."
            self.assertIsNone(self.g("SSD", y))
        for y in (2021, 2022, 2023):  # VEN FY22-FY24 blank
            self.assertIsNone(self.g("VEN", y))
        self.assertEqual(self.g("VEN", 2020), "Upper middle income")  # FY21, last before the gap
        self.assertIsNone(self.g("ETH", 2025))  # FY26 blank, not filled from FY25
        self.assertIsNone(self.g("XXX", 2015))  # unknown economy

    def test_taiwan_override(self):
        for y in B.YEARS:
            self.assertEqual(self.g("TWN", y), "High income")
        self.assertEqual(IP.group_at({}, "TWN", 2015), "High income")  # even without a history row
        self.assertEqual(IP.group_at({"TWN": {"FY16": "L"}}, "TWN", 2015), "High income")

    def test_only_expected_gaps_in_154(self):
        man = (EXPORT / "figure4_country_manifest.csv").read_text(encoding="utf-8").split()[1:]
        self.assertEqual(len(man), 154)
        gaps = sorted(f"{iso} {y}" for iso in man for y in B.YEARS if self.g(iso, y) is None)
        self.assertEqual(gaps, ["SSD 2010", "SSD 2011", "VEN 2021", "VEN 2022", "VEN 2023"])


if __name__ == "__main__":
    unittest.main()
