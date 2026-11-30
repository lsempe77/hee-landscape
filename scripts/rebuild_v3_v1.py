"""Rebuild driver for the HEE dataset v3 site update (methods/data_update_v3_plan.md, phase 2).

Runs the build in order against the v3 inputs (scripts/hee_paths_v3.py), stops at the first
failure, and prints short summaries only (full logs go to exports/data_v3_check/logs/).

    python scripts/rebuild_v3_v1.py                  # prep + upstream R chain + key numbers
    python scripts/rebuild_v3_v1.py --numbers-only   # key numbers only (no build)
    python scripts/rebuild_v3_v1.py --install        # ... then copy core JSONs into docs/data
                                                     #     and run the site builders (data-v3 branch only)
    python scripts/rebuild_v3_v1.py --install --from build_gbd_figures   # resume at a step
    python scripts/rebuild_v3_v1.py --list           # show the steps and which are ready

Writes exports/data_v3_check/key_numbers.json and old_vs_new.md (v2.1 base 41,610 vs v3 base).

Site builders run only once they have a v3 copy that imports hee_paths_v3 (phase 3 fills
V3_SCRIPT in STEPS). A step without one stops the run with a message, so a v2 builder can
never write v2 numbers into docs/ by accident. Nothing is deleted: stale drill files are
reported, not removed. docs/data/content.json is never overwritten (in-repo patches and
app.js overrides live there; phase 4 edits its numbers).
"""
import argparse
import json
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hee_paths_v3 as P  # noqa: E402

ROOT = P.ROOT
OUT = ROOT / "exports" / "data_v3_check"
LOGS = OUT / "logs"
RSCRIPT = Path(r"C:/Program Files/R/R-4.5.0/bin/Rscript.exe")
CORE_JSON = ["dict.json", "studies.json", "geo.json", "disease.json", "countries.json"]

# kind: py = python in repo root; r_up = Rscript run from upstream_analysis/; r = Rscript in repo root.
# v3: the script to run on v3 inputs. None = phase 3 must make a versioned copy of `v2` first.
PREP = [
    dict(name="study_texts", kind="py", v3="upstream_analysis/R/06-emit-study-texts_v3.py"),
    dict(name="r09_bundle", kind="r_up", v3="R/09-build-content-bundle_v3.R"),
    dict(name="r10_webapp", kind="r_up", v3="R/10-build-webapp-data_v3.R"),
]
# Site builders, in the phase 1 order (table C). Args are what each needs on v3; set in phase 3.
STEPS = [
    dict(name="build_who_regions", v2="scripts/build_who_regions.py"),
    dict(name="build_income_pubyear", v2="scripts/build_income_pubyear.py"),
    dict(name="build_country_income_pubyear", v2="scripts/build_country_income_pubyear.py"),
    dict(name="apply_review_eval_type", v2="scripts/apply_review_eval_type.py"),
    dict(name="build_daly_filter", v2="scripts/build_daly_filter.py"),
    dict(name="build_disease_gbd_data", v2="scripts/build_disease_gbd_data.py"),
    dict(name="build_funder_filter", v2="scripts/build_funder_filter.py"),
    dict(name="build_language_filter", v2="scripts/build_language_filter.py"),
    dict(name="build_study_text", v2="scripts/build_study_text.py"),
    dict(name="build_region_disease_themes_who_ee", v2="scripts/build_region_disease_themes_who_ee.py"),
    dict(name="build_glance_regions_who_v4", v2="scripts/build_glance_regions_who_v4.py"),
    dict(name="build_gbd_figures", v2="scripts/build_gbd_figures.py"),
    dict(name="build_income_pubyear_figures", v2="scripts/build_income_pubyear_figures.py"),
    dict(name="build_income_pubyear_figures_v2", v2="scripts/build_income_pubyear_figures_v2.py"),
    dict(name="create_intervention_mix_v2", v2="scripts/create_intervention_mix_v2.py"),
    dict(name="create_theme_rank_v2", v2="scripts/create_theme_rank_v2.py"),
    dict(name="build_intervention_redesign_v3", v2="scripts/build_intervention_redesign_v3.py"),
    dict(name="build_eval_type_figures", v2="scripts/build_eval_type_figures.py"),
    dict(name="build_authorship_figures", v2="scripts/build_authorship_figures.py"),
    dict(name="build_denominator_audit_v2", v2="scripts/build_denominator_audit_v2.py"),
    dict(name="build_research_burden_ratio_v2", v2="scripts/build_research_burden_ratio_v2.py"),
    dict(name="build_funder_scorecard_v3", v2="scripts/build_funder_scorecard_v3.py"),
    dict(name="build_funder_scorecard_absolute_v2", v2="scripts/build_funder_scorecard_absolute_v2.py"),
    dict(name="build_remaining_figures_reconciled_v2", v2="scripts/build_remaining_figures_reconciled_v2.R"),
    dict(name="install_reconciled_figures", v2="scripts/install_reconciled_figures.py"),
    dict(name="build_wellcome_funder_figure", v2="scripts/build_wellcome_analysis_gbd_v6.py"),
    dict(name="build_wellcome_themes_v16", v2="scripts/build_wellcome_analysis_gbd_v14.py",
         note="plan: copy to _v16.py, change data inputs only, export v3.11 with export_wellcome_standalone_v3.py"),
    dict(name="selection_flow", v2="scripts/update_selection_presentation.py",
         note="redraw the funnel for the v3 screening (numbers from data/README / paper)"),
]
V3_SCRIPT = {}   # phase 3: step name -> (repo-relative script, [args]); e.g. "build_who_regions": ("scripts/build_who_regions_v2.py", [])


