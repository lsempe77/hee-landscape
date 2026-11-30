"""Add record_id, DOI and publication URL to the v3 web studies (HEE dataset v3, 30 Nov 2026).

Phase 3 of methods/data_update_v3_plan.md. The upstream R chain (R/10-build-webapp-data_v3.R) writes
studies.json in the order of the v3 base (scripts/hee_paths_v3.read_master: eligible, not duplicate)
but without record_id, doi or url. This step:

  * adds `record_id` by row position, after checking every row's year against the master;
  * `doi`: the v3 master's DOI (normalised; `doi_source` = "HEE v3 master"); where the master has
    none, the DOI the v2.1 site recovered for the same record_id (EPPI RIS / publication
    reconciliation; its own doi_source is kept);
  * `url`: the v2.1 site's URL for the same record_id (with its url_source); v3 has no URL column.

The v2.1 site studies are read from git (V21_COMMIT), so this works after install_core has replaced
docs/data/studies.json. Rerunning is safe. Writes docs/data/studies.json.

    python scripts/apply_study_links_v3.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hee_paths_v3 as P  # noqa: E402

V21_COMMIT = "3298691"   # last v2.1 site on main (30 Nov 2026)
MASTER_SOURCE = "HEE v3 master"


def norm_doi(value):
    value = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", str(value or "").strip(), flags=re.I)
    return value if re.fullmatch(r"10\.\d{4,9}/\S+", value, flags=re.I) else ""


def main():
    path = P.DOCS_DATA / "studies.json"
    studies = json.loads(path.read_text(encoding="utf-8"))
    m = P.read_master(usecols=["record_id", "year", "doi", "is_duplicate", "is_eligible"]).reset_index(drop=True)
    n = len(studies["id"])
    if n != len(m):
        raise SystemExit(f"studies.json has {n:,} rows, v3 base has {len(m):,}")
    bad = sum(str(y) != my for y, my in zip(studies["year"], m["year"]))
    if bad:
        raise SystemExit(f"{bad:,} rows differ in year: studies.json is not in v3 master order")

    old_raw = subprocess.run(["git", "show", f"{V21_COMMIT}:docs/data/studies.json"], cwd=P.ROOT,
                             capture_output=True, check=True).stdout
    old = json.loads(old_raw.decode("utf-8"))
    old_by_id = {rid: i for i, rid in enumerate(old["record_id"])}

    rid, doi, doi_src, url, url_src = [], [], [], [], []
    n_master = n_carried_doi = n_url = 0
    for r in m.itertuples(index=False):
        rid.append(r.record_id)
        j = old_by_id.get(r.record_id)
        d = norm_doi(r.doi)
        if d:
            doi.append(d)
            doi_src.append(MASTER_SOURCE)
            n_master += 1
        elif j is not None and norm_doi(old["doi"][j]):
            doi.append(norm_doi(old["doi"][j]))
            doi_src.append(old["doi_source"][j] or "v2.1 site")
            n_carried_doi += 1
        else:
            doi.append("")
            doi_src.append("")
        if j is not None and old["url"][j]:
            url.append(old["url"][j])
            url_src.append(old["url_source"][j] or "v2.1 site")
            n_url += 1
        else:
            url.append("")
            url_src.append("")

    for k, v in (("record_id", rid), ("doi", doi), ("doi_source", doi_src), ("url", url), ("url_source", url_src)):
        studies[k] = v
    P.write_text_retry(path, json.dumps(studies, ensure_ascii=False, separators=(",", ":")))
    carried = sum(1 for x in rid if x in old_by_id)
    print(f"record_id for {n:,} studies ({carried:,} also in the v2.1 site); DOI {n_master + n_carried_doi:,} "
          f"({n_master:,} from the v3 master, {n_carried_doi:,} carried from v2.1); URL {n_url:,} (carried)")


if __name__ == "__main__":
    main()
