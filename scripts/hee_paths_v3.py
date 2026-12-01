"""Input paths for the HEE dataset v3 rebuild (59,898 publications; 30 Nov 2026).

Phase 3 builder copies (methods/data_update_v3_plan.md) import this module instead of
hard-coding data/raw/... v2 paths, so every builder reads the same v3 files:

    from hee_paths_v3 import MASTER, GEO_LONG, read_master

The v3 share sits at the top of data/ (gitignored, never commit). The v2.1 files under
data/raw/ stay untouched so the old site can still be rebuilt; the support files below
(GBD burden, income history, regions, denominators) did not change with v3 and are still
read from data/raw/. rebuild_v3_v1.py checks that a builder imports this module before it
lets the builder write into docs/.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# HEE_BASE=v3b (1 Dec 2026): read data/v3b/, the v3 share minus the 3,525 records the sense check flags
# (scripts/make_v3b_share.py; methods/sense_check_v3b.md). Unset = the v3 share, as before.
BASE = os.environ.get("HEE_BASE", "v3")
DATA = ROOT / "data" / "v3b" if BASE == "v3b" else ROOT / "data"   # v3 share
RAW = ROOT / "data" / "raw"   # v2.1 inputs + unchanged support files
DOCS_DATA = ROOT / "docs" / "data"

# ---- v3 share ---------------------------------------------------------------------------
MASTER = DATA / "hee_analysis_master.csv"            # filter is_duplicate == FALSE (read_master)
GEO_LONG = DATA / "hee_geo_long.csv"                 # no who_region: add with build_who_regions
OUTCOMES_LONG = DATA / "hee_outcomes_long.csv"
INTERVENTION_CLASS = DATA / "hee_intervention_class.csv"
AFFILIATION = DATA / "hee_affiliation_countries_v3.csv"
GBD_DISEASE_LONG = DATA / "gbd_disease_long.csv"
GBD_BY_RECORD = DATA / "gbd_by_record.csv"
GBD_CAUSE_HIERARCHY = DATA / "gbd2023_cause_hierarchy_l3_l2_l1.csv"
GBD_RISK_HIERARCHY = DATA / "gbd2023_risk_hierarchy_l3_l2_l1.csv"
TOPIC_MAP = DATA / "topic_map.csv"
TOPIC_LABELS = DATA / "topic_labels.csv"             # new cluster ids: names from the paper's labels
TITLES_ABSTRACTS = DATA / "hee_included_titles_abstracts_for_review_screening.csv"
STUDY_TEXTS = DATA / "hee_study_texts.csv"           # made by upstream_analysis/R/06-emit-study-texts_v3.py
WB_INCOME = DATA / "wb_income_classification.csv"    # current World Bank classification
WB_POPULATION = DATA / "wb_population.csv"
GBD_DALYS_COUNTRY = DATA / "gbd2023_dalys_country_total.csv"
IHME_SPENDING = DATA / "IHME_HEALTH_SPENDING_1995_2022_Y2025M07D03.csv"

# ---- site working copies of the v3 share (phase 3; v3 base only, gitignored) ----------------
# the v3 counterparts of data/raw/hee_analysis_master_v2_1.csv and hee_geo_long_v2_1.csv:
# build_who_regions_v2.py writes them (who_region), build_income_pubyear_v2.py adds
# income_group_pubyear / income_broad_pubyear (paper rule: FY(Y+1), no gap-filling).
MASTER_SITE = DATA / "hee_analysis_master_v3_site.csv"
GEO_LONG_SITE = DATA / "hee_geo_long_v3_site.csv"

# ---- unchanged support files (data/raw) ---------------------------------------------------
GBD_RAW_DIR = RAW / "GBD data"
OGHIST = RAW / "OGHIST_2026_10_08.xlsx"
COUNTRY_REGIONS = RAW / "country_regions_v2_4.json"
DENOM_GBD = RAW / "denominator_gbd_source.csv"
DENOM_GEOGRAPHY = RAW / "denominator_geography_source.csv"

# ---- v2.1 inputs, for old-vs-new comparisons only -----------------------------------------
V21_MASTER = RAW / "hee_analysis_master_v2_1.csv"
V21_GEO_LONG = RAW / "hee_geo_long_v2_1.csv"
V21_OUTCOMES_LONG = RAW / "hee_outcomes_long.csv"
V21_GBD_DISEASE_LONG = RAW / "hee_share_v2_1" / "gbd_disease_long.csv"
V21_GBD_BY_RECORD = RAW / "hee_share_v2_1" / "gbd_by_record.csv"
V21_TOPIC_MAP = RAW / "hee_share_v2_1" / "topic_map.csv"
V21_INTERVENTION_CLASS = RAW / "hee_share_v2_1" / "hee_intervention_class.csv"

# Core site JSONs built by the v3 copy of the upstream R chain (upstream_analysis/R/*_v3.R)
UPSTREAM = ROOT / "upstream_analysis"
UPSTREAM_WEBAPP_DATA = UPSTREAM / "webapp" / "data"


def read_master(path=MASTER, **kw):
    """The v3 base: every eligible, non-duplicate publication (59,898). Returns a DataFrame."""
    import pandas as pd
    m = pd.read_csv(path, dtype=str, keep_default_na=False, **kw)
    return m[(m["is_duplicate"].str.upper() == "FALSE") & (m["is_eligible"].str.upper() == "TRUE")]


def write_text_retry(path, text, tries=10, wait=1.5):
    """Write a text file, retrying while Windows holds it open (OSError 22/13 seen on docs/data/studies.json
    right after another step wrote it, e.g. while an editor or virus scanner reads the 20 MB file)."""
    import time
    for i in range(tries):
        try:
            Path(path).write_text(text, encoding="utf-8")
            return
        except OSError as exc:
            if i == tries - 1 or exc.errno not in (13, 22):
                raise
            time.sleep(wait)
