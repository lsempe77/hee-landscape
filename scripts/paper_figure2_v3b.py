"""Manual fix of manuscript Figure 2 (evidence at a glance + map) for HEE v3b (1 Dec 2026).

Repaints the headline numbers and the panel A count on the draft's image (word/media/image2.png, 3300 x 2100 px):
59,898 -> 56,373 studies; 83% -> 82% full economic evaluations (46,285 / 56,373); 191 -> 189 countries; 66% open
access unchanged; 25% -> 26% report a funder (14,572 / 56,373); panel A n = 49,810 -> 46,285. The map shading is
not redrawn (country counts change by a few per cent, within the log colour bins).

    python scripts/paper_figure2_v3b.py <draft image2.png> <output png>
"""
import sys

from PIL import Image, ImageDraw, ImageFont

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
d = ImageDraw.Draw(im)
BOLD = "C:/Windows/Fonts/arialbd.ttf"


def bbox(x0, y0, x1, y1, thr=300):
    xs, ys = [], []
    for y in range(y0, y1):
        for x in range(x0, x1):
            if sum(im.getpixel((x, y))) < thr:
                xs.append(x)
                ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def repaint(region, old, new):
    x0, y0, x1, y1 = bbox(*region)
    size = 10
    while d.textbbox((0, 0), old, font=ImageFont.truetype(BOLD, size + 1))[3] - \
            d.textbbox((0, 0), old, font=ImageFont.truetype(BOLD, size + 1))[1] <= (y1 - y0 + 1):
        size += 1
    f = ImageFont.truetype(BOLD, size)
    d.rectangle((x0 - 3, y0 - 3, x1 + 3, y1 + 3), fill="white")
    bb = d.textbbox((0, 0), new, font=f)
    d.text((x0 - bb[0], y1 - bb[3] + 1), new, font=f, fill=(0, 0, 0))
    return (x0, y0, x1, y1), size


print(repaint((50, 140, 420, 260), "59,898", "56,373"))
print(repaint((690, 140, 930, 260), "83%", "82%"))
print(repaint((1335, 140, 1530, 260), "191", "189"))
print(repaint((2620, 140, 2860, 260), "25%", "26%"))
print(repaint((1255, 450, 1375, 505), "49,810", "46,285"))
im.save(dst)
