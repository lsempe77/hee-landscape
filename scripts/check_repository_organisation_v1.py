"""Check archive integrity, unchanged deployment assets and retained dependencies.

This is an organisation check, not independent scientific verification.
Writes methods/organisation_checks_20261203.json. Run from any directory.
"""
import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    manifest = json.loads((ROOT / "Archive/organisation_manifest_20261203.json").read_text(encoding="utf-8"))
    checks = []

    def check(name, ok, detail):
        checks.append({"check": name, "passed": bool(ok), "detail": detail})
        print(("PASS " if ok else "FAIL ") + name + ": " + str(detail))

    labels = {x["path"]: x["sha256_after_label"] for x in manifest["documentation_labels"]}
    bad = []
    for row in manifest["moves"]:
        path = ROOT / row["destination"]
        expected = labels.get(row["destination"], row["sha256_after_move"])
        if not path.is_file() or sha(path) != expected:
            bad.append(row["destination"])
        if (ROOT / row["source"]).exists() and row["reason"] != "Outdated navigation documentation; replaced by current index":
            bad.append("old location still exists: " + row["source"])
    check("archived files and document labels", not bad, bad or f"{len(manifest['moves'])} verified moves")
    bad = [name for name, digest in manifest["site_sha256_before"].items()
           if not (ROOT / name).is_file() or sha(ROOT / name) != digest]
    check("live deployment files unchanged", not bad, bad or f"{len(manifest['site_sha256_before'])} files unchanged")
    scattered = []
    for top in ("scripts", "methods", "exports"):
        scattered.extend(str(p.relative_to(ROOT)) for p in (ROOT / top).rglob("*")
                         if p.is_dir() and p.name.lower() == "archive")
    check("single archive root", not scattered, scattered or "Archive/ only")
    provenance = json.loads((ROOT / "exports/manuscript_figure2_v5/source_data/provenance.json").read_text(encoding="utf-8"))
    bad = [r["current_path"] for r in provenance if sha(ROOT / r["current_path"]) != r["sha256"]]
    check("Figure 2 source inputs unchanged", not bad, bad or f"{len(provenance)} files verified")
    validation = json.loads((ROOT / "exports/figure4_v1/validation_report.json").read_text(encoding="utf-8"))
    bad = [name for name, digest in validation["sha256"].items()
           if not (ROOT / name).is_file() or sha(ROOT / name) != digest]
    check("current Figure 4 validation and hashes", validation["status"] == "passed" and not bad,
          bad or f"{len(validation['steps'])} stages passed; source/artifact hashes match")
    # Compare local imports with the pre-move module inventory. External package
    # availability and arbitrary dynamically constructed paths are separate issues.
    known = set(manifest["active_scripts"]) | {Path(r["source"]).stem for r in manifest["moves"] if r["source"].startswith("scripts/") and r["source"].endswith(".py")}
    local = {p.stem for p in (ROOT / "scripts").glob("*.py")}
    missing = []
    for path in (ROOT / "scripts").glob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [x.name.split(".")[0] for x in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module.split(".")[0]]
            missing.extend(f"{path.name}: {n}" for n in names if n in known and n not in local)
    check("retained local Python imports", not missing, missing or f"{len(local)} modules parsed")
    for folder, names in {
        "exports/manuscript_figure2_v5": ["figure2.png", "figure2.pdf", "figure2.svg"],
        "exports/manuscript_figure3_v5": ["figure3_v5.png", "figure3_v5.html", "research_gap_numbers.json"],
        "exports/figure4_v1": [f"figure4_styled_{n}causes{s}.{e}" for n in (22, 16) for s in ("", "_weighted") for e in ("png", "pdf", "svg")],
    }.items():
        missing = [n for n in names if not (ROOT / folder / n).is_file()]
        check("current outputs: " + folder, not missing, missing or f"{len(names)} files present")
    env = dict(os.environ, HEE_BASE="v3b", PYTHONIOENCODING="utf-8")
    for script, args in [("check_site_features.py", []), ("check_site_figures.py", []), ("rebuild_v3_v2.py", ["--list"])]:
        result = subprocess.run([sys.executable, str(ROOT / "scripts" / script), *args], cwd=ROOT,
                                env=env, capture_output=True, text=True, encoding="utf-8")
        check("command: " + script + " " + " ".join(args), result.returncode == 0, result.stdout + result.stderr)
    tracked = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    lower = [p for p in tracked if p.startswith("archive/")]
    check("Git archive path casing", not lower, lower[:5] or "all archive index paths use Archive/")
    report = {"utc": datetime.now(timezone.utc).isoformat(), "status": "passed" if all(x["passed"] for x in checks) else "failed",
              "checks": checks, "limits": ["Static Python import analysis does not resolve arbitrary dynamically constructed paths or all R dependencies.",
                                             "This cleanup does not certify new scientific analyses or a browser startup test."]}
    (ROOT / "methods/organisation_checks_20261203.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    raise SystemExit(0 if report["status"] == "passed" else 1)


if __name__ == "__main__":
    main()
