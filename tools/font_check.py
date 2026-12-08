# -*- coding: utf-8 -*-
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

for path in ["fonts_src/ark-pixel-12px-proportional-zh_hans.ttf", "work/font/ark_subset.ttf"]:
    f = TTFont(path)
    cmap = f.getBestCmap()
    print("==", path, "glyphs", f["maxp"].numGlyphs)
    for ch in "热量滚动更查看":
        cp = ord(ch)
        gn = cmap.get(cp)
        info = ""
        if gn and "glyf" in f:
            g = f["glyf"][gn]
            info = f"contours={g.numberOfContours} bbox=({g.xMin},{g.yMin},{g.xMax},{g.yMax})"
        elif gn:
            info = "CFF"
        print(f"   U+{cp:04X} {ch} glyph={gn} {info}")
    for size in (12, 24):
        img = Image.new("L", (200, 40), 0)
        ImageDraw.Draw(img).text((2, 2), "热量滚动", font=ImageFont.truetype(path, size), fill=255)
        ink = sum(1 for p in img.getdata() if p > 40)
        print(f"   render size {size}: ink px = {ink}")