def say(*a):
    print(*a, flush=True)


def run(name, cmd, cwd):
    LOGS.mkdir(parents=True, exist_ok=True)
    log = LOGS / f"{name}.log"
    t0 = time.time()
    with open(log, "w", encoding="utf-8") as fh:
        rc = subprocess.run(cmd, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT).returncode
    tail = [ln for ln in log.read_text(encoding="utf-8", errors="replace").splitlines()
            if ln.strip() and "was built under R version" not in ln and not ln.startswith("Warning message")]
    say(f"  [{'ok' if rc == 0 else 'FAIL'}] {name} ({time.time() - t0:.0f}s): {tail[-1][:150] if tail else ''}")
    if rc != 0:
        say(f"STOP: {name} failed (exit {rc}). Last lines of {log.relative_to(ROOT)}:")
        for ln in tail[-8:]:
            say("    " + ln[:200])
        sys.exit(1)


def cmd_for(kind, script, args=()):
    if kind == "py":
        return [sys.executable, str(ROOT / script), *args], ROOT
    if kind == "r_up":
        return [str(RSCRIPT), script, *args], P.UPSTREAM
    return [str(RSCRIPT), str(ROOT / script), *args], ROOT


def step_status(s):
    v3 = V3_SCRIPT.get(s["name"])
    if not v3:
        return None, f"no v3 copy yet (phase 3: versioned copy of {s['v2']})"
    path = ROOT / v3[0]
    if not path.exists():
        return None, f"{v3[0]} missing"
    if path.suffix == ".py" and "hee_paths_v3" not in path.read_text(encoding="utf-8", errors="replace"):
        return None, f"{v3[0]} does not import hee_paths_v3"
    return v3, "ready"


