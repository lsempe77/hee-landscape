"""Check actual panel 4c SVG curves against the independently verified CSVs.

Uses SVG path coordinates, not the renderer's Python functions. Rejects percentage
curves, missing years, swapped scenarios and obsolete main/appendix labels.
"""
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "exports" / "figure4_v1"
NS = {"s": "http://www.w3.org/2000/svg"}


def verify_svg(path, csv_path, role):
    root = ET.parse(path).getroot()
    text = " ".join("".join(e.itertext()) for e in root.findall(".//s:text", NS))
    n = len(pd.read_csv(csv_path.replace("kld_annual", "kld_cause_shares")).cause.unique())
    assert "Health economic evaluations" in text, "wrong uppermost title"
    assert "Does research align with disease burden? Research shares and trends in alignment over time" in text, "wrong main title"
    assert "46,261 economic evaluations; standalone reviews excluded" in text, "wrong population label"
    # owner, 3 Dec 2026: no header role label; the role is checked through the cause set (main 22, appendix 16)
    assert "DRAFT" not in text, "draft label in figure (removed, owner 3 Dec 2026)"
    assert f"{ {'main': 22, 'appendix': 16}[role]} GBD level-2 causes" in text, "wrong main/appendix role"
    assert f"{n} GBD level-2 causes" in text, "wrong cause set"
    assert "Research–disease divergence (KLD), 2010–2023; scenarios" in text, "wrong panel 4c axis/period"
    assert "Source paper, 2021" not in text and "COVID" not in text, "obsolete annotation"
    assert "Schmallenbach" not in text and "source paper" not in text.lower(), "source paper mentioned in visual (owner, 3 Dec 2026)"
    assert "% change from the observed 2010" not in text, "percentage axis exported as current"
    data = pd.read_csv(csv_path)
    assert data.year.tolist() == list(range(2010, 2024)), "missing/duplicated years"
    lookup = {e.get("id"): e for e in root.iter() if e.get("id")}
    axes = lookup["panel_4c_axes"]
    # Recover y limits from the actual rendered numeric labels inside these axes.
    nums = []
    for e in axes.findall(".//s:text", NS):
        s = "".join(e.itertext())
        if re.fullmatch(r"0(?:\.\d+)?", s):
            nums.append(float(s))
    lo, hi = min(nums), max(nums)
    assert lo == 0 and hi >= 0.30, "expected zero-based KLD axis"
    for key in ("observed", "research_fixed", "dalys_fixed"):
        group = lookup[f"panel_4c_{key}"]
        path_node = group.find("s:path", NS)
        assert path_node is not None
        clip_id = re.fullmatch(r"url\(#(.+)\)", path_node.get("clip-path", "")).group(1)
        rect = lookup[clip_id].find("s:rect", NS)
        x0, y0, width, height = (float(rect.get(k)) for k in ("x", "y", "width", "height"))
        coords = np.array([float(x) for x in re.findall(r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?", path_node.get("d"))]).reshape(-1, 2)
        assert len(coords) == 14, f"{key}: missing plotted annual points"
        years = 2009.6 + (coords[:, 0] - x0) / width * (2023.4 - 2009.6)
        values = hi - (coords[:, 1] - y0) / height * (hi - lo)
        assert np.allclose(years, data.year, atol=1e-6, rtol=0), f"{key}: plotted years differ"
        assert np.allclose(values, data[f"kld_{key}"], atol=1e-7, rtol=0), f"{key}: SVG curve differs from absolute KLD"
        assert f"{data[f'kld_{key}'].iloc[-1]:.3f}" in text, f"{key}: wrong endpoint label"
    # owner, 3 Dec 2026: the 2010-2023 percentage-change sentence is no longer shown in the footnote
    assert "2010–2023 change:" not in text and "small-sample bias adjustment" not in text, "footer change sentence reinstated"
    assert f"{int(data.links.iloc[-1]):,} (2023)" in text, "wrong endpoint link count"
    return True


def main():
    for n, role in (("22", "main"), ("16", "appendix")):
        base = EXP / f"figure4_styled_{n}causes"
        for ext in ("png", "pdf", "svg"):
            assert base.with_suffix("." + ext).stat().st_size > 0
        verify_svg(base.with_suffix(".svg"), str(EXP / f"kld_annual_{n}.csv"), role)
        weighted = EXP / f"figure4_styled_{n}causes_weighted.svg"
        verify_svg(weighted, str(EXP / f"kld_annual_{n}.csv"), role)
        data = pd.read_csv(EXP / f"kld_annual_{n}.csv")
        mean = float(np.average(data.kld_observed, weights=data.studies_with_cause))
        tree = ET.parse(weighted)
        labels = " ".join("".join(e.itertext()) for e in tree.findall(".//s:text", NS))
        assert f"Publication-weighted mean annual KLD = {mean:.4f}" in labels
        group = next(e for e in tree.getroot().iter() if e.get("id") == "publication_weighted_mean")
        path = group.find("s:path", NS)
        points = np.array([float(x) for x in re.findall(r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?", path.get("d"))]).reshape(-1, 2)
        assert np.allclose(points[:, 1], points[0, 1]), "weighted mean line is not horizontal"
        lookup = {e.get("id"): e for e in tree.getroot().iter() if e.get("id")}
        clip = re.fullmatch(r"url\(#(.+)\)", path.get("clip-path")).group(1)
        rect = lookup[clip].find("s:rect", NS)
        ymax = .3 if data.kld_observed.max() < .26 else .35
        actual = ymax * (1 - (points[0, 1] - float(rect.get("y"))) / float(rect.get("height")))
        assert abs(actual - mean) < 1e-7, "weighted mean line differs from unique-publication-weighted KLD"
        print(f"PASS: {n}-cause {role}: three SVG curves, 14 years, KLD axis, roles, endpoints and footer")


if __name__ == "__main__":
    main()
