"""Manual fix of manuscript Figure 1 (study selection) for HEE v3b (1 Dec 2026).

Edits the draft's image (word/media/image1.png of HEE_manuscript-Nov-30-2026.docx) instead of redrawing it: inserts a
300 px band below the duplicate-publications box with an "Excluded at the sense check" box (3,525: 2,245 / 45 / 1,235),
extends the main line, re-routes the "recovered" arrow and changes the included total to 56,373. Coordinates were
measured on that image (2700 x 3300 px).

    python scripts/paper_figure1_v3b.py <draft image1.png> <output png>
"""
import sys

from PIL import Image, ImageDraw, ImageFont

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
W, H0 = im.size
CUT, H = 2940, 300
out = Image.new("RGB", (W, H0 + H), "white")
out.paste(im.crop((0, 0, W, CUT)), (0, 0))
out.paste(im.crop((0, CUT, W, H0)), (0, CUT + H))
d = ImageDraw.Draw(out)
BLACK = (0, 0, 0)
FONT, BOLD = "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"


def fit(path, text, width):
    """Font size whose rendering of `text` is `width` px wide (matches the draft's type)."""
    for s in range(14, 60):
        f = ImageFont.truetype(path, s)
        if d.textlength(text, font=f) >= width:
            return f
    return ImageFont.truetype(path, 40)


f_title = fit(FONT, "Duplicate publications removed (same DOI and title)", 728)
f_n = fit(BOLD, "n = 59,898", 151)
f_line = fit(FONT, "EPPI-Reviewer duplicate check: 446,036", 523)

# main line through the band (x 898-900) and the re-routed recovered arrow
d.rectangle((898, CUT - 2, 900, CUT + H + 2), fill=BLACK)
d.rectangle((540, 2836, 888, CUT + H + 20), fill="white")
d.rectangle((537, 2832, 556, 2842), fill="white")               # old arrow stub at the recovered box corner
d.rectangle((840, CUT + H + 2, 889, CUT + H + 23), fill="white")  # old arrowhead above the included box
d.line((534, 2833, 888, CUT + H + 12), fill=BLACK, width=3)

# sense-check box: same x as the duplicate boxes (1461-2250), grey fill, black border
x0, x1, y0, y1 = 1461, 2250, CUT + 22, CUT + H - 18
d.rectangle((x0, y0, x1, y1), fill=(243, 243, 242), outline=BLACK, width=3)
lines = [("Excluded at the sense check", f_title), ("n = 3,525", f_n),
         ("Eligibility not confirmed at extraction: 2,245", f_line), ("No usable evaluation type: 45", f_line),
         ("Cost-minimisation, budget impact or", f_line), ("cost of illness: 1,235", f_line)]
step = 37
y = (y0 + y1) / 2 - step * (len(lines) - 1) / 2
for text, f in lines:
    d.text(((x0 + x1) / 2, y), text, font=f, fill=BLACK, anchor="mm")
    y += step
ym = (y0 + y1) // 2
d.rectangle((900, ym - 1, x0 - 14, ym + 1), fill=BLACK)
d.polygon([(x0 - 16, ym - 9), (x0, ym), (x0 - 16, ym + 9)], fill=BLACK)

# included total
d.rectangle((790, 3040 + H, 1010, 3076 + H), fill=(251, 239, 230))
d.text((899, 3058 + H), "n = 56,373", font=f_n, fill=BLACK, anchor="mm")
out.save(dst)
print(dst, out.size)
