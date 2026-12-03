"""Rebuild and validate current Figure 4; fail closed and save logs/provenance.

Run from any directory: python scripts/run_figure4_validation_v2.py
Uses private local data. Does not publish, commit, or claim optional sensitivities passed.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "exports" / "figure4_v1"
STEPS = [
    "build_figure4_data_v3.py", "test_figure4_v3.py", "verify_figure4_v3.py",
    "reconcile_figure4_v2.py", "regress_figure4_4a_v2.py", "plot_figure4_v7.py",
    "verify_figure4_render_v2.py", "test_figure4_render_v2.py",
]


def main():
    logs = OUT / "validation_logs"
    logs.mkdir(parents=True, exist_ok=True)
    report = {"started_utc": datetime.now(timezone.utc).isoformat(), "status": "running",
              "main": "22", "appendix": "16", "panel_c_axis": "KLD", "period": [2010, 2023],
              "steps": [], "limits": ["Numerical agreement does not validate modelling assumptions.",
              "Bias diagnostic assumes multinomial links; not an exact correction.",
              "Optional sensitivities and total uncertainty are not certified by this run."]}
    target = OUT / "validation_report.json"
    target.write_text(json.dumps(report, indent=2), encoding="utf-8")
    env = dict(os.environ, HEE_BASE="v3b", PYTHONIOENCODING="utf-8")
    for script in STEPS:
        print("RUN " + script, flush=True)
        result = subprocess.run([sys.executable, str(ROOT / "scripts" / script)], cwd=ROOT,
                                env=env, capture_output=True, text=True, encoding="utf-8")
        (logs / (script + ".log")).write_text(result.stdout + result.stderr, encoding="utf-8")
        report["steps"].append({"script": script, "exit_code": result.returncode,
                                "log": "validation_logs/" + script + ".log"})
        if result.returncode:
            report["status"] = "failed"
            target.write_text(json.dumps(report, indent=2), encoding="utf-8")
            print(result.stdout + result.stderr)
            raise SystemExit(result.returncode)
        print("PASS " + script, flush=True)
    files = [ROOT / "scripts" / s for s in STEPS] + [Path(__file__)]
    files += list(OUT.glob("*.csv")) + [OUT / "figure4_summary.json"]
    files += [OUT / f"figure4_styled_{n}causes.{ext}" for n in (22, 16) for ext in ("png", "pdf", "svg")]
    files += [OUT / f"figure4_styled_{n}causes_weighted.{ext}" for n in (22, 16) for ext in ("png", "pdf", "svg")]
    files += [ROOT / "methods" / n for n in ("figure4_current_decisions.md", "figure4_kld_plan_v3.md", "figure4_formula_sheet_v4.md")]
    report["sha256"] = {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    report["status"] = "passed"
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    target.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("ALL PASS: " + str(target), flush=True)


if __name__ == "__main__":
    main()
