"""Which publications have a recorded funder (HEE dataset v3, 30 Nov 2026).

Starts from the manuscript's rule (Lucas, hsf/projects/hee/recalculate.py line 62): trim and lowercase the whole
`funders` field; empty, missing or matching NONE_PAPER = no recorded funder (gives 15,172 / 44,726 on v3).

Corrected with the owner (30 Nov 2026): the paper's pattern missed fields that state there was no funding, so
18 publications were counted as funded ("not funded" 13, "no specific funding" 2, "No external funding" 2,
"not available. No funding sources are listed."). NONE_FIXED adds those phrases. Self-funding counts as a funding
source, as in the paper's rule ("Self funded", "Self-funded part-time doctoral student" stay funded). Result on v3:
15,154 with a recorded funder, 44,744 without. Lucas was told, so the manuscript can use the same rule.

funder_names() gives the named funders for the map (lightly normalised by build_wellcome_analysis.funders_of),
and none for a publication with no recorded funder, so name lists and counts follow the same rule.

    python scripts/funder_rule_v3.py      # prints the counts on v3
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

NONE_PAPER = re.compile(r"^(none\.?|n/?a\.?|not applicable\.?|no funding.*|nil\.?|-)$")
NONE_FIXED = re.compile(r"^(none\.?|n/?a\.?|not applicable\.?|no funding.*|nil\.?|-"
                        r"|not funded\.?|no (specific |external )funding.*"
                        r"|not available\. no funding sources are listed\.)$")
# Self-funding is a funding source (owner, 30 Nov 2026), as in the paper's rule.


def funder_recorded(value, pattern=NONE_FIXED):
    """True if the publication's `funders` field records a funder."""
    v = str(value or "").strip().lower()
    return bool(v) and not pattern.match(v)


SELF_FUNDED = "Self-funded"


def funder_names(value, clean=None):
    """Named funders for the map; empty when no funder is recorded. `clean` is the name normaliser (default
    build_wellcome_analysis.funders_of), which drops "self-funded" as a placeholder: a recorded self-funded
    publication gets the name SELF_FUNDED instead, so it counts as funded (owner, 30 Nov 2026)."""
    if clean is None:
        from build_wellcome_analysis import funders_of as clean
    if not funder_recorded(value):
        return []
    names = clean(value)
    if not names and re.search(r"self[- ]funded", str(value).lower()):
        return {SELF_FUNDED} if isinstance(names, set) else [SELF_FUNDED]
    return names


def main():
    import hee_paths_v3 as P
    m = P.read_master(usecols=["record_id", "funders", "is_duplicate", "is_eligible"])
    paper = sum(funder_recorded(v, NONE_PAPER) for v in m["funders"])
    fixed = sum(funder_recorded(v) for v in m["funders"])
    named = sum(bool(funder_names(v)) for v in m["funders"])
    print(f"manuscript rule: {paper:,} with a funder / {len(m) - paper:,} without")
    print(f"corrected rule:  {fixed:,} with a funder / {len(m) - fixed:,} without; with at least one named funder: {named:,}")


if __name__ == "__main__":
    main()