# ---- key numbers -----------------------------------------------------------------------------
def key_numbers(master_path, geo_path, outcomes_path, gbd_path):
    import pandas as pd
    from build_wellcome_analysis import funders_of
    m = P.read_master(master_path)
    ids = set(m["record_id"])
    n = len(m)
    pct = lambda k: round(100 * k / n, 1)  # noqa: E731
    rv = m["review_type"].value_counts().to_dict()
    n_rev = rv.get("Systematic review", 0) + rv.get("Review (non-systematic)", 0)

    geo = pd.read_csv(geo_path, dtype=str, keep_default_na=False)
    geo = geo[(geo["is_special"].str.upper() != "TRUE") & (geo["iso3"] != "") & geo["record_id"].isin(ids)]
    g = geo.drop_duplicates(["record_id", "iso3"])
    named = g["record_id"].nunique()
    lmic_ids = set(g.loc[g["income_broad"] == "Low & middle income", "record_id"])
    top_c = g["iso3"].value_counts().head(10)

    out = pd.read_csv(outcomes_path, dtype=str, keep_default_na=False, usecols=["record_id", "family"])
    daly = out.loc[(out["family"] == "DALYs") & out["record_id"].isin(ids), "record_id"].nunique()

    gbd = pd.read_csv(gbd_path, dtype=str, keep_default_na=False)
    gbd = gbd[gbd["record_id"].isin(ids)].drop_duplicates(["record_id", "grp"])
    top_d = gbd["grp"].value_counts().head(10)

    fund = Counter()
    with_f = 0
    for v in m["funders"]:
        if v and v != "NA":
            names = funders_of(v)
            with_f += bool(names)
            fund.update(names)
    inc = m["income_group"].replace({"": "None stated", "NA": "None stated"}).value_counts().to_dict()
    years = pd.to_numeric(m["year"], errors="coerce")
    return {
        "publications": n,
        "years": [int(years.min()), int(years.max())],
        "reviews": n_rev, "reviews_systematic": rv.get("Systematic review", 0),
        "reviews_nonsystematic": rv.get("Review (non-systematic)", 0),
        "reviews_not_screened": rv.get("Not screened - abstract not supplied", 0),
        "pct_reviews": pct(n_rev),
        "qaly_pct": pct((m["uses_qaly"] == "TRUE").sum()),
        "daly_pct": pct(daly),
        "model_based_pct": pct((m["model_based"] == "TRUE").sum()),
        "oa_known_pct": pct(m["is_oa"].isin(["0", "1", "TRUE", "FALSE"]).sum()),
        "oa_pct": pct(m["is_oa"].isin(["1", "TRUE"]).sum()),
        "funder_named_pct": pct(with_f),
        "single_country_pct": pct((m["geo_scope"] == "single_country").sum()),
        "income_group_study": {k: int(v) for k, v in inc.items()},
        "studies_naming_a_country": int(named),
        "pct_naming_lmic_of_named": round(100 * len(lmic_ids) / max(named, 1), 1),
        "countries_with_studies": int(g["iso3"].nunique()),
        "top_countries": {k: int(v) for k, v in top_c.items()},
        "top_diseases_gbd": {k: int(v) for k, v in top_d.items()},
        "top_funders": dict(fund.most_common(10)),
        "funders_with_replacement_char": int(m["funders"].str.contains("\ufffd").sum()),
        "titles_with_replacement_char": int(m["title"].str.contains("\ufffd").sum()),
    }


def compare(old, new):
    rows = ["| Measure | v2.1 (site now) | v3 | Change |", "|---|---:|---:|---:|"]
    for k, nv in new.items():
        ov = old.get(k)
        if isinstance(nv, dict):
            continue
        if isinstance(nv, (int, float)) and isinstance(ov, (int, float)):
            ch = f"{nv - ov:+,.1f}" if isinstance(nv, float) else f"{nv - ov:+,}"
            rows.append(f"| {k} | {ov:,} | {nv:,} | {ch} |")
        else:
            rows.append(f"| {k} | {ov} | {nv} | |")
    for k in ["income_group_study", "top_countries", "top_diseases_gbd", "top_funders"]:
        rows += ["", f"**{k}**", "", "| | v2.1 | v3 |", "|---|---:|---:|"]
        keys = list(dict.fromkeys([*new[k], *old.get(k, {})]))
        rows += [f"| {x} | {old.get(k, {}).get(x, '–')} | {new[k].get(x, '–')} |" for x in keys]
    return "\n".join(rows)


