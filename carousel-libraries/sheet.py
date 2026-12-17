#!/usr/bin/env python3
"""python3 sheet.py out/<spec>/<theme> [width_per_slide=432] -> <theme>-sheet.png: all slides in one row, to look at them together."""
import sys
from pathlib import Path
from PIL import Image

d = Path(sys.argv[1])
w = int(sys.argv[2]) if len(sys.argv) > 2 else 432
ims = [Image.open(p).convert("RGB") for p in sorted(d.glob("slide-*.png"))]
h = round(ims[0].height * w / ims[0].width)
gap = 12
sheet = Image.new("RGB", (len(ims) * w + (len(ims) + 1) * gap, h + 2 * gap), (24, 24, 28))
for k, im in enumerate(ims):
    sheet.paste(im.resize((w, h), Image.LANCZOS), (gap + k * (w + gap), gap))
out = d / f"{d.name}-sheet.png"
sheet.save(out)
print(out)
