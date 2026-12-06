"""Verify Figure 4 renders: the four standard outputs (via verify_figure4_render_v2) and the 16-cause
Schmallenbach versions from plot_figure4_v8.py (6 Dec 2026).

For the Schmallenbach versions, reads actual SVG path coordinates (not the renderer's code) and checks:
panel 4b economic-evaluation and Schmallenbach curves against the CSVs, panel 4c curves, labels, citation,
weighted mean line, and that no DALY-uncertainty band was drawn for their line.
"""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd

import verify_figure4_render_v2 as v2

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "exports" / "figure4_v1"
NS = {"s": "http://www.w3.org/2000/svg"}
NUM = r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?"


def curve(lookup, gid, xlim, ylim):
    path = lookup[gid].find("s:path", NS)
    clip = re.fullmatch(r"url\(#(.+)\)", path.get("clip-path", "")).group(1)
    rect = lookup[clip].find("s:rect", NS)
    x0, y0, w, h = (float(rect.get(k)) for k in ("x", "y", "width", "height"))
    pts = np.array([float(x) for x in re.findall(NUM, path.get("d"))]).reshape(-1, 2)
    years = xlim[0] + (pts[:, 0] - x0) / w * (xlim[1] - xlim[0])
    vals = ylim[1] - (pts[:, 1] - y0) / h * (ylim[1] - ylim[0])
    return years, vals


def verify_schm(svg, weighted):
    root = ET.parse(svg).getroot()
    text = " ".join("".join(e.itertext()) for e in root.findall(".//s:text", NS))
    lookup = {e.get("id"): e for e in root.iter() if e.get("id")}
    k = pd.read_csv(EXP / "kld_annual_16.csv")
    s = pd.read_csv(EXP / "schmallenbach_fig2_kld_16causes.csv", comment="#")
    for needed in ("Health economic evaluations", "16 GBD level-2 causes",
                   "46,261 economic evaluations; standalone reviews excluded",
                   "KLD – economic evaluation literature",
                   "KLD – all life science and medical literature (Schmallenbach)",
                   "Nat Med 31, 3101–3109 (2025)", "https://doi.org/10.1038/s41591-025-03923-0",
                   "Shown for context", "Research–disease divergence (KLD), 2010–2023; scenarios"):
        assert needed in text, f"missing text: {needed}"
    assert "22 GBD level-2 causes" not in text and "DRAFT" not in text and "COVID" not in text
    # 4b curves: axes 2009.2-2023.9, 0-0.35
    yrs, vals = curve(lookup, "panel_4b_observed", (2009.2, 2023.9), (0, 0.35))
    assert np.allclose(yrs, k.year, atol=1e-6) and np.allclose(vals, k.kld_observed, atol=1e-7), "4b observed curve"
    yrs, vals = curve(lookup, "panel_4b_schmallenbach", (2009.2, 2023.9), (0, 0.35))
    assert len(yrs) == 12 and np.allclose(yrs, s.year, atol=1e-6), "Schmallenbach years (2010-2021)"
    assert np.allclose(vals, s.mean_kld, atol=1e-7), "Schmallenbach curve differs from published mean_kld"
    assert f"{s.mean_kld.iloc[0]:.2f}" in text and f"{s.mean_kld.iloc[-1]:.2f}" in text, "Schmallenbach end labels"
    assert not root.findall(".//s:g[@id='PolyCollection_1']", NS), "uncertainty band drawn (not wanted)"
    # 4c curves unchanged from v7 (ylim from rendered labels, as in v2)
    nums = [float("".join(e.itertext())) for e in lookup["panel_4c_axes"].findall(".//s:text", NS)
            if re.fullmatch(r"0(?:\.\d+)?", "".join(e.itertext()))]
    for key in ("observed", "research_fixed", "dalys_fixed"):
        yrs, vals = curve(lookup, f"panel_4c_{key}", (2009.6, 2023.4), (min(nums), max(nums)))
        assert np.allclose(yrs, k.year, atol=1e-6) and np.allclose(vals, k[f"kld_{key}"], atol=1e-7), f"4c {key}"
    if weighted:
        mean = float(np.average(k.kld_observed, weights=k.studies_with_cause))
        assert f"Publication-weighted mean annual KLD = {mean:.4f}" in text
        _, vals = curve(lookup, "publication_weighted_mean", (2009.2, 2023.9), (0, 0.35))
        assert np.allclose(vals, mean, atol=1e-7), "weighted mean line"


def main():
    v2.main()
    for weighted in (False, True):
        stem = "figure4_styled_16causes_schmallenbach" + ("_weighted" if weighted else "")
        for ext in ("png", "pdf", "svg"):
            assert (EXP / f"{stem}.{ext}").stat().st_size > 0
        verify_schm(EXP / f"{stem}.svg", weighted)
        print(f"PASS: {stem}: 4b economic-evaluation and Schmallenbach curves, 4c curves, labels, citation")


if __name__ == "__main__":
    main()
