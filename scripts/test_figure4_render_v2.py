"""Negative controls: rendered-figure validation must detect corrupted outputs."""
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from verify_figure4_render_v2 import EXP, NS, verify_svg


class TestRenderedFigure(unittest.TestCase):
    def rejected(self, mutate):
        tree = ET.parse(EXP / "figure4_styled_22causes.svg")
        mutate(tree.getroot())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "corrupted.svg"
            tree.write(path, encoding="utf-8")
            with self.assertRaises(AssertionError):
                verify_svg(path, str(EXP / "kld_annual_22.csv"), "main")

    def test_shifted_curve_is_rejected(self):
        def mutate(root):
            group = next(e for e in root.iter() if e.get("id") == "panel_4c_observed")
            node = group.find("s:path", NS)
            node.set("d", node.get("d").replace("M ", "M 0 ", 1))
        # Alter a numeric coordinate while preserving a valid M/L path.
        def shift(root):
            import re
            group = next(e for e in root.iter() if e.get("id") == "panel_4c_observed")
            node = group.find("s:path", NS)
            node.set("d", re.sub(r"M\s+([\d.]+)", lambda m: "M " + str(float(m[1]) + 5), node.get("d"), count=1))
        self.rejected(shift)

    def test_wrong_role_is_rejected(self):
        # the role is carried by the cause set in the footer since the header label was removed (3 Dec 2026)
        def mutate(root):
            node = next(e for e in root.findall(".//s:text", NS) if "22 GBD level-2 causes." in "".join(e.itertext()))
            node.text = "".join(node.itertext()).replace("22 GBD level-2 causes.", "16 GBD level-2 causes.")
        self.rejected(mutate)

    def test_draft_label_is_rejected(self):
        def mutate(root):
            node = next(e for e in root.findall(".//s:text", NS) if "Health economic evaluations" in "".join(e.itertext()))
            node.text = "DRAFT · Health economic evaluations"
        self.rejected(mutate)

    def test_percentage_axis_label_is_rejected(self):
        def mutate(root):
            node = next(e for e in root.findall(".//s:text", NS) if "Research–disease divergence (KLD)," in "".join(e.itertext()))
            node.text = "% change from the observed 2010 divergence"
        self.rejected(mutate)


if __name__ == "__main__":
    unittest.main()
