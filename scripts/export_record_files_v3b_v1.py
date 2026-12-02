"""Export private record files restricted to the current included v3b IDs.

Run: python scripts/export_record_files_v3b_v1.py
CSV outputs stay under gitignored data/; never commit the datasets.
"""
from pathlib import Path

import pandas as pd

from hee_paths_v3b import read_master


def main():
    data = Path(__file__).resolve().parents[1] / "data"
    master = read_master()
    ids = set(master.record_id.astype(str))
    if len(ids) != len(master):
        raise ValueError("Included master record IDs must be unique")
    names = (
        "hee_geo_long",
        "hee_intervention_class",
        "hee_included_titles_abstracts_for_review_screening",
        "gbd_disease_long",
        "hee_study_texts",
    )
    for name in names:
        frame = pd.read_csv(data / f"{name}.csv", dtype=str, keep_default_na=False)
        filtered = frame[frame.record_id.isin(ids)].reset_index(drop=True)
        if name not in ("hee_geo_long", "gbd_disease_long"):
            if set(filtered.record_id) != ids or not filtered.record_id.is_unique:
                raise ValueError(f"{name}: expected exactly one row per included study")
        folder = data if name == "hee_study_texts" else data / "v3b"
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / f"{name}_v3b.csv"
        filtered.to_csv(target, index=False)
        check = pd.read_csv(target, dtype=str, keep_default_na=False)
        if not check.equals(filtered) or not set(check.record_id).issubset(ids):
            raise ValueError(f"{target}: output verification failed")
        print(f"{target.name}: {len(check):,} rows; "
              f"{check.record_id.nunique():,} included studies; 0 outside v3b")


if __name__ == "__main__":
    main()
