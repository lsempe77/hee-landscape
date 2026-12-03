"""Inspect/archive superseded versions without moving live site assets.

Run without arguments to write a plan to tmp/organisation_plan.json.
--apply executes that plan; moves are confined to this repository and hashed.
The archive is historical: archived scripts are not supported entry points.
"""
import argparse
import ast
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SELF = Path(__file__).name


def checked(path):
    path = Path(path).resolve()
    assert path.is_relative_to(ROOT) and path != ROOT, str(path)
    return path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def runtime_tree(path):
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant) and isinstance(node.body[0].value.value, str):
                node.body = node.body[1:]
    return tree


def inventory():
    scripts = {p.stem: p for p in (ROOT / "scripts").glob("*.py") if p.name != SELF}
    groups = {}
    for stem in scripts:
        m = re.fullmatch(r"(.+)_v(\d+)", stem)
        if m:
            groups.setdefault(m[1], []).append((int(m[2]), stem))
    candidates = set()
    for base, versions in groups.items():
        latest = max(n for n, _ in versions)
        candidates.update(stem for n, stem in versions if n < latest)
        if base in scripts:
            candidates.add(base)
    candidates.update(s for s in scripts if "oct19" in s)
    candidates.update({"create_wellcome_by_year_oct20", "build_overview_figure"} & scripts.keys())
    # These panel drafts are superseded; panel d v1 remains the source-data builder.
    for stem in scripts:
        if re.fullmatch(r"build_manuscript_panel_[abcd]_v\d+", stem):
            candidates.add(stem)
    required = {"build_manuscript_panel_a_v5", "build_manuscript_panel_b_v5",
                "build_manuscript_panel_c_v4", "build_manuscript_panel_d_v1"}
    dependencies, constants = {}, {}
    for stem, path in scripts.items():
        tree = runtime_tree(path)
        refs, strings = set(), []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                refs.update(x.name.split(".")[0] for x in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                refs.add(node.module.split(".")[0])
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                strings.append(node.value)
                refs.update(re.findall(r"(?:scripts/)?([A-Za-z_][\w]*)\.py\b", node.value))
                if node.value in scripts:
                    refs.add(node.value)
        dependencies[stem] = sorted(refs & scripts.keys())
        constants[stem] = strings
    active = (set(scripts) - candidates) | required
    while True:
        expanded = active | {d for s in active for d in dependencies[s]}
        if expanded == active:
            break
        active = expanded
    retired = sorted(set(scripts) - active)
    retained = {s: sorted(p for p in active if s in dependencies[p]) or ["current source-data builder"]
                for s in sorted(candidates & active)}
    return scripts, active, retired, retained, constants


def plan():
    scripts, active, retired, retained, constants = inventory()
    moves = []

    def add(src, dst, reason):
        src, dst = checked(src), checked(dst)
        if src.is_file():
            assert not src.is_relative_to(ROOT / "docs"), "Never archive live deployment assets"
            relative_destination = dst.relative_to(ROOT).as_posix()
            if relative_destination.split("/")[0].lower() == "archive":
                relative_destination = "Archive/" + relative_destination.split("/", 1)[1]
            moves.append({"source": src.relative_to(ROOT).as_posix(),
                          "destination": relative_destination,
                          "sha256_before": digest(src), "reason": reason})

    def folder(src, dst, reason):
        if src.exists():
            for p in sorted(src.rglob("*")):
                if p.is_file() and "__pycache__" not in p.parts:
                    add(p, dst / p.relative_to(src), reason)

    for name in retired:
        add(scripts[name], ROOT / "Archive/scripts" / scripts[name].name, "Superseded; no active import/runtime-script reference")
    for p in (ROOT / "scripts").glob("*oct19*.R"):
        add(p, ROOT / "Archive/scripts" / p.name, "Superseded October manuscript renderer")
    for area in ("scripts", "methods"):
        folder(ROOT / area / "archive", ROOT / "Archive" / area, "Consolidate existing archive")
    folder(ROOT / "exports/figure4_v1/archive", ROOT / "Archive/exports/figure4", "Consolidate Figure 4 history")
    standalone = ROOT / "exports/wellcome_themes_standalone_2026-11-25_v3"
    folder(standalone / "Archive", ROOT / "Archive/exports/wellcome_priority_themes", "Consolidate superseded standalone pages")
    folder(ROOT / "manuscript figures Oct 19", ROOT / "Archive/exports/manuscript_figures_20261019", "Superseded October package; current map boundary asset separated first")
    for p in sorted((ROOT / "exports").iterdir()):
        if not p.is_dir():
            continue
        old = bool(re.fullmatch(r"manuscript_figure2_v[1-4]|manuscript_figure3_v[34]|manuscript_overview_v[1-5]", p.name))
        old = old or "v3snapshot_20261201" in p.name or p.name == "wellcome_themes_v15_build"
        old = old or p.name in {"manuscript_v2_HEE_audit", "overview_figure_2026-10-14", "wellcome_by_year_2026-10-20"}
        if old:
            users = [s for s in active if any(p.name in t for t in constants[s])]
            if users:
                retained["OUTPUT:" + p.name] = users
            else:
                folder(p, ROOT / "Archive/exports" / p.name, "Superseded outputs; no active runtime path after source-data separation")
    for p in (ROOT / "exports/manuscript_v3b").glob("*56373*"):
        add(p, ROOT / "Archive/exports/manuscript_v3b_56373" / p.name, "Superseded pre-correction v3b snapshot")
    for name in ("funder_types_v3.csv",):
        p = ROOT / "exports/manuscript_v3b" / name
        if p.exists():
            add(p, ROOT / "Archive/exports/manuscript_v3" / p.name, "Superseded v3 classification snapshot")
    # Explicitly superseded documentation is retained with its original filename.
    for area in ("scripts", "methods"):
        add(ROOT / area / "README.md", ROOT / "Archive" / area / "README_before_20261203.md", "Outdated navigation documentation; replaced by current index")
    for name in ("data_update_v3_plan.md", "data_update_v3_summary.md"):
        add(ROOT / "methods" / name, ROOT / "Archive/methods" / name, "Historical v3 transition; current eligibility is documented in sense_check_v3b.md")
    # References in other folders cannot make an archive publicly visible: docs is
    # the deployment root. Record its complete bytes to verify that it is unchanged.
    site = {p.relative_to(ROOT).as_posix(): digest(p) for p in (ROOT / "docs").rglob("*") if p.is_file()}
    result = {"date": "2026-12-03", "archive_root": "Archive", "moves": moves,
              "retained_dependencies": retained, "active_scripts": sorted(active), "site_sha256_before": site}
    (ROOT / "tmp").mkdir(exist_ok=True)
    (ROOT / "tmp/organisation_plan.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def apply(data):
    # Windows folder names are case-insensitive; Git's paths are not. Normalise
    # via a checked intermediate path, without deleting or overwriting anything.
    existing = next((p for p in ROOT.iterdir() if p.is_dir() and p.name.lower() == "archive"), None)
    if existing and existing.name != "Archive":
        temp = checked(ROOT / ".archive_case_20261203")
        assert not temp.exists()
        checked(existing).rename(temp)
        temp.rename(checked(ROOT / "Archive"))
    for row in data["moves"]:
        src, dst = checked(ROOT / row["source"]), checked(ROOT / row["destination"])
        assert digest(src) == row["sha256_before"], row["source"]
        assert not dst.exists(), f"Archive collision: {dst}"
        dst.parent.mkdir(parents=True, exist_ok=True)
        src.rename(dst)
        assert digest(dst) == row["sha256_before"]
        row["sha256_after_move"] = digest(dst)
    # Empty directories only, after all individually verified file moves.
    for top in (ROOT / "scripts/archive", ROOT / "methods/archive", ROOT / "exports"):
        if top.exists():
            for p in sorted((p for p in top.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
                if not any(p.iterdir()):
                    checked(p).rmdir()
            if top.name == "archive" and not any(top.iterdir()):
                checked(top).rmdir()
    for name, sha in data["site_sha256_before"].items():
        assert digest(ROOT / name) == sha, f"Live site changed: {name}"
    data["site_unchanged"] = True
    target = ROOT / "Archive/organisation_manifest_20261203.json"
    if target.exists():
        previous = json.loads(target.read_text(encoding="utf-8"))
        data["moves"] = previous["moves"] + data["moves"]
        data["site_sha256_before"] = previous["site_sha256_before"]
    target.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Moved and hash-verified {len(data['moves'])} files. All {len(data['site_sha256_before'])} live-site files unchanged.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    data = plan()
    print(f"Planned {len(data['moves'])} moves; retained {len(data['retained_dependencies'])} dependencies for review.")
    if args.apply:
        apply(data)