def write_numbers():
    say("key numbers (v2.1 vs v3) ...")
    old = key_numbers(P.V21_MASTER, P.V21_GEO_LONG, P.V21_OUTCOMES_LONG, P.V21_GBD_DISEASE_LONG)
    new = key_numbers(P.MASTER, P.GEO_LONG, P.OUTCOMES_LONG, P.GBD_DISEASE_LONG)
    fx = P.UPSTREAM / "webapp" / "fixtures.json"
    if fx.exists():
        f = json.loads(fx.read_text(encoding="utf-8"))
        new["r_bundle_S1"] = {"studies": f["S1"]["v_studies"], "countries": f["S1"]["v_countries"]}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "key_numbers.json").write_text(json.dumps(
        {"built": time.strftime("%Y-%m-%d %H:%M"), "base": "is_eligible & !is_duplicate",
         "v2_1": old, "v3": new}, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT / "old_vs_new.md").write_text("# HEE v2.1 vs v3: key numbers\n\n" + compare(old, new) + "\n",
                                       encoding="utf-8")
    for k in ["publications", "reviews", "qaly_pct", "daly_pct", "pct_naming_lmic_of_named",
              "countries_with_studies", "oa_known_pct", "funder_named_pct"]:
        say(f"  {k:28s} {old[k]:>10,} -> {new[k]:>10,}")
    say(f"  top country {next(iter(new['top_countries']))}, top disease {next(iter(new['top_diseases_gbd']))}, "
        f"top funder {next(iter(new['top_funders']))}")
    if new["funders_with_replacement_char"] or new["titles_with_replacement_char"]:
        say(f"  NOTE: v3 text has broken characters (U+FFFD): {new['funders_with_replacement_char']} funder "
            f"strings, {new['titles_with_replacement_char']} titles")
    say(f"  wrote {(OUT / 'key_numbers.json').relative_to(ROOT)}, {(OUT / 'old_vs_new.md').relative_to(ROOT)}")


def install_core():
    branch = subprocess.run(["git", "branch", "--show-current"], cwd=ROOT, capture_output=True,
                            text=True).stdout.strip()
    if branch == "main":
        sys.exit("STOP: refusing to write v3 data into docs/ on main (pushing main deploys). Use data-v3.")
    src = P.UPSTREAM_WEBAPP_DATA
    for f in CORE_JSON:
        shutil.copy2(src / f, P.DOCS_DATA / f)
    new_drill = {p.name for p in (src / "drill").glob("*.json")}
    (P.DOCS_DATA / "drill").mkdir(exist_ok=True)
    for name in new_drill:
        shutil.copy2(src / "drill" / name, P.DOCS_DATA / "drill" / name)
    stale = sorted({p.name for p in (P.DOCS_DATA / "drill").glob("*.json")} - new_drill)
    say(f"  [ok] install_core: {len(CORE_JSON)} core JSONs + {len(new_drill)} drill files -> docs/data "
        f"(content.json untouched; {len(stale)} stale drill files kept: {', '.join(stale) or 'none'})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers-only", action="store_true")
    ap.add_argument("--install", action="store_true", help="copy core JSONs into docs/data and run site builders")
    ap.add_argument("--from", dest="start", help="resume at this step name")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    if a.list:
        for s in PREP:
            say(f"  prep   {s['name']:40s} {s['v3']}")
        for s in STEPS:
            v3, msg = step_status(s)
            say(f"  site   {s['name']:40s} {v3[0] if v3 else '-':45s} {msg}")
        return
    if a.numbers_only:
        write_numbers()
        return

    names = [s["name"] for s in PREP] + ["key_numbers", "install_core"] + [s["name"] for s in STEPS]
    if a.start and a.start not in names:
        sys.exit(f"unknown step {a.start}; see --list")
    skip = bool(a.start)
    for s in PREP:
        if skip and s["name"] != a.start:
            continue
        skip = False
        run(s["name"], *cmd_for(s["kind"], s["v3"]))
    if not skip or a.start == "key_numbers":
        skip = False
        write_numbers()
    if not a.install:
        say("done (build + key numbers). Pass --install to copy into docs/data and run the site builders.")
        return
    if not skip or a.start == "install_core":
        skip = False
        install_core()
    for s in STEPS:
        if skip and s["name"] != a.start:
            continue
        skip = False
        v3, msg = step_status(s)
        if not v3:
            say(f"STOP at {s['name']}: {msg}" + (f" -- {s['note']}" if s.get("note") else ""))
            sys.exit(2)
        kind = "py" if v3[0].endswith(".py") else "r"
        run(s["name"], *cmd_for(kind, v3[0], v3[1]))
    say("all steps done.")


if __name__ == "__main__":
    main()
