"""Manuscript Figure 2 (HEE v3b, 56,349 studies; 1 Dec 2026): the four chosen panels in one figure.

Choices from exports/manuscript_overview_v4/Figure 2.docx ("Final"):
  A2 = manuscript_overview_v3/panel_a.png   (build_manuscript_panel_a_v3.py)
  B1 = manuscript_overview_v4/panel_b.png   (bubble map)
  C1 = manuscript_overview_v4/panel_c.png   (stacked area)
  D2 = manuscript_overview_v4/panel_d_v2.png (dumbbell)

Tiles the existing 300-dpi panel PNGs 2 x 2 under the overall title and subtitle from the docx and adds the panel
notes below. Nothing is recomputed; rebuild the panels first if the data change. Output goes to
exports/manuscript_figure2_v1/ (PNG at 300 dpi and a PDF with the same raster panels).
"""
from pathlib import Path
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.image as mpimg  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "exports"
OUT = EX / "manuscript_figure2_v1"

PANELS = [
    EX / "manuscript_overview_v3" / "panel_a.png",
    EX / "manuscript_overview_v4" / "panel_b.png",
    EX / "manuscript_overview_v4" / "panel_c.png",
    EX / "manuscript_overview_v4" / "panel_d_v2.png",
]
NOTES = [
    EX / "manuscript_overview_v4" / "panel_a_note.txt",
    EX / "manuscript_overview_v4" / "panel_b_note.txt",
    EX / "manuscript_overview_v4" / "panel_c_note.txt",
    EX / "manuscript_overview_v4" / "panel_d_note.txt",
]
TITLE = "Health economic evidence is growing fast, with a growing share in LMICs"
SUBTITLE = "Health economic evidence, 2010-2026"

FONT = "Arial"
INK, GREY = "#1a1a1a", "#7a7a7a"


def main() -> None:
    imgs = [mpimg.imread(p) for p in PANELS]
    h, w = imgs[0].shape[:2]
    assert all(i.shape[:2] == (h, w) for i in imgs), "panels differ in size"

    notes = " ".join(p.read_text(encoding="utf-8").strip() for p in NOTES)
    note_lines = textwrap.wrap(notes, 320)

    dpi = 300
    pw, ph = w / dpi, h / dpi            # each panel at its native size (7.2 x 4.6 in)
    gap = 0.15
    head = 0.95
    foot = 0.2 + 0.17 * len(note_lines)
    W = 2 * pw + gap
    H = head + 2 * ph + gap + foot

    fig = plt.figure(figsize=(W, H), dpi=dpi, facecolor="white")
    plt.rcParams["font.family"] = FONT
    fig.text(0.18 / W, 1 - 0.38 / H, TITLE, fontsize=19, weight="bold", color=INK, va="baseline")
    fig.text(0.18 / W, 1 - 0.70 / H, SUBTITLE, fontsize=13, color=GREY, va="baseline")

    for k, img in enumerate(imgs):
        r, c = divmod(k, 2)
        x0 = c * (pw + gap)
        y0 = H - head - (r + 1) * ph - r * gap
        ax = fig.add_axes([x0 / W, y0 / H, pw / W, ph / H])
        ax.imshow(img, interpolation="none")
        ax.set_axis_off()

    fig.text(0.18 / W, (foot - 0.15) / H, "\n".join(note_lines), fontsize=7, color=GREY, va="top",
             linespacing=1.45)

    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"figure2.{ext}", dpi=dpi, facecolor="white")
    (OUT / "figure2_notes.txt").write_text(notes + "\n", encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
