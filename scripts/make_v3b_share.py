"""Make data/v3b/: the v3 share minus the 3,525 records the 1 Dec 2026 sense check flags.

Every top-level CSV in data/ with a record_id column is copied without the flagged record_ids
(data/exclusion_flags_v3.csv, from scripts/sense_check_v3.py); every other file is copied unchanged.
Builders read data/v3b/ when run with HEE_BASE=v3b (scripts/hee_paths_v3.py). data/ itself is not
touched, and data/v3b/ is gitignored like the rest of data/. See methods/sense_check_v3b.md.

Skipped: the site working copies (*_v3_site.csv; build_who_regions_v2.py rewrites them into data/v3b/),
hee_analysis_master_v3b.csv and exclusion_flags_v3.csv themselves, and files without an extension.

Usage: python scripts/sense_check_v3.py && python scripts/make_v3b_share.py
"""
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data"
DST = SRC / "v3b"
SKIP = {"hee_analysis_master_v3b.csv", "exclusion_flags_v3.csv"}

flagged = set(pd.read_csv(SRC / "exclusion_flags_v3.csv", dtype=str)["record_id"])
DST.mkdir(exist_ok=True)
for f in sorted(SRC.iterdir()):
    if not f.is_file() or not f.suffix or f.name in SKIP or f.name.endswith("_v3_site.csv"):
        continue
    if f.suffix.lower() == ".csv":
        head = pd.read_csv(f, dtype=str, nrows=0).columns
        if "record_id" in head:
            d = pd.read_csv(f, dtype=str, keep_default_na=False)
            keep = ~d["record_id"].isin(flagged)
            d[keep].to_csv(DST / f.name, index=False)
            print(f"  {f.name}: {len(d):,} -> {keep.sum():,} rows")
            continue
    shutil.copy2(f, DST / f.name)
    print(f"  {f.name}: copied")
print(f"wrote {DST.relative_to(ROOT)}")
