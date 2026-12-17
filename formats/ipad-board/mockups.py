"""Layout mockups for a board-mode reel on ONE real frame of the Zoom recording, to show the creator before building.
Writes A_centred.png, B_follow.png, C_split.png (face top), C2_wide.png / C2_zoom.png (C flipped: board top, face bottom) and previews.
Captions are placeholders in Inter, or Arial Bold on macOS / Windows (layout only, not the onest set). Crops are for a 1920x1334 Zoom recording; change them for another setup.
usage: python3 formats/ipad-board/mockups.py <frame.png> <out-dir>     (frame: ffmpeg -ss 470 -i src.mp4 -frames:v 1 frame.png)
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

src = Image.open(sys.argv[1]).convert("RGB"); out = sys.argv[2]
W, H = 1080, 1920
# A bold font with Cyrillic: Inter on Linux, Arial Bold on macOS / Windows.
FONTS = ["/usr/share/fonts/opentype/inter/Inter-Bold.otf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"]
B = next((f for f in FONTS if os.path.exists(f)), None) or sys.exit("no bold font found: add one to FONTS in mockups.py")
f_big, f_sm = ImageFont.truetype(B, 74), ImageFont.truetype(B, 30)
CAM = (1600, 0, 1920, 180)          # Zoom webcam box
CAM_NOTAG = (1600, 0, 1920, 150)    # same, above the name tag
BOARD = (0, 190, 1700, 1240)        # board without toolbar / palette / webcam box


def label(d, t):
    d.rounded_rectangle((24, 24, 40 + d.textlength(t, font=f_sm) + 16, 74), 12, fill=(255, 214, 0)); d.text((40, 32), t, font=f_sm, fill=(0, 0, 0))


def cap(d, y):
    for i, (t, col) in enumerate([("энэ бол", (20, 20, 20)), ("Agents.md", (0, 93, 235))]):
        w = d.textlength(t, font=f_big); d.text(((W - w) / 2, y + i * 92), t, font=f_big, fill=col)


def canvas():
    im = Image.new("RGB", (W, H), (253, 253, 253)); return im, ImageDraw.Draw(im)


def circle(img, dia):
    s = min(img.size); c = img.crop(((img.width - s) // 2, 0, (img.width + s) // 2, s)).resize((dia, dia), Image.LANCZOS)
    m = Image.new("L", (dia, dia), 0); ImageDraw.Draw(m).ellipse((0, 0, dia - 1, dia - 1), fill=255); return c, m


ims = {}
a, d = canvas(); a.paste(src.resize((W, int(W * src.height / src.width)), Image.LANCZOS), (0, 620)); cap(d, 380); label(d, "A  whole screen, centred"); ims["A_centred"] = a
b, d = canvas(); b.paste(src.crop((560, 150, 560 + 1080, 1240)), (0, 440)); cap(d, 190)
c, m = circle(src.crop(CAM), 230); b.paste(c, (W - 290, H - 320), m); label(d, "B  follow the pen, 1:1 sharp"); ims["B_follow"] = b
cc, d = canvas(); cc.paste(src.crop(CAM).resize((W, int(W * 180 / 320)), Image.LANCZOS), (0, 0))
bd = src.crop(BOARD).resize((W, round(W * 1050 / 1700)), Image.LANCZOS); cc.paste(bd, (0, 700)); cap(d, 1440); label(d, "C  face top, board bottom"); ims["C_split"] = cc
face = src.crop(CAM_NOTAG).resize((W, round(W * 150 / 320)), Image.LANCZOS)
for key, board, tag in (("C2_wide", bd, "C flipped: whole board"), ("C2_zoom", src.crop((600, 420, 1680, 1120)), "C flipped: zoomed on the pen (1:1)")):
    im, d = canvas(); im.paste(board, (0, 200)); cap(d, 930); im.paste(face, (0, 1200))
    d.rectangle((0, 0, W, 190), outline=(255, 0, 0), width=3); d.rectangle((0, 1700, W, H - 1), outline=(255, 0, 0), width=3)   # approx. Instagram UI zones
    label(d, tag); ims[key] = im
for k, im in ims.items():
    im.save(f"{out}/{k}.png")
pv = Image.new("RGB", (W * 5 + 160, H), (30, 30, 30))
for i, k in enumerate(ims): pv.paste(ims[k], (i * (W + 40), 0))
pv.resize((pv.width // 3, pv.height // 3), Image.LANCZOS).save(f"{out}/preview_all.png")
print("wrote", ", ".join(ims), "+ preview_all.png to", out)
