"""Sense check of the HEE v3 base: flag oddly coded records to leave out of analyses, manuscript and map.

Rules agreed by the team (1 Dec 2026):
  R1  extraction eligibility check not confirmed: status_v74 "Unclear", "(no usable reply)" or NA
  R2  evaluation with no usable type: econ_eval_type empty, NA or "None"
  R3  evaluation of a type the paper excludes: cost-minimisation, budget impact, cost of illness
  R4  year missing or before 2010
Duplicate titles are kept on purpose (they may be different papers).
Reviews (status "Review with economic evidence") are only checked against R1 and R4;
R2/R3 apply to evaluations, i.e. records that are not reviews or reviews with their own evaluation.

Nothing is deleted. Writes
  data/exclusion_flags_v3.csv       record_id, rules (the 3,525 flagged records)
  data/hee_analysis_master_v3b.csv  the full v3 master, every row kept, plus two columns:
                                    sense_check_exclude (TRUE/FALSE) and sense_check_rules (e.g. "R1;R2")
Read the cleaned base (56,373) with read_master() from scripts/hee_paths_v3b.py.
See methods/sense_check_v3b.md.
Usage: python scripts/sense_check_v3.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from hee_paths_v3 import MASTER, read_master  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "exclusion_flags_v3.csv"
MASTER_V3B = ROOT / "data" / "hee_analysis_master_v3b.csv"

d = read_master()
status = d["status_v74"].str.strip()
etype = d["econ_eval_type"].str.strip()
is_eval = (d["is_full_eval"].str.upper() == "TRUE") | (d["review_has_original_evaluation"].str.upper() == "TRUE")
year = d["year"].str.strip()

rules = {
    "R1": status.isin(["Unclear", "(no usable reply)", "NA", ""]),
    "R2": is_eval & etype.isin(["", "NA", "None"]),
    "R3": is_eval & etype.isin(["Cost-minimisation", "Budget impact", "Cost of illness"]),
    "R4": ~year.str.fullmatch(r"\d{4}") | (year.str.fullmatch(r"\d{4}") & (year.str[:4] < "2010")),
}
any_rule = rules["R1"] | rules["R2"] | rules["R3"] | rules["R4"]
labels = d.index.to_series().map(lambda i: ";".join(k for k, m in rules.items() if m[i]))

flags = d.loc[any_rule, ["record_id"]].assign(rules=labels[any_rule])
flags.to_csv(OUT, index=False)

full = pd.read_csv(MASTER, dtype=str, keep_default_na=False)
rule_of = dict(zip(flags["record_id"], flags["rules"]))
full["sense_check_rules"] = full["record_id"].map(rule_of).fillna("")
full["sense_check_exclude"] = (full["sense_check_rules"] != "").map({True: "TRUE", False: "FALSE"})
full.to_csv(MASTER_V3B, index=False)

n = len(d)
print(f"Base: {n:,} records ({is_eval.sum():,} evaluations)")
for k, m in rules.items():
    only = m & ~(any_rule & (sum(v for kk, v in rules.items() if kk != k) > 0))
    ex = ", ".join(d.loc[m, "record_id"].head(3))
    print(f"  {k}: {m.sum():6,}  (only this rule: {only.sum():,})  e.g. {ex}")
print(f"Flagged by any rule: {any_rule.sum():,} ({100 * any_rule.mean():.1f}%)")
print(f"Remaining: {n - any_rule.sum():,}  "
      f"(evaluations {(is_eval & ~any_rule).sum():,}, reviews {(~is_eval & ~any_rule).sum():,})")
print("Combinations:", flags["rules"].value_counts().to_dict())
print(f"Wrote {OUT.relative_to(ROOT)} and {MASTER_V3B.relative_to(ROOT)} ({len(full):,} rows, all kept)")
