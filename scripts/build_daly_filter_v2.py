"""Add explicit DALY outcome flags to web studies, matched by record_id.

v2 (30 Nov 2026, HEE dataset v3; phase 3 of methods/data_update_v3_plan.md): reads the v3 share via
scripts/hee_paths_v3.py instead of data/raw v2 files. Otherwise unchanged.

Run after regenerating docs/data/studies.json. An absent DALY outcome means
no DALY is recorded in the outcome export; it is not evidence of non-use.
"""
import csv
import json
from pathlib import Path

import sys as _sys  # v3 rebuild
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import hee_paths_v3 as P  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def main():
    path = ROOT / "docs/data/studies.json"
    studies = json.loads(path.read_text(encoding="utf-8"))
    with P.OUTCOMES_LONG.open(encoding="utf-8-sig", newline="") as source:
        daly_ids = {row["record_id"] for row in csv.DictReader(source) if row["family"] == "DALYs"}
    studies["uses_daly"] = [int(str(record_id) in daly_ids) for record_id in studies["record_id"]]
    P.write_text_retry(path, json.dumps(studies, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"DALY outcome recorded: {sum(studies['uses_daly']):,} / {len(studies['id']):,} studies")


if __name__ == "__main__":
    main()
