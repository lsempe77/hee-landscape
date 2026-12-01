"""Paths for the HEE v3b base: v3 after the 1 Dec 2026 sense check (56,373 studies).

Same files as hee_paths_v3 except the master: data/hee_analysis_master_v3b.csv is the full v3
master with every row kept and two added columns, sense_check_exclude and sense_check_rules,
written by scripts/sense_check_v3.py. See methods/sense_check_v3b.md for the rules.

    from hee_paths_v3b import read_master            # cleaned base, 56,373
    from hee_paths_v3b import read_master_flagged    # v3 base incl. the 3,525 flagged, 59,898

Builders moving to v3b should import from this module instead of hee_paths_v3.
"""
from hee_paths_v3 import *  # noqa: F401,F403  (all other v3 paths are unchanged)
from hee_paths_v3 import ROOT, read_master as _read_v3

MASTER_V3B = ROOT / "data" / "hee_analysis_master_v3b.csv"


def read_master_flagged(path=MASTER_V3B, **kw):
    """v3 base (eligible, non-duplicate: 59,898) with the sense-check columns."""
    return _read_v3(path, **kw)


def read_master(path=MASTER_V3B, **kw):
    """v3b base: v3 base minus the records the sense check flags (56,373)."""
    m = read_master_flagged(path, **kw)
    return m[m["sense_check_exclude"] == "FALSE"]
