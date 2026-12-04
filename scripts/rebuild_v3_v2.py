"""Rebuild driver for the HEE dataset v3 site update (methods/data_update_v3_plan.md, phase 2).

v2 (30 Nov 2026): key numbers follow the manuscript's definitions (key_numbers_manuscript_v1.py) and are
checked against the manuscript draft; old_vs_new.md gains a Manuscript column. Build steps unchanged from v1.

Runs the build in order against the v3 inputs (scripts/hee_paths_v3.py), stops at the first
failure, and prints short summaries only (full logs go to exports/data_v3_check/logs/).

    python scripts/rebuild_v3_v2.py                  # prep + upstream R chain + key numbers
    python scripts/rebuild_v3_v2.py --numbers-only   # key numbers only (no build)
    python scripts/rebuild_v3_v2.py --install        # ... then copy core JSONs into docs/data
                                                     #     and run the site builders (data-v3 branch only)
    python scripts/rebuild_v3_v2.py --install --from build_gbd_figures   # resume at a step
    python scripts/rebuild_v3_v2.py --list           # show the steps and which are ready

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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hee_paths_v3 as P  # noqa: E402
import key_numbers_manuscript_v1 as M  # noqa: E402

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
    dict(name="apply_study_links", v2="(new in v3: record_id, doi, url on studies.json)"),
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
# phase 3: step name -> (repo-relative script, [args])
V3_SCRIPT = {
    "apply_study_links": ("scripts/apply_study_links_v3.py", []),
    "build_who_regions": ("scripts/build_who_regions_v2.py", []),
    "build_income_pubyear": ("scripts/build_income_pubyear_v2.py", []),
    "build_country_income_pubyear": ("scripts/build_country_income_pubyear_v2.py", []),
    "apply_review_eval_type": ("scripts/apply_review_eval_type_v2.py", []),
    "build_daly_filter": ("scripts/build_daly_filter_v2.py", []),
    "build_disease_gbd_data": ("scripts/build_disease_gbd_data_v2.py", []),
    "build_funder_filter": ("scripts/build_funder_filter_v2.py", []),
    "build_language_filter": ("scripts/build_language_filter_v2.py", []),
    "build_study_text": ("scripts/build_study_text_v2.py", []),
    "build_region_disease_themes_who_ee": ("scripts/build_region_disease_gbd_v3.py", []),  # GBD causes (was topics)
    "build_glance_regions_who_v4": ("scripts/build_glance_regions_who_v5.py", []),
    "build_gbd_figures": ("scripts/build_gbd_figures_v3.py", []),  # manuscript burden rule (30 Nov)
    "build_income_pubyear_figures": ("scripts/build_income_pubyear_figures_v3.py", []),
    "build_income_pubyear_figures_v2": ("scripts/build_income_pubyear_figures_v4.py", []),
    "create_intervention_mix_v2": ("scripts/create_intervention_mix_v3.py", []),
    "build_intervention_redesign_v3": ("scripts/build_intervention_redesign_v4.py", []),
    "build_eval_type_figures": ("scripts/build_eval_type_figures_v2.py", []),
    "build_authorship_figures": ("scripts/build_authorship_figures_v2.py", []),
    "build_denominator_audit_v2": ("scripts/build_denominator_audit_v3.py", []),
    "build_research_burden_ratio_v2": ("scripts/build_research_burden_ratio_v3.py", []),
    "build_funder_scorecard_v3": ("scripts/build_funder_scorecard_v4.py", []),
    "build_funder_scorecard_absolute_v2": ("scripts/build_funder_scorecard_absolute_v3.py", []),
    "build_remaining_figures_reconciled_v2": ("scripts/build_remaining_figures_reconciled_v3.R", ["."]),
    "install_reconciled_figures": ("scripts/install_reconciled_figures_v2.py", []),
    "build_wellcome_funder_figure": ("scripts/build_funder_figures_v3.py", []),
    # builds exports/wellcome_themes_v16_build only; the v3.13 export (v3.11, v3.12 superseded the same day by funder-rule fixes), the archive of v3.9-final and the copy to
    # docs/figures/wellcome_priority_themes.html (+ thumbnail) were done once by hand on 30 Nov 2026 (export refuses
    # to overwrite)
    "build_wellcome_themes_v16": ("scripts/build_wellcome_analysis_gbd_v16.py", []),
    "selection_flow": ("scripts/build_selection_flow_v3.py", []),
}
if P.BASE == "v3b":  # 1 Dec 2026: v3b base adds the sense-check box (methods/sense_check_v3b.md)
    V3_SCRIPT["selection_flow"] = ("scripts/build_selection_flow_v7.py", [])
    V3_SCRIPT["build_eval_type_figures"] = ("scripts/build_eval_type_figures_v3.py", [])  # no empty "other" band
# phase 3: steps not run on v3, with the reason (printed by --list and during the run)
V3_SKIP = {
    "create_theme_rank_v2": "writes exports/ only; the site figure is build_income_pubyear_figures_v3's paper Figure 4",
}


def say(*a):
    print(*a, flush=True)


# Python steps load scripts/v3_hooks/sitecustomize.py: write-mode open() retries while Windows locks a file.
import os  # noqa: E402
ENV = {**os.environ, "PYTHONPATH": os.pathsep.join(
    [str(ROOT / "scripts" / "v3_hooks")] + ([os.environ["PYTHONPATH"]] if os.environ.get("PYTHONPATH") else []))}
LOCK_ERRORS = ("[Errno 22] Invalid argument", "[WinError 1224]", "[WinError 32]", "[Errno 13] Permission denied")


def run(name, cmd, cwd):
    LOGS.mkdir(parents=True, exist_ok=True)
    log = LOGS / f"{name}.log"
    t0 = time.time()
    for attempt in range(3):
        with open(log, "w", encoding="utf-8") as fh:
            rc = subprocess.run(cmd, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT, env=ENV).returncode
        text = log.read_text(encoding="utf-8", errors="replace")
        if rc == 0 or not any(e in text for e in LOCK_ERRORS):
            break
        # Windows held an output file open (editor / scanner); every step is safe to rerun.
        say(f"  [retry] {name}: output file locked by another process; rerunning in 5 s")
        time.sleep(5)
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
    if s["name"] in V3_SKIP:
        return None, "skip: " + V3_SKIP[s["name"]]
    v3 = V3_SCRIPT.get(s["name"])
    if not v3:
        return None, f"no v3 copy yet (phase 3: versioned copy of {s['v2']})"
    path = ROOT / v3[0]
    if not path.exists():
        return None, f"{v3[0]} missing"
    if path.suffix == ".py" and "hee_paths_v3" not in path.read_text(encoding="utf-8", errors="replace"):
        return None, f"{v3[0]} does not import hee_paths_v3"
    return v3, "ready"


# ---- key numbers (manuscript definitions: key_numbers_manuscript_v1.py) -------------------------
def _fmt(v):
    if isinstance(v, dict) and "publications" in v:
        return f"{v['publications']:,} / {v['countries']}"
    return f"{v:,}" if isinstance(v, (int, float)) else str(v)


def _same(a, b):
    if isinstance(b, dict):
        return isinstance(a, dict) and all(_same(a.get(x), b[x]) for x in b)
    if a is None:
        return False
    nd = len(str(b).split(".")[1]) if isinstance(b, float) else 0
    return round(float(a), nd) == b


def compare(old, new):
    rows = ["| Measure | v2.1 (site now) | v3 | Manuscript | Matches |", "|---|---:|---:|---:|:---:|"]
    for key, nv in new.items():
        if isinstance(nv, dict) and "publications" not in nv:
            continue
        ms = M.MANUSCRIPT.get(key)
        ok = "" if ms is None else ("yes" if _same(nv, ms) else "**no**")
        rows.append(f"| {key} | {_fmt(old.get(key, '–'))} | {_fmt(nv)} | {_fmt(ms) if ms is not None else ''} | {ok} |")
    for key in ["top_countries", "top_diseases_gbd", "top_funders_pct_of_funded", "gbd_status"]:
        rows += ["", f"**{key}**", "", "| | v2.1 | v3 |", "|---|---:|---:|"]
        o, nn = old.get(key, {}), new.get(key, {})
        rows += [f"| {x} | {o.get(x, '–')} | {nn.get(x, '–')} |" for x in dict.fromkeys([*nn, *o])]
    return "\n".join(rows)


def write_numbers():
    say("key numbers (manuscript definitions; v2.1 vs v3) ...")
    old = M.key_numbers(M.v21_paths())
    new = M.key_numbers(M.v3_paths())
    fx = P.UPSTREAM / "webapp" / "fixtures.json"
    if fx.exists():
        f = json.loads(fx.read_text(encoding="utf-8"))
        new["r_bundle_S1"] = {"studies": f["S1"]["v_studies"], "countries": f["S1"]["v_countries"]}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "key_numbers.json").write_text(json.dumps(
        {"built": time.strftime("%Y-%m-%d %H:%M"), "definitions": "scripts/key_numbers_manuscript_v1.py",
         "base": "is_eligible & !is_duplicate", "v2_1": old, "v3": new}, indent=2, ensure_ascii=False),
        encoding="utf-8")
    (OUT / "old_vs_new.md").write_text(
        "# HEE key numbers: v2.1 vs v3 vs manuscript (30 Nov 2026 draft)\n\n"
        "Computed with the manuscript's definitions (scripts/key_numbers_manuscript_v1.py).\n\n"
        + compare(old, new) + "\n", encoding="utf-8")
    checked = [x for x in M.MANUSCRIPT if x in new]
    bad = [x for x in checked if not _same(new[x], M.MANUSCRIPT[x])]
    say(f"  publications {old['publications']:,} -> {new['publications']:,}; reviews {old['reviews']:,} -> "
        f"{new['reviews']:,}; QALY or DALY {old['qaly_or_daly_pct']}% -> {new['qaly_or_daly_pct']}%")
    say(f"  manuscript check: {len(checked) - len(bad)}/{len(checked)} match")
    for x in bad:
        say(f"    differs: {x}: v3 {_fmt(new[x])} vs manuscript {_fmt(M.MANUSCRIPT[x])}")
    say(f"  wrote {(OUT / 'key_numbers.json').relative_to(ROOT)}, {(OUT / 'old_vs_new.md').relative_to(ROOT)}")


def copy_retry(src, dst, tries=20, wait=1.5):
    """shutil.copy2 that waits while Windows holds dst open (WinError 1224 / errno 13, 22: an editor or
    scanner mapping docs/data/studies.json)."""
    for i in range(tries):
        try:
            return shutil.copy2(src, dst)
        except OSError as exc:
            if i == tries - 1 or (getattr(exc, "winerror", None) not in (32, 1224) and exc.errno not in (13, 22)):
                raise
            time.sleep(wait)


def install_core():
    branch = subprocess.run(["git", "branch", "--show-current"], cwd=ROOT, capture_output=True,
                            text=True).stdout.strip()
    if branch == "main":
        sys.exit("STOP: refusing to write v3 data into docs/ on main (pushing main deploys). Use data-v3.")
    src = P.UPSTREAM_WEBAPP_DATA
    for f in CORE_JSON:
        copy_retry(src / f, P.DOCS_DATA / f)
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
        if s["name"] in V3_SKIP:
            say(f"  [skip] {s['name']}: {V3_SKIP[s['name']]}")
            continue
        if not v3:
            say(f"STOP at {s['name']}: {msg}" + (f" -- {s['note']}" if s.get("note") else ""))
            sys.exit(2)
        kind = "py" if v3[0].endswith(".py") else "r"
        run(s["name"], *cmd_for(kind, v3[0], v3[1]))
    run("reader_wording", *cmd_for("py", "scripts/clean_map_wording_v1.py", ["--render"]))
    say("all steps done.")


if __name__ == "__main__":
    main()
