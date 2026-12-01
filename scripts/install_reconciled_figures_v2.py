"""Install the refreshed residual figures (HEE dataset v3) and check the whole gallery resolves.

v2 (30 Nov 2026; phase 3 of methods/data_update_v3_plan.md; v1 kept). Reads the manifest written by
scripts/build_remaining_figures_reconciled_v3.R in exports/data_v3_check/figure_refresh_v3 and:

  * converts each PNG to the WebP the site shows (docs/figures/*_reconciled.webp);
  * sets figure_updates.json (file, caption) and figure_copy.json (title, summary, caption) for those
    15 gallery keys, and the matching content.json gallery entries;
  * checks every gallery figure resolves to a non-empty file in docs/figures.

Unlike v1 it does not touch the archived docs/v2 and docs/v3 bundles, app.js or index.html, does not
rewrite section blurbs (phase 4 updates wording), and writes no provenance audit.

    python scripts/install_reconciled_figures_v2.py
"""
import json
import os
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hee_paths_v3 as P  # noqa: E402

ROOT = P.ROOT
DATA = ROOT / "docs" / "data"
FIG = ROOT / "docs" / "figures"
OUT = ROOT / "exports" / "data_v3_check" / "figure_refresh_v3"
N_BASE = 56349 if os.environ.get("HEE_BASE") == "v3b" else 59898  # v3b: sense-checked base (1 Dec 2026)
# Gallery keys whose site figure is built elsewhere: fig_intervention_map shows the intervention circles
# (build_intervention_redesign_v4.py, design from commit fb5b82b), not the R topic map. Added 30 Nov 2026
# (phase 4) after this installer had replaced the circles with the topic map.
KEEP = {"fig_intervention_map.webp"}


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def write(p, d, compact=False):
    text = json.dumps(d, ensure_ascii=False, separators=(",", ":")) if compact else \
        json.dumps(d, ensure_ascii=False, indent=2) + "\n"
    p.write_text(text, encoding="utf-8")


def main():
    manifest = read(OUT / "remaining_figure_manifest.json")
    counts = read(OUT / "remaining_figure_counts.json")
    if len(manifest) != 15 or counts["eligible"] != N_BASE:
        raise SystemExit(f"unexpected manifest: {len(manifest)} figures, eligible {counts['eligible']}")
    content_path = DATA / "content.json"
    content_raw = content_path.read_text(encoding="utf-8")
    compact = not content_raw.lstrip().startswith("{\n")
    content = json.loads(content_raw)
    copy, updates = read(DATA / "figure_copy.json"), read(DATA / "figure_updates.json")
    for old, info in manifest.items():
        if old in KEEP:
            continue
        png = OUT / Path(info["file"]).with_suffix(".png")
        with Image.open(png) as im:
            im.load()
            if im.width <= 1000 or im.height <= 700:
                raise SystemExit(f"{png.name}: too small ({im.width}x{im.height})")
            im.convert("RGB").save(FIG / info["file"], format="WEBP", quality=95, method=4)
        updates[old] = {"file": info["file"], "caption": info["caption"]}
        copy[old] = {k: info[k] for k in ("title", "summary", "caption")}
    n_entries = 0
    for section in content["gallery"]:
        for f in section["figs"]:
            if f["file"] in manifest and f["file"] not in KEEP:
                f.update({k: manifest[f["file"]][k] for k in ("title", "summary", "caption")})
                n_entries += 1
    write(content_path, content, compact=compact)
    write(DATA / "figure_copy.json", copy)
    write(DATA / "figure_updates.json", updates)

    missing, seen = [], set()
    for section in content["gallery"]:
        for f in section["figs"]:
            old = f["file"]
            if old in seen:
                continue
            seen.add(old)
            new = updates.get(old, {}).get("file", old)
            path = FIG / new
            if not path.is_file() or path.stat().st_size == 0:
                missing.append(f"{old} -> {new}")
    print(f"installed {len(manifest)} figures ({n_entries} gallery entries); {len(seen)} gallery figures checked, "
          f"{len(missing)} missing" + (": " + "; ".join(missing) if missing else ""))
    if missing:
        sys.exit(1)


if __name__ == "__main__":
    main()
