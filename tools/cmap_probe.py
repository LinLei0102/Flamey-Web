# -*- coding: utf-8 -*-
from fontTools.ttLib import TTFont

for path in ["fonts_src/ark-pixel-12px-proportional-zh_hans.ttf",
             "/d/自制产物/Revive The Beast 汉化/fonts_src/fusion-12px-zh_hans.ttf".replace("/d/", "D:/")]:
    try:
        f = TTFont(path)
    except Exception as e:
        print("skip", path, e); continue
    print("==", path)
    print("  tables:", sorted(f.keys()))
    print("  numGlyphs:", f["maxp"].numGlyphs)
    for t in f["cmap"].tables:
        has = []
        for cp in (0x70ED, 0x6EDA, 0x8BF4, 0x4E2D):
            has.append(f"{cp:04X}={'Y' if cp in t.cmap else 'n'}")
        print(f"   subtable platform={t.platformID} enc={t.platEncID} format={t.format} n={len(t.cmap)} " + " ".join(has))
    names = [g for g in f.getGlyphOrder() if g.lower() in ("u70ED".lower(), "uni70ED".lower(), "u6EDA", "uni6EDA")]
    print("  glyph-name hits:", names[:5])
