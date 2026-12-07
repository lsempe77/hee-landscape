"""Funder data for the Explorer's funder filter.

v3 (7 Dec 2026): decodes HTML entities in the CrossRef funder field before splitting on ";", so names such as
"Bill &amp; Melinda Gates Foundation" or "People&apos;s Republic of China" are no longer cut into fragments
("Bill &", "s Republic of China"); and leaves bare placeholders ("funded") out of the name list. Studies with a
recorded funder are unchanged (the "Any funder identified" count stays 14,570 on v3b).

v2 (30 Nov 2026, HEE dataset v3; phase 3 of methods/data_update_v3_plan.md): reads the v3 share via
scripts/hee_paths_v3.py instead of data/raw v2 files. Otherwise unchanged, except: a publication counts as funded only under the corrected "no funder"
rule in scripts/funder_rule_v3.py (30 Nov 2026).

Reads the funders recorded for each eligible study in the team export and
normalises the names with the same rules as the Top funders figure
(build_wellcome_analysis.funders_of), so the filter and the figure agree.
Writes docs/data/funders.json:

  names  funder names offered in the filter, most studies first
  n      studies per name
  s, f   one entry per study-funder pair: study index (as in studies.json)
         and index into names
  any    indices of the studies reporting at least one funder (for the
         "Any funder identified" option, which also counts funders not listed)

Funders reported by fewer than MIN_STUDIES studies are left out of the list
(they still count towards `any`). Funding is as reported in the publication
metadata (CrossRef), which covers about a quarter of studies.

Usage:
    python scripts/build_funder_filter.py [--raw data/raw]
"""
import argparse
import html
import csv
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_wellcome_analysis import funders_of  # noqa: E402

import sys as _sys  # v3 rebuild
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import hee_paths_v3 as P  # noqa: E402
from funder_rule_v3 import funder_names  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "docs", "data")
MIN_STUDIES = 5
# Not funder names: kept in "any" (the study records a funder) but not offered as a filter option.
PLACEHOLDERS = {"funded"}


def is_funder_name(name):
    return name.strip().casefold() not in PLACEHOLDERS


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", default=os.path.join(ROOT, "data", "raw"))
    args = ap.parse_args()
    csv.field_size_limit(10 ** 9)

    with open(os.path.join(DATA, "studies.json"), encoding="utf-8") as f:
        index = {str(rid): i for i, rid in enumerate(json.load(f)["record_id"])}
    of_study = {}
    with open(P.MASTER_SITE, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["is_eligible"] == "TRUE" and r["funders"] not in ("", "NA"):
                # corrected "no funder" rule (funder_rule_v3, 30 Nov 2026; manuscript rule + fixes)
                names = funder_names(html.unescape(r["funders"]), funders_of)
                if names:
                    of_study[r["record_id"]] = names
    missing = [rid for rid in of_study if rid not in index]
    if missing:
        raise SystemExit(f"{len(missing)} funded studies are not in docs/data/studies.json, e.g. {missing[:3]}; "
                         "rebuild the web data first")

    counts = Counter(name for names in of_study.values() for name in names)
    names = [name for name, k in sorted(counts.items(), key=lambda x: (-x[1], x[0].casefold())) if k >= MIN_STUDIES and is_funder_name(name)]
    pos = {name: i for i, name in enumerate(names)}
    pairs = sorted((index[rid], pos[name]) for rid, ns in of_study.items() for name in ns if name in pos)
    out = {"names": names, "n": [counts[n] for n in names],
           "s": [p[0] for p in pairs], "f": [p[1] for p in pairs],
           "any": sorted(index[rid] for rid in of_study)}
    path = os.path.join(DATA, "funders.json")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"wrote {path}: {len(of_study):,} studies report a funder; {len(names):,} funders with "
          f">= {MIN_STUDIES} studies, {len(pairs):,} study-funder pairs; top: "
          + ", ".join(f"{n} ({counts[n]})" for n in names[:5]))


if __name__ == "__main__":
    main()
