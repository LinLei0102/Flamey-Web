from fontTools.ttLib import TTFont
import sys
for p in sys.argv[1:]:
    f = TTFont(p)
    upm = f["head"].unitsPerEm
    o = f.get("OS/2")
    c = f.getBestCmap()
    print(p)
    print("  upm", upm, "asc", f["hhea"].ascent, "desc", f["hhea"].descent,
          "cap", getattr(o, "sCapHeight", None), "x", getattr(o, "sxHeight", None),
          "glyphs", f["maxp"].numGlyphs)
    for ch in "\u4e2d\u706bA":
        gn = c.get(ord(ch))
        print("   ", hex(ord(ch)), gn, f["glyf"][gn].yMax if gn and gn in f["glyf"] else "")
